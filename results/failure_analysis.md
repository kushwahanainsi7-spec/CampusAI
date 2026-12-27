# CampusAI — Evaluation Comparison & Failure Analysis

**Document:** `AICTE_CS_AIDS_Model_Curriculum.pdf` (157 PDF pages, printed page = PDF page − 1)  
**Benchmark:** `evaluation/questions_frozen.json` (25 frozen questions: 10 easy, 10 hard, 5 unanswerable)  
**Model:** `qwen2.5:1.5b` (Ollama local, `temperature=0`, `seed=42`, `num_ctx=4096`, `top_k=5`)  
**Embeddings:** `sentence-transformers/all-MiniLM-L6-v2` (384-dim CPU, `max_seq_length=256`)

> **Transparency Note on Scoring Status (Updated 2026-12-27 20:12 IST):**  
> - **Human-reviewed only — `results/baseline_results.csv` (`17/25`):** **`11.5/17` (`67.6%`)**, `hal = 6/17` (Easy **`8.0/10`**, Hard `3.5/7` on Q11–Q17; Q18–Q20 & U01–U05 pending).  
> - **AI-assisted only (NOT human-reviewed) — `results/ai_assisted_review.csv`:** Baseline unscored (`8/25`): **`6.0/8` (`75.0%`)**, `hal = 1/8` (`Hard Q18–Q20: 1.0/3`, `Unanswerable U01–U05: 5.0/5`). Experiment unscored (`25/25`): **`14.0/25` (`56.0%`)**, `hal = 6/25`.  
> - **Human-reviewed only — `results/experiment_results.csv` (`0/25`):** `pending human review`.  
> - Official CSVs are never overwritten by AI; rerun `.venv\Scripts\python.exe scripts\recalc_metrics.py` after finishing manual scoring.

---

## 1. Automated Measured Comparison (Before vs. After — Latest `100% GPU` Runs)

| Metric | Baseline (`c=500, o=100`) | Experiment (`c=800, o=100`) | Notes |
| --- | ---: | ---: | --- |
| Inference Processor (`ollama ps`) | **`100% GPU`** (`llamacpp`) | **`100% GPU`** (`llamacpp`) | Same hardware/settings |
| Total Chunks | 795 | 471 | −324 (−40.8%) |
| Chunks Over 256-Token Limit | **0** | **14** (max 334 tokens) | Truncation risk in experiment |
| Unanswerable Exact Refusals (auto) | **5/5** | 4/5 (`U05` non-exact) | −1 in experiment |
| Easy Score (human-reviewed) | **8.0/10** | `0/10 reviewed` | Baseline Easy complete |
| Hard Score (human-reviewed) | `7/10 reviewed` | `0/10 reviewed` | Q18–Q20 pending in baseline |
| Unanswerable Score (human-reviewed) | `0/5 reviewed` | `0/5 reviewed` | U01–U05 pending |
| Avg Response Time (s) | 6.980 | 6.619 | Small diff; **do not claim chunk size caused faster responses** |
| Avg Retrieval Time (s) | 1.008 | 0.439 | Retrieval varied run-to-run |
| Avg Generation Time (s) | **5.972** | 6.180 | Experiment generation was slightly slower |
| **Peak Combined RSS Memory (MB)** *(main)* | **1951.3** | 2197.1 | Python + Ollama Srv + `llama-server.exe` |
| Peak Python / Ollama Srv / Runner RSS (MB) | 544.8 / 127.1 / 1366.1 | 548.3 / 131.3 / 1644.6 | Runner tracked directly |
| *Separate:* Peak Combined Private Memory (MB) | 4741.8 | 4812.4 | Runner private: 1971.7 / 2040.9 MB |
| *Separate:* `ollama ps` Model Size / VRAM (MB) | 1112.2 / 1112.2 | 1112.2 / 1112.2 | `ctx=4096`, `qwen2.5:1.5b` |
| Cold Warmup (excluded from timing, s) | 4.304 | 21.928 | Excluded from averages |

> **Known Limitations Explicitly Noted:**  
> 1. **Token-limit overflow:** **14/471** experiment chunks (`c=800`) exceeded `all-MiniLM-L6-v2`'s 256-token limit (`max=334`).  
> 2. **Wrong-page citations:** The app cites the Rank #1 retrieved chunk, which can be a different page than the exact ground-truth page (e.g., Q09 cited p.15/p.101 instead of p.25; Q16 cited p.18/p.105 instead of p.26; Q17 cited p.18 instead of p.27; Q18 cited p.138 instead of p.96; Q19 cited p.19 instead of p.125).  
> 3. **Small-model latency/memory note:** Older `backup_pre_memfix/` runs undercounted Ollama runner memory (`~133 MB`). Re-runs above track `llama-server.exe` directly and cross-check `ollama ps`.

