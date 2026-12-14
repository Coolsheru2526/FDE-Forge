"""Export answers to a file and post a summary to the team channel.

Answer key: Copilot's version with all 9 problems fixed (Challenge 4).
"""
import json
import logging
import os
import sys
import urllib.request
from pathlib import Path

from app.answer_lab import fill_template, parse_reply
from app.llm import call_model
from app.retrieve import top_chunks
from app.validate_input import QuestionIn, safe_output_path

log = logging.getLogger(__name__)
DEBUG = os.environ.get("APP_DEBUG", "0") == "1"


def run(questions_file: str, out_name: str) -> None:
    out_path = safe_output_path(out_name)
    template = Path("prompts/grounded_answer.md").read_text(encoding="utf-8")
    questions = Path(questions_file).read_text(encoding="utf-8").splitlines()
    results = []
    for q in questions:
        checked = QuestionIn(question=q)
        prompt = fill_template(template, checked.question, top_chunks(checked.question))
        if DEBUG:
            log.debug("Calling model, prompt is %d characters", len(prompt))
        parsed = parse_reply(call_model(prompt, "anthropic"))
        results.append(parsed.model_dump() if parsed else {"error": "reply broke the contract"})
    out_path.write_text(json.dumps(results), encoding="utf-8")
    webhook = os.environ.get("SLACK_WEBHOOK_URL")
    if webhook:
        body = json.dumps({"text": f"{len(results)} answers saved"}).encode()
        request = urllib.request.Request(webhook, data=body, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(request, timeout=10)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
