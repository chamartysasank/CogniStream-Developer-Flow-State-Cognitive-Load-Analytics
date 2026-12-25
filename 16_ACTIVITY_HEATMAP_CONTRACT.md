# CogniStream — Activity Heatmap Contract

**Engineering reference:** 16 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- UTC hour buckets, weekday aggregation and visual interpretation.
- Verification boundary: Heat intensity shows observed coding hours, not utilization or employee presence.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `backend/analytics.py`
- `frontend/src/App.jsx`
- `tests/test_analytics.py`

## Engineering review and acceptance checks

### 1. Input
- **Implementation / plan:** Heatmap uses coding intervals after idle and switches are subtracted.
- **Verification action:** Inspect coding iteration.
- **Expected result:** Only remaining active intervals contribute.
- **If the check fails:** Compare with observed IDE hours.

### 2. Hour boundary
- **Implementation / plan:** Intervals are divided at each hour boundary.
- **Verification action:** Use a block spanning 09:30 to 10:30.
- **Expected result:** Each hour receives 30 minutes.
- **If the check fails:** Check boundary construction.

### 3. Weekday index
- **Implementation / plan:** The row is selected by UTC weekday.
- **Verification action:** Inspect cursor.weekday().
- **Expected result:** Monday maps to first row.
- **If the check fails:** Avoid local timezone assumptions.

### 4. Column range
- **Implementation / plan:** All 24 hours are represented.
- **Verification action:** Inspect HOURS and response.
- **Expected result:** The heatmap has 24 columns.
- **If the check fails:** Check client grid configuration.

### 5. Multiple people
- **Implementation / plan:** Durations are summed across selected cohort members.
- **Verification action:** Compare All and Atlas.
- **Expected result:** Team totals reflect selected population.
- **If the check fails:** Avoid interpreting as per-person hours.

### 6. Color mapping
- **Implementation / plan:** Cell opacity scales with the displayed maximum.
- **Verification action:** Inspect Heatmap component.
- **Expected result:** Higher values receive stronger color.
- **If the check fails:** Cross-filter colors are not fixed benchmarks.

### 7. Accessible value
- **Implementation / plan:** Cells include title and accessible label.
- **Verification action:** Hover or focus a cell.
- **Expected result:** The underlying hour value is displayed.
- **If the check fails:** Check mobile scroll and keyboard navigation.

### 8. Reconciliation
- **Implementation / plan:** Heatmap bucket hours sum to coding time subject to rounding.
- **Verification action:** Run the two-hour fixture test.
- **Expected result:** The total equals two hours.
- **If the check fails:** Investigate unexpected bucket loss.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Heat intensity shows observed coding hours, not utilization or employee presence.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
