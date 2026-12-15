"""Day 9: the AI Assistant chat window (Chainlit). Day 10: it now asks the store API.

Start the API first:        python -m uvicorn app.api:app --reload
Then, in a second terminal: python -m chainlit run app/chat.py --port 8001
Open http://localhost:8001 . No model key needed: the API uses saved replies (replay).
"""
import sys
from pathlib import Path

import chainlit as cl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so "app" imports

from app.api_client import StoreApi, reply_text  # noqa: E402
from app.chat_logic import starter_questions, stream_words  # noqa: E402
from app.feedback import log_feedback  # noqa: E402


# ---- P7 (Guided lab C): 4 starter questions as buttons ----
@cl.set_starters
async def starters():
    return [cl.Starter(label=q, message=q) for q in starter_questions()]


# ---- P8 (Guided lab C): each chat keeps its own history ----
@cl.on_chat_start
async def start():
    cl.user_session.set("history", [])
    cl.user_session.set("api", StoreApi.from_env())  # U4 (Capstone): one API client per chat


# ---- P9 (Guided lab C): answer, streamed word by word ----
@cl.on_message
async def on_message(message: cl.Message):
    text = reply_text(cl.user_session.get("api"), message.content)  # U4 (Capstone): ask the API
    history = cl.user_session.get("history")
    history.append({"question": message.content, "answer": text})
    reply = cl.Message(content="")
    for word in stream_words(text):
        await reply.stream_token(word)
    # ---- F4 (Challenge): thumbs buttons under every answer ----
    turn = len(history) - 1
    reply.actions = [
        cl.Action(name="feedback", payload={"turn": turn, "rating": "up"}, label="👍 Helpful"),
        cl.Action(name="feedback", payload={"turn": turn, "rating": "down"}, label="👎 Not helpful"),
    ]
    history[turn]["buttons"] = reply.actions
    await reply.send()


# ---- F5 (Challenge): a click writes one line to results/feedback.jsonl ----
@cl.action_callback("feedback")
async def on_feedback(action: cl.Action):
    turn = cl.user_session.get("history")[action.payload["turn"]]
    log_feedback(turn["question"], turn["answer"], action.payload["rating"])
    for button in turn["buttons"]:  # one rating per answer
        await button.remove()
    await cl.Message(content="Thanks, feedback saved.").send()
