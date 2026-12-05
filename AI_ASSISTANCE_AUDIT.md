# AI Assistance Audit Log

- **Tool:** ChatGPT (OpenAI), used for initial project scaffolding, code drafting, test-case suggestions and documentation.
- **Human review required:** Candidate must run all tests, inspect the implementation, understand every rule, and update this log with any other tools actually used.
- **Potential flawed assumption reviewed:** The first-pass session model can interpret `escalated=true` as terminal closure. In a real contact-centre workflow, escalation may mean transfer to a human, after which the agent may legitimately resume under a new state. The prototype explicitly treats escalation as terminal for that session and flags later agent messages (`VG005`). This is a documented simplifying assumption, not a universal policy. In a production implementation, model explicit states such as `ACTIVE`, `TRANSFER_PENDING`, `HUMAN_HANDOFF`, `RESUMED`, and `CLOSED`, with permitted transitions configured by policy.
- **Validation:** Automated tests cover parser validation, policy rules, session invariants, and deterministic parity between sequential and concurrent execution. Candidate must run `make test` and record the actual result before submission.
