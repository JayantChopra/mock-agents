# CLAUDE.md

Repo-level guide for AI coding tools. For human onboarding, read `README.md` first.

## What this repo is

A **gallery** of example AI agents instrumented with **Keystone by Polarity** for onboarding new Keystone users. This file is intentionally short — each example agent has its own `CLAUDE.md` inside its folder with the real architecture and conventions.

## Layout

```
mock-agents/
├── README.md                # gallery overview (humans)
├── CLAUDE.md                # this file (AI tools)
├── LICENSE                  # MIT, repo-wide
├── .gitignore               # repo-wide
└── <agent-name>/            # one self-contained agent per folder
    ├── README.md            # specific to this agent
    ├── CLAUDE.md            # specific to this agent — *read this when working in the folder*
    ├── pyproject.toml       # this agent's deps, managed independently
    ├── .env.example
    └── ...
```

Currently in the gallery:

- [`linkedin-agent/`](./linkedin-agent/) — `lipost`, a personal LinkedIn post drafter (Gemini + `polarity_keystone.wrap_google_genai`).

## When working in this repo

- **If the user's task is inside one specific agent folder, read that folder's `CLAUDE.md` and treat it as authoritative** for that agent's architecture, run commands, and conventions.
- This top-level file only covers gallery-wide concerns: layout, where to add a new agent, how the folders relate.
- **Do not introduce a top-level `pyproject.toml` or shared workspace config.** Each agent is deliberately self-contained so people can copy a single folder out into their own repo. Cross-agent shared code is out of scope.
- **Do not add cross-agent dependencies.** If two agents would benefit from the same helper, duplicate it. Templates are easier to read when each example stands alone.

## Adding a new example agent

1. Create a new folder at the repo root, named after the agent (e.g., `summarizer-agent/`).
2. Mirror the layout of `linkedin-agent/`: own `pyproject.toml`, own `README.md`, own `CLAUDE.md`, own `.env.example`, own `keystone/example.yaml`, own samples/data dir.
3. Wrap the LLM client through `polarity_keystone.wrap_*` in a single `llm.py` (the convention every example follows).
4. Add a row to the table in the root `README.md`.
5. No need to edit this `CLAUDE.md` unless you're changing gallery-wide conventions.
