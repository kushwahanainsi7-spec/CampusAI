# CampusAI Before vs. After Evaluation Summary

| Metric | Baseline (c=500, o=100) | Experiment (c=800, o=100) |
| --- | --- | --- |
| Total Chunks | 795 | 471 |
| Chunks Over 256-Token Limit | 0 | 14 |
| Easy (10 Qs) | 8.0/10 | 0/10 reviewed |
| Hard (10 Qs) | 7/10 reviewed | 0/10 reviewed |
| Answerable Accuracy (20 Qs) | pending human review | pending human review |
| Unanswerable Exact Refusal (5 Qs, auto) | 5/5 | 4/5 |
| Unanswerable Score (5 Qs, reviewed) | 0/5 reviewed | 0/5 reviewed |
| Overall Accuracy (25 Qs) | pending human review | pending human review |
| Hallucination Frequency | pending human review | pending human review |
| Avg Response Time (s) | 6.980 | 6.619 |
| Avg Retrieval Time (s) | 1.008 | 0.439 |
| Avg Generation Time (s) | 5.972 | 6.180 |
| Peak Combined RSS Memory (MB) | 1951.3 | 2197.1 |
| Peak Combined Private Memory (MB) | 4741.8 | 4812.4 |
| Peak Python / Ollama Srv / Runner RSS (MB) | 544.8 / 127.1 / 1366.1 | 548.3 / 131.3 / 1644.6 |
| `ollama ps` Model Size / VRAM (MB) | 1112.2 / 1112.2 | 1112.2 / 1112.2 |
