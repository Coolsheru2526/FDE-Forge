# Baseline review (sample, trainer only)

Baseline: 39 of 50 pass, score 0.78 (stand-in model, k 3). Failed at: route 1, search 3, answer 5, citation 2.

## Five failures, by cause

| id | stage | what happened (Level 1) | why, with evidence (Level 2) |
|---|---|---|---|
| G18 | search | Asked about cashiers on promo days; got the uplift KPI. | `build_store --search` puts "5. Staff planning" 5th. The question shares "promo" and "days" with the KPI, and only "cashier" with the SOP. |
| G25 | search | Asked about cutting prices; got "Below forecast". | "2. Responding to competition" says "price war", not "cut prices". Not in the top 10: no shared words. |
| G23 | answer | Right chunk, wrong sentence ("uploaded automatically"). | The chunk has 3 sentences; the first shares "daily", "sales", "upload" with the question, the right one shares only "upload" and "fail". |
| G50 | answer | Should refuse; answered with the IT service desk sentence. | No document has a phone number. The sentence shares "service" and "desk", so the model thinks it is on topic. |
| G44 | citation | Used the sales table and the KPI, cited only the sales table. | `problems` is empty (no number came from the KPI line), but the KPI source is missing from `citations`. |

## One fix, tried (Level 3)

Fix: send 4 chunks instead of 3 (`python -m scripts.baseline --k 4`).
| k | pass | search failures | answer failures | score |
|---|---|---|---|---|
| 3 | 39 | 3 | 5 | 0.78 |
| 4 | 40 | 2 | 5 | 0.80 |
| 5 | 41 | 1 | 5 | 0.82 |

## What the fix costs (Level 4)

- Prompt size: each extra chunk adds about 60 words (about 80 tokens) to every question. At 10,000 questions a day that is 800,000 more input tokens a day (Day 7 cost calculator).
- Risk: more chunks give the model more wrong lines to quote. In the capstone, k 5 made K6 ("What will store 262 sell next week?") answer from the Assortment row instead of refusing.
- Search is not the biggest problem: even perfect search would move the score only from 0.78 to 0.80. Fixing the answer stage is worth up to 0.88.
