# Status — what is built, what runs, what is left

_Last updated 2026-12-29._

## Running on its own

| When | Workflow | What happens |
|---|---|---|
| 08:00 IST daily (+ a 12:00 IST safety slot) | `daily` | Morning brief issue → content draft → lead radar → reflect (memory line, streak, metrics) → commit → site rebuild |
| Sunday 08:30 IST | `self-improve` | Reads its own log, appends rules to `brain/RULES.md`, writes `revenue/REPORT.md`, posts a revenue report issue |
| Any issue comment | `chat` | Replies. `/rule`, `/remember`, `/income`, `/goal`, `/skill`, `/topic` |
| Any discussion or discussion comment | `discuss` | Replies in the discussion (the in-page Chat widget) |
| Any push to content, brain, revenue, products, skills | `publish` | Rebuilds the GitHub Pages site |

## The site — 8 pages, no keys

`https://ashishnaikbackup.github.io/octoclaw/`

Home · Dashboard · Content · Revenue · Brain · Products · **Chat** · **Control**

- **Dashboard** — day, streak, money vs goal, today's one move, glance bars (queue, goal, drafts, rules, skills, ledger), a 14-day streak grid, drafts-per-day and revenue-per-day charts, last conversations, open loops, activity, skills, learned rules, memory.
- **Chat** — talk to the agent in the page. giscus (free) signs you in with GitHub; the `discuss` workflow answers in the same thread. Goes live once Discussions is enabled and the giscus app is installed on the repo — the build reads the category by itself.
- **Control** — `/income`, `/goal`, `/rule`, `/remember`, `/skill`, `/topic`, links to the files it reads and to the workflows. Each button opens a prefilled GitHub issue; you press Submit.
- **Prompt bar** — under the nav on every page; same prefilled-issue route.
- Everything is one request per page: CSS inlined and minified, no images, no web fonts, no libraries. 8.5–23 KB a page.

## What is verified live

- Four daily runs, streak 2, day 4 logged in `brain/MEMORY.md`
- Content drafts written and rendered on the site (3 so far)
- Lead radar posted from Hacker News (issues #2, #7)
- Chat reply on an issue in ~2 minutes (#4, #5)
- `/topic` from an issue added a line to `content/queue.md` (#5)
- Site built and deployed by `publish`, all eight pages live
- Keyless model chain: flm, APIsFreeLLM, GrexLabs, Vireonix, VLM Run, Pollinations — first that answers wins

## Left for the owner

1. The three `<fill: …>` lines in `brain/USER.md` — audience, time, what you will not do.
2. A real checkout link in `revenue/products/agent-starter-kit.md`.
3. Log a sale with `/income 499 gumroad` when the first rupee lands.
4. Optional: enable Discussions + install the giscus app to switch the Chat page on.

## Known limits

- The keyless model endpoints are best effort: a bad day means the fallback text ("Model unavailable today") instead of a draft, never a crash.
- Free endpoints are small models — read every draft before posting; each ends with a verify note.
- The agent drafts; it never sends, posts, pays or deletes.
- A GitHub Pages site is static: without a credential it cannot post on its own. That is why Chat uses giscus (GitHub sign-in) and the prompt bar opens an issue.
