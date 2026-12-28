In Dubai or Doha, the person next to you in the lift is probably not a citizen. In Amsterdam, Copenhagen or Chicago, they probably are. How big is that gap, and does the Gulf's crowd of passports really make it the most diverse place on earth?

The first half is true, and larger than most people picture. The second needs an asterisk.

{{ signal value="9 in 10" label="In Qatar's 2020 census, 91% of residents aged 15 and over were not Qatari. The UN's model puts Qatar's foreign-born share at only 77%." }}

## Out of 100 residents

{{ chart src="charts/grid.js" data="data/foreign_born.csv" title="In six Gulf states and Australia the foreign share is far above Europe's and America's" subtitle="Share of residents who are non-citizens (Kuwait, Bahrain, Oman, Saudi Arabia) or were born abroad (all others), 2020–2024" source="UN DESA International Migrant Stock 2024 and World Population Prospects 2024; national statistics for Gulf citizen counts; own analysis" note="Citizens are counted where a country publishes the number. Qatar's figure is from its 2020 census and covers adults only. The UAE publishes no split, so the UN estimate is shown. Hover or tap a grid for the basis." }}

Two different yardsticks sit side by side here, and it matters which is which. In Kuwait, Bahrain, Oman and Saudi Arabia, the share of non-citizens counted by the statistics office and the UN's foreign-born estimate land within about one point of each other (Kuwait 68.5% against 67.3%, Bahrain 52.6% against 52.3%, Oman 43.3% against 43.2%). That suggests the UN is effectively using nationality for the Gulf.

Qatar and the UAE are different, and the gap is the interesting part. Qatar's 2020 census counted 208,486 Qataris and 2,188,318 non-Qataris aged 15 or over, so 91% of adults are foreigners. The UN's estimate for the same country is 77%, fourteen points lower. Qatari families are young, so the share among all ages will be a bit lower than 91%, but nowhere near 77%. The census doesn't publish children by nationality in the data I could reach.

The UAE has no census to check against. It doesn't publish a population split by nationality at all, and the UN's 74% is a model. Given how far off the same model is in Qatar, I'd treat 74% as a floor, but that's an inference, not a measurement.

## The kids born there

A foreign-born count misses a group you'll know if you've lived in these places: children born in the country to foreign parents. How they're counted decides the story.

In the Gulf, citizenship follows the parents. A child born in Dubai to Pakistani parents is Pakistani, with a residence visa that depends on the parent's job. So the nationality figures above include them as non-citizens, but a count by country of birth would not. The Gulf states don't publish how many such children there are.

In the Netherlands the same children are visible. On 1 January 2026, 3.12 million of 18.13 million residents (17%) were born abroad. Another 987,000 were born in the Netherlands to two parents born abroad, and 1.16 million to one. Counting them as well, roughly 28% of the Dutch population has a migration background, and most of the extra people are not foreigners at all. Many have Dutch passports.

The USA is the opposite case: nearly everyone born there is a citizen, whatever their parents' papers, so a count of non-citizens would be much smaller than the 15% born abroad shown here.

## Diverse, or just mixed?

{{ chart src="charts/origin.js" data="data/foreign_born.csv" title="One country supplies about two fifths of the foreign-born in the UAE and Bahrain" subtitle="Share of foreign-born residents from the single largest origin country, UN estimates, 2024" source="UN DESA International Migrant Stock 2024; own analysis" note="Gulf origin detail is partly modelled by the UN, so read the shares as approximate." }}

The Gulf is crowded with passports, but narrowly sourced. India alone accounts for 40% of the UAE's foreign-born and 39% in Bahrain; India, Bangladesh, Pakistan and Egypt together make up about three quarters of the UAE's. In the Netherlands the largest single origin, Türkiye, is 7%, and in Denmark, Poland is 6%. The USA is in between, with Mexico at 22%.

So if "diverse" means how many different origins you meet, a Dutch tram may beat a Dubai metro. If it means how few of the people around you share your passport, Dubai wins easily. Both are real; they're different things.

## What the data can't tell you

- The UN counts people by country of birth for most countries, and by citizenship where that's all a country publishes. The Gulf rows lean on the second. I've said which is which on each chart, but they aren't strictly comparable.
- The UAE publishes no nationality split, so its bar is the UN's model, which looks too low. Qatar's 91% covers only people aged 15 and over.
- Origin detail for Gulf destinations is partly modelled, so the top-origin shares are approximate.
- Only the Netherlands has the second-generation figure here. Citizenship and birthplace give different answers, as Finland shows: many people of Russian or Estonian background there hold Finnish passports, so they vanish from a count of foreign citizens.

## How I did it

The UN DESA migrant stock (destination by origin, 2024) and World Population Prospects 2024 give the foreign-born share and the top origins. Citizen counts come from the Gulf states' own statistics where available, via the Gulf Labour Markets and Migration programme and national censuses. Dutch second-generation figures come from CBS table 85384NED. The code is in `analysis/foreign-born`; the chart data in this story's `data` folder.
