from datetime import date,datetime,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock
import unittest
from ingestion.pipeline import run
from warehouse.clickhouse_store import load,select_window,latest,audit_latest

class WarehouseAdapterTests(unittest.TestCase):
    def test_load_calls_schema_and_inserts(self):
        with TemporaryDirectory() as temp:
            output=Path(temp);a=run(output,date(2026,12,14),1)
            db=MagicMock()
            with patch("warehouse.clickhouse_store.client",return_value=db):
                load(output)
            self.assertEqual(db.command.call_count,2)
            self.assertEqual(db.insert.call_count,2)
            event_args=db.insert.call_args_list[0].args
            self.assertEqual(event_args[0],"events")
            self.assertEqual(len(event_args[1]),a["clean"])
            db.close.assert_called_once()
    def test_select_uses_bound_team_and_window(self):
        db=MagicMock(); db.query.return_value.result_rows=[]
        self.assertEqual(select_window(db,date(2026,12,1),date(2026,12,14),"Atlas"),[])
        args=db.query.call_args
        self.assertIn("{team:String}",args.args[0])
        self.assertIn("FINAL",args.args[0])
        self.assertEqual(args.kwargs["parameters"]["team"],"Atlas")
        self.assertEqual(args.kwargs["parameters"]["stop"],"2026-12-15 00:00:00")
    def test_select_all_teams(self):
        db=MagicMock();db.query.return_value.result_rows=[]
        select_window(db,date(2026,12,1),date(2026,12,14),"All")
        self.assertNotIn("team",db.query.call_args.kwargs["parameters"])
    def test_latest_empty(self):
        db=MagicMock();db.query.return_value.result_rows=[(0,datetime(1970,1,1,tzinfo=timezone.utc))]
        self.assertIsNone(latest(db))
    def test_audit_latest_decodes_json(self):
        db=MagicMock();db.query.return_value.result_rows=[('{"clean":42}',)]
        self.assertEqual(audit_latest(db)["clean"],42)

if __name__=="__main__":unittest.main()
