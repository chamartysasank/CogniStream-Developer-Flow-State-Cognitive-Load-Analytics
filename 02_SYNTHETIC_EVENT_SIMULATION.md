# CogniStream — Synthetic Event Simulation

**Engineering reference:** 02 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Reproducibility and interpretation of simulated developer activity.
- Verification boundary: Patterns are designed scenarios, not evidence about real employees.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `ingestion/simulator.py`
- `tests/test_pipeline.py`

## Engineering review and acceptance checks

### 1. Cohort design
- **Implementation / plan:** Atlas, Nova and Orbit each have eight synthetic developers.
- **Verification action:** Inspect the team profile constants.
- **Expected result:** The simulator defines 24 pseudonymous identities.
- **If the check fails:** Review identifiers before changing profile size.

### 2. Deterministic seeds
- **Implementation / plan:** A stable hash seeds every developer-day.
- **Verification action:** Generate the same fixed range twice.
- **Expected result:** The generated event lists are identical.
- **If the check fails:** Check seed inputs and generator version.

### 3. Calendar
- **Implementation / plan:** Weekend dates do not generate working activity.
- **Verification action:** Run a one-day Sunday fixture.
- **Expected result:** The clean dataset is empty.
- **If the check fails:** Do not interpret weekends as data loss.

### 4. IDE activity
- **Implementation / plan:** Coding is emitted as adjacent heartbeat intervals.
- **Verification action:** Inspect two consecutive active rows.
- **Expected result:** Their end and start timestamps touch.
- **If the check fails:** Review interval construction.

### 5. Notification receipt
- **Implementation / plan:** A notification can appear during active coding.
- **Verification action:** Find a Slack receipt inside an IDE interval.
- **Expected result:** The receipt need not have a matching switch.
- **If the check fails:** Do not split coding merely on receipt.

### 6. Interruption profile
- **Implementation / plan:** Teams differ in simulated CI/CD interruption probabilities.
- **Verification action:** Read TEAM_PROFILES.
- **Expected result:** Team differences originate in designed assumptions.
- **If the check fails:** Do not generalize the results.

### 7. Stable IDs
- **Implementation / plan:** Events use deterministic identifiers based on date and person.
- **Verification action:** Check uniqueness of a generated list.
- **Expected result:** Each original event has a unique ID.
- **If the check fails:** Review sequence increments.

### 8. Date window
- **Implementation / plan:** The default pipeline generates 28 calendar days ending yesterday UTC.
- **Verification action:** Pass --end 2026-12-16 --days 28.
- **Expected result:** The requested window is reproducible.
- **If the check fails:** Inspect the extraction manifest.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Patterns are designed scenarios, not evidence about real employees.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
