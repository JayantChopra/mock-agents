"""Pipeline orchestrator: samples → fingerprint → (hook + prompt) → Gemini → postprocess."""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Literal

from linkedin_agent import hooks, postprocess, prompts, samples, style
from linkedin_agent.llm import DEFAULT_MODEL, gemini_client


def _parse_drafts_json(text: str, expected: int) -> list[str]:
    """Best-effort parse of the model's JSON-array response."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\[[\s\S]*\]", text)
        if not m:
            return [text]
        try:
            data = json.loads(m.group(0))
        except json.JSONDecodeError:
            return [text]
    if not isinstance(data, list):
        return [str(data)]
    drafts = [str(x) for x in data if str(x).strip()]
    return drafts[:expected] if drafts else [text]


def _slugify(s: str, max_len: int = 40) -> str:
    s = re.sub(r"[^a-zA-Z0-9\s-]", "", s).strip().lower()
    s = re.sub(r"\s+", "-", s)
    return s[:max_len] or "post"


def run(
    *,
    topic: str,
    mood: Literal["serious", "funny", "neutral"] = "neutral",
    length: Literal["short", "long"] = "short",
    fmt: Literal["single", "carousel", "with-image"] = "single",
    count: int = 1,
    samples_path: str = "samples/posts.md",
    explain: bool = False,
    out_dir: str | None = None,
    model: str = DEFAULT_MODEL,
) -> list[str]:
    posts = samples.parse_samples(samples_path)
    if len(posts) < 5:
        print(
            f"[lipost] Only {len(posts)} sample post(s) found in {samples_path}. "
            "Add 5+ posts for a tighter style fingerprint.",
            file=sys.stderr,
        )

    fingerprint = style.compute_fingerprint(posts)
    archetype = hooks.pick(mood, fingerprint)
    system, user = prompts.build(
        topic=topic,
        mood=mood,
        length=length,
        fmt=fmt,
        archetype=archetype,
        fingerprint=fingerprint,
        samples=posts,
        count=count,
    )

    if explain:
        print("=== explain ===", file=sys.stderr)
        print(f"Hook archetype: {archetype}", file=sys.stderr)
        print(f"Mood: {mood} | Length: {length} | Format: {fmt} | Count: {count}", file=sys.stderr)
        print(fingerprint.summary(), file=sys.stderr)
        print("===============", file=sys.stderr)

    client = gemini_client()
    response = client.models.generate_content(
        model=model,
        contents=[{"role": "user", "parts": [{"text": user}]}],
        config={"system_instruction": system, "temperature": 0.9},
    )
    raw_text = getattr(response, "text", None) or ""
    drafts = _parse_drafts_json(raw_text, expected=count)

    topic_words = re.findall(r"[A-Za-z]{4,}", topic)
    drafts = postprocess.apply(drafts, length, fmt, fingerprint, topic_words)

    if out_dir:
        d = Path(out_dir)
        d.mkdir(parents=True, exist_ok=True)
        ts = time.strftime("%Y%m%d-%H%M%S")
        for i, draft in enumerate(drafts, 1):
            (d / f"{ts}-{_slugify(topic)}-{i}.md").write_text(draft, encoding="utf-8")

    return drafts
