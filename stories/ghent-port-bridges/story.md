Zeeuws-Vlaanderen is the strip of the Netherlands south of the Western Scheldt, and a canal cuts it in two. The Gent–Terneuzen canal runs from the sea locks at Terneuzen to the Belgian port of Ghent, about 32 kilometres south. Sea ships for Ghent's steelworks and car plants sail through Dutch land on the way, and two Dutch road bridges have to swing open for them: one at Sluiskil and one at Sas van Gent, near the border.

{{ signal value="52" label="Openings a day at the Sluiskil and Sas van Gent bridges together, from 23 November to 6 December 2026." }}

## About once an hour, day and night

NDW, the national road traffic data portal, publishes bridge openings live. Over two weeks from 23 November to 6 December the Sluiskil bridge opened about 28 times a day and the Sas van Gent bridge about 24 times. Together that's 52 openings a day. The bridges over the locks in Terneuzen opened another 52 times a day between them, but a lock has a bridge at each end, so the road can usually cross at one while the other is up.

{{ chart src="charts/day.js" data="data/canal_day.csv" title="On the canal to Ghent, the bridges open at any hour" subtitle="Live openings on Tuesday 24 November 2026, from NDW's opening report to its closing report." source="NDW open data, bridge openings (CC0)" note="Hover or tap an opening." size="wide" }}

Most Dutch bridges open less in the rush hour. Across the country, there are about a third fewer openings between 7 and 9 and between 4 and 6 than in the middle of the day. On this canal they don't. Sea ships run on tides, lock times and berth slots, not on commuters' hours, so both bridges open about once an hour around the clock: about 4 times in each weekday's rush hours and 5 to 7 times a night.

{{ chart src="charts/hours.js" data="data/canal_hours.csv" title="No quiet rush hour on the canal" subtitle="Live openings per hour of the day, average of 23 November to 6 December 2026." source="NDW open data, bridge openings (CC0)" }}

## Five hours a day

A typical opening lasts about 10 minutes, from the moment NDW reports the bridge opening to the moment it reports it closed again. Add them up and the Sluiskil bridge was open for about 5 hours a day, and the Sas van Gent bridge for about 4. For about an hour a day both were open at the same time. These times are as NDW records them. They may include the minutes a bridge needs to swing open and shut, so the time drivers actually wait can be a little shorter.

That's about what Sluiskil had before it got a tunnel. In May 2015, when the 1.1-kilometre Sluiskiltunnel opened, NOS reported that the bridge opened 23 times a day for more than 5 hours in total, and that a driver had a 50% chance of having to stop, for 20 minutes on average. The tunnel gave drivers a way around, and Rijkswaterstaat sends road traffic through it whenever either bridge is closed for work. Cyclists and pedestrians at Sas van Gent are sent through Zelzate, in Belgium.

The 2015 figures may not be measured the same way as NDW's, so the two can't be compared closely. But nothing suggests the canal is getting quieter. About 65,000 ships passed the Terneuzen locks in 2017, before work on a new lock started, and Ghent expects 96,000 by 2040. The Nieuwe Sluis, 427 metres long and in full use since August 2025, lets ships of up to 366 metres reach Ghent.

## A Belgian port, a Dutch commute

The canal is one of the few places where a foreign port sets the rhythm of Dutch roads. Ships bound for Ghent go first on the Dutch stretch, as they would anywhere on Dutch waterways, and every one that passes Sluiskil and Sas van Gent stops the traffic between the two halves of Zeeuws-Vlaanderen.

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Two weeks of data | These numbers cover 23 November to 6 December 2026. Shipping varies with the season and the tides. |
| Opening time is an estimate | An opening runs from NDW's opening report to its closing report, or to the last 5-minute snapshot that still showed it when no closing report came. It may include the time the bridge needs to swing. |
| Stuck records | Ten records stayed in the feed for hours, including four that "opened" just before noon on 24 November and stayed until the next day. They are left out. |
| Openings, not delay | The feed doesn't say how many drivers waited or for how long. The one traffic sensor this collection keeps near Sluiskil is on the N61 along the canal, not on the bridge road. |
| Dutch bridges only | The Belgian bridge and tunnel at Zelzate are not in NDW's feed. |

## How I did it

NDW publishes bridge openings in a [DATEX II feed](https://opendata.ndw.nu/) (CC0). A collector in this repository takes a snapshot every 5 minutes and keeps every opening it sees. I picked the six bridges on the canal by their location codes, counted openings per day and per hour in Dutch local time, and added up the minutes each bridge was open. The analysis is in [`analysis/ndw-bridges/canal.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/ndw-bridges/canal.py).
