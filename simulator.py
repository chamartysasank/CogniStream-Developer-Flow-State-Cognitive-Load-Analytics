"""Deterministic, synthetic event streams. No real developer accounts are accessed."""
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from random import Random
from collections import defaultdict

SOURCES = ("github", "jira", "slack", "ide")
TEAMS = ("Atlas", "Nova", "Orbit")
TEAM_PROFILES = {
    "Atlas": (0.70, 18, 65),
    "Nova": (0.42, 11, 42),
    "Orbit": (0.21, 6, 28),
}
UTC = timezone.utc

def stable_id(*parts):
    return sha256("|".join(map(str, parts)).encode()).hexdigest()[:24]

def generate(end: date, days: int = 28):
    """Generate working-day activity for eight synthetic developers per team."""
    if not 1 <= days <= 90:
        raise ValueError("days must be 1–90")
    events = []
    for offset in range(days):
        day = end - timedelta(days=days - offset - 1)
        if day.weekday() >= 5:
            continue
        for team, (ci_prob, min_break, max_break) in TEAM_PROFILES.items():
            for member in range(8):
                person = f"{team[:2].upper()}-{member+1:02}"
                rng = Random(stable_id(day, person, "v1"))
                cursor = datetime.combine(day, datetime.min.time(), UTC) + timedelta(hours=9, minutes=rng.randint(-20, 35))
                seq = 0
                def emit(source, kind, when, minutes=0, category="", related=""):
                    nonlocal seq
                    seq += 1
                    identifier = stable_id(day, person, seq, source, kind)
                    events.append(dict(event_id=identifier, developer_id=person, team_id=team,
                        source=source, event_type=kind, timestamp=when.isoformat(),
                        duration_seconds=minutes*60, category=category,
                        related_event_id=related, synthetic=True))
                    return identifier
                for block in range(5):
                    duration = rng.randint(47, 122) if team == "Atlas" else rng.randint(62, 132) if team == "Nova" else rng.randint(76, 135)
                    # A heartbeated IDE stream: adjacent intervals represent one continuous block.
                    first = duration // 2
                    emit("ide", "ide_active", cursor, first)
                    emit("ide", "ide_active", cursor + timedelta(minutes=first), duration-first)
                    if rng.random() < .66:
                        emit("github", "commit_created", cursor+timedelta(minutes=rng.randint(1, duration-1)))
                    if rng.random() < .72:
                        emit("slack", "notification_received", cursor+timedelta(minutes=rng.randint(1,duration-1)), category="Team message")
                    cursor += timedelta(minutes=duration)
                    if block == 4:
                        break
                    if block == 2:
                        emit("ide", "ide_idle", cursor, 35, "Lunch")
                        cursor += timedelta(minutes=35)
                        continue
                    if rng.random() < ci_prob:
                        kind = "CI/CD"
                        emit("github", "ci_build_completed", cursor-timedelta(minutes=2), category=kind)
                        related = emit("slack", "notification_received", cursor-timedelta(minutes=1), category=kind)
                        emit("slack", "notification_opened", cursor, category=kind, related=related)
                        pause = rng.randint(min_break, max_break)
                    else:
                        kind = rng.choice(["Team message", "Jira", "Meeting", "Other"])
                        pause = rng.randint(7, 27) if kind != "Meeting" else rng.randint(20, 45)
                        if kind == "Team message":
                            related = emit("slack", "notification_received", cursor-timedelta(minutes=1), category=kind)
                            emit("slack", "notification_opened", cursor, category=kind, related=related)
                        elif kind == "Jira":
                            related = emit("jira", "ticket_updated", cursor, category=kind)
                        else:
                            related = ""
                    emit("ide", "ide_context_switch", cursor, pause, category=kind, related=related)
                    cursor += timedelta(minutes=pause)
                emit("jira", "ticket_updated", cursor, category="Jira")
    return events

def source_payloads(events):
    """Distinct raw API formats, rather than pre-normalized snapshots."""
    result = defaultdict(list)
    for e in events:
        shared = {"synthetic":True, "category":e["category"], "related_event_id":e["related_event_id"]}
        if e["source"] == "github":
            obj = dict(id=e["event_id"], actor=e["developer_id"], org=e["team_id"], created_at=e["timestamp"], kind=e["event_type"], **shared)
        elif e["source"] == "jira":
            obj = dict(issue_event_id=e["event_id"], assignee=e["developer_id"], project=e["team_id"], updated=e["timestamp"], action=e["event_type"], **shared)
        elif e["source"] == "slack":
            obj = dict(event_id=e["event_id"], user=e["developer_id"], team=e["team_id"], ts=e["timestamp"], type=e["event_type"], **shared)
        else:
            obj = dict(id=e["event_id"], user_id=e["developer_id"], team_id=e["team_id"], timestamp=e["timestamp"], activity=e["event_type"], seconds=e["duration_seconds"], **shared)
        result[e["source"]].append(obj)
    # Intentional, labelled test fixtures exercise the quality controls.
    if result["slack"]:
        result["slack"].append(dict(result["slack"][0]))
        invalid = dict(result["slack"][0], event_id="invalid-demo-record", ts="not-a-timestamp")
        result["slack"].append(invalid)
    if result["ide"]:
        result["ide"].append(dict(result["ide"][0]))
    return {source:result[source] for source in SOURCES}
