<!-- DRAFT: the holiday numbers (⟨…⟩) are filled in after 1 January. Everything about the normal weeks is final. -->

NS rents out about 22,000 yellow-and-blue OV-fietsen from about 300 pick-up points, most of them at stations. You tap your card, take a bike, and ride the last few kilometres to work. In 2024 people did that 5.9 million times, a record. Since 23 November this repository has checked every pick-up point every 10 minutes, to see where the bikes go and when the racks run empty.

The normal weeks turned out to be a story about offices. The Christmas holidays were ⟨one-line holiday finding⟩.

{{ signal value="⟨…⟩" label="⟨Holiday headline number, e.g. bigger pick-up points that still ran dry on a holiday weekday, against 38 on a normal Tuesday.⟩" }}

## A normal Tuesday empties the racks

At 4 in the morning on a weekday, about 13,800 bikes stand in the racks. By 9 about half of them are gone, and at noon only about 4,700 are left. From 4 in the afternoon they come back, and by 7 in the evening most are home again.

{{ chart src="charts/profile.js" data="data/profile.csv" title="On a weekday, two in three bikes leave their racks" subtitle="OV-fiets bikes in racks across the country, through the day. Average of the days shown, Dutch time." source="NS via openOV, snapshots every 10 minutes from 24 November 2026" size="wide" }}

Not every weekday is the same. On the three Tuesdays in the data, the racks fell to about 2,500 bikes at the lowest point of the day, and 32 to 50 of the bigger pick-up points ran out for at least half an hour. On Wednesdays about 5,400 bikes stayed in, and on Fridays about 8,000, with only 5 or 6 places running dry. Saturdays look much like Fridays, and on Sundays the racks hardly move.

That's the hybrid-work week. Tuesdays and Thursdays are office days, and Fridays are for working at home. CBS sees the same in check-ins on all public transport: in the first half of 2025, Thursday was the busiest weekday and Friday the quietest. OV-fiets shows the pattern more sharply, probably because so many of its weekday rides are the last stretch to work.

{{ chart src="charts/racks.js" data="data/racks.csv" title="⟨Final title about the holidays, e.g. At Christmas the racks stayed full⟩" subtitle="OV-fiets bikes in racks across the country, every hour from 24 November 2026 to ⟨1 January 2027⟩." source="NS via openOV, snapshots every 10 minutes" note="Hover or tap the line. The gap is a stretch when the feed stopped updating." size="wide" }}

## Christmas

⟨What the holidays did to the total: bikes out at noon on a holiday weekday against a normal one. Christmas Eve and Christmas Day against a normal Saturday and Sunday. Were bikes taken home over the long weekend (fewer bikes in racks at 4 a.m.)?⟩

## Where the bikes still ran out

On normal weekdays, the pick-up points that empty most often are small ones next to big offices or campuses. Amsterdam Zuid's Mahlerplein, which normally holds about 37 bikes, stood empty for a third of the weekday daytime. Amersfoort's Mondriaanplein point was empty 18% of the time. But some big ones run out too: the point at Arnhem Centraal station, with about 340 bikes, was empty 14% of the weekday daytime, and Amersfoort Centraal, with about 275, 11%.

⟨Holidays: which points ran out, and why. Expect leisure and visitor stations rather than office ones.⟩

{{ chart src="charts/places-map.js" data="data/places.csv" title="⟨Final title, e.g. In the holidays the empty racks moved from offices to ...⟩" subtitle="The 111 OV-fiets pick-up points that normally hold 20 bikes or more." source="NS via openOV, snapshots every 10 minutes" note="Switch between the holidays and normal weekdays. Hover or tap a point." size="wide" }}

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Bikes in racks, not rides | The feed counts the bikes available at each point. A bike that leaves a rack could be rented, or moved by NS staff to another point. A bike kept overnight by its renter, or in repair, isn't in any rack. |
| About a month of normal weeks | The comparison rests on 24 November to 18 December 2026: three Tuesdays, three Thursdays, two Mondays. Shorter months, school terms and weather all play a part. |
| A three-day gap | The openOV mirror stopped updating from 14 December 11:22 to 17 December 13:25 UTC. Those days are left out, not filled in. |
| Gaps in the feed | A few points never give a bike count, and others drop out for a while. Totals only count moments when at least 90% of the bigger points report. |
| One holiday season | There's no earlier Christmas in this collection to compare with. |

## How I did it

NS publishes how many OV-fietsen each pick-up point has available. openOV keeps a public copy of that feed, and a collector in this repository reads it every 10 minutes and stores every change. I rebuilt the count at every point on a 10-minute grid, left out stretches where nothing changed anywhere for over an hour, and treated closed points as unknown. "Bigger" points are the 111 that normally hold 20 bikes or more, and a point "ran dry" when it showed zero bikes for at least 30 minutes between 7:00 and 20:00. The analysis is in [`analysis/ovfiets/prepare.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/ovfiets/prepare.py).
