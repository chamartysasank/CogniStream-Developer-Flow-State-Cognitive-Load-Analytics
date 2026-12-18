# Technical architecture and metric contract

## Purpose
CogniStream is a local synthetic-data prototype for process improvement in software engineering teams.
The primary problem is identifying interruption-related friction rather than comparing output counts.

## Source ingestion
- Four source-specific mock HTTP endpoints return GitHub, Slack, Jira and IDE-shaped payloads.
- Source schemas intentionally differ to demonstrate normalization.
- The simulator generates 24 pseudonymous developers, across Atlas, Nova and Orbit.
- A deterministic hash seeds each developer-day so repeat runs of a fixed range reproduce the same events.
- Weekends have no generated work activity.
- Distinct IDE active intervals, idle intervals and context switches are recorded.
- Slack notifications can arrive during active coding without being opened or causing a switch.
- CI/CD-linked interruptions and different team workload patterns are simulated, not discovered from real logs.
- Each raw source receives a JSON snapshot. A manifest records the requested calendar window.
- Two duplicate events and one invalid timestamp are injected in nonempty demo snapshots as quality-test fixtures.

## Unified schema

| Column | Type | Meaning |
|---|---|---|
| event_id | string | Stable globally unique event identifier |
| developer_id | string | Synthetic pseudonymous developer identifier; never returned by aggregate API |
| team_id | string | Synthetic cohort |
| source | string | github / slack / jira / ide |
| event_type | string | Valid source-specific event type |
| timestamp | UTC datetime | Occurrence timestamp |
| duration_seconds | integer | Observed interval duration for IDE activity, idle or switch; otherwise zero |
| category | string | Synthetic interruption or source event category |
| related_event_id | string | Optional explicit synthetic link to another event |
| synthetic | boolean | Required true; real data rejected by this prototype |

## Validation and publication
Polars builds the typed table, sorts and deduplicates by event_id. The Python source adapters enforce
timezone-aware timestamps, known event types, allowed cohorts, and interval duration limits.
IDE intervals crossing midnight are rejected rather than silently assigned to the wrong date.
Rejected records are summarized into a rejection log. Reconcile:
`raw = clean + duplicates + rejected`. Last-run data are published as Parquet plus audit metadata.
Files are replaced individually; local prototype publication is not a multi-file transaction.

## Warehouse
ClickHouse ReplacingMergeTree uses monthly timestamp partitions and the sorting key
(team_id, timestamp, event_id). This supports team/time predicates and stable-key deduplication.
`FINAL` is used for exact reads when background merges have not completed. That can have a cost;
benchmark before production use. The demo reloads a bounded 28-day window each day, while the
warehouse retains older events. A production approach should implement incremental loading,
retention, partition management, concurrency control and query benchmarking. No throughput SLA is claimed.

## Flow-state logic
For each developer, team and UTC day:
1. Merge overlapping or exactly adjacent IDE active intervals.
2. Merge observed interruption intervals and remove idle time.
3. Subtract idle and interruption intervals from coding activity.
4. Compute the durations of remaining continuous coding blocks.
5. Classify a block as deep focus when its duration meets the threshold (default 90 minutes).
6. Sum deep focus time, coding time, block count and merged interruption episodes.
7. Aggregate by cohort and calendar day. Do not expose individual developer records.

Overlapping interruptions are unioned. Elapsed minutes are attributed chronologically to one trigger
to prevent double counting. Explicit event links to a Slack receipt or Jira update within five minutes
are required for linked categories. A meeting marker can represent a meeting; otherwise classification
is Other / unlinked. A link expresses an association in this synthetic data, not causal proof.

## Metric equations
- Context-switching tax = 100 × observed interruption minutes / (coding minutes + interruption minutes).
- Focus share = 100 × deep focus minutes / coding minutes.
- Focus blocks = count of continuous coding intervals at or above the threshold.
- Notification volume = count of Slack notification_received records.
- Matched notifications = explicitly linked distinct receipt IDs associated with observed switches.
- Acceptance rate = 100 × valid, deduplicated records / raw records.
- Scenario reclaimable time = selected reduction fraction × CI/CD-linked interruption hours.
- Scenario tax assumes reclaimed interruption time becomes coding time; the observed total stays fixed.
- Empty denominators produce zero, not a divide-by-zero error.
- Scenario values do not predict real cognitive load, deep focus gains or productivity improvements.

## Backend
GET /api/health: storage readiness.
GET /api/analytics?team=All&days=14&threshold=90: aggregate dashboard JSON.
GET /api/export.csv: daily aggregates for the same filters.
GET /docs: FastAPI OpenAPI interface.
Team, period and threshold arguments are validated. ClickHouse filter parameters are bound separately.
The API binds to 127.0.0.1, has no individual-record endpoint, and is a local demo, not a production service.

## Frontend
React controls page navigation and filter state. API results supply every KPI and chart.
Tremor cards, area charts, bar charts, donut charts and progress bars render analytical data.
The custom heatmap segments active time into UTC hour buckets across weekdays.
The scenario lab applies explicit arithmetic to aggregate hours, not a trained ML model.

## Airflow orchestration
The daily DAG runs at 03:00 UTC with catchup disabled and one active run at a time.
It executes extract_mock_apis → normalize_polars → publish_warehouse.
The transform verifies counts; tasks retry twice. Docker full mode publishes to ClickHouse.
A local DAG test can publish to Parquet using COGNI_DAG_STORAGE=parquet.
