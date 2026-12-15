"""Synthetic developer event API; never accesses real employee data."""
import json
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

SOURCES = ('github', 'slack', 'jira', 'ide')

def events(source):
    if source not in SOURCES:
        raise ValueError('Unknown source')
    base = datetime(2026, 12, 14, 9, tzinfo=timezone.utc)
    schedule = {
        'ide': [(0, 'coding_started'), (43, 'coding_paused'), (49, 'coding_resumed'), (150, 'coding_ended')],
        'slack': [(42, 'notification_received'), (43, 'notification_opened')],
        'github': [(80, 'commit_created'), (110, 'ci_build_completed')],
        'jira': [(160, 'ticket_updated')],
    }
    return [{'event_id': f'{source}-{dev}-{i}', 'developer_id': f'DEV-{dev:03}', 'team_id': f'TEAM-{(dev-1)//3+1}', 'source': source, 'event_type': kind, 'timestamp': (base+timedelta(minutes=minute+dev)).isoformat(), 'synthetic': True} for dev in range(1,7) for i,(minute,kind) in enumerate(schedule[source])]

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        source = urlparse(self.path).path.strip('/')
        if source not in SOURCES:
            self.send_error(404); return
        payload = json.dumps({'events': events(source)}).encode()
        self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload)

if __name__ == '__main__':
    print('Synthetic API: http://127.0.0.1:8765', flush=True)
    ThreadingHTTPServer(('127.0.0.1',8765), Handler).serve_forever()
