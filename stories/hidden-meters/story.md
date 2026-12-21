In early December Investigate Europe and Data for Good published a map of almost 3,000 European data centres, built by hand because the EU keeps its own register secret. In the Netherlands part of that information is public: since 2024, every data centre with at least 500 kW of IT equipment has to report its energy use, water and waste heat to RVO, the government's enterprise agency, and RVO publishes what isn't marked confidential. I wanted to see how much of that report is actually filled in, and by whom.

{{ signal value="57%" label="Microsoft's two buildings in Middenmeer account for 57% of all the energy use that Dutch data centres published for 2025." }}

## What the data shows

For context, the national picture. CBS counts the electricity delivered to data centres through the public grid: 5,663 GWh in 2025, or 5.0% of all Dutch electricity use. In 2017 it was 1.5%. About 50 large sites use nine-tenths of it.

{{ chart src="charts/trend.js" data="data/cbs_trend.csv" title="Data centres went from 1.5% to 5% of Dutch electricity in eight years" subtitle="Electricity delivered to data centres through the public grid, as a share of national use. *2025 is provisional." source="CBS (CC BY 4.0)" note="Hover a bar for the GWh." }}

RVO's latest file lists 106 data centres, with their 2025 figures. Ninety-five of them say they have at least 500 kW of IT equipment, the threshold for reporting; the other 11 say they are below it. Of the 95, only 47 published how much energy they used in 2025. The 11 smaller sites published none. Together the 47 report 2,380 GWh.

I don't set that number against CBS's 5,663 GWh. CBS counts electricity from the grid at about 200 sites; RVO's figure is the data centre's total energy, which the EU rules define as electricity plus fuels and other energy used for cooling, at 106 sites. They are different measures of different sets of sites, so the gap between them says nothing.

## The unexpected part

Within RVO's own file, the published energy is concentrated in very few hands. Microsoft's campus in Middenmeer, in the polder north of Amsterdam, published all eight key figures RVO asks for: 1,345 GWh across its two buildings, 57% of everything that was published. Digital Realty, which owns the Interxion buildings around Amsterdam and Schiphol, published an energy figure for all 11 of its sites: 573 GWh, another 24%. Those two companies account for 81% of the published energy use. The other 34 sites that published add up to 19%.

{{ chart src="charts/published.js" data="data/published.csv" title="Two companies account for 81% of the published energy use" subtitle="Energy use of Dutch data centres in 2025, as published in RVO's file." source="RVO, Rapportages energie-efficiëntie datacentra 2026" note="Total energy consumption as reported by the operators: electricity plus other energy used for cooling. 47 of 106 sites published a figure." }}

Openness depends far more on the operator than on the size of the site. Equinix, the other giant of Amsterdam's colocation market, published an energy figure for none of its 11 sites. Neither did NorthC (10 sites), EdgeConneX (6) or QTS (3, two of them in Eemshaven).

{{ chart src="charts/operators.js" data="data/operators.csv" title="Some operators publish everything, some nothing" subtitle="Operators with two or more data centres in RVO's 2025 reports. One square per site." source="RVO, Rapportages energie-efficiëntie datacentra 2026" note="Some operators appear under several company names; I grouped them (Interxion with Digital Realty, the government's ICT shared-service centres together)." }}

It isn't only American companies. Among the 32 sites that published none of the eight key figures are a Belastingdienst data centre in Apeldoorn (registered under the government's property agency), two Radboud University sites, ING's data centre in Rotterdam and Swift's site in Zoeterwoude.

And then there is Eemshaven. No company called Google appears in RVO's file, yet Google has said publicly that it runs a large data centre there. What does appear is Green Box Computing BV, at Oostpolder 4 in Eemshaven. Google Cloud's own list of subprocessors names Green Box Computing B.V., with the same Chamber of Commerce number (58465197) and the same address, as the company that runs its data centres for all Google Cloud Platform services. In a November 2026 ruling, the Amsterdam District Court describes it as an indirect subsidiary of Alphabet Inc. and Google LLC, which the parties did not dispute. The Chamber of Commerce register itself names no owner. It lists the activity as "the operation of a data centre and related services", €2.3 billion of paid-up capital and no employees on paper.

In RVO's file Green Box Computing has two sites, the one at Eemshaven and one in Oldambt that opened in 2025. Neither published an energy figure. The Eemshaven site reports 173,000 m² of floor space and 2 million m³ of water a year, more than 60 times the water Microsoft's larger Middenmeer building reported.

## Look up a data centre

Every site in RVO's file, with what it published and what it didn't. Click or tap a dot, or pick a site from the list.

{{ chart src="charts/explorer.js" data="data/sites.csv" title="Every data centre in the published reports" subtitle="Data centres in RVO's 2026 publication (figures for 2025), placed at the centre of their municipality." source="RVO; CBS; PDOK (CC0); Natural Earth" note="Sites cluster around their municipality's centre: RVO gives a municipality, not an address." size="wide" }}

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Blank isn't always secret | RVO lets operators mark any figure as confidential, and doesn't publish it. A blank can also mean the question wasn't answered. The file doesn't say which. |
| CBS and RVO don't match | CBS counts electricity delivered through the public grid to about 200 sites. RVO's "total energy" includes fuels and other energy used for cooling, at 106 sites. I use CBS as context only and never subtract one from the other. |
| Not every site reported | NRC counted about 160 Dutch data centres that should report; RVO's file has 106. A data centre missing from the file is missing from the map. |
| Self-reported | The figures are the operators' own. I didn't check them, and a few look odd: Green Box Computing's water figure is far above any other site. |
| Renewable is on paper | "Renewable energy" is mostly guarantees of origin and purchase contracts, not power made on site. |
| One year | This is the first publication I could find as a full file, so it can't show who started or stopped publishing. |

## How I did it

RVO publishes the reports as one Excel file, one row per data centre, with figures in kWh, kW and m³. I took the eight figures a reader is most likely to look for (installed IT power, total energy, IT equipment energy, renewable energy, water, waste heat reused, floor area and computer-room floor area) and counted which ones each site filled in. I added up the published energy figures within RVO's file and took each company's share of that total. Each site's municipality code is matched to the municipality's centre from the PDOK Locatieserver.

The downloads and the analysis are in [`analysis/data-centres`](https://github.com/jawdat-rana/unexpected-signals/tree/main/analysis/data-centres). The same folder holds a weekly snapshot of Netbeheer Nederland's grid capacity map, which only ever shows the present; that history will feed a later story on where data centres meet a full grid. The data behind each chart is linked below it.
