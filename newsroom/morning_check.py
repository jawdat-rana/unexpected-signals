"""Publish-morning check: is today's story or replay live, and are the feeds fresh?

Run by .github/workflows/morning.yml. Prints a report; exits 1 if anything needs a look.
Re-dispatches pages.yml once when today's piece is not live, then waits for it.
"""

import subprocess
import sys
import time
import tomllib
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

today = datetime.now(ZoneInfo("Europe/Amsterdam")).date()
base = tomllib.loads(Path("newsroom/site.toml").read_text())["base_url"].rstrip("/") + "/"
problems = []


def live(url):
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return r.status == 200
    except Exception:
        return False


due = []
for kind in ("stories", "replays"):
    for toml in sorted(Path(kind).glob("*/story.toml")):
        meta = tomllib.loads(toml.read_text())
        if meta.get("date") == today and meta.get("status") in ("ready", "published"):
            due.append((meta["title"], f"{base}{kind}/{toml.parent.name}/"))

print(f"== Due today ({today}) ==")
if not due:
    print("nothing scheduled")
for title, url in due:
    if live(url):
        print(f"live: {title} {url}")
        continue
    print(f"NOT LIVE: {title} {url}; dispatching pages.yml")
    subprocess.run(["gh", "workflow", "run", "pages.yml", "--ref", "main"], check=False)
    for _ in range(16):  # up to ~16 min
        time.sleep(60)
        if live(url):
            print(f"live after re-dispatch: {title}")
            problems.append(f"{title} was not live at check time; re-dispatched pages.yml, now up")
            break
    else:
        problems.append(f"{title} still not live after re-dispatch: {url}")

print("\n== Feed freshness ==")
cmd = [sys.executable, "newsroom/freshness.py", "origin/data"]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stdout + r.stderr)
if r.returncode:
    problems.append("Feed freshness:\n```\n" + r.stdout.strip() + "\n```")

if problems:
    Path("report.md").write_text("\n\n".join(f"- {p}" for p in problems) + "\n")
    sys.exit(1)
