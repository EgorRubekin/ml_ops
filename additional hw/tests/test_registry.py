import numpy as np
import pandas as pd
import mlflow
from mlflow.tracking import MlflowClient
from training.promote_model import promote_to_champion

def test_pyfunc_registration_and_prediction(tmp_path,monkeypatch):
    uri=f"sqlite:///{tmp_path/'registry.db'}"
    monkeypatch.setenv('MLFLOW_TRACKING_URI',uri)
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment("registry_test")
    from training.pyfunc_model import FraudPyFuncModel
    from catboost import CatBoostClassifier
    x=pd.DataFrame({'a':[-2,-1,1,2],'b':[1,1,0,0]})
    y=np.array([0,0,1,1])
    m=CatBoostClassifier(iterations=10,verbose=False,allow_writing_files=False).fit(x,y)
    path=tmp_path/'m.cbm';m.save_model(str(path))
    with mlflow.start_run() as run:
        mlflow.pyfunc.log_model(artifact_path='model',python_model=FraudPyFuncModel(),artifacts={'catboost_model':str(path)},pip_requirements=[])
        run_id=run.info.run_id
    version=promote_to_champion(run_id)
    alias=MlflowClient().get_model_version_by_alias('OlistGuard_FraudClassifier','Champion')
    assert alias.version==version
    loaded=mlflow.pyfunc.load_model('models:/OlistGuard_FraudClassifier@Champion')
    np.testing.assert_allclose(loaded.predict(x),m.predict_proba(x)[:,1])
