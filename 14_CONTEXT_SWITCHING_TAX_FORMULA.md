# CogniStream — Context-Switching Tax Formula

**Engineering reference:** 14 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Numerator, denominator and interpretation of interruption share.
- Verification boundary: This is observed elapsed time, not estimated psychological recovery cost.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `backend/analytics.py`
- `tests/test_analytics.py`

## Engineering review and acceptance checks

### 1. Numerator
- **Implementation / plan:** Switch time is the union of recorded switch intervals excluding idle.
- **Verification action:** Inspect switch_intervals calculation.
- **Expected result:** Overlapping switches do not double count minutes.
- **If the check fails:** Review merge and subtraction.

### 2. Denominator
- **Implementation / plan:** Coding time plus observed switch time forms the observed total.
- **Verification action:** Inspect summarize().
- **Expected result:** Idle time is excluded from both terms.
- **If the check fails:** Avoid substituting calendar hours.

### 3. Formula
- **Implementation / plan:** Tax is 100 times switch minutes divided by observed total.
- **Verification action:** Calculate 30 switch minutes and 90 coding minutes.
- **Expected result:** The result is 25 percent.
- **If the check fails:** Confirm input units match.

### 4. Zero denominator
- **Implementation / plan:** Empty observed activity returns zero.
- **Verification action:** Run empty dataset test.
- **Expected result:** The API produces a numeric zero.
- **If the check fails:** Do not mistake zero for proof of no friction.

### 5. Daily aggregation
- **Implementation / plan:** Each day has its own ratio.
- **Verification action:** Inspect daily rows.
- **Expected result:** Daily metrics use that day's totals.
- **If the check fails:** Do not average percentages without weighting.

### 6. Team aggregation
- **Implementation / plan:** Team tax uses cohort-level summed minutes.
- **Verification action:** Compare selected team and all teams.
- **Expected result:** Overall ratio reflects aggregated totals.
- **If the check fails:** Avoid ranking individuals.

### 7. Sample
- **Implementation / plan:** The fixed 14-day sample has 317.47 switch hours and 1,918.15 coding hours.
- **Verification action:** Recalculate from the sample report.
- **Expected result:** Rounded tax is 14.2 percent.
- **If the check fails:** Account for displayed rounding.

### 8. Scenario boundary
- **Implementation / plan:** A simulated reduction changes assumed switch time.
- **Verification action:** Open Scenario lab.
- **Expected result:** Baseline values remain the observed data.
- **If the check fails:** Do not describe estimated recovery as proven gain.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: This is observed elapsed time, not estimated psychological recovery cost.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
