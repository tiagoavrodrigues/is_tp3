import os
import pika as pikachu
import json
import modules.supabase_database as supabase_db
import modules.webhook_api as webhook
from dotenv import load_dotenv

load_dotenv()

QUEUE: str = 'xml.insert.request'
AMQ_HOST: str = os.getenv('AMQ_HOST')

JSON_MAP: str = 'product_map.json'
SERVICE: str = 'XML DATABASE INSERTION'
STAGE: str = 'INSERT'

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


    
    with open(JSON_MAP, "r", encoding="utf-8") as f:
      mapper_version = json.load(f)
    with open(file_path, "r", encoding="utf-8") as f:
      xml_document = f.read()

    print(f"[+] done request_id={request_id}")
    result = supabase_db.save(mapper_version=mapper_version, xml_document=xml_document, request_id=request_id)

    webhook.post(request_id=request_id, service=SERVICE, stage=STAGE , level="INFO", message=f"SAVED DOCUMENT WITH ID: {result}")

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