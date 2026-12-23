# CogniStream — Warehouse Query and Index Review

**Engineering reference:** 11 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Filtered queries, parameter binding and index inspection.
- Verification boundary: No production throughput or latency benchmark exists.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `warehouse/clickhouse_store.py`
- `docs/verification/clickhouse_embedded_query_plan.txt`

## Engineering review and acceptance checks

### 1. Projection
- **Implementation / plan:** SELECT explicitly lists normalized COLUMNS.
- **Verification action:** Inspect select_window().
- **Expected result:** Returned rows map to declared keys.
- **If the check fails:** Avoid unnecessary properties.

### 2. Synthetic filter
- **Implementation / plan:** Warehouse reads only rows marked synthetic.
- **Verification action:** Review the WHERE clause.
- **Expected result:** The demo excludes nonsynthetic rows.
- **If the check fails:** Keep the provenance guard.

### 3. Start bound
- **Implementation / plan:** Start timestamp uses an inclusive comparison.
- **Verification action:** Inspect parameter construction.
- **Expected result:** Events at midnight on start date are eligible.
- **If the check fails:** Test UTC conversion.

### 4. Stop bound
- **Implementation / plan:** Stop timestamp is next-day midnight, exclusive.
- **Verification action:** Read the bound parameter test.
- **Expected result:** The last selected date is included.
- **If the check fails:** Check off-by-one mistakes.

### 5. Team filter
- **Implementation / plan:** A parameter-bound predicate is added for a chosen team.
- **Verification action:** Read test_warehouse.py.
- **Expected result:** The query has a bound team value.
- **If the check fails:** Do not concatenate user input into SQL.

### 6. All teams
- **Implementation / plan:** All removes the team predicate.
- **Verification action:** Inspect the unit test.
- **Expected result:** No team parameter is sent.
- **If the check fails:** Verify all cohorts aggregate correctly.

### 7. Exact reads
- **Implementation / plan:** FINAL is used for replacement-aware querying.
- **Verification action:** Inspect query text.
- **Expected result:** Logical deduplicated rows are returned.
- **If the check fails:** Measure FINAL overhead before production.

### 8. Query plan
- **Implementation / plan:** Embedded EXPLAIN reports partition and primary-key conditions.
- **Verification action:** Read the saved plan.
- **Expected result:** Time/team predicates appear in index conditions.
- **If the check fails:** Repeat with real server data volume.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: No production throughput or latency benchmark exists.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
