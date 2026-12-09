# Data centres

Data for [The 5% we can't see](../../stories/hidden-meters/) and a later story on
data centres and grid congestion.

1. `fetch_raw.py` downloads RVO's published EED reports of Dutch data centres,
   CBS's data-centre electricity tables, municipality centres from the PDOK
   Locatieserver, and the Investigate Europe / Data for Good methodology. The
   `fetch` workflow (`name=datacentres`) commits them to the `raw-datacentres` branch.
2. `prepare.py RAW_DIR` reads a checkout of `raw-datacentres` and writes the story CSVs
   (needs `openpyxl`).
3. `snapshot_grid.py` saves Netbeheer Nederland's grid capacity map
   (capaciteitskaart: congestion per postcode and per supply area, waiting lists in MW).
   The map only shows "now", so `.github/workflows/grid-snapshot.yml` runs the
   `grid-capacity` fetch every Wednesday and the `raw-grid-capacity` branch keeps a
   dated copy of each file whenever it changes.

```bash
git clone -b raw-datacentres --depth 1 https://github.com/jawdat-rana/unexpected-signals.git /tmp/raw-dc
pip install openpyxl
python analysis/data-centres/prepare.py /tmp/raw-dc
```

Licences: CBS CC BY 4.0; PDOK CC0; RVO publishes the reports as public government
information without a stated licence; Data for Good's database is CC BY-NC 4.0;
the capacity map states no licence (cite "Netbeheer Nederland, capaciteitskaart").
