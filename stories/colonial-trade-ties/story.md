Ask a Dutch person about Indonesia and you hear history: the Indies, the war of independence, a grandparent's stories. Ask a Portuguese person about Brazil and Angola and you hear the same, plus a language. But history is not trade. So I asked the numbers: do the Netherlands and Portugal still sell to, and buy from, the places they once ruled, more than a country with no such past would?

{{ signal value="0.2× vs 4.0×" label="How much of its exports go to its former colonies, compared with a neutral exporter. The Netherlands: one fifth. Portugal: four times. Both in 2020." }}

## How to measure an echo

Trade depends on size and distance, so "how many dollars" tells you little. I used a simpler yardstick, an intensity index. Take the share of a country's exports that goes to a group of partners. Divide it by those partners' share of everyone else's imports. A score of 1× means the country trades with them just as a neutral exporter would. Above 1× the old ties still pull. Below 1×, they have gone.

The data is the CEPII Gravity database, which carries the reconciled BACI trade flows for 2000 to 2020. Goods only. I wrote the lists of colonies by hand (see the method), because CEPII's own colonial flag leaves out Indonesia.

{{ chart src="charts/groups.js" data="data/group_intensity.csv" title="Portugal and France still sell to their old colonies. The Netherlands, Britain and Spain don't." subtitle="Exports to all of a country's former colonies, as a multiple of a neutral share, 2000 to 2020. Log scale. Dashed line: 1×." source="CEPII Gravity V202211 / BACI; own calculation" note="Hover for the shares behind each number." size="stage" alt="Line chart of how much each of five European countries exports to its former colonies compared with a neutral share" }}

France shows the echo fading: from 4.5× in 2000 to 1.5× in 2020, as its former colonies' share of everyone else's imports went from 0.8% to 2.4% and France's own share of exports to them stayed near 3.5%. Portugal went the other way and peaked at 5.2× in 2010, during Angola's oil boom. In 2014 Portugal sold Angola $4.2 billion of goods.

## The Dutch case: Indonesia is just another country in Asia

In 2020 the Netherlands sold Indonesia $893 million of goods, about 0.17% of all Dutch exports. A neutral exporter would send 0.89%, since Indonesia takes that share of the rest of the world's imports. That makes 0.2×.

That is not a Dutch quirk about Indonesia. It is what the Netherlands sells to every Asian market:

| Partner | Dutch exports, 2020 | × a neutral share |
| --- | --- | --- |
| **Indonesia** (Dutch colony until 1949) | $893 M | **0.20×** |
| India | $2,447 M | 0.20× |
| Malaysia | $1,205 M | 0.19× |
| Thailand | $1,026 M | 0.16× |
| Philippines | $588 M | 0.17× |
| Vietnam | $1,093 M | 0.13× |

Indonesia sits exactly where its Asian neighbours do. If the empire still pulled, it would sit above them. Dutch purchases from Indonesia are $3.2 billion, 0.54× a neutral share: higher, but still below neutral. Suriname is the one Dutch exception, at 7.2× on exports, but that is $204 million, less than a quarter of the Indonesia flow.

## The Portuguese case: Brazil has an echo, Africa has a megaphone

In 2020 Portugal sold Brazil $837 million, 1.4× a neutral share. Next to Mexico (0.2×), Colombia (0.4×), Chile (0.6×) or Argentina (0.5×) that is a clear lead, and it is a lead 197 years after Brazil's independence. Language and a large Brazilian community in Portugal are the obvious suspects, though this data can't say which does the work.

The real surprise is Africa. Portugal's six African and island former colonies together take 4.3% of its exports, against 1.1% for a neutral share. Angola alone is $996 million, 42× neutral, because Angola is a tiny slice of the world's imports but a big slice of Portugal's. Cabo Verde, with half a million inhabitants, takes $449 million of Portuguese goods: 177×.

