from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fastapi.testclient import TestClient
import unittest
import csv,io
from backend import api
from ingestion.pipeline import run

class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory=TemporaryDirectory()
        cls.out=Path(cls.directory.name)
        run(cls.out,date(2026,12,14),14)
        cls.patch=patch.object(api,"DATA",cls.out)
        cls.patch.start()
        cls.mode=patch.object(api,"MODE","parquet")
        cls.mode.start()
        cls.client=TestClient(api.app)
    @classmethod
    def tearDownClass(cls):
        cls.client.close(); cls.mode.stop(); cls.patch.stop(); cls.directory.cleanup()
    def test_health(self):
        self.assertEqual(self.client.get("/api/health").json()["storage"],"parquet")
    def test_analytics_structure(self):
        r=self.client.get("/api/analytics")
        self.assertEqual(r.status_code,200)
        d=r.json()
        self.assertEqual(len(d["daily"]),14)
        self.assertEqual(d["summary"]["developers"],24)
        self.assertTrue(d["synthetic"])
        self.assertEqual(len(d["teams"]),3)
    def test_team_filter(self):
        d=self.client.get("/api/analytics?team=Atlas").json()
        self.assertEqual(d["summary"]["developers"],8)
        self.assertEqual([t["name"] for t in d["teams"]],["Atlas"])
    def test_date_filter(self):
        d=self.client.get("/api/analytics?days=7").json()
        self.assertEqual(len(d["daily"]),7)
    def test_threshold_filter(self):
        low=self.client.get("/api/analytics?threshold=60").json()["summary"]["focusHours"]
        high=self.client.get("/api/analytics?threshold=120").json()["summary"]["focusHours"]
        self.assertGreater(low,high)
    def test_invalid_filters(self):
        for q in ("team=unknown","days=29","threshold=181","days=0"):
            self.assertEqual(self.client.get("/api/analytics?"+q).status_code,422)
    def test_csv_export(self):
        r=self.client.get("/api/export.csv?days=7&team=Nova")
        self.assertEqual(r.status_code,200)
        self.assertIn("attachment",r.headers["content-disposition"])
        rows=list(csv.DictReader(io.StringIO(r.text)))
        self.assertEqual(len(rows),7)
        self.assertNotIn("developer_id",r.text)
    def test_no_raw_employee_endpoint(self):
        d=self.client.get("/api/analytics").json()
        self.assertNotIn("developer_id",str(d))
    def test_missing_storage(self):
        with TemporaryDirectory() as temp:
            with patch.object(api,"DATA",Path(temp)):
                self.assertEqual(self.client.get("/api/health").status_code,503)
                self.assertEqual(self.client.get("/api/analytics").status_code,503)
    def test_storage_mode_invalid(self):
        with patch.object(api,"MODE","unknown"):
            self.assertEqual(self.client.get("/api/health").status_code,503)

if __name__=="__main__": unittest.main()
