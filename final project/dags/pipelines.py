from datetime import datetime
from airflow.decorators import dag,task
from tasks import train

@dag(schedule='0 3 * * *',start_date=datetime(2025,1,1),catchup=False,max_active_runs=1)
def spam_retraining():
    prepared=task(train.prepare)()
    trained=task(train.train)()
    checked=task(train.evaluate)()
    prepared >> trained >> checked
    task(train.publish)(checked)

@dag(schedule='*/5 * * * *',start_date=datetime(2025,1,1),catchup=False,max_active_runs=1)
def spam_analytics():
    @task
    def refresh():
        from tasks.etl import aggregate
        aggregate()
    refresh()

spam_retraining()
spam_analytics()
