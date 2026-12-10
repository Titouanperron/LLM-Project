# P4 · Judge calibration protocol

Rubric v1 uses four dimensions. Scores run from 1 to 5. A 1 indicates an incorrect or unsupported claim, an unusable citation, or inappropriate abstention. A 3 indicates partial success with a material gap. A 5 indicates accurate content, fully supported claims, useful citations to the exact evidence, or appropriate abstention. Scores 2 and 4 are intermediate. Abstention is N/A for answerable questions. Grounding and citations are N/A for a correct abstention with no factual claims.

Five manually scored challenge pairs are in `judge_cases.csv`, outside the golden retrieval evaluation. The cases cover a wrong price, a correct number with a wrong source, an unanswerable question, unnecessary refusal and a partial answer. The evidence is looked up by canonical source ID. The judge receives each question, reference and excerpt. Anonymous A/B positions are assigned reproducibly using a seed of 42 for presentation order. Each pair is then presented in reversed order. A seed controls local ordering only.

Record the served judge model, rubric version, original anonymous position, scores, evidence ID, rationale and raw output. Compare per-case absolute deviations from human scores, paired score changes when order is reversed and changes in applicability. Report individual disagreements and recheck the evidence with a human. Five challenge pairs are too few to establish judge reliability.

The live judge pilot returned HTTP 429 `credit_balance_exhausted`. Calibration is **NOT RUN**. The manual labels and status appear in `outputs/judge_calibration.csv`. The command in the README writes a separate live result when configured.
