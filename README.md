# mock-agents

A template repository for building AI agents that are tested and monitored with **Keystone** by [Polarity](https://docs.polarity.so/). The agent in this repo uses **Google Gemini** as its LLM and `ks.wrap()` to send traces and evaluations to Keystone.

> Status: this is a template. The agent itself lives in this repo (see [The Agent](#the-agent)). Clone or fork it, plug in your own API keys, and run.

---

## What you need before you start

You will need two API keys. Both have free tiers.

| Key | Where to get it | Env var |
| --- | --- | --- |
| Gemini API key | https://aistudio.google.com/app/apikey | `GEMINI_API_KEY` |
| Keystone API key | https://app.paragon.run/app/keystone/settings → **API Keys → Create Key** | `KEYSTONE_API_KEY` |

You also need one of: Node.js ≥ 18, Python ≥ 3.9, or Go ≥ 1.22 (matching whatever stack the agent in this repo uses).

---

## 1. Get a free Gemini API key

1. Open https://ai.google.dev/gemini-api/docs/api-key — Google's official walkthrough.
2. Click through to **Google AI Studio** (https://aistudio.google.com/app/apikey) and sign in with a Google account.
3. Accept the Terms of Service. Google AI Studio will create a default Cloud project and an API key for you automatically.
4. Copy the key. Treat it like a password — never commit it to git.

Add it to a local `.env` file in this repo (don't commit `.env`):

```bash
echo 'GEMINI_API_KEY=your-key-here' >> .env
```

---

## 2. Set up Keystone

Keystone is a QA platform for AI agents — isolated sandboxes, structured invariants, and regression alerts so you can run an agent many times in identical conditions and catch when it gets worse.

### Install the CLI

```bash
curl -fsSL https://ks.polarity.so/install.sh | bash
ks --version
```

### Get a Keystone API key

1. Sign up / sign in at https://app.paragon.run/app/keystone/settings.
2. Go to **API Keys → Create Key**.
3. Copy the key (shown only once, format `ks_live_...`).
4. Append it to your `.env`:

```bash
echo 'KEYSTONE_API_KEY=ks_live_...' >> .env
```

### Run the setup wizard

From this repo's root:

```bash
ks setup
```

The wizard runs seven idempotent phases: `skills`, `mcp`, `spec`, `instrument`, `install`, `snapshot`, `doctor`. It scaffolds:

- `keystone/example.yaml` — starter eval spec
- The Keystone SDK for your detected language
- Skill / MCP files for your coding agent (Claude Code, Cursor, Gemini, Codex, Windsurf, etc.)
- A `doctor` check that confirms the API key works

If anything looks off afterwards:

```bash
ks setup doctor
```

### Run your first evaluation

```bash
ks eval run keystone/example.yaml
```

You should see a passing scenario in 10–30 seconds, plus a `RunResults` JSON printed to stdout.

---

## 3. The Agent — `lipost`

The agent is a **Personal LinkedIn Post Agent**. You paste 5–20 of your recent LinkedIn posts into `samples/posts.md`, and the agent learns your voice from them — average length, line-break habits, hashtag use, opening style, recurring themes — then drafts new posts on a topic you give it. It picks a viral-style hook biased by your chosen mood, supports `single | carousel | with-image` formats, and generates `--count` distinct angles in one Gemini call.

**Why this is your Keystone onboarding example:** you don't need your own agent to start using Keystone. Clone this repo, paste your posts, set two API keys, run `lipost`, and you'll see a real Gemini trace land in your Keystone dashboard within seconds. Every Gemini call goes through `polarity_keystone.wrap_google_genai` — see `linkedin_agent/llm.py:gemini_client` for where the wrap is applied.

### Quickstart

```bash
# 1. Install deps (uv-managed Python project — Python 3.10+)
uv sync

# 2. Replace the template posts in samples/posts.md with your own
$EDITOR samples/posts.md

# 3. Set keys (see sections 1 & 2 above)
cp .env.example .env && $EDITOR .env

# 4. Draft a post
uv run lipost --topic "shipping faster as a small team" --mood funny --length short

# 5. Scaffold the eval spec, then run it
ks setup                          # see §2 — creates / updates keystone/example.yaml
ks eval run keystone/example.yaml
```

### CLI reference

```
lipost --topic "..."
       --mood {serious|funny|neutral}        (default: neutral)
       --length {short|long}                 (short = <1000 chars; default: short)
       --format {single|carousel|with-image} (default: single)
       --count N                             (default: 1; N distinct angles, single Gemini call)
       --samples PATH                        (default: samples/posts.md)
       --explain                             (print the picked archetype + style fingerprint to stderr)
       --out DIR                             (optional: also write each draft to DIR/<ts>-<slug>-<i>.md)
       --model ID                            (default: gemini-2.5-flash)
```

### Samples file format

Each post in `samples/posts.md` starts with a header line:

```
## Post N (single|carousel, image|no-image, #=N)
```

`single|carousel` is the LinkedIn format, `image|no-image` says whether the post had a visual, and `#=N` is the hashtag count (auto-counted from the body if omitted). Everything between one header and the next is the post body, verbatim. The file is read locally; only short excerpts are sent to Gemini as in-context examples of your voice.

---

## Project layout

```
.
├── README.md                  # this file
├── CLAUDE.md                  # repo guide for AI coding tools
├── pyproject.toml             # Python project (managed with uv)
├── .env                       # local secrets (gitignored)
├── .env.example               # template for .env
├── linkedin_agent/            # the agent
│   ├── cli.py                 # Typer entrypoint -> agent.run
│   ├── samples.py             # parse samples/posts.md
│   ├── style.py               # deterministic style fingerprint (no LLM)
│   ├── hooks.py               # 6 hook archetypes + mood-biased picker
│   ├── prompts.py             # prompt templates + banned-phrase list
│   ├── llm.py                 # Gemini client wrapped via wrap_google_genai
│   ├── postprocess.py         # length / hashtags / carousel / image prompt
│   └── agent.py               # pipeline orchestrator
├── samples/posts.md           # YOUR posts (template provided; replace before use)
├── keystone/example.yaml      # eval spec (scaffold with `ks setup`, then customise)
└── out/                       # optional draft output dir (gitignored)
```

---

## Troubleshooting

- `ks --version` not found → re-open your shell or check your `PATH`. Re-run the install script if needed.
- `ks setup doctor` fails on auth → confirm `KEYSTONE_API_KEY` is set in `.env` and starts with `ks_live_`.
- Gemini calls 401/403 → re-check `GEMINI_API_KEY`; keys created today can take a minute to activate.

---

## References

- Polarity / Keystone docs: https://docs.polarity.so/
- Keystone setup guide: https://docs.polarity.so/keystone/setup-guide
- Gemini API key docs: https://ai.google.dev/gemini-api/docs/api-key
- Google AI Studio (key creation): https://aistudio.google.com/app/apikey
