# CogniStream — Unified Event Data Contract

**Engineering reference:** 04 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Field-level requirements across Python, Polars and ClickHouse.
- Verification boundary: Schema versioning and ingestion metadata per event are future improvements.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `ingestion/pipeline.py`
- `warehouse/schema.sql`
- `docs/TECHNICAL_ARCHITECTURE.md`

## Engineering review and acceptance checks

### 1. Primary identity
- **Implementation / plan:** event_id is a nonempty stable string.
- **Verification action:** Check the accepted event IDs for uniqueness.
- **Expected result:** The cleaned frame has one row per ID.
- **If the check fails:** Investigate duplicate source deliveries.

### 2. Pseudonym
- **Implementation / plan:** developer_id identifies a synthetic member.
- **Verification action:** Inspect the simulator and aggregate API output.
- **Expected result:** Raw records have IDs but aggregate API does not expose them.
- **If the check fails:** Review data minimization before extending the API.

### 3. Cohort
- **Implementation / plan:** team_id must belong to the supported simulated teams.
- **Verification action:** Try a record containing an unsupported team.
- **Expected result:** Normalization rejects it.
- **If the check fails:** Update the registry and tests together if expanding teams.

### 4. Source and kind
- **Implementation / plan:** source and event_type identify the originating event class.
- **Verification action:** Compare KINDS with mock payloads.
- **Expected result:** Only known source-specific event types pass.
- **If the check fails:** Quarantine unfamiliar kinds.

### 5. Timestamp
- **Implementation / plan:** timestamp is timezone-aware UTC datetime.
- **Verification action:** Inspect the Polars schema.
- **Expected result:** DateTime is normalized to UTC.
- **If the check fails:** Check naive or malformed timestamp rejection.

### 6. Duration
- **Implementation / plan:** duration_seconds is an integer, positive for IDE intervals.
- **Verification action:** Test a negative duration.
- **Expected result:** Validation rejects it.
- **If the check fails:** Do not silently coerce invalid duration.

### 7. Attribution fields
- **Implementation / plan:** category and related_event_id are strings, with empty values permitted.
- **Verification action:** Review an unlinked context switch.
- **Expected result:** The category and link remain distinct fields.
- **If the check fails:** Never invent a missing event relation.

### 8. Provenance
- **Implementation / plan:** synthetic must be true.
- **Verification action:** Attempt normalization with synthetic false.
- **Expected result:** A ValueError is raised.
- **If the check fails:** Keep real ingestion blocked until approved.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Schema versioning and ingestion metadata per event are future improvements.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
