from datetime import datetime
from airflow.decorators import dag, task
from tasks.training import dq

@dag(schedule="*/5 * * * *",start_date=datetime(2025,1,1),catchup=False,max_active_runs=1,tags=["fraud"])
def fraud_data_quality():
    task(dq)()

fraud_data_quality()
