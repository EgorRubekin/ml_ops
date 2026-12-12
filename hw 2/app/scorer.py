import json
import os
import time
import logging
from pathlib import Path
import joblib
from prometheus_client import Counter, Gauge, Histogram, start_http_server
from app.features import features
from app.common import consumer, producer, send

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
COUNT = Counter("fraud_processed_total", "Scored transactions")
FRAUD = Counter("fraud_flagged_total", "Flagged transactions")
ERROR = Counter("fraud_invalid_total", "Invalid input transactions")
LATENCY = Histogram("fraud_processing_seconds", "Per-message processing seconds", buckets=(.001,.005,.01,.025,.05,.1,.25,.5,1,5))
SCORES = Histogram("fraud_score", "Predicted fraud probability", buckets=(.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,1))
RELOAD = Counter("fraud_model_reload_total", "Model publication events", ["version"])
LAST = Gauge("fraud_last_processed_timestamp_seconds", "Last successfully scored transaction")
RELOAD_TIME = Gauge("fraud_model_reload_timestamp_seconds", "Latest model load time", ["version"])

class Model:
    def __init__(self, path):
        self.path = Path(path)
        self.version = None
        self.bundle = None

    def load(self):
        manifest = json.loads((self.path / "current.json").read_text())
        if manifest["version"] != self.version:
            bundle = joblib.load(self.path / manifest["file"])
            if bundle["version"] != manifest["version"]:
                raise ValueError("Model version mismatch")
            self.bundle = bundle
            self.version = bundle["version"]
            RELOAD.labels(self.version).inc()
            RELOAD_TIME.labels(self.version).set(time.time())
            logging.info("model_loaded version=%s", self.version)
        return self.bundle

    def predict(self, row):
        bundle = self.load()
        score = float(bundle["model"].predict_proba(features([row]))[0,1])
        return {"transaction_id": str(row["transaction_id"]), "score": score, "fraud_flag": int(score >= bundle["threshold"]), "model_version": bundle["version"], "us_state": row["us_state"], "merch": row["merch"], "cat_id": row["cat_id"], "amount": float(row["amount"]), "transaction_time": row["transaction_time"]}

def main():
    start_http_server(8001)
    c, p = consumer("fraud-scorer-v1", "transactions"), producer()
    model = Model(os.getenv("MODEL_DIR", "/project/models"))
    try:
        while True:
            m = c.poll(1)
            if m is None:
                continue
            if m.error():
                logging.error("kafka_error %s", m.error())
                continue
            started = time.monotonic()
            try:
                row = json.loads(m.value())
                result = model.predict(row)
            except (ValueError, KeyError, TypeError) as e:
                ERROR.inc()
                send(p, "transactions_dead_letter", f"{m.partition()}:{m.offset()}", {"error": str(e), "raw": m.value().decode(errors="replace")})
                c.commit(m, asynchronous=False)
                continue
            send(p, "scores", result["transaction_id"], result)
            c.commit(m, asynchronous=False)
            COUNT.inc()
            FRAUD.inc(result["fraud_flag"])
            SCORES.observe(result["score"])
            LAST.set(time.time())
            LATENCY.observe(time.monotonic()-started)
    finally:
        c.close()

if __name__ == "__main__":
    main()
