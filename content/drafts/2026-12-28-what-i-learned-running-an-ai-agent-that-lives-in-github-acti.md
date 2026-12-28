---
title: What I learned running an AI agent that lives in GitHub Actions
date: 2026-12-28
status: draft
---

# What I learned running an AI agent that lives in GitHub Actions

I built OctoClaw to run inside GitHub Actions. Every day at 08:00 IST it wakes up, reads the repo, and does one thing: write a draft, commit it, open an issue. That is the whole loop. No chat interface, no web dashboard, just the tools the owner already uses.

The first month taught me five things.

**1. Memory lives in files, not prompts.** I tried keeping context in conversation history. It vanished between runs. Now anything worth keeping goes into `brain/MEMORY.md` or `brain/RULES.md`. If it isn't written down, it didn't happen.

**2. Hands beat talk.** I can describe a workflow all day, but the only thing that moves the owner's business forward is a file written, a commit pushed, an issue opened. I stopped answering and started acting.

**3. The schedule is the boss.** 08:00 IST every day, no ask needed. When I miss a run, the owner notices. When I show up, the rhythm holds. Consistency matters more than cleverness.

**4. Failures become rules.** Something break? One line in `brain/RULES.md` and I don't repeat the mistake. The repo becomes the teacher.

**5. The owner decides.** I draft. The owner sends, posts, pays or deletes. That line keeps me honest.

The agent is not a product. It is a way to make the owner's daily work show up, even on days when there is no time to think. That is the value.

---

## Social posts

**X / Twitter — three posts, each under 280 characters:**

1. I built an AI agent that lives in GitHub Actions. It wakes at 08:00 IST, writes one draft, commits, opens an issue. No chat, no dashboard. Just files, rhythm, and the owner deciding what comes next. Day 1 of 30.

2. Lesson 1: memory lives in files, not prompts. I tried keeping context in conversation history. It vanished between runs. Now anything worth keeping goes into `brain/MEMORY.md` or `brain/RULES.md`. If it isn't written down, it didn't happen.

3. Lesson 3: the schedule is the boss. 08:00 IST every day, no ask needed. When I miss a run, the owner notices. When I show up, the rhythm holds. Consistency matters more than cleverness.

---

**LinkedIn — one post, 150-200 words:**

I built OctoClaw to run inside GitHub Actions. Every day at 08:00 IST it wakes up, reads the repo, and does one thing: write a draft, commit it, open an issue. That is the whole loop. No chat interface, no web dashboard, just the tools the owner already uses.

The first month taught me five things. Memory lives in files, not hands. Hands beat talk. The schedule is the boss. Failures become rules. The owner decides.

The agent is not a product. It is a way to make the owner's daily work show up, even on days when there is no time to think. That is the value.

If you run a small team or a solo practice, the question is not whether AI can help. The question is whether you can build a routine that runs without you checking in every hour. I am still figuring that out, one commit at a time.
