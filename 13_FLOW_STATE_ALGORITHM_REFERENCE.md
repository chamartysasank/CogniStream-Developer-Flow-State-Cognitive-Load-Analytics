# CogniStream — Flow-State Algorithm Reference

**Engineering reference:** 13 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Continuous coding intervals and deep-focus classification.
- Verification boundary: Focus is an observed behavioral proxy, not a cognitive diagnosis.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `backend/analytics.py`
- `tests/test_analytics.py`

## Engineering review and acceptance checks

### 1. Grouping
- **Implementation / plan:** Events are grouped by developer, team and UTC day.
- **Verification action:** Inspect calculate().
- **Expected result:** Separate developers never merge intervals.
- **If the check fails:** Check group keys.

### 2. Interval construction
- **Implementation / plan:** IDE duration creates a start-end pair.
- **Verification action:** Review span().
- **Expected result:** A 60-minute event covers exactly one hour.
- **If the check fails:** Check duration units.

### 3. Merge operation
- **Implementation / plan:** Touching and overlapping active intervals are unioned.
- **Verification action:** Run adjacent-heartbeat test.
- **Expected result:** Two touching 45-minute intervals qualify as 90 minutes.
- **If the check fails:** Inspect sort and comparison logic.

### 4. Idle removal
- **Implementation / plan:** Idle intervals are subtracted from coding.
- **Verification action:** Run idle exclusion test.
- **Expected result:** Idle time does not inflate active time.
- **If the check fails:** Review subtraction behavior.

### 5. Switch removal
- **Implementation / plan:** Observed context switches split continuous activity.
- **Verification action:** Run overlapping switch test.
- **Expected result:** Intervals interrupted by a switch are split.
- **If the check fails:** Do not count simultaneous time twice.

### 6. Threshold
- **Implementation / plan:** A block qualifies at or above configured minutes.
- **Verification action:** Run the boundary test at 89, 90 and 91 minutes.
- **Expected result:** 90 and 91 qualify at the default threshold.
- **If the check fails:** Check equality condition.

### 7. Aggregation
- **Implementation / plan:** Deep focus hours sum qualifying blocks.
- **Verification action:** Compare focus and coding hours.
- **Expected result:** Focus hours never exceed coding hours.
- **If the check fails:** Investigate invalid overlaps.

### 8. Empty case
- **Implementation / plan:** No qualifying intervals gives zero metric.
- **Verification action:** Run the empty dataset test.
- **Expected result:** No division error occurs.
- **If the check fails:** Show zero rather than invented observations.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Focus is an observed behavioral proxy, not a cognitive diagnosis.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
