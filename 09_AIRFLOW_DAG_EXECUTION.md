# CogniStream — Airflow DAG Execution

**Engineering reference:** 09 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Scheduled workflow, task graph and verification boundaries.
- Verification boundary: The recorded Airflow test published Parquet, not live ClickHouse.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `dags/cognistream_daily.py`
- `docs/verification/airflow_dag_local_result.txt`

## Engineering review and acceptance checks

### 1. DAG identity
- **Implementation / plan:** cognistream_daily is the declared DAG ID.
- **Verification action:** Inspect DAG definition.
- **Expected result:** The identifier matches the expected review target.
- **If the check fails:** Check imports if missing in UI.

### 2. Daily schedule
- **Implementation / plan:** Cron expression runs at 03:00 UTC.
- **Verification action:** Read schedule and start_date.
- **Expected result:** The run is daily with catchup disabled.
- **If the check fails:** Clarify logical date versus wall time.

### 3. Concurrency
- **Implementation / plan:** max_active_runs is one.
- **Verification action:** Inspect decorator arguments.
- **Expected result:** Only one active DAG run is configured.
- **If the check fails:** Do not infer cross-process locking.

### 4. Extraction task
- **Implementation / plan:** extract_mock_apis uses interval end minus one day.
- **Verification action:** Inspect task context logic.
- **Expected result:** A 28-day window is requested.
- **If the check fails:** Check logical date when results differ.

### 5. Transform task
- **Implementation / plan:** normalize_polars verifies extraction and reconciliation counts.
- **Verification action:** Inspect assertions.
- **Expected result:** Count mismatch raises RuntimeError.
- **If the check fails:** Review raw snapshots before retry.

### 6. Publish task
- **Implementation / plan:** publish_warehouse chooses storage via environment configuration.
- **Verification action:** Inspect COGNI_DAG_STORAGE.
- **Expected result:** Parquet or ClickHouse paths are explicit.
- **If the check fails:** Unknown mode raises an error.

### 7. Retries
- **Implementation / plan:** Two retries and a two-minute delay are configured.
- **Verification action:** Inspect default_args.
- **Expected result:** Retry configuration applies to tasks.
- **If the check fails:** Check logs rather than assuming recovery.

### 8. Evidence
- **Implementation / plan:** All three tasks succeeded in an actual local DAG test.
- **Verification action:** Read the packaged test output.
- **Expected result:** A success result is documented for Parquet mode.
- **If the check fails:** Verify scheduled container execution separately.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: The recorded Airflow test published Parquet, not live ClickHouse.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
