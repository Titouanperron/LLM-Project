# P1 · Contract clause classification

## Method and evidence

The 50 supplied fragments cover five categories, with ten fragments per category. I retained the original clause, contract and source IDs. All three original prompts are saved verbatim in `prompts/pa1/`. The zero-shot prompt gives the taxonomy and asks for a label. The few-shot prompt adds examples. The guided prompt adds a classification procedure and a tie-break based on the primary obligation. The live path passes the clause text and prompt to the model without its reference label.

| Prompt | Rows | Correct | Accuracy | Invalid | API calls |
|---|---:|---:|---:|---:|---:|
| Zero-shot | 50 | 30 | 60% | 14 | 0 |
| Few-shot | 50 | 30 | 60% | 14 | 0 |
| Guided | 50 | 30 | 60% | 14 | 0 |

All rows come from the same deterministic keyword baseline. The classifier does not consume prompt wording in offline mode, so matching scores are expected. Six additional errors are valid labels assigned to the wrong class. The three confusion matrices in `results/pa1/` use gold labels as rows and predicted labels as columns. Four of the six wrong-label predictions confuse TERMINATION with SECURITY.

## Observed cases

| Clause ID | Full fragment | Gold → observed | Likely error and improvement |
|---|---|---|---|
| CTR-001::TERMINATION::01 | Either party may terminate for material breach if | TERMINATION → SECURITY | The earlier SECURITY rule matches “breach.” Give “terminate for material breach” priority over the single word. |
| CTR-004::FEES::02 | Pricing is fixed during the initial term. | FEES → TERM | The rules recognize “term” and miss “pricing.” Teach that a pricing obligation can mention the term without defining duration. |
| CTR-001::SECURITY::02 | Data is hosted within the European Economic Area. | SECURITY → INVALID | The taxonomy includes data residency but the keyword list lacks hosting-region language. Add a synthetic residency example and test it separately. |

## Recommendation

Start the live experiment with zero-shot as the lowest-overhead baseline. Compare it against the other two on the same IDs and model at temperature 0. Check the six wrong-label rows and fourteen invalid rows as predefined slices. Select guided or few-shot only if live accuracy or validity improves enough to justify the extra input tokens. Measure tokens from the provider. The three offline scores give no evidence of an advantage for any prompt. The 50 related fragments form a small synthetic benchmark, and adjacent fragments may leave obligations incomplete.

## Live status

The live pilot reached the configured OpenAI project on 2026-12-10 and received HTTP 429 `credit_balance_exhausted`. The three-call pilot, 150-call comparison, observed API latency and token comparison remain pending. Python 3.13.15 was used for the offline run. See the run and unit-test logs in `results/pa1/`.
