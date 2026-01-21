import os
import pika as pikachu
import json

from modules.normalizer import normalize_csv
from modules.weather_api import fetch_daily_temps
from modules.csv_enrichment import enrich_csv_with_weather
import modules.webhook_api as webhook
from dotenv import load_dotenv

load_dotenv()

QUEUE: str = 'csv.downloaded'
REQUEST_QUEUE: str = 'csv.transfer.request'
AMQ_HOST: str = os.getenv('AMQ_HOST')

SERVICE: str = 'DATA PROCESSOR'

# OPEN-METEO API
DEFAULT_LAT = 38.75
DEFAULT_LON = -9.125
DEFAULT_TZ = "Europe/Lisbon"

MAPPER_PATH = "product_map.json"
YEAR = 2026

def process_csv(file_path: str, normalized_path: str, enriched_path: str, xml_out_path: str, request_id: str | None):
    min_d, max_d = normalize_csv(file_path, normalized_path, YEAR)

    weather_map = fetch_daily_temps(
        latitude=DEFAULT_LAT,
        longitude=DEFAULT_LON,
        start_date=min_d,
        end_date=max_d,
        timezone=DEFAULT_TZ,
    )

    enrich_csv_with_weather(
        normalized_path=normalized_path,
        enriched_path=enriched_path,
        weather_map=weather_map,
        latitude=DEFAULT_LAT,
        longitude=DEFAULT_LON,
        weather_source="open-meteo",
    )

    print(f"[+] done request_id={request_id} xml={xml_out_path}")

connection_parameters = pikachu.ConnectionParameters(host=AMQ_HOST)
connection = pikachu.BlockingConnection(parameters=connection_parameters)
channel = connection.channel()

channel.queue_declare(queue=QUEUE, durable=True)
channel.basic_qos(prefetch_count=1)

print(f"[*] Waiting for messages on {QUEUE}. CTRL+C to exit")

def callback(ch, method, properties, body):
  try:
    message = json.loads(body.decode())
    print(f" [x] received: {message}")

    file = message["file_path"]
    request_id = message.get("request_id")
    base, _ = file.split(".")

    normalized_path = f"{base}_normalized.csv"
    enriched_path = f"{base}_processed.csv"
    xml_out_path = f"{base}_mapped.xml"

    stage: str = 'INITIALIZED'

    process_csv(
       file,
       normalized_path,
       enriched_path,
       xml_out_path,
       request_id)

    stage = 'PROCESSED'
    message = {
      "file_path": enriched_path,
      "request_id": request_id,
    }
    
    ch.basic_publish(
      exchange='',
      routing_key=REQUEST_QUEUE,
      body=json.dumps(message).encode(),
      properties=pikachu.BasicProperties(delivery_mode=2)
    )
    print(f" [x] Transfer job sent: {message}")
    webhook.post(request_id=request_id, service=SERVICE, stage=stage , level="INFO", message=f"FILE PROCESSED: {enriched_path}")
    ch.basic_ack(delivery_tag=method.delivery_tag)

  except Exception as error:
    print(f"error: {error}")
    webhook.post(request_id=request_id, service=SERVICE, stage=stage , level="ERROR", message=str(error))
    ch.basic_nack(
      delivery_tag=method.delivery_tag,
      requeue=True)
    
channel.basic_consume(
  queue=QUEUE,
  on_message_callback=callback, auto_ack=False)

channel.start_consuming()