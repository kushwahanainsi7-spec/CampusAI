"""Recalculate all evaluation metrics from baseline and experiment CSV/JSON files.

Use this after human review of `score` (1 / 0.5 / 0) and `hallucination` (yes / no).
If a file still contains 'pending human review', this script reports exact completion
counts honestly without fabricating any metric.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config


def _load_run(name: str) -> tuple[Dict, List[Dict]]:
    raw_path = config.RESULTS_DIR / f"{name}_raw.json"
    csv_path = config.RESULTS_DIR / f"{name}_results.csv"
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    with csv_path.open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return raw, rows


def _summarize(name: str, raw: Dict, rows: List[Dict]) -> Dict:
    ans_rows = [r for r in rows if r["difficulty"] in ("easy", "hard")]
    easy_rows = [r for r in rows if r["difficulty"] == "easy"]
    hard_rows = [r for r in rows if r["difficulty"] == "hard"]
    unans_rows = [r for r in rows if r["difficulty"] == "unanswerable"]

    def _parse_score(val: str) -> float | None:
        v = str(val).strip().lower()
        if v in ("1", "1.0"):
            return 1.0
        if v == "0.5":
            return 0.5
        if v in ("0", "0.0"):
            return 0.0
        return None

    all_scores = [_parse_score(r.get("score", "")) for r in rows]
    reviewed_all = all(s is not None for s in all_scores)

    def _avg_score(subset: List[Dict]) -> float | str:
        vals = [_parse_score(r.get("score", "")) for r in subset]
        if any(v is None for v in vals):
            return "pending human review"
        return round(sum(vals) / max(len(vals), 1) * 100.0, 1)

    def _sum_score(subset: List[Dict]) -> str:
        vals = [_parse_score(r.get("score", "")) for r in subset]
        if any(v is None for v in vals):
            return f"{sum(1 for v in vals if v is not None)}/{len(vals)} reviewed"
        return f"{sum(vals):.1f}/{len(vals)}"

    hal_vals = [str(r.get("hallucination", "")).strip().lower() for r in rows]
    if all(v in ("yes", "no") for v in hal_vals):
        hal_count = sum(1 for v in hal_vals if v == "yes")
        hal_rate = f"{hal_count}/{len(rows)} ({round(hal_count / len(rows) * 100, 1)}%)"
    else:
        hal_rate = "pending human review"

    auto_refusals = sum(1 for r in unans_rows if str(r.get("is_not_found", "")).strip().lower() == "true")

    mem = raw["memory_mb"]
    ol_ps = (raw.get("ollama_ps") or {}).get("after_eval") or {}
    return {
        "run_name": name,
        "chunk_size": raw["config"]["chunk_size"],
        "chunk_overlap": raw["config"]["chunk_overlap"],
        "num_chunks": raw["index_manifest"]["num_chunks"],
        "chunks_over_token_limit": raw["index_manifest"]["chunks_over_token_limit"],
        "easy_score": _sum_score(easy_rows),
        "hard_score": _sum_score(hard_rows),
        "answerable_accuracy_pct": _avg_score(ans_rows),
        "answerable_score": _sum_score(ans_rows),
        "unanswerable_refusals_score": _sum_score(unans_rows),
        "unanswerable_auto_exact_refusal": f"{auto_refusals}/{len(unans_rows)}",
        "overall_accuracy_pct": _avg_score(rows),
        "overall_score": _sum_score(rows),
        "hallucination_rate": hal_rate,
        "avg_response_time_s": raw["timing_summary"]["avg_response_time_s"],
        "avg_retrieval_time_s": raw["timing_summary"]["avg_retrieval_time_s"],
        "avg_generation_time_s": raw["timing_summary"]["avg_generation_time_s"],
        "peak_total_mb": mem["peak_total_mb"],
        "peak_total_private_mb": mem.get("peak_total_private_mb"),
        "peak_python_mb": mem["peak_python_mb"],
        "peak_ollama_mb": mem["peak_ollama_mb"],
        "peak_ollama_server_mb": mem.get("peak_ollama_server_mb"),
        "peak_ollama_runner_mb": mem.get("peak_ollama_runner_mb"),
        "peak_ollama_runner_private_mb": mem.get("peak_ollama_runner_private_mb"),
        "ollama_ps_size_mb": ol_ps.get("reported_size_mb"),
        "ollama_ps_vram_mb": ol_ps.get("reported_vram_mb"),
        "reviewed_complete": reviewed_all,
    }


def main() -> None:
    summaries = []
    for name in ("baseline", "experiment"):
        raw_path = config.RESULTS_DIR / f"{name}_raw.json"
        if not raw_path.exists():
            print(f"Skipping {name}: {raw_path} not found.")
            continue
        raw, rows = _load_run(name)
        summaries.append(_summarize(name, raw, rows))

    if not summaries:
        print("No evaluation results found.")
        return

    out_json = config.RESULTS_DIR / "comparison_metrics.json"
    out_json.write_text(json.dumps(summaries, indent=2), encoding="utf-8")

    lines = [
        "# CampusAI Before vs. After Evaluation Summary",
        "",
        "| Metric | " + " | ".join(f"{s['run_name'].title()} (c={s['chunk_size']}, o={s['chunk_overlap']})" for s in summaries) + " |",
        "| --- | " + " | ".join("---" for _ in summaries) + " |",
        "| Total Chunks | " + " | ".join(str(s["num_chunks"]) for s in summaries) + " |",
        "| Chunks Over 256-Token Limit | " + " | ".join(str(s["chunks_over_token_limit"]) for s in summaries) + " |",
        "| Easy (10 Qs) | " + " | ".join(str(s["easy_score"]) for s in summaries) + " |",
        "| Hard (10 Qs) | " + " | ".join(str(s["hard_score"]) for s in summaries) + " |",
        "| Answerable Accuracy (20 Qs) | " + " | ".join(
            f"{s['answerable_accuracy_pct']}% ({s['answerable_score']})" if isinstance(s["answerable_accuracy_pct"], (int, float)) else str(s["answerable_accuracy_pct"])
            for s in summaries
        ) + " |",
        "| Unanswerable Exact Refusal (5 Qs, auto) | " + " | ".join(str(s["unanswerable_auto_exact_refusal"]) for s in summaries) + " |",
        "| Unanswerable Score (5 Qs, reviewed) | " + " | ".join(str(s["unanswerable_refusals_score"]) for s in summaries) + " |",
        "| Overall Accuracy (25 Qs) | " + " | ".join(
            f"{s['overall_accuracy_pct']}% ({s['overall_score']})" if isinstance(s["overall_accuracy_pct"], (int, float)) else str(s["overall_accuracy_pct"])
            for s in summaries
        ) + " |",
        "| Hallucination Frequency | " + " | ".join(str(s["hallucination_rate"]) for s in summaries) + " |",
        "| Avg Response Time (s) | " + " | ".join(f"{s['avg_response_time_s']:.3f}" for s in summaries) + " |",
        "| Avg Retrieval Time (s) | " + " | ".join(f"{s['avg_retrieval_time_s']:.3f}" for s in summaries) + " |",
        "| Avg Generation Time (s) | " + " | ".join(f"{s['avg_generation_time_s']:.3f}" for s in summaries) + " |",
        "| Peak Combined RSS Memory (MB) | " + " | ".join(f"{s['peak_total_mb']:.1f}" for s in summaries) + " |",
        "| Peak Combined Private Memory (MB) | " + " | ".join(
            f"{s['peak_total_private_mb']:.1f}" if s.get("peak_total_private_mb") is not None else "n/a"
            for s in summaries
        ) + " |",
        "| Peak Python / Ollama Srv / Runner RSS (MB) | " + " | ".join(
            f"{s['peak_python_mb']:.1f} / {s['peak_ollama_server_mb']:.1f} / {s['peak_ollama_runner_mb']:.1f}"
            if s.get("peak_ollama_runner_mb") is not None
            else f"{s['peak_python_mb']:.1f} / {s['peak_ollama_mb']:.1f} (combined)"
            for s in summaries
        ) + " |",
        "| `ollama ps` Model Size / VRAM (MB) | " + " | ".join(
            f"{s['ollama_ps_size_mb']:.1f} / {s['ollama_ps_vram_mb']:.1f}"
            if s.get("ollama_ps_size_mb") is not None
            else "n/a"
            for s in summaries
        ) + " |",
        "",
    ]

    out_md = config.RESULTS_DIR / "comparison_summary.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"Saved: {out_json} and {out_md}")


if __name__ == "__main__":
    main()
