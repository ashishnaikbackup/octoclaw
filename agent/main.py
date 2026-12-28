import argparse
import importlib
import sys
import traceback

TASKS = {
    "brief": "agent.tasks.brief",
    "chat": "agent.tasks.chat",
    "content": "agent.tasks.content",
    "leads": "agent.tasks.leads",
    "revenue": "agent.tasks.revenue",
    "improve": "agent.tasks.improve",
    "reflect": "agent.tasks.reflect",
}

GROUPS = {
    "all": ["brief", "content", "leads", "reflect"],
    "weekly": ["improve", "revenue"],
}


def main():
    parser = argparse.ArgumentParser(description="OctoClaw agent")
    parser.add_argument("task", nargs="?", default="all")
    args = parser.parse_args()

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
