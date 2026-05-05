"""Gemini client wrapped with Keystone tracing.

Any LLM call in this project must go through `gemini_client()` so the
trace lands in Keystone automatically.

The exact `polarity-keystone` entry point is verified at install time
(see README quickstart). Current expectation:

    from polarity_keystone import Keystone, wrap_google_genai
    wrap_google_genai(client, keystone=Keystone())

If your installed version exposes the wrap differently, swap the import
here; nothing else in the codebase imports the SDK directly.
"""
from __future__ import annotations

import os
import sys
from functools import lru_cache

from google import genai

DEFAULT_MODEL = "gemini-2.5-flash"


def _try_wrap(raw_client):
    """Try the known polarity-keystone wrap entry points; fall back to raw client."""
    try:
        from polarity_keystone import Keystone, wrap_google_genai  # type: ignore[attr-defined]
        return wrap_google_genai(raw_client, keystone=Keystone())
    except (ImportError, AttributeError):
        pass

    try:
        import polarity_keystone as pk  # type: ignore
        if hasattr(pk, "wrap"):
            return pk.wrap(raw_client)
    except ImportError:
        pass

    try:
        import keystone  # type: ignore
        if hasattr(keystone, "wrap"):
            return keystone.wrap(raw_client)
    except ImportError:
        pass

    print(
        "[lipost] Could not find a working polarity-keystone wrap entry point. "
        "Running un-traced. Inspect the installed package "
        "(`python -c 'import polarity_keystone; print(dir(polarity_keystone))'`) "
        "and update linkedin_agent/llm.py.",
        file=sys.stderr,
    )
    return raw_client


@lru_cache(maxsize=1)
def gemini_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to .env "
            "(get a free key at https://aistudio.google.com/app/apikey)."
        )

    raw = genai.Client(api_key=api_key)

    if not os.environ.get("KEYSTONE_API_KEY"):
        print(
            "[lipost] KEYSTONE_API_KEY not set; running un-traced. "
            "Add it to .env to see this run in the Keystone dashboard.",
            file=sys.stderr,
        )
        return raw

    return _try_wrap(raw)
