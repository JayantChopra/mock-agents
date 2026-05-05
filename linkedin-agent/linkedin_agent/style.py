"""Deterministic style fingerprint computed from the parsed samples.

No LLM calls — all stats derive from the text directly. This keeps Keystone
eval scenarios stable across runs.
"""
from __future__ import annotations

import re
import statistics
from collections import Counter
from dataclasses import dataclass, field

from linkedin_agent.samples import Post

_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F600-\U0001F64F\U0001F900-\U0001F9FF]"
)
_HASHTAG_RE = re.compile(r"(?<!\w)#\w+")
_BULLET_RE = re.compile(r"(?m)^\s*(?:[-*•]|\d+\.)\s+")
_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "have", "you", "your",
    "are", "but", "not", "was", "were", "they", "their", "them", "what", "when",
    "where", "which", "while", "will", "would", "could", "should", "about",
    "into", "than", "then", "there", "these", "those", "been", "being", "just",
    "like", "more", "most", "some", "such", "only", "very", "even", "also",
    "much", "many", "make", "made", "made", "into", "over", "out", "off",
    "still", "after", "before", "because", "between", "both", "each", "every",
    "here", "how", "its", "now", "our", "ours", "they're", "we're", "i've",
    "i'm", "don't", "doesn't", "didn't", "can't", "won't", "isn't", "aren't",
    "it's", "that's", "there's", "what's", "who's", "whats", "thats",
    "yes", "no", "okay", "ok", "get", "got", "say", "says", "said", "well",
    "back", "good", "bad", "new", "old", "one", "two", "three", "first",
    "last", "next", "people", "person", "thing", "things", "time", "times",
    "day", "days", "week", "year", "years", "way", "ways", "lot", "lots",
}


def _classify_opening(body: str) -> str:
    first = body.strip().split("\n", 1)[0].strip()
    head = first[:200]

    if "?" in first[:160]:
        return "question"
    if re.search(r"\b\d+(?:\.\d+)?%?\b", head[:80]):
        return "stat"
    if re.match(r"^(?:hot take|stop|most |unpopular|nobody|the truth)", head, re.IGNORECASE):
        return "contrarian"
    if re.match(r"^(?:\d+\s+(?:ways|things|reasons|rules|lessons)|here are|here's|three|five)", head, re.IGNORECASE):
        return "list"
    if re.search(
        r"\b(?:i (?:was|got|failed|messed|almost|nearly)|my (?:first|biggest|worst)|i('m| am) (?:embarrassed|ashamed))\b",
        head,
        re.IGNORECASE,
    ):
        return "confession"
    if re.match(
        r"^(?:i |last (?:week|month|quarter|year)|yesterday|three (?:weeks|months|years) ago|when i)",
        head,
        re.IGNORECASE,
    ):
        return "story"
    return "story"  # default bucket; story is a safe fallback


@dataclass
class StyleFingerprint:
    avg_chars: int
    median_chars: int
    line_break_density: float
    emoji_rate: float
    hashtag_use_rate: float
    typical_hashtag_count: int
    opening_patterns: dict[str, float] = field(default_factory=dict)
    list_to_paragraph_ratio: float = 0.0
    recurring_themes: list[str] = field(default_factory=list)

    def summary(self) -> str:
        lines = [
            f"- typical length: ~{self.avg_chars} chars (median {self.median_chars})",
            f"- line-break density: {self.line_break_density:.2f} per 100 chars",
            f"- emoji per post: {self.emoji_rate:.2f}",
            f"- hashtags: used in {int(self.hashtag_use_rate * 100)}% of posts; typical count {self.typical_hashtag_count}",
            f"- list/paragraph ratio: {self.list_to_paragraph_ratio:.2f}",
            "- opening pattern mix: "
            + ", ".join(f"{k}={v:.2f}" for k, v in sorted(self.opening_patterns.items(), key=lambda x: -x[1])),
            "- recurring themes: " + (", ".join(self.recurring_themes) if self.recurring_themes else "(none detected)"),
        ]
        return "\n".join(lines)


def _recurring_themes(posts: list[Post], top_n: int = 6) -> list[str]:
    bigrams: Counter[str] = Counter()
    unigrams: Counter[str] = Counter()
    for p in posts:
        words = re.findall(r"[A-Za-z][A-Za-z'-]+", p.body.lower())
        words = [w for w in words if w not in _STOPWORDS and len(w) >= 4]
        unigrams.update(words)
        bigrams.update(f"{a} {b}" for a, b in zip(words, words[1:]) if a not in _STOPWORDS and b not in _STOPWORDS)

    themes: list[str] = []
    for phrase, count in bigrams.most_common():
        if count >= 2:
            themes.append(phrase)
        if len(themes) >= top_n // 2:
            break
    for word, count in unigrams.most_common():
        if count >= 2 and word not in " ".join(themes):
            themes.append(word)
        if len(themes) >= top_n:
            break
    return themes[:top_n]


def compute_fingerprint(posts: list[Post]) -> StyleFingerprint:
    if not posts:
        raise ValueError("Cannot compute fingerprint from zero posts.")

    char_counts = [len(p.body) for p in posts]
    avg_chars = int(sum(char_counts) / len(char_counts))
    median_chars = int(statistics.median(char_counts))

    total_chars = sum(char_counts) or 1
    total_breaks = sum(p.body.count("\n") for p in posts)
    line_break_density = total_breaks / total_chars * 100

    emoji_count = sum(len(_EMOJI_RE.findall(p.body)) for p in posts)
    emoji_rate = emoji_count / len(posts)

    posts_with_hashtags = sum(1 for p in posts if p.hashtag_count > 0)
    hashtag_use_rate = posts_with_hashtags / len(posts)
    if posts_with_hashtags:
        typical_hashtag_count = int(
            statistics.median([p.hashtag_count for p in posts if p.hashtag_count > 0])
        )
    else:
        typical_hashtag_count = 0

    list_posts = sum(1 for p in posts if len(_BULLET_RE.findall(p.body)) >= 2)
    list_to_paragraph_ratio = list_posts / len(posts)

    openings = Counter(_classify_opening(p.body) for p in posts)
    total_open = sum(openings.values()) or 1
    opening_patterns = {k: v / total_open for k, v in openings.items()}

    return StyleFingerprint(
        avg_chars=avg_chars,
        median_chars=median_chars,
        line_break_density=line_break_density,
        emoji_rate=emoji_rate,
        hashtag_use_rate=hashtag_use_rate,
        typical_hashtag_count=typical_hashtag_count,
        opening_patterns=opening_patterns,
        list_to_paragraph_ratio=list_to_paragraph_ratio,
        recurring_themes=_recurring_themes(posts),
    )
