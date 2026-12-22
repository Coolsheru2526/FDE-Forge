"""One function to call a model: call_model(prompt, provider).

provider = "gemini"    needs GEMINI_API_KEY      (pip package google-genai)
provider = "anthropic" needs ANTHROPIC_API_KEY   (pip package anthropic)
provider = "replay"    no key; reads saved outputs from eval/replay/
"""
import json
import os
from pathlib import Path

from app.settings import get_api_key

REPLAY_DIR = Path(__file__).parent.parent / "eval" / "replay"


def call_model(prompt: str, provider: str, replay_name: str = "", item_id: str = "") -> str:
    if provider == "gemini":
        from google import genai
        client = genai.Client(api_key=get_api_key("gemini"))
        model = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
        response = client.models.generate_content(model=model, contents=prompt)
        return response.text or ""
    if provider == "anthropic":
        import anthropic
        client = anthropic.Anthropic(api_key=get_api_key("anthropic"))
        model = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
        response = client.messages.create(
            model=model,
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}],
        )
        return next((b.text for b in response.content if b.type == "text"), "")
    if provider == "replay":
        path = REPLAY_DIR / f"{replay_name}.jsonl"
        if not path.exists():
            raise SystemExit(f"No saved replies for {replay_name}. Replay only has saved replies. Use --provider gemini or anthropic.")
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["id"] == item_id:
                return row["output"]
        raise SystemExit(f"No saved reply for {item_id} in {path}. Replay only has saved replies. Use --provider gemini or anthropic.")
    raise ValueError(f"Unknown provider: {provider}")
