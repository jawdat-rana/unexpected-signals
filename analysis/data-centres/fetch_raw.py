"""Download the raw sources for the data-centre story.

- RVO: the published EED energy reports of Dutch data centres (>= 500 kW IT),
  one Excel file per publication. We take every .xlsx linked from the RVO page,
  plus older copies the Wayback Machine kept, so we can see who stopped or
  started reporting.
- CBS: electricity delivered to data centres, 2017 onwards (Excel and CSV).
- datacenterbombs.org (Data for Good / Investigate Europe, CC BY-NC 4.0): the
  pages and any data files the map loads, to see if site locations are public.

Standard library only. Runs in GitHub Actions and writes into OUT_DIR:

    rvo/<file>.xlsx, rvo/page.html
    rvo/wayback/<timestamp>_<file>.xlsx
    cbs/<file>
    dcb/<file>
    manifest.csv      source,url,file,status,bytes

    python analysis/data-centres/fetch_raw.py OUT_DIR
"""

from __future__ import annotations

import csv
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HEADERS = {
    "User-Agent": "Mozilla/5.0 (unexpected-signals; github.com/jawdat-rana/unexpected-signals)",
    "Accept-Language": "nl,en;q=0.8",
}
RVO_PAGE = "https://www.rvo.nl/onderwerpen/energiebesparingsplicht/eed-auditplicht/rapportageplicht-datacentra"
RVO_KNOWN = [
    "https://www.rvo.nl/sites/default/files/2026-11/Rapportages%20energie-effici%C3%ABntie%20datacentra.xlsx",
]
CBS_PAGES = [
    "https://www.cbs.nl/nl-nl/maatwerk/2025/51/elektriciteit-geleverd-aan-datacenters-2017-2024",
    "https://www.cbs.nl/nl-nl/nieuws/2026/47/datacenters-verbruiken-5-0-procent-van-de-elektriciteit",
    "https://www.cbs.nl/en-gb/news/2026/47/data-centres-consume-5-percent-of-the-netherlands-electricity",
]
DCB_PAGES = [
    "https://datacenterbombs.org/",
    "https://datacenterbombs.org/methodology/",
    "https://datacenterbombs.org/terms/",
]

rows: list[list] = []


def get(url: str, tries: int = 3, timeout: int = 90) -> bytes | None:
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            print(f"  {url}: HTTP {exc.code}")
            if exc.code in (403, 404, 410):
                return None
        except Exception as exc:  # noqa: BLE001
            print(f"  {url}: {exc} (try {attempt + 1})")
        time.sleep(3 * (attempt + 1))
    return None


def save(source: str, url: str, path: Path) -> bytes | None:
    body = get(url)
    if body is None:
        rows.append([source, url, "", "failed", 0])
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    rows.append([source, url, path.as_posix(), "ok", len(body)])
    print(f"  saved {path} ({len(body):,} bytes)")
    return body


def safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", urllib.parse.unquote(name))[:120]


def links(page: bytes, base: str, pattern: str) -> list[str]:
    text = page.decode("utf-8", "replace")
    found = []
    for href in re.findall(r"""(?:href|src)=["']([^"']+)["']""", text):
        href = html.unescape(href)
        if re.search(pattern, href, re.I):
            found.append(urllib.parse.urljoin(base, href))
    return sorted(set(found))


def rvo(out: Path) -> None:
    print("RVO")
    page = save("rvo", RVO_PAGE, out / "rvo" / "page.html")
    urls = set(RVO_KNOWN)
    if page:
        urls |= set(links(page, RVO_PAGE, r"\.xlsx?($|\?)"))
    for url in sorted(urls):
        save("rvo", url, out / "rvo" / safe(urllib.parse.urlparse(url).path.split("/", 4)[-1]))
    # Older publications: whatever the Wayback Machine captured under rvo.nl/sites/default/files.
    cdx = (
        "https://web.archive.org/cdx/search/cdx?url=rvo.nl/sites/default/files/*"
        "&output=json&fl=timestamp,original,statuscode,digest&filter=statuscode:200"
        "&filter=original:.*[Dd]atacentr.*&collapse=digest"
    )
    body = get(cdx, timeout=240)
    if not body:
        rows.append(["wayback", cdx, "", "failed", 0])
        return
    try:
        captures = json.loads(body)[1:]
    except ValueError:
        captures = []
    wanted = [
        c
        for c in captures
        if re.search(r"datacent|data-cent|datacentra", c[1], re.I)
        and re.search(r"\.xlsx?$", c[1], re.I)
    ]
    print(f"  wayback: {len(wanted)} data-centre spreadsheets captured")
    for ts, original, _status, _digest in wanted[:40]:
        url = f"https://web.archive.org/web/{ts}id_/{original}"
        save("wayback", url, out / "rvo" / "wayback" / f"{ts}_{safe(original.rsplit('/', 1)[-1])}")


