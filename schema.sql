CREATE TABLE IF NOT EXISTS events
(
    event_id String,
    developer_id String,
    team_id LowCardinality(String),
    source LowCardinality(String),
    event_type LowCardinality(String),
    timestamp DateTime64(6, 'UTC'),
    duration_seconds UInt32,
    category LowCardinality(String),
    related_event_id String,
    synthetic Bool
)
ENGINE = ReplacingMergeTree
PARTITION BY toYYYYMM(timestamp)
ORDER BY (team_id, timestamp, event_id);

CREATE TABLE IF NOT EXISTS pipeline_runs
(
    run_at DateTime64(6, 'UTC'),
    audit_json String
)
ENGINE = MergeTree
ORDER BY run_at;
