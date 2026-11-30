When the Spijkenisserbrug lifts, Spijkenisse loses its main road link to the north. Traffic piles up on the Groene Kruisweg, and the only other way out is a detour over the Botlekbrug, which opens for ships too. Drivers ask the same question every time: why does a barge get to hold up thousands of cars? Why not make the ship wait?

The short answer is that a ship can't wait the way a car can. Here's why Dutch bridges still let the boats go first, and what a week of live bridge data shows about how often that happens.

{{ signal value="800 m" label="When a ship is 800 metres from the Spijkenisserbrug, the bridge has to be fully up. From that point the ship can't be stopped in time." }}

## Reason 1: a ship can't brake

"You can easily stop a car. That doesn't apply to a ship," Rijkswaterstaat wrote in October 2025 about the Spijkenisserbrug. A loaded ship carries so much momentum that it needs hundreds of metres to stop, and it can't steer well at low speed. So the bridge has to be fully open well before the ship arrives. At Spijkenisse that point of no return is 800 metres, a safety margin set after a seagoing ship only just missed the bridge in 2017, when a fault kept it from opening. An opening there now takes 9 to 12 minutes on average.

## Reason 2: the water doesn't wait either

On tidal rivers like the Oude Maas, the current keeps pushing a ship whether or not the bridge is open. Rijkswaterstaat told AutoRAI in 2017 that shipping at the Botlekbrug has priority over road traffic because of the tide. A ship waiting there would have to hold its position against the current, and there are only so many places where ships can safely wait. That's why, Rijkswaterstaat said, a ban on bridge openings in the rush hour is impossible. Instead, the quietest times are agreed per bridge or waterway with the people who manage it and use it.

## Reason 3: the freight is huge

Inland ships carried about 332 million tonnes of goods on Dutch waterways in 2024, according to CBS, the national statistics office. That's coal, ore, sand, chemicals and some 41 million tonnes in containers. Most of it would otherwise go by truck, on the same roads that wait at the bridge.

## What a week of live data shows

NDW, the national road traffic data portal, publishes bridge openings live as they happen. From Monday 23 to Sunday 29 November 2026, 296 bridges reported 8,685 openings, about 1,240 a day. The busiest was a bridge at Oostermeer in Friesland, with 28 openings a day, just ahead of one at Terneuzen on the canal to Ghent.

{{ chart src="charts/live-map.js" data="data/live_bridges.csv" title="Bridges open all over the country, but most of all in the north and in Zeeland" subtitle="Live bridge openings reported to NDW, 23 to 29 November 2026. Circle size: openings a day." source="NDW open data, bridge openings (CC0); UN/LOCODE; Natural Earth" note="Hover or tap a bridge. Place names come from the location code in NDW's records." size="wide" }}

The boats really do go first in the rush hour, just less often than at other times. 1,465 of the openings, about one in six, fell in the weekday rush hours, from 7 to 9 and from 4 to 6, and 683 were at night, between 11 pm and 6 am. Openings peak in the late morning, at about 110 an hour across all bridges, and drop to between 50 and 70 an hour in the rush hours. That fits what Rijkswaterstaat says: there's no ban, but quieter times are agreed per waterway.

{{ chart src="charts/live-hours.js" data="data/live_hours.csv" title="Bridges open less in the rush hours, but they don't stop" subtitle="Live bridge openings per hour of the day, all bridges, average of 23 to 29 November 2026." source="NDW open data, bridge openings (CC0)" }}

## Replay a day at the Spijkenisserbrug

Back to where this started. Next to the Spijkenisserbrug, a traffic sensor on the Groene Kruisweg counts the vehicles going past. Put its readings next to the live openings and you can watch the bridge stop the road.

Press play to run a whole day in about half a minute. When the bridge lifts, the count on the Groene Kruisweg drops, often to zero, and comes back once the deck is down. Between 6 in the morning and 8 at night, the sensor counted about 900 vehicles an hour while the bridge was open and 1,950 while it was down. In 42% of the snapshots with the bridge open it counted no traffic at all.

{{ chart src="charts/replay.js" data="data/replay.csv" title="Watch the Spijkenisserbrug stop the Groene Kruisweg" subtitle="Vehicles an hour measured next to the Spijkenisserbrug and on the A15 at the Botlek, every 5 minutes, with live bridge openings in red. Monday 23 to Friday 27 November 2026." source="NDW open data, bridge openings and traffic speed (CC0)" note="Press play, or click or drag on the timeline to jump to a moment. Pick a day with the buttons." size="wide" }}

The two bridges usually open together, because the ships that pass one pass the other a few minutes later: in 69% of the 5-minute steps when the Spijkenisserbrug was open, the Botlekbrug was open too. The A15 main road barely notices. Its sensors at the Botlek counted about the same traffic with the Botlekbrug open as with it down, about 6,000 vehicles an hour. The A15's main lanes cross the Oude Maas through the Botlektunnel, so the boats only hold up the roads that use the bridges.

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Only bridges that report live | 296 bridges reported at least one live opening this week. Many smaller bridges don't report, so the national total is higher. |
| Openings, not delay | The feed says a bridge opened, not how many cars waited. The replay shows fewer vehicles passing, not how long each driver lost. A follow-up will measure the delay. |
| One sensor at Spijkenisse | The replay rests on a single sensor on the Groene Kruisweg, and NDW doesn't say which direction it counts. A second sensor near the bridge reported no traffic at all and is left out. |
| Traffic counted in snapshots | Each 5-minute snapshot holds the sensor's latest reading, not an average of the 5 minutes, so a short dip or peak between snapshots can be missed. |
| Snapshots every 5 minutes | Openings are seen in snapshots taken every 5 minutes, so a very short opening between two snapshots can be missed. |
| Stuck records | Now and then a live opening stays in NDW's feed for hours while traffic flows normally. The replay leaves out records seen open for more than an hour: one at each bridge on Monday 23 November. |
| One week in late November | Summer brings recreational boats and many more openings on some waterways. |

## How I did it

NDW publishes bridge openings in a [DATEX II feed](https://opendata.ndw.nu/) (CC0). A collector in this repository takes a snapshot every 5 minutes and keeps every opening it sees, with the time it started and the last time it was seen. I counted openings per bridge and per hour over whole days in Dutch local time. Place names come from the UN/LOCODE in each record.

The background comes from Rijkswaterstaat's [article on the Spijkenisserbrug](https://www.rijkswaterstaat.nl/nieuws/archief/2025/10/een-schip-kan-je-niet-zomaar-even-stilzetten) (October 2025), [AutoRAI's interview with Rijkswaterstaat](https://autorai.nl/daarom-gaan-bruggen-open-tijdens-spits/) (November 2017), and [CBS figures on inland shipping](https://www.cbs.nl/nl-nl/nieuws/2025/20/binnenvaart-vervoert-meer-goederen-in-2024) for 2024.

The analysis is in [`analysis/ndw-bridges/live.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/ndw-bridges/live.py). The replay comes from [`analysis/ndw-bridges/replay.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/ndw-bridges/replay.py), which lines up the live openings of the two bridges with NDW's traffic speed feed for the nearest sensors.
