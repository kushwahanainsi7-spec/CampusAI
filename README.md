# CampusAI — Private On-Device University Document Assistant

**Reducate.ai / Planto.ai — Assignment 1 (AI and Data Science Intern)**

CampusAI is a **100% local, privacy-first Retrieval-Augmented Generation (RAG) assistant** built to run on a standard **8 GB RAM laptop** (zero paid API, zero cloud model; local Ollama used **100% GPU** on the test laptop via `llamacpp`, with CPU-only PyTorch for embeddings). It answers questions strictly from the official **157-page AICTE B.Tech CSE (AI & Data Science) Model Curriculum (2021)** and displays the **exact PDF page number, printed page number, and source passage** for every answer. When information is missing from the document, it refuses honestly with:

> `"I could not find this information in the provided document."`

---

## Quick Start (Under 10 Minutes on Windows)

> **Honest setup time:** ~5–9 minutes depending on internet speed (`qwen2.5:1.5b` is ~986 MB, CPU PyTorch + packages ~250 MB, embedding model ~90 MB). After the first setup, CampusAI works **100% offline**.

### Step 1: Prerequisites
- **Windows 10/11 (64-bit)**, 8 GB RAM or more, ~3 GB free disk space
- **Python 3.11–3.13** (`python --version`)
- **Ollama** — install from [https://ollama.com/download](https://ollama.com/download)

### Step 2: Clone & Run One-Command Setup
```bat
git clone <your-repo-url>
cd CampusAI
setup.bat
```
`setup.bat` automatically:
1. Creates an isolated `.venv` virtual environment
2. Installs **CPU-only PyTorch** and pinned packages from `requirements.txt`
3. Pre-downloads the lightweight local embedding model (`sentence-transformers/all-MiniLM-L6-v2`)
4. Pulls `qwen2.5:1.5b` via Ollama (if Ollama is installed)
5. Builds the baseline FAISS vector index (`chunk=500, overlap=100`)

### Step 3: Launch CampusAI
```bat
run.bat
```
*(Or manually: `.venv\Scripts\streamlit.exe run app.py`)*

If the FAISS index is missing, the app **builds it automatically** on first launch.

---

## Manual Setup (Alternative)
```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:1.5b
.venv\Scripts\python.exe scripts\build_index.py --chunk-size 500 --chunk-overlap 100
.venv\Scripts\streamlit.exe run app.py
```

---

## How CampusAI Works (Plain-Language RAG)

1. **Extract (`src/pdf_loader.py`):** PyMuPDF reads all 157 pages of the AICTE PDF, detects each page's **printed page number** (offset from PDF page number), and extracts structured curriculum tables into clean **Markdown tables** (`81` pages contain `113` detected tables).
2. **Chunk & Token Audit (`src/chunker.py`):** Splits each page into overlapping chunks while checking every chunk against the embedding model's **256-token limit** so chunks are never silently truncated.
   - Baseline (`chunk=500, overlap=100`): **795 chunks**, max `235` tokens, **0 chunks over limit**.
   - Experiment (`chunk=800, overlap=100`): **471 chunks**, max `334` tokens, **14 chunks over limit** (documented transparently!).
3. **Local Vector Search (`src/retriever.py`):** Embeds chunks on CPU with `all-MiniLM-L6-v2` (384-dim, normalized) and stores them in a local **FAISS `IndexFlatIP`** index (exact cosine similarity).
4. **Grounded Generation (`src/llm_client.py` + `src/rag_pipeline.py`):** Sends only the top-5 retrieved excerpts to **Ollama (`qwen2.5:1.5b`, `<4B` params)** with `temperature=0`, `seed=42`, and `num_ctx=4096`. If retrieval similarity is too low or the model cannot verify the answer in the excerpts, it returns the exact refusal string.
5. **Show Your Proof (`app.py`):** Every answer displays the exact **PDF Page**, **Printed Page**, **Response Time**, **Top Cosine Similarity**, **Source Passage Used**, and an expandable view of all top-5 retrieved chunks.

---

## Source Document
- **Title:** AICTE Model Curriculum for UG Degree Course in CSE (Artificial Intelligence & Data Science), 2021
- **Official Public URL:** [https://www.aicte.gov.in/sites/default/files/CS%20(AIDS).pdf](https://www.aicte.gov.in/sites/default/files/CS%20(AIDS).pdf)
- **Verified Page Count:** **157 PDF pages** (printed pages offset by `-1` from PDF page numbers, e.g., PDF p.15 = Printed p.14)
- **Metadata File:** [`data/source_url.txt`](data/source_url.txt)

---

## Evaluation & Before/After Experiment

All 25 frozen questions (**10 easy, 10 hard, 5 unanswerable**) are stored in [`evaluation/questions_frozen.json`](evaluation/questions_frozen.json) and run through the **real `CampusAIRAG` pipeline** with a warmed-up Ollama model and live `psutil` memory monitoring (Python process + Ollama processes combined).

```bat
:: Baseline (chunk 500, overlap 100)
.venv\Scripts\python.exe scripts\run_eval.py --name baseline --chunk-size 500 --chunk-overlap 100

:: Experiment (chunk 800, overlap 100 — nothing else changed)
.venv\Scripts\python.exe scripts\run_eval.py --name experiment --chunk-size 800 --chunk-overlap 100

:: Recalculate summary table after human review of CSV scores
.venv\Scripts\python.exe scripts\recalc_metrics.py
```

Raw outputs, comparison summaries, and failure analysis are saved in `results/`:
- `results/baseline_raw.json` & `results/baseline_results.csv`
- `results/experiment_raw.json` & `results/experiment_results.csv`
- `results/comparison_summary.md`
- `results/failure_analysis.md`
- `results/table_extraction_check.md`

### Key Measured Results (Before vs. After — Latest `100% GPU` Runs)
- **Baseline (`c=500, o=100`, recommended):** `795` chunks (**`0`** over 256-token limit), **5/5** auto exact unanswerable refusals, avg **`6.980s`** (`ret=1.008s`, `gen=5.972s`), **Peak Combined RSS `1951.3 MB`** (`Python 544.8` / `Ollama Srv 127.1` / `Runner llama-server.exe 1366.1 MB`). Separate metrics: Combined Private `4741.8 MB`, `ollama ps` VRAM/size **`1112.2 / 1112.2 MB` (`100% GPU`)**.
- **Experiment (`c=800, o=100`):** `471` chunks (**`14` chunks exceeded the 256-token embedding limit**, max `334` tokens), **4/5** auto exact unanswerable refusals, avg **`6.619s`** (`ret=0.439s`, `gen=6.180s` — *do not attribute total time difference to chunk size; generation was slightly slower*), **Peak Combined RSS `2197.1 MB`** (`Python 548.3` / `Ollama Srv 131.3` / `Runner llama-server.exe 1644.6 MB`). Separate metrics: Combined Private `4812.4 MB`, `ollama ps` VRAM/size **`1112.2 / 1112.2 MB` (`100% GPU`)**.
- **Human-Reviewed vs. AI-Assisted Status (reported separately — never mixed):**
  - **`results/baseline_results.csv` — Human-reviewed (`17/25`):** **`11.5/17` (`67.6%`)**, `hallucination = 6/17` (Easy **`8.0/10`**, Hard `3.5/7` on Q11–Q17; Q18–Q20 & U01–U05 pending).
  - **`results/ai_assisted_review.csv` — AI-assisted on unscored baseline rows (`8/25`, NOT human-reviewed):** **`6.0/8` (`75.0%`)**, `hallucination = 1/8` (Hard Q18–Q20: `1.0/3`, Unanswerable U01–U05: `5.0/5`).
  - **`results/experiment_results.csv` — Human-reviewed (`0/25`):** `pending human review`.
  - **`results/ai_assisted_review.csv` — AI-assisted on unscored experiment rows (`25/25`, NOT human-reviewed):** **`14.0/25` (`56.0%`)**, `hallucination = 6/25` (Easy `7.0/10`, Hard `2.5/10`, Unanswerable `4.5/5`).
- **Known Limitations:** (1) **14 experiment chunks** exceeded `all-MiniLM-L6-v2`'s 256-token limit; (2) **wrong-page citations** can occur when the cited Rank #1 chunk is not the exact target page (e.g., Q09, Q16, Q17, Q18); (3) `qwen2.5:1.5b` occasionally misreads dense table numbers even on the right page. Full evidence in [`results/failure_analysis.md`](results/failure_analysis.md).

---

## Project Structure
```text
CampusAI/
├── app.py                     # Streamlit web interface
├── config.py                  # Relative paths, model & chunking config
├── requirements.txt           # Pinned dependencies (CPU-only PyTorch)
├── setup.bat                  # One-command Windows setup
├── run.bat                    # One-command Windows launcher
├── .gitignore                 # Excludes .venv, model caches, temp indexes
├── PROGRESS.md                # Session-by-session build log
├── src/
│   ├── pdf_loader.py          # PyMuPDF extraction + Markdown tables + printed page numbers
│   ├── chunker.py             # Overlapping chunking + embedding token-limit checker
│   ├── retriever.py           # Local SentenceTransformer + FAISS cosine index
│   ├── llm_client.py          # Local Ollama REST client with health/error handling
│   └── rag_pipeline.py        # End-to-end grounded RAG orchestration
├── data/
│   ├── AICTE_CS_AIDS_Model_Curriculum.pdf
│   └── source_url.txt
├── evaluation/
│   └── questions_frozen.json  # Frozen 25-question benchmark (10E / 10H / 5U)
├── results/                   # Raw evaluation logs, CSVs & comparison report
├── university_research/
│   └── India_Private_Universities_AI_Campus_Scoring.xlsx
├── docs/
│   ├── PRODUCT_UNDERSTANDING.md
│   ├── PITCH_SCRIPT_3MIN.md
│   └── ONE_PAGE_NOTE.md
└── scripts/
    ├── build_index.py
    ├── verify_tables.py
    ├── run_eval.py
    ├── recalc_metrics.py
    └── build_university_excel.py
```

---

## Troubleshooting
- **"Ollama is not running":** Start the Ollama desktop app or run `ollama serve` in a terminal.
- **"Model 'qwen2.5:1.5b' is missing":** Run `ollama pull qwen2.5:1.5b` once while online.
- **Offline mode:** After running `setup.bat` once, disconnect Wi-Fi and run `run.bat` — both the embedding model and Ollama model load strictly from local cache.
- **Slow first answer:** The first query loads `qwen2.5:1.5b` into RAM (subsequent answers run much faster because `keep_alive="15m"` keeps it warm).
- **No cloud or paid APIs:** CampusAI makes zero calls to OpenAI, Anthropic, Gemini, or any remote inference endpoint.
