# CogniStream — Polars Data Validation

**Engineering reference:** 06 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Record cleaning, typed schema and input rejection.
- Verification boundary: Validation uses Python adapters with Polars table operations; no external quality framework.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `ingestion/pipeline.py`
- `tests/test_pipeline.py`

## Engineering review and acceptance checks

### 1. Required identifiers
- **Implementation / plan:** Normalization rejects blank or missing required strings.
- **Verification action:** Try an empty event_id.
- **Expected result:** The record is rejected.
- **If the check fails:** Inspect the rejected log.

### 2. Source event allowlist
- **Implementation / plan:** Event types must match the originating source.
- **Verification action:** Use an IDE event kind in a GitHub payload.
- **Expected result:** The type fails validation.
- **If the check fails:** Review mapping and allowed kinds.

### 3. Duration type
- **Implementation / plan:** IDE duration must be an integer in the allowed range.
- **Verification action:** Use a negative or noninteger seconds value.
- **Expected result:** The validator rejects it.
- **If the check fails:** Review source adapter data types.

### 4. Time validation
- **Implementation / plan:** Malformed and naive timestamps fail.
- **Verification action:** Run the negative timestamp tests.
- **Expected result:** Invalid timestamps do not reach Parquet.
- **If the check fails:** Capture reason without exposing raw private content.

### 5. Provenance check
- **Implementation / plan:** Only synthetic records are supported.
- **Verification action:** Change synthetic to false in an isolated fixture.
- **Expected result:** Normalization fails.
- **If the check fails:** Do not disable the check for live data.

### 6. Typed frame
- **Implementation / plan:** Polars constructs records against a declared schema.
- **Verification action:** Inspect SCHEMA and Parquet column types.
- **Expected result:** Every accepted column follows the contract.
- **If the check fails:** Check nulls and type inconsistencies.

### 7. Stable sorting
- **Implementation / plan:** The clean frame is sorted and deduplicated.
- **Verification action:** Run a fixed date twice.
- **Expected result:** Both normalized frames are equal.
- **If the check fails:** Investigate nondeterministic inputs.

### 8. Rejection evidence
- **Implementation / plan:** The pipeline writes source, index and error reason.
- **Verification action:** Open rejected.json after extraction.
- **Expected result:** The intentional malformed fixture appears.
- **If the check fails:** Compare audit rejected count.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Validation uses Python adapters with Polars table operations; no external quality framework.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
