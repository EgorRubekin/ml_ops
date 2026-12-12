import json
import time
import logging
from prometheus_client import Counter, Histogram, start_http_server
from app.common import consumer, connect

COUNT = Counter("writer_scores_total", "Persisted unique scores")
FRAUD = Counter("writer_fraud_total", "Persisted unique fraud flags")
LATENCY = Histogram("writer_seconds", "Database write latency")
SCORES = Histogram("writer_score", "Persisted scores", buckets=(.1,.2,.3,.4,.5,.6,.7,.8,.9,1))

def main():
    start_http_server(8002)
    c = consumer("fraud-writer-v1", "scores")
    try:
        with connect() as db:
            while True:
                m = c.poll(1)
                if m is None or m.error():
                    continue
                r = json.loads(m.value())
                started = time.monotonic()
                with db.transaction():
                    result = db.execute("INSERT INTO scores(transaction_id,score,fraud_flag,model_version,us_state,merch,cat_id,amount,transaction_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(transaction_id,model_version) DO NOTHING RETURNING transaction_id", tuple(r[k] for k in ["transaction_id","score","fraud_flag","model_version","us_state","merch","cat_id","amount","transaction_time"]))
                    inserted = result.fetchone() is not None
                c.commit(m, asynchronous=False)
                if inserted:
                    COUNT.inc()
                    FRAUD.inc(r["fraud_flag"])
                    SCORES.observe(r["score"])
                LATENCY.observe(time.monotonic()-started)
    finally:
        c.close()

if __name__ == "__main__":
    main()
