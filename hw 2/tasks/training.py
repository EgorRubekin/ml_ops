import hashlib
import html
import json
import os
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score
from app.features import features, pipeline

ROOT = Path(os.getenv("PROJECT_ROOT", "/project"))

def source():
    return ROOT / "data" / ("train.csv" if (ROOT / "data/train.csv").exists() else "demo.csv")

def atomic_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2))
    os.replace(tmp,path)

def prepare():
    df = pd.read_csv(source())
    df["transaction_time"] = pd.to_datetime(df["transaction_time"],utc=True,format="mixed")
    df = df.sort_values("transaction_time")
    months = sorted(df.transaction_time.dt.strftime("%Y-%m").unique())
    if len(months)<3:
        raise ValueError("At least 3 calendar months are required")
    current = json.loads((ROOT/"models/current.json").read_text()) if (ROOT/"models/current.json").exists() else {}
    done = current.get("last_month", "")
    end = next((m for m in months[2:] if m>done),months[-1])
    window = months[max(0,months.index(end)-2):months.index(end)+1]
    selected = df[df.transaction_time.dt.strftime("%Y-%m").isin(window)]
    fingerprint = hashlib.sha256(selected.to_csv(index=False).encode()).hexdigest()[:12]
    work = ROOT/"reports"/f"candidate-{end}-{fingerprint}"
    work.mkdir(parents=True,exist_ok=True)
    selected.to_csv(work/"window.csv",index=False)
    atomic_json(work/"context.json", {"last_month":end,"window":window,"version":f"{end}-{fingerprint}"})
    return str(work)

def train(work):
    work = Path(work)
    df = pd.read_csv(work/"window.csv")
    context = json.loads((work/"context.json").read_text())
    mask = pd.to_datetime(df.transaction_time,utc=True,format="mixed").dt.strftime("%Y-%m") < context["last_month"]
    tr,te = df[mask],df[~mask]
    if tr.target.nunique()!=2 or te.target.nunique()!=2:
        raise ValueError("Both classes are required in train and validation")
    m = pipeline().fit(features(tr),tr.target)
    score = float(average_precision_score(te.target,m.predict_proba(features(te))[:,1]))
    bundle = {"model":m,"threshold":.5,**context,"validation_ap":score}
    joblib.dump(bundle,work/"model.joblib")
    return str(work)

def validate(work):
    work = Path(work)
    b = joblib.load(work/"model.joblib")
    df = pd.read_csv(work/"window.csv")
    val = df[pd.to_datetime(df.transaction_time,utc=True,format="mixed").dt.strftime("%Y-%m")==b["last_month"]]
    baseline = None
    pointer = ROOT/"models/current.json"
    if pointer.exists():
        old = json.loads(pointer.read_text())
        m = joblib.load(ROOT/"models"/old["file"])
        baseline = float(average_precision_score(val.target,m["model"].predict_proba(features(val))[:,1]))
    passed = baseline is None or b["validation_ap"] >= baseline
    atomic_json(work/"validation.json", {"candidate_ap":b["validation_ap"],"champion_ap":baseline,"passed":passed,"validation_month":b["last_month"]})
    return str(work)

def publish(work):
    work = Path(work)
    verdict = json.loads((work/"validation.json").read_text())
    if not verdict["passed"]:
        return "rejected"
    b = joblib.load(work/"model.joblib")
    directory = ROOT/"models"
    directory.mkdir(exist_ok=True)
    filename = f"model-{b['version']}.joblib"
    tmp = directory/(filename+".tmp")
    joblib.dump(b,tmp)
    os.replace(tmp,directory/filename)
    atomic_json(directory/"current.json",{"version":b["version"],"file":filename,"last_month":b["last_month"]})
    return b["version"]

def append_month(target_month):
    path = source()
    df = pd.read_csv(path)
    t = pd.to_datetime(df.transaction_time,utc=True,format="mixed")
    last = t.dt.tz_localize(None).dt.to_period("M").max()
    new = pd.Period(target_month,freq="M")
    if new <= last:
        return str(new)
    shift = new.ordinal-last.ordinal
    mask = t.dt.tz_localize(None).dt.to_period("M")==last
    batch = df[mask].sample(n=min(1000,int(mask.sum())),random_state=42).copy()
    old = pd.to_datetime(batch.transaction_time,utc=True,format="mixed")
    batch["transaction_time"] = old.map(lambda v:v+pd.DateOffset(months=shift)).astype(str)
    batch["transaction_id"] = batch.transaction_id.astype(str)+f"-month-{new}"
    combined = pd.concat([df,batch]).drop_duplicates("transaction_id")
    times = pd.to_datetime(combined.transaction_time,utc=True,format="mixed")
    combined = combined[times >= (times.max()-pd.DateOffset(years=3))]
    tmp = path.with_suffix(".tmp")
    combined.to_csv(tmp,index=False)
    os.replace(tmp,path)
    return str(new)

def dq():
    df = pd.read_csv(source())
    time = pd.to_datetime(df.transaction_time,errors="coerce",utc=True,format="mixed")
    amount = pd.to_numeric(df.amount,errors="coerce")
    checks = {"transaction_id unique":not df.transaction_id.duplicated().any(),"transaction_id not null":df.transaction_id.notna().all(),"valid timestamp":time.notna().all(),"amount finite and nonnegative":(np.isfinite(amount)&(amount>=0)).all(),"target binary":df.target.isin([0,1]).all(),"state not empty":df.us_state.fillna("").str.len().gt(0).all(),"two target classes":df.target.nunique()==2}
    path = ROOT/"reports/dq.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text('<html><meta charset="utf-8"><h1>Data quality</h1><table>'+''.join(f'<tr><td>{html.escape(k)}</td><td>{"PASS" if v else "FAIL"}</td></tr>' for k,v in checks.items())+'</table></html>')
    if not all(checks.values()):
        raise ValueError(str(checks))
    return str(path)

if __name__ == "__main__":
    from tasks.demo import create
    if not source().exists():
        create(str(ROOT/"data/demo.csv"))
    dq()
    if not (ROOT/"models/current.json").exists():
        print(publish(validate(train(prepare()))))
    else:
        print("Existing model retained")
