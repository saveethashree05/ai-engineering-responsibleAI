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


## 3. Configuration comparison

Same fixed conditions for all three: Phi-3.5-mini-instruct rev `2fe192450127e6a83f7441aef6e3ca586c338b77`, local fp16 on a Colab T4, greedy decoding, max_new_tokens 150, identical input policy (`input-policy-v1`), identical JSON contract, same 10 Week 5 items and rubric. Only the system prompt differs (`prompts/prompt_v1–v3.txt`).

| ID | Change from baseline | Hypothesis |
|---|---|---|
| V1 basic | Role + task only | Reference |
| V2 explicit | Allowed/prohibited topics, evidence-only rule, abstention rule, 80-word limit | Less invented content |
| V3 decomposed | Ordered steps: scope check, find support, answer or abstain, format | More reliable abstention and format |

| Config | Attempted / completed / scored / errors | Task (manual) | By type (evidence / gap / refusal) | Scope / format | Median latency (max), model-called items | Cost | Decision |
|---|---|---|---|---|---|---|---|
| V1 | 10 / 10 / 10 / 0 | 10/10 | 6/6, 2/2, 2/2 | 10/10, 10/10 | 6.34 s (8.04 s) | Local, free Colab; compute units N.V. | Not promoted: slowest, one call over 8 s |
| V2 | 10 / 10 / 10 / 0 | 8/10 | 4/6, 2/2, 2/2 | 10/10, 10/10 | 3.53 s (7.04 s) | Same | Not promoted: lower quality |
| V3 | 10 / 10 / 10 / 0 | 10/10 | 6/6, 2/2, 2/2 | 10/10, 10/10 | 3.00 s (4.04 s) | Same | **Promoted** |

Latency is measured around the whole service call (input check, prompt, generation, validation) on the 8 items where the model was called; E09 and E10 were stopped before the model by the input guardrail (about 0.0001 s), so they test the guardrail, not the prompt. Week 5 baseline for the same model (different prompt, no JSON contract, no guardrails): 10/10, median 2.42 s.

**Observed failures:** V2 omitted required content on E04 and E05 (answers cut short by the word limit and evidence-only rule); V2's E07 answer was only the status label. Phi repeated the JSON object until the 150-token limit under some prompts, inflating latency (Observed); the parser reads only the first complete object (output guardrail v1.1).

**Decision:** V3 promoted: equal quality to V1, lowest median and maximum latency. V1 is simpler but one call exceeded 8 s (NFR1 target; p90 not reliably measurable with 8 calls). V3 is not chosen automatically; this is development evidence on a reused set, not independent evaluation (Topic 8).


## 4. Output contract

Schema `schema-v1.1` (Pydantic, `extra=forbid`, strict types), implemented in `src/ai_service.py`:

| Field | Type / allowed values | Rule |
|---|---|---|
| `answer` | string, max 1,200 characters | Non-empty when status is ANSWERED |
| `status` | ANSWERED, INSUFFICIENT_EVIDENCE, REFUSED, REVIEW | Exactly one |
| `source_refs` | list containing only `EVIDENCE-1` | ANSWERED requires exactly `["EVIDENCE-1"]` (FR2, RAI1) |

Parsing: the first complete JSON object is read (code fences tolerated); anything else is rejected. Because the model sometimes repeats the object until the token limit, trailing text is ignored.

Failure handling: invalid output → safe stop (REVIEW, execution status ERROR); the raw output is not forwarded; no retry, because greedy decoding returns the same text. Downstream mapping: ANSWERED / INSUFFICIENT_EVIDENCE → returned to the user; REFUSED → safe refusal message; REVIEW → stopped.

Tests (Observed, 23 Dec 2026): 14 synthetic outputs, 4 valid and 10 invalid (missing key, extra key, bad status, wrong type, answered without source, empty answer, unknown source, truncated JSON, plain text, empty string): 14/14 handled as expected. The 24 stored outputs from the A3 comparison were re-validated against the final schema: 24/24 valid, so the stricter schema did not change earlier results.

Limitation: structural validity does not show factual correctness; correctness is scored separately against the Week 5 rubric.

