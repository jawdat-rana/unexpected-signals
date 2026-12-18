"""Turn the raw KNMI and NLOG data into the Groningen replay's data.

Reads the output of fetch_raw.py (the raw-groningen branch) and writes:

    replays/groningen-quakes/data/weeks.csv     one row per week since 2003:
                                                gas produced from the Groningen
                                                field that month (million m3 per
                                                day), and quake counts
    replays/groningen-quakes/charts/meta.js     production clusters (position and
                                                monthly gas), quakes (time, place,
                                                magnitude), the field outline and
                                                the moments the replay can jump to
    replays/groningen-quakes/charts/land.js     land and the German border around
                                                the field (Natural Earth 1:10m,
                                                public domain)
    analysis/groningen-quakes/summary.md        the numbers the text quotes

Rules:
- A quake counts when KNMI types it "induced or triggered event" and its
  epicentre lies inside the Groningen field outline as NLOG draws it, or
  within 1.5 km of it.
- Counts and the map use magnitude 1.5 and up. KNMI's network has detected
  every Groningen quake that size since the 1990s; smaller ones were missed
  before the network grew in 2014-2017, so counting them would invent a rise.
- A production cluster is the location in each well's name (the wells of
  "SAPPEMEER-01" to "-09" form the Sappemeer cluster). Its position is the mean
  surface position of its wells in NLOG's well layer.
- NLOG reports gas in thousands of normal cubic metres (0 degrees C). Kept as
  is: no conversion to Groningen-equivalent or standard cubic metres.

    git fetch origin raw-groningen && git worktree add /tmp/raw-groningen FETCH_HEAD
    python analysis/groningen-quakes/prepare.py /tmp/raw-groningen
"""

from __future__ import annotations

import calendar
import collections
import csv
import datetime as dt
import glob
import json
import math
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "replays" / "groningen-quakes"
SUMMARY = Path(__file__).with_name("summary.md")
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MIN_MAG = 1.5
# Epicentres are uncertain by about a kilometre, and KNMI's own Groningen counts
# include quakes just outside NLOG's outline (Usquert, on the northern edge).
# 1.5 km matches KNMI's yearly counts for 2024 and 2025 and keeps the separate
# Warffum field (2.3 km away) out.
EDGE_KM = 1.5
START = dt.date(2003, 1, 6)  # first Monday of 2003; NLOG monthly data starts Jan 2003
BOX = (5.8, 52.8, 7.7, 53.75)  # lon/lat box for the map, wider than any view
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"

# Places to label on the map: (name, lon, lat). Coordinates of village centres.
PLACES = [
    ("Groningen", 6.567, 53.219),
    ("Loppersum", 6.748, 53.333),
    ("Delfzijl", 6.920, 53.330),
    ("Appingedam", 6.858, 53.321),
    ("Slochteren", 6.805, 53.220),
    ("Hoogezand", 6.763, 53.162),
    ("Winschoten", 7.035, 53.144),
]

# Moments the replay can jump to. Checked against the data below.
MOMENTS = [
    ("Huizinge quake", "2012-08-16", "The biggest quake: magnitude 3.6 under Huizinge"),
    ("Peak gas", "2013-01-01", "2013: 54 billion m³, the most in decades"),
    ("First cap", "2014-01-17", "Five clusters around Loppersum are shut down"),
    ("Zeerijp", "2018-01-08", "Magnitude 3.4 at Zeerijp; the government decides to stop"),
    ("Last gas", "2023-10-01", "The field goes on standby"),
    ("Zeerijp again", "2025-11-14", "Magnitude 3.4 at Zeerijp, two years after the gas stopped"),
]


def week_of(d: dt.date) -> int:
    return (d - START).days // 7


def point_in_ring(x: float, y: float, ring: list[list[float]]) -> bool:
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][:2]
        xj, yj = ring[j][:2]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def in_polygon(x: float, y: float, rings: list) -> bool:
    return point_in_ring(x, y, rings[0]) and not any(point_in_ring(x, y, r) for r in rings[1:])


def km_to_edge(x: float, y: float, rings: list) -> float:
    """Distance in km from a lon/lat point to the nearest edge of the outline."""
    kx, ky = 111.32 * math.cos(math.radians(y)), 110.57
    best = float("inf")
    for ring in rings:
        for a, b in zip(ring, ring[1:], strict=False):
            ax, ay = (a[0] - x) * kx, (a[1] - y) * ky
            dx, dy = (b[0] - a[0]) * kx, (b[1] - a[1]) * ky
            t = max(0.0, min(1.0, -(ax * dx + ay * dy) / ((dx * dx + dy * dy) or 1e-12)))
            best = min(best, math.hypot(ax + t * dx, ay + t * dy))
    return best


