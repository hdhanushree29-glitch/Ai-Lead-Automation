# Mini PRD — Agentic Lead Automation
## Problem and users
Prewise receives enquiries through social and website channels. Manual copying and prioritization can delay responses and lose high-intent opportunities. Primary users are sales/lead-qualification staff; secondary users are operations/admin staff.

## Product scope
The prototype accepts Instagram-style and website-style webhook payloads, normalizes them, extracts qualification fields, stores a single deduplicated record, scores it, and selects an action. The Streamlit dashboard exposes the CRM records and activity trail.

## Automation vs human ownership
Automated: capture, schema validation, extraction, scoring, idempotency, duplicate detection, approved-template follow-up simulation, nurture parking and audit events.
Human: sensitive cases, low-confidence cases, complaints/legal threats, and cases explicitly requesting a person. Real meeting booking and outbound delivery are intentionally simulated; no calendar slot or message delivery is claimed.

## Success metrics
- Speed-to-lead: time from webhook receipt to classification/action decision.
- Hot-lead recall: proportion of labelled Hot cases detected as Hot.
- Routing correctness: correct action for score and guardrail category.
- Duplicate correctness: repeated webhook/cross-channel identity does not create a second record/action.
- Human handover acceptance: percentage of handed-over leads accepted by sales.
- Extraction completeness: accuracy of explicit need, budget, timeline and decision-maker fields.

## Risks and mitigations
Prompt injection: isolate message as untrusted data; scoring and transitions are deterministic code.
Hallucination: unknown facts remain null; constrained approved templates only.
Privacy: synthetic dataset only; mask personal identifiers in production logs and define retention.
LLM outage/malformed output: local deterministic fallback; errors should be queued for operator review in production.
Duplicate messages: idempotency key plus email/phone matching.
Opt-out: hard block on automated outreach.
