"""Airflow 2.x DAG; each stage independently visible in the task graph."""
from datetime import datetime,timedelta,timezone
from airflow.decorators import dag,task
from airflow.operators.python import get_current_context
import os

@dag(
    dag_id="cognistream_daily",
    description="Daily synthetic developer activity ingestion into ClickHouse",
    start_date=datetime(2025,1,1,tzinfo=timezone.utc),
    schedule="0 3 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={"retries":2,"retry_delay":timedelta(minutes=2)},
    tags=["cognistream","synthetic","analytics"],
)
def cognistream():
    @task(task_id="extract_mock_apis")
    def extract_sources():
        from ingestion.pipeline import extract
        context=get_current_context()
        end=context["data_interval_end"].date()-timedelta(days=1)
        return extract(end=end,days=28)
    @task(task_id="normalize_polars")
    def normalize_sources(counts):
        from ingestion.pipeline import transform
        audit=transform()
        if audit["raw"]!=sum(counts.values()):
            raise RuntimeError("Extraction and transformation record counts differ")
        if audit["raw"]!=audit["clean"]+audit["rejected"]+audit["duplicates"]:
            raise RuntimeError("Record reconciliation failed")
        return audit
    @task(task_id="publish_warehouse")
    def publish(audit):
        mode=os.getenv("COGNI_DAG_STORAGE","clickhouse")
        if mode=="clickhouse":
            from warehouse.clickhouse_store import load
            load()
        elif mode!="parquet":
            raise ValueError("Unknown DAG storage")
        print(f"Published {audit['clean']} synthetic events to {mode}")
        return {"storage":mode,"clean":audit["clean"]}
    publish(normalize_sources(extract_sources()))
dag=cognistream()
