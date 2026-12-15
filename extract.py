"""Extract all mock API sources into local JSON snapshots."""
import json
from pathlib import Path
from urllib.request import urlopen
from mock_api import SOURCES

def extract(base='http://127.0.0.1:8765', output=Path('data/raw')):
    output.mkdir(parents=True, exist_ok=True)
    counts = {}
    for source in SOURCES:
        with urlopen(f'{base}/{source}', timeout=10) as response:
            rows = json.load(response)['events']
        if any(row['source'] != source or not row['synthetic'] for row in rows):
            raise ValueError(f'Unexpected source or data provenance: {source}')
        target = output / f'{source}.json'
        temp = target.with_suffix('.tmp')
        temp.write_text(json.dumps(rows, indent=2), encoding='utf-8')
        temp.replace(target)
        counts[source] = len(rows)
    return counts

if __name__ == '__main__':
    print(extract())
