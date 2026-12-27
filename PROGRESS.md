# CampusAI — Progress Tracker

**Assignment:** Reducate.ai / Planto.ai — Assignment 1 (AI and Data Science Intern)  
**Deadline:** Monday, 28 December 2026 (tonight / before 12 AM)  
**Started:** 2026-12-27 15:37 IST  
**Last Updated:** 2026-12-27 20:01 IST  

## Work Sessions
- **Session 1 (2026-12-27, 15:37–15:45 IST):** System check, approvals, confirmed proceeding with Assignment 1 screenshot.
- **Session 2 (2026-12-27, 15:45–17:16 IST):** Installed CPU-only PyTorch & pinned packages in `.venv`, installed Ollama (`v0.40.26`), downloaded official 157-page AICTE PDF, cached `all-MiniLM-L6-v2`, built baseline (`500/100`) & experiment (`800/100`) FAISS indexes, wrote app/scripts/docs/Excel, pulled `qwen2.5:1.5b`, ran initial evals.
- **Session 3 (2026-12-27, 17:54–18:40 IST):** Backed up old eval results (`results/backup_pre_memfix/`), fixed `scripts/run_eval.py` to track Ollama model runner (`llama-server.exe`) RSS + private memory and cross-check `ollama ps` (`100% GPU`), re-ran both 25-question evaluations cleanly, verified university Excel workbook (159 formulas, 0 errors), smoke-tested Streamlit startup.
- **Session 4 (2026-12-27, 19:56–20:01 IST):** Preserved all user scoring (`results/baseline_results.csv` written by `score_tool.py`, 17/25 human-reviewed; never wrote to any CSV, never re-ran `run_eval.py`). Ran `recalc_metrics.py`, updated `README.md`, `results/failure_analysis.md`, `docs/ONE_PAGE_NOTE.md`, `docs/PITCH_SCRIPT_3MIN.md` with latest `100% GPU` RSS/VRAM/timing metrics and limitations (14 experiment chunks over 256-token limit, wrong-page citations, no claim chunk size sped up responses). Checked assignment booklet PDF (none in folder; only uploaded Assignment 1 image exists). Re-checked top 5 university URLs (`4/5 HTTP 200`, SRMIST `HTTP 403` to short UA). Tried live app query test — stopped honestly because Ollama is not currently running (`http://localhost:11434`). Updated `.gitignore` (excluding `.venv`, booklets, `results/backup_*/`, `results_before_*/`, `*_backup.csv`, `*_fixed.csv`), initialized Git, and committed locally (NOT pushed).

## Latest Verified Metrics (`100% GPU` Ollama Runs — DO NOT RE-RUN `run_eval.py`)
- **Baseline (`c=500, o=100`, recommended):** `795` chunks, **`0`** over 256-token limit, **`5/5`** auto exact unanswerable refusals, avg **`6.980s`** (`ret=1.008s`, `gen=5.972s`), **Peak Combined RSS `1951.3 MB`** (`544.8` Py / `127.1` Ollama Srv / `1366.1` Runner `llama-server.exe`). Separate: Combined Private `4741.8 MB` (Runner `1971.7 MB`), `ollama ps` VRAM/Size **`1112.2 / 1112.2 MB` (`100% GPU`)**.
- **Experiment (`c=800, o=100`):** `471` chunks, **`14`** over 256-token limit (max `334`), **`4/5`** auto exact unanswerable refusals, avg **`6.619s`** (`ret=0.439s`, `gen=6.180s` — *do not claim chunk size caused faster responses*), **Peak Combined RSS `2197.1 MB`** (`548.3` Py / `131.3` Ollama Srv / `1644.6` Runner `llama-server.exe`). Separate: Combined Private `4812.4 MB` (Runner `2040.9 MB`), `ollama ps` VRAM/Size **`1112.2 / 1112.2 MB` (`100% GPU`)**.
- **Human Review Status (read-only verified):**
  - `results/baseline_results.csv`: **17/25 human-reviewed** — Easy **`8.0/10`** (complete), Hard **`7/10` reviewed** (Q11–Q17; **Q18–Q20 pending**), Unanswerable **`0/5` reviewed** (**U01–U05 pending**). Overall accuracy & hallucination rate remain `pending human review`.
  - `results/experiment_results.csv`: **`0/25` human-reviewed** (all 25 pending).
  - `results/baseline_results_tab_backup.csv` & `results/backup_pre_memfix/` & `results_before_exp_rerun/`: kept untouched locally and excluded by `.gitignore`.

## Done
- [x] `recalc_metrics.py` run cleanly without modifying any CSV (`results/comparison_metrics.json`, `results/comparison_summary.md`)
- [x] `README.md`, `results/failure_analysis.md`, `docs/ONE_PAGE_NOTE.md`, `docs/PITCH_SCRIPT_3MIN.md` updated with latest `100% GPU` RSS/VRAM/timing metrics, 14-chunk token overflow, and wrong-page citation limitations
- [x] Checked assignment booklet PDF: **none exists** in workspace (only `data/AICTE_CS_AIDS_Model_Curriculum.pdf` + uploaded Assignment 1 image, which has no "For Everyone" section)
- [x] Top 5 university URLs live re-checked: **4/5 HTTP 200** (IIIT Hyderabad, BITS Pilani, IIIT Bangalore, VIT Vellore); SRMIST returned HTTP 403 to short UA (earlier returned HTTP 200 with full Chrome UA)
- [x] `.gitignore` hardened, `git init` completed, clean local commit created (excluding `.venv`, booklets, backups, temp indexes) — **NOT pushed**

## Not Done (Manual / Pending)
- [ ] **Finish human scoring:** Complete remaining 8 rows in `results/baseline_results.csv` (Q18–Q20, U01–U05) and 25 rows in `results/experiment_results.csv`, then run `.venv\Scripts\python.exe scripts\recalc_metrics.py`
- [ ] **Live app test (answerable cited + not-found):** Blocked here because Ollama was not running at `http://localhost:11434`; start Ollama and test in `run.bat`
- [ ] **Fresh-clone `setup.bat` / `run.bat` test:** Skipped to conserve quota (partial copy + `.venv` creation succeeded earlier)
- [ ] **Record 3-minute pitch video** (`docs/PITCH_SCRIPT_3MIN.md`) & update final time spent in `docs/ONE_PAGE_NOTE.md`
- [ ] **Push to GitHub:** Ask/confirm repo URL before pushing
