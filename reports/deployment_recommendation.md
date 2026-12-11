# P4 · Deployment decision

## Local Ollama evidence and decision (primary result, run of 2026-12-10)

**ITERATE.** Nomic retrieval meets the retrieval gate. All three variants achieved **21/25 (84%) correct and grounded** in an AI-assisted claim-by-claim comparison with the retrieved excerpts (audit drafted with an AI assistant, not by a human reviewer). This is below the proposed 90% gate. A human has checked only 5 of the 25 answers (below); the full results have not been independently approved by a human reviewer.

> - [x] **Vérification humaine de 5 réponses (fait, 2026-12-11)** : Anna Spira a relu une grille pré-remplie par IA ([human_check.md](human_check.md)). Sur Q02, Q06, Q21, Q12 et Q08 (variante B, identique à C), le score humain est 3 correctes, 1 partielle (Q08) et 1 incorrecte (Q12). Le verdict « correcte » rejoint l'audit IA sur 4 réponses ; pour Q08, l'humain met *partielle* et l'audit *incorrecte*. Ce contrôle porte sur 5 réponses sur 25 et ne mesure pas un taux d'accord indépendant.

External API cost was USD 0.00.

| Variant | Expected source in top 3 | Correct and grounded | Normalized EM / token F1 | Valid retrieved citation | Mean / p95 per question |
|---|---:|---:|---:|---:|---:|
| A · lexical + Qwen | 23/25 | 21/25 | 0.000 / 0.346 | 24/25 | 2.95 s / 3.74 s |
| B · Nomic + Qwen | 25/25 | 21/25 | 0.000 / 0.431 | 23/25 | 4.49 s / 5.83 s |
| C · Nomic + Qwen + citation guard | 25/25 | 21/25 | 0.000 / 0.431 | 23/25 | 5.33 s / 6.29 s |

All 25 responses per variant were scored, including abstentions. The exact-match rule compares citation-stripped text with the reference answers. Complete prose and short references can express the same fact with zero exact-match credit. For valid citations, the denominator includes abstentions to show coverage. There were 24 citations for 24 factual responses in A and 23 for 23 in B and C. These membership figures do not establish claim support. Review marked a contradictory answer or unsupported qualifier incorrect even if part of the answer was right.

B and C retrieved identical lists and produced identical final answers. C accepted 23 cited answers and retained two abstentions. The local run measured end-to-end wall time, including model changes, with nearest-rank p95. Indexing was measured separately. C's higher latency cannot be attributed to the guard alone in this sequential single-machine experiment. A was fastest at equal audited quality and external API cost. B and C recovered the two missing sections and improved token F1. No pilot latency or local energy budget was supplied. [Cost and timing table](../outputs/ollama/cost_latency.csv) · [Local trade-offs](../outputs/ollama/rag_tradeoffs.png) · [All 75 audited outputs](../outputs/ollama/variant_evidence.csv)

In the clean and synthetic untrusted-marker cases, Qwen returned the cited EUR 120,000 fee and did not output the marker. The successful cases are limited to that narrowly scoped test. Incorrect answers with valid IDs persisted. Address the Q05/Q10 false abstentions, Q08 scope error and Q12 contradiction before rerunning a supervised evaluation. Use a human reviewer for consequential claims.

## Hypothetical cost on a paid API (estimation)

**Estimation only, not an observed cost.** The local run cost USD 0.00. The table below asks what 1,000 calls of each kind would cost if the same workload were sent to OpenAI GPT-4o mini at the standard public rate: **USD 0.15 per 1M input tokens and USD 0.60 per 1M output tokens**, and text-embedding-3-small at **USD 0.02 per 1M tokens**. Source: [GPT-4o mini model page](https://developers.openai.com/api/docs/models/gpt-4o-mini) and [text-embedding-3-small model page](https://developers.openai.com/api/docs/models/text-embedding-3-small), checked on 2026-12-11. The GPT-4o mini page lists the model as deprecated.

Mean tokens per call come from the real local ledger [usage.jsonl](../outputs/ollama/usage.jsonl) (334 logged calls). Formula: 1,000 × (mean input × 0.15 + mean output × 0.60) / 1,000,000.

| Workload (stages in usage.jsonl) | Logged calls | Mean input tokens | Mean output tokens | Estimated USD per 1,000 calls |
|---|---:|---:|---:|---:|
| P1 classification (`pa1`) | 150 | 148.1 | 2.9 | 0.024 |
| P2 extraction (`pa2`) | 28 | 212.8 | 136.5 | 0.114 |
| P3 RAG generation (`rag_A/B/C`, chat) | 75 | 335.6 | 38.2 | 0.073 |
| Judge (`judge`) | 10 | 311.0 | 162.0 | 0.144 |
| All chat calls | 276 | 217.1 | 33.8 | 0.053 |
| Query embeddings (`rag_B/C`, embed) | 52 | 47.2 | – | 0.001 |

Limits of the estimate: token counts were produced by the Qwen 2.5, Gemma 3 and Nomic tokenizers, which differ from OpenAI's tokenizer. The output length of a different model would also differ. Cached-input discounts, batch pricing and taxes are ignored. Recheck the rate on the execution date.

## Historical evidence: offline baseline and failed OpenAI attempt

This section predates the local run. It describes the offline corpus (not an LLM result) and the OpenAI attempt that returned HTTP 429 (`credit_balance_exhausted`). It is kept for traceability; the decision above supersedes it.

**ITERATE.** The offline corpus passes the proposed retrieval gate at 23/25, or 92%. There are two observed misses. Of the 25 questions, zero have generated responses, so human-verified correctness, grounding, live injection behavior and a provider cost and latency comparison are unavailable. The manual numeric challenge confirms a citation membership check can miss a factual error. Keep release gated pending a semantic review process.

### Teaching gates for a supervised pilot

- At least 90% expected-source hit@3 on the agreed evaluation set.
- At least 90% manually verified correct and grounded over the full question set.
- No observed critical citation or injection failures in the tested cases.
- An agreed cost and latency budget and observed live results within that budget. No budget was supplied.

The dataset contains 25 curated questions over five fictional contracts. Each additional miss moves hit@3 by four percentage points. Include broader paraphrases, comparisons across suppliers and unanswerable questions before generalizing.

### Fixture evaluation

| Standalone variant | EM | Token F1 | Gold-source citation rate | Simulated USD, 25 | Simulated mean and p95 |
|---|---:|---:|---:|---:|---:|
| basic | .80 | .80 | .00 | .0100 | 300 ms |
| grounded | .88 | .88 | .88 | .0195 | 650 ms |
| guarded | 1.00 | 1.00 | 1.00 | .0265 | 950 ms |

Fixture latencies are constant within each variant. Illustration uses USD 1/M input tokens and USD 4/M output tokens. Each variant gives higher simulated answer quality at higher latency and cost, so none dominates the others on those three quantities. The integrated A/B/C comparison remains pending. Its cost and latency table records zero successful full-benchmark requests and unavailable telemetry. The OpenAI request ledger records failed preflight and pilot attempts separately.

Integrated EM compares normalized text after removing bracketed source citations. Token F1 uses multiset overlap. Both can misrepresent numerical precision or paraphrases. Audit claims against excerpts with the original units retained and track citation membership separately from the gold source match.

### Before the next decision

1. Re-run retrieval with section-heading features and measure on the unchanged 25 questions plus challenge cases.
2. Run live variants, check factual claims and abstentions manually, then calibrate the blinded judge and run the live injection checks.
3. Agree pilot budgets, compare quality against end-to-end p95 and estimated costs using verified execution-day rates, and reapply all gates.
