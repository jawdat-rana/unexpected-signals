NS rents out about 22,000 yellow-and-blue OV-fietsen from about 300 pick-up points, most of them at stations. You tap your card, take a bike, and ride the last few kilometres to work. In 2024 people did that 5.9 million times, a record. Since 23 November this repository has checked every pick-up point every 10 minutes, to see where the bikes go and when the racks run empty.

The normal weeks turned out to be a story about offices. Over Christmas the offices closed and nobody emptied the racks. Then came New Year's Eve, when the bikes left late in the day and stayed out all night.

{{ signal value="4,800" label="Bikes left in the racks at 22:00 on New Year's Eve. At the same hour on a normal weekday about 11,800 are there, and on Christmas Day about 13,600." }}

## A normal Tuesday empties the racks

At 4 in the morning on a weekday, about 13,700 bikes stand in the racks. By 9 about half of them are gone, and at noon only about 5,000 are left. From 4 in the afternoon they come back, and by 7 in the evening about 11,000 are home again.

{{ chart src="charts/profile.js" data="data/profile.csv" title="Weekdays empty the racks by noon. New Year's Eve emptied them by night." subtitle="OV-fiets bikes in racks across the country, through the day. Average of the days shown, Dutch time." source="NS via openOV, snapshots every 10 minutes from 24 November 2026" size="wide" }}

Not every weekday is the same. On the three Tuesdays in the data, the racks fell to about 2,500 bikes at the lowest point of the day, and 32 to 50 of the bigger pick-up points ran out for at least half an hour. On Wednesdays about 5,400 bikes stayed in, and on Fridays about 8,000, with only 5 to 7 places running dry. Saturdays look much like Fridays, and on Sundays the racks hardly move.

That's the hybrid-work week. Tuesdays and Thursdays are office days, and Fridays are for working at home. CBS sees the same in check-ins on all public transport: in the first half of 2025, Thursday was the busiest weekday and Friday the quietest. OV-fiets shows the pattern more sharply, probably because so many of its weekday rides are the last stretch to work.

{{ chart src="charts/racks.js" data="data/racks.csv" title="Full at Christmas, empty on New Year's Eve" subtitle="OV-fiets bikes in racks across the country, every hour from 24 November 2026 to the afternoon of 1 January 2027." source="NS via openOV, snapshots every 10 minutes" note="Hover or tap the line. The gap is a stretch when the feed stopped updating." size="wide" }}

## Christmas

The school holidays began on Saturday 19 December. On the three weekdays before Christmas Eve, about 9,000 bikes were still in the racks at noon, against about 5,000 on a normal weekday. The racks dipped to between 7,900 and 10,300 bikes at their lowest, which is a normal Friday or better, and only 1 to 4 bigger pick-up points ran dry, where a normal Monday or Tuesday had 24 to 50.

Then Christmas itself. On Christmas Eve the racks dipped to about 12,800 bikes. On Christmas Day and Boxing Day they never went below about 12,500, and on both days, and on Sunday 27 December, none of the 111 bigger pick-up points ran out. A normal Saturday had about 6.

There's a second change. A normal Saturday starts with about 11,600 bikes in the racks at 4 in the morning, because a couple of thousand bikes are away over the weekend. Boxing Day started with about 14,400, more than a normal Tuesday morning. The feed can't say where those bikes spend a normal weekend, or why they were home at Christmas.

The simplest reading is that the weekday rush on these bikes is a commuter rush, and over Christmas most commuters weren't commuting. The data shows the racks staying full. It doesn't show why.

## New Year's Eve

Then the racks did something no normal day does. On Thursday 31 December they started full, with about 13,700 bikes at 4 in the morning, and they were still 12,300 at noon. Then the bikes left, later than on a working day and for longer: 7,600 at 5 in the afternoon, 5,200 at 8, and 4,800 at 10.

A working day turns around at about 1 p.m., and by the evening the bikes are back. On New Year's Eve the count kept falling until 10 at night and then stayed flat through midnight at about 4,760. Sixteen of the bigger pick-up points ran dry in the daytime, where the holiday weekdays before had 1 to 4.

The bikes came back the next day, slowly. At 4 on New Year's Day there were 5,300 in the racks, at noon 6,900, and at 4 in the afternoon 10,700.

The racks show bikes taken in the afternoon and evening and not returned until the next day. They can't say who took them or where they went. The pick-up points that ran dry are mostly in Amsterdam, Rotterdam and Utrecht.

## Where the bikes ran out

On normal weekdays, the pick-up points that empty most often are small ones next to big offices or campuses. Amsterdam Zuid Mahlerplein, which normally holds about 37 bikes, stood empty for a third of the weekday daytime. Amersfoort's Mondriaanplein point was empty 18% of the time. But some big ones run out too: Arnhem Centrum, with about 340 bikes, was empty 13% of the weekday daytime, and Amersfoort Centraal, with about 275, 10%.

In the Christmas holidays almost all of that went away. Of the 111 bigger points, 29 stood empty for more than 5% of a normal weekday's daytime. Between 19 and 30 December only three did, and the emptiest were Amsterdam Muiderpoort (10%, up from 6% on a normal weekday), Hilversum Sportpark (6%) and Amsterdam Zuid Mahlerplein (6%, down from 33%). On New Year's Eve, 15 did. They ran from Rotterdam Blaak, Amsterdam Lelyplein and Amsterdam RAI, each empty for more than 40% of the daytime, to Amsterdam Zuid Zuidplein, a 216-bike point that is rarely empty.

{{ chart src="charts/places-map.js" data="data/places.csv" title="Christmas filled the empty racks. New Year's Eve emptied different ones." subtitle="The 111 OV-fiets pick-up points that normally hold 20 bikes or more." source="NS via openOV, snapshots every 10 minutes" note="Switch between the holidays, New Year's Eve and normal weekdays. Hover or tap a point." size="wide" }}

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Bikes in racks, not rides | The feed counts the bikes available at each point. A bike that leaves a rack could be rented, or moved by NS staff to another point. A bike kept overnight by its renter, or in repair, isn't in any rack. |
| About a month of normal weeks | The comparison rests on 24 November to 18 December 2026: three Tuesdays, three Thursdays, two Mondays. School terms and weather play a part too. |
| A three-day gap | The openOV mirror stopped updating from 14 December 11:22 to 17 December 13:25 UTC. Those days are left out, not filled in. |
| Gaps in the feed | A few points never give a bike count, and others drop out for a while. Totals only count moments when at least 90% of the bigger points report. |
| One holiday season | There's no earlier Christmas in this collection to compare with, so the holiday numbers are a single season. Daily numbers run to 31 December, and the New Year's Day line in the first chart to the afternoon of 1 January. |
| New Year's Eve is one night | The data shows bikes leaving and staying out. It doesn't show who took them, where they went or why they came back the next afternoon. |

## How I did it

NS publishes how many OV-fietsen each pick-up point has available. openOV keeps a public copy of that feed, and a collector in this repository reads it every 10 minutes and stores every change. I rebuilt the count at every point on a 10-minute grid, left out stretches where nothing changed anywhere for over an hour, and treated closed points as unknown. "Bigger" points are the 111 that normally hold 20 bikes or more, and a point "ran dry" when it showed zero bikes for at least 30 minutes between 7:00 and 20:00. The analysis is in [`analysis/ovfiets/prepare.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/ovfiets/prepare.py).
