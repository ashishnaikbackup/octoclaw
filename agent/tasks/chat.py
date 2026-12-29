import json
import os
import re

from agent import brain, gh, gitops, ledger, llm
from agent.config import today_ist

SYSTEM = (
    "You are OctoClaw, the owner's personal AI chief of staff, replying inside a GitHub issue. "
    "Reply in markdown, under 180 words, concrete. You cannot browse the web from here. "
    "Never invent facts, prices, links or commands. The only commands that exist are: "
    "/rule <text>, /remember <text>, /income <amount> <source>, /goal <amount>, /skill <name>: <text>, /topic <text>. "
    "Never mention any other command. Follow SOUL.md and USER.md."
)


def _event():
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        return json.load(f)


def run():
    ev = _event()
    issue = ev.get("issue") or {}
    number = issue.get("number")
    if not number:
        print("no issue in event")
        return

    if "comment" in ev:
        text = (ev["comment"].get("body") or "").strip()
    else:
        title = (issue.get("title") or "").strip()
        body = (issue.get("body") or "").strip()
        # An issue opened from the Control page puts the command in the body.
        text = body if body.startswith("/") else (title + "\n\n" + body).strip()

    if not text:
        return

    reply = handle(text)
    gh.comment(number, reply)

    from agent.config import stamp_ist

    brain.append(
        "THREAD.md",
        f"\n## {stamp_ist()} — issue #{number}\n\n**You:** {text.strip()[:1200]}\n\n**OctoClaw:** {reply.strip()[:2000]}\n",
    )
    brain.log(f"chat: replied on #{number} — {text.splitlines()[0][:60]}")
    gitops.commit(["brain/LOG.md", "brain/THREAD.md"], "chat: log + thread")


def handle(text):
    if text.startswith("/rule "):
        rule = text[len("/rule "):].strip()
        brain.append("RULES.md", f"- {rule}")
        gitops.commit(["brain/RULES.md"], "brain: rule added from chat")
        return f"Added to `brain/RULES.md`:\n\n> {rule}"

    if text.startswith("/remember "):
        note = text[len("/remember "):].strip()
        brain.append("MEMORY.md", f"- {today_ist()} — {note}")
        gitops.commit(["brain/MEMORY.md"], "brain: memory added from chat")
        return f"Remembered:\n\n> {note}"

    if text.startswith("/skill "):
        rest = text[len("/skill "):].strip()
        if ":" in rest:
            name, body = rest.split(":", 1)
        elif " " in rest:
            name, body = rest.split(None, 1)
        else:
            name, body = rest, ""
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "skill"
        os.makedirs("skills", exist_ok=True)
        path = f"skills/{slug}.md"
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# {name.strip()}\n\n{body.strip()}\n")
        gitops.commit([path], f"skills: added {slug}")
        return f"Skill saved to `skills/{slug}.md`. I read the skills list every run."

    if text.startswith("/topic "):
        topic = text[len("/topic "):].strip().splitlines()[0].strip()
        if not topic:
            return "Usage: `/topic what I learned running an agent in GitHub`"
        q = "content/queue.md"
        current = open(q, encoding="utf-8").read() if os.path.exists(q) else "# Content queue\n"
        if not current.endswith("\n"):
            current += "\n"
        with open(q, "w", encoding="utf-8") as f:
            f.write(current + f"- [ ] {topic}\n")
        gitops.commit([q], f"queue: + {topic[:40]}")
        return f"Added to the content queue:\n\n> {topic}"

    if text.startswith("/income "):
        rest = text[len("/income "):].strip()
        parts = rest.split(None, 1)
        try:
            amount = float(parts[0].replace(",", "").replace("₹", ""))
        except (ValueError, IndexError):
            return "Usage: `/income 2500 gumroad ebook sale`"
        source = parts[1] if len(parts) > 1 else "unspecified"
        ledger.add(amount, source)
        gitops.commit(["revenue/ledger.json"], f"revenue: +{amount:g} from {source}")
        s = ledger.summary()
        return (
            f"Logged {ledger.money(amount)} from {source}.\n\n"
            f"This month: **{ledger.money(s['this_month'])}** of {ledger.money(s['goal'])}."
        )

    if text.startswith("/goal "):
        rest = text[len("/goal "):].strip()
        try:
            goal = float(rest.replace(",", "").replace("₹", ""))
        except ValueError:
            return "Usage: `/goal 20000`"
        data = ledger.load()
        data["goal_monthly"] = goal
        ledger.save(data)
        gitops.commit(["revenue/ledger.json"], f"revenue: goal set to {goal:g}")
        return f"Monthly goal set to **{ledger.money(goal)}**."

    prompt = f"Brain context:\n{brain.context()}\n\nThe owner wrote this in an issue:\n\n{text}\n\nReply."
    try:
        return llm.complete(SYSTEM, prompt, max_tokens=600).strip()
    except Exception as exc:
        return f"I could not reach the model just now ({exc}). Check the Actions log for this run."
