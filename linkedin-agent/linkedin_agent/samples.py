"""Parse `samples/posts.md` into a list of Post records.

Header convention:

    ## Post N (single|carousel, image|no-image, #=N)

Everything between one header and the next is the post body, verbatim.
Metadata fields are independently optional; missing fields fall back to
`single` / `no-image` / auto-counted hashtags.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

PostFormat = Literal["single", "carousel"]


@dataclass
class Post:
    body: str
    format: PostFormat
    has_image: bool
    hashtag_count: int


_HEADER_RE = re.compile(r"^##\s+Post\s+\d+\b[^\n]*$", re.MULTILINE)
_HASHTAG_RE = re.compile(r"(?<!\w)#\w+")


def _parse_metadata(header: str, body: str) -> tuple[PostFormat, bool, int]:
    inside = ""
    if "(" in header and ")" in header:
        inside = header[header.index("(") + 1 : header.rindex(")")]

    fmt: PostFormat = "carousel" if "carousel" in inside.lower() else "single"
    has_image = "no-image" not in inside.lower() and "image" in inside.lower()

    hashtag_count = -1
    m = re.search(r"#\s*=\s*(\d+)", inside)
    if m:
        hashtag_count = int(m.group(1))
    if hashtag_count < 0:
        hashtag_count = len(_HASHTAG_RE.findall(body))

    return fmt, has_image, hashtag_count


def parse_samples(path: str | Path) -> list[Post]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(
            f"Samples file not found: {p}. Create it (see samples/posts.md template)."
        )
    text = p.read_text(encoding="utf-8")

    headers = list(_HEADER_RE.finditer(text))
    if not headers:
        raise ValueError(
            f"No '## Post' headers found in {p}. See samples/posts.md template for format."
        )

    posts: list[Post] = []
    for i, h in enumerate(headers):
        body_start = h.end()
        body_end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        body = text[body_start:body_end].strip()
        if not body:
            continue
        fmt, has_image, hashtag_count = _parse_metadata(h.group(0), body)
        posts.append(Post(body=body, format=fmt, has_image=has_image, hashtag_count=hashtag_count))

    if not posts:
        raise ValueError(f"Found post headers in {p} but all bodies were empty.")
    return posts
