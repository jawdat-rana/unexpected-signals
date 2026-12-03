# Dutch Algorithm Register as an ArchiMate model

The Dutch government publishes descriptions of the algorithms it uses in the
[Algoritmeregister](https://algoritmes.overheid.nl). This folder turns that register into
an enterprise architecture model, so it can be explored in an EA tool (or in Excel).

Source: Algoritmeregister, Ministerie van Binnenlandse Zaken en Koninkrijksrelaties. The
site says its content may be reused; please credit the register.

## Files

| File | What it is |
|---|---|
| `fetch.sh`, `fetch.toml` | Downloads the register. The `fetch` workflow runs it and keeps the raw files on the `raw-algorithm-register` branch. |
| `build_model.py` | Builds the model: `python build_model.py RAW_DIR OUT_DIR` |
| `vendors.csv` | How the free-text "provider" field is matched to vendor names. Edit it to add vendors. |
| `output/algorithm-register.xml` | ArchiMate 3.1 Open Exchange Format. Imports into most EA tools. Validated against the Open Group XSD. |
| `output/archi-csv/` | The same model in Archi's CSV import format (`elements.csv`, `relations.csv`, `properties.csv`). Opens in Excel too. |
| `output/algorithms.csv` | One row per algorithm with English column names and derived flags. For people without an EA tool. |
| `output/summary.md` | The counts behind the headline numbers. |
| `simple_export.py`, `output/by-type/` | The model split into one file per object type and relation, for tools that import type by type (objects first, then relations). Text fields stay under 900 characters. |
| `story_export.py`, `capabilities.csv`, `data_sources.csv` | Adds capabilities (our keyword classification of each algorithm) and the key registers each algorithm names as a source (BRP, BAG, KvK, ...), as files 5 to 8 in `output/by-type/`. Edit the CSVs to change the classification. |
| `answer-key.md` | Five questions to ask a tool loaded with this model, with the answers to check it against. |

## How the register maps to ArchiMate

| Register | ArchiMate | Relation |
|---|---|---|
| Organisation | Business actor | |
| Ministry an organisation falls under | Business actor | Aggregation, ministry to organisation ("falls under") |
| Algorithm | Application component | Serving, algorithm to organisation ("used by") |
| Vendor (from the provider text) | Business actor | Association, vendor to algorithm ("supplies") |
| Law named as lawful basis | Constraint | Association, algorithm to law ("based on") |
| Impact assessment type (DPIA, IAMA, DEDA, ...) | Assessment | Association, algorithm to assessment ("assessed with") |
| Policy area | Grouping | Aggregation, area to algorithm |

Status, risk category, sourcing, dates and the published provider text are properties on
each algorithm. Laws are merged by their wetten.overheid.nl ID (BWBR) where one is given.

## Caveats

- **"No impact assessment listed" is not "no impact assessment done".** It means both
  impact assessment fields are empty in the register. Most of these entries were last
  updated before the field was extended in May 2026.
- Assessment types come from the structured field only. Free text is counted as "listed",
  but not typed, because it sometimes says an assessment was *not* done.
- Vendors are matched by name in free text, so the counts are a lower bound. Check
  `provider_as_published` in `algorithms.csv` for anything unmatched.
- The register only covers what organisations chose or were required to publish. It is
  not a complete list of government algorithms.

## Questions worth asking the model

1. Which organisations run the most high-risk or impactful algorithms without an impact
   assessment listed?
2. Which vendors are behind algorithms at the most organisations, and how many of those
   algorithms are high-risk or impactful?
3. If one vendor's product failed or was found to be biased, which organisations and
   policy areas would be affected?
4. Which laws are most often given as the lawful basis, and which high-risk algorithms
   give none?
