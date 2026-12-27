# CampusAI — 3-Minute Demo & Pitch Script

**Target Audience:** University Vice Chancellor or Enterprise CTO (non-technical friendly)  
**Total Duration:** ~3 minutes (360–400 spoken words at a calm, clear pace)  
**Demo Setup:** Have `run.bat` already open showing CampusAI in Chrome, Ollama running offline (you can even turn Wi-Fi **OFF** during the demo for maximum impact!).

---

## [0:00 – 0:25] Hook & Problem (Plain Language)
*(Show CampusAI homepage — header & green "100% On-Device" badge.)*

> "Good morning, Sir / Ma'am. Every university today sits on thousands of pages of critical documents — curricula, exam rules, accreditation reports, and student policies. When staff or students upload those PDFs into cloud chatbots like ChatGPT, three things go wrong: **institutional data leaves your campus**, **monthly per-user bills keep growing**, and **the AI sometimes makes up answers with no proof.**"

## [0:25 – 0:50] The Solution — CampusAI (Why On-Device AI Matters)
*(Point to the sidebar showing `qwen2.5:1.5b`, `157 PDF pages`, and "Zero Cloud APIs".)*

> "That is why I built **CampusAI** — a private, on-device document assistant that runs **100% inside a normal laptop**. No internet needed after setup, no cloud server, and no paid API. Your documents never leave the room. Even a small **1.5-billion-parameter** open-source model can answer accurately when paired with smart local search — what engineers call **RAG**, or *search first, answer second*."

## [0:50 – 1:55] Live Demo (3 Quick Queries)
*(Type or click the pre-loaded example buttons.)*

1. **Answerable Fact (~20 sec):**  
   Ask: *"How many total credits are proposed for the four-year B.Tech AI & DS program?"*  
   *(Point to the Answer box, `PDF Page 15 | Printed Page 14`, response time, and **Source Passage Used**.)*  
   > "Watch this: CampusAI reads the official 157-page AICTE B.Tech AI & Data Science curriculum, gives the exact answer — **163 credits** — and shows the **exact PDF page, printed page, and paragraph** it copied from. You don't have to trust the AI blindly; you can verify it in two seconds."

2. **Evaluation Rule (~20 sec):**  
   Ask: *"What is the weightage of Internal Assessment and End Semester Exam for Theory Courses?"*  
   *(Show `40% Internal / 60% End Semester Exam` and `PDF Page 21 | Printed Page 20` inside **Source Passage Used**.)*  
   > "Even grading rules come straight out of the document — 40 percent internal assessment and 60 percent end-semester exam — with the exact page right underneath."

3. **Safety / Refusal Demo (~25 sec):**  
   Ask: *"What is the annual tuition fee for B.Tech AI & DS students?"*  
   *(Show the orange refusal box: `"I could not find this information in the provided document."`)*  
   > "Now notice what happens when I ask something that is **not** in the document — tuition fees. Instead of guessing or inventing a rupee figure, CampusAI stops and says honestly: *'I could not find this information in the provided document.'* For a Vice Chancellor or CTO, **knowing when not to answer** is what makes AI trustworthy."

## [1:55 – 2:30] Honest Measurement & Business Value
*(Flash your `results/comparison_summary.md` table for 10–15 seconds.)*

> "I didn't just build a demo — I tested it honestly on **25 questions**: 10 easy, 10 hard, and 5 unanswerable traps. Baseline chunking (`500/100`) kept all **795 chunks** within the embedding limit, hit **5 out of 5 exact refusals** on unanswerable traps, scored **8 out of 10 on easy questions** and **11.5/17 (67.6%)** overall in my human review so far (with remaining rows separately checked in an AI-assisted review), averaged **7.0 seconds per answer** (`100% GPU`), and used about **1.95 GB peak RSS memory** including the model runner. When I tested larger `800`-character chunks, **14 chunks exceeded the token limit**, peak RSS rose to **2.20 GB**, and exact refusals slipped to 4 out of 5 — so I kept the baseline and documented every real failure, including wrong-page citations and the next fixes."

## [2:30 – 3:00] Close & Next Step
*(Return to CampusAI screen.)*

> "Think of what this means for a university or enterprise: **full data privacy**, **zero cloud AI bill**, **works offline even on weak campus Wi-Fi**, and **every answer backed by proof**. On Reducate.ai or inside an enterprise stack like PlantoOS, CampusAI can run across every department's handbooks and syllabi — safely, locally, and starting in week one. Thank you!"

---

## Recording Checklist (Before You Hit Record)
- [ ] Run `run.bat` and ask 1 warm-up question so the model is already loaded in RAM.
- [ ] Optional wow-factor: **disconnect Wi-Fi** on camera before asking Question 1!
- [ ] Record screen + clear voice (OBS Studio, Windows Game Bar `Win+G`, or Clipchamp).
- [ ] Aim for **2:45 – 3:05** total length; export as `.mp4`.
- [ ] Speak slowly on the "Source Page" and "I could not find this information..." moments.
