"""AI in what people search and download, for the year-end search story.

Reads the Google "Trending now" and Apple App Store snapshots the collector
stores on the `data` branch and writes small chart CSVs to
stories/searched-but-not-for-ai/data/.

    git fetch origin data
    git worktree add data-branch origin/data
    python analysis/year-end-search/prepare.py data-branch/data

Google trending: the RSS feed per country (NL, BE, DE, GB, US), saved every
hour. Each row is one trending search with Google's rough traffic bucket
("200+") and the news article Google links to it. A search that trends twice
counts once per country.

App Store: Apple's top 100 free iPhone apps per country, saved every 3 hours.
A rank in this chart says how fast an app is being downloaded now, not how many
people use it.
"""

from __future__ import annotations

import csv
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "stories" / "searched-but-not-for-ai" / "data"

FIRST = date(2026, 11, 23)  # first whole day with every feed
LAST = date(2026, 12, 15)  # last whole day before the story was finished
COUNTRIES = {
    "NL": "Netherlands",
    "BE": "Belgium",
    "DE": "Germany",
    "GB": "United Kingdom",
    "US": "United States",
}

# Assistants as they are named in the App Store.
ASSISTANTS = {
    "ChatGPT": re.compile(r"^ChatGPT"),
    "Claude": re.compile(r"^Claude by Anthropic"),
    "Gemini": re.compile(r"^Google Gemini"),
    "Meta AI": re.compile(r"^Meta\sAI"),
    "Copilot": re.compile(r"^Microsoft Copilot"),
    "Grok": re.compile(r"^Grok"),
    # Meta's agent app, out on 6 December 2026; the name is translated per store.
    "Muse": re.compile(r"^Muse (from|van|von|de) Meta"),
}

# A search that names an AI assistant, model or lab, or AI itself.
AI_WORDS = (
    r"ai|ki|ia|chatgpt|openai|open ai|anthropic|claude code|claude ai|opus \d[\d.]*|"
    r"gemini ai|gemini \d|"
    r"copilot|grok|perplexity|deepseek|mistral ai|chatbot|vibe coding|sam altman|dario amodei|"
    r"andrej karpathy|muse ai"
)
AI_QUERY = re.compile(rf"(?:^|[\s-])(?:{AI_WORDS})(?:$|[\s-])", re.I)
# Searches that only look like AI: a German actor, a meteor shower.
NOT_AI = re.compile(r"claude[- ]oliver|geminid", re.I)
# Meta's agent "Muse": the word also trends for the band, so only count it when
# the headline says AI. "Museum" and "Musetti" don't match.
MUSE = re.compile(r"\bmuse\b", re.I)
# A news headline about AI. Short words in capitals only: "ai" is Italian, "j'ai" French.
AI_HEADLINE_SHORT = re.compile(r"\b(AI|KI|IA|A\.I\.)\b")
AI_HEADLINE_LONG = re.compile(
    r"\b(artificial intelligence|kunstmatige intelligentie|künstliche intelligenz|"
    r"intelligence artificielle|chatbots?|ChatGPT|OpenAI|Anthropic|Claude|Gemini \d|Copilot|"
    r"Grok|Perplexity|DeepSeek|agentic)\b",
    re.I,
)


def ai_headline(text: str) -> bool:
    """True when a news headline is about AI."""
    return bool(AI_HEADLINE_SHORT.search(text) or AI_HEADLINE_LONG.search(text))


NVIDIA = re.compile(r"nvidia|jensen huang|alice huang", re.I)


def read(folder: Path):
    for path in sorted(folder.glob("*/*/*.csv")):
        if not FIRST <= date.fromisoformat(path.stem) <= LAST:
            continue
        with path.open(newline="", encoding="utf-8") as f:
            yield from csv.DictReader(f)


def trending(data: Path) -> None:
    seen: dict[tuple[str, str], dict] = {}
    for r in read(data / "google_trending"):
        key = (r["geo"], r["title"].strip().lower())
        seen.setdefault(key, r)

    def kind(query: str, headline: str) -> str:
        if NOT_AI.search(query):
            return "other"
        if AI_QUERY.search(query) or (MUSE.search(query) and ai_headline(headline)):
            return "names_ai"
        if ai_headline(headline):
            return "ai_news"
        if NVIDIA.search(query + " " + headline):
            return "nvidia"
        return "other"

    totals = defaultdict(Counter)
    traffic = defaultdict(Counter)
    listed = []
    for (geo, query), r in seen.items():
        k = kind(query, r["news_title"])
        t = int(r["traffic_min"] or 0)
        totals[geo][k] += 1
        totals[geo]["all"] += 1
        traffic[geo][k] += t
        traffic[geo]["all"] += t
        if k == "names_ai":
            listed.append(
                {
                    "country": COUNTRIES[geo],
                    "query": query,
                    "traffic": r["approx_traffic"],
                    "traffic_min": t,
                    "started": r["started"][:10],
                    "headline": r["news_title"],
                }
            )

    with (OUT / "trending.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["country", "kind", "searches", "share", "traffic_share"])
        for geo, name in COUNTRIES.items():
            for k in ["names_ai", "ai_news", "nvidia", "other"]:
                w.writerow(
                    [
                        name,
                        k,
                        totals[geo][k],
                        round(totals[geo][k] / totals[geo]["all"], 4),
                        round(traffic[geo][k] / traffic[geo]["all"], 4),
                    ]
                )
    listed.sort(key=lambda d: (-d["traffic_min"], d["country"], d["query"]))
    with (OUT / "ai_searches.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(listed[0]))
        w.writeheader()
        w.writerows(listed)

    all_ = sum(t["all"] for t in totals.values())
    named = sum(t["names_ai"] for t in totals.values())
    news = sum(t["ai_news"] for t in totals.values())
    print(
        f"trending: {all_} searches, {named} name AI ({named / all_:.1%}), "
        f"{news} more with AI news ({news / all_:.1%})"
    )
    for geo in COUNTRIES:
        t = totals[geo]
        print(
            f"  {geo}: {t['all']} searches, names AI {t['names_ai']}, "
            f"AI news {t['ai_news']}, nvidia {t['nvidia']}"
        )


def apps(data: Path) -> None:
    ranks = defaultdict(list)
    snapshots = defaultdict(set)
    top10 = defaultdict(set)
    for r in read(data / "apple_charts"):
        if r["chart"] != "apps-free":
            continue
        day = r["fetched_at"][:10]
        country = r["country"].upper()
        snapshots[country].add(r["fetched_at"])
        for app, pattern in ASSISTANTS.items():
            if pattern.match(r["name"]):
                rank = int(r["rank"])
                ranks[(country, app, day)].append(rank)
                if rank <= 10:
                    top10[country].add(r["fetched_at"])

    with (OUT / "assistant_ranks.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["country", "app", "date", "rank", "best", "worst", "snapshots"])
        for (country, app, day), v in sorted(ranks.items()):
            w.writerow([COUNTRIES[country], app, day, statistics.median(v), min(v), max(v), len(v)])

    print(
        "app store: median rank over the whole period "
        "(and share of snapshots with an assistant in the top 10)"
    )
    for country in COUNTRIES:
        med = {
            app: statistics.median(
                sum((v for (c, a, _), v in ranks.items() if c == country and a == app), []) or [0]
            )
            for app in ASSISTANTS
        }
        share = len(top10[country]) / len(snapshots[country])
        print(
            f"  {country}: "
            + ", ".join(f"{a} {m:g}" for a, m in med.items() if m)
            + f"; top 10: {share:.0%}"
        )


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    data = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    trending(data)
    apps(data)


if __name__ == "__main__":
    main()
