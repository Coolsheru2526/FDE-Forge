# Sprint 1 demo script (team: trainer sample)

Ten minutes. One client question, the live flow, the evidence, the limits, the ask.

## 1. The client question (30 seconds)
The store manager's question we answer: "Store 1 is down 1.1% on last July. Can I run an extra promo on the bank holiday to catch up?"

## 2. The live flow (5 minutes)
| Step | What we show | Who drives | What the audience should notice |
|---|---|---|---|
| 1 | Dashboard, store 1, July 2015: 4,491 euros a day, -1.1% vs July 2014 | Builder 1 | The number comes from the data, not from the model |
| 2 | In the dashboard's Ask box: "Can I put on a promotion on a bank holiday?" | Builder 1 | Answer: no, unless the regional manager approves in writing, with its source |
| 3 | /ask/trace in Swagger for "What is Rossmann's share price today?" | Builder 2 | Score 0.187, refused before the model: no cost, no guess |
| 4 | Smoke test in a fresh terminal | Builder 2 | 6 of 6 passed: key, limit, data, search, refusal all checked |

## 3. The evidence (2 minutes)
- Smoke test result: 6 of 6 passed
- Definition of done result: 8 of 8, coverage 76%
- One number from our own run: the gate stops 2 of 8 out-of-scope questions before the model, and wrongly refuses 1 real one (Q20)

## 4. The limits (1 minute)
What it does NOT do yet, said before the client finds it: it answers only from 4 documents; offline it knows only 33 saved questions; at min_score 0.2 it refuses "What does StateHoliday b stand for?", which the documents can answer.

## 5. The ask (30 seconds)
The one decision we need from the client: may we send store numbers (from the API) into the answer prompt in Sprint 2, so managers get "4,491 a day and falling" inside the answer?

## Plan B (if the demo breaks)
| If this breaks | We do this |
|---|---|
| The API does not start | Show the 2-minute screen recording made at lunch, then the smoke test output saved in results/ |
| A question gets a wrong answer | Say so, open /ask/trace for it, show which paragraphs search found. That is the fix we would make |
| The laptop or screen fails | Builder 2's laptop has the same commit and .env; switch in under a minute |
