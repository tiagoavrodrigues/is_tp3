import os
import pika as pikachu
import json
from modules.validator import validate
import modules.webhook_api as webhook
from dotenv import load_dotenv

load_dotenv()

QUEUE: str = 'xml.validate.request'
REQUEST_QUEUE: str = 'xml.insert.request'
AMQ_HOST: str = os.getenv('AMQ_HOST')

SCHEMA: str = 'products.xsd'
OUTPUT_XML: str = 'products.xml'

SERVICE: str = 'XML VALIDATION'
STAGE: str = 'VALIDATE'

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

    result: bool = validate(xml_file=file_path, xml_schema=SCHEMA)

    print(f"[+] done request_id={request_id}")

    message = {
      "file_path": file_path,
      "request_id": request_id,
    }

    if result:
      
      ch.basic_publish(
        exchange='',
        routing_key=REQUEST_QUEUE,
        body=json.dumps(message).encode(),
        properties=pikachu.BasicProperties(delivery_mode=2)
      )
      print(f" [x] Insert job sent: {message}")
    else:
      print(f" [x] File did not pass xml validation, skipping Database insertion")
    webhook.post(request_id=request_id, service=SERVICE, stage=STAGE , level="INFO", message=f"VALIDATION RESULT: {result}")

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