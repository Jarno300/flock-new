from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

sys.path.append('/opt/airflow')

from scripts.extraction import run_extraction
from scripts.transformation_silver import create_silver_layer
from scripts.transformation_gold import create_gold_layer

default_args = {
    'owner': 'airflow',
    'start_date': datetime(2026, 5, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5)
}

with DAG(
    'bird_pipeline',
    default_args=default_args,
    schedule=None,
    catchup=False
) as dag:

    extraction_task = PythonOperator(task_id='bronze_task', python_callable=run_extraction)
    silver_task = PythonOperator(task_id='silver_task', python_callable=create_silver_layer)
    gold_task = PythonOperator(task_id='gold_task', python_callable=create_gold_layer)

    extraction_task >> silver_task >> gold_task