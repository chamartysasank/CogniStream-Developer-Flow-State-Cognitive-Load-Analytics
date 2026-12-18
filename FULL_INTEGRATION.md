# Full integration setup and troubleshooting

## Before starting
- Windows 11 with Docker Desktop running Linux containers (WSL2).
- Python 3.11/3.12; install local Python requirements with SETUP.bat.
- Internet connection for Docker images and the initial dependency installation.
- Enough free memory and disk space for Airflow and ClickHouse. Start with 4 GB Docker memory if available.
- Ensure ports 8000 (dashboard), 8080 (Airflow) and 8123 (ClickHouse HTTP) are available.

## Recommended order
1. Confirm START_LOCAL.bat works and close the local API window.
2. Open a terminal in the extracted root and run START_FULL.bat.
3. Wait for Docker to pull ClickHouse; the health check executes SELECT 1.
4. The launcher runs the initial 28-day synthetic load.
5. Airflow's custom image installs Polars and clickhouse-connect and starts Airflow standalone.
6. The dashboard runs with COGNI_STORAGE=clickhouse, rather than silently falling back to Parquet.
7. Airflow may take a few minutes to initialize. Run AIRFLOW_STATUS.bat or the commands below.
8. Open http://127.0.0.1:8080, sign in with the local generated credentials and trigger cognistream_daily.
9. Inspect the three task states, task logs and successful DAG run. Record the actual result.
10. Refresh the dashboard; verify the storage label is ClickHouse and the latest data-quality audit updates.

## Useful terminal commands

```powershell
docker compose ps
docker compose logs --tail=80 airflow
docker compose logs --tail=80 clickhouse
docker compose exec airflow airflow dags list
docker compose exec airflow airflow dags trigger cognistream_daily
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
docker compose exec clickhouse clickhouse-client --user cognistream --password cogni_local_demo --database cognistream --query "SELECT count() FROM events FINAL"
docker compose exec clickhouse clickhouse-client --user cognistream --password cogni_local_demo --database cognistream --query "DESCRIBE TABLE events"
```

Use the environment variable for any changed password rather than copying the default example.
If the generated password file is unavailable, check the Airflow startup logs or manage the local admin account using the Airflow CLI.

## Validate full integration
- Record an actual successful Airflow DAG run, not simply a configured DAG.
- Run a ClickHouse count twice after identical loading and confirm FINAL results are stable.
- Run an EXPLAIN indexes=1 query with team_id and timestamp predicates.
- Check /api/health reports clickhouse; check that the dashboard Data operations page says ClickHouse.
- Compare a filtered ClickHouse count and aggregate result against the same Parquet sample.
- The embedded ClickHouse validation included in this package checks schema SQL and index plan,
  but it does not validate the Docker HTTP transport or exact version.

## Optional embedded SQL validation
Install chdb separately into a development environment only, then run:

```powershell
.venv\Scripts\python.exe -m pip install chdb==4.5.1
.venv\Scripts\python.exe -m ingestion.pipeline --end 2026-12-16
.venv\Scripts\python.exe -m warehouse.validate_embedded
```

This optional validation is not required to launch the main app. The embedded engine version in the
verified run is different from the Docker server tag, so repeat the checks against your live service.

## Troubleshooting
**Setup cannot find Python:** Install Python 3.11 or 3.12 64-bit and the Python launcher, or make python available in PATH.
**Port 8000 already in use:** Stop the prior CogniStream window, or use `python run_server.py --port 8001` from the virtual environment.
**ClickHouse unreachable:** Ensure Docker is running, use docker compose ps, inspect logs, check port conflicts, and wait for health status.
**Password mismatch:** Keep the same CLICKHOUSE_PASSWORD across Docker and the API. Existing named volumes may retain initialized credentials.
**Airflow DAG not listed:** Inspect `docker compose logs airflow` and `docker compose exec airflow airflow dags list-import-errors`.
**Airflow cannot write to data:** Ensure the project is extracted to a writable, Docker-shared folder and data/ exists.
**Need to rebuild UI:** Run REBUILD_UI.bat with Node.js LTS installed, then restart the Python server.
**Avoid concurrent writes:** Do not run independent local pipeline and Airflow ingestion simultaneously against the same data folder.
**Need a fast review:** START_LOCAL.bat provides the real local pipeline, analytics and dashboard without Docker.
  State clearly that it uses Parquet, not ClickHouse; don't present local demo status as a live warehouse audit.

## Data and security boundaries
The services bind only to localhost. Docker volumes persist until explicitly removed. Do not run
docker compose down -v unless you intend to delete all demo warehouse and Airflow data. Default
credential strings are local-demo placeholders, not production secrets. This setup is not configured
for remote deployment, organizational SSO, audit logging or sensitive employee data.
