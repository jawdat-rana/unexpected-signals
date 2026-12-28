Statistician Ridhima Gupta recently charted the British Christmas through Google searches: gift ideas on a Sunday, the turkey cooking time on Christmas Eve, the hangover cure on 1 January. It's a lovely idea, and it made me wonder what the same exercise says about the Netherlands, where December has two gift-giving feasts, a table-top grill and a deep-fried doughnut ball.

So I pulled ten years of daily Google Trends data for thirteen Dutch holiday searches, from 15 November to 10 January, for every season from 2016–17 to 2025–26. Each search is scaled to its own busiest day, so the chart shows when the Dutch search, not how many do.

{{ signal value="10 of 10" label="In every season since 2016, searches for an oliebollen recipe peaked on 31 December, the day they're fried." }}

## What the data shows

The Dutch holiday season runs on a timetable, and the searches follow it almost to the day.

{{ chart src="charts/calendar.js" data="data/calendar.csv" title="The Dutch holidays, according to Google" subtitle="Daily Google searches in the Netherlands, 15 November to 10 January. Each line is scaled to its own busiest day (100), so heights show timing, not how many people searched." source="Google Trends, Netherlands, seasons 2016–17 to 2025–26" note="Hover or tap a row for the average and the years that peaked on that day." size="wide" }}

Sinterklaas comes first, and in three steps. The *surprise*, the hand-made gift that hides a present, is searched a week ahead: always on a Saturday or Sunday between 24 November and 1 December. The poem that goes with it is left later. Searches for a *sinterklaasgedicht* peak between 2 and 5 December, never earlier. *Pakjesavond* itself, the evening of 5 December, peaked on the day in nine seasons out of ten. The exception, 2021, peaked on Saturday the 4th, when 5 December fell on a Sunday.

The Christmas tree waits for the Sint. Searches for a *kerstboom* peak on the weekend of Sinterklaas or the one right after: every time a Saturday or Sunday between 4 and 10 December.

Then the meals. *Gourmetten*, the table-top grill where everyone cooks their own small bits of meat, peaked on Christmas Day itself in nine seasons out of ten. The Dutch, like the British with their turkey, look it up when the food is already in the fridge. *Tweede kerstdag*, Boxing Day, is searched on the day, every year: presumably to find out what's open.

The last week is the most predictable of all. The oliebollen recipe peaked on 31 December in all ten seasons, and so did fireworks in nine. The one exception, 2017, peaked on Saturday 30 December, the last day of sale that year because the 31st was a Sunday. The New Year's dive peaked on 1 January in all ten seasons, and good resolutions in nine; in 2025 they peaked a day late, on 2 January.

So far, 2026 has kept to the script: the surprise peaked on Saturday 28 November, the poem and pakjesavond on Saturday 5 December, and the tree on Sunday 6 December.

## The unexpected part

Two things I didn't expect.

**The Dutch shop for Christmas presents at the start of the week.** In the British chart, "christmas gift ideas" peaks on a Sunday. In the Netherlands, *kerstcadeau* peaked on a Monday, Tuesday or Wednesday in all ten seasons, always between 15 and 21 December. The Christmas hamper that employers give, the *kerstpakket*, peaked on a working day every year too. Whether that's people searching from the office, I can't tell from this data. The searches are not exactly the same either: the Dutch term means "Christmas present", not "gift ideas".

**Christmas didn't push Sinterklaas aside. It grew next to it.** I compared searches for Sinterklaas presents and Christmas presents on one scale, adding up the common spellings of each. In November and December 2016 there were about 33 searches for a Sinterklaas present for every 100 for a Christmas present. By 2025 that was 19. But the Sinterklaas searches barely moved. The Christmas ones almost doubled, mostly in 2020, the lockdown Christmas, and never went all the way back.

{{ chart src="charts/gifts.js" data="data/gifts.csv" title="Christmas gift searches grew; Sinterklaas gift searches stayed put" subtitle="Google searches for Sinterklaas presents and Christmas presents in the Netherlands, November plus December of each year, on one scale." source="Google Trends, Netherlands, monthly" note="Sinterklaas: 'sinterklaas cadeau' and 'sinterklaascadeau'. Christmas: 'kerstcadeau', 'kerst cadeau' and 'kerstcadeaus'. Hover for the numbers." }}

And one thing that's new this year. The [national ban on consumer fireworks](https://www.rijksoverheid.nl/actueel/nieuws/2026/07/01/landelijk-vuurwerkverbod-voor-consumenten-dit-jaar-van-kracht) took effect on 1 August 2026, so this is the first New Year's Eve under it. People still search for fireworks, but less. In the five weeks from 1 November to 5 December, searches for *vuurwerk* were about 40% below the average of the four years before, and lower than in any of them.

{{ chart src="charts/fireworks.js" data="data/fireworks.csv" title="Fewer fireworks searches in the first season of the ban" subtitle="Weekly Google searches for 'vuurwerk' in the Netherlands, November to early January, on one scale (100 = the busiest week since December 2021)." source="Google Trends, Netherlands, weekly" note="2026 up to the week starting 29 November. Dashed line: New Year's Eve. Hover for each week." }}

The real test is the last week of December, which hasn't happened yet. I'll add it in January, next to the story on air quality on New Year's night.

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Timing, not volume | Each line in the first chart is scaled to its own peak. A tall line doesn't mean many people searched. |
| Google samples its data | Google Trends answers from a sample of searches, so a repeat download can shift values by a point or two. Peak days rarely move. Small searches have days rounded down to zero. |
| A search isn't a person | The pattern is for the whole country. It can't say whether the people searching for oliebollen are the ones searching for fireworks. |
| One word stands for a habit | People also search "oliebollen bakken" or "gedicht sinterklaas". I picked one common form per habit; the gift comparison adds up several spellings. |
| Searches move with the internet | Google's share of searches, and how people phrase them, changes over ten years. The gift comparison is about the balance between the two feasts, which both share. |
| 2026 isn't over | The fireworks comparison covers November and the first days of December only. Small weekly numbers (4 to 14 on this scale) are rounded by Google, so treat "about 40%" as rough. |

## How I did it

I downloaded the daily Google Trends series for the Netherlands, one search term per request, for each season from 15 November to 10 January. The gift and fireworks comparisons put several terms in one request, so they share a scale. A peak day is the day a season reaches 100; when two days tie, I take the first.

The idea and the shape of the first chart come from Ridhima Gupta's chart "The British Christmas, according to Google", posted on LinkedIn in December 2026.

The download script is [`analysis/holiday-searches/fetch_raw.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/holiday-searches/fetch_raw.py) and the analysis [`prepare.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/holiday-searches/prepare.py) next to it. The raw responses are on the [`raw-holiday-searches`](https://github.com/jawdat-rana/unexpected-signals/tree/raw-holiday-searches) branch, and the data behind each chart is linked below it.
