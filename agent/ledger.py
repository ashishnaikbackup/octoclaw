import json
import os

from agent.config import today_ist

PATH = "revenue/ledger.json"
DEFAULT = {"currency": "INR", "goal_monthly": 10000, "entries": []}


def load():
    if not os.path.exists(PATH):
        return dict(DEFAULT)
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(data):
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def add(amount, source, note=""):
    data = load()
    data.setdefault("entries", []).append(
        {"date": today_ist(), "amount": float(amount), "source": source, "note": note}
    )
    save(data)
    return data


def money(x, currency="INR"):
    return f"{currency} {float(x):,.0f}"


def summary():
    data = load()
    entries = data.get("entries", [])
    month = today_ist()[:7]
    total = sum(float(e.get("amount", 0)) for e in entries)
    this_month = sum(
        float(e.get("amount", 0)) for e in entries if str(e.get("date", "")).startswith(month)
    )
    return {
        "total": total,
        "this_month": this_month,
        "count": len(entries),
        "goal": float(data.get("goal_monthly", 0) or 0),
        "currency": data.get("currency", "INR"),
        "entries": entries,
    }
