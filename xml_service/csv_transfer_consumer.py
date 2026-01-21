import os
import pika as pikachu
import json
from modules.transfer_csv import transfer_processed_csv
import modules.webhook_api as webhook
from dotenv import load_dotenv

load_dotenv()

QUEUE: str = 'csv.transfer.request'
REQUEST_QUEUE: str = 'csv.convert.request'
AMQ_HOST: str = os.getenv('AMQ_HOST')

SERVICE: str = 'CSV TRANSFER'
STAGE: str = 'DOWNLOAD'

connection_parameters = pikachu.ConnectionParameters(host=AMQ_HOST)
connection = pikachu.BlockingConnection(connection_parameters)
channel = connection.channel()

channel.queue_declare(queue=QUEUE, durable=True)
channel.basic_qos(prefetch_count=1)

print(f"[*] Waiting for messages on {QUEUE}. CTRL+C to exit")

def callback(ch, method, properties, body):
  try:
    message = json.loads(body.decode())
    print(f" [x] received: {message}")
    file_path = message["file_path"]
    request_id = message.get("request_id")

    transfer_processed_csv(file_path=file_path)

    print(f"[+] done request_id={request_id}")

    message = {
      "file_path": file_path,
      "request_id": request_id,
    }

    ch.basic_publish(
      exchange='',
      routing_key=REQUEST_QUEUE,
      body=json.dumps(message).encode(),
      properties=pikachu.BasicProperties(delivery_mode=2)
    )

    print(f" [x] Convert job sent: {message}")
    webhook.post(request_id=request_id, service=SERVICE, stage=STAGE , level="INFO", message=f"FILE DOWNLOADED: {file_path}")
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