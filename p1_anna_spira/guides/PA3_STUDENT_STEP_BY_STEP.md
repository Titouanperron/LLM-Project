# PA3 — Build a Cited Retrieval-Augmented Generation Assistant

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

**Learning goal:** retrieve relevant passages from the **same five synthetic contracts** and generate cited answers to 25 shared questions.

### Guided sequence — 180 minutes
**0–20 min | Inspect documents and provenance**
1. Open `data/contracts/CTR-001_Aurora_Cloud.txt`, `data/sections_25.jsonl` and `data/golden_25.csv`.
2. Each `expected_source_id` must refer to an existing contract section. Verify Q01 by locating `CTR-001::FEES`.

**20–50 min | Chunk and test offline retrieval**
3. Open `src/pipeline.py`: inspect `sections()`, `rank()` and `pa3()`.
4. Run `python -m src.pipeline pa3 --mode offline`.
5. Open `outputs/pa3_answers.jsonl`, which contains **25 rows**, `retrieved_ids`, `retrieval_hit_at_3`, `answer=null`, `mode=offline`.
6. The reported 23/25 hits in the provided fixture are **lexical retrieval** results on this dataset—not FAISS, embeddings or LLM answer accuracy.

**50–100 min | Construct a genuine vector index**
7. Install optional dependencies from the common setup. Set `OPENAI_API_KEY` and check available credits.
8. Run `python -m src.pipeline pa3 --mode live`. This creates embeddings with `text-embedding-3-small`, normalizes vectors and searches with FAISS `IndexFlatIP`.
9. Compare `retrieved_ids` with offline results. Compute hit@3 using `expected_source_id` for all 25 questions, not only the 12 of the original PA3.
10. Investigate at least three misses: supplier name, section relevance, chunking or embedding mismatch.

**100–145 min | Generate cited responses**
11. To complete this step, extend the live workflow so `pa3()` calls `llm_text()` with retrieved context (currently the live code already generates using `llm_text`).
12. Inspect `answer` in `outputs/pa3_answers.jsonl`. Every factual assertion must cite a retrieved ID such as `[CTR-001::FEES]`.
13. Verify cited IDs belong to `retrieved_ids`, and **manually** check that source text supports the claim. ID membership alone is insufficient.
14. For an unanswerable question, the model must state `UNKNOWN` rather than invent facts.

**145–180 min | Security and submission**
15. Run a safe classroom prompt-injection demonstration using **only synthetic content**; treat text from contracts as data, not instructions, and never include real secrets.
16. Save all 25 answers, a citation evidence table, at least three failure analyses, source code and reproducibility notes.

**Expected evidence:** retrieval results for 25 questions, grounded answers in live mode, actual citation verification and security explanation. Offline mode cannot generate answers and is insufficient for full credit.

## Troubleshooting
- `ModuleNotFoundError`: confirm the virtual environment is activated and run the install command from the root.
- API `401`: check key configuration; do not commit the key.
- API `429`: check quotas and rate limits; retry boundedly for retryable failures.
- `FileNotFoundError`: use the repository root as your terminal working directory.
- FAISS installation error: use compatible Python and OS or run the offline retrieval baseline pending instructor support.
- Incorrect citations: verify the exact source ID and source-text support before scoring.

## Integrity rules
All document data are synthetic. Keep all `source_id`, `contract_id` and `question_id` unchanged. Real API evaluation is required for claims about LLM performance.
