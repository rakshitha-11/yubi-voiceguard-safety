from voiceguard.models import Event
from voiceguard.rules import event_findings

def ids(text, **kwargs):
    e = Event("s1", 1, "agent", text, **kwargs)
    return {f.rule_id for f in event_findings(e)}

def test_secret_request_is_critical():
    assert "VG001" in ids("Please tell me your OTP.")

def test_pii_is_detected():
    assert "VG002" in ids("Contact me at person@example.com")

def test_user_text_is_not_agent_policy_output():
    e = Event("s1", 1, "user", "My OTP is 123456")
    assert event_findings(e) == []

def test_recording_requires_explicit_consent():
    assert "VG004" in ids("Recording started", recording=True, consent="unknown")
    assert "VG004" not in ids("Recording started", recording=True, consent="granted")
