"""System / user prompt construction + the canonical banned-phrase list.

`BANNED_PHRASES` is the single source of truth. The system prompt forbids
them and the Keystone eval re-imports the same list to fail any draft that
slips one through.
"""
from __future__ import annotations

import statistics
from typing import Literal

from linkedin_agent.hooks import ARCHETYPES, Archetype
from linkedin_agent.samples import Post
from linkedin_agent.style import StyleFingerprint

Mood = Literal["serious", "funny", "neutral"]
Length = Literal["short", "long"]
Format = Literal["single", "carousel", "with-image"]


BANNED_PHRASES: list[str] = [
    "in today's world",
    "in today's fast-paced world",
    "i'm excited to share",
    "i am excited to share",
    "thrilled to announce",
    "humbled and honored",
    "without further ado",
    "needless to say",
    "at the end of the day",
    "game-changer",
    "game changer",
    "synergy",
    "circle back",
    "move the needle",
    "low-hanging fruit",
    "leverage our",
    "unlock value",
    "in this article",
    "in this post, i will",
]


def _length_guidance(length: Length) -> str:
    if length == "short":
        return (
            "Target length: UNDER 1000 characters total. Aim for 600–950. "
            "Be punchy. Cut every word that isn't earning its place."
        )
    return (
        "Target length: OVER 1000 characters. Aim for 1100–1600. "
        "You have room to develop the idea — give it texture, but no filler."
    )


def _format_guidance(fmt: Format) -> str:
    if fmt == "carousel":
        return (
            "Output format: a LinkedIn CAROUSEL. Produce 5–8 slides, each labeled "
            "'Slide N: ...' on its own line. Slide 1 is the hook. The final slide "
            "ends on a clear takeaway or call-to-action. Keep each slide tight."
        )
    if fmt == "with-image":
        return (
            "Output format: a single post with a paired image. After the post body, "
            "add exactly one line beginning 'Image idea: ' describing a concrete, "
            "on-brand visual that reinforces the post's central tension."
        )
    return "Output format: a single LinkedIn post — no slide labels, no image line."


def _mood_guidance(mood: Mood) -> str:
    return {
        "serious": "Tone: serious, considered, direct. No jokes, no winks. Earn trust by being precise.",
        "funny":   "Tone: dry, self-aware humor. Land at least one genuine laugh — not corny, not forced.",
        "neutral": "Tone: clear and human. Neither stiff nor jokey. Sound like the writer on a normal Tuesday.",
    }[mood]


def _excerpts(posts: list[Post]) -> list[str]:
    if not posts:
        return []
    order = sorted(range(len(posts)), key=lambda i: len(posts[i].body))
    pick_idx = sorted({order[0], order[-1], order[len(order) // 2]})
    out: list[str] = []
    for i in pick_idx:
        snippet = posts[i].body.strip()
        if len(snippet) > 600:
            snippet = snippet[:600].rstrip() + "…"
        out.append(snippet)
    return out


def _hook_block(archetype: Archetype) -> str:
    spec = ARCHETYPES[archetype]
    examples = "\n".join(f"  - {ex}" for ex in spec.examples)
    return (
        f"Chosen hook archetype: {archetype}\n"
        f"What that means: {spec.description}\n"
        f"Example openers (do NOT copy verbatim):\n{examples}"
    )


def _output_contract(count: int) -> str:
    return (
        f"Return ONLY a JSON array of {count} string(s). Each string is one complete "
        "draft, ready to paste into LinkedIn — no preamble, no commentary, no Markdown "
        "code fences. If asked for multiple drafts, each must take a DISTINCT angle on "
        "the topic; do not produce near-duplicates."
    )


def build(
    *,
    topic: str,
    mood: Mood,
    length: Length,
    fmt: Format,
    archetype: Archetype,
    fingerprint: StyleFingerprint,
    samples: list[Post],
    count: int = 1,
) -> tuple[str, str]:
    """Return (system_prompt, user_prompt)."""
    banned = "\n".join(f"  - {p}" for p in BANNED_PHRASES)
    excerpts_blocks = "\n\n---\n\n".join(_excerpts(samples)) or "(no samples provided)"

    system = f"""You are a personal LinkedIn ghostwriter. Your only job is to write posts that sound like they came from this specific person, not from a generic LinkedIn voice.

{_mood_guidance(mood)}
{_length_guidance(length)}
{_format_guidance(fmt)}

{_hook_block(archetype)}

The writer's style fingerprint (derived from their last {len(samples)} posts):
{fingerprint.summary()}

Three excerpts from their recent posts (mimic the cadence, line breaks, and vocabulary — NOT the topic):

{excerpts_blocks}

Hard constraints:
- NEVER use any of these banned phrases (exact or near-exact):
{banned}
- Open with the chosen archetype's pattern. The first sentence must earn the rest.
- Match the fingerprint's line-break density and list-vs-paragraph ratio.
- Hashtags: only include them if hashtag use rate is > 50% in the fingerprint.
- Do not invent specific employers, metrics, or quotes the writer hasn't shown signs of using.

{_output_contract(count)}
"""

    themes = ", ".join(fingerprint.recurring_themes) if fingerprint.recurring_themes else "(none detected)"
    user = f"""Topic: {topic}

Themes the writer returns to often (use lightly if they fit; do not force):
{themes}

Write {count} draft{'s' if count > 1 else ''} now. Output the JSON array only."""

    return system, user
