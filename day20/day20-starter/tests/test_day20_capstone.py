"""Day 20 capstone: every live answer from /v2/ask leaves a trace. Given: do not edit."""
import json
from pathlib import Path

from app import rag_door
from rag.store import build_store
from src.dashboard_data import load_kept


def _store_from_chunks():
    """The same store as python -m scripts.build_store, built in memory, so this test needs no saved store."""
    lines = Path("data/chunks/chunks.jsonl").read_text(encoding="utf-8").splitlines()
    return rag_door.without_questions(build_store([json.loads(x) for x in lines if x.strip()])), load_kept()


def test_capstone_every_answer_is_traced(api_env, client, tmp_path, monkeypatch):
    path = tmp_path / "live.jsonl"
    monkeypatch.setenv("TRACE_FILE", str(path))
    monkeypatch.setenv("RAG_PROVIDER", "standin")
    monkeypatch.setattr(rag_door, "store_and_sales", _store_from_chunks)
    for q in ("Can a store cancel a promo day by itself?", "What is the Rossmann share price today?"):
        assert client.post("/v2/ask", json={"question": q}).status_code == 200
    traces = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(traces) == 2
    first, second = traces
    assert first["question"] == "Can a store cancel a promo day by itself?"
    assert first["run"] == "live" and len(first["prompt_version"]) == 8 and first["provider"] == "standin"
    assert first["evidence"] and {"cite", "text"} <= set(first["evidence"][0])
    assert first["scores"]["faithfulness"] == 1.0 and first["scores"]["relevance"] > 0
    assert first["unsupported"] == [] and first["shown"] == first["answer"]
    assert second["refused"] is True and second["scores"] == {"faithfulness": None, "relevance": None}


def test_capstone_trace_file_setting(monkeypatch):
    monkeypatch.delenv("TRACE_FILE", raising=False)
    assert rag_door.trace_file().as_posix() == "traces/live.jsonl"
