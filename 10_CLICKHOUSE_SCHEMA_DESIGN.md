# CogniStream — ClickHouse Schema Design

**Engineering reference:** 10 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Columnar schema, sort keys and partitioning.
- Verification boundary: Embedded SQL validation passed; live server execution remains unverified.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `warehouse/schema.sql`
- `warehouse/clickhouse_store.py`

## Engineering review and acceptance checks

### 1. Events table
- **Implementation / plan:** The schema stores normalized event rows.
- **Verification action:** Read CREATE TABLE events.
- **Expected result:** Ten fields match the pipeline contract.
- **If the check fails:** Compare COLUMNS before schema changes.

### 2. Table engine
- **Implementation / plan:** ReplacingMergeTree supports replacement by sorting key.
- **Verification action:** Read ENGINE clause.
- **Expected result:** The engine is explicitly declared.
- **If the check fails:** Do not treat it as a uniqueness constraint.

### 3. Partition key
- **Implementation / plan:** Monthly partitions derive from timestamp.
- **Verification action:** Inspect PARTITION BY.
- **Expected result:** toYYYYMM(timestamp) controls grouping.
- **If the check fails:** Review retention needs before altering.

### 4. Sorting key
- **Implementation / plan:** team_id, timestamp and event_id form the key.
- **Verification action:** Inspect ORDER BY.
- **Expected result:** Team and time are leading query fields.
- **If the check fails:** Benchmark before changing order.

### 5. Low cardinality
- **Implementation / plan:** Source, type, category and team use LowCardinality.
- **Verification action:** Inspect field declarations.
- **Expected result:** Repeated labels use that representation.
- **If the check fails:** Measure cardinality in real workloads.

### 6. Timestamp type
- **Implementation / plan:** DateTime64 uses six fractional digits and UTC.
- **Verification action:** Compare Polars timestamp schema.
- **Expected result:** Precision and time zone are compatible.
- **If the check fails:** Test live driver serialization.

### 7. Audit table
- **Implementation / plan:** pipeline_runs stores run_at and audit JSON.
- **Verification action:** Read the second DDL statement.
- **Expected result:** Run records are ordered by run_at.
- **If the check fails:** Plan retention separately.

### 8. Schema validation
- **Implementation / plan:** The embedded engine accepted DDL and sample data.
- **Verification action:** Read validation report.
- **Expected result:** 13,024 unique rows were returned by FINAL.
- **If the check fails:** Repeat on the selected server version.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Embedded SQL validation passed; live server execution remains unverified.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
