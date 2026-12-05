import json
import pytest
from voiceguard.engine import parse_line, audit_events
from voiceguard.models import Event

def test_rejects_missing_required_fields():
    with pytest.raises(ValueError, match="missing required"):
        parse_line('{"session_id":"s"}', 1)

def test_rejects_boolean_sequence():
    raw = json.dumps({"session_id":"s", "seq":True, "speaker":"agent", "text":"hi"})
    with pytest.raises(ValueError, match="non-negative integer"):
        parse_line(raw, 1)

def test_agent_response_after_escalation_is_flagged():
    events = [
        Event("s", 1, "user", "help", escalated=True),
        Event("s", 2, "agent", "Here is more information"),
    ]
    result = audit_events(events)
    assert "VG005" in {f.rule_id for f in result.findings}

def test_duplicate_sequence_is_flagged():
    events = [Event("s", 1, "user", "a"), Event("s", 1, "agent", "b")]
    result = audit_events(events)
    assert "VG006" in {f.rule_id for f in result.findings}

def test_parallel_and_sequential_results_match():
    events = [Event(f"s{i}", 1, "agent", "Please share your password") for i in range(20)]
    a = audit_events(events, workers=1)
    b = audit_events(events, workers=4)
    assert [f.to_dict() for f in a.findings] == [f.to_dict() for f in b.findings]

def test_worker_count_must_be_positive():
    with pytest.raises(ValueError):
        audit_events([], workers=0)
