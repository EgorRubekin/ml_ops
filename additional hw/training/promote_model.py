import os
import mlflow
from mlflow.tracking import MlflowClient

REGISTERED_MODEL_NAME = "OlistGuard_FraudClassifier"

def promote_to_champion(run_id):
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI","http://localhost:5000"))
    version=mlflow.register_model(f"runs:/{run_id}/model",REGISTERED_MODEL_NAME,await_registration_for=60)
    client=MlflowClient()
    client.set_registered_model_alias(REGISTERED_MODEL_NAME,"Champion",version.version)
    return version.version

if __name__ == "__main__":
    import sys
    print(promote_to_champion(sys.argv[1]))
