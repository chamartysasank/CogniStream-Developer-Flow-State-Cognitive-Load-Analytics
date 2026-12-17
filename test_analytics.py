from datetime import datetime,date,timedelta,timezone
import unittest
from backend.analytics import calculate,merge,subtract,minutes,trigger_for

DAY=date(2026,12,14)
BASE=datetime(2026,12,14,9,tzinfo=timezone.utc)
def t(minute): return BASE+timedelta(minutes=minute)
def event(identifier,kind,start,duration=0,source="ide",category="",related="",person="AT-01",team="Atlas"):
    return dict(event_id=identifier,event_type=kind,timestamp=t(start),duration_seconds=duration*60,source=source,category=category,related_event_id=related,developer_id=person,team_id=team,synthetic=True)
def metrics(rows,threshold=90):
    return calculate(rows,DAY,DAY,threshold)

class AnalyticsTests(unittest.TestCase):
    def test_adjacent_heartbeats_merge(self):
        rows=[event("a","ide_active",0,45),event("b","ide_active",45,45)]
        self.assertEqual(metrics(rows)["summary"]["focusHours"],1.5)
        self.assertEqual(metrics(rows)["summary"]["focusBlocks"],1)
    def test_threshold_boundary(self):
        rows=[event("a","ide_active",0,89),event("b","ide_active",100,90),event("c","ide_active",200,91)]
        self.assertEqual(metrics(rows)["summary"]["focusBlocks"],2)
        self.assertEqual(metrics(rows,120)["summary"]["focusHours"],0)
    def test_receipt_alone_does_not_break_focus(self):
        rows=[event("a","ide_active",0,100),event("sl","notification_received",25,source="slack",category="CI/CD")]
        s=metrics(rows)["summary"]
        self.assertEqual(s["focusBlocks"],1)
        self.assertEqual(s["notifications"],1)
        self.assertEqual(s["interruptions"],0)
    def test_switch_splits_overlapping_activity(self):
        rows=[event("a","ide_active",0,120),event("s","ide_context_switch",60,10)]
        s=metrics(rows)["summary"]
        self.assertEqual(s["codingHours"],1.83)
        self.assertEqual(s["switchHours"],.17)
        self.assertEqual(s["focusHours"],0)
        self.assertEqual(s["contextTax"],8.3)
    def test_idle_excluded_from_both(self):
        rows=[event("a","ide_active",0,120),event("i","ide_idle",50,20),event("s","ide_context_switch",55,30)]
        s=metrics(rows)["summary"]
        self.assertEqual(s["codingHours"],1.42)
        self.assertEqual(s["switchHours"],.25)
        self.assertEqual(s["contextTax"],15.0)
    def test_overlapping_switches_do_not_double_count(self):
        rows=[event("a","ide_active",0,60),event("s1","ide_context_switch",60,20),event("s2","ide_context_switch",70,20,category="Meeting")]
        d=metrics(rows)
        self.assertEqual(d["summary"]["switchHours"],.5)
        self.assertEqual(d["summary"]["interruptions"],1)
        self.assertAlmostEqual(sum(x["hours"] for x in d["triggers"]),.5,places=2)
    def test_trigger_link_explicit_and_within_five_minutes(self):
        rows=[event("n","notification_received",59,source="slack",category="CI/CD"),event("s","ide_context_switch",60,30,related="n")]
        d=metrics(rows)
        self.assertEqual(d["triggers"][0]["name"],"CI/CD")
        self.assertEqual(d["summary"]["matchedNotifications"],1)
    def test_late_trigger_not_classified(self):
        rows=[event("n","notification_received",0,source="slack",category="CI/CD"),event("s","ide_context_switch",60,30,related="n",category="CI/CD")]
        self.assertEqual(metrics(rows)["triggers"][0]["name"],"Other / unlinked")
    def test_cross_person_trigger_not_classified(self):
        rows=[event("n","notification_received",59,source="slack",category="CI/CD",person="AT-02"),event("s","ide_context_switch",60,30,related="n")]
        self.assertEqual(metrics(rows)["triggers"][0]["name"],"Other / unlinked")
    def test_jira_trigger(self):
        rows=[event("j","ticket_updated",60,source="jira",category="Jira"),event("s","ide_context_switch",60,25,related="j")]
        self.assertEqual(metrics(rows)["triggers"][0]["name"],"Jira")
    def test_multiple_developers_not_merged(self):
        rows=[event("a","ide_active",0,90),event("b","ide_active",0,90,person="AT-02")]
        self.assertEqual(metrics(rows)["summary"]["focusHours"],3)
        self.assertEqual(metrics(rows)["summary"]["developers"],2)
    def test_empty_dataset(self):
        d=metrics([])
        self.assertEqual(d["summary"]["contextTax"],0)
        self.assertEqual(len(d["daily"]),1)
        self.assertEqual(d["summary"]["focusHours"],0)
    def test_heatmap_matches_coding_hours(self):
        rows=[event("a","ide_active",0,120)]
        d=metrics(rows)
        self.assertEqual(sum(map(sum,d["heatmap"]["values"])),2)
    def test_outside_requested_dates_excluded(self):
        rows=[event("x","ide_active",0,100)]
        self.assertEqual(calculate(rows,DAY+timedelta(days=1),DAY+timedelta(days=2))["summary"]["codingHours"],0)
    def test_source_counts(self):
        rows=[event("x","ide_active",0,30),event("c","commit_created",15,source="github")]
        d=metrics(rows)
        self.assertEqual(sum(x["events"] for x in d["sources"]),2)
        self.assertEqual(d["summary"]["commits"],1)

if __name__=="__main__": unittest.main()
