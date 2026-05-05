"""Length / hashtag / format post-processing for drafts."""
from __future__ import annotations

import re
from typing import Literal

from linkedin_agent.style import StyleFingerprint

Length = Literal["short", "long"]
Format = Literal["single", "carousel", "with-image"]

SHORT_LIMIT = 1000


def _truncate_at_sentence(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit]
    boundary = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "), cut.rfind("\n"))
    if boundary > limit * 0.6:
        return cut[: boundary + 1].rstrip()
    return cut.rstrip() + "…"


def _ensure_hashtags(body: str, fp: StyleFingerprint, topic_words: list[str]) -> str:
    has_hashes = bool(re.search(r"(?<!\w)#\w+", body))
    if has_hashes or fp.hashtag_use_rate <= 0.5:
        return body
    n = max(1, fp.typical_hashtag_count or 3)
    fallback_tags = [f"#{w.lower()}" for w in topic_words if len(w) > 3][:n]
    if not fallback_tags:
        return body
    return body.rstrip() + "\n\n" + " ".join(fallback_tags)


def _carousel_check(body: str) -> str:
    """Confirm carousel structure; pass through if model already produced it."""
    slides = re.findall(r"(?im)^\s*slide\s+\d+\s*:?", body)
    if 5 <= len(slides) <= 8:
        return body
    chunks = [c.strip() for c in re.split(r"\n\s*\n", body) if c.strip()]
    chunks = chunks[:8]
    while len(chunks) < 5 and chunks:
        longest_idx = max(range(len(chunks)), key=lambda i: len(chunks[i]))
        longest = chunks[longest_idx]
        mid = len(longest) // 2
        cut = longest.rfind(". ", 0, mid)
        if cut < 0:
            cut = mid
        chunks[longest_idx : longest_idx + 1] = [
            longest[: cut + 1].strip(),
            longest[cut + 1 :].strip(),
        ]
    return "\n\n".join(f"Slide {i + 1}: {chunks[i]}" for i in range(len(chunks)))


def _with_image_check(body: str) -> str:
    if re.search(r"(?im)^\s*image\s+idea\s*:", body):
        return body
    return (
        body.rstrip()
        + "\n\nImage idea: A clean, on-brand visual that captures the post's central tension."
    )


def apply(
    drafts: list[str],
    length: Length,
    fmt: Format,
    fingerprint: StyleFingerprint,
    topic_words: list[str],
) -> list[str]:
    out: list[str] = []
    for draft in drafts:
        text = draft.strip()
        if length == "short":
            text = _truncate_at_sentence(text, SHORT_LIMIT)
        text = _ensure_hashtags(text, fingerprint, topic_words)
        if fmt == "carousel":
            text = _carousel_check(text)
        elif fmt == "with-image":
            text = _with_image_check(text)
        out.append(text.strip())
    return out
