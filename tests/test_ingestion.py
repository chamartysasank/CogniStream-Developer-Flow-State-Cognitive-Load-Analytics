import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from datetime import datetime
from mock_api import Handler, SOURCES, events
from extract import extract

class IngestionTests(unittest.TestCase):
    def test_unique_ids_and_utc(self):
        rows = [row for source in SOURCES for row in events(source)]
        self.assertEqual(len(rows), len({row['event_id'] for row in rows}))
        self.assertTrue(all(datetime.fromisoformat(row['timestamp']).utcoffset().total_seconds()==0 for row in rows))
    def test_reproducible(self):
        self.assertEqual(events('ide'), events('ide'))
    def test_http_extraction(self):
        server = ThreadingHTTPServer(('127.0.0.1',0), Handler)
        worker = threading.Thread(target=server.serve_forever, daemon=True); worker.start()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                counts = extract(f'http://127.0.0.1:{server.server_port}', Path(tmp))
                self.assertEqual(sum(counts.values()),54)
                self.assertEqual(len(json.loads((Path(tmp)/'ide.json').read_text())),24)
                self.assertEqual(counts,extract(f'http://127.0.0.1:{server.server_port}',Path(tmp)))
        finally:
            server.shutdown(); server.server_close(); worker.join()
