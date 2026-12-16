import argparse
from collections import deque
from pathlib import Path
import numpy as np
import pandas as pd
from training.contract import FEATURE_COLS, HISTORY_COLS

def preprocess(input_file,output_dir,cutoff,feature_path=None,seed=42):
    if Path(input_file).is_dir():
        from common.prepare_fraud_dataset import prepare_fraud_dataset
        frames=prepare_fraud_dataset(Path(input_file),Path(output_dir),seed)
        df=pd.concat(frames,ignore_index=True).rename(columns={'order_purchase_timestamp':'event_timestamp','customer_id':'order_customer_id'})
        df['customer_id']=df.customer_unique_id
    else:
        df=pd.read_csv(input_file,parse_dates=["event_timestamp"])
    required=set(FEATURE_COLS+["customer_id","event_timestamp","is_fraud"])
    if required-set(df.columns):
        raise ValueError(f"Missing columns: {sorted(required-set(df.columns))}")
    df=df.sort_values(["event_timestamp","customer_id"]).reset_index(drop=True)

    history={}
    values=[]
    for r in df.itertuples():
        q=history.setdefault(r.customer_id,deque())
        while q and q[0][0]<r.event_timestamp-pd.Timedelta(days=7):
            q.popleft()
        prior=[x for x in q if x[0]<r.event_timestamp]
        values.append([len(prior),np.mean([x[1] for x in prior]) if prior else 0,max([x[2] for x in prior],default=0),np.mean([x[3] for x in prior]) if prior else 0])
        q.append((r.event_timestamp,r.total_payment_value,r.max_installments,r.has_credit_card))
    df[HISTORY_COLS]=values
    df["prior_orders_last_7d"]=df.prior_orders_last_7d.astype('int64')
    df["max_installments_hist"]=df.max_installments_hist.astype('int64')
    for c in ['avg_payment_value','credit_card_ratio']:df[c]=df[c].astype('float32')
    df['event_timestamp']=pd.to_datetime(df.event_timestamp,utc=True)
    out=Path(output_dir);out.mkdir(parents=True,exist_ok=True)
    boundary=pd.Timestamp(cutoff,tz='UTC')
    train=df[df.event_timestamp<boundary]
    test=df[df.event_timestamp>=boundary]
    if train.empty or test.empty:raise ValueError('Empty time split')
    train.to_parquet(out/'train_fraud.parquet',index=False)
    test.to_parquet(out/'test_fraud.parquet',index=False)
    snapshots=df[['customer_id','event_timestamp']+HISTORY_COLS].copy()
    snapshots=snapshots.drop_duplicates(['customer_id','event_timestamp']).copy()
    snapshots['created_timestamp']=snapshots.event_timestamp
    path=Path(feature_path) if feature_path else Path(__file__).resolve().parents[1]/'feature_store/data/customer_features.parquet'
    path.parent.mkdir(parents=True,exist_ok=True)
    snapshots.to_parquet(path,index=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--input',required=True);parser.add_argument('--output-dir',required=True);parser.add_argument('--cutoff',default='2018-01-01');parser.add_argument('--seed',type=int,default=42);args=parser.parse_args()
    preprocess(args.input,args.output_dir,args.cutoff,seed=args.seed)
