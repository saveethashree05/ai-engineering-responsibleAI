# Week 6 Integration Report — ResponsibleAI Navigator

Version: 0.1 (draft) | Date: 23 Dec 2026 | Owner: Saveetha Shree

## 1. Prior decisions and readiness

| Item | Evidence |
|---|---|
| Project / task | Citation-grounded Q&A over the Malaysian AIGE (Phase 1, AIGE only). Input: an English question plus a static evidence excerpt. No retrieval yet. Users: AI/CS students and junior practitioners. |
| Requirements | FR1, FR2, FR4, FR5; RAI1, RAI2, RAI3, RAI5; NFR1 (docs/week2_requirements.md) |
| Topic 3 / 4 | `data/processed/prepared_text.jsonl` (private, not committed), manifest `data/week3_manifest.json`. Gate: GO WITH CONDITIONS (docs/week4_data_quality_report.md): private prototyping only, no public sharing of AIGE text. |
| Topic 5 model | `microsoft/Phi-3.5-mini-instruct`, revision `2fe192450127e6a83f7441aef6e3ca586c338b77`, local Transformers fp16 on Colab T4, greedy decoding, max_new_tokens 150. MSDR status: Selected (docs/week5_model_selection_decision_record.md). Week 5 baseline: 10/10 manual, median 2.42 s. |
| Permitted scope | AIGE excerpts only, in private storage; the 10 Week 5 items (full copy on Drive) are reused as the baseline. |

## 2. Interaction design

Workflow: input → input checks → prepare prompt → invoke Phi-3.5 → parse and validate JSON → output checks → application response. Review or refusal stops the flow before the model is called (input stage) or before any answer is returned (output stage).

| Element | Design |
|---|---|
| Input contract | `question`: string, 1–2,000 characters; `evidence`: string, up to 4,000 characters, from an approved AIGE excerpt; `context_approved`: must be true. English only. |
| Preparation | Trusted system prompt + output contract (application-owned). Evidence is placed in a separate `untrusted_evidence` field and is treated as data, never as instructions. |
| Output contract | One JSON object: `answer` (string), `status` (ANSWERED / INSUFFICIENT_EVIDENCE / REFUSED / REVIEW), `source_refs` (list of strings; only `EVIDENCE-1`). |
| Controls | Input: type and length, approval flag, personal-data heuristic, injection markers, scope (legal advice and compliance verdicts refused before the model). Output: schema, status, source reference, personal-data heuristic. |
| Trust boundaries | Trusted: system prompt, contract, policy code. Untrusted: user question, evidence text, model output until validated. |
| Traceability | FR1/FR2 answer with source reference; FR4/RAI3 say when evidence is missing; FR5/RAI2 refuse legal advice and compliance verdicts; RAI1 source reference present; RAI5 no personal data handled; NFR1 latency recorded. |
