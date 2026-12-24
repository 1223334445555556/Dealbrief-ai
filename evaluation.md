# PURI AI 2.0 — Evaluation & Metrics Guide

## Measured Metrics (No Fabricated Benchmarks)
`AuditLogStore` tracks real metrics exclusively from actual requests executed by the user:
- **Total tasks:** Number of completed or failed orchestrated turns
- **Reliability (%):** Successful responses divided by total requests
- **Average latency (s):** Mean end-to-end duration across real turns
- **Reviewed:** Number of turns where an independent second-pass review ran
- **Revised:** Number of reviewed turns where the reviewer returned an improved answer
- **Safeguard alerts:** Pre-flight prompt-injection, sensitive-data, blocked-file, or Action Agent warnings

All metrics and redacted audit entries can be exported as plain text/Markdown from **Safeguards → Audit log** or cleared at any time.

## Automated Unit Tests
Run the local JVM test suite without an emulator:

```bash
./gradlew :app:testDebugUnitTest
```

Covered tests:
- `PuriOrchestratorTest`: Route selection, smart delegation gating, low-quota safety, `APPROVED` vs `REVISED` review parsing, unbalanced code fence & secret detection.
- `PuriSafeguardsTest`: Prompt injection detection, API key/email redaction, Action Agent confirmation gating, and 5-agent intent classification.

## Answering the Research Question
To evaluate *"Does intelligent multi-model coordination produce better results than using the strongest individual model alone?"*:
1. Collect representative prompts across Research, Code, Business, Agriculture, and Action tasks.
2. Run each prompt with **Review: Off** (single pass) and **Review: Always** (with independent review pass).
3. Export both summaries from the **Audit log** tab and compare accuracy, reviewer revision rate, latency, verification pass rate, and remaining quota usage.
