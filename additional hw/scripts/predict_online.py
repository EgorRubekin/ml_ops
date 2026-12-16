import argparse
import json
from pathlib import Path
import mlflow.pyfunc
import pandas as pd
from feast import FeatureStore
from training.contract import FEATURE_COLS,HISTORY_COLS

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('request');args=parser.parse_args()
    r=json.loads(Path(args.request).read_text())
    store=FeatureStore(repo_path='feature_store')
    online=store.get_online_features(features=[f'customer_activity_features:{x}' for x in HISTORY_COLS],entity_rows=[{'customer_id':str(r.get('customer_unique_id') or r['customer_id'])}]).to_df()
    for name in HISTORY_COLS:
        if online[name].isna().any():raise ValueError(f'No fresh online feature {name}')
    for name in FEATURE_COLS:online[name]=r[name]
    model=mlflow.pyfunc.load_model('models:/OlistGuard_FraudClassifier@Champion')
    print(model.predict(online[FEATURE_COLS+HISTORY_COLS]).tolist())
