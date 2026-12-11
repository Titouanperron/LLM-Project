# PA2 — API Integration: Structured Contract Extraction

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

**Learning goal:** reuse the very same five contracts and canonical IDs; extract typed fields from **25 complete contract sections**, validate responses, and handle errors safely.

### Guided sequence — 180 minutes
**0–20 min | Recap PA1 and inspect inputs**
1. Open `data/sections_25.jsonl`; each line represents a full contract section with `source_id`, `contract_id`, `section`, `supplier`, `text`.
2. Compare one `source_id` with `data/clauses_50.csv`. The two clauses from a section share exactly that source ID.

**20–45 min | Test the data path**
3. Run `python -m src.pipeline pa2 --mode offline`.
4. Open `outputs/pa2_extractions.jsonl` and confirm 25 records; fields include `amount_mentioned`, `percentage_mentioned`, `evidence`, `source_id`.
5. This fixture uses regular expressions, not an LLM and **not Pydantic**; mark it as an offline parser baseline.

**45–100 min | Build the API extractor**
6. Study `parse_contract_section()` and `pa2()` in `src/pipeline.py`.
7. Install `openai` and `pydantic` (for this exercise: `python -m pip install 'pydantic>=2,<3'`). Add a `BaseModel` matching the extraction fields, allowing optional values to be `None`.
8. Replace manual live JSON parsing with `model_validate_json()` or the provider's structured-output feature supported by your SDK. **Always validate** `source_id`, `contract_id`, `section`, `supplier` against the input.
9. For a malformed response, log the failure and retry **at most twice** with validation feedback; never silently replace missing values with invented data.
10. Add exponential backoff for retryable rate limits, temporary connection errors and timeouts. Do **not** automatically retry authentication or malformed-request errors.
11. Run `python -m src.pipeline pa2 --mode live`, after ensuring quota and schema code are configured. Open the output and check `origin=api`.

**100–145 min | Test robustness**
12. Temporarily simulate invalid JSON, a missing `source_id`, and a timeout in a local test. Verify failures do not corrupt previous valid records.
13. Verify that `evidence` is an exact excerpt of the original source and not a paraphrase. Count how many rows required retries.
14. Inspect amount/percentage: absence must be `null`, not `0`.

**145–180 min | Submit**
15. Run the tests; save `outputs/pa2_extractions.jsonl`, Pydantic schema, error/retry log, 3 negative test cases, and a short design note.
16. PA3 will reuse **the same 25 source IDs**, though its embedding index is built from the original text (not generated extractions).

**Expected evidence:** 25 validated records, traceable provenance and a reproducible retry policy. The supplied live scaffold is intentionally a starting point, **not a complete production SDK implementation**.

## Troubleshooting
- `ModuleNotFoundError`: confirm the virtual environment is activated and run the install command from the root.
- API `401`: check key configuration; do not commit the key.
- API `429`: check quotas and rate limits; retry boundedly for retryable failures.
- `FileNotFoundError`: use the repository root as your terminal working directory.
- FAISS installation error: use compatible Python and OS or run the offline retrieval baseline pending instructor support.
- Incorrect citations: verify the exact source ID and source-text support before scoring.

## Integrity rules
All document data are synthetic. Keep all `source_id`, `contract_id` and `question_id` unchanged. Real API evaluation is required for claims about LLM performance.
