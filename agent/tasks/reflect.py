import json
import os
from datetime import datetime, timedelta

from agent import brain, gitops
from agent.config import today_ist

STATE = "brain/state.json"


def load_state():
    if not os.path.exists(STATE):
        return {"runs": 0, "first_run": today_ist(), "last_run": None, "streak": 0}
    with open(STATE, encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")


def day_number():
    return int(load_state().get("runs", 0)) + 1


def run():
    state = load_state()
    today = today_ist()

    log_text = brain.read("LOG.md")
    today_lines = [l for l in log_text.splitlines() if l.startswith("- ") and today in l]
    tasks = []
    for line in today_lines:
        if " — " in line:
            name = line.split(" — ", 1)[1].split(":", 1)[0].strip()
            if name and name not in tasks:
                tasks.append(name)

    yesterday = (datetime.strptime(today, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    if state.get("last_run") == today:
        pass
    elif state.get("last_run") == yesterday:
        state["streak"] = int(state.get("streak", 0)) + 1
    else:
        state["streak"] = 1

    state["runs"] = int(state.get("runs", 0)) + 1
    if not state.get("first_run"):
        state["first_run"] = today
    state["last_run"] = today

    line = f"- {today} — day {state['runs']} (streak {state['streak']}): " + (", ".join(tasks) or "no tasks logged")
    brain.append("MEMORY.md", line)

    save_state(state)
    gitops.commit(["brain/MEMORY.md", STATE], f"reflect: day {state['runs']}")
    print(line)
