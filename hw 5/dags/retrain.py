from datetime import datetime
from airflow.decorators import dag, task
from tasks import training

@dag(schedule="*/5 * * * *",start_date=datetime(2025,1,1),catchup=False,max_active_runs=1,tags=["fraud"])
def fraud_retraining():
    ready = task(training.prepare)()
    candidate = task(training.train)(ready)
    validated = task(training.validate)(candidate)
    task(training.publish)(validated)

fraud_retraining()
