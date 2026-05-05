# CLAUDE.md — `linkedin-agent/`

Guide for AI coding tools when working *inside this folder*. For human onboarding, read this folder's `README.md` first. For gallery-wide context, see [`../CLAUDE.md`](../CLAUDE.md).

## What this folder is

The **`lipost` example agent** — one agent in the `mock-agents` Keystone-onboarding gallery. It's a personal LinkedIn post drafter that uses Gemini, wrapped via `polarity_keystone.wrap_google_genai`, so every LLM call is auto-traced to Keystone. `keystone/example.yaml` is its eval spec. The agent is fully self-contained: this folder has its own `pyproject.toml`, its own `.env`, and its own venv after `uv sync`.

**This is a template, not a product.** Cloners are expected to fork and modify freely. There are no backwards-compatibility constraints — refactor aggressively when it serves the user's actual use case. The interesting reusable thing here is the *wiring* (deterministic input → wrapped LLM call → postprocessing → eval spec), not the LinkedIn-ness.

## How to run things

| Goal | Command |
| --- | --- |
| Install deps | `uv sync` |
| Run the agent | `uv run lipost --topic "..." --mood funny --length short` |
| Print the chosen archetype + fingerprint | add `--explain` |
| Multiple distinct drafts | `--count 3` (one Gemini call, three angles) |
| Carousel | `--format carousel` |
| Write drafts to disk | `--out out/` |
| Scaffold the eval spec | `ks setup` (overwrites `keystone/example.yaml`) |
| Run evals | `ks eval run keystone/example.yaml` |
| Confirm Keystone connectivity | `ks setup doctor` |

Both `GEMINI_API_KEY` and `KEYSTONE_API_KEY` must be in `.env` (see `.env.example`). `lipost` loads it via `python-dotenv`.

## Architecture

Pipeline (`linkedin_agent/agent.py:run`):

```
parse_samples(path)              # samples.py
  → compute_fingerprint(posts)   # style.py — pure-Python stats, no LLM
  → archetype = hooks.pick(mood, fingerprint)              # hooks.py
  → (system, user) = prompts.build(...)                     # prompts.py
  → drafts = gemini_client().models.generate_content(...)   # llm.py — wrapped
  → postprocess.apply(drafts, length, format, fingerprint)  # postprocess.py
  → print / optionally write to out_dir
```

Key files:

- `linkedin_agent/llm.py:gemini_client` — **the only place** a Gemini client is built. Wraps with `polarity_keystone.wrap_google_genai(client, keystone=Keystone())`. Cached as a singleton. If swapping LLM providers, this is the *only* file that needs to change.
- `linkedin_agent/prompts.py:BANNED_PHRASES` — single source of truth for the cliche-blocklist; referenced by both the system prompt and the eval spec (scenario 5).
- `linkedin_agent/style.py` — fingerprint is **deterministic** (no LLM). Keeps Keystone evals stable.
- `keystone/example.yaml` — currently a documentation-only placeholder. `ks setup` overwrites it with the real schema; the seven scenarios listed in the file are a starter contract.

After the user runs `ks setup`, expect new tool-specific skill files to appear: `.claude/skills/keystone/SKILL.md`, `.cursor/rules/keystone.mdc`, `.gemini/skills/keystone/SKILL.md`, etc. **Those are Keystone's own conventions, written by Polarity.** This `CLAUDE.md` is the authoritative source for *this agent's* conventions. They don't conflict — Keystone's skill teaches you Keystone, this file teaches you the agent. If they ever appear to disagree, defer to Keystone's skill on Keystone-specific matters and to this file on agent-specific ones.

## Common modifications (when the user asks)

- **Swap LLM provider** (e.g., to OpenAI or Anthropic): edit only `linkedin_agent/llm.py`. `polarity_keystone` already exports `wrap_openai`, `wrap_anthropic`, `wrap_mistral`, `wrap_claude_agent_sdk`. The rest of the codebase is provider-agnostic.
- **Swap input source** (e.g., from pasted posts to a database, an API, or a file glob): replace `linkedin_agent/samples.py:parse_samples` with a function returning `list[Post]` (or your own dataclass — feel free to redesign).
- **Adapt to a different domain** (not LinkedIn): replace `samples/posts.md` with whatever input matters, rewrite `linkedin_agent/prompts.py` for the new task, optionally drop `hooks.py` if hook-archetype framing doesn't fit. Keep `llm.py` as-is.
- **Add eval scenarios**: extend `keystone/example.yaml` after `ks setup` scaffolds the real schema. Re-import `BANNED_PHRASES` from `linkedin_agent.prompts` rather than duplicating the list.
- **Change hook archetypes**: edit `linkedin_agent/hooks.py:ARCHETYPES` and the `_MOOD_BIAS` table; the picker logic doesn't need changes.

## Gemini free-tier reality (heads up before suggesting eval loops)

- The free Gemini key returns 503 "high demand" during peak hours — that's Google's capacity, not user code. Don't suggest aggressive retry loops as a first response; recommend a paid key.
- The free tier doesn't grant access to every model the docs list. We confirmed `gemini-2.0-flash` returns `limit: 0` for free-tier projects. Stay on `gemini-2.5-flash` (the default) unless the user has a paid key.
- Keystone eval runs hammer the LLM. **For real eval work, the user should be on a paid Gemini key.** Mention this proactively if they're about to run a 50-iteration eval loop on the free tier.

## Conventions

- **Any new LLM call MUST go through `gemini_client()`** so it's auto-traced. Don't construct `genai.Client(...)` anywhere else.
- **Style fingerprint stays deterministic.** Don't replace the Python stats with an LLM "extract style" call without first considering eval stability — Keystone scenarios will start drifting if the fingerprint changes per run.
- **Banned phrases live in `prompts.BANNED_PHRASES`.** Add new ones there, not in the eval spec, and let the eval re-import them.
- **No backwards-compat shims.** This is a template; users fork it and edit freely.

## Status

Initial implementation: 2026-05-05. Agent + pipeline + CLI verified working end-to-end against `gemini-2.5-flash` free tier (one successful run produced a clean, on-archetype draft). `keystone/example.yaml` is a documentation placeholder — the real spec is generated by `ks setup`.
