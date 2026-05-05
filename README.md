# mock-agents

A gallery of example AI agents instrumented with **[Keystone by Polarity](https://docs.polarity.so/)**. Each subfolder is a self-contained agent you can clone, run, learn from, or fork as a starting point for your own work.

This repo exists for **Keystone onboarding**. If you're new to Keystone and want to feel the trace + eval flow on something real before instrumenting your own agent, pick an example below, plug in two API keys, and you'll have a working Keystone-traced agent running in five minutes.

## Examples

| Agent | What it does | Folder |
| --- | --- | --- |
| **`lipost`** — Personal LinkedIn Post Agent | Learns your writing voice from a few of your recent LinkedIn posts and drafts new ones in your style — with mood, length, and format controls. | [`linkedin-agent/`](./linkedin-agent/) |

More examples will land in their own folders as the gallery grows.

## Get started

1. Pick an agent folder above.
2. `cd` into it.
3. Follow that folder's `README.md` end-to-end.

Each agent ships with its own `pyproject.toml`, `.env.example`, eval spec, and CLAUDE.md — fully self-contained so you can copy a single folder out into your own repo if that's easier.

## What's in this repo (and what isn't)

- **`LICENSE`** — MIT, repo-wide. Each example agent inherits it.
- **`.gitignore`** — covers Python venvs, `.env` files, `__pycache__`, agent output dirs, etc. for every subfolder.
- **`<agent>/`** — one folder per example agent. Self-contained.

There is intentionally no top-level Python project, no monorepo workspace config, and no shared dependencies. Each agent is its own world. Clone the repo, or just the folder you care about.

## References

- Polarity / Keystone docs: https://docs.polarity.so/
- Keystone setup guide: https://docs.polarity.so/keystone/setup-guide
