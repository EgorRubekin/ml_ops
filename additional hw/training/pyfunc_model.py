import mlflow.pyfunc
import numpy as np
import pandas as pd

class FraudPyFuncModel(mlflow.pyfunc.PythonModel):
    def load_context(self, context):
        from catboost import CatBoostClassifier
        self.model = CatBoostClassifier()
        self.model.load_model(context.artifacts["catboost_model"])

    def predict(self, context, model_input: pd.DataFrame, params=None) -> np.ndarray:
        names = self.model.feature_names_
        missing = set(names)-set(model_input.columns)
        if missing:
            raise ValueError(f"Missing features: {sorted(missing)}")
        return self.model.predict_proba(model_input[names])[:,1]
