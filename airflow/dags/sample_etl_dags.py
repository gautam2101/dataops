
import logging
import pendulum

from datetime import timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

logger = logging.getLogger(__name__)


def extract():
    logger.info("Extracting source data")
    return {"records": 1000}


def transform_success():
    logger.info("Data transformation completed")


def transform_failure():
    logger.error("Data quality validation failed")
    raise ValueError(
        "Simulated data quality failure: customer_id contains NULL values"
    )


def load_success():
    logger.info("Data loaded successfully")


def load_failure():
    logger.error("Database connection timed out")
    raise TimeoutError(
        "Simulated database connection timeout"
    )


default_args = {
    "owner": "dataops",
    "retries": 1,
    "retry_delay": timedelta(seconds=30),
}


def create_etl_dag(dag_id, transform_func, load_func):

    with DAG(
        dag_id=dag_id,
        default_args=default_args,
        start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
        schedule=None,
        catchup=False,
        tags=["dataops", "etl", "testing"],
    ) as dag:

        extract_task = PythonOperator(
            task_id="extract",
            python_callable=extract,
        )

        transform_task = PythonOperator(
            task_id="transform",
            python_callable=transform_func,
        )

        load_task = PythonOperator(
            task_id="load",
            python_callable=load_func,
        )

        extract_task >> transform_task >> load_task

    return dag


orders_etl = create_etl_dag(
    "orders_etl",
    transform_success,
    load_success,
)

customer_etl = create_etl_dag(
    "customer_etl",
    transform_failure,
    load_success,
)

payment_etl = create_etl_dag(
    "payment_etl",
    transform_success,
    load_failure,
)
