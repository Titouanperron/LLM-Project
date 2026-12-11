# PA1 — Prompt Engineering: Clause Classifier · Anna Spira (individual)

Classify the 50 synthetic contract clauses of `data/clauses_50.csv` into
TERM / FEES / SERVICE LEVEL / SECURITY / TERMINATION with **three prompt strategies**,
same model, same 50 clause IDs, same settings (temperature 0, max 8 output tokens).

| File | What it is |
|---|---|
| `src/pa1_strategies.py` | the 3 prompts (zero / few / reasoning), API call, bounded retry, run log |
| `src/pa1_score.py` | accuracy /50, accuracy on 48 unseen clauses, confusion matrix, error list |
| `prompts.md` | exact prompt versions (auto-generated) |
| `outputs/pa1_zero.csv`, `pa1_few.csv`, `pa1_reasoning.csv` | predictions, `origin=api` |
| `outputs/confusion_matrix.csv`, `outputs/pa1_results.md` | scores |
| `outputs/pa1_run_log.jsonl` | model, date, settings, number of API calls, tokens |
| `PA1_REFLECTION.md` | failure analysis + recommendation |
| `tests/test_pa1_strategies.py` | 5 extra tests (normalisation, prompts, few-shot provenance, retry policy) |

## Reproduce (from the repository root)
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-live.txt
python -m unittest discover -s tests -v                  # 13 tests OK (8 provided + 5 PA1)

export OPENAI_API_KEY="..."                              # never commit it; Windows: $env:OPENAI_API_KEY="..."
python -m src.pa1_strategies --strategy zero --limit 3   # small manual test (3 calls)
python -m src.pa1_strategies --strategy all              # 150 calls (3 x 50)
python -m src.pa1_score                                  # -> outputs/pa1_results.md + confusion_matrix.csv
```
Model: `OPENAI_MODEL` (default `gpt-4o-mini`). Alternative: `--provider anthropic` with `ANTHROPIC_API_KEY`.
`--provider mock` is a keyword heuristic for plumbing tests only: it writes to `outputs/mock/`,
is labelled `origin=mock_keywords_not_llm` and must never be reported as LLM accuracy.

## Design choices
- **Fair comparison**: only the user prompt changes. Same system prompt, model, temperature 0, output cap, 50 IDs.
- **Few-shot leakage control**: the 2 examples (`CTR-001::SERVICE_LEVEL::02`, `CTR-004::TERMINATION::02`,
  two different contracts) are also in the test set, so the scorer also reports accuracy on the 48 unseen clauses.
- **No invented labels**: an output that is not exactly one allowed label is stored as `INVALID` and counted as an error.
- **Reasoning strategy** asks the model to analyse silently and output only the label (no chain-of-thought requested).
- **Errors**: exponential backoff (max 3 retries) only for rate limit / timeout / connection / 5xx; 401 and 400 fail fast.

## Running through a compatible endpoint (proxy, local model)
Nothing is hard-coded. Set environment variables only:

| Endpoint format | Variables | Command |
|---|---|---|
| OpenAI-compatible (`/v1/chat/completions`) | `OPENAI_BASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL` | `python -m src.pa1_strategies --provider openai --strategy all` |
| Anthropic format (`/v1/messages`) | `ANTHROPIC_BASE_URL`, `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | `python -m src.pa1_strategies --provider anthropic --strategy all` |
| **Own Claude Code login (no key)** | `CLAUDE_CLI_MODEL` (default `haiku`) | `python -m src.pa1_strategies --provider claude_cli --strategy all` |
| Local Ollama (free) | `OPENAI_BASE_URL=http://localhost:11434/v1`, `OPENAI_API_KEY=ollama`, `OPENAI_MODEL=qwen2.5:3b` | `--provider openai` |

`outputs/pa1_run_log.jsonl` records the endpoint host and the model, so the report states which model really answered.

With `claude_cli`, temperature cannot be set (Claude Code default) and Claude Code may add cached context tokens; both are recorded in the CSV/run log and must be stated in the reflection.
