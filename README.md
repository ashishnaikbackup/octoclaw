# OctoClaw

**A personal AI agent that lives entirely in GitHub.** No laptop installs, no server, no VPS. GitHub Actions is the machine, GitHub Issues is the chat, this repo is the brain — and the whole thing runs on free tiers.

A GitHub-native take on the OpenClaw "AI chief of staff" setup (Dr Rushindra Sinha's Ares guide): the same five ideas — memory, hands, schedule, learning from mistakes, owner keeps the final say — with zero software to install and a revenue engine attached.

## What it does without being asked

| When | What happens |
|---|---|
| Every day, 08:00 IST | Opens a **Morning brief** issue: money so far, open loops, today's one money move |
| Every day | Drafts a content piece (article + 3 short posts + a LinkedIn post) into `content/drafts/` |
| Every day | Scans Hacker News for fresh paid gigs matching your keywords and drafts a reply for each |
| Every Sunday | Reads its own activity log and writes new rules into `brain/RULES.md` |
| Every day | Reflects: writes a one-line digest into `brain/MEMORY.md`, counts the day and the streak |
| Every Sunday | Writes a revenue report from `revenue/ledger.json` |
| Whenever you comment on an issue | Replies. That is your chat with the agent — from the GitHub mobile app |
| On every push | Rebuilds the GitHub Pages site: landing page, live dashboard, content, revenue, brain, products |

## The site (GitHub Pages)

`scripts/build_site.py` builds the whole site from the repo at every push:

| Page | What is on it |
|---|---|
| `index.html` | the landing page |
| `dashboard.html` | day count, streak, money vs goal, open loops, recent activity, drafts, skills, learned rules, memory |
| `content.html` | every draft, rendered |
| `revenue.html` | the ledger, goal progress, the last weekly report, the playbook |
| `brain.html` | SOUL, USER, GOALS, RULES, MEMORY, skills — the files it reads every run |
| `products.html` | product cards from `revenue/products/` |
| `chat.html` | talk to the agent and read the reply on the page. Needs a fine-grained GitHub token (Issues: read and write) pasted once — it lives in the browser's localStorage, never in the repo |
| `control.html` | run `/income`, `/goal`, `/rule`, `/remember`, `/skill`, `/topic`, and jump to the files it reads and the workflows |

## Talk to it (Issues = the chat)

Comment on any issue:

- `What should I do about pricing?` — a real answer, using everything in `brain/`
- `/rule Never pitch before 9am IST` — saved to `brain/RULES.md`, permanent
- `/remember I shipped the kit on Gumroad` — saved to `brain/MEMORY.md`
- `/income 499 gumroad starter kit` — logged in the ledger, totals updated
- `/goal 20000` — sets this month's revenue target
- `/skill cold-outreach: three sentences, one question` — saves a reusable procedure into `skills/`, which the agent reads on every run
- `/topic what I learned this week` — adds a line to `content/queue.md`

Open an issue labelled `task` and the title + body become a job.

## The money part

`revenue/PLAYBOOK.md` lists the free channels (digital products, services, affiliate, newsletter) with what the agent does and what only you can do. `revenue/products/` is the catalogue: each `.md` file with a small front-matter block becomes a product card on your GitHub Pages site.

The loop: agent drafts → you approve → you list it → a sale lands → `/income 499 gumroad` → ledger and report update → next morning's brief knows.

## How it is built

```
brain/      SOUL.md  USER.md  RULES.md  MEMORY.md  GOALS.md  LOG.md
agent/      llm.py (providers) · gh.py (Issues API) · gitops.py · tasks/
content/    queue.md + drafts/
revenue/    ledger.json · PLAYBOOK.md · products/ · REPORT.md
scripts/    build_site.py — builds the whole GitHub Pages site
.github/    workflows: daily · chat · self-improve · publish
```

- `agent/llm.py` — one `complete()` call: a chain of keyless endpoints by default, or Gemini, Groq, OpenRouter, OpenAI, Anthropic if you add a key.
- `skills/` — procedures the agent writes for itself and reads on every run.
- `agent/tasks/` — brief, content, leads, revenue, improve, chat. One file each, about 80 lines.
- State is files in git. Every action is a commit, so `git revert` undoes anything the agent did.

## Cost, and no keys

₹0 and **no API key to add**. The agent tries a chain of keyless endpoints — flm, APIsFreeLLM, GrexLabs, Vireonix, VLM Run, Pollinations — and uses the first one that answers. One that fails is skipped for the rest of the run, so a bad endpoint costs seconds, not minutes.

If you ever add a key — a free Gemini key, Groq, OpenRouter, OpenAI or Anthropic — the code picks it up automatically and uses it instead. Set `LLM_PROVIDER` in Settings → Variables to choose.

GitHub Actions minutes are free on a public repo, and so is GitHub Pages.

## Start

Read [SETUP.md](SETUP.md) — 15 minutes, no terminal needed.
