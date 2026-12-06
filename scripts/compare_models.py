"""Send the prompt + a few city texts directly to OpenRouter and compare models.

Usage (PowerShell):
  $env:OPENROUTER_API_KEY = "sk-or-..."
  python scripts/compare_models.py
"""
import json
import os
import re
import time
import urllib.request
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
MODELS = ["nvidia/nemotron-3.5-lightning:free", "google/gemma-4-31b-it:free"]
TEST_FILES = ["leipzig_guide.txt", "lisbon_blog.txt", "northbridge_guide.txt"]


def read_prompt() -> str:
    doc = (PROJECT_DIR / "docs" / "02-prompt.md").read_text(encoding="utf-8")
    return re.search(r"## Prompt text\s+```text\n(.*?)\n```", doc, re.S).group(1)


def ask(model: str, prompt: str) -> str:
    body = json.dumps({"model": model, "temperature": 0, "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        body,
        {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(request, timeout=180))["choices"][0]["message"]["content"]


def main() -> None:
    prompt = read_prompt()
    for model in MODELS:
        print(f"\n=== {model}")
        for name in TEST_FILES:
            text = (PROJECT_DIR / "city-profiles" / name).read_text(encoding="utf-8")
            start = time.time()
            try:
                answer = ask(model, prompt.replace("{{ $json.text }}", text))
            except Exception as error:
                answer = f"ERROR: {error}"
            print(f"{name:24} {time.time() - start:5.1f}s  {answer.strip()}")


if __name__ == "__main__":
    main()
