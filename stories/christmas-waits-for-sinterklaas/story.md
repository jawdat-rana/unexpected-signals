Every December the same songs come back. I wanted to see when they come back, and whether they come back everywhere at once. So since 23 November I've been saving Apple Music's top 100 most-played songs every three hours, and Shazam's top 200 every day, in five countries: the Netherlands, Belgium, Germany, the UK and the US.

The short answer: not at once. In the Netherlands, Christmas waits politely until Sinterklaas has gone.

{{ signal value="24 hours" label="How long the Dutch top 100 took to swap saints. At 03:00 on 6 December it held 39 Sinterklaas songs and 26 Christmas songs. At 03:00 on 7 December: 1 and 63." }}

## What the data shows

In the US, Mariah Carey's *All I Want for Christmas Is You* went to number one on Apple Music in the night after Thanksgiving: the 09:00 snapshot on Friday 27 November, Amsterdam time, 3 in the morning in New York. Germany followed that evening, also with Mariah. The UK went for Wham!'s *Last Christmas* on Saturday 28 November.

The Netherlands didn't move. Until 5 December the Dutch chart mostly had between 7 and 20 Christmas songs, with one short bump to 32 on the night of Sunday 29 November. The number one all that time was *Flower In A Hurricane*, from the Grand Theft Auto VI soundtrack. Then came *pakjesavond*, the evening of 5 December when Sinterklaas brings the presents. From the early evening, Sinterklaas songs flooded in, mostly children's sing-alongs, until there were 39 of them in the top 100. *Last Christmas* still took the number one spot that same evening, at the 21:00 snapshot.

The next evening, the Sinterklaas songs left as fast as they came, and the Christmas songs took their place. By the early hours of 7 December, 63 of the 100 most-played songs in the Netherlands were Christmas songs. Germany celebrates Nikolaus on 6 December too, but never had more than 2 Nikolaus songs in its top 100, and it hasn't dropped below 44 Christmas songs since 28 November.

{{ chart src="charts/timeline.js" data="data/timeline.csv" title="Christmas arrives in the Dutch chart the day after Sinterklaas" subtitle="Christmas songs (red) in Apple Music's top 100, every 3 hours, 23 November to 21 December 2026. Blue: Sinterklaas songs. Shaded: Sundays." source="Apple Music top 100 via Apple's RSS feed, saved by this repo's collector" note="Times are Amsterdam time. Hover or tap for each snapshot." size="wide" }}

The shading in the chart shows something else: Christmas is a weekend thing. In every country the count climbs on Saturday and Sunday and falls back on Monday. The highest Dutch reading so far came on the evening of Sunday 20 December: 75 of the top 100. The Sunday before it was 73, and from Tuesday to Friday in between it sat between 54 and 59. In Belgium the Sunday jump is bigger still: 41 Christmas songs on the evening of 20 December, against 13 to 17 on a normal weekday.

## Who gets the top spot

Once Christmas takes over, it doesn't share. Between 1 and 21 December, Mariah Carey was number one in every one of 158 German snapshots, and Wham! in every one of 157 British ones. In the US, Mariah held the top spot in 153 of 156.

{{ chart src="charts/number-one.js" data="data/number-one.csv" title="Mariah Carey owns the US and Germany, Wham! owns the UK" subtitle="The number one song in Apple Music's top 100 at each snapshot, 23 November to 21 December 2026." source="Apple Music top 100 via Apple's RSS feed, saved by this repo's collector" note="Times are Amsterdam time. Hover or tap for the song." size="wide" }}

The Netherlands took longer to choose. After *pakjesavond*, Wham! held the top spot for about three days (25 snapshots). Then Mariah took over, and she has kept it ever since (95 snapshots). Belgium hardly joins in at all: the rap song *Dedans* by L2B was number one in 113 of the 154 December snapshots. Belgium's chart is full of French-language rap, and it never had more than 41 Christmas songs in the top 100.

## The unexpected part

Two things surprised me.

