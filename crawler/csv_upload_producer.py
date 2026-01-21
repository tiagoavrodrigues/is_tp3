import os
import pika as pikachu
import json
import uuid
import modules.webhook_api as webhook
from dotenv import load_dotenv

load_dotenv()

REQUEST_QUEUE = "csv.upload.request"
AMQ_HOST = os.getenv('AMQ_HOST')

SERVICE: str = 'UPLOAD NOTIFIER'
STAGE:str = 'REQUEST'

connection_parameters = pikachu.ConnectionParameters(AMQ_HOST)
connection = pikachu.BlockingConnection(parameters=connection_parameters)
channel = connection.channel()

channel.queue_declare(
  queue=REQUEST_QUEUE,
  durable=True
)

request_id = str(uuid.uuid4())

message = {
  "local_path": "products.csv",
  "remote_path": "products.csv",
  "request_id": request_id
}

channel.basic_publish(
  exchange='',
  routing_key=REQUEST_QUEUE,
  body=json.dumps(message).encode(),
  properties=pikachu.BasicProperties(delivery_mode=2)
)
webhook.post(request_id=request_id, service=SERVICE, stage=STAGE , level="INFO", message=f"UPLOAD JOB CREATED: {request_id}")
print(f" [x] Upload job sent: {message}")