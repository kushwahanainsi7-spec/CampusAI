# CampusAI — One-Page Submission Note

**Role:** Assignment 1 — AI and Data Science Intern (Reducate.ai / Planto.ai)  
**Project:** CampusAI — Private On-Device University Document Assistant  
**Target Hardware:** HP Victus, Windows 11, AMD Ryzen 5 5600H, 8 GB RAM (CPU-only, no NVIDIA GPU assumed)  
**Date:** December 2026

---

## 1. Tools & Technologies Used
- **Local LLM Engine:** Ollama (`qwen2.5:1.5b`, open-source, <4B parameters, ~986 MB quantized, `temperature=0`, `seed=42`, `num_ctx=4096`)
- **PDF & Table Extraction:** PyMuPDF (`pymupdf 2.3`) with `page.find_tables()` to preserve Markdown tables + dynamic printed-page offset detection
- **Embeddings & Vector Search:** `sentence-transformers/all-MiniLM-L6-v2` (384-dim CPU embeddings, 256-token max sequence length) + `faiss-cpu` (`IndexFlatIP` cosine similarity)
- **Backend / UI:** Python 3.13.5 (isolated `.venv`), CPU-only PyTorch (`2.16.0+cpu`), Streamlit (`1.69.0`), `psutil` (Python + Ollama RSS memory monitoring)
- **Data & Evaluation:** `openpyxl` (Excel workbook with live formulas), frozen 25-question JSON benchmark, CSV/JSON raw logs
- **Document Used:** Official **AICTE Model Curriculum for UG Degree Course in CSE (AI & DS), 2021** — 157 PDF pages (`https://www.aicte.gov.in/sites/default/files/CS%20(AIDS).pdf`)

## 2. Key Engineering Highlights & Honest Limits
- **100% On-Device & Offline-Ready:** Zero paid APIs or cloud inference. Works offline after first setup.
- **Explicit Token-Limit Audit:** Checked every chunk against `all-MiniLM-L6-v2`'s 256-token limit — **0/795** baseline chunks exceeded the limit (`max=235` tokens), whereas **14/471** experiment chunks (`chunk=800`) exceeded 256 tokens (`max=334` tokens), transparently documented rather than silently truncated.
- **Wrong-Page Citation Limitation:** The app cites the Rank #1 retrieved chunk, which can miss the exact target page on dense tables or multi-page courses (e.g., Q09, Q16, Q17, Q18).
- **Reproducible Evaluation (Latest `100% GPU` Runs):** Exact before/after results are in `results/comparison_summary.md` and `results/failure_analysis.md`:
  - **Baseline (`c=500, o=100`, recommended):** `795` chunks, `0` over limit, **5/5** auto exact refusals, avg **`6.980s`** (`ret=1.008s`, `gen=5.972s`), **Peak Combined RSS `1951.3 MB`** (`544.8` Py / `127.1` Ollama Srv / `1366.1` Runner). Separate: Private `4741.8 MB`, `ollama ps` VRAM/size **`1112.2 / 1112.2 MB` (`100% GPU`)**.
  - **Experiment (`c=800, o=100`):** `471` chunks, **`14` over 256-token limit**, **4/5** auto exact refusals, avg **`6.619s`** (`ret=0.439s`, `gen=6.180s`; generation was slightly slower, so do not claim chunk size sped up responses), **Peak Combined RSS `2197.1 MB`** (`548.3` Py / `131.3` Ollama Srv / `1644.6` Runner). Separate: Private `4812.4 MB`, `ollama ps` VRAM/size **`1112.2 / 1112.2 MB` (`100% GPU`)**.
  - **Human-Reviewed vs. AI-Assisted (separate):**
    - Baseline human-reviewed (`17/25`): **`11.5/17` (`67.6%`)**, `hal = 6/17` (`Easy 8.0/10`, `Hard 3.5/7`); AI-assisted unscored (`8/25`, `results/ai_assisted_review.csv`, NOT human): **`6.0/8` (`75.0%`)**, `hal = 1/8`.
    - Experiment human-reviewed (`0/25`): `pending`; AI-assisted unscored (`25/25`, NOT human): **`14.0/25` (`56.0%`)**, `hal = 6/25`.
- **Key Verdict:** Keep baseline (`c=500, o=100`) — zero token truncation, lower RSS memory, slightly faster generation, and `5/5` exact unanswerable refusals. See `results/failure_analysis.md` for the 3 worst failure modes and concrete fixes.

## 3. Time Spent Breakdown
| Phase | Activity | Approximate Time |
| --- | --- | --- |
| Setup & Environment | System audit, Ollama install, `qwen2.5:1.5b` pull, `.venv` + CPU PyTorch setup, embedding cache | ~35 min |
| Data & Pipeline | Official AICTE PDF download & verification, PyMuPDF table extraction, chunker + token audit, FAISS index | ~45 min |
| App & UX | Modular `src/` code, Streamlit UI, error handling, `setup.bat` / `run.bat`, portable paths | ~40 min |
| Evaluation & Analysis | Freeze 25 Qs, run baseline (500/100) & experiment (800/100), memory/timing logs, failure analysis | ~40 min *(+ human review)* |
| Research & Docs | 25 Indian private/deemed universities Excel sheet, 8 product sites review, README, pitch script | ~55 min |
| **Total (automated build + research)** | *Excluding user's manual score review & video recording* | **~3.5 hours** |

*(Update this table with your exact final session & video recording time before submitting.)*

## 4. What I Would Build in Week One at Reducate.ai / Planto.ai
1. **Multi-Document Campus Workspace:** Upload any course syllabus, exam circular, or lab manual (PDF/DOCX) per department with per-document citation badges and role-based access — directly pluggable into **Reducate.ai** / **CodingPro**.
2. **Hybrid Retrieval (BM25 + Dense + Token-Safe Table Chunking):** Fix course-code/table retrieval misses by combining keyword BM25 with FAISS dense vectors and keeping full Markdown tables intact inside token-capped chunks (`≤256` tokens).
3. **Evaluation & Audit Harness (PlantoOS-Aligned):** Convert the 25-question benchmark into an automated CI regression suite checking citation page accuracy, refusal precision, latency, and RAM budget whenever a model or prompt changes.
4. **Faculty & Student Feedback Loop:** Add one-click thumbs up/down + "Flag wrong page" in the UI so universities collect real anonymized failure cases locally and improve prompts safely without leaving campus servers.
5. **Lightweight Quantized Model Comparison:** Benchmark `qwen2.5:1.5b` vs. `qwen2.5:3b` and `phi3:mini` on 8 GB and 16 GB laptops to give colleges clear hardware-tier recommendations.
