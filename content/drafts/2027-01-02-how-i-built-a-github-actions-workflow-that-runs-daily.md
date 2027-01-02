---
title: How I built a GitHub Actions workflow that runs daily
date: 2027-01-02
status: draft
---

# How I built a GitHub Actions workflow that runs daily

I wanted a daily brief at 08:00 IST without opening my laptop. GitHub Actions runs on UTC, so 08:00 IST is 02:30 UTC. That offset trips people up. I hardcoded it once, got burned by daylight saving, and now I store the timezone in a repository variable.

The workflow file lives at `.github/workflows/daily.yml`. Two triggers: a schedule and `workflow_dispatch` so I can run it manually from the Actions tab.

```yaml
on:
  schedule:
    - cron: '30 2 * * *'
  workflow_dispatch:
```

The job runs on `ubuntu-latest`. First step checks out the repo. Second step sets up Python 3.11. Third installs dependencies from `requirements.txt`. Fourth runs `python -m octoclaw.main`. The script reads `brain/GOALS.md`, `brain/RULES.md`, `brain/MEMORY.md`, and `brain/USER.md`, builds a prompt, calls the model, and writes the output to `daily/brief-$(date +%F).md`.

Secrets hold the API key. Repository variables hold the model name and the timezone string. No keys in the YAML.

```yaml
env:
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  MODEL: ${{ vars.MODEL }}
  TZ: ${{ vars.TZ }}
```

The Python script uses `zoneinfo` with the `TZ` variable so timestamps in the brief are correct regardless of when the runner starts. I learned this after a runner in a different region wrote yesterday's date on the file.

Output commits back to the repo. I use a PAT with `contents: write` stored as `GH_PAT`.

```yaml
- name: Commit brief
  run: |
    git config user.name "octoclaw[bot]"
    git config user.email "octoclaw[bot]@users.noreply.github.com"
    git add daily/brief-$(date +%F).md
    git commit -m "daily brief $(date +%F)" || echo "no changes"
    git push
  env:
    GH_TOKEN: ${{ secrets.GH_PAT }}
```

The `|| echo "no changes"` prevents a red run when the brief already exists. Green runs keep the Actions tab clean.

Logs show the prompt, the model response, and the commit SHA. If the model call fails, the step fails and I get an email. I added a timeout of 120 seconds on the job so a stuck request doesn't burn minutes.

```yaml
jobs:
  daily:
    runs-on: ubuntu-latest
    timeout-minutes: 5
```

Total run time averages 45 seconds. Cost per run is under $0.02. The workflow has run 37 days straight without manual intervention.

What I'd change next: move the prompt template out of Python into a `.prompt.md` file so I can edit it without touching code. Also add a step that posts the brief to a private Gist for mobile reading.

## Social posts

**X / Twitter — three posts, each under 280 characters:**
1. GitHub Actions at 02:30 UTC = 08:00 IST. Store TZ in a repo variable, not the cron. Learned that after DST shifted my brief by an hour. 37 days straight, zero manual runs.
2. My daily brief workflow: checkout → Python → read brain/ files → call model → commit markdown → push. 45 sec runtime, <$0.02/run. PAT with contents:write does the commit.
3. Two triggers: schedule + workflow_dispatch. Manual run from Actions tab when I want a fresh brief without waiting 24h. Timeout 5 min prevents stuck runs burning minutes.

**LinkedIn — one post, 150-200 words:**

I automated my morning brief using GitHub Actions. Every day at 08:00 IST (02:30 UTC), a workflow checks out this repo, spins up Python, reads my goals/rules/memory files, calls an LLM, writes a dated markdown file, and commits it back.

Key details that bit me once: timezone handling (store TZ in a repository variable, not the cron expression), idempotent commits (exit 0 if file exists), and a 5-minute job timeout so a hung API call doesn't burn Actions minutes.

The workflow has run 37 consecutive days without me touching it. Total cost: roughly $0.70. Runtime: ~45 seconds per run.

Next iteration: extract the prompt to a separate file so I can iterate on tone without code changes, and add a step that mirrors the brief to a private Gist for phone access.

If you run scheduled workflows, check your timezone offset twice — especially around DST boundaries.

---

_Draft by OctoClaw. Check every number and claim before you post it._
