Dubai fines drivers for speed more than for anything else. In 2025 Dubai Police registered 5.4 million traffic violations, and 2.65 million of them, 49%, were radar speeding fines. I wanted to see how much of Dubai's crash problem that speed enforcement actually covers, using the crash tables Dubai Police publish on the Dubai Data portal.

{{ signal value="0.9%" label="Of Dubai's 3,325 injury crashes in 2025, 30 were recorded as caused by excess speed." }}

## What the data shows

The two numbers measure different things: fines count every camera detection, crashes count what police find after the event. They are not a like-for-like comparison, and I am not claiming speeding doesn't matter. What they show is where enforcement and recorded crash causes point in different directions.

{{ chart src="charts/fines.js" data="data/fines_vs_causes.csv" title="Half of the fines are for speed, one in a hundred injury crashes is" subtitle="Dubai, 2025. Share of all registered violations, and share of injury crashes by recorded cause." source="Dubai Police via Dubai Data" note="2.29 million violations are filed under 'Other' in the source and I can't tell what they are." }}

Police record one main cause for each crash. Three of them stand out: a sudden turn, too little distance to the car in front, and neglect or inattention. In 2025 those three explained 2,005 of 3,325 injury crashes, 60%. In 2014 it was 41%, and in 2019 44%.

{{ chart src="charts/causes.js" data="data/causes_by_year.csv" title="Sudden turns tripled in six years" subtitle="Dubai injury crashes by recorded cause, 2014-2025." source="Dubai Police via Dubai Data" }}

Sudden turns went from 298 injury crashes in 2019 to 910 in 2025. Inattention went from 65 to 426. Speed excess has never been above 47 in a year.

## The unexpected part

Crashes more than doubled, and deaths did not. Between 2014 and 2025 injury crashes rose from 1,534 to 3,325. Deaths fell from 177 to 127.

{{ chart src="charts/deaths.js" data="data/crashes_vs_deaths.csv" title="Injury crashes more than doubled; deaths fell by 28%" subtitle="Dubai, 2014-2025. Index, 2014 = 100." source="Dubai Police via Dubai Data" }}

Dubai also nearly doubled in size over the same years, from 2.33 million residents at the end of 2014 to 4.58 million at the end of 2025. Per 100,000 residents, injury crashes went from 66 to 73, up about 10%, and deaths went from 7.6 to 2.8, down by almost two-thirds. So the roads aren't producing many more crashes per resident. They are producing far fewer deaths.

For scale: the World Health Organization's 2021 figures, as Destatis lists them, were about 3 deaths per 100,000 people in Germany and in the Netherlands and 14 in the United States. Dubai's 2.8 in 2025 sits at the German and Dutch level. It sits there for a population of residents only, which leaves out the commuters and visitors who also drive on Dubai's roads, and which is far younger and more male than Germany's.

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| One cause per crash | Police record a single main cause. A crash at speed that began with a sudden turn is a sudden turn. |
| Fines aren't crashes | A speed fine is a camera detection. The comparison shows where attention goes, not that cameras are wrong. |
| Reporting may have changed | Injury crashes more than doubled while deaths fell, which fits lighter crashes being recorded more often as well as more of them happening. The tables don't say. |
| Two population counts | The 2014 figure is a Dubai Statistics Center estimate. The 2025 figure comes from Dubai's newer real-time census, so the per-resident change has some uncertainty. |
| Dubai's own 1.8 | Khaleej Times quotes a Dubai rate of 1.8 deaths per 100,000 for 2024. Dubai Police's 157 deaths that year on about 4 million residents is closer to 4. I couldn't reconcile them, so I don't use the 1.8. |
| Dubai only | These are Dubai Police tables, not the UAE. The Ministry of Interior's national data wasn't available to me. |

## How I did it

I saved the Dubai Police tables from the Dubai Data portal in a browser, because the portal blocks downloads from servers. For each year I took the injury-crash counts by recorded cause and the deaths, then added up the violations by type. The population figures are the Dubai Statistics Center's, as cited above. Rates per 100,000 are my arithmetic.

The analysis is in [`analysis/dubai-crashes`](https://github.com/jawdat-rana/unexpected-signals/tree/main/analysis/dubai-crashes). The data behind each chart is linked below it.