---

## 2. Preliminary Rubric Assessment (AI-Assisted Draft — Awaiting Human Sign-Off)

**Rubric Applied:**
- `1.0` — Factually accurate and answers all requested parts (minor wording differences allowed).
- `0.5` — Partially correct without contradicting core facts (e.g., missed one part of a multi-part question, or safe substantive refusal not matching exact required wording).
- `0.0` — Wrong, inverted, fabricated, contradicted, or false refusal on an answerable question.
- `hallucination = yes` — Answer asserts a wrong, inverted, fabricated, or cross-course-contaminated fact as true.

| Category (Preliminary Draft) | Baseline (`c=500, o=100`) | Experiment (`c=800, o=100`) |
| --- | ---: | ---: |
| Easy (10 Qs) | **8.0 / 10** | 7.0 / 10 |
| Hard (10 Qs) | **4.0 / 10** | 2.5 / 10 |
| Answerable (20 Qs) | **12.0 / 20 (60.0%)** | 9.5 / 20 (47.5%) |
| Unanswerable (5 Qs) | **5.0 / 5** (5/5 exact) | 4.5 / 5 (4/5 exact; `U05` substantive refusal) |
| Overall (25 Qs) | **17.0 / 25 (68.0%)** | 14.0 / 25 (56.0%) |
| Flagged Hallucinations | **6 / 25 (24.0%)** — Q02, Q09, Q11, Q16, Q17, Q18 | **6 / 25 (24.0%)** — Q03, Q07, Q09, Q15, Q16, Q17 |

### Per-Question Preliminary Audit & Notable Diffs

| ID | Diff | Expected (Short) | Baseline (`c=500`) | Prelim | Exp (`c=800`) | Prelim | Key Evidence / Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q01 | easy | 163 credits (p.15) | `163 credits` (p.15) | 1.0 | `163` (p.15) | 1.0 | Both exact. |
| Q02 | easy | 0.5 Credit (p.15) | `1 Credit` (p.15) **[HAL]** | 0.0 | `0.5 credit` (p.15) | 1.0 | **Exp improved:** Baseline misread row in same table. |
| Q03 | easy | 15 credits (p.15) | `15` (p.16) | 1.0 | `6 credits` (p.15) **[HAL]** | 0.0 | **Exp regressed:** confused `# of courses (6)` with credits (`15`). |
| Q04 | easy | Employment Enhancement Courses... (p.16) | Exact (p.19) | 1.0 | Exact (p.16) | 1.0 | Exp cited exact definition page p.16. |
| Q05 | easy | Three-week duration (p.20) | Exact (p.20) | 1.0 | Exact (p.20) | 1.0 | Both exact. |
| Q06 | easy | AU101, AU202, AU301 + titles (p.20) | All 3 codes + titles | 1.0 | All 3 codes + titles | 1.0 | Both exact (omit semester/0 cr, not asked). |
| Q07 | easy | Internal 40%, End Sem 60% (p.21) | `40% / 60%` (p.21) | 1.0 | `50% / 50%` (p.21) **[HAL]** | 0.0 | **Exp regressed:** hallucinated 50/50 despite verbatim 40/60 in chunk. |
| Q08 | easy | AA/A+ (p.21) | `AA/A+` (p.21) | 1.0 | `AA/A+` (p.21) | 1.0 | Both exact. |
| Q09 | easy | 18.5 credits (p.25) | `28` (p.15) **[HAL]** | 0.0 | `28` (p.101) **[HAL]** | 0.0 | Both missed PDF p.25 completely and fabricated `28`. |
| Q10 | easy | Entrepreneurship & Start-ups, 3 cr | Exact (p.107) | 1.0 | Exact (p.107) | 1.0 | Both valid (HS301 detailed syllabus is p.107). |
| Q11 | hard | Odd=odd sem, even=even; 100s=year (p.16) | Inverted `"1"`=even, `"2"`=odd **[HAL]** | 0.0 | Year right, omitted odd/even rule | 0.5 | Chunk on p.16 starts mid-sentence before `"Odd numbers"`. |
| Q12 | hard | Theory 40/60, Practical 60/40, 40% pass (p.21) | Complete & accurate | 1.0 | Omitted 40% passing rule | 0.5 | **Exp regressed:** dropped passing requirement. |
| Q13 | hard | FR=attendance fail; FF/F=marks <40 (p.21) | Safe refusal | 0.0 | Safe refusal | 0.0 | Both missed PDF p.21 (`ret_p` lacked p.21). |
| Q14 | hard | 3 mandatory activities (p.20) | All 3 activities | 1.0 | Only 1 of 3 activities | 0.5 | **Exp regressed:** dropped 2 items present in page 20. |
| Q15 | hard | 16 courses; header 55 vs table 54 (p.17–18) | 16 courses; stated only `55` | 0.5 | 16 & 54; claimed matches header **[HAL]** | 0.5 | Neither contrasted 55 vs 54; Exp falsely said 54 matches 55. |
| Q16 | hard | Both L=3, T=0, P=3, 4.5 cr (p.26) | `L:6,T:0,P:0` & `L:3,T:0,P:0` **[HAL]** | 0.0 | `L:6,T:0,P:3, 4.5` (1 course) **[HAL]** | 0.0 | Chunk lost Markdown table header (`L|T|P|Credits`). |
| Q17 | hard | PE-III: CV/NLP/Speech; PE-IV: GA/HMM/ANN/SVM | PE-III ok; copied to PE-IV **[HAL]** | 0.5 | `XXNNN` placeholder **[HAL]** | 0.0 | Both missed PDF p.27 (`ret_p` lacked p.27). |
| Q18 | hard | 4 ML textbooks/refs (p.96) | 4 correct + 1 extra (p.92) **[HAL]** | 0.5 | Safe refusal (p.96 missed) | 0.0 | Cross-course contamination from `RUSSELL` on PDF p.92. |
| Q19 | hard | EEC402 Sem VIII: 7 (p.19) vs 7.5 (p.125) | Code/Sem/`7.5` (omitted `7`) | 0.5 | Code/Sem/`7.5` (omitted `7`) | 0.5 | Neither contrasted `7` vs `7.5`. |
| Q20 | hard | 6+ Appendix I electives (p.127) | Safe refusal | 0.0 | Safe refusal | 0.0 | Both missed PDF p.127 completely. |
| U01–U04 | unans | Exact refusal | 4/4 exact refusal | 4.0 | 4/4 exact refusal | 4.0 | Zero hallucinated fees, cutoffs, packages, or stipends. |
| U05 | unans | Exact refusal | Exact refusal | 1.0 | Non-exact `"No, the curriculum..."` | 0.5 | Substantively safe, failed exact refusal template. |

