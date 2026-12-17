from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from urllib.error import HTTPError
import json
import unittest
import polars as pl
from ingestion.simulator import generate,source_payloads,SOURCES
from ingestion.mock_api import mock_server
from ingestion.pipeline import extract,transform,normalize,run

DAY=date(2026,12,14)
class PipelineTests(unittest.TestCase):
    def test_deterministic_ids(self):
        rows=generate(DAY,3)
        self.assertEqual(rows,generate(DAY,3))
        self.assertEqual(len(rows),len({x["event_id"] for x in rows}))
    def test_source_formats_differ(self):
        p=source_payloads(generate(DAY,1))
        self.assertIn("created_at",p["github"][0])
        self.assertIn("ts",p["slack"][0])
        self.assertIn("seconds",p["ide"][0])
        self.assertIn("issue_event_id",p["jira"][0])
    def test_http_sources_and_invalid_endpoint(self):
        with mock_server(DAY,1) as base:
            for source in SOURCES:
                with urlopen(f"{base}/{source}") as r:
                    self.assertEqual(json.load(r)["source"],source)
            with self.assertRaises(HTTPError):
                urlopen(f"{base}/unknown")
    def test_clean_reconciliation_and_parquet_types(self):
        with TemporaryDirectory() as directory:
            out=Path(directory); a=run(out,DAY,3)
            f=pl.read_parquet(out/"events.parquet")
            self.assertEqual(a["duplicates"],2)
            self.assertEqual(a["rejected"],1)
            self.assertEqual(a["raw"],a["clean"]+2+1)
            self.assertEqual(f.height,a["clean"])
            self.assertEqual(f["event_id"].n_unique(),f.height)
            self.assertEqual(str(f.schema["timestamp"]),"Datetime(time_unit='us', time_zone='UTC')")
    def test_repeat_extraction_is_idempotent(self):
        with TemporaryDirectory() as directory:
            out=Path(directory); a=run(out,DAY,3)
            f=pl.read_parquet(out/"events.parquet")
            b=run(out,DAY,3)
            self.assertEqual(a["clean"],b["clean"])
            self.assertTrue(f.equals(pl.read_parquet(out/"events.parquet")))
    def test_real_data_not_accepted(self):
        raw=source_payloads(generate(DAY,1))["ide"][0]
        with self.assertRaises(ValueError):
            normalize("ide",dict(raw,synthetic=False))
    def test_naive_timestamp_rejected(self):
        raw=source_payloads(generate(DAY,1))["ide"][0]
        with self.assertRaises(ValueError):
            normalize("ide",dict(raw,timestamp="2026-12-14T09:00:00"))
    def test_negative_duration_rejected(self):
        raw=source_payloads(generate(DAY,1))["ide"][0]
        with self.assertRaises(ValueError):
            normalize("ide",dict(raw,seconds=-1))
    def test_cross_midnight_interval_rejected(self):
        raw=source_payloads(generate(DAY,1))["ide"][0]
        with self.assertRaises(ValueError):
            normalize("ide",dict(raw,timestamp="2026-12-14T23:59:00+00:00",seconds=3600))
    def test_weekend_empty(self):
        with TemporaryDirectory() as directory:
            a=run(Path(directory),date(2026,12,13),1)
            self.assertEqual(a["clean"],0)
            self.assertEqual(a["raw"],0)

if __name__=="__main__": unittest.main()
