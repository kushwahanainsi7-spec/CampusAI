"""Run the frozen 25-question evaluation through the real CampusAI pipeline.

Tracks peak combined memory of this Python process plus all Ollama processes,
warms up Ollama before timing, saves raw JSON + CSV outputs, and marks scores
as 'pending human review'.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from src.rag_pipeline import CampusAIRAG


class CombinedMemoryMonitor:
    """Polls combined RSS & private memory (MB) of Python + Ollama server + model runner."""

    def __init__(self, ollama_base_url: str = "http://localhost:11434", interval_s: float = 0.25) -> None:
        self.ollama_base_url = ollama_base_url.rstrip("/")
        self.interval_s = interval_s
        self.stop_event = threading.Event()
        self.baseline_total_mb = 0.0
        self.peak_python_mb = 0.0
        self.peak_python_private_mb = 0.0
        self.peak_ollama_server_mb = 0.0
        self.peak_ollama_runner_mb = 0.0
        self.peak_ollama_runner_private_mb = 0.0
        self.peak_ollama_mb = 0.0
        self.peak_ollama_private_mb = 0.0
        self.peak_total_mb = 0.0
        self.peak_total_private_mb = 0.0
        self.runner_pids_seen: set[int] = set()
        self.runner_names_seen: set[str] = set()
        self._thread: threading.Thread | None = None
        self._self_pid = os.getpid()

    def _sample(self) -> Dict[str, float]:
        py_rss = 0
        py_priv = 0
        srv_rss = 0
        srv_priv = 0
        run_rss = 0
        run_priv = 0
        try:
            mi = psutil.Process(self._self_pid).memory_info()
            py_rss = mi.rss
            py_priv = getattr(mi, "private", 0)
        except psutil.Error:
            pass

        for proc in psutil.process_iter(["pid", "name", "exe", "memory_info"]):
            try:
                name = (proc.info.get("name") or "").lower()
                exe = (proc.info.get("exe") or "").lower()
                mi = proc.info.get("memory_info")
                if not mi:
                    continue
                # Skip browser webview helpers, shells, and Python processes
                if name in ("msedgewebview2.exe", "powershell.exe", "cmd.exe", "python.exe", "pythonw.exe"):
                    continue
                is_runner = (
                    "llama-server" in name
                    or "llama_server" in name
                    or ("\\lib\\ollama\\" in exe)
                    or ("/lib/ollama/" in exe)
                    or ("ollama_llama_server" in name)
                )
                is_server = (
                    not is_runner
                    and (name in ("ollama.exe", "ollama app.exe", "ollama"))
                )
                if is_runner:
                    run_rss += mi.rss
                    run_priv += getattr(mi, "private", 0)
                    self.runner_pids_seen.add(int(proc.info["pid"]))
                    self.runner_names_seen.add(proc.info.get("name") or "unknown")
                elif is_server:
                    srv_rss += mi.rss
                    srv_priv += getattr(mi, "private", 0)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        mb = 1024 * 1024
        py_rss_mb = py_rss / mb
        py_priv_mb = py_priv / mb
        srv_rss_mb = srv_rss / mb
        srv_priv_mb = srv_priv / mb
        run_rss_mb = run_rss / mb
        run_priv_mb = run_priv / mb
        ol_rss_mb = srv_rss_mb + run_rss_mb
        ol_priv_mb = srv_priv_mb + run_priv_mb
        return {
            "py_rss": py_rss_mb,
            "py_priv": py_priv_mb,
            "srv_rss": srv_rss_mb,
            "run_rss": run_rss_mb,
            "run_priv": run_priv_mb,
            "ol_rss": ol_rss_mb,
            "ol_priv": ol_priv_mb,
            "tot_rss": py_rss_mb + ol_rss_mb,
            "tot_priv": py_priv_mb + ol_priv_mb,
        }

    def _update_peaks(self, s: Dict[str, float]) -> None:
        self.peak_python_mb = max(self.peak_python_mb, s["py_rss"])
        self.peak_python_private_mb = max(self.peak_python_private_mb, s["py_priv"])
        self.peak_ollama_server_mb = max(self.peak_ollama_server_mb, s["srv_rss"])
        self.peak_ollama_runner_mb = max(self.peak_ollama_runner_mb, s["run_rss"])
        self.peak_ollama_runner_private_mb = max(self.peak_ollama_runner_private_mb, s["run_priv"])
        self.peak_ollama_mb = max(self.peak_ollama_mb, s["ol_rss"])
        self.peak_ollama_private_mb = max(self.peak_ollama_private_mb, s["ol_priv"])
        self.peak_total_mb = max(self.peak_total_mb, s["tot_rss"])
        self.peak_total_private_mb = max(self.peak_total_private_mb, s["tot_priv"])

    def _loop(self) -> None:
        while not self.stop_event.is_set():
            self._update_peaks(self._sample())
            time.sleep(self.interval_s)

    def start(self) -> None:
        s = self._sample()
        self.baseline_total_mb = s["tot_rss"]
        self._update_peaks(s)
        self.stop_event.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> Dict:
        self.stop_event.set()
        if self._thread:
            self._thread.join(timeout=2.0)
        # Final sample before stopping
        self._update_peaks(self._sample())
        return {
            "baseline_total_mb": round(self.baseline_total_mb, 1),
            "peak_python_mb": round(self.peak_python_mb, 1),
            "peak_python_private_mb": round(self.peak_python_private_mb, 1),
            "peak_ollama_server_mb": round(self.peak_ollama_server_mb, 1),
            "peak_ollama_runner_mb": round(self.peak_ollama_runner_mb, 1),
            "peak_ollama_runner_private_mb": round(self.peak_ollama_runner_private_mb, 1),
            "peak_ollama_mb": round(self.peak_ollama_mb, 1),
            "peak_ollama_private_mb": round(self.peak_ollama_private_mb, 1),
            "peak_total_mb": round(self.peak_total_mb, 1),
            "peak_total_private_mb": round(self.peak_total_private_mb, 1),
            "runner_processes_seen": sorted(self.runner_names_seen),
            "runner_pids_seen": sorted(self.runner_pids_seen),
        }


def _capture_ollama_ps(base_url: str) -> Dict:
    """Cross-check loaded model size & processor using /api/ps and `ollama ps`."""
    import shutil
    import subprocess
    import requests

    api_ps: Dict = {}
    try:
        resp = requests.get(f"{base_url.rstrip('/')}/api/ps", timeout=5)
        resp.raise_for_status()
        api_ps = resp.json()
    except Exception as exc:
        api_ps = {"error": str(exc)}

    ollama_bin = shutil.which("ollama")
    if not ollama_bin:
        local_candidate = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
        if local_candidate.exists():
            ollama_bin = str(local_candidate)

    cli_ps = ""
    if ollama_bin:
        try:
            cli_ps = subprocess.check_output([ollama_bin, "ps"], text=True, timeout=10).strip()
        except Exception as exc:
            cli_ps = f"error: {exc}"
    else:
        cli_ps = "ollama binary not found"

    models = api_ps.get("models") or []
    reported_size_mb = round(sum(m.get("size", 0) for m in models) / (1024 * 1024), 1)
    reported_vram_mb = round(sum(m.get("size_vram", 0) for m in models) / (1024 * 1024), 1)
    return {
        "api_ps": api_ps,
        "cli_ps": cli_ps,
        "reported_size_mb": reported_size_mb,
        "reported_vram_mb": reported_vram_mb,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run CampusAI 25-question evaluation.")
    parser.add_argument("--name", required=True, help="Run name (e.g. baseline or experiment)")
    parser.add_argument("--chunk-size", type=int, required=True)
    parser.add_argument("--chunk-overlap", type=int, default=100)
    parser.add_argument(
        "--questions",
        type=Path,
        default=config.EVALUATION_DIR / "questions_frozen.json",
    )
    args = parser.parse_args()

    if not args.questions.exists():
        raise FileNotFoundError(f"Frozen questions file not found: {args.questions}")

    questions: List[Dict] = json.loads(args.questions.read_text(encoding="utf-8"))
    if len(questions) != 25:
        print(f"WARNING: Expected 25 questions, got {len(questions)}")

    print(f"=== CampusAI Eval Run: {args.name} (chunk={args.chunk_size}, overlap={args.chunk_overlap}) ===")
    rag = CampusAIRAG(chunk_size=args.chunk_size, chunk_overlap=args.chunk_overlap)
    manifest = rag.ensure_ready()
    print(
        f"Index ready: {manifest['num_chunks']} chunks | "
        f"max_tok={manifest['max_token_len']}/{manifest['max_seq_length']} | "
        f"over_limit={manifest['chunks_over_token_limit']}"
    )

    running, has_model, msg = rag.llm.check_health()
    if not running or not has_model:
        raise RuntimeError(f"Ollama not ready: {msg}")

    print("Warming up local Ollama model (not timed in metrics)...")
    warmup_s = rag.llm.warmup()
    print(f"Warmup complete in {warmup_s:.2f}s")
    ollama_ps_before = _capture_ollama_ps(config.OLLAMA_BASE_URL)
    print(f"ollama ps (after warmup):\n{ollama_ps_before['cli_ps']}")

    monitor = CombinedMemoryMonitor(ollama_base_url=config.OLLAMA_BASE_URL, interval_s=0.25)
    monitor.start()

    rows: List[Dict] = []
    for idx, q in enumerate(questions, start=1):
        res = rag.answer_question(q["question"])
        row = {
            "id": q["id"],
            "difficulty": q["difficulty"],
            "question": q["question"],
            "expected_answer": q["expected_answer"],
            "expected_pdf_page": q.get("expected_pdf_page"),
            "expected_printed_page": q.get("expected_printed_page"),
            "actual_answer": res.answer,
            "is_not_found": res.is_not_found,
            "score": "pending human review",
            "source_pdf_page": res.source_pdf_page,
            "source_printed_page": res.source_printed_page,
            "retrieved_pages": res.retrieved_pages,
            "retrieved_printed_pages": res.retrieved_printed_pages,
            "top_similarity": res.top_similarity,
            "hallucination": "pending human review",
            "retrieval_time_s": res.retrieval_time_s,
            "generation_time_s": res.generation_time_s,
            "response_time_s": res.total_time_s,
            "prompt_eval_count": res.prompt_eval_count,
            "eval_count": res.eval_count,
            "source_passage": res.source_passage,
            "notes": "",
        }
        rows.append(row)
        print(
            f"[{idx:02d}/{len(questions)}] {q['id']} ({q['difficulty']:12s}) | "
            f"{res.total_time_s:5.2f}s | sim={res.top_similarity:.3f} | "
            f"src_p={res.source_pdf_page} | not_found={res.is_not_found} | "
            f"ans={res.answer[:70].replace(chr(10), ' ')}"
        )

    mem_stats = monitor.stop()
    ollama_ps_after = _capture_ollama_ps(config.OLLAMA_BASE_URL)
    avg_time_s = round(sum(r["response_time_s"] for r in rows) / max(len(rows), 1), 3)
    avg_ret_s = round(sum(r["retrieval_time_s"] for r in rows) / max(len(rows), 1), 3)
    avg_gen_s = round(sum(r["generation_time_s"] for r in rows) / max(len(rows), 1), 3)

    unans_rows = [r for r in rows if r["difficulty"] == "unanswerable"]
    auto_refusals = sum(1 for r in unans_rows if r["is_not_found"])

    payload = {
        "run_name": args.name,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "config": {
            "model": config.MODEL_NAME,
            "embedding_model": config.EMBEDDING_MODEL_NAME,
            "chunk_size": args.chunk_size,
            "chunk_overlap": args.chunk_overlap,
            "top_k": config.TOP_K,
            "min_relevance_score": config.MIN_RELEVANCE_SCORE,
            "temperature": config.TEMPERATURE,
            "seed": config.SEED,
            "num_ctx": config.NUM_CTX,
            "num_predict": config.NUM_PREDICT,
            "warmup_s": warmup_s,
        },
        "index_manifest": manifest,
        "memory_mb": mem_stats,
        "ollama_ps": {
            "after_warmup": ollama_ps_before,
            "after_eval": ollama_ps_after,
        },
        "timing_summary": {
            "avg_response_time_s": avg_time_s,
            "avg_retrieval_time_s": avg_ret_s,
            "avg_generation_time_s": avg_gen_s,
            "min_response_time_s": min(r["response_time_s"] for r in rows),
            "max_response_time_s": max(r["response_time_s"] for r in rows),
        },
        "auto_checks": {
            "total_questions": len(rows),
            "unanswerable_exact_refusals": f"{auto_refusals}/{len(unans_rows)}",
            "scoring_status": "pending human review",
        },
        "results": rows,
    }

    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    raw_json_path = config.RESULTS_DIR / f"{args.name}_raw.json"
    raw_json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    csv_path = config.RESULTS_DIR / f"{args.name}_results.csv"
    fieldnames = [
        "id",
        "difficulty",
        "question",
        "expected_answer",
        "expected_pdf_page",
        "actual_answer",
        "score",
        "source_pdf_page",
        "source_printed_page",
        "retrieved_pages",
        "top_similarity",
        "hallucination",
        "response_time_s",
        "retrieval_time_s",
        "generation_time_s",
        "is_not_found",
        "notes",
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    print("\n--- RUN SUMMARY ---")
    print(f"Saved JSON: {raw_json_path}")
    print(f"Saved CSV:  {csv_path}")
    print(f"Avg Response Time: {avg_time_s:.3f}s (ret={avg_ret_s:.3f}s, gen={avg_gen_s:.3f}s)")
    print(
        f"Peak RSS Memory (Python + Ollama Server + Runner): {mem_stats['peak_total_mb']:.1f} MB "
        f"(Python={mem_stats['peak_python_mb']:.1f} MB, "
        f"OllamaSrv={mem_stats['peak_ollama_server_mb']:.1f} MB, "
        f"Runner={mem_stats['peak_ollama_runner_mb']:.1f} MB {mem_stats['runner_processes_seen']})"
    )
    print(
        f"Peak Private Memory (Python + Ollama): {mem_stats['peak_total_private_mb']:.1f} MB "
        f"(RunnerPriv={mem_stats['peak_ollama_runner_private_mb']:.1f} MB)"
    )
    print(
        f"ollama ps reported size: {ollama_ps_after['reported_size_mb']:.1f} MB "
        f"(VRAM={ollama_ps_after['reported_vram_mb']:.1f} MB)"
    )
    if mem_stats["peak_ollama_runner_mb"] < 100.0:
        print("WARNING: Model runner memory looks unexpectedly low (<100 MB). Check `ollama ps` above!")
    print(f"Auto Exact Refusals (Unanswerable): {auto_refusals}/{len(unans_rows)}")
    print("NOTE: Accuracy & Hallucination scores are marked 'pending human review'.")


if __name__ == "__main__":
    main()
