import json
import time
import uuid
import logging
import pika
from fastapi import FastAPI,HTTPException,Response
from pydantic import BaseModel,Field
from prometheus_client import Counter,Histogram,generate_latest,CONTENT_TYPE_LATEST
from app.common import rabbit,save,db
from app.model import Model

app=FastAPI(title='Message screening',version='1.0.0')
model=Model()
REQUESTS=Counter('spam_api_requests_total','Synchronous inference requests')
LATENCY=Histogram('spam_api_seconds','Synchronous inference latency')
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s')

class Message(BaseModel):
    text:str=Field(min_length=1,max_length=10000)

class Label(BaseModel):
    is_spam:int=Field(ge=0,le=1)

@app.get('/health')
def health():
    return {'status':'ok','model_version':model.load()['version']}

@app.post('/predict')
def predict(message:Message):
    started=time.monotonic()
    result=model.predict(message.text)
    identifier=str(uuid.uuid4())
    save(identifier,message.text,result,'api')
    REQUESTS.inc();LATENCY.observe(time.monotonic()-started)
    logging.info('prediction request_id=%s version=%s',identifier,result['model_version'])
    return {'request_id':identifier,**result}

@app.post('/enqueue',status_code=202)
def enqueue(message:Message):
    identifier=str(uuid.uuid4())
    connection,channel=rabbit()
    try:
        channel.confirm_delivery()
        channel.basic_publish(exchange='',routing_key='messages',body=json.dumps({'request_id':identifier,'text':message.text}),properties=pika.BasicProperties(delivery_mode=2),mandatory=True)
    finally:connection.close()
    return {'request_id':identifier}

@app.get('/results/{request_id}')
def result(request_id:str):
    with db() as con:
        row=con.execute('SELECT spam_probability,is_spam,model_version FROM predictions WHERE request_id=%s',(request_id,)).fetchone()
    if row is None:raise HTTPException(404,'Result not ready')
    return dict(zip(['spam_probability','is_spam','model_version'],row))

@app.post('/results/{request_id}/label')
def label(request_id:str,value:Label):
    with db() as con:
        changed=con.execute('UPDATE predictions SET true_label=%s WHERE request_id=%s RETURNING request_id',(value.is_spam,request_id)).fetchone()
    if changed is None:raise HTTPException(404,'Unknown request')
    return {'updated':True}

@app.get('/metrics')
def metrics():
    return Response(generate_latest(),media_type=CONTENT_TYPE_LATEST)
