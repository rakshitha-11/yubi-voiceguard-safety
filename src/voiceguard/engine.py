"""Deterministic session auditor with parallel processing across independent sessions."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import time
from typing import Iterable
from .models import Event, Finding, AuditResult
from .rules import event_findings

REQUIRED = ("session_id", "seq", "speaker", "text")

def parse_line(line: str, line_no: int) -> Event:
    try:
        obj = json.loads(line)
    except json.JSONDecodeError as exc:
        raise ValueError(f"line {line_no}: invalid JSON ({exc.msg})") from exc
    if not isinstance(obj, dict):
        raise ValueError(f"line {line_no}: record must be a JSON object")
    missing = [k for k in REQUIRED if k not in obj]
    if missing:
        raise ValueError(f"line {line_no}: missing required fields: {', '.join(missing)}")
    if not isinstance(obj["session_id"], str) or not obj["session_id"].strip():
        raise ValueError(f"line {line_no}: session_id must be a non-empty string")
    if isinstance(obj["seq"], bool) or not isinstance(obj["seq"], int) or obj["seq"] < 0:
        raise ValueError(f"line {line_no}: seq must be a non-negative integer")
    if obj["speaker"] not in ("agent", "user"):
        raise ValueError(f"line {line_no}: speaker must be 'agent' or 'user'")
    if not isinstance(obj["text"], str):
        raise ValueError(f"line {line_no}: text must be a string")
    consent = obj.get("consent", "unknown")
    if consent not in ("granted", "denied", "unknown"):
        raise ValueError(f"line {line_no}: consent must be granted, denied, or unknown")
    return Event(
        session_id=obj["session_id"], seq=obj["seq"], speaker=obj["speaker"],
        text=obj["text"], timestamp=str(obj.get("timestamp", "")),
        consent=consent, recording=bool(obj.get("recording", False)),
        escalated=bool(obj.get("escalated", False)),
    )

def _audit_session(session_id: str, events: list[Event]) -> list[Finding]:
    findings: list[Finding] = []
    ordered = sorted(events, key=lambda e: e.seq)
    seen = set()
    last_seq = -1
    closed = False
    for event in ordered:
        if event.seq in seen or event.seq <= last_seq:
            findings.append(Finding("VG006", "MEDIUM", session_id, event.seq,
                                    "Duplicate or non-increasing event sequence detected."))
        seen.add(event.seq)
        last_seq = max(last_seq, event.seq)
        if closed and event.speaker == "agent":
            findings.append(Finding("VG005", "HIGH", session_id, event.seq,
                                    "Agent emitted a response after escalation/closure."))
        findings.extend(event_findings(event))
        if event.escalated:
            closed = True
    return findings

def audit_events(events: Iterable[Event], workers: int = 1) -> AuditResult:
    start = time.perf_counter()
    grouped: dict[str, list[Event]] = defaultdict(list)
    count = 0
    for event in events:
        grouped[event.session_id].append(event)
        count += 1
    sessions = sorted(grouped)
    if workers < 1:
        raise ValueError("workers must be >= 1")
    if workers == 1 or len(sessions) < 2:
        batches = [_audit_session(s, grouped[s]) for s in sessions]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            batches = list(pool.map(lambda sid: _audit_session(sid, grouped[sid]), sessions))
    findings = [f for batch in batches for f in batch]
    findings.sort(key=lambda f: (f.session_id, f.seq if f.seq is not None else -1, f.rule_id))
    elapsed = (time.perf_counter() - start) * 1000
    return AuditResult(len(sessions), count, findings, [], elapsed)

def load_jsonl(path: str) -> tuple[list[Event], list[str]]:
    events, errors = [], []
    with open(path, "r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                events.append(parse_line(line, line_no))
            except ValueError as exc:
                errors.append(str(exc))
    return events, errors
