# CampusAI — Progress Tracker

**Assignment:** Reducate.ai / Planto.ai — Assignment 1 (AI and Data Science Intern)  
**Deadline:** Monday, 28 December 2026 (tonight / before 12 AM)  
**Started:** 2026-12-27 15:37 IST  
**Last Updated:** 2026-12-27 20:13 IST  

## Work Sessions
- **Session 1–4:** Built full CampusAI app, AICTE 157-page PDF + FAISS indexes (`500/100` & `800/100`), frozen 25 questions, `100% GPU` eval reruns with `llama-server.exe` runner RSS + `ollama ps` VRAM tracking, 25-university Excel workbook (159 live formulas, 0 errors), hardened `.gitignore`, initialized local Git commit (`0724c95`).
- **Session 5 (2026-12-27, 20:10–20:13 IST):** Started Ollama daemon (`ollama serve`) and Streamlit daemon (`http://localhost:8501`, `HTTP 200 ok`). Chrome DevTools remote debugging was unavailable so automated browser screenshot capture could not run; live RAG queries executed against the running Ollama daemon instead. Wrote `results/ai_assisted_review.csv` covering all 33 unscored rows (8 baseline + 25 experiment) — strictly separated from human review. Re-ran `recalc_metrics.py`, updated `README.md`, `results/failure_analysis.md`, `docs/ONE_PAGE_NOTE.md`, `docs/PITCH_SCRIPT_3MIN.md` showing **human-reviewed** and **AI-assisted** results separately. Verified **5/5** Top Five university homepages (`HTTP 200` + AI/CS/accreditation content confirmed). Checked secrets/exclusions cleanly.

## Human-Reviewed vs. AI-Assisted Scores (Strictly Separate)
- **Baseline (`c=500, o=100`, `100% GPU`, `795` chunks, `0` over limit, `5/5` exact refusals, `6.980s` avg, `1951.3 MB` peak RSS, `1112.2 MB` VRAM):**
  - Human-reviewed (`results/baseline_results.csv`, **17/25**): **`11.5/17` (`67.6%`)**, `hal = 6/17` (`Easy 8.0/10`, `Hard 3.5/7` on Q11–Q17; Q18–Q20 & U01–U05 pending).
  - AI-assisted unscored (`results/ai_assisted_review.csv`, **8/25**, NOT human): **`6.0/8` (`75.0%`)**, `hal = 1/8` (`Hard Q18–Q20: 1.0/3`, `Unanswerable U01–U05: 5.0/5`).
- **Experiment (`c=800, o=100`, `100% GPU`, `471` chunks, `14` over limit, `4/5` exact refusals, `6.619s` avg, `2197.1 MB` peak RSS, `1112.2 MB` VRAM):**
  - Human-reviewed (`results/experiment_results.csv`, **0/25**): `pending human review`.
  - AI-assisted unscored (`results/ai_assisted_review.csv`, **25/25**, NOT human): **`14.0/25` (`56.0%`)**, `hal = 6/25` (`Easy 7.0/10`, `Hard 2.5/10`, `Unanswerable 4.5/5`).

## Verified Top Five University Sources (2026-12-27, Content Check)
- **5/5 HTTP 200** with AI/CS/accreditation terms confirmed on each homepage:
  1. IIIT Hyderabad (`https://www.iiit.ac.in`) — 3/6 keyword hits (`artificial intelligence`, `research`, `iiit`)
  2. BITS Pilani (`https://www.bits-pilani.ac.in`) — 6/6 (`wilp`, `practice school`, `computer science`, `pilani`, `research`, `nirf`)
  3. IIIT Bangalore (`https://www.iiitb.ac.in`) — 5/6 (`data science`, `artificial intelligence`, `m.tech`, `b.tech`, `bangalore`)
  4. SRMIST Chennai (`https://www.srmist.edu.in`) — 5/6 (`artificial intelligence`, `naac`, `nirf`, `engineering`, `research`)
  5. VIT Vellore (`https://vit.ac.in`) — 6/6 (`artificial intelligence`, `data science`, `naac`, `nirf`, `b.tech`, `vellore`)

## Done
- [x] Ollama (`ollama serve`) + Streamlit (`http://localhost:8501`) running live
- [x] `results/ai_assisted_review.csv` created (33 unscored rows, clearly marked AI-assisted)
- [x] `recalc_metrics.py` re-run & all 4 docs updated (separate human vs AI-assisted)
- [x] Top 5 university sources content-verified (`5/5 HTTP 200`)
- [x] Secret/exclude scan clean (`git ls-files` has zero `.venv`, booklets, backups, or secrets)

## Not Done / Waiting on User
- [ ] **Browser screenshots in `docs/screenshots`:** Chrome DevTools remote debugging was unavailable (`DevToolsActivePort` missing) — user can take 2 quick screenshots from `http://localhost:8501`
- [ ] **Fresh-clone `setup.bat` / `run.bat` full install test:** Skipped to conserve quota/time (clean folder & `.venv` already exist)
- [ ] **GitHub push:** `gh` CLI not installed; waiting for user confirmation of file list + GitHub repo URL (or create public repo `CampusAI` on github.com)
- [ ] **Final manual score sign-off** (if desired) & **3-minute demo video recording**
