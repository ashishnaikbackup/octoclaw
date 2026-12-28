import os
import subprocess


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
    _git("push")
    return True
