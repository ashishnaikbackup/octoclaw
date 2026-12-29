# Status — what is built, what runs, what is left

_Last updated 2026-12-29._

## Running on its own

| When | Workflow | What happens |
|---|---|---|
| 08:00 IST daily | `daily` | Morning brief issue → content draft → lead radar → reflect (memory line, streak, metrics snapshot) → commit |
| Sunday 08:30 IST | `self-improve` | Reads its own log, appends new rules to `brain/RULES.md`, writes `revenue/REPORT.md`, posts a revenue report issue |
| Any issue comment | `chat` | Replies. Commands: `/rule`, `/remember`, `/income`, `/goal`, `/skill`, `/topic` |
| Any push to content, brain, revenue, products, skills | `publish` | Rebuilds the GitHub Pages site |

## The site

`https://ashishnaikbackup.github.io/octoclaw/` — Home · Dashboard · Content · Revenue · Brain · Products · Control

- **Dashboard** — day, streak, money vs goal, today's one move, drafts-per-day and revenue-per-day charts, open loops, activity, skills, learned rules, memory.
- **Chat** — type in the page and read the reply in the page. Uses GitHub Discussions through the free giscus widget: you sign in with GitHub, nothing to paste. Needs Discussions enabled and the giscus app installed on the repo once; the workflow `discuss` answers there.
- **Control** — run any command, jump to the files it reads, open the workflows. Every button opens a prefilled GitHub issue; you press Submit.
- Built by `scripts/build_site.py` from the repo at every push. No server, no database, no keys.

## What is verified live

- Three daily runs completed (day 3, streak 1) and committed their output
- Content drafts written and rendered on the site
- Lead radar posted from Hacker News
- Chat reply on an issue within ~2 minutes
- `/topic` command added a line to `content/queue.md` from an issue
- Site built and deployed by the `publish` workflow, all seven pages return 200

## Left for the owner

1. The three `<fill: …>` lines in `brain/USER.md` — audience, time, what you will not do.
2. A real checkout link in `revenue/products/agent-starter-kit.md`.
3. Log a sale with `/income 499 gumroad` when the first rupee lands.

## Known limits

- The keyless model endpoints are best effort: a bad day means the fallback text ("Model unavailable today") instead of a draft, never a crash.
- Free endpoints are small models — read every draft before posting; each one ends with a verify note.
- The agent drafts; it never sends, posts, pays or deletes.
