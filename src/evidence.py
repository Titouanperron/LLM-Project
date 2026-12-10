"""Reproduce the P3/P4 evidence tables from recorded runs."""
import argparse
import csv
import json
import math
from pathlib import Path

from .pipeline import DATA, OUT, rows, write_csv
from .rag import citation_ids, strip_citations

def load(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

def keyed(path, expected):
    records = load(path)
    indexed = {r["question_id"]: r for r in records}
    if len(records) != len(indexed) or set(indexed) != expected:
        raise ValueError(f"Dataset mismatch in {path}")
    return indexed

def run(input_rate=None, output_rate=None, embedding_rate=None):
    gold = rows(DATA / "golden_25.csv")
    ids = {x["question_id"] for x in gold}
    canonical = keyed(OUT / "pa3_answers.jsonl", ids)
    lexical = keyed(OUT / "pa3_lexical.jsonl", ids)
    live_path = OUT / "pa3_live_C.jsonl"
    live = keyed(live_path, ids) if live_path.exists() else {}
    metrics = {r["question_id"]: r for r in rows(OUT / "pa4_evaluation.csv")}
    audit_path = OUT / "claim_audit.csv"
    audit = {(r["variant"], r["question_id"]): r for r in rows(audit_path)} if audit_path.exists() else {}
    comparison, evidence, cost = [], [], []
    for q in gold:
        qid, expected = q["question_id"], q["expected_source_id"]
        actual, baseline, semantic = canonical[qid], lexical[qid], live.get(qid)
        retrieved, answer = actual["retrieved_ids"], actual["answer"]
        cited = citation_ids(answer or "")
        reviewed = audit.get((actual.get("variant"), qid), {})
        has_claim = answer is not None and answer.strip() != "UNKNOWN"
        comparison.append(dict(
            question_id=qid, expected_source_id=expected,
            lexical_ids=baseline["retrieved_ids"], lexical_hit=expected in baseline["retrieved_ids"][:3],
            live_ids=semantic["retrieved_ids"] if semantic else None,
            live_hit=expected in semantic["retrieved_ids"][:3] if semantic else None,
            live_status=(semantic.get("error") or "ran") if semantic else "NOT RUN",
        ))
        evidence.append(dict(
            question_id=qid, question=q["question"], expected_source_id=expected,
            expected_answer=q["expected_short_answer"], retrieved_ids=retrieved,
            hit_at_3=expected in retrieved[:3], raw_answer=actual.get("raw_answer"),
            final_answer=answer, factual_answer=strip_citations(answer) if answer is not None else None,
            cited_ids=cited, retrieved_citation_valid=(bool(cited) and set(cited) <= set(retrieved)) if has_claim else None,
            gold_source_cited=(expected in cited) if has_claim else None,
            exact_match=metrics[qid]["exact_match"], token_f1=metrics[qid]["token_f1"],
            claim_support=reviewed.get("claims_supported",
                "PENDING MANUAL AUDIT" if has_claim else "N/A" if answer is not None else "NOT RUN"),
            factual_correctness=reviewed.get("factual_correct", "PENDING MANUAL AUDIT" if answer is not None else "NOT RUN"),
            audit_note=reviewed.get("audit_note"),
            mode=actual["mode"], error=actual.get("error"),
        ))
    for variant, name in (("A", "lexical + LLM"), ("B", "embedding + LLM"), ("C", "embedding + LLM + guard")):
        path = OUT / f"pa3_live_{variant}.jsonl"
        costs = dict(variant=variant, configuration=name, status="NOT RUN", requests=0,
                     errors=None, mean_ms=None, p95_ms=None, indexing_ms=None, input_tokens=None,
                     output_tokens=None, embedding_tokens=None, estimated_usd=None,
                     quality="NOT RUN", input_usd_per_m=input_rate, output_usd_per_m=output_rate,
                     embedding_usd_per_m=embedding_rate)
        if path.exists():
            records = list(keyed(path, ids).values())
            summary = json.loads((OUT / f"pa3_live_{variant}_run.json").read_text())
            timings = sorted(r["total_ms"] for r in records)
            errors = sum(bool(r["error"]) for r in records)
            generated = [r for r in records if r["generation_ms"] is not None]

            def sum_usage(items, key):
                values = [r[key] for r in items]
                return sum(values) if all(v is not None for v in values) else None

            inp = sum_usage(generated, "input_tokens")
            out = sum_usage(generated, "output_tokens")
            query = sum_usage(records, "query_embedding_tokens") if variant != "A" else 0
            embedding = query + (summary["index_tokens"] or 0) if query is not None else None
            amount = None
            if not errors and None not in (inp, out, embedding, input_rate, output_rate) and (
                embedding_rate is not None or not embedding
            ):
                amount = (inp * input_rate + out * output_rate + embedding * (embedding_rate or 0)) / 1e6
            checked = [audit.get((variant, r["question_id"])) for r in records]
            rate = "PENDING MANUAL AUDIT"
            if all(checked):
                correct = sum(r["factual_correct"] == "yes" and r["claims_supported"] == "yes" for r in checked)
                rate = f"{correct}/{len(checked)} correct and grounded"
            costs.update(status="OBSERVED", requests=len(records), errors=errors,
                         mean_ms=sum(timings) / len(timings), p95_ms=timings[math.ceil(0.95 * len(timings)) - 1],
                         indexing_ms=summary["index_ms"], input_tokens=inp, output_tokens=out,
                         embedding_tokens=embedding, estimated_usd=amount, quality=rate)
        cost.append(costs)

    write_csv(OUT / "retrieval_comparison.csv", comparison)
    write_csv(OUT / "p4_evidence.csv", evidence)
    write_csv(OUT / "cost_latency.csv", cost)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("input-rate", "output-rate", "embedding-rate"):
        parser.add_argument("--" + name, type=float, help="Verified USD per million tokens")
    args = parser.parse_args()
    run(args.input_rate, args.output_rate, args.embedding_rate)
