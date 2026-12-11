# PA1 — Prompt Engineering: Build a Clause Classifier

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

**Learning goal:** classify 50 contractual clauses (TERM, FEES, SERVICE LEVEL, SECURITY, TERMINATION), compare prompt strategies on identical inputs, and understand the difference between a test fixture and a real LLM result.

### Guided sequence — 180 minutes
**0–20 min | Understand the common dataset**
1. Open `data/clauses_50.csv` in VS Code. Confirm the columns `clause_id, contract_id, supplier, section, clause_text, source_id, source_file`.
2. Filter by `contract_id`. There should be 10 snippets per contract; section labels provide reference truth, **not model-generated predictions**.
3. Open one source document, `data/contracts/CTR-001_Aurora_Cloud.txt`, and match a CSV clause to its section.

**20–45 min | Establish an offline plumbing baseline**
4. Run `python -m src.pipeline pa1 --mode offline`.
5. Open `outputs/pa1_predictions.csv`. Check **50 rows**, unique `clause_id` and `origin=fixture_label_not_llm`.
6. IMPORTANT: this copies reference labels. **Do not report 100% LLM classification accuracy** based on this file.

**45–100 min | Run a real model**
7. Configure `OPENAI_API_KEY` using the instructions above. First run a small manual test before processing 50 rows. The live CLI currently processes all 50 rows, so make sure your quota is sufficient.
8. Run `python -m src.pipeline pa1 --mode live`; inspect `origin=api` in the resulting CSV.
9. Add two alternative prompt templates in a copy of `src/pipeline.py`: (A) zero-shot, (B) few-shot with two examples from **different contracts**, (C) reasoning-focused instructions asking the model to analyze silently and output **only one label**. Never require private chain-of-thought output.
10. Run the same 50 clause IDs and same model/settings for each strategy; save distinct files `outputs/pa1_zero.csv`, `outputs/pa1_few.csv`, `outputs/pa1_reasoning.csv` (rename after each run).

**100–145 min | Score fairly**
11. Compare `predicted_section` to `true_section` using a spreadsheet or Python; calculate `accuracy = correct / 50`.
12. Report the confusion matrix. Inspect at least three ambiguous clauses and identify why they failed.
13. Record prompt, model, date, sampling settings and approximate number of API calls.

**145–180 min | Submit**
14. Verify your modified code still passes `python -m unittest discover -s tests -v`.
15. Submit three prediction CSV files, prompt versions, confusion matrix, `PA1_REFLECTION.md` and a README with reproducible commands.

**Expected evidence:** 50 distinct clause IDs per strategy, no keys in Git, counts and results corresponding to real model calls. The offline baseline alone is incomplete.

## Troubleshooting
- `ModuleNotFoundError`: confirm the virtual environment is activated and run the install command from the root.
- API `401`: check key configuration; do not commit the key.
- API `429`: check quotas and rate limits; retry boundedly for retryable failures.
- `FileNotFoundError`: use the repository root as your terminal working directory.
- FAISS installation error: use compatible Python and OS or run the offline retrieval baseline pending instructor support.
- Incorrect citations: verify the exact source ID and source-text support before scoring.

## Integrity rules
All document data are synthetic. Keep all `source_id`, `contract_id` and `question_id` unchanged. Real API evaluation is required for claims about LLM performance.
