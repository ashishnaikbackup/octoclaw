from agent import brain, gh, gitops, ledger, llm
from agent.tasks.reflect import day_number
from agent.config import stamp_ist, today_ist

SYSTEM = (
    "You are OctoClaw, the owner's personal AI chief of staff running inside their GitHub repo. "
    "You are blunt, concrete and brief. You never invent facts, numbers or links. "
    "You follow SOUL.md and USER.md below."
)


def run():
    today = today_ist()
    title = f"Morning brief — {today}"

    open_issues = gh.list_issues(state="open")
    loops = [i for i in open_issues if i["title"] != title]
    s = ledger.summary()

    lines = [f"_Generated {stamp_ist()} — day {day_number()}_", "", "## Money"]
    lines.append(
        f"- This month: **{ledger.money(s['this_month'])}** of the {ledger.money(s['goal'])} goal"
    )
    lines.append(f"- All time: {ledger.money(s['total'])} across {s['count']} entries")
    lines.append("")
    lines.append("## Open loops")
    if loops:
        for i in loops[:8]:
            lines.append(f"- #{i['number']} {i['title']}")
    else:
        lines.append("- Nothing open. Pick one thing from GOALS.md.")
    lines.append("")
    lines.append("## Today's one move")
    lines.append(_one_move(s, loops))
    lines.append("")
    lines.append("---")
    lines.append(
        "Reply on this issue to talk to me. `/rule ...` `/remember ...` `/income 499 gumroad` `/goal 20000`"
    )
    body = "\n".join(lines)

    existing = gh.find_issue(title)
    if existing:
        gh.comment(existing["number"], body)
    else:
        gh.create_issue(title, body, ["brief"])

    brain.log(f"brief: sent ({len(loops)} open loops, month {ledger.money(s['this_month'])})")
    gitops.commit(["brain/LOG.md"], f"brief: {today}")


def _one_move(s, loops):
    prompt = (
        f"State: monthly revenue {ledger.money(s['this_month'])} against a {ledger.money(s['goal'])} goal. "
        f"{len(loops)} open loops: " + "; ".join(i["title"] for i in loops[:5]) + "\n\n"
        "Give me ONE concrete money move for today, in two sentences: what to do and what artifact to produce. "
        "It must be doable in under an hour with free tools and no spending."
    )
    try:
        return llm.complete(SYSTEM + "\n\n" + brain.context(), prompt, max_tokens=200).strip()
    except Exception as exc:
        brain.log(f"brief: llm failed ({exc})")
        return "Model unavailable today. Fallback move: finish one small thing and put a price on it."
