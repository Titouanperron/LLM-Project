# LLM Fundamentals — Unified Labs v2 (PA1–PA4)

**One consistent synthetic dataset, one Python project, one cumulative student workflow.**

## Dataset contract
- `data/contracts/`: five fictional supplier contracts: CTR-001 through CTR-005.
- `data/clauses_50.csv`: 50 fragments (two for each of the 25 sections), used in PA1.
- `data/sections_25.jsonl`: 25 canonical sections, used in PA2 and indexed by PA3.
- `data/golden_25.csv`: 25 questions over the same five contracts, evaluated in PA3 and PA4.
- Stable identifiers: `contract_id` → `source_id=CTR-001::FEES` → `clause_id=CTR-001::FEES::01`; question uses `expected_source_id`.

## Quick start (offline integration check)
```bash
python -m venv .venv
# activate .venv (see guides)
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.pipeline all --mode offline
```
Expected: 8 passing tests, 50 PA1 rows, 25 PA2 rows, 25 PA3 rows, 25 PA4 rows, with **PA4 reading PA3 output directly**. Offline has no model-generated responses; PA4's generation metrics remain empty.

## Live calls (requires credits and credentials)
```bash
python -m pip install 'openai>=1.50,<3' 'numpy>=1.26,<3' 'faiss-cpu>=1.8,<2' 'pydantic>=2,<3'
# Set OPENAI_API_KEY as environment variable, NEVER commit it.
python -m src.pipeline pa1 --mode live
python -m src.pipeline pa2 --mode live
python -m src.pipeline pa3 --mode live
python -m src.pipeline pa4
```
**Caveats:** PA1's baseline CLI supplies a zero-shot prompt only; students implement and measure two additional strategies. PA2's live scaffold uses JSON parsing plus provenance checks; students implement Pydantic validation and bounded retries. PA3's embeddings+FAISS implementation is provided as an educational example but requires real dependency/API verification. PA4's built-in EM/F1 and citation-ID checks do not constitute full human/LLM-as-judge evaluation; students add judging, caching, cost and latency measurement.

## Where to start
Read `guides/PA1_STUDENT_STEP_BY_STEP.md`, then PA2, PA3 and PA4 in order. Instructor materials are distributed separately. All labs are designed for 180 minutes each, but the actual classroom duration has not been measured.
