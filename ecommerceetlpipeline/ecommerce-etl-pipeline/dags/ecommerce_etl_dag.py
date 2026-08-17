"""Airflow DAG for E-commerce ETL Pipeline."""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

import sys
sys.path.insert(0, "/opt/airflow")

from src.pipeline import ETLPipeline
from src.logger import setup_logger
from src.config import get_config

logger = setup_logger(__name__)


def run_etl_pipeline(**context):
    """Run ETL pipeline."""
    logger.info("Running ETL Pipeline from Airflow")

    pipeline = ETLPipeline()
    result = pipeline.run(
        extract_orders=True,
        extract_customers=False,  # Not yet implemented
        extract_products=False,   # Not yet implemented
    )

    logger.info(f"Pipeline result: {result}")
    context["task_instance"].xcom_push(key="etl_result", value=result)

    return result


default_args = {
    "owner": "data-engineer",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
    "email_on_retry": False,
}

with DAG(
    dag_id="ecommerce_etl_pipeline",
    description="E-commerce Data ETL Pipeline",
    schedule_interval="0 1 * * *",  # Daily at 1 AM
    start_date=datetime(2024, 1, 1),
    catchup=False,
    default_args=default_args,
    tags=["data-engineering", "etl"],
) as dag:

    # Task 1: Run ETL Pipeline
    run_pipeline_task = PythonOperator(
        task_id="run_etl_pipeline",
        python_callable=run_etl_pipeline,
        provide_context=True,
    )

    run_pipeline_task
