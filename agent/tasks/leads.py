import os
import time

import requests

from agent import brain, gh, gitops, llm
from agent.config import today_ist

SYSTEM = (
    "You are OctoClaw, the owner's business development brain. You write short, human, "
    "non-spammy replies. You never invent experience, numbers or links. "
    "You follow USER.md: only suggest work the owner can actually deliver."
)

KEYWORDS = [
    k.strip()
    for k in (os.environ.get("LEAD_KEYWORDS") or "freelance,contract,hiring,paid").split(",")
    if k.strip()
]


def _hn(keyword, days=7):
    since = int(time.time()) - days * 86400
    r = requests.get(
        "https://hn.algolia.com/api/v1/search_by_date",
        params={
            "query": keyword,
            "tags": "story",
            "numericFilters": f"created_at_i>{since}",
            "hitsPerPage": 8,
        },
        timeout=30,
    )
    r.raise_for_status()
    return r.json().get("hits", [])


def run():
    seen, hits = set(), []
    for kw in KEYWORDS:
        try:
            for h in _hn(kw):
                oid = h.get("objectID")
                if oid and oid not in seen:
                    seen.add(oid)
                    hits.append(h)
        except Exception as exc:
            brain.log(f"leads: HN search failed for '{kw}' ({exc})")

    if not hits:
        brain.log("leads: nothing found today")
        return

    hits = hits[:8]
    lines = [f"_Lead radar — {today_ist()} — Hacker News, last 7 days_", ""]
    for h in hits:
        title = (h.get("title") or "").strip()
        url = h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}"
        lines.append(
            f"- [{title}]({url}) — {h.get('points') or 0} points — "
            f"[HN thread](https://news.ycombinator.com/item?id={h.get('objectID')})"
        )
    body = "\n".join(lines)

    ask = (
        "Here are fresh posts. Pick the 3 where the owner could plausibly sell a service or product "
        "(use USER.md: skills, audience, time). For each: one line on why it fits, then a 2-sentence "
        "reply the owner could post. Skip anything that does not fit and say so in one line.\n\n" + body
    )
    try:
        drafts = llm.complete(SYSTEM + "\n\n" + brain.context(), ask, max_tokens=700)
        body = body + "\n\n## Draft replies\n\n" + drafts.strip()
    except Exception as exc:
        brain.log(f"leads: llm failed ({exc})")

    title = f"Lead radar — {today_ist()}"
    existing = gh.find_issue(title)
    if existing:
        gh.comment(existing["number"], body)
    else:
        gh.create_issue(title, body, ["leads"])
    brain.log(f"leads: posted {len(hits)} leads")
    gitops.commit(["brain/LOG.md"], f"leads: radar {today_ist()}")
