"""Hook archetypes and a mood-biased picker."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from linkedin_agent.style import StyleFingerprint

Mood = Literal["serious", "funny", "neutral"]
Archetype = Literal["contrarian", "story", "stat", "question", "list", "confession"]


@dataclass
class HookSpec:
    description: str
    examples: list[str]


ARCHETYPES: dict[Archetype, HookSpec] = {
    "contrarian": HookSpec(
        description="Open with a hot take that contradicts the conventional wisdom on the topic.",
        examples=[
            "Hot take: most productivity advice is just procrastination in better packaging.",
            "Stop optimizing your morning routine. Nobody who shipped anything cared what time they woke up.",
        ],
    ),
    "story": HookSpec(
        description="Open with a concrete first-person moment that hooks the reader into a small narrative.",
        examples=[
            "Last quarter I almost killed our biggest feature. Here's what saved it.",
            "I sat in a 90-minute meeting last week and only one sentence mattered.",
        ],
    ),
    "stat": HookSpec(
        description="Open with a precise, surprising number that forces a double-take.",
        examples=[
            "78% of our pull requests sit open for >3 days. We just measured why.",
            "Our deploy time went from 40 minutes to 4. We didn't buy a single new tool.",
        ],
    ),
    "question": HookSpec(
        description="Open with a sharp question that hits a nerve the reader has been avoiding.",
        examples=[
            "What's the last thing you shipped that you're actually proud of?",
            "If your manager left tomorrow, would your team get faster or slower?",
        ],
    ),
    "list": HookSpec(
        description="Open with a numbered promise so the reader knows exactly what they'll get.",
        examples=[
            "5 things I wish I knew before my first engineering manager role:",
            "Three rules I now use to decide if a meeting should exist:",
        ],
    ),
    "confession": HookSpec(
        description="Open with an honest admission of failure or doubt — earns trust fast.",
        examples=[
            "I rejected a six-figure offer last week. Here's the question that made me say no.",
            "My first launch flopped. Not the way I'd been told failures look.",
        ],
    ),
}

_MOOD_BIAS: dict[Mood, dict[Archetype, float]] = {
    "serious": {"contrarian": 0.3, "stat": 0.3, "story": 0.2, "list": 0.1, "question": 0.1, "confession": 0.0},
    "funny":   {"confession": 0.35, "question": 0.25, "contrarian": 0.2, "story": 0.15, "list": 0.05, "stat": 0.0},
    "neutral": {"story": 0.3, "list": 0.2, "stat": 0.15, "contrarian": 0.15, "question": 0.1, "confession": 0.1},
}

_OPENING_TO_ARCHETYPE: dict[str, Archetype] = {
    "question": "question",
    "stat": "stat",
    "story": "story",
    "list": "list",
    "confession": "confession",
    "contrarian": "contrarian",
}


def pick(mood: Mood, fingerprint: StyleFingerprint) -> Archetype:
    """Pick the highest-scoring archetype combining mood bias × user's natural openings."""
    bias = dict(_MOOD_BIAS[mood])

    user_freqs: dict[Archetype, float] = {a: 0.0 for a in ARCHETYPES}
    for label, freq in fingerprint.opening_patterns.items():
        arche = _OPENING_TO_ARCHETYPE.get(label)
        if arche:
            user_freqs[arche] += freq

    scored: dict[Archetype, float] = {
        a: 0.6 * bias.get(a, 0.0) + 0.4 * user_freqs[a] for a in ARCHETYPES
    }
    return max(scored.items(), key=lambda kv: kv[1])[0]
