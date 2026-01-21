import os
from dotenv import load_dotenv
import requests

load_dotenv()

webhook_url: str = os.getenv('WEBHOOK_LOG_URL')


def post(request_id, service, stage, level="INFO", message="NO MESSAGE SET"):
  log_payload = {
    "request_id": request_id,
    "service": service,
    "stage": stage,
    "level": level,
    "message": message,
  }

  requests.post(webhook_url, json=log_payload, timeout=5)