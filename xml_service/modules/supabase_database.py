import os

from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

url: str = os.getenv('SUPABASE_URL')
key: str = os.getenv('SUPABASE_KEY')
s_key: str = os.getenv('SUPABASE_SECRET_KEY')
table: str = os.getenv('TABLE')

BUCKET: str = 'is'
FILE: str = 'products.csv'
supabase: Client = create_client(url, key)
s_supabase: Client = create_client(url, s_key)

def save(xml_document, mapper_version, request_id) -> str:
  try:
    response = (
        s_supabase
        .table(table)
        .insert({
            "xml_document": xml_document,
            "mapper_version": mapper_version,
            "request_id": request_id
        })
        .execute()
    )
    return response.data[0]["id"]

  except Exception as error:
      raise RuntimeError(error)
