# `lipost` — Personal LinkedIn Post Agent

> One example agent in the [`mock-agents`](../) gallery. Run all commands below from inside *this* folder (`linkedin-agent/`). Each gallery agent is self-contained — own `pyproject.toml`, own `.env`, own eval spec.

Clone the repo, `cd linkedin-agent`, plug in two API keys, and you'll have a working **Keystone-by-[Polarity](https://docs.polarity.so/)** traced AI agent running locally in five minutes. The agent uses Google Gemini, wrapped via `polarity_keystone.wrap_google_genai`, so every model call lands as a Keystone trace and can be evaluated against the spec in `keystone/example.yaml`.

This is an **example, not a product.** Once you've seen Keystone trace and evaluate `lipost`, the same wiring (`linkedin_agent/llm.py`) works for any agent you build.

## Who this is for

- You're **new to Keystone** and want to feel the trace + eval flow on something real before instrumenting your own agent.
- You **don't have an agent yet** but want to start using Keystone — clone this, run it, then fork it.
- You want a **reference implementation** of `wrap_google_genai` you can copy into your own project.

## What you'll need

Two API keys. Both have free tiers.

| Key | Where to get it | Env var |
| --- | --- | --- |
| Gemini | https://aistudio.google.com/app/apikey | `GEMINI_API_KEY` |
| Keystone | provided during your Keystone onboarding (Polarity team) | `KEYSTONE_API_KEY` |

