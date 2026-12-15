# CogniStream — Complete Project Development Plan
**Domain:** Data Analytics and Engineering Productivity
**Status:** Planning and initial mock API prototype

## 1. Project Objective
- Build an analytics platform that identifies friction in developer workflows.
- Measure uninterrupted coding intervals rather than relying on commit counts alone.
- Identify context switches and potential interruption triggers across development tools.
- Provide actionable team-level insights for improving working conditions.
- Treat focus and cognitive load metrics as behavioral proxies, not psychological measurements.

## 2. Proposed Architecture
- Sources: mock GitHub, Slack, Jira and VS Code/ActivityWatch APIs.
- Orchestration: Apache Airflow for scheduled extraction and workflow retries.
- Processing: Python and Polars for validation, normalization and aggregation.
- Storage: ClickHouse for timestamped events and analytical queries.
- Backend: FastAPI for filtered and aggregated analytics endpoints.
- Frontend: React and Tremor.js for interactive dashboards.
- Local infrastructure: Docker containers and version-controlled configuration.

## 3. Week 1 — API Ingestion and UI Foundation
- Define a unified event schema with synthetic developer IDs and UTC timestamps.
- Develop mock source APIs and Python extraction scripts.
- Save source payloads as raw JSON and validate extraction completeness.
- Configure an Airflow DAG to schedule daily ingestion with retries.
- Initialize the React application and configure Tremor components.
- Create the dashboard navigation, theme and placeholder metric cards.
- Acceptance: demonstrate mock API extraction, DAG execution and UI scaffolding.

## 4. Week 2 — Data Modeling and Mid-Review
- Deploy ClickHouse locally and create timestamped event tables.
- Choose partitioning and sorting keys appropriate for time-range queries.
- Use Polars to normalize JSON, remove duplicates and validate required fields.
- Load processed events into ClickHouse using repeatable ingestion procedures.
- Build initial dashboard cards for commit counts and observed IDE activity time.
- Verify Airflow run logs and inspect representative ClickHouse query plans.
- Mid-review acceptance: demonstrate ingestion, database schema and rendered components.

## 5. Week 3 — Flow-State and Friction Analytics
- Reconstruct IDE activity intervals while excluding recorded idle periods.
- Identify uninterrupted coding blocks of at least 90 minutes as an initial rule.
- Distinguish notification receipt from observed context switches where possible.
- Estimate context-switching tax using non-overlapping interruption and recovery intervals.
- Attribute possible triggers without presenting correlation as proof of causation.
- Develop focus timelines, interruption breakdowns and activity heatmaps.
- Prototype a notification batching simulator that preserves urgent alerts.
- Acceptance: verify analytics against synthetic scenarios with known expected outcomes.

## 6. Week 4 — API Integration and Final Delivery
- Implement FastAPI endpoints with team and date-range filters.
- Connect React charts to aggregated ClickHouse metrics through the API.
- Add loading states, error handling and team-level privacy safeguards.
- Test ingestion idempotency, metric boundaries and frontend integration.
- Measure representative query latency and document reproducible setup instructions.
- Prepare the final report, architecture diagram, presentation and live demonstration.

## 7. Privacy, Validation and Success Criteria
- Use synthetic data initially; require consent and authorization before real-data ingestion.
- Avoid collecting message contents, source code, keystrokes or screenshots.
- Document metric assumptions, retention rules and limitations; avoid individual productivity rankings.
- Final acceptance: demonstrate a reproducible scheduled pipeline, unified OLAP storage and working analytics UI; report only verified results.
