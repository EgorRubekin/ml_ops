import json
import os
import time
from confluent_kafka import Consumer, Producer
import psycopg

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "redpanda:9092")
DSN = os.getenv("PG_DSN", "postgresql://fraud:fraud@postgres:5432/fraud")

def producer():
    return Producer({"bootstrap.servers": BOOTSTRAP, "enable.idempotence": True, "acks": "all"})

def consumer(group, topic):
    c = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": group, "auto.offset.reset": "earliest", "enable.auto.commit": False})
    c.subscribe([topic])
    return c

def send(p, topic, key, payload):
    errors = []
    p.produce(topic, key=str(key), value=json.dumps(payload, allow_nan=False).encode(), on_delivery=lambda err,msg: errors.append(err) if err else None)
    if p.flush(30) or errors:
        raise RuntimeError(f"Kafka delivery failed: {errors}")

def connect():
    return psycopg.connect(DSN)
