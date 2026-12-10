# Albert School · LLM Fundamentals · P2–P4

Python 3.13.15 and Pydantic 2.13.5 were used for the offline evidence. The dataset is synthetic. P4 uses the integrated CTR contract set for evaluation and a standalone fixture corpus for its simulation.

| Lab | Report | Primary evidence |
|---|---|---|
| P2 | [Technical report](reports/PA2_TECHNICAL_REPORT_R1B.md) | [25 offline rows](outputs/pa2_r1b_offline.jsonl), [three demos](outputs/pa2_r1b_demo_evidence.json) |
| P3 | [Architecture and reflection](reports/PA3_ARCHITECTURE_AND_REFLECTION.md) | [Canonical output](outputs/pa3_answers.jsonl), [retrieval comparison](outputs/retrieval_comparison.csv) |
| P4 | [Deployment decision](reports/deployment_recommendation.md) | [Evaluation](outputs/pa4_evaluation.csv), [evidence audit](outputs/p4_evidence.csv), [failure cases](reports/five_case_failure_analysis.md), [judge protocol](reports/judge_protocol.md), [calibration](outputs/judge_calibration.csv), [cost and latency](outputs/cost_latency.csv), [cache](reports/cache_test.md), [injection checks](reports/injection_log.md) |

## Reproduce the offline evidence

Run from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.pipeline all --mode offline
python -m src.pa2_r1b --demo
python -m src.evidence
```

The canonical P3 file carries the same 25 question IDs as the P4 CSV. Offline lexical retrieval yields 23/25 hit@3. Model answers and generation scores are unavailable. The comparison and evidence tables explicitly carry pending live fields. Run the separate P4 fixtures from their own directory.

```bash
cd p4_fixture
python -m unittest discover -s tests -v
for variant in basic grounded guarded; do
  python -m src.fixture_runner --variant "$variant" > "outputs/summary_${variant}.json"
done
python -m src.cache_demo
cd ..
```

## Optional live experiments

These were not run in the evidence supplied here because no API key was configured. Use an authorized OpenAI project, keep the key in the local environment and choose accessible model versions. P2 expects an explicit `OPENAI_MODEL`. Use a Python version supported by your platform's FAISS wheel.

```bash
python -m pip install 'openai>=1.50,<3' 'numpy>=1.26,<3' 'faiss-cpu>=1.8,<2'
python -m src.pa2_r1b --mode live --limit 3 --output outputs/pa2_live_pilot.jsonl
# Inspect all pilot rows before running the full extraction.
python -m src.pa2_r1b --mode live
python -m src.rag --variant A
python -m src.rag --variant B
python -m src.rag --variant C
python -m src.pipeline pa4
python -m src.evidence
# Configure OPENAI_JUDGE_MODEL before running.
python -m src.judge
```

A uses lexical retrieval, B uses embeddings and C adds the citation guard to B. Save any live C run you want to retain before re-running C. The offline lexical run writes a separate baseline and preserves canonical C evidence when the live C file exists. Each live trial records request timings, model and token counts. Use `python -m src.evidence --help` for rate flags. Supply verified USD-per-million rates with pricing date and URL in the report to produce estimates. Estimates exclude the judge. End-to-end per-question time includes retrieval, one generation attempt and applicable guard processing. Indexing time is reported separately. Audit factual correctness, citation support and abstention manually after generation. Preserve manually audited CSVs before regenerating evidence.