Plus **Python 3.10+** and [`uv`](https://docs.astral.sh/uv/).

> **Heads up on the free Gemini key.** It's perfect for the first run-through, but for serious work you'll want a paid key:
>
> - **Per-minute and per-day rate limits.** Keystone evals run multiple iterations of your agent — free quota burns fast.
> - **503s during peak hours** ("model experiencing high demand"). We saw this in our own testing. It's Google's load, not your code; just wait 60s and retry.
> - **No access to some newer models** on free-tier projects. We saw `gemini-2.0-flash` return `limit: 0` — the model isn't entitled to the free plan even though docs imply it is. Stay on the default `gemini-2.5-flash`.
> - **Quality is fine for hello-world**, lower than paid tiers for production drafts.
>
> **Strongly recommended:** once you're past the first run, set up billing in Google Cloud and use a paid Gemini key. Free tier is a demo path, not an eval-loop path.

---

## 1. Get a free Gemini API key

1. Open https://ai.google.dev/gemini-api/docs/api-key — Google's official walkthrough.
2. Click through to **Google AI Studio** (https://aistudio.google.com/app/apikey) and sign in.
3. Accept the Terms of Service. AI Studio creates a default Cloud project and an API key for you.
4. Copy the key. Treat it like a password — never commit it.

```bash
cp .env.example .env
# then paste GEMINI_API_KEY=... into .env
```

(See the caveat above before you graduate from "kicking the tires" to "running real evals.")

---

## 2. Set up Keystone

Keystone is a QA platform for AI agents — isolated sandboxes, structured invariants, regression alerts. It runs your agent many times in identical conditions and catches when it gets worse.

### Install the CLI

```bash
curl -fsSL https://ks.polarity.so/install.sh | bash
ks --version
```

### Drop your Keystone API key into `.env`

Your Keystone key is provisioned during onboarding by the Polarity team. Once you have it:

```
KEYSTONE_API_KEY=ks_live_...
```

### Run the setup wizard

```bash
ks setup
```

`ks setup` is a 7-phase idempotent wizard that scaffolds Keystone into any repo. **In this template specifically, most phases are no-ops because we've pre-baked the SDK install and the LLM wrap.** What it'll actually do on a fresh clone:

- **Drop skill files for your coding agent** — one per detected tool. After setup you'll see e.g. `.claude/skills/keystone/SKILL.md`, `.cursor/rules/keystone.mdc`, `.gemini/skills/keystone/SKILL.md`, `.codex/skills/keystone/SKILL.md`, `.windsurf/skills/keystone/SKILL.md`, `.opencode/skills/keystone/SKILL.md`. These teach Claude Code / Cursor / Gemini / Codex / Windsurf to write Keystone-aware code without you explaining it every time.
- **Register the Keystone MCP server** in your tool's config (`.mcp.json`, `.cursor/mcp.json`, etc.) so the coding tool can call Keystone APIs directly.
- **Overwrite `keystone/example.yaml`** — replacing the documentation-only placeholder in this repo with the real schema.
- **Run `doctor`** — confirms your `KEYSTONE_API_KEY` works and the Keystone server is reachable.

Phases that are **no-ops in this repo** because we already did them:

- `instrument` — your LLM client is already wrapped at `linkedin_agent/llm.py:gemini_client` via `polarity_keystone.wrap_google_genai`.
- `install` — `polarity-keystone` is already a dependency in `pyproject.toml` (so `uv sync` already pulled it in).
- `snapshot` — packaging hint, not relevant for a local CLI like this.

If anything looks off:

```bash
ks setup doctor
```

### Run your first evaluation

```bash
ks eval run keystone/example.yaml
```

You should see a passing scenario in 10–30 seconds plus a `RunResults` JSON on stdout.

---

## 3. The Agent — `lipost`

`lipost` is a **personal LinkedIn post drafter**. You paste 5–20 of your recent LinkedIn posts into `samples/posts.md`, and the agent learns your voice from them — typical length, line-break habits, hashtag use, opening style, recurring themes — then drafts new posts on a topic you give it.

It picks a viral-style hook biased by your chosen mood (`serious | funny | neutral`), supports `single | carousel | with-image` formats, and generates `--count` distinct angles in one Gemini call. Every Gemini call goes through `linkedin_agent/llm.py:gemini_client`, where `polarity_keystone.wrap_google_genai` does the tracing.

### Quickstart

```bash
# 1. Install deps
uv sync

# 2. Replace the placeholder posts in samples/posts.md with your own
$EDITOR samples/posts.md

# 3. Set keys
cp .env.example .env && $EDITOR .env

# 4. Draft a post
uv run lipost --topic "shipping faster as a small team" --mood funny --length short --explain
```

**Note:** the three posts that ship in `samples/posts.md` are placeholders we wrote so the agent has *something* to read on first run. Replace them with your own posts — the more samples (5–20), the tighter the style fingerprint.

### Sample output

What success looks like — actual draft from a test run on `gemini-2.5-flash`:

```
> uv run lipost --topic "shipping faster as a small team" --mood funny --length short --explain

Hook archetype: confession
Mood: funny | Length: short | Format: single | Count: 1

I confess, for a long time I thought our team was slow to ship.
Turns out, they were just busy building the 12 things I *insisted* were 'critical.'

The real bottleneck wasn't lines of code or sprint velocity. It was my inability
to describe what we were building in one clear sentence.

If you can't tell me what it is in one sentence, you're not ready to build it.
You're just generating expensive busywork.
The clearest sentence usually leads to the fastest ship.

#productdevelopment #smallteams
```

### CLI reference

```
lipost --topic "..."
       --mood {serious|funny|neutral}        (default: neutral)
       --length {short|long}                 (short = <1000 chars; default: short)
       --format {single|carousel|with-image} (default: single)
       --count N                             (default: 1; N distinct angles, single Gemini call)
       --samples PATH                        (default: samples/posts.md)
       --explain                             (print picked archetype + style fingerprint to stderr)
       --out DIR                             (optional: also write each draft to DIR/<ts>-<slug>-<i>.md)
       --model ID                            (default: gemini-2.5-flash)
```

### Samples file format

Each post in `samples/posts.md` starts with a header:

```
## Post N (single|carousel, image|no-image, #=N)
```

`single|carousel` is the LinkedIn format, `image|no-image` says whether the post had a visual, `#=N` is the hashtag count (auto-counted from the body if omitted). Everything between one header and the next is the post body, verbatim. The file is read locally; only short excerpts ship to Gemini.

---

## 4. Make it yours

The `lipost` agent is a worked example. The interesting reusable parts are the wiring, not the LinkedIn-ness.

**To adapt to a different domain:** replace `samples/posts.md` with whatever input source matters to you, edit `linkedin_agent/prompts.py` for the new task, and the Keystone trace + eval wiring keeps working unchanged.

**To swap LLM providers:** `linkedin_agent/llm.py:gemini_client` is the *only* place a client is built. Swap `google-genai` + `wrap_google_genai` for `openai` + `wrap_openai` (already in `polarity_keystone`) — the rest of the agent doesn't change.

**To add eval scenarios:** extend `keystone/example.yaml` after `ks setup` scaffolds the real schema. The seven scenarios documented in the placeholder file are a starter checklist, not a ceiling.

**To change the writing-style logic:** `linkedin_agent/style.py` is pure-Python deterministic stats — modify freely. `linkedin_agent/hooks.py` holds the hook archetype library. `linkedin_agent/prompts.py:BANNED_PHRASES` is the single source of truth for cliche-blocking.

This is a template. No backwards-compatibility constraints. Fork it and break things.

---

## Project layout

```
.
├── README.md                  # this file
├── CLAUDE.md                  # repo guide for AI coding tools
├── LICENSE                    # MIT
├── pyproject.toml             # Python project (managed with uv)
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
├── samples/posts.md           # YOUR posts (placeholders provided; replace before serious use)
├── keystone/example.yaml      # eval spec (scaffold with `ks setup`, then customise)
└── out/                       # optional draft output dir (gitignored)
```

After you run `ks setup`, expect these to also appear (one per coding tool the wizard detects on your machine):

```
.claude/skills/keystone/SKILL.md
.cursor/rules/keystone.mdc
.gemini/skills/keystone/SKILL.md
.codex/skills/keystone/SKILL.md
.windsurf/skills/keystone/SKILL.md
.opencode/skills/keystone/SKILL.md
.mcp.json                       # MCP server registration
```

Commit them — they make your coding tool Keystone-aware on every future session.

---

## Troubleshooting

- **`ks --version` not found** → re-open your shell or check your `PATH`. Re-run the install script if needed.
- **`ks setup doctor` fails on auth** → confirm `KEYSTONE_API_KEY` is set in `.env` and starts with `ks_live_`.
- **Gemini 401/403** → re-check `GEMINI_API_KEY`; keys created today can take a minute to activate.
- **Gemini 503 ("high demand")** → almost always Google's load, not your code. Wait 60s and retry on the same model. If it persists across multiple sessions, switch to a paid key.
- **Gemini 429 with `limit: 0`** → that model isn't entitled to your free-tier project. Stay on `gemini-2.5-flash` or upgrade to a paid key.
- **`KEYSTONE_API_KEY not set; running un-traced`** warning → expected if you haven't pasted your Keystone key yet. The agent still runs, but no trace lands in Keystone.

---

## References

- Polarity / Keystone docs: https://docs.polarity.so/
- Keystone setup guide: https://docs.polarity.so/keystone/setup-guide
- Gemini API key docs: https://ai.google.dev/gemini-api/docs/api-key
- Google AI Studio (key creation): https://aistudio.google.com/app/apikey
