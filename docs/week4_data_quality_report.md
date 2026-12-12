# Week 4 Data Quality & Bias Report — ResponsibleAI Navigator

Author: Saveetha Shree | Course: SAIA3113 AI Engineering | Date: 12 December 2026

Labels used: **Observed** (checked directly), **Inferred risk** (plausible but not proven), **N.V.** (Not Verified).

## 1. Project and Data Overview

| Field | Response |
|---|---|
| Project and purpose | ResponsibleAI Navigator: a citation-grounded question-answering assistant for responsible AI guidelines, for AI students and junior practitioners. Phase 1 uses the Malaysian AIGE only. |
| Two Topic 2 requirements | **FR1** (answer from the supported documents): needs complete, faithful extracted text. **FR2** (source reference for every answer): needs source identity and a page or section for each chunk. |
| Topic 3 pathway and data type | Pathway A (PDF/TXT): unstructured text, chunked into JSON Lines. |
| Audited output | Topic 3 **Part B**: `data/processed/prepared_text.jsonl` (513 chunks; kept in private storage, not committed). |
| Matching manifest | `data/week3_manifest.json` (source SHA-256 `53ad6738d33e80f2692319a8e48dbc170e54b363d4104680ba37c24c5ae20a93`; prepared-file SHA-256 `6965c1e4806d2f636934f3e503da221deabfb064c97d0c3dbdc219c258ea6a81`). The prepared file reloaded for this audit matched the manifest checksum. |
| Source and access status | S01: MOSTI *National Guidelines on AI Governance & Ethics* (public PDF, 138 pages, filename date 20241118). Page 1 states all rights reserved; permission for redistribution is N.V. |
| Population, unit and sample | Unit: one chunk. Population: 513 chunks. **Whole-population counts** were run for completeness, consistency, uniqueness, V1 and V2. **Manual sample**: 19 chunks (14 spread evenly, every 37th, plus 5 targeted: noisy record 50, last chunk, an image-credit chunk, a "principle" chunk and a "table" chunk) and **5 phrases** checked against the PDF. |
| Limitations | The 19-chunk sample is small and not random, so it cannot represent the whole document. PDF page numbers below are PDF-viewer pages (printed page numbers are about 9 lower; for example printed page 10 is viewer page 19). |

## 2. Five-Dimension Quality Scorecard

| Dimension | Finding | Evidence | Impact on the task | Decision |
|---|---|---|---|---|
| Completeness | **Observed:** all 513 chunks contain text and all six fields; the `page` field is empty in 513 of 513. PDF pages 3 and 138 have no extractable text (Topic 3 inspection). | Full population; Topic 3 notebook | Page-level citations (FR2, RAI1) are not yet possible | **Warning** |
| Consistency | **Observed:** one source, one source checksum and one processing method (`fixed-char-500`) across all 513 records. | Full population | Records are uniform and traceable | **Pass** |
| Accuracy | **Observed:** 5 of 5 sampled phrases matched the source PDF (chunks 0038, 0050, 0075, 0149, 0445; PDF pages 17, 19, 27, 48, 122). "AI" was misread as "Al" 13 times against 1,542 correct "AI" (about 0.8%), for example chunk 0482. | 5-item manual check; whole-corpus count | Text is faithful in the sample; rare misreads could cause search mismatches | **Pass** (sample), **Warning** (misreads) |
| Timeliness | **Observed:** the PDF states no publication date or version; the only date is in the filename (20241118). No check for a newer version or a superseding law was made. | First pages of the PDF; filename | Answers could become outdated if the AIGE is revised | **Review** (version N.V.) |
| Uniqueness | **Observed:** 0 exact duplicate chunks and 0 after whitespace and case normalisation; all record IDs unique. Near-duplicate detection was not run (N.V.). | Full population (513) | No duplicate-driven skew found | **Pass** |

## 3. Validation Findings

| Rule | Related requirement or risk | Condition | Tested | Result | Action |
|---|---|---|---|---|---|
| **V1** | FR2, RAI1: citations need a page | `page` field must not be empty | 513 chunks | 0 passed, **513 failed** (e.g. `NATIONAL-GUIDELINES-OF-AIGE-20241118-0001`) | **Warning**: acceptable for private prototyping; must be fixed before citation support is evaluated |
| **V2** | FR1; Topic 3 risk of fixed-length cutting | A chunk must not begin mid-sentence (first character not lowercase; approximate heuristic) | 513 chunks | 78 passed, **435 failed (85%)** (e.g. chunk 0050 starts "n of its output…"; chunk 0075 starts "nciples, but…") | **Warning and manual review**: re-chunk with sentence-aware splitting |

**Defect or exception:** the empty page field in all chunks is a **defect** (a known pipeline limitation). The cover chunk (0001) starting at a title is an **exception**. V2 is only a heuristic: a lowercase start is not always an error (for example in lists), and the 78 passes were not verified as true sentence starts.

## 4. Duplicate, Anomaly and Coverage Findings

**Duplicates and anomalies (observed).** No duplicates. Front matter and back matter are present in the chunks: chunks 1, 2, 4 (cover, copyright notice, contents), 6 and 7 (foreword) and 513 (reference list). Running headers ("PART A/B/C") or image credits appear in at least 66 of 513 chunks (about 13%; a lower bound, because only these two patterns were searched), for example chunks 48, 50 and 127. Two PDF pages have no extractable text.

**Coverage of two categories (keyword counts, not depth of coverage).**

