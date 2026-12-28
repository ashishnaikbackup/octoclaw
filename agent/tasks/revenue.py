from agent import brain, gh, gitops, ledger, llm
from agent.config import stamp_ist, today_ist

SYSTEM = (
    "You are OctoClaw, the owner's operator. Read the revenue numbers and say the one true thing: "
    "what is working, what is dead, and the single next action. Under 120 words. No cheerleading."
)


def run():
    s = ledger.summary()
    month = today_ist()[:7]
    pct = round(s["this_month"] / s["goal"] * 100) if s["goal"] else 0

    by_month = {}
    for e in s["entries"]:
        key = str(e.get("date", ""))[:7] or "unknown"
        by_month[key] = by_month.get(key, 0) + float(e.get("amount", 0))

    lines = [f"_Revenue report — {stamp_ist()}_", ""]
    lines.append(f"- This month ({month}): **{ledger.money(s['this_month'])}**")
    lines.append(f"- Goal: {ledger.money(s['goal'])} — {pct}% there")
    lines.append(f"- All time: {ledger.money(s['total'])} from {s['count']} entries")
    lines.append("")

    if by_month:
        lines.append("## By month")
        for k in sorted(by_month):
            lines.append(f"- {k}: {ledger.money(by_month[k])}")
        lines.append("")

    if s["entries"]:
        lines.append("## Entries")
        for e in s["entries"][-15:]:
            note = f" — {e.get('note')}" if e.get("note") else ""
            lines.append(f"- {e.get('date')} — {ledger.money(e.get('amount', 0))} — {e.get('source', '')}{note}")
    else:
        lines.append("No entries yet. When money lands, comment `/income <amount> <source>` on any issue.")

    lines.append("")
    lines.append("## Read")
    try:
        lines.append(
            llm.complete(
                SYSTEM + "\n\n" + brain.context(),
                "Revenue ledger:\n" + "\n".join(lines),
                max_tokens=250,
            ).strip()
        )
    except Exception as exc:
        brain.log(f"revenue: llm failed ({exc})")
        lines.append("Model unavailable — read the numbers yourself.")

    body = "\n".join(lines)

    with open("revenue/REPORT.md", "w", encoding="utf-8") as f:
        f.write(body + "\n")
    gitops.commit(["revenue/REPORT.md"], f"revenue: weekly report {today_ist()}")

    gh.create_issue(f"Revenue report — {today_ist()}", body, ["revenue"])
    brain.log(f"revenue: report sent ({ledger.money(s['this_month'])} this month, {pct}% of goal)")
