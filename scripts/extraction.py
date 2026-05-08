import requests
from requests.auth import HTTPBasicAuth
import os
import time
import logging
import zipfile
import io
from datetime import datetime, timedelta
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('gbif_extraction.log'), 
        logging.StreamHandler()
    ]
)

load_dotenv()

GBIF_USERNAME = os.getenv('GBIF_USERNAME')
GBIF_EMAIL = os.getenv('GBIF_EMAIL')
GBIF_PASSWORD = os.getenv('GBIF_PASSWORD')
GBIF_START_YEAR = os.getenv('GBIF_START_YEAR')
GBIF_END_YEAR = os.getenv('GBIF_END_YEAR')

def request_birds_be():
    logging.info(f"Starting extraction from {GBIF_START_YEAR} to {GBIF_END_YEAR}")

    url = 'https://api.gbif.org/v1/occurrence/download/request'

    query = {
        "creator": GBIF_USERNAME,
        "notificationAddresses": [GBIF_EMAIL],
        "sendNotification": True,
        "format": "SIMPLE_PARQUET",
        "predicate": {
            "type": "and",
            "predicates": [
                {"type": "equals", "key": "COUNTRY", "value": "BE"},
                {"type": "equals", "key": "TAXON_KEY", "value": "212"},
                {"type": "equals", "key": "HAS_COORDINATE", "value": "true"},
                {"type": "greaterThanOrEquals", "key": "YEAR", "value": f"{GBIF_START_YEAR}"},
                {"type": "lessThanOrEquals", "key": "YEAR", "value": f"{GBIF_END_YEAR}"}           
            ]
        },
    }
    try:
        response = requests.post(url, auth=HTTPBasicAuth(GBIF_USERNAME, GBIF_PASSWORD), json=query)
        response.raise_for_status()
        download_key = response.text
        logging.info(f"Download key received: {download_key}")
        return download_key
    except requests.exceptions.RequestException as e:
        logging.error(f"Error requesting download: {e}")
        return None

def monitor_download(download_key):
    logging.info(f"Monitoring download: {download_key}")
    if not download_key:
        logging.error("No download key received")
        return None
    
    url = f"https://api.gbif.org/v1/occurrence/download/{download_key}"
    while True:
        try:
            response = requests.get(url)
            data = response.json()
            status = data.get('status')
            status = 'QUEUED' if status == 'PREPARING' else status # preparing means queued (for clarity)

            logging.info(f"Download status: {status}")

            if status == 'SUCCEEDED':
                logging.info("Download link ready")
                return data.get('downloadLink')
            elif status in ['FAILED', 'CANCELLED']:
                logging.error(f"Download failed: {data.get('error')}")
                return None

            time.sleep(10)

        except Exception as e:
            logging.error(f"Error monitoring download: {e}")
            time.sleep(10)

def download_data(download_link):
    logging.info(f"Downloading data from: {download_link}")
    if not download_link:
        logging.error("No download link received")
        return None
    
    output_dir = 'data/bronze/gbif_birds_raw'
    os.makedirs('data/bronze/gbif_birds_raw', exist_ok=True)
    logging.info(f"Downloading data to: ./data/bronze/gbif_birds_raw")

    try:
        temp_zip = "temp_gbif_download.zip"
        response = requests.get(download_link, stream=True)
        response.raise_for_status()

        with open(temp_zip, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        logging.info(f"Downloaded to temp zip file: {temp_zip}")

        with zipfile.ZipFile(temp_zip, 'r') as zip_ref:
            zip_ref.extractall(output_dir)
            logging.info(f"Extracted to: {output_dir}")
        
        os.remove(temp_zip)
        logging.info(f"Removed temp zip file: {temp_zip}")
        return output_dir

    except Exception as e:
        logging.error(f"Error downloading data: {e}")
        return None

def run_extraction():
    download_key = request_birds_be()
    if download_key:
        download_link = monitor_download(download_key)
        if download_link:
            download_data(download_link)

if __name__ == "__main__":
    key = request_birds_be()
    if key:
       download_link = monitor_download(key)
       if download_link:
          download_data(download_link)