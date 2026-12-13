import os
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
import mlflow
import optuna
from catboost import CatBoostClassifier
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedKFold
from mlflow.models import infer_signature
from training.contract import FEATURE_COLS, MODEL_COLS
from training.pyfunc_model import FraudPyFuncModel

MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
EXPERIMENT_NAME = "olistguard_fraud_hpo"

def load_data():
    path = Path(__file__).resolve().parents[1]/"dvc_pipeline/data/train_fraud.parquet"
    return pd.read_parquet(path)

def run_hpo_study(n_trials=5):
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_experiment(EXPERIMENT_NAME)
    df = load_data()
    cols = [c for c in MODEL_COLS if c in df.columns]
    if set(FEATURE_COLS)-set(cols):
        raise ValueError("Missing current-order features")
    x,y = df[cols],df.is_fraud.astype(int)
    folds = min(3,int(y.value_counts().min()))
    if folds<2:
        raise ValueError("At least two samples in each class required")
    iterations = 20 if os.getenv("HPO_FAST")=="1" else 300
    sampler = optuna.samplers.TPESampler(seed=42)
    with mlflow.start_run(run_name="optuna_study_master") as parent:
        mlflow.log_params({"n_trials":n_trials,"folds":folds,"data_rows":len(x)})
        def objective(trial):
            params = {"depth":trial.suggest_int("depth",4,8),"learning_rate":trial.suggest_float("learning_rate",.01,.2,log=True),"l2_leaf_reg":trial.suggest_float("l2_leaf_reg",1.,10.)}
            scores=[]
            with mlflow.start_run(run_name=f"trial_{trial.number}",nested=True):
                mlflow.log_params(params)
                for train_idx,val_idx in StratifiedKFold(n_splits=folds,shuffle=True,random_state=42).split(x,y):
                    ytrain = y.iloc[train_idx]
                    weight=float((ytrain==0).sum()/(ytrain==1).sum())
                    model=CatBoostClassifier(iterations=iterations,**params,scale_pos_weight=weight,random_seed=42,thread_count=2,verbose=False,allow_writing_files=False)
                    model.fit(x.iloc[train_idx],ytrain)
                    scores.append(average_precision_score(y.iloc[val_idx],model.predict_proba(x.iloc[val_idx])[:,1]))
                value=float(np.mean(scores))
                mlflow.log_metric("val_pr_auc",value)
                mlflow.log_metric("val_pr_auc_std",float(np.std(scores)))
                return value
        study=optuna.create_study(direction="maximize",sampler=sampler)
        study.optimize(objective,n_trials=n_trials)
        mlflow.log_params({f"best_{k}":v for k,v in study.best_params.items()})
        mlflow.log_metric("best_pr_auc",study.best_value)
        weight=float((y==0).sum()/(y==1).sum())
        model=CatBoostClassifier(iterations=iterations,**study.best_params,scale_pos_weight=weight,random_seed=42,thread_count=2,verbose=False,allow_writing_files=False)
        model.fit(x,y)
        with tempfile.TemporaryDirectory() as directory:
            artifact=Path(directory)/"model.cbm"
            model.save_model(str(artifact))
            mlflow.pyfunc.log_model(artifact_path="model",python_model=FraudPyFuncModel(),artifacts={"catboost_model":str(artifact)},signature=infer_signature(x.head(5),model.predict_proba(x.head(5))[:,1]),input_example=x.head(5),pip_requirements=["mlflow==3.1.1","catboost==1.2.8","pandas==2.2.3","numpy==1.26.4"])
        return parent.info.run_id

if __name__ == "__main__":
    print(run_hpo_study())
