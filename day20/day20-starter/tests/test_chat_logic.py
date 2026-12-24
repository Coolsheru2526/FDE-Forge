"""Day 9 acceptance tests: what the chat does with one question (c1-c3, guided lab C). Do not change."""
from app import chat_logic as cl
from app.schemas import REFUSAL, GroundedAnswer


def test_c1_format_answer_with_sources():
    parsed = GroundedAnswer(answer="Ask the regional manager [a.md > X].", citations=["a.md > X", "b.md > Y"], refused=False)
    assert cl.format_reply(parsed) == "Ask the regional manager [a.md > X].\n\nSources: a.md > X; b.md > Y"


def test_c1_format_refusal_and_broken():
    refused = GroundedAnswer(answer=REFUSAL, citations=[], refused=True)
    assert cl.format_reply(refused) == REFUSAL + " Try a question about promotions, opening hours or the sales data."
    assert cl.format_reply(None) == "Sorry, I could not read the answer. Please ask again."


def test_c2_stream_words_rebuilds_text():
    text = "No, not unless\nthe manager  approves.\n\nSources: a; b"
    parts = list(cl.stream_words(text))
    assert "".join(parts) == text
    assert parts[:2] == ["No, ", "not "] and len(parts) == 9


def test_c2_stream_words_example():
    assert list(cl.stream_words("Hi there\n\nok")) == ["Hi ", "there\n\n", "ok"]


def test_c3_known_question_replay():
    text, refused = cl.answer_question("Can I put on a promotion on a bank holiday?")
    assert refused is False
    assert text.endswith("Sources: promo_rules.md > Holidays and promotions")


def test_c3_refusal_unknown_and_bad_input():
    assert cl.answer_question("What is the store manager's salary?")[1] is True
    assert cl.answer_question("hello there") == (cl.OFFLINE_NOTE, True)
    assert cl.answer_question("hi") == ("Please type a question of 3 to 500 characters.", True)
