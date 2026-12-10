"""Summarize measured Ollama outputs without merging them with other backends."""
from collections import Counter
import json
from math import ceil
from statistics import mean

from . import checkpoint
from .pipeline import DATA, OUT, exact_match, rows, token_f1, write_csv
from .rag import citation_ids, strip_citations

def latency(values):
    samples = sorted(values)
    return dict(mean_ms=round(mean(samples), 2), p95_ms=round(samples[ceil(.95 * len(samples)) - 1], 2))

def run():
    local = OUT / "ollama"
    report = {}
    if (local / "p1/comparison.csv").exists():
        report["p1"] = []
        for summary in rows(local / "p1/comparison.csv"):
            records = rows(local / "p1" / f"{summary['variant']}_predictions.csv")
            report["p1"].append({
                **summary, **latency([float(r["latency_ms"]) for r in records]),
                "input_tokens": sum(int(r["input_tokens"] or 0) for r in records),
                "output_tokens": sum(int(r["output_tokens"] or 0) for r in records),
            })
    extracted = checkpoint.read(local / "pa2_ollama.jsonl")
    if extracted:
        report["p2"] = {
            "rows": len(extracted), "status_counts": dict(Counter(r["status"] for r in extracted)),
            "category_matches": sum(r["extraction"] is not None and r["section"] == r["extraction"]["category"]
                                    for r in extracted),
            **latency([r["elapsed_s"] * 1000 for r in extracted]),
        }
    gold = {r["question_id"]: r for r in rows(DATA / "golden_25.csv")}
    comparison = []
    audit = {}
    path = local / "claim_audit.csv"
    if path.exists():
        audit = {(r["variant"], r["question_id"]): r for r in rows(path)}
    report["rag"] = []
    for variant in "ABC":
        predictions = checkpoint.read(local / f"pa3_live_{variant}.jsonl")
        if not predictions:
            continue
        records = []
        seen = set()
        for row in predictions:
            qid = row["question_id"]
            reference = gold[qid]
            if qid in seen or row["expected_source_id"] != reference["expected_source_id"]:
                raise ValueError(f"Dataset mismatch for {variant}/{qid}")
            seen.add(qid)
            answer = row["answer"]
            factual = strip_citations(answer) if answer else None
            cited = citation_ids(answer or "")
            manual = audit.get((variant, qid), {})
            records.append(dict(
                variant=variant, question_id=qid, question=reference["question"],
                reference=reference["expected_short_answer"], expected_source_id=reference["expected_source_id"],
                retrieved_ids=row["retrieved_ids"], raw_answer=row["raw_answer"], final_answer=answer,
                citation_ids=cited, citation_valid=bool(cited) and set(cited) <= set(row["retrieved_ids"]),
                exact_match=exact_match(factual, reference["expected_short_answer"]) if factual else None,
                token_f1=token_f1(factual, reference["expected_short_answer"]) if factual else None,
                factual_correct=manual.get("factual_correct"), claims_supported=manual.get("claims_supported"),
                audit_note=manual.get("audit_note"), error=row["error"],
            ))
        comparison.extend(records)
        scored = [r for r in records if r["exact_match"] is not None]
        reviewed = [r for r in records if r["factual_correct"] in {"yes", "no"}]
        report["rag"].append(dict(
            variant=variant, questions=len(records), generated=len(scored),
            hit_at_3=sum(gold[r["question_id"]]["expected_source_id"] in r["retrieved_ids"][:3] for r in records),
            em=round(mean(r["exact_match"] for r in scored), 4) if scored else None,
            f1=round(mean(r["token_f1"] for r in scored), 4) if scored else None,
            citation_valid=sum(r["citation_valid"] for r in scored),
            audited=len(reviewed), correct_grounded=sum(r["factual_correct"] == "yes" and
                                                       r["claims_supported"] == "yes" for r in reviewed),
            cost_usd=0, **latency([r["total_ms"] for r in predictions]),
        ))
    if comparison:
        write_csv(local / "variant_evidence.csv", comparison)

    judges = local / "judge_calibration_live.csv"
    if judges.exists():
        data = rows(judges)
        diffs = [float(r["absolute_difference"]) for r in data if r["absolute_difference"]]
        swapped = [r for r in data if r["presentation"] == "2"]
        report["judge"] = dict(
            presentations=len({(r["case"], r["presentation"]) for r in data}),
            comparable_dimension_scores=len(diffs),
            mean_absolute_difference=round(mean(diffs), 3) if diffs else None,
            applicability_disagreements=sum(r["applicability_disagreement"] == "True" for r in data),
            order_score_changes=sum(bool(r["order_difference"]) and float(r["order_difference"]) > 0 for r in swapped),
            order_applicability_changes=sum(r["order_applicability_changed"] == "True" for r in swapped),
        )
    usage = checkpoint.read(local / "usage.jsonl")
    report["usage"] = dict(attempts_with_http_response=len(usage),
                           successful=sum(200 <= r["status"] < 300 for r in usage), external_api_cost_usd=0)
    (local / "summary.json").write_text(json.dumps(report, indent=2) + "\n")

if __name__ == "__main__":
    run()
