"""Estimate request costs from API-reported usage and published standard rates."""
from collections import defaultdict
from decimal import Decimal
import json

from . import checkpoint
from .pipeline import OUT, write_csv

STANDARD_RATES = {
    "gpt-4o-mini": ("0.15", "0.075", "0.60"),
    "gpt-4.1-mini": ("0.40", "0.10", "1.60"),
    "text-embedding-3-small": ("0.02", "0", "0"),
}

def totals(records):
    report = defaultdict(lambda: dict(success=0, failed=0, unpriced=0, input_tokens=0,
                                      cached_tokens=0, output_tokens=0, estimated_usd=Decimal("0")))
    for record in records:
        row = report[record["stage"]]
        usage = record["usage"]
        if not 200 <= record["status"] < 300:
            row["failed"] += 1
            continue
        row["success"] += 1
        model = record["model"] or ""
        rates = next((value for name, value in STANDARD_RATES.items()
                      if model == name or model.startswith(name + "-")), None)
        inp = usage.get("input_tokens", usage.get("prompt_tokens"))
        out = usage.get("output_tokens", usage.get("completion_tokens", 0))
        details = usage.get("input_tokens_details", usage.get("prompt_tokens_details")) or {}
        cached = details.get("cached_tokens", 0)
        if inp is None or out is None or cached is None or not 0 <= cached <= inp:
            row["unpriced"] += 1
            continue
        row["input_tokens"] += inp
        row["cached_tokens"] += cached
        row["output_tokens"] += out
        if not rates:
            row["unpriced"] += 1
            continue
        input_rate, cached_rate, output_rate = map(Decimal, rates)
        row["estimated_usd"] += ((inp - cached) * input_rate + cached * cached_rate + out * output_rate) / 1_000_000
    return [{"stage": stage, **row} for stage, row in sorted(report.items())]

def main():
    report = totals(checkpoint.read(OUT / "api_usage.jsonl"))
    if report:
        write_csv(OUT / "api_cost_by_stage.csv", report)
    print(json.dumps({
        "successful_http_responses": sum(r["success"] for r in report),
        "failed_http_responses": sum(r["failed"] for r in report),
        "successful_responses_without_price": sum(r["unpriced"] for r in report),
        "estimated_observed_usage_usd": str(sum(r["estimated_usd"] for r in report)),
    }, indent=2))

if __name__ == "__main__":
    main()
