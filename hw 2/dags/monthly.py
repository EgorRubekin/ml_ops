from datetime import datetime
import pandas as pd
from airflow.decorators import dag,task
from tasks.training import append_month,source

@dag(schedule='0 0 1 * *',start_date=datetime(2025,1,1),catchup=False,max_active_runs=1,tags=['fraud'])
def fraud_monthly_data():
    @task
    def plan_month():
        frame=pd.read_csv(source(),usecols=['transaction_time'])
        last=pd.to_datetime(frame.transaction_time,utc=True,format='mixed').dt.tz_localize(None).dt.to_period('M').max()
        return str(last+1)
    task(append_month)(plan_month())

fraud_monthly_data()
