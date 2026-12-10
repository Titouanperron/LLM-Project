"""Run the original P1 experiment with a usage ledger and resumable CSVs."""
import argparse
import csv
from datetime import datetime, timezone
import importlib.util
import os
from pathlib import Path
import tempfile

from .provider import client

def run(root, pilot, output=None):
    spec = importlib.util.spec_from_file_location("pa1", root / "src" / "pa1_experiment.py")
    pa1 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pa1)
    target = output or root / "results" / ("pilot" if pilot else "live")
    origin = "ollama_local" if os.getenv("LLM_BACKEND") == "ollama" else "api"
    target.mkdir(parents=True, exist_ok=True)
    model = os.environ["OPENAI_MODEL"]
    provider = client("pa1_pilot" if pilot else "pa1")
    examples = pa1.load_rows()[:1 if pilot else 50]
    for variant in ("zero_shot", "few_shot", "guided"):
        path = target / f"{variant}_predictions.csv"
        existing = {}
        if path.exists():
            with path.open(newline="") as file:
                existing = {r["clause_id"]: r for r in csv.DictReader(file)}
            if any(r["model"] != model or r["origin"] != origin for r in existing.values()):
                raise ValueError(f"Incompatible existing results for {variant}")
        for row in examples:
            cid = row["clause_id"]
            if existing.get(cid, {}).get("status") == "ok":
                continue
            raw, status, ms, inp, out = pa1.call_live(provider, model, pa1.prompt_for(variant, row["clause_text"]))
            record = dict(clause_id=cid, contract_id=row["contract_id"], source_id=row["source_id"],
                          gold_label=row["section"], predicted_label=pa1.normalize(raw), raw_response=raw,
                          status=status, origin=origin, variant=variant, model=model, input_tokens=inp,
                          output_tokens=out, latency_ms=ms, run_timestamp=datetime.now(timezone.utc).isoformat())
            existing[cid] = record
            with tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8", dir=target, delete=False) as file:
                temporary = Path(file.name)
                writer = csv.DictWriter(file, fieldnames=record)
                writer.writeheader()
                writer.writerows(existing[r["clause_id"]] for r in examples if r["clause_id"] in existing)
            temporary.replace(path)
            if status in {"AuthenticationError", "PermissionDeniedError", "NotFoundError", "RateLimitError"}:
                raise RuntimeError(f"P1 provider stopped after {status}")
    summary = pa1.compare(target)
    if any(row["api_errors"] for row in summary):
        raise RuntimeError("P1 includes failed requests. Rerun to retry missing rows.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    run(args.root.resolve(), args.pilot, args.output)
