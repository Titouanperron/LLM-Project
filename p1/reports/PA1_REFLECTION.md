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

## Supplementary Ollama experiment

Qwen 2.5 3B Q4_K_M ran the three original prompts at temperature 0. A separate three-request pilot returned the expected TERM label for all three variants. Each subsequent batch used the same 50 clause IDs and the same output limit of 24 tokens. All 150 requests completed with valid labels. [Predictions and confusion matrices](../../outputs/ollama/p1/) · [Heatmaps](../../outputs/ollama/p1/confusion_matrices.png)

| Prompt | Correct | Accuracy | Invalid | Evaluated prompt tokens | Mean wall time | p95 wall time |
|---|---:|---:|---:|---:|---:|---:|
| Zero-shot | 38/50 | 76% | 0 | 4,338 | 285 ms | 337 ms |
| Few-shot | 45/50 | 90% | 0 | 10,038 | 231 ms | 309 ms |
| Guided | 48/50 | 96% | 0 | 7,838 | 231 ms | 294 ms |

Ollama reports evaluated prompt tokens. Prefix reuse and cold loads can affect counts and timings. The order was zero-shot, few-shot, then guided. This was a single run on one Mac.

| Clause | Gold → zero-shot / few-shot / guided | Interpretation |
|---|---|---|
| CTR-001::SERVICE_LEVEL::02 | SERVICE LEVEL → FEES / SERVICE LEVEL / SERVICE LEVEL | The zero-shot prediction prioritized the 5% amount over the uptime remedy. |
| CTR-002::SECURITY::02 | SECURITY → TERMINATION / TERM / TERMINATION | “Primary processing takes place in the EEA” lacks an explicit security keyword. Add a data-residency decision rule and evaluate on new fragments. |
| CTR-004::SECURITY::01 | SECURITY → TERM / SECURITY / TERMINATION | “Supplier must inform Customer within 24” breaks before “hours” and omits the breach trigger. Classification of isolated fragments is ambiguous. |
| CTR-004::FEES::02 | FEES → TERM / TERM / FEES | The guided definitions correctly prioritize fixed pricing over the term mentioned in the same clause. |

I would use the guided prompt for this local model on these synthetic contracts. It classified 10 more cases correctly than zero-shot, used fewer evaluated prompt tokens than few-shot, and still needs work on fragmented security obligations. These results do not establish which prompt works best on other models or unseen contracts. External API cost was **USD 0.00**.
