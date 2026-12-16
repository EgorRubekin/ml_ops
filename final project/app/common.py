import json
import os
import pika
import psycopg

DSN=os.getenv('PG_DSN','postgresql://spam:spam@postgres:5432/spam')

def db():
    return psycopg.connect(DSN)

def rabbit():
    conn=pika.BlockingConnection(pika.URLParameters(os.getenv('AMQP_URL','amqp://guest:guest@rabbitmq:5672/')))
    channel=conn.channel()
    channel.queue_declare(queue='messages',durable=True)
    return conn,channel

def save(request_id,text,result,source):
    with db() as con:
        con.execute('INSERT INTO predictions(request_id,message,spam_probability,is_spam,model_version,source) VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT(request_id) DO NOTHING',(request_id,text,result['spam_probability'],result['is_spam'],result['model_version'],source))
