Last week Investigate Europe and Data for Good published a map of almost 3,000 European data centres, built by hand because the EU keeps its own register secret. In the Netherlands part of that register is public: since 2024, every data centre with at least 500 kW of IT equipment has to report its electricity, water and waste heat to RVO, the government's enterprise agency, and RVO publishes what isn't marked confidential. I wanted to know how much of the Dutch data-centre power bill that actually makes visible.

{{ signal value="58%" label="Of the electricity Dutch data centres used in 2025, 58% can't be traced to any site in the published reports." }}

## What the data shows

The total is not in doubt. CBS counts the electricity delivered to data centres through the grid: 5,663 GWh in 2025, or 5.0% of all Dutch electricity use. In 2017 it was 1.5%. About 50 large sites use nine-tenths of it.

{{ chart src="charts/trend.js" data="data/cbs_trend.csv" title="Data centres went from 1.5% to 5% of Dutch electricity in eight years" subtitle="Electricity delivered to data centres through the public grid, as a share of national use. *2025 is provisional." source="CBS (CC BY 4.0)" note="Hover a bar for the GWh." }}

RVO's latest file lists 106 data centres, with their 2025 figures. Only 47 of them published how much electricity they used. Those 47 add up to 2,380 GWh: 42% of the CBS total. The rest, about 3,280 GWh, has no site name attached: more than all 47 published sites together.

{{ chart src="charts/visible.js" data="data/visible.csv" title="Most data-centre electricity can't be traced to a site" subtitle="Electricity used by Dutch data centres in 2025, split by what the published RVO reports account for." source="CBS; RVO, Rapportages energie-efficiëntie datacentra 2026" note="CBS counts grid deliveries to about 200 sites; RVO's file covers 106. See the limits below." }}

## The unexpected part

The most transparent site is also the biggest. Microsoft's campus in Middenmeer, in the polder north of Amsterdam, published every figure RVO asks for: 1,345 GWh across its two buildings, 24% of all Dutch data-centre electricity on its own. Leave Microsoft out and the published reports cover less than a fifth of the total.

Openness depends far more on the operator than on the size of the site. Digital Realty, which owns the Interxion buildings around Amsterdam and Schiphol, published electricity use for all 11 of its sites. Equinix, the other giant of Amsterdam's colocation market, published it for none of its 11. Neither did NorthC (10 sites), EdgeConneX (6) or QTS (3, two of them in Eemshaven).

{{ chart src="charts/operators.js" data="data/operators.csv" title="Some operators publish everything, some nothing" subtitle="Operators with two or more data centres in RVO's 2025 reports. One square per site." source="RVO, Rapportages energie-efficiëntie datacentra 2026" note="Some operators appear under several company names; I grouped them (Interxion with Digital Realty, the government's ICT shared-service centres together)." }}

It isn't only American companies. Among the 32 sites that published none of the eight key figures are a Belastingdienst data centre in Apeldoorn (registered under the government's property agency), two Radboud University sites, ING's data centre in Rotterdam and Swift's site in Zoeterwoude.

And then there is Eemshaven. Google has said publicly that it runs a large data centre there, but no company called Google appears in RVO's file. What does appear is Green Box Computing BV, at Oostpolder 4 in Eemshaven. The Chamber of Commerce register describes its business as "the operation of a data centre and related services", with €2.3 billion of paid-up capital and no employees on paper. It reports 173,000 m² of floor space and 2 million m³ of water a year, more than 60 times what Microsoft's Middenmeer campus reported, and leaves its electricity use blank. The register lists two directors and no owner, so it can't tell us whether this is Google's data centre. ⟨Owner: check the 2025 annual accounts, filed 30 October 2026.⟩

## Look up a data centre

Every site in RVO's file, with what it published and what it didn't. Click or tap a dot, or pick a site from the list.

{{ chart src="charts/explorer.js" data="data/sites.csv" title="Every data centre in the published reports" subtitle="Data centres in RVO's 2026 publication (figures for 2025), placed at the centre of their municipality." source="RVO; CBS; PDOK (CC0); Natural Earth" note="Sites cluster around their municipality's centre: RVO gives a municipality, not an address." size="wide" }}

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Blank isn't always secret | RVO lets operators mark any figure as confidential, and doesn't publish it. A blank can also mean the question wasn't answered. The file doesn't say which. |
| Two different counts | CBS counts grid deliveries to about 200 data centres, including small ones that don't have to report to RVO. Sites under 10 GWh a year used 374 GWh in 2025, so small sites can explain only a small part of the gap. |
| Not every site reported | NRC counted about 160 Dutch data centres that should report; RVO's file has 106. A data centre missing from the file is missing from the map. |
| Self-reported | The figures are the operators' own. I didn't check them, and a few look odd: Green Box Computing's water figure is far above any other site. |
| Renewable is on paper | "Renewable electricity" is mostly guarantees of origin and purchase contracts, not power made on site. |
| One year | This is the first publication I could find as a full file, so it can't show who started or stopped publishing. |

## How I did it

RVO publishes the reports as one Excel file, one row per data centre, with figures in kWh, kW and m³. I took the eight figures a reader is most likely to look for (installed IT power, electricity, IT electricity, renewable electricity, water, waste heat reused, floor area and computer-room floor area) and counted which ones each site filled in. I compared the published electricity with CBS's total for the same year. Each site's municipality code is matched to the municipality's centre from the PDOK Locatieserver.

The downloads and the analysis are in [`analysis/data-centres`](https://github.com/jawdat-rana/unexpected-signals/tree/main/analysis/data-centres). The same folder holds a weekly snapshot of Netbeheer Nederland's grid capacity map, which only ever shows the present; that history will feed a later story on where data centres meet a full grid. The data behind each chart is linked below it.
