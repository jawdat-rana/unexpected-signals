# New Year's night, hour by hour

Data for the replay [New Year's night on both sides of the border](../../replays/new-years-air/).

1. `make_stations.py RAW_FIREWORKS_DIR` picks the stations: every Dutch station
   that measured PM10 or PM2.5 around New Year 2025/26 and every German station
   inside the map (from the `raw-fireworks` branch of the fireworks story).
   Writes `stations.csv`. Run once; the list is committed.
2. `fetch_raw.py OUT_DIR` asks the Luchtmeetnet API, the Umweltbundesamt API and
   KNMI for noon to noon around New Year, for every season from 2025/26. The
   `fetch` workflow (`name=new-years-air`) runs it and commits to the
   `raw-new-years-air` branch. To add the newest night, edit `seasons.txt`
   (any change re-runs the fetch) or `gh workflow run fetch -f name=new-years-air`.
3. `prepare.py RAW_DIR` writes the replay's `data/air.csv` and `charts/meta.js`
   and prints the numbers the text quotes.

```bash
git clone -b raw-new-years-air --depth 1 https://github.com/jawdat-rana/unexpected-signals.git /tmp/raw-nya
python analysis/new-years-air/prepare.py /tmp/raw-nya
```

Why the API and not RIVM's bulk files: RIVM's monthly file for January 2026 only
has the national network's ~25 PM2.5 stations; the API has all of them. Both
nights come from the same live feed, so they compare like for like.

Cite RIVM Luchtmeetnet, the Umweltbundesamt and KNMI (CC0).
