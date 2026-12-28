import os
from agent.config import now_ist

BRAIN_DIR = "brain"


def path(name):
    return os.path.join(BRAIN_DIR, name)


def read(name, default=""):
    p = path(name)
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(name, text):
    os.makedirs(BRAIN_DIR, exist_ok=True)
    with open(path(name), "w", encoding="utf-8") as f:
        f.write(text)


def append(name, line):
    text = read(name)
    if text and not text.endswith("\n"):
        text += "\n"
    write(name, text + line + "\n")


def log(line):
    append("LOG.md", f"- {now_ist().strftime('%Y-%m-%d %H:%M')} IST — {line}")


def skills_index():
    d = "skills"
    if not os.path.isdir(d):
        return ""
    rows = []
    for name in sorted(os.listdir(d)):
        if not name.endswith(".md") or name.lower() == "readme.md":
            continue
        first = ""
        with open(os.path.join(d, name), encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    first = line.strip().lstrip("#").strip()
                    break
        rows.append(f"- {name[:-3]}: {first}")
    return "\n".join(rows)


def context(max_chars=7000):
    parts = []
    for name in ("SOUL.md", "USER.md", "RULES.md", "GOALS.md"):
        body = read(name).strip()
        if body:
            parts.append(f"# {name}\n{body}")
    skills = skills_index()
    if skills:
        parts.append("# skills (procedures you wrote for yourself)\n" + skills)
    mem = read("MEMORY.md").strip()
    if mem:
        parts.append("# MEMORY.md (most recent)\n" + "\n".join(mem.splitlines()[-60:]))
    joined = "\n\n".join(parts)
    return joined[-max_chars:]


def trim_log(keep=400):
    lines = read("LOG.md").splitlines()
    if len(lines) > keep:
        write("LOG.md", "\n".join(lines[-keep:]) + "\n")
