"""Day 20, Challenge C: acceptance tests for rag/trace.py. Given: do not edit."""
from app.schemas import GroundedAnswer
from rag.trace import hallucinations, make_trace, read_traces, why_unsupported, write_traces

EV = [{"cite": "sales table train_eda.csv > Store 262, 2015-07 (31 store-days)", "source": "train_eda.csv",
       "section": "Store 262, 2015-07", "text": "Store 262, 2015-07: 31 open days. Sales per day 21730 euros."}]
RUN = {"name": "t", "template": "prompts/rag_answer.md", "prompt_version": "abcd1234", "provider": "noisy", "k": 3}
ITEM = {"id": "G35", "question": "What were store 262 sales in July 2015?", "kind": "answer", "set": "golden_set"}
TEXT = "Sales per day 21370 euros. [sales table train_eda.csv > Store 262, 2015-07 (31 store-days)]"
RESULT = {"route": "sales + documents", "evidence": EV, "prompt": "P", "raw": "R", "problems": ["unsupported number: 21370"],
          "parsed": GroundedAnswer(answer=TEXT, citations=[EV[0]["cite"]], refused=False)}
SCORES = {"faithfulness": 0.0, "relevance": 0.34, "precision": 1.0, "refusal_ok": True,
          "unsupported": ["Sales per day 21370 euros."]}


def test_c1_make_trace_holds_everything():
    t = make_trace(RUN, ITEM, RESULT, SCORES, 12.345)
    assert t["run"] == "t" and t["prompt_version"] == "abcd1234" and t["provider"] == "noisy" and t["k"] == 3
    assert t["id"] == "G35" and t["set"] == "golden_set" and t["question"] == ITEM["question"]
    assert t["route"] == "sales + documents"
    assert t["evidence"] == [{"cite": EV[0]["cite"], "text": EV[0]["text"]}]
    assert t["prompt"] == "P" and t["raw"] == "R" and t["answer"] == TEXT and t["refused"] is False
    assert t["problems"] == ["unsupported number: 21370"]
    assert t["scores"] == {"faithfulness": 0.0, "relevance": 0.34, "precision": 1.0, "refusal_ok": True}
    assert t["unsupported"] == ["Sales per day 21370 euros."]
    assert t["ms"] == 12.3


def test_c1_no_valid_reply():
    t = make_trace(RUN, ITEM, {**RESULT, "parsed": None}, SCORES, 1.0)
    assert t["answer"] is None and t["refused"] is False


def test_c2_write_then_read(tmp_path):
    path = tmp_path / "deep" / "run.jsonl"
    traces = [make_trace(RUN, ITEM, RESULT, SCORES, 1.0), make_trace(RUN, {**ITEM, "id": "G36"}, RESULT, SCORES, 2.0)]
    write_traces(traces, path)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2 and lines[0].startswith("{")
    path.write_text(path.read_text(encoding="utf-8") + "\n\n", encoding="utf-8")
    assert read_traces(path) == traces


def test_c3_why_number():
    assert why_unsupported("Sales per day 21370 euros.", EV[0]["text"]) == "number not in evidence: 21370"
    assert why_unsupported("Open 4 days, sales 99.", EV[0]["text"]) == "number not in evidence: 4, 99"


def test_c3_why_words():
    assert why_unsupported("Customer numbers usually peak on Saturdays.", EV[0]["text"]) == \
        "only 0% of its words are in the evidence"
    assert why_unsupported("Store sales per day peak on Saturdays.", EV[0]["text"]) == \
        "only 66% of its words are in the evidence"   # 4 of 6, rounded down


def test_c3_hallucinations_one_row_per_claim():
    t = make_trace(RUN, ITEM, RESULT, SCORES, 1.0)
    clean = make_trace(RUN, {**ITEM, "id": "G01"}, RESULT, {**SCORES, "unsupported": []}, 1.0)
    rows = hallucinations([clean, t])
    assert rows == [{"id": "G35", "question": ITEM["question"], "claim": "Sales per day 21370 euros.",
                     "reason": "number not in evidence: 21370", "cited": [EV[0]["cite"]]}]
