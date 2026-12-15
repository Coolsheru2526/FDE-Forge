# Sprint 1 definition of done

The client's list. Sprint 1 is done only when all 8 items pass. Check it with `python -m scripts.check_done`.

| Item | What "done" means | Why the client asks |
|---|---|---|
| D1 | Every test passes, and coverage is 70% or more | Proof the code works, not a promise |
| D2 | No UAT-locked file has changed | Their sign-off still holds |
| D3 | No secret in code, config or docs, and `.env` is in `.gitignore` | A leaked key costs money and trust |
| D4 | Through the API, every out-of-scope question is refused, and every answer has a source | Managers act on answers. An answer with no source cannot be checked |
| D5 | Promotion findings are written as associations, not causes | We cannot prove a promo caused the sales |
| D6 | The cost sheet is filled in with real numbers | The client must budget for it |
| D7 | `copilot-instructions.md` names the UAT-locked files and today's files | Copilot must know what it may not touch |
| D8 | `README.md` says how to run the whole flow, with the smoke test | Anyone can start and check the demo |

Some things the script cannot check. The team checks these by hand and writes the result below.

| By hand | Who checked | Result |
|---|---|---|
| The dashboard and the chat both answer through the API, live in a browser | | |
| The smoke test passes on a fresh terminal | | |
| Each team member can explain one part of the flow | | |
