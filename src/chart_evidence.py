"""Generate charts from the recorded data and leave absent experiments unplotted."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .pipeline import OUT

def load(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))

def save(fig, path):
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)

def draw_p1(root):
    paths = (
        (root / "results" / "pa1", "Offline keyword baseline"),
        (root / "results" / "live", "Live prompt comparison"),
        (OUT / "ollama" / "p1", "Ollama · Qwen 2.5 3B"),
    )
    for path, label in paths:
        if not (path / "comparison.csv").exists():
            continue
        variants = ("zero_shot", "few_shot", "guided")
        figure, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
        figure.suptitle(label + " · confusion matrices")
        vmax = 10
        for variant, axis in zip(variants, axes):
            cells = load(path / f"{variant}_confusion_matrix.csv")
            labels = list(cells[0])[1:]
            counts = [[int(cell[key]) for key in labels] for cell in cells]
            axis.imshow(counts, cmap="Blues", vmin=0, vmax=vmax)
            axis.set_title(variant.replace("_", " "))
            axis.set_xticks(range(len(labels)), labels, rotation=45, ha="right", fontsize=8)
            axis.set_yticks(range(len(cells)), [cell["gold_label"] for cell in cells], fontsize=8)
            axis.set_xlabel("Predicted label")
            for y, row in enumerate(counts):
                for x, count in enumerate(row):
                    axis.text(x, y, count, ha="center", va="center", color="white" if count > 6 else "#15324e")
        axes[0].set_ylabel("Reference label")
        save(figure, path / "confusion_matrices.png")

def draw_p3(directory=OUT):
    records = load(directory / "retrieval_comparison.csv")
    samples = [("Lexical", records, "lexical_hit")]
    live = [r for r in records if r["live_status"] == "ran"]
    if len(live) == len(records):
        samples.append(("Nomic embeddings" if directory.name == "ollama" else "Embeddings", live, "live_hit"))
    fig, axis = plt.subplots(figsize=(6, 2.8), layout="constrained")
    y = range(len(samples))
    totals = [sum(r[key] == "True" for r in data) for _, data, key in samples]
    axis.barh(list(y), totals, color="#215d78", height=0.45)
    axis.set_yticks(list(y), [name for name, _, _ in samples])
    axis.set_xlim(0, len(records))
    axis.set_xlabel("Questions with the expected source in the top three")
    for pos, count in zip(y, totals):
        axis.text(count - 0.4, pos, f"{count}/{len(records)}", ha="right", va="center", color="white")
    axis.set_title("P3 · Retrieval hit@3")
    save(fig, directory / "retrieval_hit_at_3.png")

def draw_p4():
    import json
    from .pipeline import ROOT
    root = ROOT / "p4_fixture" / "outputs"
    values = [json.loads((root / f"summary_{variant}.json").read_text())
              for variant in ("basic", "grounded", "guarded")]
    fig, axis = plt.subplots(figsize=(6, 3.8), layout="constrained")
    for row in values:
        cost = row["estimated_cost_usd"]
        quality = row["exact_match"]
        axis.scatter(cost, quality, color="#215d78")
        axis.annotate(f'{row["variant"]} · {row["mean_latency_ms"]:.0f} ms',
                      (cost, quality), xytext=(6, 4), textcoords="offset points")
    axis.set(xlabel="Illustrative cost per 25 requests (USD)", ylabel="Exact match",
             title="P4 · Standalone simulation", xlim=(0.0075, 0.037), ylim=(0.74, 1.06))
    save(fig, OUT / "fixture_tradeoffs.png")

def draw_local_rag():
    import json
    local = OUT / "ollama"
    report = local / "summary.json"
    if not report.exists():
        return
    variants = [row for row in json.loads(report.read_text())["rag"] if row["generated"] == 25]
    if not variants:
        return
    audited = all(row["audited"] == 25 for row in variants)
    metric = "correct_grounded" if audited else "hit_at_3"
    fig, axis = plt.subplots(figsize=(6, 3.8), layout="constrained")
    for index, row in enumerate(variants):
        x, y = row["p95_ms"] / 1000, row[metric]
        axis.scatter(x, y, color="#215d78")
        axis.annotate(f'Variant {row["variant"]}', (x, y),
                      xytext=(5, 7 if index % 2 == 0 else -15), textcoords="offset points")
    axis.set(title="P4 · Local Ollama variants at USD 0 API cost", xlabel="p95 wall time per question (s)",
             ylabel="Correct and grounded out of 25" if audited else "Expected source in top 3 out of 25",
             ylim=(0, 27))
    axis.margins(x=.2)
    save(fig, local / "rag_tradeoffs.png")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--p1", type=Path, default=Path("p1"))
    args = parser.parse_args()
    draw_p1(args.p1)
    draw_p3()
    local = OUT / "ollama"
    if (local / "retrieval_comparison.csv").exists():
        draw_p3(local)
    draw_p4()
    draw_local_rag()
