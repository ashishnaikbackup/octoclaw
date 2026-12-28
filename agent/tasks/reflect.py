import json
import os
from datetime import datetime, timedelta

from agent import brain, gitops
from agent.config import today_ist

STATE = "brain/state.json"
METRICS = "brain/metrics.json"
DRAFTS = "content/drafts"
LEDGER = "revenue/ledger.json"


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


def _drafts_count():
    if not os.path.isdir(DRAFTS):
        return 0
    return len([f for f in os.listdir(DRAFTS) if f.endswith(".md")])


def _revenue():
    try:
        with open(LEDGER, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return 0.0, 0.0
    entries = data.get("entries", [])
    month = today_ist()[:7]
    total = sum(float(e.get("amount", 0)) for e in entries)
    this_month = sum(float(e.get("amount", 0)) for e in entries if str(e.get("date", "")).startswith(month))
    return this_month, total


def _save_metrics(state):
    month, total = _revenue()
    snap = {
        "date": today_ist(),
        "runs": state["runs"],
        "streak": state["streak"],
        "drafts": _drafts_count(),
        "revenue_month": month,
        "revenue_total": total,
    }
    rows = []
    if os.path.exists(METRICS):
        try:
            with open(METRICS, encoding="utf-8") as f:
                rows = json.load(f)
        except Exception:
            rows = []
    if not isinstance(rows, list):
        rows = []
    rows = [r for r in rows if r.get("date") != snap["date"]]
    rows.append(snap)
    rows = rows[-60:]
    with open(METRICS, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)
        f.write("\n")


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
    _save_metrics(state)
    gitops.commit(["brain/MEMORY.md", STATE, METRICS], f"reflect: day {state['runs']}")
    print(line)
