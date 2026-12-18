# Prewise Agentic AI Lead Automation
**Capture → Qualify → Store → Score → Act**

A runnable prototype for the Prewise AI Engineer (AI Workflows) assignment.

## Features
- Instagram-style and website-style JSON webhooks (`POST /webhook/lead`).
- Pydantic input and qualification schemas.
- Optional OpenAI extraction; deterministic local fallback works without an API key.
- SQLite CRM with activity history, cross-source email/phone deduplication and webhook idempotency.
- Deterministic Hot/Warm/Cold scoring, confidence and signals.
- Code-enforced status transitions, opt-out suppression, sensitive-case and low-confidence human handover.
- Simulated approved-template actions; no real message or meeting is sent/booked.
- Streamlit dashboard and 30-case evaluation harness.

## Quick start (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload
```
Open `http://127.0.0.1:8000/docs` for the API.

In a second terminal:
```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

## Run evaluation
```powershell
python evaluation/evaluate.py
python evaluation/compare_prompts.py
```
Outputs: `evaluation/evaluation_results.json` and `evaluation/case_results.csv`.
The evaluation dataset contains 30 synthetic cases across hot, warm, cold, ambiguous, duplicate, adversarial/sensitive and noisy categories. Review `expected` labels and `predicted` outputs; do not present metrics as production performance.

## Test a website lead
```powershell
curl.exe -X POST http://127.0.0.1:8000/webhook/lead -H "Content-Type: application/json" -d "{\"source\":\"website\",\"external_id\":\"web-001\",\"name\":\"Asha Rao\",\"email\":\"asha@example.com\",\"phone\":\"+919876543210\",\"message\":\"I am the founder. Need an AI chatbot urgently this month. Budget ₹2 lakh.\"}"
```
Use `source=instagram` for the Instagram-style payload. Repeating the same source/external_id is idempotent. Same email/phone across sources merges to the existing lead.

## Optional LLM
Add `OPENAI_API_KEY` and optionally `OPENAI_MODEL=gpt-4o-mini` to `.env`. Without a key, local extraction runs. If the provider errors or returns malformed data, the extractor falls back locally. The local fallback and the production LLM path are both recorded via model version.

## Architecture and assumptions
See `docs/workflow.mmd`, `docs/scoring_rubric.md`, `docs/mini_prd.md`, `docs/reflection.md`, and `prompts/`.
Assumptions: hot threshold 7; warm 3–6; cold 0–2; confidence <0.65 triggers human review; maximum two clarifying questions; outbound actions are simulated; no real Instagram integration or calendar booking is configured.

## Reliability notes / known limitations
The prototype implements duplicate checks, idempotency, guarded status transitions, opt-out suppression and local fallback. A production deployment should add persistent retry/backoff and a durable error queue for CRM/provider/delivery failures, authentication, rate limiting, encrypted PII, retention controls, structured redacted logs and transactional outbox semantics. The current `error_queue` table is a schema placeholder; do not claim a full retry worker exists.

## AI assistance disclosure
AI assistance was used to scaffold code and documentation. The candidate should personally run, inspect, test and be able to explain every component before submission.
