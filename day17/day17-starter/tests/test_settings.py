"""Guided lab B acceptance tests: keys come from the environment or .env. Do not edit."""
import pytest

from app.settings import get_api_key, read_env_file


def test_b2a_reads_names_and_values(tmp_path):
    f = tmp_path / ".env"
    f.write_text('# my keys\n\nANTHROPIC_API_KEY = abc123\nGEMINI_API_KEY="x=y"\n', encoding="utf-8")
    assert read_env_file(f) == {"ANTHROPIC_API_KEY": "abc123", "GEMINI_API_KEY": "x=y"}


def test_b2a_missing_file_is_empty(tmp_path):
    assert read_env_file(tmp_path / "nope.env") == {}


def test_b2b_environment_first(monkeypatch, tmp_path):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "  from-env  ")
    f = tmp_path / ".env"
    f.write_text("ANTHROPIC_API_KEY=from-file\n", encoding="utf-8")
    assert get_api_key("anthropic", env_file=f) == "from-env"


def test_b2b_then_env_file(monkeypatch, tmp_path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    f = tmp_path / ".env"
    f.write_text("GEMINI_API_KEY=from-file-456\n", encoding="utf-8")
    assert get_api_key("gemini", env_file=f) == "from-file-456"


def test_b2b_missing_key_clear_error(monkeypatch, tmp_path):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "   ")
    with pytest.raises(RuntimeError) as err:
        get_api_key("anthropic", env_file=tmp_path / "nope.env")
    assert "ANTHROPIC_API_KEY" in str(err.value)
    assert ".env.example" in str(err.value)


def test_b2b_unknown_provider(tmp_path):
    with pytest.raises(ValueError):
        get_api_key("openai", env_file=tmp_path / "nope.env")
