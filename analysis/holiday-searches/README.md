# Holiday searches

Daily Google Trends interest in the Netherlands for thirteen holiday searches,
15 November to 10 January, seasons 2016–17 onwards, plus a few terms compared
on one scale (Sinterklaas vs Christmas gifts, fireworks). Feeds the story
`stories/dutch-holidays-according-to-google`.

1. `fetch_raw.py` runs in GitHub Actions (`gh workflow run fetch -f name=holiday-searches`)
   and keeps the raw responses on the `raw-holiday-searches` branch. Past seasons
   are fetched once; the running season and the comparisons are re-fetched every run.
2. `prepare.py /path/to/raw` writes the chart CSVs and prints the numbers the story quotes.

Google Trends samples its data, so values can move a point or two between downloads.
Idea after Ridhima Gupta's "The British Christmas, according to Google".