**Germany still makes new Christmas songs.** On the night of 21 December, 73 of Germany's top 100 were Christmas songs, and 15 of those were released in 2020 or later. Several are by artists based in Germany: Rea Garvey, with two songs dated 2026, Sarah Connor, Joy Denalane and Tokio Hotel. This month the German chart also had a German-language classic, Rolf Zuckowski's *In der Weihnachtsbäckerei*. The Dutch chart has only 5 Christmas songs from 2020 or later, and the British one 9, and in December the Dutch top 100 hasn't had a single Christmas song in Dutch. The Dutch sing to Sinterklaas in Dutch and to Christmas in English.

{{ chart src="charts/age.js" data="data/age.csv" title="Germany's Christmas chart is the youngest" subtitle="Christmas songs in Apple Music's top 100 just after midnight on 22 December 2026, by year of release in Apple's catalogue." source="Apple Music top 100 via Apple's RSS feed, saved by this repo's collector" note="Apple gives the date of the release in its store. For a reissue or compilation that is later than the song's first release, so 'before 2000' is a minimum." }}

**The song everyone plays is the one nobody looks up.** Shazam counts people who hold up their phone to find out what's playing, in a shop, a café or a video. Mariah Carey is the most-played Christmas song in four of the five countries, but on Shazam she sits much lower, between 11th and 31st. The most-Shazamed Christmas song in the Netherlands, Belgium and Germany is Sia's *Snowman*, from 2017. In all 85 Shazam charts I saved from 5 to 21 December (17 days, five countries), *Snowman* ranked above *All I Want for Christmas Is You*. Shazam's charts cover the past 7 days, so these overlap, but the ranking never flipped.

| Country | Most played on Apple Music (place on Shazam) | Most Shazamed (place on Shazam) |
| --- | --- | --- |
| Netherlands | Mariah Carey, *All I Want for Christmas Is You* (17) | Sia, *Snowman* (4) |
| Belgium | Mariah Carey, *All I Want for Christmas Is You* (31) | Sia, *Snowman* (9) |
| Germany | Mariah Carey, *All I Want for Christmas Is You* (28) | Sia, *Snowman* (5) |
| UK | Wham!, *Last Christmas* (21) | Elton John, *Step into Christmas* (4) |
| US | Mariah Carey, *All I Want for Christmas Is You* (11) | Wham!, *Last Christmas* (6) |

*Apple Music: the snapshot just after midnight on 22 December (Amsterdam time). Shazam: the chart dated 21 December, which covers the 7 days before it.*

## What the data can't tell you

| Limit | What it means here |
| --- | --- |
| Apple Music isn't everyone | These charts count Apple Music listeners only. Spotify is the bigger service in Europe, and its listeners may play different songs. |
| A rolling chart | Apple doesn't say how its top 100 is calculated or over what period. It changes several times a day, so a snapshot shows what was played in the hours before it. The times of the shifts are when I saw them, not when people pressed play. |
| What counts as a Christmas song | I counted songs whose title says Christmas, Santa, snow, sleigh and so on, plus a short list of Christmas songs whose title doesn't (*Fairytale of New York*, *Stop the Cavalry*). Songs that are only linked to Christmas by tradition or an advert, like *The Power of Love* or *Stay Another Day*, don't count. The full list is in [christmas-songs.csv](data/christmas-songs.csv). |
| Release years are approximate | Apple's release date is for the version in its store. Old songs on new compilations look younger than they are. |
| One season | I only have this year, so I can't say whether Christmas arrives later or earlier than it used to. |

## How I did it

A small collector in this repository saves Apple's public RSS feed of the top 100 songs on Apple Music every 3 hours for the Netherlands, Belgium, Germany, the UK and the US, and Shazam's top 200 for the same countries every day. I used every complete snapshot from 23 November to 21 December 2026: 1,081 Apple Music charts and 145 Shazam charts.

For each snapshot I counted the Christmas songs and the Sinterklaas and Sankt Nikolaus songs, and noted the number one. For the age comparison I used the year Apple gives for each release. To compare countries, I matched songs by first artist and title, ignoring version notes such as "(Remastered)".

The collector is in [`src/unexpected_signals`](https://github.com/jawdat-rana/unexpected-signals/tree/main/src/unexpected_signals) and the analysis in [`analysis/christmas-charts/prepare.py`](https://github.com/jawdat-rana/unexpected-signals/blob/main/analysis/christmas-charts/prepare.py). The data behind each chart is linked below it.
