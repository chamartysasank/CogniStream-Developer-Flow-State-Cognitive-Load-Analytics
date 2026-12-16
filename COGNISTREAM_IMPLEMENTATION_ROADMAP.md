# CogniStream — Implementation and Delivery Roadmap

**Project:** Developer Flow-State & Cognitive Load Analytics  
**Phase:** Pre-implementation planning  
**Team:** 43 — Data Analytics  
**Planned effort:** 60–90 minutes per day

## 1. Business Goals
- Discover friction in engineering workflows rather than judging developers by output volume.
- Identify long periods of observable, uninterrupted IDE activity.
- Examine whether notifications, meetings and tool transitions coincide with interrupted focus.
- Provide engineering managers with actionable, aggregate insights.
- Treat flow-state and cognitive-load indicators as behavioral proxies, not clinical measurements.

## 2. Scope and Architecture
- Use synthetic GitHub, Jira, Slack and VS Code/ActivityWatch events for initial development.
- Develop independent Python extractors for each source.
- Schedule extraction, validation and loading using Apache Airflow.
- Normalize raw events using Polars.
- Store clean events and analytical aggregates in ClickHouse.
- Serve filtered aggregate metrics through FastAPI.
- Present metrics using a React and Tremor.js dashboard.
- Use Docker Compose to simplify local service setup where practical.
- Maintain local configuration templates without storing credentials.

## 3. Unified Event Contract
- event_id: stable identifier used for deduplication.
- developer_id: pseudonymous synthetic identifier.
- team_id: group identifier for aggregated reporting.
- source: github, jira, slack or ide.
- event_type: normalized event category.
- event_time: occurrence timestamp in UTC.
- duration_seconds: optional measured interval duration.
- session_id: optional identifier linking activity records.
- ingested_at: ingestion timestamp for pipeline monitoring.
- schema_version: version of the event contract.
- Retain only necessary structured metadata; exclude message bodies, code and keystrokes.

## 4. Week 1 — Ingestion and UI Foundation
- Inspect the existing ingestion starter and verify its setup instructions.
- Establish a reproducible Python virtual environment.
- Generate mock source payloads using a deterministic random seed.
- Separate raw event storage by source and extraction date.
- Create validation checks for missing fields, timestamps and unknown event types.
- Implement an Airflow DAG for daily extraction with retry configuration.
- Verify a manual DAG run before enabling scheduled execution.
- Scaffold the React project and configure compatible Tremor components.
- Add navigation, date filters and clearly labelled mock metric cards.
- Acceptance: demonstrate repeatable extraction, a successful DAG run and working UI scaffolding.

## 5. Week 2 — Data Modeling and Mid-Review
- Start a local ClickHouse service and verify connectivity.
- Define a MergeTree event table with time-oriented sorting and suitable partitions.
- Design a raw-to-clean Polars transformation pipeline.
- Normalize timestamps and reject malformed records.
- Deduplicate events before loading; verify repeat runs do not inflate totals.
- Load validated events and reconcile source, accepted and rejected counts.
- Implement commit count, notification count and observed IDE activity metrics.
- Inspect representative SQL queries and query plans.
- Record actual results and limitations for the mid-review.
- Acceptance: demonstrate Airflow execution, ClickHouse queries and rendered base metrics.

## 6. Week 3 — Flow-State and Friction Analytics
- Reconstruct observed coding intervals from IDE activity and idle events.
- Define a configurable uninterrupted coding threshold initially set at 90 minutes.
- Separate notification receipt from an observed context switch.
- Identify interruption clusters and likely triggers using time-window rules.
- Estimate context-switching tax using non-overlapping observed lost/recovery intervals.
- Document the denominator, assumptions and missing-data behavior for every metric.
- Compare notification-heavy and notification-light synthetic scenarios.
- Build a focus timeline, interruption breakdown and activity heatmap.
- Prototype notification-batching scenarios without suppressing urgent messages.
- Do not claim causal impact solely from temporal associations.
- Acceptance: validate calculations against manually constructed test scenarios.

## 7. Week 4 — Backend Integration and Final Delivery
- Develop FastAPI endpoints for summary metrics, focus trends and interruption categories.
- Validate date ranges, team filters and pagination parameters.
- Connect the dashboard to aggregated ClickHouse data through the backend.
- Add loading indicators, empty states and clear error messages.
- Protect credentials using environment variables and restrict database permissions.
- Apply team-level aggregation and suppress small cohorts where appropriate.
- Test API responses, analytics consistency and dashboard filters.
- Measure actual query latency using a documented test dataset.
- Prepare reproducible setup instructions and an architecture diagram.
- Acceptance: complete a live end-to-end demonstration and disclose unverified integrations.

## 8. Proposed Dashboard Modules
- Executive overview: focus time, interruptions and observed activity.
- Flow timeline: continuous coding blocks and context transitions.
- Friction analysis: notification categories and interruption timing.
- Activity heatmap: aggregate observed activity by weekday and hour.
- Scenario laboratory: compare illustrative notification policy alternatives.
- Pipeline health: ingestion counts, rejected events and recent job status.
- Metric definitions: explain calculations and interpretation limits.

## 9. Validation and Quality Checklist
- Confirm the same simulation seed produces repeatable results.
- Test malformed JSON, timezone conversion and missing fields.
- Test duplicate events and empty datasets.
- Test events in different arrival orders.
- Test coding intervals below, equal to and above the configured threshold.
- Test overlapping notifications and recovery intervals to prevent double counting.
- Compare Polars metrics against simple reference calculations.
- Confirm API filters return only the intended period and team.
- Label synthetic data throughout the dashboard and reports.
- Record failed tests and unresolved defects rather than reporting assumed success.

## 10. Tonight's Initial Work Session (60–90 Minutes)
- 10 minutes: review the existing starter, project folders and requirements.
- 15 minutes: set up the Python environment and install starter dependencies.
- 20 minutes: execute the mock extraction scripts and inspect sample events.
- 15 minutes: map each source to the unified event contract.
- 15 minutes: add or run meaningful extraction and validation tests.
- 10 minutes: record what ran successfully, any errors and tomorrow's priorities.
- If setup takes longer, prioritize a reproducible local extraction run before additional services.

## 11. Development and Documentation Practices
- Make a meaningful Git commit after a coherent implementation or documentation change.
- Use descriptive commit messages that reflect the work actually completed.
- Maintain a daily development log with commands, outcomes and blockers.
- Keep test evidence alongside the corresponding feature.
- Do not count planned features as implemented features.
- Request mentor confirmation before using real employee data or third-party API credentials.

## 12. Definition of Done
- Scheduled ingestion from all planned mock sources is reproducible.
- Clean events are stored in a unified ClickHouse schema.
- Flow and friction calculations are deterministic and tested.
- The dashboard receives aggregated metrics through FastAPI.
- Data limitations, privacy safeguards and metric assumptions are documented.
- The final demonstration explains the pipeline, analytical logic and business value.
- Any unavailable live integrations are explicitly identified as unverified.
