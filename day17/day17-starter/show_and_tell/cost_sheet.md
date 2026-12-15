# Cost sheet v1 (team: trainer sample)

Numbers come from `python -m app.cost_report`. Prices are as of the date in config/prices.json.

## Assumptions (write each one)
- Users: 500 store managers
- Questions per manager per day: 20  -> questions per day: 10,000
- Days per month: 30
- Average tokens per call: 679 in, 36 out (estimate: 4 characters = 1 token)

## Results
| Option | Cost per query ($) | Cost per 1,000 ($) | Cost per month ($) |
|---|---|---|---|
| Opus 5.5 for everything | 0.00343 | 3.43 | 1028.22 |
| Sonnet 5.5 for everything | 0.00171 | 1.71 | 514.11 |
| Haiku 5.5 for everything | 0.00009 | 0.09 | 25.71 |
| Our routing rule | 0.00049 | 0.49 | 148.27 |

Our rule sent 8 of 33 questions to the strong model.

## Our recommendation (3 lines)
1. Model or mix: routing rule, Haiku 5.5 by default and Sonnet 5.5 for the 8 hard questions: $148.27 a month.
2. Why it is good enough (what we checked): our Day 7 rule sends every multi-part question to the strong model; the rest are one-fact questions.
3. The biggest risk to this number: traffic. At 20,000 questions a day it doubles to about $297.

## What this number does not include
- Hosting the API and dashboard, and our time to run it.
- Questions refused by the search gate (Day 12) never reach a model, so the real number is a little lower. 
