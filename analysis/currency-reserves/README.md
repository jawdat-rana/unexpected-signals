# Currency reserves: what actually backs a currency

Exploratory analysis (December 2026) for an Unexpected Signals story on
reserve adequacy. Status: findings only, no story drafted yet.

## Data

| Source | What | How we get it |
|---|---|---|
| IMF, [Assessing Reserve Adequacy (ARA) data](https://www.imf.org/external/datamapper/aradata.xlsx), updated 28 Oct 2026, October 2026 WEO vintage | 76 emerging markets, 1990–2025 actuals plus WEO projections: reserves (incl. gold), ARA metric, imports, exports, short-term debt, broad money | `fetch_raw.py` (GitHub Actions, `raw-reserves` branch) |
| IMF, International Reserves and Foreign Currency Liquidity (IRFCL), SDMX API | Monthly official reserves, gold value, gold volume (fine troy oz), ~90 reporters, to Nov 2026 | same |
| World Bank WDI | Reserves incl./excl. gold, months of imports, short-term debt | same |
| World Bank Pink Sheet, IMF PCPS | Monthly gold price (cross-check) | same |

imf.org and worldbank.org can't be reached from the analysis container, so
all downloads run in Actions: `gh workflow run fetch -f name=reserves`.

## Scripts

- `tidy_ara.py RAW out/ara_tidy.csv` — the IMF workbook as one long CSV.
- `measures.py out/ara_tidy.csv out/measures_2025.csv` — the four yardsticks side by side, with rank gaps.
- `prepare.py RAW` — chart data for stories/gold-did-the-saving (run tidy_ara.py first).
- `gold_effect.py RAW out/gold_effect_2025.csv [START END]` — splits each country's reserve change into
  gold price effect, gold bought/sold, and everything else.

## Checks of the claims we started from

| Claim | Verdict | Source |
|---|---|---|
| Jordan usable reserves $20.3bn (2024) → $25.4bn (2025), 8.6 months, 132% ARA | Confirmed. 8.6 is months of *prospective* imports | IMF Jordan 5th EFF review, 2026 (CR 1JOREA2026001) |
| 80% of Jordan's increase was gold valuation | Confirmed by IMF; our IRFCL split gives 87% of the (slightly different) total-reserves increase: $3.97bn of $4.54bn | same; `gold_effect_2025.csv` |
| "October 2026 ARA dataset, 78 countries, 2000–2026" | Partly wrong: file says 78 countries but contains 76; covers 1990–2025 with 2026+ as WEO projections; ~60 have an ARA ratio for 2025 | aradata.xlsx Instructions sheet |
| Gulf states in the ARA dataset | Only the UAE, and it has no ARA ratio. Saudi, Qatar, Kuwait, Oman, Bahrain are absent | aradata.xlsx |
| Oman's adequacy improves with OIA assets | Confirmed: 68% of ARA (CBO only) → 106% with OIA liquid foreign assets, end-2024 | IMF Oman 2025 Article IV (CR 1OMNEA2026001) |

## Findings so far

**Gold (angle 1), now the story `gold-did-the-saving`.** Across 86 IRFCL
reporters (euro-area aggregate dropped; Bosnia, Finland, Rwanda and Slovenia
left out because they report a gold value without a volume), official reserves
rose $2.03tn in 2025. $1.20tn (59%) was the higher price of gold already held;
net gold purchases were $45bn (2%). For the 53 emerging
markets also in the ARA set: 54%. In five countries reserves rose *only*
because of the gold price; without it they would have fallen: Turkey (+$28.8bn,
gold price +$41.8bn), Egypt, the Philippines, Indonesia, Angola. Caveat: the
"other" bucket also contains currency valuation (euro and yen assets rose in
dollar terms), so "other" is not the same as new money coming in.

Some reserve holders book gold at historic prices, so the boom is invisible:
Saudi Arabia (323 t at $41.68/oz, about $0.43bn), the US ($42.22/oz), Korea.

**Yardsticks disagree (angle 2).** Same months of import cover, very different
IMF adequacy, 2025: Guatemala and Mauritius both 10.3 months, 215% vs 32% of
ARA. Argentina and Belarus both 3.2 months, 34% vs 133%. China: 13.6 months but
61% of the default metric (about 100% on the IMF's capital-control-adjusted
metric, which is the one the IMF itself uses for China).

**Which pocket (angle 3).** Central-bank reserves vs the IMF's ARA metric
(latest IMF report for each): Saudi Arabia 176% (2025), Jordan 132% (2025),
Kuwait 104% (2025), Oman 68% (2024), Qatar 59% (2023). Including sovereign
funds: Oman 106% (IMF, OIA liquid assets); Qatar about 600% (IMF staff estimate,
QIA does not publish its balance sheet); Kuwait KIA about 640% of GDP (IMF staff
estimate; publishing it would need a constitutional change). Only Oman has an
IMF-calculated "with fund" ARA figure from published data.
