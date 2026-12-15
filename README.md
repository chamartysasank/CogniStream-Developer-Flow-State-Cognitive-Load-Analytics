# CogniStream — Week 1 ingestion starter

This small runnable learning checkpoint implements four synthetic HTTP endpoints and an extraction script. It is not the full Week 1 deliverable: Airflow scheduling and React/Tremor scaffolding are still pending. No real developer data is collected.

## Run on Windows (Python 3.11, no external libraries)

In a terminal in this folder:

```powershell
py -3.11 mock_api.py
```

Keep that terminal open. In a second terminal in the same folder:

```powershell
py -3.11 extract.py
```

Inspect `data/raw/` for four JSON snapshots (54 events across six synthetic developers). Re-running replaces each source snapshot rather than appending duplicates. This is a fixed illustrative fixture, not a realistic month-long dataset.

## Tests

```powershell
py -3.11 -m unittest discover -s tests -v
```

The tests check stable IDs, UTC timestamps, repeatability and HTTP extraction. The next checkpoint will introduce source-specific raw payloads, daily partitions, Airflow scheduling and UI scaffolding.

## Privacy

Only synthetic IDs and event metadata are included. Notification arrival is not evidence of interruption; opening and IDE pause/resume are separate events. No private message contents or source code are collected.
