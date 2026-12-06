"""Summary + action items from a Hungarian transcript, via any OpenAI-compatible LLM API.

Configure with environment variables (or Hugging Face Space secrets):
  LLM_API_KEY   API key (required)
  LLM_BASE_URL  e.g. https://api.groq.com/openai/v1 or https://api.openai.com/v1
  LLM_MODEL     model name served by that endpoint
"""
from __future__ import annotations

import json
import os
import re

from openai import OpenAI

SYSTEM_PROMPT = """You summarize Hungarian lectures and meetings.
You receive an automatic (Whisper) transcript that may contain recognition errors.
Rules:
- Use only information that is in the transcript. Do not invent names, dates or numbers.
- If a word looks like a recognition error, do not build conclusions on it.
- Action items are concrete tasks someone has to do. If there are none, return an empty list.
- Write the output in {language}.
Return ONLY a JSON object with this shape:
{{"title": "short title",
  "summary": ["3-6 bullet points with the main content"],
  "action_items": [{{"task": "...", "owner": "name or null", "deadline": "date or null"}}]}}"""


def _client() -> OpenAI:
    key = os.getenv("LLM_API_KEY")
    if not key:
        raise RuntimeError("LLM_API_KEY is not set. Add it as an environment variable or Space secret.")
    return OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL") or None)


def parse_json(text: str) -> dict:
    """Extract the JSON object even if the model wraps it in prose or ``` fences."""
    match = re.search(r"\{.*\}", text, flags=re.S)
    if not match:
        raise ValueError("The model did not return JSON.")
    data = json.loads(match.group(0))
    data.setdefault("title", "")
    data.setdefault("summary", [])
    data.setdefault("action_items", [])
    return data


def summarize(transcript: str, language: str = "Hungarian") -> dict:
    if not transcript.strip():
        return {"title": "", "summary": [], "action_items": []}
    response = _client().chat.completions.create(
        model=os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"),
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.format(language=language)},
            {"role": "user", "content": f"Transcript:\n<transcript>\n{transcript}\n</transcript>"},
        ],
    )
    return parse_json(response.choices[0].message.content)


def to_markdown(result: dict) -> tuple[str, str]:
    """Return (summary_md, action_items_md) for display."""
    title = result.get("title") or "Summary"
    summary_md = f"### {title}\n\n" + "\n".join(f"- {s}" for s in result["summary"])
    if not result["action_items"]:
        actions_md = "_No action items found._"
    else:
        rows = ["| Task | Owner | Deadline |", "| --- | --- | --- |"]
        for item in result["action_items"]:
            rows.append(
                f"| {item.get('task', '')} | {item.get('owner') or '–'} | {item.get('deadline') or '–'} |"
            )
        actions_md = "\n".join(rows)
    return summary_md, actions_md
