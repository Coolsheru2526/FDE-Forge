# FDE Forge GenAI Bootcamp: Learner Resources

This repo holds the pages, labs and challenges for each day.
You can read and download everything here. You can't change it.
Your own lab work goes in your own lab repo, not here.

## How to use it
1. Clone this repo once: `git clone https://github.com/fde-forge-tredence/FDE-Forge.git`
2. Each morning, get the new day: `git pull`
3. Open the `.html` pages in your browser (double-click the file after cloning).
   GitHub shows HTML as code, so open them from your laptop.

## Days

| Day | Date | Topic | Pages | Labs and challenges |
|---|---|---|---|---|
| 1 | Thu 26 Nov | Kickoff, ADLC, client brief | [day1-kickoff.html](day01/day1-kickoff.html), [day1-afternoon.html](day01/day1-afternoon.html) | [fresher-assessment.html](day01/fresher-assessment.html) |
| 2 | Fri 27 Nov | Production Python, data prep, Copilot + client | [day2-morning-production-python.html](day02/day2-morning-production-python.html), [day2-data-prep.html](day02/day2-data-prep.html), [day2-afternoon-copilot-client.html](day02/day2-afternoon-copilot-client.html) | [day2-starter/](day02/day2-starter/) (challenges c1 to c5 with tests), [a3-demo/](day02/a3-demo/) |
| 3 | Mon 30 Nov + Tue 1 Dec | Day 2 recap, Copilot, data prep with Copilot, Transformers | [day3-morning.html](day03/day3-morning.html), [day3-transformers.html](day03/day3-transformers.html) | [day3-starter.zip](day03/day3-starter.zip) (unzip and work there; it has its own git history), [day3-transformer-lab.ipynb](day03/day3-transformer-lab.ipynb) (open in Google Colab) |
| 4 | Tue 1 Dec (afternoon) | GenAI landscape, model access, enterprise adoption | [day4-afternoon.html](day04/day4-afternoon.html) | [day4-starter.zip](day04/day4-starter.zip) (unzip and work there; it has its own git history), [day4-benchmark-lab.ipynb](day04/day4-benchmark-lab.ipynb) (open in Google Colab) |
| 5 | Wed 2 Dec | Tokenization, embeddings, FAISS, semantic search | [day5-learner.html](day05/day5-learner.html) | [day5-starter.zip](day05/day5-starter.zip) (unzip and work there; it has its own git history). Finished early? [Stretch assignments](day05/day5-stretch.html) |
| 6 | Thu 3 Dec | Prompt engineering, Copilot scope and review | [day6-learner.html](day06/day6-learner.html) | [day6-starter.zip](day06/day6-starter.zip) (unzip and work there; it has its own git history), or browse it in [day6-starter/](day06/day6-starter/). Finished early? [Stretch assignments](day06/day6-stretch.html) |
| 7 | Fri 4 Dec | AI cost awareness, security basics | [day7-learner.html](day07/day7-learner.html) | [day7-starter.zip](day07/day7-starter.zip) (unzip and work there; it has its own git history) |
| 8 | Mon 7 Dec | Exploratory data analysis, promotion analysis | [day8-learner.html](day08/day8-learner.html) | [day8-starter.zip](day08/day8-starter.zip) (unzip and work there; it has its own git history) |
| 9 | Tue 8 Dec | Streamlit dashboard, Chainlit chat, feedback buttons | [day9-learner.html](day09/day9-learner.html) | [day9-starter.zip](day09/day9-starter.zip) (unzip and work there; it has its own git history), or browse it in [day9-starter/](day09/day9-starter/). Finished early? [Stretch assignments](day09/day9-stretch.html) |
| 10 | Wed 9 Dec | Enterprise AI APIs with FastAPI: REST, Pydantic, API keys, rate limits | [day10-learner.html](day10/day10-learner.html) | [day10-starter.zip](day10/day10-starter.zip) (unzip and work there; it has its own git history), or browse it in [day10-starter/](day10/day10-starter/) |
| 11 | Fri 11 Dec | Tests that catch bugs, coverage gate, docs, Copilot skills (SKILL.md) | [day11-learner.html](day11/day11-learner.html) | [day11-starter.zip](day11/day11-starter.zip) (unzip and work there; it has its own git history), or browse it in [day11-starter/](day11/day11-starter/) |
| 12 | Mon 14 Dec | Sprint 1 integration: one flow end to end, the "done" checklist, demo storytelling, weekly quiz 2 | [day12-learner.html](day12/day12-learner.html) | [day12-starter.zip](day12/day12-starter.zip) (unzip and work there; it has its own git history), or browse it in [day12-starter/](day12/day12-starter/). Quiz and lab result for the Readiness Arena: `day12_quiz.html` and `lab_day12.py` inside the starter. Finished early? [Stretch assignments](day12/day12-stretch.html) |
| 17 | Tue 15 Dec | Sprint 2 brief: load, chunk and cite the client's real documents, numbers from the sales table, weekly quiz 3 | [day17-learner.html](day17/day17-learner.html) | [day17-starter.zip](day17/day17-starter.zip) (unzip and work there; it has its own git history), or browse it in [day17-starter/](day17/day17-starter/). Quiz and lab result for the Readiness Arena: `day17_quiz.html` and `lab_day17.py` inside the starter. Finished early? [Stretch assignments](day17/day17-stretch.html) |
| 18 | Mon 21 Dec | Naive RAG, live: a vector store, evidence from documents and the sales table, a checked cited answer, a baseline on 50 golden questions | [day18-learner.html](day18/day18-learner.html) | [day18-starter.zip](day18/day18-starter.zip) (unzip and work there; it has its own git history). Quiz and lab result for the Readiness Arena: [day18_quiz.html](day18/day18_quiz.html) and [lab_day18.py](day18/lab_day18.py) (also inside the starter; copy both into your day18 folder). Finished early? [Stretch assignments](day18/day18-stretch.html) |
| Capstone 1–2 | Wed 16 + Thu 17 Dec | Sprint 1 capstone: meet your client, scope, build one feature on your Day 12 app, package, practice run, code freeze 5:00 PM (defense Fri 18 Dec) | [capstone-guide.html](day13-14/capstone-guide.html) | [templates/](day13-14/templates/): scope card, defense script, Q&A prep, freeze checklist, [slide template](day13-14/templates/sprint1-defense-template.pptx). Build on your team's Day 12 folder. |

## Run a lab's tests
```
cd day02/day2-starter
python -m venv .venv
.venv\Scripts\activate        (Windows)   or   source .venv/bin/activate   (Mac/Linux)
pip install pytest pandas
python -m pytest -q
```
