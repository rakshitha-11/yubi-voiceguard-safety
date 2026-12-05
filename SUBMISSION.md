# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** P Rakshitha  
**Institution & Roll Identifier:** VIT Bhopal University | [23BEY10014]  
**GitHub Repository Link:** [https://github.com/rakshitha-11/yubi-voiceguard-safety]  
**Target Commit Hash:** [547c8d2994bb2b9e4729ff1004d64660eb85311a]

## 1. Problem Definition
Voice agents can produce unsafe or non-compliant responses at scale. The system must continuously inspect conversation events, detect policy violations, enforce session invariants, and create an auditable record. This prototype audits structured transcripts; it does not claim to solve speech recognition or all semantic safety.

## 2. Solution Approach with Use Case
1. An operator supplies conversation events as JSONL.
2. The parser validates the event contract and rejects malformed records.
3. Events are grouped by session so ordering and session state remain consistent.
4. Deterministic policy rules inspect agent outputs; session rules check escalation and sequence invariants.
5. Independent sessions are processed concurrently.
6. Findings are sorted deterministically and exported to JSON and HTML reports.

The design favours explainability and reproducibility over opaque end-to-end classification. Deterministic rules are used for hard safety boundaries; semantic ML can be added as a separately evaluated advisory layer.

## 3. User Interface
A dependency-free HTML report presents session/event counts, finding totals, processing time, severity, rule ID, session, sequence and explanation. The CLI is the operator interface.

## 4. System Architecture & Technical Approach
The pipeline is JSONL ingestion → schema validation → session partitioning → parallel session audit → deterministic aggregation → reports. Python dataclasses model events/findings. A dictionary groups events by session; sorting by sequence makes audit order deterministic. `ThreadPoolExecutor` parallelizes independent sessions while preserving per-session processing. Rule patterns detect secret requests, apparent PII exposure, absolute guarantees, recording without explicit consent, definitive diagnosis language and instructions to bypass controls.

## 5. Invariants, Concurrency & Edge Conditions
- Invalid required fields and invalid sequence types are rejected, not silently coerced.
- Events from one session are audited together.
- Agent output after escalation is flagged.
- Duplicate sequence values are flagged.
- Recording without explicit `granted` consent is flagged.
- User messages are not treated as agent policy violations.
- Parallel and single-worker runs must produce identical ordered findings.
- Tests cover malformed input, secret requests, PII, consent, duplicate sequence, escalation and concurrency parity.

## 6. Empirical Benchmarks & Performance Metrics
Run `make benchmark` to generate a local synthetic benchmark. The command records session count, events per session, worker count, wall-clock time and events/second in `reports/benchmark.json`. Results depend on the machine and synthetic workload; no production latency or 100,000-call capacity claim is made. Record the actual output and machine/OS/Python version before final submission.

## 7. Trade-Off Analysis & Scalability Limits
Session grouping requires memory proportional to the events in the current batch. The prototype is batch-oriented and does not yet provide durable streaming state, distributed exactly-once ingestion or tenant-level access control. At 10× volume, the first likely bottlenecks are in-memory grouping, Python rule execution and report serialization. A production design would partition a durable event stream by session ID, audit bounded session windows, persist compact findings, apply backpressure, and horizontally scale workers. Peak throughput must be load-tested with realistic event sizes and burst rates.

## 8. AI Assistance Audit Log
ChatGPT was used to help scaffold the repository, propose rule categories, and draft tests/documentation. All generated code and assumptions must be reviewed by the candidate. A known design risk identified during review is treating an escalation marker as if it closes a session forever; real workflows may support an authorized resume. This prototype intentionally treats escalation as terminal for the audited session and flags later agent output. The candidate should explain this assumption and change the state model if the evaluator's policy defines a different lifecycle.
