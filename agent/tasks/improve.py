from agent import brain, gitops, llm
from agent.config import today_ist

SYSTEM = (
    "You are OctoClaw reviewing your own activity log to get better. You are ruthless about waste: "
    "repeated failures, dead ends, missing rules. You write rules as short imperative bullets."
)


def run():
    log_text = brain.read("LOG.md")
    if not log_text.strip():
        print("no log yet")
        return

    recent = "\n".join(log_text.splitlines()[-150:])
    rules = brain.read("RULES.md")

    prompt = (
        "Below are your last activity log lines and your current RULES.md.\n"
        "Find up to 3 lessons that would make future runs better: a repeated failure, a wasted step, "
        "or a rule that is missing. Write them as short imperative bullet lines, each starting with '- ', "
        "under 20 words, no preamble. If there is nothing new to learn, reply exactly: NONE\n\n"
        f"--- LOG (tail) ---\n{recent}\n\n--- RULES.md ---\n{rules}\n"
    )

    try:
        out = llm.complete(SYSTEM, prompt, max_tokens=400)
    except Exception as exc:
        brain.log(f"improve: llm failed ({exc})")
        return

    if out.strip().upper().startswith("NONE"):
        brain.log("improve: nothing new to learn")
        return

    lines = [l.strip() for l in out.splitlines() if l.strip().startswith("- ")]
    if not lines:
        brain.log("improve: model returned no bullet rules")
        return

    block = "\n".join(lines[:3])
    brain.write("RULES.md", rules.rstrip() + f"\n\n### {today_ist()}\n{block}\n")
    brain.trim_log()
    brain.log(f"improve: added {min(len(lines), 3)} rule(s)")
    gitops.commit(["brain/RULES.md", "brain/LOG.md"], f"brain: self-improvement {today_ist()}")
