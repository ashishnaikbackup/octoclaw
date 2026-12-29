import argparse
import importlib
import json
import os
import sys
import traceback

from agent.config import today_ist

TASKS = {
    "brief": "agent.tasks.brief",
    "chat": "agent.tasks.chat",
    "content": "agent.tasks.content",
    "leads": "agent.tasks.leads",
    "revenue": "agent.tasks.revenue",
    "improve": "agent.tasks.improve",
    "reflect": "agent.tasks.reflect",
    "discuss": "agent.tasks.discuss",
}

GROUPS = {
    "all": ["brief", "content", "leads", "reflect"],
    "weekly": ["improve", "revenue"],
}


def _already_ran_today():
    try:
        with open("brain/state.json", encoding="utf-8") as f:
            return json.load(f).get("last_run") == today_ist()
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser(description="OctoClaw agent")
    parser.add_argument("task", nargs="?", default="all")
    args = parser.parse_args()

    # The schedule fires twice a day as a safety net; a second scheduled run on a day
    # that already produced a brief skips, so the twice-daily slots cost nothing.
    if (
        os.environ.get("RUN_EVENT") == "schedule"
        and args.task == "all"
        and _already_ran_today()
    ):
        print("skip: the daily run already happened today")
        return

    if args.task in GROUPS:
        names = GROUPS[args.task]
    elif args.task in TASKS:
        names = [args.task]
    else:
        print(f"unknown task: {args.task}")
        sys.exit(2)

    failed = []
    for name in names:
        print(f"\n=== {name} ===")
        try:
            importlib.import_module(TASKS[name]).run()
            print(f"ok: {name}")
        except Exception as exc:
            traceback.print_exc()
            failed.append(name)
            print(f"failed: {name}: {exc}")

    if failed:
        print(f"\nfailed tasks: {', '.join(failed)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
