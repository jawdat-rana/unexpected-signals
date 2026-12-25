"""Download the Dubai Police traffic-incident CSV from Dubai Pulse (run from GitHub Actions).

Writes the file plus manifest.csv (name, url, status, bytes) so a blocked or
changed source is visible instead of silent.
"""
import csv, sys, urllib.request, pathlib

SOURCES = {
    "uae_dubai_pulse_incidents.csv": "https://www.dubaipulse.gov.ae/dataset/c9263194-5ee3-4340-b7c0-3269b26acb43/resource/c3ece154-3071-4116-8650-e769d8416d88/download/traffic_incidents.csv",
}


def main(out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, url in SOURCES.items():
        status, size = "", 0
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "unexpected-signals-research"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
                status = r.status
            (out / name).write_bytes(data)
            size = len(data)
        except Exception as e:
            status = f"error: {e}"
        rows.append([name, url, status, size])
    with open(out / "manifest.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "url", "status", "bytes"])
        w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1])
