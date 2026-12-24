"""Challenge B: tests for the parts of src/claims.py the client's tests never ran."""
from src.claims import check_pack, main

GOOD_INSIGHT = "Finding: x\nNumber: 12%\nChart: c.png\nAction: y\n"


def pack_text(n=8, body=GOOD_INSIGHT):
    return "".join(f"## Insight {i}\n{body}" for i in range(1, n + 1))


def test_full_pack_passes(tmp_path):
    (tmp_path / "c.png").write_text("x")
    assert check_pack(pack_text(), chart_dir=str(tmp_path)) == []


def test_missing_insight_is_reported(tmp_path):
    (tmp_path / "c.png").write_text("x")
    assert check_pack(pack_text(n=7), chart_dir=str(tmp_path)) == ["missing section: ## Insight 8"]


def test_empty_field_and_number_without_digits(tmp_path):
    (tmp_path / "c.png").write_text("x")
    body = "Finding:\nNumber: a lot\nChart: c.png\nAction: y\n"
    problems = check_pack(pack_text(n=1, body=body) + pack_text(n=8)[len(pack_text(n=1)):], chart_dir=str(tmp_path))
    assert problems == ["Insight 1: 'Finding:' is empty", "Insight 1: 'Number:' has no number"]


def test_chart_file_not_found(tmp_path):
    problems = check_pack(pack_text(), chart_dir=str(tmp_path))
    assert len(problems) == 8
    assert problems[0] == f"Insight 1: chart file not found: {tmp_path}/c.png"


def test_main_without_file_prints_usage(capsys):
    assert main([]) == 2
    assert "usage" in capsys.readouterr().out


def test_main_writeup_with_cause_word(tmp_path, capsys):
    f = tmp_path / "promo_writeup.md"
    f.write_text("## Q1\nPromo drove sales up 30%\n")
    assert main([str(f)]) == 1
    out = capsys.readouterr().out
    assert "cause word 'drove'" in out
    assert "missing section: ## Q2" in out
    assert out.strip().endswith("NOT YET")


def test_main_pack_passes(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "results" / "charts").mkdir(parents=True)
    (tmp_path / "results" / "charts" / "c.png").write_text("x")
    f = tmp_path / "insight_pack.md"
    f.write_text(pack_text())
    assert main([str(f)]) == 0
    assert capsys.readouterr().out.strip().endswith("PASS")


def test_quoted_lines_are_not_checked_for_cause_words():
    from src.claims import cause_words
    assert cause_words("> Promo drove sales\nPromo drove sales") == [(2, "drove")]
