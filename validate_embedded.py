"""Optional: validate the warehouse SQL using an embedded ClickHouse engine.

Install chdb separately. This checks SQL and query results, NOT the live HTTP
client or Docker-based ClickHouse server.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date,timedelta
import json
import polars as pl
from chdb.session import Session
from ingestion.pipeline import DATA
from backend.analytics import calculate

def main():
    frame=pl.read_parquet(DATA/"events.parquet")
    audit=json.loads((DATA/"audit.json").read_text())
    end=date.fromisoformat(audit.get("window_end",audit["last_date"]))
    start=end-timedelta(days=13)
    with TemporaryDirectory() as temp:
        s=Session(temp)
        try:
            for sql in Path(__file__).with_name("schema.sql").read_text().split(";"):
                if sql.strip():
                    s.query(sql)
            # chdb's isolated local engine reads the already-clean Parquet data.
            # Quote the local path as a SQL string literal.
            path=str((DATA/"events.parquet").resolve()).replace("\\","\\\\").replace("'","\\'")
            stmt="INSERT INTO events SELECT event_id,developer_id,team_id,source,event_type,timestamp,duration_seconds,category,related_event_id,synthetic FROM file('"+path+"','Parquet')"
            s.query(stmt)
            first=int(str(s.query("SELECT count() FROM events FINAL","CSV")).strip())
            s.query(stmt)
            after=int(str(s.query("SELECT count() FROM events FINAL","CSV")).strip())
            assert first==after==frame.height,(first,after,frame.height)
            print("Warehouse rows after first and repeat load:",first,after)
            where=f"synthetic AND team_id='Atlas' AND timestamp >= toDateTime64('{start} 00:00:00',6,'UTC') AND timestamp < toDateTime64('{end+timedelta(days=1)} 00:00:00',6,'UTC')"
            count=int(str(s.query("SELECT count() FROM events FINAL WHERE "+where,"CSV")).strip())
            expected=frame.filter((pl.col("team_id")=="Atlas")&(pl.col("timestamp").dt.date()>=start)&(pl.col("timestamp").dt.date()<=end)).height
            assert count==expected
            print("Filtered Atlas event count, SQL = Polars:",count)
            print("Query plan:\n",s.query("EXPLAIN indexes=1 SELECT count() FROM events FINAL WHERE "+where,"TSV"))
        finally:
            s.close()

if __name__=="__main__":main()
