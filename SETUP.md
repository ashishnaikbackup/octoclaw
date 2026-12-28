# Setup — 15 minutes, no terminal

You need a GitHub account and a Google account (for the free Gemini key). Nothing else.

## 1. Get the repo onto GitHub

**Option A — web upload (no tools):**
1. On github.com click **+ → New repository**. Name it `octoclaw`, choose **Public**, create it.
2. Click **uploading an existing file**, drag in everything from this folder — including the hidden `.github` folder (on a Mac press `Cmd+Shift+.` in Finder to see it) — and commit.

**Option B — GitHub Desktop:** File → Add local repository → this folder → Publish repository (untick "keep private").

A public repo gets unlimited GitHub Actions minutes. Private works too (2,000 free minutes a month, and one run takes about a minute).

## 2. Turn on write permissions

**Settings → Actions → General → Workflow permissions** → **Read and write permissions** → Save.

Without this the agent can run but cannot commit its own work.

## 3. Turn on the website

**Settings → Pages → Source: GitHub Actions** → Save.

Your site appears at `https://<your-username>.github.io/<repo>`.

## 4. Get a free model key

1. Go to **aistudio.google.com/apikey** → **Create API key** → copy it.
2. In your repo: **Settings → Secrets and variables → Actions → New repository secret**. Name `GEMINI_API_KEY`, paste the key.
3. Optional: on the **Variables** tab add `LLM_MODEL` with a free model ID from AI Studio (for example `gemini-2.5-flash-lite`). Leave it out and the code uses its default.

Other free providers — pick one, same place:

| Provider | Variable `LLM_PROVIDER` | Secret | Free limits (Dec 2026) |
|---|---|---|---|
| Google Gemini | `gemini` (default) | `GEMINI_API_KEY` | Free tier on the Flash / Flash-Lite models, no card |
| Groq | `groq` | `GROQ_API_KEY` | 10 req/min, 100 req/day on `openai/gpt-oss-120b` |
| OpenRouter | `openrouter` | `OPENROUTER_API_KEY` | 20 req/min, 50 req/day on `:free` models |
| OpenAI / Anthropic | `openai` / `anthropic` | `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | Paid |

## 5. Fill in the brain (5 minutes, the highest-leverage step)

Open these in the GitHub web editor (pencil icon):

- `brain/USER.md` — who you are, what you can sell, who you can reach.
- `brain/GOALS.md` — the one number and this month's bets.
- `brain/RULES.md` — keep the standing rules, add your own.
- `revenue/ledger.json` — set `goal_monthly`.

## 6. First run

**Actions → daily → Run workflow** → task `all` → Run.

You should get a **Morning brief** issue, a new file in `content/drafts/`, and a **Lead radar** issue.

## 7. Make it earn

1. Read `revenue/PLAYBOOK.md` and pick one channel.
2. Put your checkout link (Gumroad, Payhip or Ko-fi — all free to start) in the front matter of a product in `revenue/products/`.
3. When money lands, comment `/income 499 gumroad` on any issue.
4. When you learn something, comment `/rule ...`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| 401 or 403 from the model | Secret name wrong, or the key is not enabled for that model |
| 429 | Free-tier rate limit. Wait, or switch `LLM_PROVIDER` |
| Agent runs but nothing is committed | Step 2 — workflow permissions are read-only |
| Site 404 | Step 3 — Pages source must be "GitHub Actions", then re-run `publish` |
| Scheduled runs stop after ~60 days | GitHub disables schedules on inactive repos. The agent's own commits keep it active; if it stops, push any commit |
| Issue comment gets no reply | Only the repo owner and collaborators get replies (by design) |
