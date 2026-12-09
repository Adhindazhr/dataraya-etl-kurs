from datetime import datetime, timedelta
import os
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator

# Impor fungsi dari subfolder etl_structure
from etl_structure.extract import extract_kurs_v2
from etl_structure.transform import transform_kurs_v2
from etl_structure.load import load_kurs_v2

# Direktori staging sementara saat dijalankan di Airflow (Linux/WSL2)
STAGING_DIR = "/tmp/etl_kurs_v2"
os.makedirs(STAGING_DIR, exist_ok=True)

RAW_FILE = os.path.join(STAGING_DIR, "raw_kurs_v2.json")
CLEAN_FILE = os.path.join(STAGING_DIR, "clean_kurs_v2.csv")

default_args = {
    "owner": "kelompok_etl",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="etl_kurs_14hari_frankfurter_v2",
    default_args=default_args,
    description="Pipeline ETL Kurs Mata Uang 14 Hari Terakhir (Frankfurter API v2)",
    schedule="0 16 * * *",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["etl", "kurs", "frankfurter-v2"],
) as dag:

    task_extract = PythonOperator(
        task_id="extract_frankfurter_v2",
        python_callable=extract_kurs_v2,
        op_kwargs={"output_path": RAW_FILE},
    )

    task_transform = PythonOperator(
        task_id="transform_pandas_14hari",
        python_callable=transform_kurs_v2,
        op_kwargs={"input_path": RAW_FILE, "output_path": CLEAN_FILE},
    )

    task_load = PythonOperator(
        task_id="load_to_mariadb",
        python_callable=load_kurs_v2,
        op_kwargs={"input_path": CLEAN_FILE},
    )

    # Urutan eksekusi: Extract -> Transform -> Load
    task_extract >> task_transform >> task_load