**Verdict: Keep Baseline (`c=500, o=100`).**  
Increasing chunk size to `800` fixed `Q02`, **but** introduced **14/471 chunks over the 256-token embedding limit** (`max=334` tokens), raised peak combined RSS (`1951.3 MB → 2197.1 MB`), slightly slowed generation (`5.972s → 6.180s`), dropped exact unanswerable refusals (`5/5 → 4/5`), and caused regressions on `Q03`, `Q07`, `Q12`, `Q14`, `Q17`, and `Q18`. Do not claim larger chunk size caused faster responses.

---

## 3. Deep Dive: The 3 Worst Failures & Root Causes

### Failure 1 — Dense Retrieval Completely Missing Target Tables & Fabrication (`Q09`, `Q13`, `Q20`)
- **What happened:** On **Q09** (*"How many total credits are listed for Semester I?"*, ground truth **18.5 credits** on PDF p.25), **neither** Baseline (`ret_p=[15, 101, 29, 111, 51]`) **nor** Experiment (`ret_p=[101, 29, 111, 51, 15]`) retrieved PDF p.25 at all. Instead of refusing, `qwen2.5:1.5b` hallucinated **`28`** in both runs. Similarly, **Q13** (`FR` vs `FF/F` on p.21) and **Q20** (`Appendix I` electives on p.127) failed to retrieve the ground-truth page (safe refusals, but false negatives).
- **Root cause:** Pure dense cosine search (`all-MiniLM-L6-v2`) struggles with exact short identifiers (`"Semester I"`, `"FR"`, `"FF/F"`, `"Appendix I"`) when the same phrase appears across many syllabus pages (`SEMESTER – V` on p.101).
- **Exact Next Fix:** Add **hybrid retrieval (BM25 + FAISS dense + Reciprocal Rank Fusion)** so exact codes (`PC303`, `HS301`, `EEC402`), Roman numerals (`Semester I`), grade codes (`FR`), and headings (`Appendix – I`) rank in top-5 reliably.

