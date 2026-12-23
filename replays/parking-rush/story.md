Press play and watch the Dutch shopping season fill the parking garages, from Tuesday 24 November, the week of Black Friday, to Monday 14 December. Each dot is a city-centre garage. The fuller it is, the brighter it gets, and a full garage glows orange.

{{ chart src="charts/replay.js" data="data/occupancy.csv" title="The shopping rush, garage by garage" subtitle="Share of spaces taken in 120 city-centre garages that send live counts to RDW, every 10 minutes. Bars rank the 12 cities with the most spaces in the replay. Times are Amsterdam time." source="RDW open parking data, collected by Unexpected Signals; Natural Earth" note="Hover a dot for the garage. Drag the timeline to scrub, or use the arrow keys on it." size="stage" alt="Animated map of the Netherlands with a dot per parking garage, coloured by how full it is, next to a ranking of cities" }}

## What to look for

- **The busiest day in the data was the Saturday after Black Friday.** On Saturday 28 November at 14:30, 72% of all spaces in the replay were taken. At 14:10, 40 of the 120 garages were full at the same time. On weekdays the garages peak at 49 to 61%, with never more than 22 full at once. Saturdays are busy anyway, though: every Saturday in the replay peaked between 60 and 72%, and we have no ordinary Saturday from before the season to compare with.
- **Black Friday itself ran late.** On most days the garages are fullest around two in the afternoon. On Black Friday they peaked at 20:00, at 61%. A week later, at the same hour, they were half full. By the second week of December, Thursday and Friday evenings were as busy as Black Friday's.
- **Some towns fill up far more than others.** Deventer's garages were 99% full on the Saturday, Leeuwarden's 93% and Utrecht's 86%. In Roosendaal the town-centre garages went from about 40% on a weekday to 77%.
- **Sinterklaas was quieter.** On Saturday 5 December, the day of Sinterklaas eve, the garages peaked at 60%, and 20 were full at once: the quietest of the four Saturdays in the replay.
- **Saturday 12 December was almost as busy.** The garages peaked at 71%, with 36 full at once, and Arnhem, Deventer and Nijmegen were full or nearly full all afternoon. Sunday 13 December was the busiest Sunday in the replay: 65%, with 29 garages full.
- **Rotterdam runs the other way.** Its garages in the replay fill on weekdays, with people at work, and were only 39% full on Saturday 28 November.

## How it was made

RDW, the Dutch vehicle authority, runs a national open data feed for parking. About 320 garages and car parks send it their free spaces live. That feed only ever shows the present, so since 23 November this site's collector has saved it every 10 minutes.

For the replay we kept the garages whose feed was alive: one that had not updated within the hour for more than a fifth of the time, or whose count never moved, was left out. We also left out the garages that fill for other reasons than shopping: park-and-ride and carpool sites, hospitals, the TU Delft and VU campuses, and the garages around the Johan Cruijff ArenA. That leaves 120 garages with about 41,000 spaces.

The saved data starts on 23 November, so the replay cannot say how much of this is the shopping season and how much is simply how busy these garages always are on a Saturday.

A garage's fill level is the share of its spaces that are not free. A city's figure adds up the spaces taken in all its garages and divides by their spaces, and is only shown when garages with at least three quarters of those spaces are reporting. A garage counts as full at 97%: many garages close the barrier before the very last space is taken.
