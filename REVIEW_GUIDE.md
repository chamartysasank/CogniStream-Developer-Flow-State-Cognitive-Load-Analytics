# CogniStream demonstration guide

## Before your review
- Run START_LOCAL.bat and verify the dashboard opens; test team, period and flow threshold filters.
- Run RUN_TESTS.bat and note the results.
- If Docker is available, separately run START_FULL.bat and verify ClickHouse and Airflow end to end.
- Keep the ready dashboard open. Do not claim Docker integration succeeded unless you actually observed it.
- Use real dashboard values from your current run rather than memorizing sample numbers.

## Five-to-six-minute talk

**0:00–0:40 — Problem and aim**
"CogniStream focuses on developer workflow friction rather than treating commits or closed tickets
as direct measures of productivity. It combines mock developer activity from GitHub, Jira, Slack and
IDE tools into one analytical view. The data is synthetic, so we demonstrate the method rather than
claiming findings about real teams."

**0:40–1:25 — Architecture and pipeline**
"Python extracts four mock API formats. Polars validates the data, normalizes timestamps and removes
duplicate event IDs. Our full architecture uses a scheduled Airflow DAG and ClickHouse OLAP storage.
For this demonstration, the Data operations page shows which storage backend is actually in use.
FastAPI serves aggregated metrics to a React and Tremor dashboard."

**1:25–2:25 — Overview**
"These cards show observed IDE time, deep focus, context-switching tax and interruption episodes.
I can change the team, date window and focus threshold. The daily area chart shows the
relationship between total IDE time and deep focus. This donut breaks down observed interruption time
by linked category, with CI/CD alerts as one example."

**2:25–3:15 — Flow and interruption logic**
"An uninterrupted flow block is a continuous observed coding interval of at least the configured
threshold, initially 90 minutes. We merge adjacent active intervals and remove idle or interruption
spans. Notification receipt alone doesn't break focus. A recorded IDE context switch and explicit
event link provide the basis for attribution. The context-switching tax is interruption minutes
divided by observed coding plus interruption minutes."

**3:15–4:15 — Work patterns and scenario lab**
"The heatmap aggregates coding time by weekday and hour. The notification scenario laboratory
allows us to explore how much observed CI/CD interruption time could hypothetically be reclaimed
at different reduction assumptions. The resulting estimate is a what-if calculation, not
verified causal impact. It helps managers consider policy changes like batching nonurgent alerts."

**4:15–5:15 — Quality, tests and limitations**
"The Data operations page shows how many raw records were accepted, deduplicated or rejected.
The included local tests verify reproducibility, interval boundaries, attribution, API filters and
storage failure handling. This prototype reports team-level synthetic metrics rather than monitoring
individual employees. Live external integrations and any deployment assumptions must be validated separately."

## Likely questions
**Do you use real developer data?** No. Four local mock HTTP endpoints generate deterministic synthetic data.
**Why ClickHouse?** Its columnar MergeTree storage and team/time sorting support analytical event-log queries.
**Why Polars?** Typed, columnar transformations, efficient deduplication and Parquet support.
**Why Airflow?** Job scheduling, dependency graph, retries and observable task logs.
**Why FastAPI?** Typed request handling and an API boundary between storage/analytics and frontend.
**What is flow-state?** A 90+ minute observed continuous coding block in this project, not a medical or psychological measure.
**Can Slack receipts prove disruption?** No. We match observed switch events to explicit synthetic links and timing.
**What is the main limitation?** Synthetic data and rule-based assumptions; there is no validated causal cognitive model.
**Why not rely on commits?** Commits are descriptive events, not a reliable measure of effort or quality.
**What did you personally do?** Explain the specific tests, code reviews, configuration changes and debugging
you actually performed. Acknowledge AI assistance if asked; don't misrepresent generated code as exclusively your own work.
