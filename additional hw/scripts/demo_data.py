from pathlib import Path
import numpy as np
import pandas as pd

rng=np.random.default_rng(42)
n=1500
times=pd.date_range('2017-10-01',periods=n,freq='2h')
products=rng.lognormal(4.5,.9,n)
freight=rng.uniform(0,40,n)
credit=rng.binomial(1,.8,n)
df=pd.DataFrame({'total_items_count':rng.integers(1,7,n),'total_products_price':products,'total_freight_value':freight,'freight_ratio':freight/(products+freight),'total_payment_value':products+freight,'max_installments':rng.integers(1,13,n),'payment_sequential_count':rng.integers(1,4,n),'has_credit_card':credit,'has_voucher':rng.binomial(1,.1,n),'has_boleto':1-credit,'order_hour':times.hour,'order_dayofweek':times.dayofweek,'customer_id':[f'demo-customer-{i%20}' for i in range(n)],'event_timestamp':times})
signal=.8*np.log1p(df.total_payment_value)+.1*df.max_installments+rng.normal(0,1,n)
df['is_fraud']=(signal>np.quantile(signal,.92)).astype(int)
path=Path('data/raw_demo.csv');path.parent.mkdir(exist_ok=True);df.to_csv(path,index=False)
