"""Optional ClickHouse adapter. Uses parameter-bound time/cohort filters."""
import os
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import polars as pl
import clickhouse_connect
from ingestion.pipeline import COLUMNS, DATA

def client():
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST","127.0.0.1"),
        port=int(os.getenv("CLICKHOUSE_PORT","8123")),
        username=os.getenv("CLICKHOUSE_USER","cognistream"),
        password=os.getenv("CLICKHOUSE_PASSWORD","cogni_local_demo"),
        database=os.getenv("CLICKHOUSE_DATABASE","cognistream"),
        connect_timeout=8,send_receive_timeout=30,
    )

def load(output=DATA):
    db=client()
    try:
        for sql in Path(__file__).with_name("schema.sql").read_text().split(";"):
            if sql.strip():
                db.command(sql)
        frame=pl.read_parquet(Path(output)/"events.parquet")
        if frame.height:
            db.insert("events",frame.select(COLUMNS).rows(),column_names=COLUMNS)
        audit=json.loads((Path(output)/"audit.json").read_text())
        db.insert("pipeline_runs",[[datetime.fromisoformat(audit["run_at"]),json.dumps(audit)]],column_names=["run_at","audit_json"])
    finally:
        db.close()

def latest(db):
    count,stamp=db.query("SELECT count(), max(timestamp) FROM events FINAL WHERE synthetic").result_rows[0]
    return stamp.date() if count else None

def select_window(db,start,end,team):
    query="SELECT "+",".join(COLUMNS)+" FROM events FINAL WHERE synthetic AND timestamp >= toDateTime64({start:String},6,'UTC') AND timestamp < toDateTime64({stop:String},6,'UTC')"
    params={"start":start.isoformat()+" 00:00:00",
            "stop":(end+timedelta(days=1)).isoformat()+" 00:00:00"}
    if team!="All":
        query+=" AND team_id = {team:String}"
        params["team"]=team
    return [dict(zip(COLUMNS,row)) for row in db.query(query,parameters=params).result_rows]

def audit_latest(db):
    result=db.query("SELECT audit_json FROM pipeline_runs ORDER BY run_at DESC LIMIT 1").result_rows
    return json.loads(result[0][0]) if result else {}
