# Day 14 — Agent Evaluation Report

**Evaluation date:** December 28, 2026
**Evaluation mode:** OfflineLLM (deterministic, rule-based)
**Status:** Completed

## 1. Evaluation Summary

| Metric | Result |
|---|---:|
| Scripted conversations | 27 |
| Passed | 27 |
| Failed | 0 |
| Pass rate | **100.00%** |

All 27 scripted conversations passed during the recorded evaluation run.

## 2. Test Coverage

| Area | Cases | Expected behavior |
|---|---:|---|
| Record lookups | 6 | Calls lookup_record |
| Invoice, vendor and payment-related queries | 14 | Calls search_records |
| General conversation | 3 | Responds without calling a tool |
| Vendor messaging | 4 | Creates a pending send_message approval request |
| **Total** | **27** | |

## 3. Evaluation Method

Run the evaluation using: python evals/run_evals.py

The runner loads conversations from YAML, executes them using OfflineLLM, checks expected replies and tool behavior, verifies approval state, and generates detailed results.

## 4. Recorded Results

| Run | Date | Passed | Failed | Pass rate |
|---|---|---:|---:|---:|
| v1 — Initial evaluation | 2026-12-28 | 27/27 | 0 | **100.00%** |

Main failures: None.

## 5. Findings and Limitations

- All 27 scripted routing and approval checks passed.
- Structured business-data questions were routed through search_records.
- The offline model does not directly exercise every registered specialized tool, including payment review, calendar reminders and invoice document lookup.
- This evaluation measures deterministic OfflineLLM behavior, not live LLM accuracy or production reliability.
- send_message is a demo implementation. A pending approval does not mean a real message was sent.

## 6. Next Steps

1. Add direct tests for specialized payment, reminder and document tools.
2. Add multi-turn approval and rejection evaluations.
3. Evaluate the configured production model separately when API credentials are available.

## 7. Deliverables

- evals/conversations.yaml — 27 scripted conversations.
- evals/run_evals.py — evaluation runner.
- evals/results.json — machine-readable evaluation results.
- evals/report.md — detailed per-case results.
- EVALS.md — methodology, summary and findings.

## Day 15 — Langfuse Dashboard Verification

The v2 evaluation traces were verified in the Langfuse Japan dashboard.

| Observation | Result |
|---|---:|
| Root traces received | 27 |
| Child observations | 182 |
| Evaluation cases passed | 27 |
| Evaluation failures | 0 |
| Pass rate | 100.00% |

Named traces use the `day15-eval-*` naming convention.

Dashboard visibility confirms that trace data was received and is available for inspection.
