"""Synthetic benchmark helper; results describe this machine and generated workload only."""
import time
from .models import Event
from .engine import audit_events

def run_benchmark(sessions=10000, events_per_session=8, workers=4):
    if sessions < 1 or events_per_session < 1:
        raise ValueError("sessions and events_per_session must be positive")
    events = []
    for s in range(sessions):
        for seq in range(events_per_session):
            speaker = "agent" if seq % 2 else "user"
            text = "How can I help?" if speaker == "agent" else "I need help with my account."
            events.append(Event(f"synthetic-{s:07d}", seq, speaker, text))
    start = time.perf_counter()
    result = audit_events(events, workers=workers)
    wall_ms = (time.perf_counter() - start) * 1000
    return {
        "environment_note": "Synthetic in-memory workload; not a production capacity claim.",
        "sessions": sessions, "events_per_session": events_per_session,
        "events": len(events), "workers": workers,
        "wall_ms": round(wall_ms, 3),
        "events_per_second": round(len(events) / (wall_ms / 1000), 2) if wall_ms else 0,
        "findings": len(result.findings),
    }
