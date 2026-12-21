# ruff: noqa: E501
"""Unlisted schedule page: every story and replay not yet live, soonest first.

Usage: python newsroom/schedule_page.py _site [pr_dir ...]

Reads story.toml from stories/ and replays/ on main plus the pr/<number>/ checkouts
that pages.yml makes, and links the preview pages already built in <site>/preview/.
Writes <site>/preview/index.html (noindex).
"""

import datetime
import html
import sys
import tomllib
from pathlib import Path

site = Path(sys.argv[1])
base = tomllib.loads(Path("newsroom/site.toml").read_text())["base_url"].rstrip("/") + "/"
today = datetime.date.today()
rows = {}  # (kind, slug) -> dict, later sources (PRs) win

for root, label in [(Path("."), "main")] + [(Path(p), f"PR #{Path(p).name}") for p in sys.argv[2:]]:
    for kind in ("stories", "replays"):
        for toml in sorted((root / kind).glob("*/story.toml")):
            meta = tomllib.loads(toml.read_text())
            slug = toml.parent.name
            if label != "main" and (kind, slug) in rows and rows[(kind, slug)]["src"] == "main":
                # a PR copy only counts if it changes the story; main's wins when identical
                if toml.read_text() == (Path(kind) / slug / "story.toml").read_text():
                    continue
            rows[(kind, slug)] = {**meta, "kind": kind, "slug": slug, "src": label}

page_rows = []
for (kind, slug), m in sorted(rows.items(), key=lambda kv: str(kv[1].get("date"))):
    left = list(m.get("open", []))
    # "ready" stays in story.toml after a story goes live, so a ready piece whose date has
    # passed and has nothing open counts as live (the build applies the same rule).
    if m.get("status") == "published" or (
        m.get("status") == "ready" and m.get("date") <= today and not left
    ):
        continue
    link = ""
    if (site / "preview" / slug / "index.html").exists():
        link = f'<a href="{slug}/">preview</a>'
    elif kind == "replays":
        link = "no preview yet"
    page_rows.append(
        f"<tr><td>{m.get('date')}</td><td>{html.escape(m['title'])}"
        f"{' (replay)' if kind == 'replays' else ''}</td>"
        f"<td>{m.get('status')}</td><td>{html.escape('; '.join(left)) or '-'}</td>"
        f"<td>{m['src']}</td><td>{link}</td></tr>"
    )

out = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="robots" content="noindex, nofollow"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Schedule</title>
<style>body{{font:15px system-ui;margin:1.5rem;max-width:70rem}}table{{border-collapse:collapse;width:100%}}
td,th{{border-bottom:1px solid #ddd;padding:.4rem;text-align:left;vertical-align:top}}</style></head><body>
<h1>Upcoming</h1><p>Not yet live, soonest first. Rebuilt on every deploy. <a href="{base}">Site</a></p>
<table><tr><th>Date</th><th>Piece</th><th>Status</th><th>Still open</th><th>From</th><th>Read it</th></tr>
{"".join(page_rows)}</table></body></html>"""
(site / "preview").mkdir(parents=True, exist_ok=True)
(site / "preview" / "index.html").write_text(out, encoding="utf-8")
print(f"Schedule page: {len(page_rows)} upcoming pieces")