| Category | Chunks mentioning (of 513) |
|---|---|
| Seven AIGE principles | Privacy and security 90; Transparency 84; Accountability 69; Fairness 49; Reliability, safety and control 49; Inclusiveness 38; Pursuit of human benefits and happiness 21 |
| Guidance by stakeholder | Organisations/business 78; Developers 48; Policy makers 33; End users 17 |

All seven principles and all four stakeholder groups appear in the corpus. The counts show where topics are mentioned, not how well they are explained, and broad keywords such as "security" and "business" can overstate coverage. Whether the corpus gives enough depth per principle is **N.V.** until retrieval is tested.

## 5. Bias Assessment

**Risk (pipeline-induced; Inferred risk).** *Preparation decision:* all 513 chunks, including cover, foreword, contents and references, were indexed without any section label, and cut at fixed 500-character boundaries. *Data gap:* the earliest chunks matching principle keywords are front matter or the introduction rather than detailed guidance (chunks 6 and 7 are the foreword; chunk 17 is the introduction listing all seven principles); 85% of chunks start mid-sentence; about 13% carry page furniture. *Potential effect:* a question such as "What is transparency?" could retrieve the foreword or overview instead of the definition, reducing correctness (NFR2) and citation support (RAI1), and the effect could differ by principle (RAI4). This is not proven unfairness. *Proposed control:* label chunks by section type, exclude or down-weight front matter and references, strip running headers, use sentence-aware page-tracked chunking, and report retrieval hit rate per principle.

**Representation note (Observed):** the corpus is a single English-language document, so no other source or language is represented in Phase 1.

## 6. Privacy, Rights and Governance

| Question | Record |
|---|---|
| Provenance and version | S01 from MOSTI (public PDF); matching manifest `data/week3_manifest.json`; checksums in Section 1. Publication date or version: **not stated in the document** (filename date 20241118). |
| Rights and permissions | Page 1 states all rights reserved and no reproduction without permission. Permission for the intended use and for redistribution: **N.V.** |
| Privacy and sensitive data | **Observed:** no private personal data in the 19 inspected chunks. The cover carries public organisational contact details and the reference list names cited authors. The other chunks were not reviewed (**N.V.**). Personal data is not needed for the system's purpose. |
| Consent or collection basis | Not applicable to the source (a published government document, not data collected from individuals). User queries will be handled under RAI5 (no personal data stored). |
| Ongoing maintenance | The author maintains the pipeline and prepared data; MOSTI owns the source. Revalidate when the source checksum changes, a new AIGE version or AI governance law is published, or the chunking method changes. |
| Safeguard / required action | The raw PDF and prepared chunks are kept in private storage and are not committed to GitHub; only manifests (hashes and metadata) are shared. Before any public deployment, obtain permission from MOSTI or link to the source instead of redistributing its text. |

## 7. Mitigation and Impact on Requirements

| Priority | Action | Owner and timing | Requirements affected | Residual risk |
|---|---|---|---|---|
| 1 | Re-chunk with sentence-aware, page-tracked splitting so every chunk carries a page; rerun V1 and V2 | Author; before retrieval and citation evaluation | FR2, RAI1, NFR2 (and the citation criteria in Topic 2) | Page numbers are PDF-viewer pages and may differ from printed pages; cuts may still occur at awkward points |
| 2 | Label chunks by section type; exclude or down-weight front matter and references; strip running headers; add an "Al" to "AI" normalisation rule | Author; same stage | FR1, NFR2, RAI3, RAI4 | Section labelling may be imperfect; other page furniture may remain |

Other risks that remain: two PDF pages without text, a single source and language, near-duplicates not checked, and rights **N.V.**

## 8. Quality-Gate Decision

**GO WITH CONDITIONS**, for the Part B output (`data/processed/prepared_text.jsonl`, 513 chunks of S01), used for **private Phase 1 prototyping and retrieval development only**. It is not cleared for public sharing or for citation-support evaluation.

**Evidence:** (1) `page` is empty in 513 of 513 chunks (V1); (2) 435 of 513 chunks (85%) start mid-sentence (V2); (3) 5 of 5 sampled phrases matched the source, with no duplicates and one consistent source and checksum; (4) redistribution rights and the publication version are not verified.

**Conditions:** complete the two priority improvements in Section 7 and rerun V1 and V2. V1 must pass and V2 failures should fall markedly before the data is used to evaluate citation support (FR2, RAI1).

**Why not HOLD:** no rights, privacy or quality issue prevents private development. **Why not GO:** the missing pages and mid-sentence cuts would undermine the project's own citation requirement.

**Re-review triggers:** after re-chunking; if the source checksum changes or a new AIGE version is published; when permission or licence status is confirmed; before adding S02 or S03.

## Appendix A: Supporting Evidence

**Sample inspected (19 chunks):** 1, 2, 4, 38, 48, 50, 75, 112, 149, 186, 223, 260, 297, 334, 371, 408, 445, 482, 513.

**Manual accuracy check against the source PDF (PDF-viewer pages):**

| Chunk | Phrase searched (shortened) | Result | PDF page |
|---|---|---|---|
| 0038 | "traces its nature and evolutions over the decades" | Match | 17 |
| 0075 | "a declaration of shared values, a common ground" | Match | 27 |
| 0149 | "companies should prioritize delivering dividends" | Match | 48 |
| 0445 | "adoption more effectively while upholding the 7 AI Principles" | Match | 122 |
| 0050 | "Image by Freepik" | Match | 19 |

**Evidence sources:** Topic 3 notebook (`notebooks/week3_pipeline.ipynb`), `docs/week3_data_inventory.md`, `docs/week3_pipeline_decisions.md`, `data/week3_manifest.json`, and the Week 4 audit cells run in Colab on the prepared file reloaded from private storage.
