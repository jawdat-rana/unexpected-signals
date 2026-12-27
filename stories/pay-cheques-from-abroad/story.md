There's an old line in Pakistan that the country's biggest export is its people. It's meant as a joke about the millions who work in Riyadh, Dubai and Birmingham and send money home. In 2025 the joke became almost literally true. Pakistanis abroad sent home $40.5 billion. Everything Pakistan sold to the rest of the world, goods and services together, came to $40.6 billion. That's $160 million short of a tie, and the closest the two have been in the World Bank's figures, which go back to 1990.

Pakistan isn't the extreme case. I went through the World Bank's figures for every low- and middle-income country to find the ones that live most on pay cheques earned somewhere else.

{{ signal value="58%" label="In Tajikistan, the money migrants sent home in 2025 was worth 58% of the whole economy. Four out of five Tajik emigrants live in one country: Russia." }}

## Where the money from abroad matters most

{{ chart src="charts/dependence.js" data="data/dependence.csv" title="In Tajikistan, Tonga and Nepal, money from migrants is worth a third of the economy or more" subtitle="Personal remittances received as a share of GDP, low- and middle-income countries, latest year 2023–2025" source="World Bank, World Development Indicators; own analysis" note="Red: remittances are larger than all of the country's exports of goods and services. Hover or tap a bar for the numbers." }}

Remittances are the money migrants send to their families, plus the wages of people who work across a border but live at home. For most countries they're a footnote. For these twenty they're one of the main ways money comes in at all.

In seven of them, migrants bring in more than everything the country exports:

| Country | Year | Remittances | Share of GDP | Compared with all exports |
| --- | --- | --- | --- | --- |
| Tajikistan | 2025 | $10.2bn | 58% | 4.8 times |
| Haiti | 2024 | $4.1bn | 17% | 4.8 times |
| Nepal | 2025 | $14.7bn | 32% | 3.3 times |
| Tonga | 2025 | $0.27bn | 39% | 2.3 times |
| Comoros | 2023 | $0.31bn | 21% | 2.1 times |
| Guatemala | 2025 | $25.7bn | 21% | 1.3 times |
| Honduras | 2025 | $11.9bn | 30% | 1.1 times |

Taken together, migrants sent $730 billion to low- and middle-income countries in 2025, the World Bank's figures show. That's more than all foreign direct investment into those countries ($494 billion), and it has been every year since 2022. Even without China, which takes a large share of that investment, remittances come out ahead. In 2023, the latest year with aid figures, migrants sent home $610 billion, 2.4 times the $252 billion those countries received in development aid.

## One door

{{ chart src="charts/one-door.js" data="data/dependence.csv" title="Many of these countries depend on one country's job market" subtitle="Share of people born in the country and living abroad who live in its single largest destination, 2024, for the 20 countries in the first chart" source="UN DESA, International Migrant Stock 2024; own analysis" note="Red: the United States. Blue: Russia. Kosovo isn't in the UN data." }}

The money doesn't come from "abroad" in general. It mostly comes from one place. Ninety-six percent of emigrants from Lesotho live in South Africa. Eighty-nine percent of Guatemalans abroad live in the United States, and so do 86% of Salvadorans. Eighty-one percent of Tajiks abroad live in Russia.

That makes these economies hostage to someone else's politics. Guatemala received a record $25.5 billion in 2025, 19% more than the year before, according to its central bank. Local reports put part of the rise down to migrants sending their savings home for fear of deportation. Since 1 January 2026 the United States has charged a 1% tax on remittances sent in cash. In Tajikistan, remittances rose by half in 2025, measured in dollars, helped by a stronger rouble. When Russia's economy slows, or it tightens the rules for migrant workers, Tajik families feel it first.

## The unexpected part

**The countries that live on remittances aren't the ones that everyone leaves.** You might expect the poorest countries to send the most people abroad. They send the fewest. Leaving costs money: a visa, a recruiter, a ticket, months without income. So in the poorest countries, few can afford to go.

{{ chart src="charts/hump.js" data="data/hump.csv" title="The poorest countries send the fewest people abroad" subtitle="Share of people born in each country who live abroad, 2024, against GDP per head, 2024. Countries with at least 1 million people; dot size shows population." source="UN DESA, International Migrant Stock 2024 and World Population Prospects 2024; World Bank, World Development Indicators; own analysis" note="Red line: the median for each income band. Triangles: countries above 25%, such as Palestine, Bosnia, Jamaica and Albania. Hover or tap for a country." size="wide" }}

In countries where people earn less than $2,500 a year (at local prices), the typical country has about 2% of its people abroad. The share climbs, unevenly, with income, to a median of 8% in countries at $20,000 to $40,000 a head, such as Bosnia, Albania and Armenia, and falls again in rich countries. Economists call it the migration hump.

Pakistan sits on the low side of it. Only 2.7% of people born in Pakistan live abroad, which puts it 106th out of 151 countries. India has the largest diaspora in the world, 18.5 million people, and that's still only 1.3% of everyone born there. What makes remittances look so large in Pakistan is less the number of people who leave than how little the country sells abroad: its exports are about a tenth of its economy. Its remittances are about the same size.

So "dependence" on remittances has two sides. Money comes in from people who left, often to one rich neighbour. And not much comes in from anything else.

## What the data can't tell you

- **Money sent outside the banks.** Remittances sent through informal channels, such as hawala or cash carried home, aren't counted. In countries such as Pakistan, Nepal and Tajikistan this is thought to be a lot of money, so the true figures are probably higher.
- **Seasonal and undocumented workers.** The UN's migrant counts rely on censuses and registers in the destination countries. Workers who come and go each season, as many Tajiks in Russia do, or who aren't registered, are often missed. Tajikistan's share abroad is almost certainly higher than the 4.6% the UN data gives.
- **Refugees and workers together.** The UN counts everyone born in one country and living in another. That includes refugees, which is why Palestine, Ukraine and Afghanistan have high shares abroad. This story is about people who left to work, and the data can't separate the two.
- **Age.** I started out wanting to show that it's mostly young people who leave. The UN doesn't publish emigrants by age for each country of origin, so I can't show that.
- **New numbers.** The 2025 figures are the World Bank's first estimates and may be revised. Where 2025 wasn't available I used 2024 or 2023, and the year is shown for every country.

## How I did it

Remittances are the World Bank's "personal remittances, received": personal transfers plus compensation of employees. I compared them with GDP and with exports of goods and services in the same year, the latest between 2023 and 2025 that has all three, for the countries the World Bank classes as low or middle income. The share of people abroad is the UN's count of people born in a country and living elsewhere in 2024, divided by that number plus the population living at home. The largest destination is the country with the most of them.

The code is in [`analysis/youth-migration`](https://github.com/jawdat-rana/unexpected-signals/tree/main/analysis/youth-migration). The World Bank data is CC BY 4.0; the UN data may be reused with attribution.
