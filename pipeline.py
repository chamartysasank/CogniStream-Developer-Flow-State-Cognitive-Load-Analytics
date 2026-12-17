"""Extract source JSON over HTTP, validate with Polars, publish Parquet and audit metadata."""
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
from urllib.request import urlopen
import argparse
import json
import os
from collections import Counter
import polars as pl
from .simulator import SOURCES, TEAMS
from .mock_api import mock_server

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.getenv("COGNI_DATA_DIR",str(ROOT / "data")))
UTC = timezone.utc
MAPPING = {
    "github": ("id","actor","org","created_at","kind"),
    "jira": ("issue_event_id","assignee","project","updated","action"),
    "slack": ("event_id","user","team","ts","type"),
    "ide": ("id","user_id","team_id","timestamp","activity"),
}
KINDS = {
    "github": {"commit_created","ci_build_completed"},
    "jira": {"ticket_updated"},
    "slack": {"notification_received","notification_opened"},
    "ide": {"ide_active","ide_context_switch","ide_idle"},
}
COLUMNS = ["event_id","developer_id","team_id","source","event_type","timestamp","duration_seconds","category","related_event_id","synthetic"]
SCHEMA = dict(event_id=pl.String,developer_id=pl.String,team_id=pl.String,source=pl.String,event_type=pl.String,
              timestamp=pl.Datetime("us","UTC"),duration_seconds=pl.Int64,category=pl.String,
              related_event_id=pl.String,synthetic=pl.Boolean)

def atomic_json(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(obj,indent=2),encoding="utf-8")
    temp.replace(path)

def extract(output=DATA, end=None, days=28, base=None):
    end = end or datetime.now(UTC).date()-timedelta(days=1)
    output=Path(output)
    def fetch(url):
        counts={}
        for source in SOURCES:
            with urlopen(f"{url}/{source}",timeout=30) as response:
                payload=json.load(response)
            if payload.get("source")!=source or not isinstance(payload.get("events"),list):
                raise ValueError(f"Invalid {source} payload")
            atomic_json(output/"raw"/f"{source}.json",payload)
            counts[source]=len(payload["events"])
        atomic_json(output/"extraction.json",{"window_start":(end-timedelta(days=days-1)).isoformat(),"window_end":end.isoformat(),"requested_days":days})
        return counts
    if base:
        # Only intended for the local mock server.
        return fetch(base)
    with mock_server(end,days) as url:
        return fetch(url)

def normalize(source, raw):
    if raw.get("synthetic") is not True:
        raise ValueError("non-synthetic data not permitted")
    eid,dev,team,stamp,kind=(raw[k] for k in MAPPING[source])
    if not all(isinstance(v,str) and v.strip() for v in (eid,dev,team,stamp,kind)):
        raise ValueError("missing identifier or timestamp")
    if team not in TEAMS or kind not in KINDS[source]:
        raise ValueError("invalid team or event type")
    ts=datetime.fromisoformat(stamp)
    if ts.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    ts=ts.astimezone(UTC)
    duration=raw.get("seconds",0) if source=="ide" else 0
    if type(duration) is not int or not (0<=duration<=12*3600):
        raise ValueError("bad duration")
    if source=="ide" and (duration==0 or (ts+timedelta(seconds=duration)-timedelta(microseconds=1)).date()!=ts.date()):
        raise ValueError("invalid or cross-midnight IDE interval")
    category=raw.get("category","")
    related=raw.get("related_event_id","")
    if not isinstance(category,str) or not isinstance(related,str):
        raise ValueError("bad category or link")
    return dict(zip(COLUMNS,(eid,dev,team,source,kind,ts,duration,category,related,True)))

def transform(output=DATA):
    output=Path(output)
    rows,rejected=[],[]
    raw_counts=Counter()
    for source in SOURCES:
        payload=json.loads((output/"raw"/f"{source}.json").read_text(encoding="utf-8"))
        for index,raw in enumerate(payload["events"]):
            raw_counts[source]+=1
            try:
                rows.append(normalize(source,raw))
            except (ValueError,KeyError,TypeError,AttributeError,OverflowError) as exc:
                rejected.append({"source":source,"raw_index":index,"reason":str(exc)})
    frame=pl.DataFrame(rows,schema=SCHEMA)
    frame=frame.sort(["source","event_id","timestamp"]).unique(subset=["event_id"],keep="first",maintain_order=True).sort(["timestamp","event_id"])
    clean_counts={r["source"]:r["len"] for r in frame.group_by("source").len().to_dicts()}
    raw_total=sum(raw_counts.values())
    duplicates=len(rows)-frame.height
    audit={
        "run_at":datetime.now(UTC).isoformat(),"raw":raw_total,"clean":frame.height,
        "duplicates":duplicates,"rejected":len(rejected),"synthetic":True,
        "quality_pct":round(100*frame.height/raw_total,2) if raw_total else 0,
        "sources":[{"source":s,"raw":raw_counts[s],"clean":clean_counts.get(s,0)} for s in SOURCES],
        "first_date":str(frame["timestamp"].min().date()) if frame.height else None,
        "last_date":str(frame["timestamp"].max().date()) if frame.height else None,
    }
    manifest=output/"extraction.json"
    if manifest.exists():
        audit.update(json.loads(manifest.read_text(encoding="utf-8")))
    output.mkdir(parents=True,exist_ok=True)
    temp=output/"events.tmp.parquet"
    frame.write_parquet(temp)
    temp.replace(output/"events.parquet")
    atomic_json(output/"rejected.json",rejected)
    atomic_json(output/"audit.json",audit)
    return audit

def run(output=DATA,end=None,days=28,warehouse=False):
    extract(output,end,days)
    audit=transform(output)
    if warehouse:
        from warehouse.clickhouse_store import load
        load(Path(output))
    return audit

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days",type=int,default=28)
    parser.add_argument("--end",type=date.fromisoformat,help="inclusive UTC date")
    parser.add_argument("--warehouse",action="store_true")
    args=parser.parse_args()
    print(json.dumps(run(end=args.end,days=args.days,warehouse=args.warehouse),indent=2))
