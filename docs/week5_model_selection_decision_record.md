# Model Selection Decision Record (MSDR) — ResponsibleAI Navigator

Version: 0.1 (draft, Part A in progress) | Date: 13 Dec 2026 | Owner: Saveetha Shree

## A1. Decision context and traceability

| Field | Response |
|---|---|
| Project / task | ResponsibleAI Navigator: a citation-grounded Q&A assistant for AI/CS students and junior practitioners. It answers only from official responsible-AI guideline documents, refuses legal advice, and says "not found" when the document lacks the answer. Required capability: evidence-based English text QA with a cited source. Phase 1 corpus: Malaysia's National Guidelines on AI Governance and Ethics (AIGE) only. ASEAN and UNESCO documents are planned for Phase 2. |
| Topic 2 traceability | FR1 (answer from the documents), FR2 (source reference), FR4 (state when evidence is missing), FR5 (decline legal-advice queries); RAI1 (citation supports the answer, 100% presence, at least 90% match), RAI3 (correct abstention at least 90%); NFR1 (p90 latency under 8,000 ms), NFR2 (correct response rate at least 80%), NFR3 (cost under US$1 per 100 queries). Architecture constraint: the LLM sits after retrieval and before the grounding/citation check; Topic 5 uses static evidence, with no automatic retrieval. |
| Topic 3 output | `data/processed/prepared_text.jsonl` (513 chunks, private, not committed). Matching manifest: `data/week3_manifest.json`, record S01 (`NATIONAL-GUIDELINES-OF-AIGE-20241118.pdf`). Prepared SHA-256: `6965c1e4806d2f636934f3e503da221deabfb064c97d0c3dbdc219c258ea6a81`. Observed 13 Dec 2026: the file holds one source only, the AIGE. |
| Topic 4 gate | GO WITH CONDITIONS (see `docs/week4_data_quality_report.md`): private Phase 1 prototyping only, not for public sharing or citation-support evaluation. Conditions: page field empty in 513/513 chunks (V1), 85% of chunks start mid-sentence (V2), "Al"/"AI" misreads, publication date and redistribution rights Not Verified. |
| Permitted evaluation input | 10 questions written by me from AIGE chunks already spot-checked in Week 4, each with a short evidence excerpt. Kept private; only a redacted version is committed. Residual risk: citation pages are unreliable until re-chunking, so Topic 5 scores answer correctness, not page accuracy. |
| Required input and output | Input: a question plus a static evidence excerpt (English text). Output: a short answer with the supporting source, or "not found in the document", or a refusal with a redirect for legal-advice questions. |


## A2. Build / buy / adopt / adapt position

| Path | Judgement and evidence |
|---|---|
| Build | **Exclude.** There is no lawfully usable training corpus (the AIGE is "all rights reserved", per the Week 4 report) and no compute budget for training a model. The task does not need one. |
| Buy / consume | **Defer.** A provider-hosted API would send AIGE text to a third party while redistribution rights are Not Verified (Week 4 gate: private use only). Provider terms are not checked, so this path is not evaluated in Topic 5. Free-tier access does not mean zero TCO. |
| Adopt | **Selected path.** Existing open-weight instruction models are used without changing weights, run locally in Google Colab (CPU or T4 GPU). This is the least complex path that meets the requirements. |
| Adapt | **Defer.** There is no governed training set and no baseline gap yet. Revisit after the Topic 6 prompt/context work and Topic 7 retrieval if a persistent behaviour gap remains. |

Capability, access/hosting and adaptation are decided separately: capability = English evidence-based text QA; access = local open-weight; adaptation = none for now.

## A3. Selection criteria

| ID / Requirement | Hard / soft | Evidence needed | Threshold / priority | Verification stage |
|---|---|---|---|---|
| H1 / Topic 4 gate, RAI5 | HARD | Model runs locally, so no AIGE text goes to a third-party service | No external transmission of AIGE text | Before evaluation |
| H2 / FR1, FR4 | HARD | Model card: English instruction-following text generation | Accepts a question + evidence and returns text | Before evaluation |
| H3 / Important Constraints (free or low-cost access) | HARD | Licence and access: open weights, ungated, no purchase | Permissive licence; loads on a free Colab T4 | Before evaluation |
| H4 / NFR2, RAI3 (mini-eval proxy) | HARD | Score on the 10 private items | At least 8/10 correct; abstention probes answered correctly | During evaluation |
| S1 / NFR1 | SOFT | Median latency per successful call | Prefer lower; target under 8 s. With 10 items, p90 is unreliable, so median and max are reported | During evaluation |
| S2 / NFR3, effort | SOFT | Compute and setup effort | Prefer lower. A free tier is not zero TCO | Before and during evaluation |

