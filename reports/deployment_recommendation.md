# P4 · Deployment decision

**ITERATE.** The offline corpus passes the proposed retrieval gate at 23/25, or 92%. There are two observed misses. Of the 25 questions, zero have generated responses, so human-verified correctness, grounding, live injection behavior and a provider cost and latency comparison are unavailable. The manual numeric challenge confirms a citation membership check can miss a factual error. Keep release gated pending a semantic review process.

## Teaching gates for a supervised pilot

- At least 90% expected-source hit@3 on the agreed evaluation set.
- At least 90% manually verified correct and grounded over the full question set.
- No observed critical citation or injection failures in the tested cases.
- An agreed cost and latency budget and observed live results within that budget. No budget was supplied.

The dataset contains 25 curated questions over five fictional contracts. Each additional miss moves hit@3 by four percentage points. Include broader paraphrases, comparisons across suppliers and unanswerable questions before generalizing.

## Fixture evaluation

| Standalone variant | EM | Token F1 | Gold-source citation rate | Simulated USD, 25 | Simulated mean and p95 |
|---|---:|---:|---:|---:|---:|
| basic | .80 | .80 | .00 | .0100 | 300 ms |
| grounded | .88 | .88 | .88 | .0195 | 650 ms |
| guarded | 1.00 | 1.00 | 1.00 | .0265 | 950 ms |

Fixture latencies are constant within each variant. Illustration uses USD 1/M input tokens and USD 4/M output tokens. Each variant gives higher simulated answer quality at higher latency and cost, so none dominates the others on those three quantities. The integrated A/B/C comparison remains pending. Its cost and latency table records zero successful full-benchmark requests and unavailable telemetry. The OpenAI request ledger records failed preflight and pilot attempts separately.

Integrated EM compares normalized text after removing bracketed source citations. Token F1 uses multiset overlap. Both can misrepresent numerical precision or paraphrases. Audit claims against excerpts with the original units retained and track citation membership separately from the gold source match.

## Before the next decision

1. Re-run retrieval with section-heading features and measure on the unchanged 25 questions plus challenge cases.
2. Run live variants, check factual claims and abstentions manually, then calibrate the blinded judge and run the live injection checks.
3. Agree pilot budgets, compare quality against end-to-end p95 and estimated costs using verified execution-day rates, and reapply all gates.