{{ chart src="charts/pairs.js" data="data/pair_intensity.csv" title="The Dutch colonies faded. Most Portuguese ones did not." subtitle="Trade with each former colony as a multiple of a neutral share, 2000 to 2020. Solid line: what the colonizer sells to it. Dashed: what it buys. Log scale. Faint dashed line: 1×." source="CEPII Gravity V202211 / BACI; own calculation" note="Hover a panel for the dollar amounts. Missing years mean no reported trade." size="stage" alt="Eight small charts, one per former Dutch or Portuguese colony, showing how trade with it has changed since 2000" }}

## The unexpected part: the echo is not about how long ago

You might guess that empires fade with time, so the echo should shrink as independence recedes. The chart below says otherwise. Brazil has been independent for two centuries and still shows an echo. Cabo Verde and Guinea-Bissau, independent for less than 50 years, show a huge one. Britain left India and Pakistan in 1947 and sells each of them well under a neutral share (0.5× and 0.6×). France left Tunisia and Morocco in 1956 and is still far above.

{{ chart src="charts/fade.js" data="data/fade.csv" title="Years since independence doesn't predict who still trades" subtitle="Each dot is one colony of the Netherlands, Portugal, France, Britain or Spain; average of 2018 to 2020. Hover a dot for its name." source="CEPII Gravity V202211 / BACI; own calculation. Colony lists compiled by hand." note="Switch between what the colonizer sells and what it buys." size="stage" alt="Scatter of trade intensity against years since independence for 30 former colonies" }}

What the echoes have in common is not age. Language and, for the African ones, a currency link (Cabo Verde's escudo has been tied to the euro, and before that to Portugal's escudo) and one colonizer that kept its institutions and its people in place are better guesses. I haven't tested these, so treat them as guesses.

## What the data can't tell you

- **Goods only.** Services, investment and tourism are not in BACI. The Netherlands is a large investor in Indonesia and these flows do not show up here.
- **The index doesn't control for distance or size.** It compares to a neutral share of imports, not to what a gravity model would predict. As a check I fitted a standard gravity regression (PPML on log GDP, distance, common language, contiguity and EU membership) on the pairs. After those controls, colonial pairs trade only 1.0× as much in 2019 (95% range 0.7 to 1.5), and 1.25× in 2000 (0.9 to 1.7). In other words, once you account for distance and language the average colonial link is not clearly different from nothing. That regression has no country fixed effects and the control group still contains other former colonies I didn't list, so I wouldn't lean on it.
- **The Netherlands is a hub.** Rotterdam re-exports a great deal of goods, and most of them go to Germany and Belgium. That makes every distant partner look small. This is why I compared Indonesia with other Asian markets and not only with 1×.
- **Missing pairs.** BACI doesn't report every tiny flow. A pair with no reported trade is left out, which flatters small partners like São Tomé and Príncipe. The 2020 numbers for the smallest partners are only a few tens of millions of dollars.
- **Who counts as a colony** is a judgement. Independence years are for the state, not the end of colonial ties. Spain's Latin American list and the UK's include only well-known cases, not every territory.

## How I did it

I downloaded the CEPII Gravity database (V202211, 1.2 GB), kept the years 2000 to 2020 and the trade flows in BACI, and removed pairs for countries that didn't exist in a given year. For each colonizer and each of its former colonies I computed the share of its exports (or imports) that go to the colony and divided by the colony's share of the goods imports of every other country except the colonizer. All the code is in the repository.

One thing I did find along the way: CEPII's own `col_dep_ever` flag, which says whether a pair was ever in a colonial relationship, is `0` for the Netherlands and Indonesia, and for Belgium and Congo. It also marks Luxembourg and South Africa as Dutch colonies and the USA as Spanish. So the colony lists are mine: the Netherlands (Indonesia 1949, Suriname 1975), Portugal (Brazil 1822, Angola, Mozambique, Cabo Verde and São Tomé and Príncipe 1975, Guinea-Bissau 1974), and a shorter list for Britain, France and Spain. They are in `analysis/colonial-trade/prepare.py` and anyone can change them and rerun.

The visual style, dark and dense with many small panels, is inspired by [Alexander Yanouski's X-Files writers project](https://yanouski.com/projects/xfiles-writers/). The charts are built with [D3](https://d3js.org/).
