import os
import modules.supabase_storage as bucket
import pika as pikachu
import json
import modules.webhook_api as webhook
from dotenv import load_dotenv

load_dotenv()

QUEUE: str = 'csv.upload.request'
REQUEST_QUEUE: str = 'csv.uploaded'
AMQ_HOST: str = os.getenv('AMQ_HOST')

SERVICE: str = 'BUCKET UPLOADER'
STAGE: str = 'UPLOAD'

connection_parameters = pikachu.ConnectionParameters(host=AMQ_HOST)
connection = pikachu.BlockingConnection(connection_parameters)
channel = connection.channel()

channel.queue_declare(queue=QUEUE, durable=True)
channel.queue_declare(queue=REQUEST_QUEUE, durable=True)
channel.basic_qos(prefetch_count=1)

print(f"[*] Waiting for messages on {QUEUE}. CTRL+C to exit")

def callback(ch, method, properties, body):
  try:
    message = json.loads(body.decode())
    print(f" [x] received: {message}")
    local_path = message["local_path"]
    remote_path = message["remote_path"]
    request_id = message.get("request_id")

    bucket.upload_csv(local_path=local_path, remote_path=remote_path)

    message = {
      "remote_path": remote_path,
      "request_id": request_id,
    }

    ch.basic_publish(
      exchange='',
      routing_key=REQUEST_QUEUE,
      body=json.dumps(message).encode(),
      properties=pikachu.BasicProperties(delivery_mode=2)
    )

    print(f" [x] Process job sent: {message}")
    webhook.post(request_id=request_id, service=SERVICE, stage=STAGE , level="INFO", message=f"FILE UPLOADED TO BUCKET: {remote_path}")

    ch.basic_ack(delivery_tag=method.delivery_tag)
  except Exception as error:
    print(f"error: {error}")
    webhook.post(request_id=request_id, service=SERVICE, stage=STAGE , level="ERROR", message=str(error))
    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

channel.basic_consume(
  queue=QUEUE,
  on_message_callback=callback,
  auto_ack=False)

channel.start_consuming()