Note: H4 adapts the 80% threshold of NFR2 to a 10-item sample. It is selection evidence, not proof of system accuracy.


## A3. Candidate evidence

| Item | Candidate A | Candidate B | Candidate C |
|---|---|---|---|
| Model ID | `Qwen/Qwen2.5-1.5B-Instruct` | `HuggingFaceTB/SmolLM2-1.7B-Instruct` | `microsoft/Phi-3.5-mini-instruct` |
| Revision (commit SHA) | `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` (last modified 2024-09-25) | `31b70e2e869a7173562077fd711b654946d38674` (last modified 2025-04-21) | `2fe192450127e6a83f7441aef6e3ca586c338b77` (last modified 2025-12-10) |
| Developer; task | Qwen Team; instruction-tuned text generation | Hugging Face (HuggingFaceTB); instruction following, summarisation, on-device use | Microsoft; instruction-tuned text generation for memory- and latency-limited settings |
| Size; context | 1.54B; 32,768 tokens (per model card) | 1.7B by name (the card page lists 2B); context not stated | 3.8B; 128K tokens (per model card) |
| Access path / runtime | Local, Transformers, Colab T4 GPU | Local, Transformers, Colab T4 GPU | Local, Transformers, Colab T4 GPU |
| Licence | Apache-2.0 | Apache-2.0 | MIT |
| Gated? (Observed via `huggingface_hub`, 13 Dec 2026) | No | No | No |
| Source / date checked | S01, 13 Dec 2026 | S02, 13 Dec 2026 | S03, 13 Dec 2026 |
| Test status | Pending (Part B) | Pending (Part B) | Pending (Part B) |

| Evidence ID | Source | Purpose |
|---|---|---|
| S01 | https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct (model card) | Identity, licence, size, context |
| S02 | https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct (model card) | Identity, licence, intended use, stated limitations |
| S03 | https://huggingface.co/microsoft/Phi-3.5-mini-instruct (model card) | Identity, licence, size, context, stated limitations |
| S04 | `docs/week4_data_quality_report.md` | Quality gate, rights and privacy constraints |
| S05 | `data/week3_manifest.json` | Source file and checksum traceability |
| S06 | `evaluation/week5_evaluation_results.csv` (to be created in Part B) | Quality, latency and failure evidence |

## A4. Seven-axis comparison

| Axis | A: Qwen2.5-1.5B | B: SmolLM2-1.7B | C: Phi-3.5-mini |
|---|---|---|---|
| Data privacy / provider handling | Local run, no AIGE text leaves Colab (S04) | Same | Same |
| Lineage / transparency / licence | Apache-2.0 (S01); training data details N.V. | Apache-2.0 (S02); training data details N.V. | MIT (S03); training data details N.V. |
| Performance evidence | Model card benchmarks are not AIGE QA. No comparable benchmark, so see Part B (S06) | Same; the card says output may be inaccurate or biased (S02) | Same; the card says factual knowledge is limited by size (S03) |
| Functionality required | English text QA from supplied evidence: capability stated, to be tested | Same | Same |
| Control / deployment flexibility | Full local control of settings | Same | Same |
| Cost / TCO | Free Colab compute only, not zero TCO. Estimate in Part B | Same | Same; larger model, likely slower (Inferred risk) |
| Engineering / operational effort | Load weights with Transformers. Smallest model | Load weights with Transformers | Load weights with Transformers. Largest model (3.8B) |

Public benchmarks were not used: no comparable benchmark exists for AIGE document QA.

## A5. Hard-filter results

| Candidate | Hard checks | Outcome | Reason / next action |
|---|---|---|---|
| A: Qwen2.5-1.5B-Instruct | H1 PASS (local); H2 PASS (model card); H3 PASS (Apache-2.0, ungated, loads on free T4 to be confirmed in Part B); H4 Pending evaluation | Eligible | Run in Part B |
| B: SmolLM2-1.7B-Instruct | H1 PASS; H2 PASS; H3 PASS (Apache-2.0, ungated); H4 Pending evaluation | Eligible | Run in Part B |
| C: Phi-3.5-mini-instruct | H1 PASS; H2 PASS; H3 PASS (MIT, ungated); H4 Pending evaluation | Eligible | Run in Part B; fall back to a shorter prompt if it fails to stop generating |

Pre-evaluation eligibility: all three pass the documentary, rights, privacy and deployment constraints. Performance thresholds (H4, S1) are Pending evaluation, not PASS.
