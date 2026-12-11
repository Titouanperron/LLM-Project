# PA1 — Reflection · Anna Spira

> Fill every `[TO FILL]` from `outputs/pa1_results.md` and `outputs/pa1_run_log.jsonl` after the live run.
> Never copy numbers from the offline or mock files: they are not LLM results.

## 1. Experiment record
| Item | Value |
|---|---|
| Model / provider | Claude Haiku (`--model haiku`, Anthropic), called through the Claude Code CLI (`claude -p`, provider `claude_cli`) with my own Claude account. Not gpt-4o-mini, not the OpenAI API, no API key. |
| Endpoint | `Claude Code CLI (student's own Claude login, claude -p)` (run log `endpoint_host`). Claude Code 2.1.341, no tools (`--tools ""`), custom system prompt. |
| Date of run (UTC) | 2026-12-11: zero finished 20:27:25, few 20:28:55, reasoning 20:30:48 (3-call pilot 20:25:44) |
| Sampling settings | Temperature: Claude Code default, **not settable** through the CLI (logged as `cli_default`). `max_output_tokens=8` is recorded in the log but is **not passed** to `claude -p`, so it was not enforced; every raw output was still a bare label. Same system prompt, same 50 IDs |
| Records | 50 clause IDs, identical for the 3 strategies |
| API calls | 150 + 0 retries (plus 3 pilot calls, logged separately) |
| Tokens in / out | zero 47,772 / 490 · few 39,351 / 370 · reasoning 51,501 / 370. Input tokens are as reported by Claude Code and **include the context Claude Code adds and caches** (cache reads + cache creation), so they are far above the prompt length: median per call 702 (zero), 784 (few), 1,027 (reasoning); one zero-shot call carried 13,240 (cache creation). Output tokens (median 7 per call) are also Claude Code's count, not the 1–2 tokens of the label. |

## 2. Results
| Strategy | Correct /50 | Accuracy | Correct on 48 unseen | Invalid labels | Input tokens |
|---|---|---|---|---|---|
| A Zero-shot | 48 | 96% | 46/48 | 0 | 47,772 |
| B Few-shot | 50 | 100% | 48/48 | 0 | 39,351 |
| C Reasoning / structured | 50 | 100% | 48/48 | 0 | 51,501 |

Median latency per call: 1,766 ms (zero), 1,744 ms (few), 2,142 ms (reasoning), end to end including CLI start-up.
Recall per class: 100% everywhere except SECURITY = 80% for zero-shot (2 SECURITY clauses predicted SERVICE LEVEL).
Confusion matrices: `outputs/confusion_matrix.csv`; full detail in `outputs/pa1_results.md`.

## 3. Failure analysis (at least three ambiguous clauses)
Before the run I listed the clauses most likely to fail. Confirm or reject each one with the real outputs.

| Clause | True label | Likely confusion | Why it is ambiguous | Observed? |
|---|---|---|---|---|
| `CTR-001::FEES::02` "The annual price may increase at renewal by at most 3%." | FEES | TERM | mentions *renewal*, a TERM keyword | Non: FEES in all 3 strategies |
| `CTR-004::FEES::02` "Pricing is fixed during the initial term." | FEES | TERM | mentions *initial term* | Non: FEES in all 3 strategies |
| `CTR-002::SERVICE_LEVEL::02` / `CTR-003::SERVICE_LEVEL::02` service credit (% of fee) | SERVICE LEVEL | FEES | money vocabulary (*credit*, *fee*) | Non: both SERVICE LEVEL in all 3 strategies |
| `CTR-001::TERMINATION::02` "not cured within 30 days following written notice." | TERMINATION | TERM | sentence fragment, no *terminate* word; *notice* + *days* look like TERM | Non: TERMINATION in all 3 (note: it is one of the 2 few-shot examples) |
| `CTR-003::TERMINATION::02` "a material breach after receiving written notice." | TERMINATION | SECURITY | *breach* is also a SECURITY word (data breach) | Non: TERMINATION in all 3 strategies |
| `CTR-005::TERMINATION::01` "A material breach may be" | TERMINATION | SECURITY | 5-word fragment, only *breach* | Non: TERMINATION in all 3 strategies |
| `CTR-004::SECURITY::01` "Supplier must inform Customer within 24" | SECURITY | SERVICE LEVEL | fragment: looks like a response-time SLA | **Oui** (zero-shot only): predicted SERVICE LEVEL; few-shot and reasoning correct |
| `CTR-004::TERM::02` "for 6 months unless Customer gives 30 days' notice." | TERM | TERMINATION | *notice* without *renew* | Non: TERM in all 3 strategies |

Not predicted in my list: `CTR-003::SECURITY::02` "Customer data within 48 hours of confirmation." was also classified SERVICE LEVEL by zero-shot (correct with few-shot and reasoning). Like `CTR-004::SECURITY::01`, it is the deadline half of a breach-notification sentence: without the word *breach*, a delay in hours reads like a response-time target. So the only real errors (2/150) are the same confusion, SECURITY fragments read as SERVICE LEVEL, and only without examples or definitions.

Root causes to discuss: (1) **chunking**, 20 of the 50 clauses (40%) are fragments of a sentence split in two,
so the label depends on the neighbouring fragment the model never sees; (2) **lexical overlap** between classes
(*breach*, *notice*, *fee*, *renewal*); (3) the dataset labels each fragment by its **section**, not by its own meaning.

## 4. Recommendation (decision rule fixed before reading the results)
- Pick the **simplest strategy** whose accuracy on the 48 unseen clauses is within **1 clause** of the best one;
  tie-break on input tokens (cost). Zero-shot < few-shot < reasoning in prompt length.
- Any strategy with invalid labels > 0 needs output validation before use.
- Recommendation: **B few-shot**. Best accuracy on the 48 unseen clauses is 48/48 (few-shot and reasoning). Zero-shot reaches 46/48 (48/50), 2 clauses behind, so it is outside the 1-clause margin. Few-shot is simpler than reasoning and cheaper: median 784 input tokens per call vs 1,027 for reasoning (about 243 fewer), and 50/50 vs 48/50 for zero-shot at about 82 more tokens per call than zero-shot (702). No strategy produced invalid labels, but validation of the label is kept anyway.
- Limits: 50 clauses = 1 clause is 2 accuracy points, so a difference of 1 to 2 clauses is not meaningful;
  synthetic data; one model (Claude Haiku via Claude Code CLI); one run at the CLI's default temperature, which I could not set to 0 (non-determinism not measured); token counts include Claude Code's own cached context, so they are not a clean measure of prompt cost.
- Next step for PA2: classify full sections (or pass the neighbouring fragment) instead of fragments,
  and send `INVALID` / low-confidence cases to a human instead of guessing.

## 5. Website vs API (asked in class)
Run 3 of the ambiguous clauses in the chat website of the same model and compare with the API output.
| Clause | Website answer | API answer | Difference |
|---|---|---|---|
| [TO FILL] | | | |
Expected: the website adds a hidden system prompt, its own temperature and often a full sentence instead of the label;
the API is configurable (temperature 0, max tokens, schema) and logs tokens, so it is the only reproducible option.
