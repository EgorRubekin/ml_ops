import json
import logging
from prometheus_client import Counter,Histogram,start_http_server
from app.common import rabbit,save
from app.model import Model

COUNT=Counter('spam_worker_total','Asynchronous predictions')
LATENCY=Histogram('spam_worker_seconds','Asynchronous prediction latency')
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s')

def main():
    start_http_server(8002)
    model=Model()
    connection,channel=rabbit()
    channel.basic_qos(prefetch_count=1)
    def consume(ch,method,properties,body):
        request=json.loads(body)
        with LATENCY.time():
            result=model.predict(request['text'])
            save(request['request_id'],request['text'],result,'queue')
        COUNT.inc()
        logging.info('queue_prediction request_id=%s version=%s',request['request_id'],result['model_version'])
        ch.basic_ack(delivery_tag=method.delivery_tag)
    channel.basic_consume(queue='messages',on_message_callback=consume)
    try:channel.start_consuming()
    finally:connection.close()

if __name__=='__main__':main()