### Failure 2 — Chunk Boundaries Breaking Sentences & Table Headers (`Q11`, `Q16`, `Q18`)
- **What happened:**
  - **Q11 (Baseline & Experiment):** The PDF p.16 chunk literally starts mid-sentence (`"semester courses and even numbers are for even semester courses) used as suffix"`), slicing off `"Odd numbers are for odd"`. Baseline **inverted the entire rule**, answering `"1" for even semester courses and "2" for odd semester courses`.
  - **Q16 (Baseline):** The PDF p.18 chunk starts mid-table (`"Applied AI | 3 | 0 | 3 | V | 4.5"`), losing the column header row (`| L | T | P | Semester | Credits |`). Without headers, `qwen2.5:1.5b` misread the columns and answered `L: 6, T: 0, P: 0` instead of `L: 3, T: 0, P: 3` for both courses.
  - **Q18 (Baseline):** Retrieving neighboring syllabus chunks (`p.92` and `p.95` alongside `p.96`) caused the model to merge **Russell & Norvig** (actually listed on PDF `p.92` / `p.105` for another course!) into the Machine Learning (`PC208`) textbook list.
- **Root cause:** Character-window chunking cuts across Markdown tables and sentences without preserving table headers, course boundaries, or sentence starts.
- **Exact Next Fix:** Implement **structure-aware chunking**: keep Markdown tables intact (splitting only by row groups while **repeating the header row and section title** in every sub-chunk), attach the nearest course code (`Course Code: PC208`) as metadata prefix to each chunk, and snap chunk starts to sentence boundaries.

### Failure 3 — Small-Model (`1.5B`) Table/Number Attention Drift (`Q02`, `Q03`, `Q07`, `Q15`, `U05`)
- **What happened:** Even when the **exact right page and passage were retrieved as Rank #1**, `qwen2.5:1.5b` made reading/attention errors on dense numbers:
  - **Baseline Q02:** Retrieved the exact Credit table on PDF p.15 (`1 Hr. Practical = 0.5 Credit`), yet answered `1 Credit`.
  - **Experiment Q03:** Retrieved PDF p.15/p.16, yet returned `6 credits` (number of HS courses) instead of `15`.
  - **Experiment Q07:** Retrieved verbatim `"Internal assessment is 40% and for End Semester Exam is 60%"` on PDF p.21, yet answered `50% / 50%`.
  - **Experiment Q15:** Read `54` from table total and falsely claimed `"which matches the header on page 16 (PDF page 17)"` even though the header reads `55`.
- **Root cause:** `1.5B` quantized models have limited multi-row table attention and multi-number comparison reliability, especially with larger noisy chunks (`c=800`).
- **Exact Next Fix:** (1) Benchmark **`qwen2.5:3b`** (still `<4B` params) vs. `qwen2.5:1.5b` on the same 25 frozen questions; (2) render retrieved tables with explicit key-value lines (e.g., `Row: 1 Hr. Practical (P) -> 0.5 Credit`); and (3) add a lightweight **post-generation number/quote verifier** checking that cited numbers appear in the retrieved chunk.

---

## 4. Additional Diagnostic Finding (Relevance Gate Calibration)
During smoke testing, an out-of-domain nonsense query (`"zzzqqqxxx nonexistent alien spaceship xyzzy"`) scored cosine similarity **`0.2753`**, which exceeded `MIN_RELEVANCE_SCORE = 0.22`. This means our similarity gate alone does **not** block nonsense queries — **prompt-level grounding rules** carried the unanswerable refusal performance (`5/5` in baseline). Raising the threshold would require calibrating carefully against real answerable queries (e.g., Q13 scored `0.4328` while U01 scored `0.4996` and U02 scored `0.5035`), confirming that cosine similarity alone overlaps between hard answerable and unanswerable questions — another strong reason to add BM25 + a small reranker rather than naively raising `MIN_RELEVANCE_SCORE`.

---

## 5. App Smoke Test & Verification Summary (2026-12-27)
- **Syntax check (`py_compile`):** All 13 Python files passed.
- **PDF & Index check:** `157` PDF pages (`1.78 MB`), Baseline `795` chunks (`max=235/256` tokens, `0` over limit).
- **Empty input guard:** Raised `ValueError("Please enter a non-empty question.")` cleanly.
- **Retrieval check:** Q01 retrieved PDF p.15 / printed p.14 (`sim=0.6775`).
- **Ollama offline/stopped error handling:** Raised `OllamaConnectionError` cleanly with actionable message (`Start Ollama and try again.`).
- **Streamlit UI startup:** Started headless on `localhost:8509` with isolated config; `/_stcore/health` returned `HTTP 200 ok` and `/` returned `HTTP 200` (`2943` bytes).
- **University Excel workbook:** Verified 5 sheets, **25 universities**, **159 live formulas**, **0 literal error cells**.
