# CogniStream — System Architecture Review

**Engineering reference:** 01 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Current design and its local/full-mode boundaries.
- Verification boundary: Full deployment is unverified; component boundaries are implemented.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `README.md`
- `docs/TECHNICAL_ARCHITECTURE.md`
- `backend/api.py`
- `docker-compose.yml`

## Engineering review and acceptance checks

### 1. Source layer
- **Implementation / plan:** Four mock HTTP endpoints represent GitHub, Jira, Slack and IDE activity.
- **Verification action:** Run the pipeline and inspect raw snapshots.
- **Expected result:** Four source-shaped JSON files are written.
- **If the check fails:** Check the source registry and endpoint response.

### 2. Extraction boundary
- **Implementation / plan:** Python retrieves payloads over a loopback HTTP server.
- **Verification action:** Compare request paths and output filenames.
- **Expected result:** Each source maps to one snapshot.
- **If the check fails:** Check extraction exceptions before transformation.

### 3. Transformation
- **Implementation / plan:** Polars builds typed normalized records.
- **Verification action:** Inspect the Parquet schema.
- **Expected result:** UTC timestamps and integer durations are present.
- **If the check fails:** Review validators and schema construction.

### 4. Local storage
- **Implementation / plan:** Parquet is the default launch mode.
- **Verification action:** Open Data operations after START_LOCAL.bat.
- **Expected result:** The storage label reports Parquet.
- **If the check fails:** Check COGNI_STORAGE and the data directory.

### 5. Warehouse
- **Implementation / plan:** ClickHouse adapter targets a columnar event table.
- **Verification action:** Inspect schema.sql and the adapter.
- **Expected result:** Team and time predicates are supported.
- **If the check fails:** Run live warehouse checks separately.

### 6. Orchestration
- **Implementation / plan:** Airflow connects extract, normalize and publish tasks.
- **Verification action:** Open the DAG definition.
- **Expected result:** Task dependencies follow the data flow.
- **If the check fails:** Check import errors and task logs.

### 7. API boundary
- **Implementation / plan:** FastAPI exposes aggregate metrics and CSV export.
- **Verification action:** Inspect /docs and health endpoint.
- **Expected result:** The backend serves filtered team statistics.
- **If the check fails:** Check storage readiness and request validation.

### 8. Presentation
- **Implementation / plan:** React consumes API data and Tremor renders charts.
- **Verification action:** Open Overview and change the team.
- **Expected result:** The displayed summary updates.
- **If the check fails:** Inspect the browser network and API response.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Full deployment is unverified; component boundaries are implemented.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
