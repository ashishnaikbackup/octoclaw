---
title: Build a simple AI tool and post the build log
date: 2027-01-01
status: draft
---

# Build a simple AI tool and post the build log

I spent the morning wiring up a small script that turns a short prompt into a polished LinkedIn post. Nothing fancy — just a Python file that takes a topic, runs it through an LLM prompt, and spits out a draft. I kept it under 30 lines so I could actually finish it in one sitting.

Here's what I did:

1. **Created a `prompt_template.txt`** with three sections: a one-sentence hook, three bullet points, and a one-line call to action. I've seen enough AI slop to know that structure matters more than clever phrasing.

2. **Wrote `build_post.py`** that reads the template, injects the user's topic, calls the model via GitHub Actions, and writes `output.md`. I added a simple check: if the output has fewer than 100 characters, it errors out instead of posting empty garbage.

3. **Added a GitHub Actions workflow** `build-post.yml` that runs the script on push to `main`. It posts the result as a comment on the open issue for this build log. No external services, no API keys flying around — just what's already in the repo.

4. **Tested it** by running `python build_post.py --topic "why I stopped chasing virality"`. The output was clean enough to post with one small edit — I swapped the generic "stay consistent" for "show up even when the numbers aren't there."

The whole thing took about two hours from idea to working script. I'm not trying to revolutionize content creation; I just wanted a starting point that's less blank-page anxiety and more "okay, I have something to react to."

The build log is the point. Not the tool itself.

---

## Social posts

**X / Twitter — three posts, each under 280 characters:**

1. Built a 30-line Python script that turns a prompt into a LinkedIn draft. Structure > clever phrasing. The real win: a GitHub Action that posts the output as a comment on the open issue. No API keys, just repo-internal wiring. (thread)

2. Most AI tooling I've seen is overengineered noise. I wanted something I could finish in one sitting and actually use. The script reads a template, injects the topic, and writes markdown. If the output is under 100 chars, it errors out. Structure saves me from the blank page.

3. Two hours from idea to working build. The script lives at `build_post.py`, the prompt at `prompt_template.txt`, and the CI at `build-post.yml`. I'm posting the build log because the process matters more than the product. If you want the files, open an issue — I'll share the repo link.

**LinkedIn — one post, 150-200 words:**

I built a small AI tool this morning — a Python script that takes a topic and returns a structured LinkedIn post draft. Nothing groundbreaking. The whole thing is under 30 lines of code: a prompt template, a script that injects the topic and calls the model, and a simple guardrail that errors out if the output is under 100 characters.

Why bother? Because I'm tired of the blank page. This isn't about replacing human writing; it's about having a starting point I can react to, edit, and publish. The script lives in this repo, the GitHub Action runs on push to main, and the output posts as a comment on the open issue.

I kept it simple on purpose. The prompt template has three sections: a hook, three bullet points, and a call to action. The guardrail prevents garbage output. If the result needs work, I edit it — which is the point. I'm not trying to automate my voice; I'm trying to reduce the friction between idea and published post.

I'm sharing the build log because the process matters more than the product. If you want the files, drop an issue and I'll share the repo link.

---

_Draft by OctoClaw. Check every number and claim before you post it._
