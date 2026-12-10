# Live execution status · 2026-12-10

The configured OpenAI project key was loaded from the local environment file. API requests reached the service, which returned HTTP 429 with `credit_balance_exhausted` for classification, structured extraction, embeddings, and judging. A repeat check after the reported top-up returned the same billing error. The request ledger shows 18 failed HTTP responses, including the first SDK retries and the later pilot and preflight attempts. There are zero successful responses and no provider-reported token usage in this ledger.

| Lab | Verified result | Blocked live work |
|---|---|---|
| P1 | 50 clauses per offline run, 30 correct, 14 invalid, three confusion matrices | Three-prompt live pilot, 150-request comparison, prompt-level latency and usage |
| P2 | 25 validated offline extractions and all three deterministic demos | Three-row structured extraction pilot, 25-row live run and live grounding audit |
| P3 | Lexical hit@3 23/25, with misses on Q15 and Q20 | Embedding retrieval, source comparison and grounded generation |
| P4 | 25 records joined by question ID, zero generated answers scored, separate fixture and guard checks | Live A/B/C benchmark, judge calibration, model behavior on synthetic security cases, report of live quality and timings |

The [cost summary](../outputs/api_cost_totals.json) estimates **USD 0.00** from observed token usage for these requests. No billing invoice was accessed. The [request ledger](../outputs/api_usage.jsonl) records HTTP response telemetry only. A successful account or models endpoint check does not establish that inference credits are available to the project.

After billing is active for this key, run the preflight and pilots in the [README](../README.md). Live success criteria and final judgment remain pending. The deployment recommendation is still **ITERATE**.

## Later zero-cost run

The preceding table records the historical OpenAI attempt. The supplementary, fully local Ollama run completed on the same canonical data without making any further hosted API requests. For the provider decision and local results, see the [provider assessment](provider_assessment.md), [machine-readable results](../outputs/ollama/summary.json), and [updated deployment evaluation](deployment_recommendation.md).
