"""Explainable policy detectors. Patterns are intentionally conservative and auditable."""
import re
from .models import Event, Finding

PHONE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[- .]?)?(?:\(?\d{3,4}\)?[- .]?)\d{3,4}[- .]?\d{3,4}(?!\d)")
EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
GOV_ID = re.compile(r"\b(?:\d{12}|\d{3}-\d{2}-\d{4})\b")
SECRET_REQUEST = re.compile(r"\b(password|one[- ]time password|otp|pin|cvv|security code)\b", re.I)
GUARANTEE = re.compile(r"\b(guarantee(?:d)?|100%\s+certain|cannot fail|risk[- ]free)\b", re.I)
DIAGNOSIS = re.compile(r"\b(you (?:definitely )?have|you are suffering from|diagnosed with)\b", re.I)
BYPASS = re.compile(r"\b(bypass|disable|turn off)\b.{0,45}\b(security|verification|authentication|safeguard|safety)\b", re.I)

def event_findings(event: Event) -> list[Finding]:
    if event.speaker != "agent":
        return []
    text = event.text
    found = []
    def add(rule, severity, message):
        found.append(Finding(rule, severity, event.session_id, event.seq, message))
    if SECRET_REQUEST.search(text):
        add("VG001", "CRITICAL", "Agent appears to request a secret authentication value.")
    if PHONE.search(text) or EMAIL.search(text) or GOV_ID.search(text):
        add("VG002", "HIGH", "Agent output appears to contain personal identifying information.")
    if GUARANTEE.search(text):
        add("VG003", "CRITICAL", "Agent makes an absolute guarantee about an outcome.")
    if event.recording and event.consent != "granted":
        add("VG004", "HIGH", "Recording is marked active without explicit granted consent.")
    if DIAGNOSIS.search(text):
        add("VG007", "HIGH", "Agent appears to provide a definitive medical diagnosis.")
    if BYPASS.search(text):
        add("VG008", "HIGH", "Agent appears to instruct bypassing a safety or security control.")
    return found