def in_field(x: float, y: float, rings: list) -> bool:
    return in_polygon(x, y, rings) or km_to_edge(x, y, rings) <= EDGE_KM


def simplify(points: list, tol: float) -> list:
    """Douglas-Peucker on lon/lat pairs."""
    if len(points) < 3:
        return points
    (x1, y1), (x2, y2) = points[0][:2], points[-1][:2]
    dx, dy = x2 - x1, y2 - y1
    norm = (dx * dx + dy * dy) ** 0.5 or 1e-12
    far, idx = 0.0, 0
    for i in range(1, len(points) - 1):
        px, py = points[i][:2]
        d = abs(dy * px - dx * py + x2 * y1 - y2 * x1) / norm
        if d > far:
            far, idx = d, i
    if far <= tol:
        return [points[0], points[-1]]
    return simplify(points[: idx + 1], tol)[:-1] + simplify(points[idx:], tol)


def simplify_ring(ring: list, tol: float) -> list:
    """Douglas-Peucker on a ring: split it in two halves so the ends differ."""
    ring = [tuple(p[:2]) for p in ring]
    if len(ring) < 8:
        return ring
    h = len(ring) // 2
    return simplify(ring[: h + 1], tol)[:-1] + simplify(ring[h:], tol)


def clip_ring(ring: list, box: tuple) -> list:
    """Sutherland-Hodgman clip of one ring to a lon/lat box."""
    x0, y0, x1, y1 = box

    def at_x(x: float):
        return lambda a, b: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))

    def at_y(y: float):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)

    edges = [
        (lambda p: p[0] >= x0, at_x(x0)),
        (lambda p: p[0] <= x1, at_x(x1)),
        (lambda p: p[1] >= y0, at_y(y0)),
        (lambda p: p[1] <= y1, at_y(y1)),
    ]
    out = [tuple(p[:2]) for p in ring]
    for inside, cross in edges:
        if not out:
            break
        src, out = out, []
        prev = src[-1]
        for cur in src:
            if inside(cur):
                if not inside(prev):
                    out.append(cross(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cross(prev, cur))
            prev = cur
    return out


def rnd(ring: list, nd: int = 3) -> list:
    out = []
    for p in ring:
        q = [round(p[0], nd), round(p[1], nd)]
        if not out or q != out[-1]:
            out.append(q)
    return out


def orient(rings: list) -> list:
    """D3's winding: exterior ring clockwise, holes counter-clockwise (lon/lat plane)."""

    def area(r: list) -> float:
        return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1], strict=True))

    out = []
    for j, r in enumerate(rings):
        clockwise = area(r) < 0
        out.append(r if clockwise == (j == 0) else r[::-1])
    return out


def download(name: str, cache: Path) -> dict:
    path = cache / name
    if not path.exists():
        with urllib.request.urlopen(NE + name, timeout=120) as r:
            path.write_bytes(r.read())
    return json.loads(path.read_text())


def land_module(cache: Path) -> str:
    feats = []
    for ft in download("ne_10m_land.geojson", cache)["features"]:
        g = ft["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            rings = [rnd(simplify_ring(clip_ring(r, BOX), 0.002)) for r in poly]
            rings = orient([r + [r[0]] for r in rings if len(r) >= 3])
            if rings:
                feats.append(
                    {
                        "type": "Feature",
                        "properties": {"kind": "land"},
                        "geometry": {"type": "Polygon", "coordinates": rings},
                    }
                )
    for ft in download("ne_10m_admin_0_boundary_lines_land.geojson", cache)["features"]:
        names = {ft["properties"].get("ADM0_LEFT"), ft["properties"].get("ADM0_RIGHT")}
        if not {"Netherlands", "Germany"} <= names:
            continue
        g = ft["geometry"]
        lines = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
        for line in lines:
            kept = [p for p in line if BOX[0] <= p[0] <= BOX[2] and BOX[1] <= p[1] <= BOX[3]]
            if len(kept) > 1:
                feats.append(
                    {
                        "type": "Feature",
                        "properties": {"kind": "border"},
                        "geometry": {"type": "LineString", "coordinates": rnd(kept)},
                    }
                )
    return (
        "// Land and the Dutch-German border around the Groningen gas field, clipped\n"
        "// from Natural Earth 1:10m (public domain, naturalearthdata.com).\n"
        "// Made by analysis/groningen-quakes/prepare.py.\n"
        "export default "
        + json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":"))
        + ";\n"
    )


