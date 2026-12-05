"""Typed data structures for VoiceGuard."""
from dataclasses import dataclass, asdict
from typing import Any

@dataclass(frozen=True)
class Event:
    session_id: str
    seq: int
    speaker: str
    text: str
    timestamp: str = ""
    consent: str = "unknown"
    recording: bool = False
    escalated: bool = False

@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    session_id: str
    seq: int | None
    message: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class AuditResult:
    sessions: int
    events: int
    findings: list[Finding]
    input_errors: list[str]
    elapsed_ms: float

    def summary(self) -> dict[str, Any]:
        counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for f in self.findings:
            counts[f.severity] = counts.get(f.severity, 0) + 1
        return {
            "sessions": self.sessions,
            "events": self.events,
            "finding_count": len(self.findings),
            "severity_counts": counts,
            "input_error_count": len(self.input_errors),
            "elapsed_ms": round(self.elapsed_ms, 3),
            "events_per_second": round(self.events / (self.elapsed_ms / 1000), 2) if self.elapsed_ms > 0 else 0.0,
        }
