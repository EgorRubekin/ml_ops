import json
from pathlib import Path
import joblib

class Model:
    def __init__(self,directory='/project/models'):
        self.directory=Path(directory)
        self.version=None
        self.bundle=None

    def load(self):
        manifest=json.loads((self.directory/'current.json').read_text())
        if manifest['version']!=self.version:
            bundle=joblib.load(self.directory/manifest['file'])
            self.bundle=bundle
            self.version=bundle['version']
        return self.bundle

    def predict(self,text):
        bundle=self.load()
        probability=float(bundle['model'].predict_proba([text])[0,1])
        return {'spam_probability':probability,'is_spam':int(probability>=bundle['threshold']),'model_version':bundle['version']}
