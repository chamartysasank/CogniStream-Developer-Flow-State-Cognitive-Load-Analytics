# CogniStream — Idempotency and Deduplication

**Engineering reference:** 07 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Repeatability across raw snapshots, Parquet and warehouse reads.
- Verification boundary: FINAL gives logical deduplication; physical storage compaction is separate.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `ingestion/pipeline.py`
- `warehouse/schema.sql`
- `warehouse/validate_embedded.py`

## Engineering review and acceptance checks

### 1. Stable source ID
- **Implementation / plan:** Generator IDs remain stable for a fixed range.
- **Verification action:** Compare two generated event lists.
- **Expected result:** Original IDs match and are unique.
- **If the check fails:** Inspect seed and event sequence.

### 2. Raw replacement
- **Implementation / plan:** Extraction overwrites source snapshots.
- **Verification action:** Run the same date window twice.
- **Expected result:** Raw file count does not accumulate.
- **If the check fails:** Check the output directory.

### 3. Validation order
- **Implementation / plan:** Rejected entries are removed before clean deduplication.
- **Verification action:** Trace transform().
- **Expected result:** Only valid rows enter the Polars frame.
- **If the check fails:** Distinguish rejection from duplicate count.

### 4. Duplicate fixtures
- **Implementation / plan:** The demo includes duplicate Slack and IDE records.
- **Verification action:** Run the fixed 28-day sample.
- **Expected result:** Two duplicates are removed.
- **If the check fails:** Review fixture injection on empty ranges.

### 5. Clean uniqueness
- **Implementation / plan:** Polars unique is keyed on event_id.
- **Verification action:** Compare height and n_unique.
- **Expected result:** Both counts match.
- **If the check fails:** Investigate conflicts in duplicate payloads.

### 6. Warehouse sort key
- **Implementation / plan:** ReplacingMergeTree uses team, timestamp and event_id.
- **Verification action:** Read schema.sql.
- **Expected result:** Repeat rows with unchanged keys can be collapsed.
- **If the check fails:** Changing key fields requires a migration policy.

### 7. Logical count
- **Implementation / plan:** Warehouse reads use FINAL.
- **Verification action:** Run the optional embedded validation.
- **Expected result:** Repeat-load FINAL count remains unchanged.
- **If the check fails:** Check query and insert keys.

### 8. Production concern
- **Implementation / plan:** Repeated window loads may accumulate physical parts before merges.
- **Verification action:** Inspect table parts during a future live test.
- **Expected result:** A baseline can quantify cost.
- **If the check fails:** Plan incremental ingestion rather than claiming exactly-once delivery.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: FINAL gives logical deduplication; physical storage compaction is separate.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
