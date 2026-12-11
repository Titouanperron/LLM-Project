# Albert School · LLM Fundamentals · P2–P4

**Authors:** Anna Spira · Titouan Perron ([@Titouanperron](https://github.com/Titouanperron))

> Résultats live = run local Ollama (qwen2.5:3b, nomic-embed-text, gemma3:1b) du 2026-12-10 ; l'essai OpenAI a échoué (HTTP 429 crédits épuisés).

Python 3.13.15 and Pydantic 2.13.5 were used for the offline evidence. The dataset is synthetic. P4 uses the integrated CTR contract set for evaluation and a standalone fixture corpus for its simulation.

| Lab | Report | Primary evidence |
|---|---|---|
| P2 | [Technical report](reports/PA2_TECHNICAL_REPORT_R1B.md) | **Live (Ollama):** [25 extraction rows](outputs/ollama/pa2_ollama.jsonl), [run summary](outputs/ollama/summary.json) · *Offline, pas un résultat LLM:* [25 offline rows](outputs/pa2_r1b_offline.jsonl), [three demos](outputs/pa2_r1b_demo_evidence.json) |
| P3 | [Architecture and reflection](reports/PA3_ARCHITECTURE_AND_REFLECTION.md) | **Live (Ollama):** [variant A](outputs/ollama/pa3_live_A.jsonl), [variant B](outputs/ollama/pa3_live_B.jsonl), [variant C](outputs/ollama/pa3_live_C.jsonl), [retrieval comparison](outputs/ollama/retrieval_comparison.csv), [run summary](outputs/ollama/summary.json) · *Offline, pas un résultat LLM:* [canonical offline output](outputs/pa3_answers.jsonl), [offline retrieval comparison](outputs/retrieval_comparison.csv) |
| P4 | [Deployment decision](reports/deployment_recommendation.md) | **Live (Ollama):** [evaluation](outputs/ollama/pa4_evaluation.csv), [claim audit](outputs/ollama/claim_audit.csv), [judge calibration](outputs/ollama/judge_calibration_live.csv), [cost and latency](outputs/ollama/cost_latency.csv), [run summary](outputs/ollama/summary.json) · [failure cases](reports/five_case_failure_analysis.md), [judge protocol](reports/judge_protocol.md), [cache](reports/cache_test.md), [injection checks](reports/injection_log.md) · *Offline, pas un résultat LLM:* [offline evaluation](outputs/pa4_evaluation.csv), [evidence audit](outputs/p4_evidence.csv), [calibration](outputs/judge_calibration.csv), [cost and latency](outputs/cost_latency.csv) |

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

## Recorded live status

See [execution status](reports/live_execution_status.md) and [API cost by stage](outputs/api_cost_by_stage.csv) for the recorded run. The available data include the offline P1 confusion matrices, P3 lexical retrieval chart and P4 standalone fixture trade-off chart.

## P1 and consolidated reproduction

The repository includes an independent [P1 package](p1/README.md) with its original three prompts, input clauses and local evidence. P2–P4 share the top-level corpus. Configure `.env` locally using the names in `.env.example`.

```bash
python -m pip install -r requirements-live.txt
(cd p1 && python -m unittest discover -s tests -v)
(cd p1 && python -m src.pa1_experiment --variant all --mode offline)
(cd p1 && python -m src.pa1_experiment --compare)
python -m src.chart_evidence
```

Source the environment from the repository root using a trusted local shell file. The usage ledger stores endpoint, HTTP status, model, timings and token counts. It omits credentials, prompts and HTTP headers.

```bash
set -a
source .env
set +a
export LLM_USAGE_LEDGER="$PWD/outputs/api_usage.jsonl"
python -m src.preflight
python -m src.run_pa1 p1 --pilot
# Inspect each label and confirm the three requests succeeded.
python -m src.run_pa1 p1
python -m src.pa2_r1b --mode live --limit 3 --output outputs/pa2_live_pilot.jsonl
# Verify source IDs, numerical fields and evidence against the three source excerpts.
python -m src.pa2_r1b --mode live
for variant in A B C; do
  python -m src.rag --variant "$variant" --limit 2
  # Review both retrieved lists and answers before the full run.
  python -m src.rag --variant "$variant"
done
python -m src.pipeline pa4
python -m src.evidence --input-rate 0.15 --output-rate 0.60 --embedding-rate 0.02
python -m src.judge --limit 1
python -m src.judge
python -m src.live_security
python -m src.api_cost
python -m src.chart_evidence
```

P1, P2 and the RAG variants preserve successful rows between interrupted runs. Keep the model configuration and inputs fixed when resuming. Use separate output files when changing the experiment. Inspect error codes before retrying HTTP 429 responses. An exhausted balance requires a billing change. A temporary limit can be retried subject to the SDK or extractor retry budget.

Published [GPT-4o mini rates](https://developers.openai.com/api/docs/models/gpt-4o-mini), [GPT-4.1 mini rates](https://developers.openai.com/api/docs/models/gpt-4.1-mini) and [embedding rates](https://developers.openai.com/api/docs/models/text-embedding-3-small) were checked on 2026-12-10. The consolidated estimate applies those standard rates to actual response usage and includes pilots, judging and the security run when present. It is an estimate, since the invoice can reflect project-specific pricing and adjustments. Recheck rates on a new execution date.

## Zero-cost supplementary run on Mac

See [provider eligibility and selection](reports/provider_assessment.md). The reference OpenAI experiments are preserved. The local shell path unsets hosted API credentials and connects only to a cloud-disabled Ollama server on loopback. Download the local weights once and keep them outside Git.

```bash
python -m pip install -r requirements-live.txt
# In a separate terminal with the Ollama CLI installed:
export OLLAMA_HOST=127.0.0.1:11435
export OLLAMA_NO_CLOUD=1 OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_NUM_PARALLEL=1
ollama serve
# In the experiment terminal:
export OLLAMA_HOST=127.0.0.1:11435
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
ollama pull gemma3:1b
./run_ollama.sh manifest
./run_ollama.sh p1-pilot
./run_ollama.sh p2-pilot
./run_ollama.sh lexical
for variant in A B C; do ./run_ollama.sh "$variant-pilot"; done
./run_ollama.sh judge-pilot
# Inspect pilot validity, retrieved provenance, evidence and judge shape before full runs.
./run_ollama.sh p1
./run_ollama.sh p2
for variant in A B C; do ./run_ollama.sh "$variant"; done
./run_ollama.sh evaluate
./run_ollama.sh judge
./run_ollama.sh security
python -m src.local_summary
python -m src.chart_evidence
```

Local artifacts are written beneath `outputs/ollama`. Re-run a stage to resume by clause, section, question, or judge presentation. Keep the same data and model weights when resuming. Unsuccessful extraction rows remain explicit and can be retried. A failed stage exits nonzero. Use `LLM_PYTHON` to select an interpreter if it differs from `.venv/bin/python`.

### Observed local results

[Run summary](outputs/ollama/summary.json) · [Model digests](outputs/ollama/model_manifest.json) · [P1 confusion matrices](outputs/ollama/p1/confusion_matrices.png) · [P3 retrieval chart](outputs/ollama/retrieval_hit_at_3.png) · [P4 comparison](reports/deployment_recommendation.md)

The local batches completed at USD 0.00 external API cost. Guided prompting scored 48/50. The extractor retained all 25 rows, with 22 validated and 11 categories matching the reference. Nomic retrieval found all 25 expected sections in its top three. Each RAG variant had 21 correct and grounded answers in the claim audit, so the deployment decision remains **ITERATE**.
