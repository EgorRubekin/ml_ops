import argparse
import csv
import hashlib
import time
from app.common import producer, send

from app.contract import normalize

def main():
    a = argparse.ArgumentParser()
    a.add_argument("csv")
    a.add_argument("--rate", type=float, default=20)
    a.add_argument("--loop", action="store_true")
    args = a.parse_args()
    if args.rate < 0:
        raise ValueError("rate must be nonnegative")
    p = producer()
    iteration = 0
    errors = []
    def delivered(err, message):
        if err:
            errors.append(str(err))
    while True:
        with open(args.csv, newline="") as f:
            for row in csv.DictReader(f):
                r = normalize(row)
                if args.loop:
                    r["transaction_id"] += f"-replay-{iteration}"
                import json
                while True:
                    try:
                        p.produce("transactions",key=r["transaction_id"],value=json.dumps(r,allow_nan=False).encode(),on_delivery=delivered)
                        break
                    except BufferError:
                        p.poll(.1)
                p.poll(0)
                if args.rate:
                    time.sleep(1/args.rate)
        if p.flush(120) or errors:
            raise RuntimeError(f"Kafka delivery failed: {errors}")
        iteration += 1
        if not args.loop:
            break

if __name__ == "__main__":
    main()
