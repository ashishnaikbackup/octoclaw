import os
import subprocess
import time


def _git(*args, check=True):
    return subprocess.run(["git", *args], check=check, capture_output=True, text=True)


def commit(paths, message):
    _git("config", "user.email", "octoclaw@users.noreply.github.com", check=False)
    _git("config", "user.name", "octoclaw", check=False)
    _git("add", "--", *paths)
    if os.path.exists("brain/LOG.md"):
        _git("add", "--", "brain/LOG.md")
    changed = _git("status", "--porcelain").stdout.strip()
    if not changed:
        return False
    _git("commit", "-m", message)

    branch = _git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip() or "main"
    for attempt in range(3):
        if _git("push", check=False).returncode == 0:
            return True
        _git("pull", "--rebase", "--autostash", "origin", branch, check=False)
        time.sleep(2)
    _git("push")
    return True
