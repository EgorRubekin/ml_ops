import pandas as pd
from scripts.preprocess import preprocess
from training.contract import FEATURE_COLS

def test_history_excludes_current_and_future(tmp_path):
    source=tmp_path/'raw.csv'
    data=pd.DataFrame([{**dict.fromkeys(FEATURE_COLS,0),'customer_id':'a','event_timestamp':date,'total_payment_value':payment,'max_installments':1,'has_credit_card':1,'is_fraud':0} for date,payment in [('2017-12-30',10),('2017-12-31',20),('2018-01-02',999)]])
    data.to_csv(source,index=False)
    preprocess(source,tmp_path/'out','2018-01-01',tmp_path/'features.parquet')
    train=pd.read_parquet(tmp_path/'out/train_fraud.parquet')
    test=pd.read_parquet(tmp_path/'out/test_fraud.parquet')
    assert train.prior_orders_last_7d.tolist()==[0,1]
    assert train.avg_payment_value.tolist()==[0,10]
    assert test.prior_orders_last_7d.tolist()==[2]
    assert test.avg_payment_value.tolist()==[15]
