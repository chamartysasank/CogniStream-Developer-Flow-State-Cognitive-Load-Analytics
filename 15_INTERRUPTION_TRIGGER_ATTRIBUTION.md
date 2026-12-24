# CogniStream — Interruption Trigger Attribution

**Engineering reference:** 15 of 30
**Documentation revision:** 20 December 2026
**Application baseline:** Complete Project release, verified locally on 17 December 2026.

## Purpose and scope
- Validating explicit event relationships and preventing causal overclaims.
- Verification boundary: Association in synthetic data does not establish causal effects.
- All events and reported sample metrics are synthetic; this document is not a claim of new test execution.

## Source files to review
- `backend/analytics.py`
- `tests/test_analytics.py`

## Engineering review and acceptance checks

### 1. Observed switch
- **Implementation / plan:** IDE context-switch events are evidence of interval interruption in the fixture.
- **Verification action:** Inspect switch event type selection.
- **Expected result:** A notification by itself does not create a switch.
- **If the check fails:** Check source and type.

### 2. Explicit linkage
- **Implementation / plan:** related_event_id connects a switch to a source event.
- **Verification action:** Inspect trigger_for().
- **Expected result:** The link is required for receipt-based attribution.
- **If the check fails:** Keep unlinked events unclassified.

### 3. Timing
- **Implementation / plan:** A linked receipt or Jira update must be at or before the switch within five minutes.
- **Verification action:** Run the late-trigger test.
- **Expected result:** A late or stale link becomes unclassified.
- **If the check fails:** Review UTC subtraction.

### 4. Person and team
- **Implementation / plan:** The linked event must match developer and cohort.
- **Verification action:** Run cross-person test.
- **Expected result:** Cross-person links are rejected.
- **If the check fails:** Check IDs and team relation.

### 5. CI/CD label
- **Implementation / plan:** Slack receipts with category CI/CD can match switch events.
- **Verification action:** Run explicit link test.
- **Expected result:** The matched interruption is categorized CI/CD.
- **If the check fails:** Do not infer category from timing alone.

### 6. Jira link
- **Implementation / plan:** A linked ticket_updated event may support Jira category.
- **Verification action:** Run Jira trigger test.
- **Expected result:** The switch is categorized Jira.
- **If the check fails:** Check the source and event kind.

### 7. Meeting marker
- **Implementation / plan:** An explicit meeting marker can be classified as Meeting.
- **Verification action:** Inspect fallback rule.
- **Expected result:** The meeting label does not require a Slack link.
- **If the check fails:** Do not infer real meetings.

### 8. Overlap
- **Implementation / plan:** Chronological available spans determine attribution minutes.
- **Verification action:** Run overlap test.
- **Expected result:** Attributed hours reconcile to total switch time within rounding.
- **If the check fails:** Investigate any duplicate allocation.

## Review record (complete after running the checks)
- [ ] Inspect the referenced implementation files and relevant tests.
- [ ] Run applicable checks against the current project or document why they cannot run.
- [ ] Capture actual outputs, date window and storage mode in the review notes.
- [ ] Record any failures or discrepancies and identify the next corrective action.
- [ ] Mark planned improvements and unavailable integrations as unverified rather than completed.

## Acceptance and maintenance
- Accept this component only when its applicable expected results are observed.
- Preserve the following boundary in demonstrations: Association in synthetic data does not establish causal effects.
- Update this reference when implementation details or verified outcomes change.
- Keep generated logs, credentials, raw data and virtual environments out of source commits.
