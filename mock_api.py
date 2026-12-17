"""Loopback HTTP mock adapters used by the daily extraction pipeline."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlparse
from datetime import date, timedelta
import json
from .simulator import generate, source_payloads

def make_server(payload, port=0):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            source = urlparse(self.path).path.strip("/")
            if source not in payload:
                self.send_error(404)
                return
            body = json.dumps({"source":source,"events":payload[source]}).encode()
            self.send_response(200)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *_):
            pass
    return ThreadingHTTPServer(("127.0.0.1",port),Handler)

@contextmanager
def mock_server(end, days=28):
    server = make_server(source_payloads(generate(end,days)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)

if __name__ == "__main__":
    server = make_server(source_payloads(generate(date.today()-timedelta(days=1))),8765)
    print("Mock GitHub/Jira/Slack/IDE API: http://127.0.0.1:8765",flush=True)
    server.serve_forever()
