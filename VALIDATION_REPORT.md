# CogniStream — Verification report

**Validation date:** 17 December 2026  
**Data:** Fully synthetic; fixed-profile generator.  
**Environment:** Linux Python 3.12, Node.js 24.24, actual Airflow 2.10.5 and an embedded ClickHouse engine.
The ZIP includes Windows batch launchers; they have not been executed on a Windows machine.

## Results

| Component | Verification | Outcome |
|---|---|---|
| Mock HTTP API | Four local endpoints extracted; unknown endpoint rejected | Pass |
| Polars transformation | Typed Parquet, deduplication, timestamp validation, count reconciliation | Pass |
| Analytics | Adjacent intervals, threshold boundaries, idle removal, overlap prevention, trigger rules, empty data | Pass |
| FastAPI | Health, filters, validation, storage errors and downloadable aggregate CSV | Pass |
| Warehouse adapter | Mock client tests for schema, inserts, parameter binding and closing | Pass |
| Python test suite | 40 tests | Pass |
| Original starter | 3 tests, run from legacy/week1_starter | Pass |
| Airflow | Actual DAG test using Parquet publication, three tasks successful | Pass in local DAG mode |
| ClickHouse SQL | Embedded engine (chdb 4.5.1, ClickHouse core 26.11.1); schema, insert, FINAL dedup and query plan | Pass in embedded mode |
| React + Tremor | Production frontend build | Pass |
| Browser | All 7 pages, filters, scenario presets, CSV download and mobile navigation | Pass |
| Windows batch launch | Scripts created and reviewed | Not executed on Windows |
| Docker Compose & live ClickHouse HTTP | Docker unavailable in verification environment | Unverified; run on laptop |
| Real developer APIs | Not part of synthetic prototype | Not connected |

## Sample ingestion audit
Reproduce with `python -m ingestion.pipeline --end 2026-12-16 --days 28`.

- Raw records: 13,027
- Validated records: 13,024
- Duplicate records removed: 2
- Invalid timestamp records rejected: 1
- Acceptance rate: 99.98%
- 28 calendar days, including non-working weekends
- 24 synthetic developers across three teams

The duplicate and invalid events are deliberate test fixtures; this acceptance rate is not
evidence about the quality of actual employee data.

## Sample 14-day analytics
Using all three synthetic teams, a 90-minute threshold and the 3–16 December data window:
- Observed IDE time: 1,918.15 hours
- Deep focus time: 1,344.57 hours
- Focus share: 70.1%
- Recorded switch time: 317.47 hours
- Context-switching tax: 14.2%
- Merged interruption episodes: 720
- Deep focus blocks: 733
- CI/CD-linked interruption time: 171.42 hours (54.0% of all interruption time)

These values are example outputs, not independent findings. The normal launcher regenerates the
rolling date window, so later results can differ.

## Embedded warehouse verification
The verified schema accepted all 13,024 valid events. Repeating insertion produced the same
13,024-row count with FINAL. A 14-day Atlas filter returned 2,330 events in both the embedded
ClickHouse query and the reference Polars filtering operation. The EXPLAIN output shows timestamp
min-max/partition conditions and the team/timestamp primary key. See verification/clickhouse_embedded_query_plan.txt.
This is not a latency benchmark or a test of the exact Docker server version.

## Reproducing verification
- RUN_TESTS.bat runs the 40 locally reproducible Python tests.
- REBUILD_UI.bat builds the source UI when Node is installed.
- Optional browser verification: install playwright, run playwright install chromium, start the
  API and run `python tests/browser_smoke.py`.
- Optional embedded engine validation is described in FULL_INTEGRATION.md.
- To verify the live full stack, follow FULL_INTEGRATION.md, check the actual Airflow task logs,
  and confirm the dashboard is reading ClickHouse. Do not report unexecuted checks as passed.

## Known limitations
- The simulation deliberately creates recognizable team profiles and interruption patterns.
- Context-switching and focus-state are behavioral proxies, not psychological measurements.
- The what-if scenario estimates time reallocation under a chosen assumption, not causal benefit.
- The local prototype does not implement enterprise auth, RBAC or production privacy governance.
- The daily demo reloads a rolling snapshot; production deployments should use incremental
  extraction, atomic publication, warehouse retention and measured query performance.
- Docker-based integration, Windows execution and real APIs remain separate validation tasks.

## Clean-extract release check
- Extracted the release ZIP into a fresh directory.
- Created a clean Python 3.12 environment and installed requirements from scratch.
- Regenerated the sample data and reran all 40 tests successfully.
- Started the API and prebuilt UI from the extracted package, then reran the full browser smoke test.
- All seven pages, filters, scenario interaction, CSV download and mobile navigation passed again.
- Successfully resolved and downloaded binary Python dependencies for Windows x64 / CPython 3.12.
  This confirms wheel availability at validation time, not actual Windows execution.
