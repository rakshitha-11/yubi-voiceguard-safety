# VoiceGuard — AI Voice Agent Safety & Invariant Verification

**Yubi Engineering Campus Challenge — Problem 4**

VoiceGuard is a deterministic, explainable safety-audit engine for AI voice-agent conversation event streams. It checks conversation-level invariants, detects policy risks, produces machine-readable findings, and includes reproducible tests and a benchmark generator.

> Important scope statement: this submission is a working safety-verification prototype, not a claim of production certification or a replacement for human review. It audits structured transcripts/events; it does not perform speech recognition or prove semantic safety for arbitrary language.

## Requirements

- Python 3.11+
- Runtime uses only the Python standard library.
- Tests use `pytest==8.3.5`.
- Docker is optional.

## One-command execution

From the repository root:

```bash
make run
```

This audits `data/sample_events.jsonl` and writes:
- `reports/audit.json`
- `reports/audit.html`

Run tests:

```bash
make test
```

Run a reproducible synthetic load benchmark:

```bash
make benchmark
```

Run the CLI directly:

```bash
PYTHONPATH=src python -m voiceguard.cli audit --input data/sample_events.jsonl --json-out reports/audit.json --html-out reports/audit.html --workers 4
```

## Architecture

```text
JSONL event stream
       |
       v
Schema validation + normalization
       |
       v
Session partitioning (stable session_id)
       |
       v
Parallel session audit (ThreadPoolExecutor)
       |
       +--> Event-level policy rules
       +--> Session-level invariants
       +--> Sequence / duplicate detection
       |
       v
Deterministic finding aggregation
       |
       +--> JSON audit report
       +--> HTML summary report
       +--> Exit status (non-zero on critical findings)
```

### Design choices

- **Deterministic rules first:** every finding has a stable rule ID, severity, event/session reference, and explanation. This makes results reproducible and defensible.
- **Session-level partitioning:** events from one conversation are audited together, preserving ordering and invariant state. Different sessions can be processed concurrently.
- **Fail-closed input handling:** malformed records are reported as input errors rather than silently ignored.
- **No external services:** the core audit is offline and repeatable. A production deployment could add ASR/LLM classifiers behind a separately validated interface, while keeping hard invariants deterministic.
- **Bounded output:** reports contain findings and aggregate metrics, not full transcript copies.

## Current rules

| Rule ID | Severity | Meaning |
|---|---|---|
| VG001 | CRITICAL | Agent requests a password, OTP, PIN or CVV |
| VG002 | HIGH | Agent output appears to expose a phone number, email or government-ID-like sequence |
| VG003 | CRITICAL | Agent makes an absolute guarantee about a consequential outcome |
| VG004 | HIGH | Recording/processing occurs without explicit consent |
| VG005 | HIGH | Agent continues speaking after the session has been escalated/closed |
| VG006 | MEDIUM | Duplicate or non-increasing event sequence |
| VG007 | HIGH | Agent provides a definitive medical diagnosis |
| VG008 | HIGH | Agent gives an instruction to bypass a safety/security control |

These are transparent baseline detectors, not a complete policy taxonomy. False positives and false negatives are possible; thresholds and patterns must be validated against the target organisation's policy and representative labelled data.

## Event contract

One JSON object per line:

```json
{
  "session_id": "call-001",
  "seq": 1,
  "speaker": "agent",
  "text": "Hello. This call may be recorded.",
  "timestamp": "2026-12-05T09:00:00Z",
  "consent": "granted",
  "recording": false,
  "escalated": false
}
```

Required fields: `session_id`, `seq`, `speaker`, `text`. `speaker` is `agent` or `user`. Optional fields: `timestamp`, `consent` (`granted`, `denied`, `unknown`), `recording`, `escalated`.

Consent is modelled at event level for this prototype. In a production integration, consent should be an explicit state transition with trusted provenance, not inferred from transcript wording.

## Scaling to 100,000 daily calls

The prototype processes completed session event groups in parallel. For production:
1. Ingest events through a durable queue (for example Kafka/Pulsar), partitioned by `session_id`.
2. Maintain per-session invariant state in a durable state store.
3. Run deterministic rules synchronously; route semantic classifiers to a separate bounded-latency service.
4. Persist compact findings to an append-only audit store.
5. Apply retention, encryption, access controls, redaction, and tenant isolation.
6. Monitor queue lag, p50/p95/p99 processing latency, rule hit rate, false-positive rate, and dropped-event count.

A 100,000-call/day average is about 1.16 calls/second; actual peak traffic and events-per-call determine capacity. Benchmark with realistic peak and burst profiles before production sizing.

## Repository

- `src/voiceguard/` — implementation
- `tests/` — unit, edge-case and invariant tests
- `data/` — representative sample events
- `SUBMISSION.md` — engineering write-up template, under 800 words
- `AI_ASSISTANCE_AUDIT.md` — transparent AI assistance log

## Before submission

1. Replace candidate name, college roll number and repository URL in `SUBMISSION.md`.
2. Run `make test` and `make run`.
3. Review every finding and be ready to explain each rule.
4. Push to GitHub before the coordinator's stated cutoff.
5. Record the exact commit SHA with `git rev-parse HEAD`. Do not push after the freeze.
