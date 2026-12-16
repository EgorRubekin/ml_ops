import hashlib
import json
import os
from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,precision_score,recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT=Path(os.getenv('PROJECT_ROOT','/project'))

def prepare():
    data=pd.read_csv(ROOT/'data/SMSSpamCollection',sep='	',header=None,names=['label','text']).drop_duplicates('text')
    data['target']=(data.label=='spam').astype(int)
    train,validation=train_test_split(data,test_size=.2,stratify=data.target,random_state=42)
    (ROOT/'reports').mkdir(exist_ok=True)
    train.to_csv(ROOT/'reports/train.csv',index=False)
    validation.to_csv(ROOT/'reports/validation.csv',index=False)
    return len(train)

def train():
    data=pd.read_csv(ROOT/'reports/train.csv')
    model=Pipeline([('tfidf',TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True)),('classifier',LogisticRegression(class_weight='balanced',max_iter=500,random_state=42))]).fit(data.text,data.target)
    version=hashlib.sha256((ROOT/'reports/train.csv').read_bytes()).hexdigest()[:12]
    path=ROOT/'models';path.mkdir(exist_ok=True)
    joblib.dump({'model':model,'version':version,'threshold':.5},path/'candidate.joblib')
    return version

def evaluate():
    val=pd.read_csv(ROOT/'reports/validation.csv')
    candidate=joblib.load(ROOT/'models/candidate.joblib')
    p=candidate['model'].predict_proba(val.text)[:,1]
    metrics={'average_precision':float(average_precision_score(val.target,p)),'precision':float(precision_score(val.target,p>=.5)),'recall':float(recall_score(val.target,p>=.5)),'validation_rows':len(val)}
    accepted=True
    pointer=ROOT/'models/current.json'
    if pointer.exists():
        current=json.loads(pointer.read_text())
        old=joblib.load(ROOT/'models'/current['file'])
        baseline=average_precision_score(val.target,old['model'].predict_proba(val.text)[:,1])
        metrics['champion_average_precision']=float(baseline)
        accepted=metrics['average_precision']>=baseline
    metrics['accepted']=bool(accepted)
    (ROOT/'reports/metrics.json').write_text(json.dumps(metrics,indent=2))
    return accepted

def publish(accepted):
    if not accepted:return 'rejected'
    candidate=joblib.load(ROOT/'models/candidate.joblib')
    filename=f"model-{candidate['version']}.joblib"
    tmp=ROOT/'models'/f'{filename}.tmp'
    joblib.dump(candidate,tmp);os.replace(tmp,ROOT/'models'/filename)
    temp=ROOT/'models/current.tmp'
    temp.write_text(json.dumps({'version':candidate['version'],'file':filename}))
    os.replace(temp,ROOT/'models/current.json')
    return candidate['version']

if __name__=='__main__':
    prepare();train();print(publish(evaluate()))
