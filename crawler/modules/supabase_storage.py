import os

from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

url: str = os.getenv('SUPABASE_URL')
key: str = os.getenv('SUPABASE_KEY')
s_key: str = os.getenv('SUPABASE_SECRET_KEY')

BUCKET: str = 'is'
FILE: str = 'products.csv'
supabase: Client = create_client(url, key)
s_supabase: Client = create_client(url, s_key)

def download_csv(remote_path: str, local_path: str):
  data = supabase.storage.from_(BUCKET).download(remote_path)
  with open(local_path, 'wb') as file:
      file.write(data)

def upload_csv(local_path: str, remote_path: str):
  result = s_supabase.storage.from_(BUCKET).upload(path=remote_path, file=local_path, file_options={
     "content-type": "application/vnd.ms-excel",
     'upsert': 'true', 
  })
  print(result)
  