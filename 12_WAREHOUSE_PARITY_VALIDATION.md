# CogniStream — Warehouse Parity Validation

**Engineering reference:** 12 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Cross-checking SQL and Polars on identical synthetic data.
- Verification boundary: Embedded engine version differs from Docker ClickHouse; HTTP transport is untested.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `warehouse/validate_embedded.py`
- `docs/VALIDATION_REPORT.md`

## Engineering review and acceptance checks

### 1. Fixed dataset
- **Implementation / plan:** The same generated Parquet file feeds both validation paths.
- **Verification action:** Run the fixed-date pipeline.
- **Expected result:** Both engines receive the same input rows.
- **If the check fails:** Do not compare different windows.

### 2. SQL DDL
- **Implementation / plan:** The embedded validation executes both CREATE TABLE statements.
- **Verification action:** Run the optional validator.
- **Expected result:** Tables are created without SQL errors.
- **If the check fails:** Inspect the exact error if execution fails.

### 3. First insert
- **Implementation / plan:** The validator inserts the clean Parquet records.
- **Verification action:** Read the reported first count.
- **Expected result:** Fixed sample has 13,024 rows.
- **If the check fails:** Compare the input frame height.

### 4. Repeat insert
- **Implementation / plan:** The same dataset is inserted a second time.
- **Verification action:** Read the repeat count.
- **Expected result:** FINAL still reports 13,024.
- **If the check fails:** Investigate key or duplicate issues.

### 5. Filtered sample
- **Implementation / plan:** Atlas within the selected 14 days is queried.
- **Verification action:** Read the reference filter.
- **Expected result:** The fixed sample count is 2,330.
- **If the check fails:** Check start and end dates.

### 6. Parity assertion
- **Implementation / plan:** Embedded SQL count is compared to Polars count.
- **Verification action:** Run the validator.
- **Expected result:** An assertion enforces count equality.
- **If the check fails:** Investigate type and predicate mismatches.

### 7. Explain evidence
- **Implementation / plan:** The validator prints an index query plan.
- **Verification action:** Inspect the saved plan.
- **Expected result:** Partition and primary key conditions are visible.
- **If the check fails:** Avoid treating it as a benchmark.

### 8. Live verification
- **Implementation / plan:** A Docker server test remains a separate procedure.
- **Verification action:** Use full-mode guide on the laptop.
- **Expected result:** Record real HTTP query results when available.
- **If the check fails:** Report transport issues honestly.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Embedded engine version differs from Docker ClickHouse; HTTP transport is untested.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
