Press play and watch New Year's night roll through the air, from noon on 31 December to noon on 1 January. Each dot is a station that measures fine dust every hour: 83 in the Netherlands and 78 across the border in Germany. On the left is the last New Year when Dutch shops sold consumer fireworks. On the right is the first one under the ban. Germany still sells them, so its stations show what the night looks like when nothing changed.

{{ chart src="charts/replay.js" data="data/air.csv" title="New Year's night, hour by hour, on both sides of the border" subtitle="Hourly average fine dust at every station in the Netherlands and western Germany, noon to noon. The timeline shows the typical (median) station in each country. Times are Amsterdam time, which is also Berlin time." source="RIVM Luchtmeetnet; Umweltbundesamt; KNMI; Natural Earth" note="Switch between PM2.5 and PM10. Hover a dot for the station. Drag the timeline to scrub, or use the arrow keys on it." size="stage" alt="Two animated maps of the Netherlands and western Germany with a dot per air quality station, coloured by fine dust, for New Year 2025/26 and 2026/27, above a timeline of the typical station in each country" }}

## What to look for

- **⟨Headline: did the Dutch midnight flash disappear, shrink, or stay? One sentence with the typical Dutch station at 00:00 in 2026/27 against 135 µg/m³ of PM2.5 in 2025/26.⟩**
- **Last year, the whole map lit up at once.** In the hour from midnight on 1 January 2026, the typical Dutch station measured 135 µg/m³ of PM2.5, five times the hour before. The typical German station in the map measured 61. Both were back below 30 by 02:00, on a windy night (8 m/s on average across KNMI's stations).
- **The worst spots are streets, not regions.** Utrecht's Constant Erzeijstraat station recorded 1,848 µg/m³ of PM10 in that hour, and Veldhoven's Europalaan 530 µg/m³ of PM2.5. In Germany the highest was Essen's Steeler Straße, with 282 µg/m³ of PM2.5.
- **⟨Germany as the control: did the German side look like last year? One sentence with the typical German station at 00:00 in 2026/27 against 61.⟩**
- **⟨The border: does the smoke stop at the border, or blow across it? Mention the wind direction and speed that night.⟩**
- **⟨Before midnight: did the evening build-up (people starting early) disappear too?⟩**

## How it was made

Both countries publish their hourly air measurements as open data: the Netherlands through RIVM's [Luchtmeetnet](https://www.luchtmeetnet.nl/), Germany through the [Umweltbundesamt](https://www.umweltbundesamt.de/daten/luft/luftdaten). For both nights I took every station that measured fine dust around New Year 2025/26, in the Netherlands and in the part of Germany on the map, and asked both services for the same hours: noon on 31 December to noon on 1 January. Both nights come from the same live feeds, before the agencies' yearly validation, so they compare like for like. Where RIVM has already validated last year's numbers (31 December 2025), nine in ten live readings match the validated ones exactly and none is more than 6 µg/m³ off.

Each value is an hourly average, shown at the start of its hour: "00:00" is the hour from midnight to one. Between two hours the colours blend, so the smoke seems to roll in and out. The typical station is the median of all stations in a country that measured on both nights, so a station that only reported one year can't move the line. Wind is the average over all of KNMI's weather stations.

Fireworks aren't the only thing in these numbers. Wind, rain and cold, still air decide how high the dust gets and how fast it clears, which is why [The first quiet New Year?](../../stories/first-quiet-new-year/) compares every year with the wind of its night. And a ban isn't zero fireworks: professional shows, exemptions and illegal fireworks still count. The map shows the air, not who lit what.

RIVM, the Umweltbundesamt and KNMI aren't involved in this replay and don't necessarily endorse it. The code is in [`analysis/new-years-air`](https://github.com/jawdat-rana/unexpected-signals/tree/main/analysis/new-years-air).