def cbs(out: Path) -> None:
    print("CBS")
    for page_url in CBS_PAGES:
        page = save(
            "cbs", page_url, out / "cbs" / (safe(page_url.rstrip("/").rsplit("/", 1)[-1]) + ".html")
        )
        if not page:
            continue
        for url in links(page, page_url, r"\.(xlsx|csv)($|\?)|/-/media/.*(excel|csv)"):
            save("cbs", url, out / "cbs" / safe(urllib.parse.urlparse(url).path.rsplit("/", 1)[-1]))


def dcb(out: Path) -> None:
    print("datacenterbombs.org")
    seen: set[str] = set()
    for page_url in DCB_PAGES:
        page = save(
            "dcb",
            page_url,
            out
            / "dcb"
            / (safe(urllib.parse.urlparse(page_url).path.strip("/") or "index") + ".html"),
        )
        if not page:
            continue
        for url in links(page, page_url, r"\.(js|json|geojson|csv|pdf)($|\?)"):
            if url in seen or not url.startswith("https://datacenterbombs.org"):
                continue
            seen.add(url)
            body = save(
                "dcb",
                url,
                out / "dcb" / "assets" / safe(urllib.parse.urlparse(url).path.rsplit("/", 1)[-1]),
            )
            # A JS bundle may name the data endpoint the map loads.
            if body and url.endswith(".js"):
                for ref in sorted(
                    set(
                        re.findall(
                            rb"""["'](/[A-Za-z0-9_./-]*(?:api|data)[A-Za-z0-9_./?=&-]*)["']""", body
                        )
                    )
                )[:30]:
                    ref_url = urllib.parse.urljoin(page_url, ref.decode())
                    if ref_url not in seen:
                        seen.add(ref_url)
                        rows.append(["dcb-ref", ref_url, "", "seen-in-js", 0])


def municipalities(out: Path) -> None:
    """RVO gives each site's municipality code (lauCode, e.g. GM0394), not an
    address, so we place sites at the municipality's centre (PDOK Locatieserver)."""
    print("PDOK municipalities")
    base = (
        "https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?q=type:gemeente&fq=type:gemeente"
        "&rows=100&fl=gemeentecode,gemeentenaam,provincienaam,centroide_ll&start="
    )
    docs: list[dict] = []
    for start in range(0, 500, 100):  # the Locatieserver returns at most 100 rows a call
        body = get(base + str(start))
        if not body:
            rows.append(["pdok", base + str(start), "", "failed", 0])
            break
        page = json.loads(body)["response"]["docs"]
        docs += page
        if len(page) < 100:
            break
    if not docs:
        return
    (out / "pdok").mkdir(parents=True, exist_ok=True)
    with (out / "pdok" / "gemeenten.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["code", "name", "province", "longitude", "latitude"])
        for d in sorted(docs, key=lambda d: d.get("gemeentecode", "")):
            lon, lat = re.findall(r"[-\d.]+", d.get("centroide_ll", ""))[:2]
            writer.writerow(
                [f"GM{d['gemeentecode']}", d["gemeentenaam"], d.get("provincienaam", ""), lon, lat]
            )
    rows.append(["pdok", base, "pdok/gemeenten.csv", "ok", len(docs)])
    print(f"  {len(docs)} municipalities")


def main(out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    for step in (rvo, cbs, municipalities, dcb):
        try:
            step(out)
        except Exception as exc:  # noqa: BLE001
            print(f"{step.__name__} failed: {exc}")
            rows.append([step.__name__, "", "", f"error: {exc}", 0])
    with (out / "manifest.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["source", "url", "file", "status", "bytes"])
        for row in rows:
            writer.writerow(
                [row[0], row[1], row[2].replace(out.as_posix() + "/", ""), row[3], row[4]]
            )
    ok = sum(1 for r in rows if r[3] == "ok")
    print(f"{ok} files saved")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "raw")))