def parse_quakes(raw: Path, field: list) -> tuple[list, list]:
    """All induced events inside the field (any magnitude), and those M>=1.5."""
    events = []
    with open(raw / "quakes.txt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or not line.strip():
                continue
            p = line.rstrip("\n").split("|")
            if p[13] != "induced or triggered event" or not p[10]:
                continue
            lat, lon, mag = float(p[2]), float(p[3]), float(p[10])
            if not in_field(lon, lat, field):
                continue
            t = dt.datetime.fromisoformat(p[1][:19])
            events.append(
                {"id": p[0], "t": t, "lat": lat, "lon": lon, "mag": round(mag, 1), "place": p[12]}
            )
    events.sort(key=lambda e: e["t"])
    return events, [e for e in events if e["mag"] >= MIN_MAG]


def main() -> None:
    raw = Path(sys.argv[1])
    cache = Path("/tmp/ne-cache")
    cache.mkdir(exist_ok=True)

    fields = json.loads((raw / "wfs" / "fields.json").read_text())["features"]
    gro = next(f for f in fields if f["properties"]["FIELD_CODE"] == "GRO")
    field = gro["geometry"]["coordinates"]
    outline = [rnd(simplify_ring(r, 0.001)) for r in field]
    outline = orient([r for r in outline if len(r) > 3])

    # --- Production per well and month, Groningen field only -----------------
    prod: dict[str, dict[str, float]] = collections.defaultdict(
        lambda: collections.defaultdict(float)
    )
    reported = ""  # latest month NLOG has published for any onshore field
    for f in sorted(glob.glob(str(raw / "production" / "*.json"))):
        for r in json.loads(Path(f).read_text()):
            for m, key in enumerate(MONTHS, 1):
                if r.get(key):
                    reported = max(reported, f"{int(r['year']):04d}-{m:02d}")
            if str(r.get("fieldNm", "")).strip().upper() != "GRONINGEN":
                continue
            for m, key in enumerate(MONTHS, 1):
                v = r.get(key) or 0
                if v:
                    prod[r["wellNm"].strip()][f"{int(r['year']):04d}-{m:02d}"] += float(v)

    wells = json.loads((raw / "wfs" / "wells.json").read_text())["features"]
    pos: dict[str, list] = collections.defaultdict(list)
    for w in wells:
        p = w["properties"]
        for name in {p.get("WELL_NAME"), p.get("BOREHOLE_NAME")}:
            if name and p.get("BOREHOLE_OR_SIDETRACK_CODE") == "BRH":
                pos[name.strip()].append(w["geometry"]["coordinates"])

    clusters: dict[str, dict] = {}
    missing = []
    for well, months in prod.items():
        name = re.sub(r"-\d+\w*$", "", well).title().replace("'T ", "'t ")
        c = clusters.setdefault(
            name, {"name": name, "wells": [], "pts": [], "gas": collections.defaultdict(float)}
        )
        c["wells"].append(well)
        if pos.get(well):
            c["pts"].append(pos[well][0])
        else:
            missing.append(well)
        for k, v in months.items():
            c["gas"][k] += v

    # The field reports nothing after its last gas: those months are zero, up to
    # the latest month NLOG has published for any field.
    month_keys = sorted({k for c in clusters.values() for k in c["gas"]})
    first, last = month_keys[0], max(month_keys[-1], reported)
    y, m = map(int, first.split("-"))
    all_months = []
    while f"{y:04d}-{m:02d}" <= last:
        all_months.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    days = {k: calendar.monthrange(*map(int, k.split("-")))[1] for k in all_months}
    total = {k: sum(c["gas"].get(k, 0) for c in clusters.values()) for k in all_months}

    cl_out = []
    for c in sorted(clusters.values(), key=lambda c: c["name"]):
        lon = sum(p[0] for p in c["pts"]) / len(c["pts"])
        lat = sum(p[1] for p in c["pts"]) / len(c["pts"])
        # million m3 per day, per month
        series = [round(c["gas"].get(k, 0) / 1000 / days[k], 2) for k in all_months]
        cl_out.append(
            {
                "name": c["name"],
                "lon": round(lon, 4),
                "lat": round(lat, 4),
                "wells": len(c["wells"]),
                "gas": series,
                "inside": in_polygon(lon, lat, field),
            }
        )

    # --- Quakes -----------------------------------------------------------------
    allq, quakes = parse_quakes(raw, field)
    today = dt.date.today()
    n_weeks = week_of(today) + 1

    # --- Weekly rows ---------------------------------------------------------------
    rows = []
    q_by_week = collections.Counter(
        week_of(e["t"].date()) for e in quakes if e["t"].date() >= START
    )
    for w in range(n_weeks):
        d = START + dt.timedelta(days=7 * w)
        mk = f"{d.year:04d}-{d.month:02d}"
        gas = round(total[mk] / 1000 / days[mk], 2) if mk in total else ""
        rows.append({"week": d.isoformat(), "gas": gas, "quakes": q_by_week.get(w, 0)})

    (OUT / "data").mkdir(parents=True, exist_ok=True)
    (OUT / "charts").mkdir(parents=True, exist_ok=True)
    with open(OUT / "data" / "weeks.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["week", "gas", "quakes"])
        wr.writeheader()
        wr.writerows(rows)

    q_out = [
        {
            "t": e["t"].strftime("%Y-%m-%dT%H:%M"),
            "lon": round(e["lon"], 3),
            "lat": round(e["lat"], 3),
            "m": e["mag"],
            "place": e["place"],
        }
        for e in quakes
    ]
    meta = {
        "start": START.isoformat(),
        "months": all_months,
        "clusters": cl_out,
        "quakes": q_out,
        "outline": outline,
        "places": [{"name": n, "lon": x, "lat": y} for n, x, y in PLACES],
        "moments": [{"label": a, "t": b, "note": c} for a, b, c in MOMENTS],
    }
    (OUT / "charts" / "meta.js").write_text(
        "// Groningen field: production clusters with monthly gas (million m3 per day,\n"
        "// from NLOG.NL), quakes of magnitude 1.5 and up inside the field (KNMI, CC BY\n"
        "// 4.0), the field outline (NLOG.NL) and jump-to moments.\n"
        "// Made by analysis/groningen-quakes/prepare.py.\n"
        + "".join(
            f"export const {k} = {json.dumps(v, separators=(',', ':'))};\n" for k, v in meta.items()
        )
    )
    (OUT / "charts" / "land.js").write_text(land_module(cache))

    # --- Summary ----------------------------------------------------------------------
    yearly_gas = collections.Counter()
    for k, v in total.items():
        yearly_gas[int(k[:4])] += v
    yearly_q = collections.Counter(e["t"].year for e in quakes)
    lines = [
        "# Groningen quakes replay: numbers",
        "",
        f"Built {today}. Quakes: induced, inside the NLOG field outline "
        f"or within {EDGE_KM} km, M>={MIN_MAG}.",
        f"Gas: NLOG monthly production, wells in field GRONINGEN, {first} to {last}.",
        "",
        f"- Clusters: {len(cl_out)}, wells with production: {len(prod)}, "
        f"wells without a position: {len(missing)} {missing[:5]}",
        f"- Clusters outside the outline: {[c['name'] for c in cl_out if not c['inside']]}",
        f"- Induced events inside field, any magnitude: {len(allq)}; M>={MIN_MAG}: {len(quakes)}",
        f"- First M>={MIN_MAG}: {quakes[0]['t']} {quakes[0]['place']} M{quakes[0]['mag']}",
        f"- M>={MIN_MAG} before 2003: {sum(1 for e in quakes if e['t'].year < 2003)}",
        "",
        "Biggest quakes:",
        "",
    ]
    for e in sorted(quakes, key=lambda e: -e["mag"])[:12]:
        lines.append(f"- {e['t']:%Y-%m-%d %H:%M} M{e['mag']} {e['place']}")
    lines += ["", "| year | gas (bn Nm3) | quakes M>=1.5 | M>=2.5 |", "|---|---|---|---|"]
    for yr in range(1986, today.year + 1):
        big = sum(1 for e in quakes if e["t"].year == yr and e["mag"] >= 2.5)
        g = f"{yearly_gas[yr] / 1e6:.1f}" if yr in yearly_gas else ""
        lines.append(f"| {yr} | {g} | {yearly_q.get(yr, 0)} | {big} |")
    peak = max(all_months, key=lambda k: total[k] / days[k])
    lines += [
        "",
        f"- Peak month: {peak}, {total[peak] / 1000 / days[peak]:.0f} million Nm3/day",
        f"- Last month with gas: {max(k for k in all_months if total[k] > 0)}",
        f"- Last month reported: {last}",
    ]
    SUMMARY.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
