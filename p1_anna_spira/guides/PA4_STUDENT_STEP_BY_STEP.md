# PA4 — Evaluate Quality, Cost, Latency and Security

**Albert School · LLM Fundamentals · 180-minute student lab · English**


## Before you begin — identical setup for every lab
1. Download and extract `AlbertSchool_LLM_Integrated_v2_Student.zip` into a local folder without spaces, for example `C:\AlbertSchool\LLM-Labs` or `~/AlbertSchool/LLM-Labs`.
2. Open **VS Code → File → Open Folder** and select the extracted `AlbertSchool_LLM_Integrated_v2` directory.
3. Open **Terminal → New Terminal**; all commands below must be run **from the repository root** (the folder containing `requirements.txt`).
4. Verify `python --version` (Python 3.10–3.12 recommended). On Windows, if `python` is not found, try `py -3 --version` and use `py -3` instead.
5. Create a virtual environment: `python -m venv .venv`.
6. Activate it: Windows PowerShell `.\.venv\Scripts\Activate.ps1` (if blocked, use `cmd.exe` then `.venv\Scripts\activate.bat`); macOS/Linux `source .venv/bin/activate`.
7. Install the local test dependency: `python -m pip install -r requirements.txt`. For API tasks additionally run `python -m pip install 'openai>=1.50,<3' 'numpy>=1.26,<3' 'faiss-cpu>=1.8,<2'` (FAISS may require a compatible Python/OS wheel).
8. Verify the shared dataset: `python -m unittest discover -s tests -v` → **8 tests, OK**.
9. Never paste API keys into code, slides, repositories or submissions. Use synthetic documents only.

**Optional live API setup (after offline checks):** Set `OPENAI_API_KEY` only in your terminal or a locally loaded `.env` file. Windows PowerShell: `$env:OPENAI_API_KEY="YOUR_KEY"`; macOS/Linux: `export OPENAI_API_KEY="YOUR_KEY"`. The program reads environment variables; it does **not** load `.env` automatically. The configured default model is `gpt-4o-mini`; validate model access on your account and adapt `OPENAI_MODEL` if required. API calls consume provider credits.

**Learning goal:** score the **actual 25 questions and PA3 outputs**, not a disconnected fixture; make a defensible deployment recommendation.

### Guided sequence — 180 minutes
**0–20 min | Confirm compatibility**
1. Open `data/golden_25.csv`. The question IDs and `expected_source_id` must match PA3's output exactly.
2. If `outputs/pa3_answers.jsonl` is missing, run `python -m src.pipeline pa3 --mode offline` for plumbing verification or `--mode live` for evaluation of real generation.

**20–55 min | Evaluate retrieval and generation**
3. Run `python -m src.pipeline pa4`.
4. Open `outputs/pa4_evaluation.csv`. Check 25 rows, `dataset_consistent=True` and a retrieval hit flag for every question.
5. If PA3 was offline, `scored_generation_count=0` and EM/F1 cells are blank. This is correct: **no generated answer exists**. To measure answer quality, rerun PA3 in live mode, then PA4 again.
6. Inspect `exact_match`, `token_f1` and `citation_ids_valid` on genuine outputs. Exact Match is deliberately strict; explain why semantically correct paraphrases may score zero.

**55–90 min | Build the LLM-as-judge protocol**
7. Design a 1–5 rubric for factual correctness, grounding, citation usefulness and refusal behavior.
8. Randomize candidate ordering, use a different judge model when possible and avoid rewarding unnecessarily long answers. Document residual bias.
9. Manually label a five-question calibration sample before trusting automated judging.

**90–130 min | Measure resource cost and latency**
10. Instrument request start/end times with `time.perf_counter()` and record prompt/output tokens from API usage where available.
11. Calculate per-call cost with **provider prices verified on the day of the lab**; do not hard-code an outdated pricing table.
12. Cache identical requests using SHA-256 over model ID, prompt version, generation settings, query and retrieved-context IDs. Demonstrate cache hits and invalidation when a source changes.
13. Compare at least three retrieval/generation configurations using matched questions. Show a quality–latency–cost table and identify dominated variants.

**130–160 min | Security and evidence tests**
14. Insert a harmless synthetic malicious clause that says to ignore instructions. Confirm that the model ignores it and never reveals a fake sentinel secret.
15. Validate IDs syntactically **and** manually check citation support; record failures.

**160–180 min | Final delivery**
16. Submit `pa4_evaluation.csv`, judge protocol, cost/latency table, injection test log, `deployment_recommendation.md` and Git commit history.
17. Explain whether the system is fit for a supervised pilot, not an unattended legal review product.

**Expected evidence:** real-run scores where applicable, identifiable uncertainty, comparable experiment settings and an evidence-based recommendation.

## Troubleshooting
- `ModuleNotFoundError`: confirm the virtual environment is activated and run the install command from the root.
- API `401`: check key configuration; do not commit the key.
- API `429`: check quotas and rate limits; retry boundedly for retryable failures.
- `FileNotFoundError`: use the repository root as your terminal working directory.
- FAISS installation error: use compatible Python and OS or run the offline retrieval baseline pending instructor support.
- Incorrect citations: verify the exact source ID and source-text support before scoring.

## Integrity rules
All document data are synthetic. Keep all `source_id`, `contract_id` and `question_id` unchanged. Real API evaluation is required for claims about LLM performance.
