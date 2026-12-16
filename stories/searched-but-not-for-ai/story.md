Every December, Google publishes the year's top trending searches. In 2025 the Dutch list had the elections, the iPhone 17 and K3, and [not a single AI term](https://www.bright.nl/nieuws/1718369/meest-trending-google-zoekopdrachten-iphone-17-poliiek-en-geen-ai-te-bekennen.html). In a year when, by [Eurostat's count](https://ec.europa.eu/eurostat/databrowser/view/isoc_ai_iaiu/default/table), 45% of Dutch adults had used a generative AI tool, that looks odd. Google's [2026 lists](https://trends.withgoogle.com/year-in-search/2026/nl/), published on 9 December, have none either: the World Cup, the Winter Olympics, B&B Vol Liefde and GTA 6, but no ChatGPT. The UK and US lists have no AI term at all. Belgium and Germany do, and it's a single word: "Claude", 3rd in Belgium and 9th in Germany.

Since late November I've been saving two feeds every few hours: Google's "Trending now" searches and Apple's top 100 free iPhone apps, for the Netherlands, Belgium, Germany, the UK and the US. Together they show what the year-end lists can and can't see.

{{ signal value="67 of 17,052" label="searches that trended on Google in five countries between 23 November and 15 December 2026 named AI. In the same three weeks an AI assistant was in the App Store top 10 in every country, every time I checked." }}

## What the data shows

Start with the phones. Apple's free chart ranks apps by how fast they're being downloaded right now. I saved it about 170 times per country. In every single snapshot, in all five countries, at least one AI assistant was in the top 10.

In the Netherlands, Belgium and Germany that app was Claude, usually around 3rd, with ChatGPT a few places lower. In the UK and the US, ChatGPT led, around 4th to 5th. Google's Gemini sat between 9th and 20th.

Then Meta launched Muse, its AI agent. It went straight to 1st in the UK on 25 November and in the Netherlands, Belgium and Germany on 8 December, and stayed there every day until the end of my data. In the US it sat 2nd or 3rd for the whole three weeks. In Europe, Meta's older Meta AI app dropped out of the top 100 within days of Muse arriving.

{{ chart src="charts/ranks.js" data="data/assistant_ranks.csv" title="AI assistants never left the top of the App Store" subtitle="Daily median rank among the top 100 free iPhone apps, 23 November to 15 December 2026. Dashed: Meta's Muse. Shaded: the top 10." source="Apple Marketing Tools RSS, saved every 3 hours" note="Hover or tap a point for the best and worst rank that day. Lines stop where an app fell below 25th." size="wide" }}

Now the searches. Google's trending feed lists searches that are suddenly much more popular than usual, each with a rough traffic bucket and a news story it links to. Over the same three weeks it listed 17,052 different searches across the five countries. 67 of them named AI, an AI company or an AI product: 0.4%. Another 179 were about something else on their face, such as "bitcoin koers" or "Etsy sellers", while the news Google linked to them was about AI.

{{ chart src="charts/squares.js" data="data/trending.csv" title="AI barely shows up in what trends on Google" subtitle="Every search that trended on Google, one square each, 23 November to 15 December 2026." source="Google Trends, Trending now RSS, saved hourly" note="A search that trended more than once counts once per country. Hover or tap a block for the numbers." size="wide" }}

## The unexpected part

The 67 AI searches weren't people looking for a chatbot. Every one was a reaction to news. The biggest of all was German: "muse ki bei whatsapp entfernen", 10,000+ searches on 12 December. Meta had put Muse in WhatsApp as a plush-toy icon, and Germans wanted to know how to get rid of it. "muse whatsapp", "muse deaktivieren" and "muse whatsapp entfernen" trended in the days after. So the app at the top of the German App Store was also the AI people searched hardest to switch off.

Next came the Dutch: "De Toppers ontkennen AI-gebruik", 5,000+ searches after the band's press photo turned up with an extra row of teeth and six fingers. In the UK people searched "ai encryption" and "ai job apocalypse" after scary headlines. The handful that named a product, like "chatgpt dots" or "openai livestream", followed a launch.

{{ chart src="charts/searches.js" data="data/ai_searches.csv" title="The AI searches that did trend were reactions to news" subtitle="The 67 trending searches that named AI, by Google's traffic bucket, 23 November to 15 December 2026." source="Google Trends, Trending now RSS, saved hourly" note="Google gives traffic as a bucket (100+, 200+, 500+ …). Hover or tap a dot for the search and the news it was linked to." size="wide" }}

That's the point. A trending list measures surprise. Something you open every day doesn't spike, so it never trends, however many people use it. The year-end lists are built the same way: Google ranks the searches that grew most against the year before, not the ones searched most. ChatGPT was already a habit in 2025, so it can't grow enough to make the 2026 list, however much it's used.

That also explains the one exception. Claude is the newcomer: a small search in 2025, a big one in 2026. It made the year-end list in exactly the two countries where it held about 3rd place in the App Store, Belgium and Germany. It didn't make the Dutch list, although it ranked just as high on Dutch iPhones. The year-end lists don't publish numbers, so I can't tell how close it came.

The App Store chart has the opposite bias. It counts new downloads, so it rewards apps people are still picking up. That's one reason Claude can sit above ChatGPT in Europe: many people who want ChatGPT installed it long ago. And it's why Muse could go to 1st within a day of launching, while Germans were searching how to remove it. A download says someone was curious, not that they kept using it.

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Three weeks, not a year | My snapshots run from 23 November to 15 December 2026, so this is a sample of late autumn, not the whole year. Google's year-end lists cover the full year but publish no numbers. |
| Trending isn't volume | Google's feed lists searches that spiked, with traffic in rough buckets. Steady, large searches like "chatgpt" don't appear in it at all, which is the story, but it also means I can't say how often AI is searched in total. |
| Downloads aren't use | A rank in the free chart is about new downloads on iPhones in one country. It says nothing about Android, the web, or how often people open the app. |
| My keyword list | I counted a search as AI when it names AI (in English, Dutch, German or French), an AI lab, assistant or model. Meta's Muse counts only when the news Google linked says AI, because the band trends too. I checked all 67 by hand. "Claude-Oliver Rudolph" and the Geminid meteor shower don't count. |
| News links are Google's | The "AI news" group depends on which article Google attached to a search. A search can be about AI with a link that doesn't say so. |

## How I did it

Two collectors in this repository save the feeds: [Google's Trending now RSS](https://trends.google.com/trending) for each country every hour, and [Apple's top 100 free iPhone apps](https://rss.marketingtools.apple.com/) every 3 hours. A search that trended more than once in a country counts once. For each assistant I took the median of its ranks per day.

The analysis is in [`analysis/year-end-search/prepare.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/year-end-search/prepare.py). The data behind each chart is linked below it.
