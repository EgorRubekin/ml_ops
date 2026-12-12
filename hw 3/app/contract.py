import hashlib
import json

COLUMNS = ['transaction_id','transaction_time','merch','cat_id','amount','name_1','name_2','gender','us_state','lat','lon','merchant_lat','merchant_lon','target']

def normalize(row):
    r=dict(row)
    r['transaction_id']=str(r.get('transaction_id') or hashlib.sha256(json.dumps(r,sort_keys=True,ensure_ascii=False).encode()).hexdigest())
    r['target']=None if r.get('target') in (None,'') else int(r['target'])
    for key in ['amount','lat','lon','merchant_lat','merchant_lon']:
        r[key]=float(r.get(key) or 0)
    for key in ['name_1','name_2','gender','us_state','merch','cat_id']:
        r[key]=str(r.get(key) or 'unknown')
    if not r.get('transaction_time'):
        raise ValueError('Missing transaction_time')
    return {key:r[key] for key in COLUMNS}
