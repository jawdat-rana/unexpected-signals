West of Rotterdam, the A15 crosses the Oude Maas twice. The main lanes go under the river through the Botlektunnel. Next to them, the Botlekbrug carries a second road, two lanes each way, plus a freight railway. That bridge is a lift bridge, and on the Oude Maas the ships go first, "also in the rush hour", as Rijkswaterstaat puts it.

In [Why Dutch bridges still let the boats go first](../boats-go-first/) I promised a follow-up on what that costs drivers. Since 27 November the collector behind this site has kept the two traffic sensors on the bridge lanes. Here is what they show.

{{ signal value="194 hours" label="Time lost a day by drivers waiting at the Botlekbrug, 28 November to 17 December 2026: about 2,150 vehicles a day stopped for about 5 minutes each." }}

## 15 openings a day, rush hour included

NDW, the national road data portal, publishes the bridge's openings live. Over 18 full days from 28 November to 17 December the Botlekbrug opened 272 times, about 15 times a day. Rijkswaterstaat gives an average of 20 a day over the year; late autumn may simply be quieter on the river.

The openings are spread over the whole day. On weekdays the bridge opened about 3 times in the morning and evening rush hours together (7 to 9 and 4 to 6). The busiest hour for openings was 5 to 6 in the afternoon.

## What one opening looks like

The sensors make an opening easy to see. On one carriageway the count drops to exactly zero while the barriers are down; the other keeps counting a few vehicles creeping along at walking pace. Averaging the daytime openings, the barriers come down about 5 minutes after NDW first reports the opening, and the road stays shut for about 11 minutes: 10.8 minutes on average across 97 openings, the same as the 11 minutes Rijkswaterstaat quotes.

{{ chart src="charts/opening.js" data="data/opening.csv" title="The bridge lanes go quiet, then the queue comes through" subtitle="Traffic as a share of normal for that hour, by minutes after NDW reports a Botlekbrug opening. Average of daytime openings, 28 November to 17 December 2026." source="NDW open data, bridge openings and traffic speed (CC0)" note="Daytime means hours when the bridge normally carries 500 or more vehicles an hour in the direction that drops to zero. Hover or tap the line." size="wide" }}

When the barriers lift, the queue comes through: for about 10 minutes after the road reopens, the bridge lanes carry more than their normal traffic, at the peak 1.7 times as much. The tunnel lanes next door carry 5 to 10% more traffic than normal for that hour all through the half hour around an opening, before the barriers drop as well as after, so the data doesn't show a clear switch of drivers from the bridge to the tunnel.

## Adding up the wait

On a weekday the bridge carries about 1,900 vehicles an hour in the morning rush and up to 2,240 in the afternoon, roughly a fifth of all A15 traffic at the Botlek. Over a whole week it averages about 17,400 vehicles a day.

Multiply the normal traffic for each opening's hour by 11 minutes and about 2,150 vehicles a day reach a closed bridge, 12% of the vehicles that use it. A driver who arrives at a random moment of a closure waits half of it, about 5 minutes. Together that is about 194 hours a day: 170 to 350 hours on most weekdays and under 130 on a weekend day. The worst single opening in these three weeks started at 4.30 in the afternoon on Wednesday 2 December and stopped about 400 vehicles.

{{ chart src="charts/hours.js" data="data/hours.csv" title="Most of the time is lost between 3 and 6 in the afternoon" subtitle="Hours lost a day by drivers waiting at the Botlekbrug, by the hour an opening starts. Average of 28 November to 17 December 2026." source="NDW open data, bridge openings and traffic speed (CC0). Estimate: normal traffic × closure × half the closure." note="Hover or tap a bar." }}

Rijkswaterstaat's economists value an hour of a car driver's time at €10.42 (2022 prices). At that rate the waiting costs about €2,000 a day, or roughly €740,000 a year if late autumn is typical. That is a floor. A lorry-hour is valued at €63.10, six times as much, and this is a port road. Many lorries have no choice: the Botlektunnel is a category D tunnel, so lorries carrying many kinds of dangerous goods in bulk, fuel tankers among them, aren't allowed through and must take the bridge. The sensors don't tell lorries from cars, so I can't say how much higher the real figure is.

## What it buys

None of this means the bridge opens too often. Before 2015 the old Botlekbrug had 8 metres of clearance and opened about 50 times a day. The new one gives 14 metres when shut, so most barges pass under it, and openings fell to about 20 a day, according to Rijkswaterstaat. And on the other side of the scale are the ships, which on a tidal river can't simply wait, as [the first story in this series](../boats-go-first/) explained.

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| An estimate, not a count of waiting drivers | The sensors count vehicles passing, not vehicles queuing. The delay is worked out from normal traffic and the measured closure length. While an opening is in NDW's feed the sensors count about 1,250 fewer vehicles a day than normal, a floor, because the barriers often stay down a few minutes after NDW drops the record. |
| Some drivers may turn to the tunnel | The estimate assumes everyone waits. Drivers who see the barriers early may take the tunnel and lose less. The time it takes the queue to clear isn't counted either. The two pull in opposite directions. |
| Three weeks in late autumn | 28 November to 17 December 2026. Summer brings more ships and more openings. |
| A gap in NDW's feed | From the morning of 14 December to the morning of 15 December the sensors show the road shut several times with no opening in NDW's feed, and one record stayed "open" for 23 hours. Both days are left out. |
| Cars and lorries look the same | The feed gives vehicles, not vehicle types, so the cost uses the car rate. |
| Trains, cyclists and the Spijkenisserbrug | The bridge also stops freight trains and cyclists, and it usually opens together with the Spijkenisserbrug a few kilometres upriver. None of that is in these numbers. |
| Snapshots every 5 minutes | Each snapshot holds the sensor's latest 1-minute reading, so closures are measured on average across many openings, not one by one. |

## How I did it

NDW publishes bridge openings and traffic measurements in live [DATEX II feeds](https://opendata.ndw.nu/) (CC0). A collector in this repository takes a snapshot every 5 minutes. It keeps every bridge opening it sees and, since 27 November 2026, the two sensors on the Botlekbrug's lanes (RWS01_MONIBAS_0150vwx0468ra and 0150vwy0469ra) and the two on the A15 main lanes at the same spot.

Normal traffic is the average flow on the bridge lanes for each hour of the day, weekdays and weekends apart, from snapshots at least 10 minutes before and 30 minutes after any opening. The closure length is 5 minutes for every daytime snapshot that reads zero around an opening, averaged over all daytime openings. Each opening then stops normal traffic × closure vehicles, who lose normal traffic × closure² ÷ 2 hours between them.

The background comes from Rijkswaterstaat's pages on the [Botlekbrug](https://www.rijkswaterstaat.nl/wegen/wegenoverzicht/a15/nieuwe-botlekbrug) and its [facts and figures](https://open.rws.nl/publish/pages/33650/feiten_en_cijfers_botlekbrug.pdf), the [value of travel time](https://www.rwseconomie.nl/kengetallen/kengetallen-bereikbaarheid-map) used in Dutch cost-benefit analyses, and evofenedex's [list of ADR tunnel categories](https://www.evofenedex.nl/api/v1/sharepoint/file/Shared%20Documents/Download%20Gevaarlijke%20Stoffen/ADR-tunneloverzicht%20Nederland%202026.pdf).

The analysis is in [`analysis/ndw-bridges/botlek.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/ndw-bridges/botlek.py).
