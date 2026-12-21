# CogniStream — UTC Timestamp and Interval Policy

**Engineering reference:** 05 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Temporal normalization and correct interval arithmetic.
- Verification boundary: Cross-midnight intervals are rejected; production splitting is not implemented.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `ingestion/pipeline.py`
- `backend/analytics.py`
- `tests/test_pipeline.py`

## Engineering review and acceptance checks

### 1. Timezone parsing
- **Implementation / plan:** Timestamp strings require an explicit timezone.
- **Verification action:** Construct a naive ISO timestamp fixture.
- **Expected result:** Validation rejects the row.
- **If the check fails:** Check original source time zone.

### 2. UTC conversion
- **Implementation / plan:** Valid timestamps are converted to UTC.
- **Verification action:** Compare equivalent offset and UTC fixtures.
- **Expected result:** The normalized instant is equivalent.
- **If the check fails:** Do not compare local wall-clock strings.

### 3. Storage precision
- **Implementation / plan:** Polars uses microsecond-aware UTC datetime.
- **Verification action:** Inspect events.parquet schema.
- **Expected result:** The timestamp column has us and UTC.
- **If the check fails:** Match warehouse precision.

### 4. Day grouping
- **Implementation / plan:** Metrics group events by UTC date.
- **Verification action:** Check daily trend labels.
- **Expected result:** Dates are expressed in UTC.
- **If the check fails:** Clarify display time zone to reviewers.

### 5. Interval end
- **Implementation / plan:** IDE end is computed from timestamp plus duration_seconds.
- **Verification action:** Calculate a one-hour fixture manually.
- **Expected result:** The endpoint is one hour after start.
- **If the check fails:** Review seconds/minutes conversion.

### 6. Midnight boundary
- **Implementation / plan:** An IDE interval may end exactly at midnight but cannot extend into another date.
- **Verification action:** Run the cross-midnight test.
- **Expected result:** Crossing the boundary is rejected.
- **If the check fails:** Consider explicit date splitting in future.

### 7. Query window
- **Implementation / plan:** ClickHouse uses inclusive start and exclusive next-day stop.
- **Verification action:** Inspect select_window parameters.
- **Expected result:** The selected last date is included.
- **If the check fails:** Check off-by-one range errors.

### 8. Heatmap buckets
- **Implementation / plan:** Coding intervals are split at hourly UTC boundaries.
- **Verification action:** Review an interval spanning two hours.
- **Expected result:** Each hour gets only its covered duration.
- **If the check fails:** Check boundary arithmetic if totals differ.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Cross-midnight intervals are rejected; production splitting is not implemented.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
