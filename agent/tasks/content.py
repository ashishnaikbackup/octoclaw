import os
import re

from agent import brain, gitops, llm
from agent.config import today_ist

SYSTEM = (
    "You are OctoClaw, the owner's writing partner. You write in the owner's voice from USER.md: "
    "plain, specific, no hype, no emoji, no 'in today's fast-paced world'. "
    "HARD RULE: never invent a fact, a statistic, a price, a payout, a company policy, a study or a link. "
    "Do not write 'I tested' or 'I earned' numbers the owner never gave you. "
    "Write from the owner's own process and opinions, or say plainly what still needs checking. "
    "If a topic needs real numbers the owner does not have, write the piece around the method instead."
)

QUEUE = "content/queue.md"
DRAFTS = "content/drafts"


def _slug(text):
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text[:60] or "draft"


def _next_topic():
    if not os.path.exists(QUEUE):
        return None, False
    with open(QUEUE, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for idx, line in enumerate(lines):
        if line.strip().startswith("- [ ]"):
            topic = line.split("]", 1)[1].strip()
            lines[idx] = line.replace("- [ ]", "- [x]", 1)
            with open(QUEUE, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            return topic, True
    return None, False


def run():
    topic, used = _next_topic()

    if not topic:
        try:
            topic = llm.complete(
                SYSTEM + "\n\n" + brain.context(),
                "Propose one specific content topic the owner should write today, based on GOALS.md and USER.md. "
                "Reply with the topic only, under 12 words.",
                max_tokens=60,
            ).strip().strip('"')
        except Exception as exc:
            brain.log(f"content: no topic and llm failed ({exc})")
            return

    prompt = (
        f"Write today's piece on this topic: {topic}\n\n"
        "Return markdown in exactly this structure:\n\n"
        "# <title>\n\n"
        "<the piece: 600-900 words, first person, concrete, short paragraphs>\n\n"
        "## Social posts\n\n"
        "**X / Twitter — three posts, each under 280 characters:**\n"
        "1. ...\n2. ...\n3. ...\n\n"
        "**LinkedIn — one post, 150-200 words:**\n\n..."
    )

    try:
        body = llm.complete(SYSTEM + "\n\n" + brain.context(), prompt, max_tokens=1800)
    except Exception as exc:
        brain.log(f"content: llm failed ({exc})")
        return

    date = today_ist()
    os.makedirs(DRAFTS, exist_ok=True)
    path = f"{DRAFTS}/{date}-{_slug(topic)}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write(
            f"---\ntitle: {topic}\ndate: {date}\nstatus: draft\n---\n\n{body.strip()}\n\n"
            "---\n\n_Draft by OctoClaw. Check every number and claim before you post it._\n"
        )

    paths = [path]
    if used:
        paths.append(QUEUE)
    gitops.commit(paths, f"content: draft for {date} — {topic}")
    brain.log(f"content: drafted '{topic}' -> {path}")
