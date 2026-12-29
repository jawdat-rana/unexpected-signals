In Dubai or Doha, the person next to you in the lift is probably not a citizen. In Amsterdam, Copenhagen or Chicago, they probably are. How big is that gap, and does the Gulf's crowd of passports really make it the most diverse place on earth?

The first half is true, and larger than most people picture. The second needs an asterisk.

{{ signal value="3 in 4" label="In Qatar and the UAE, about three of every four residents are foreign citizens, by the UN's 2024 estimates. Qatar's 2020 census found that 91% of adults were not Qatari." }}

## Out of 100 residents

{{ chart src="charts/grid.js" data="data/foreign_born.csv" title="In the Gulf states the foreign share is far above Europe's and America's" subtitle="Share of residents who are foreign citizens (Gulf states) or were born abroad (all others), 2024 estimates" source="UN DESA International Migrant Stock 2024 and World Population Prospects 2024; own analysis" note="The UN counts foreign citizens for the six Gulf states and people born abroad for the others. Hover or tap a grid for the basis and for national statistics where they exist." }}

Two different yardsticks sit side by side here, and it matters which is which. For all six Gulf states the UN counts foreign citizens, because that is what their statistics offices publish. For the Netherlands, Denmark, the USA and Australia it counts people born abroad.

Where national statistics exist, they agree with the UN to within about a point: Kuwait's count of non-Kuwaitis is 68.5% against the UN's 67.3%, Bahrain 52.6% against 52.3%, Oman 43.3% against 43.2%, Saudi Arabia 41.6% against 40.3%.

Qatar is a harder comparison. Its 2020 census counted 208,486 Qataris and 2,188,318 non-Qataris aged 15 or over, so 91% of adults are foreigners. The UN's 77% is for all ages in 2024. The two don't contradict each other: Qatari families are young, so the share among children is lower, and the UN figure is a 2024 estimate and the census is from 2020. The UAE publishes no population split by nationality at all, so its 74% is the UN's model and I have nothing national to check it against.

## The kids born there

A count by birthplace misses a group you'll know if you've lived in these places: children born in the country to foreign parents. How they're counted decides the story.

In the Gulf, citizenship follows the parents. A child born in Dubai to Pakistani parents is Pakistani, with a residence visa that depends on the parent's job. So the nationality figures above include them as non-citizens, but a count by country of birth would not. The Gulf states don't publish how many such children there are.

In the Netherlands the same children are visible, and the Netherlands shows how much the yardstick matters. On 1 January 2026, Statistics Netherlands counted 18.13 million residents:

- 9.3% (1.68 million) did not have Dutch nationality.
- 17.2% (3.12 million) were born abroad.
- 29.1% (5.27 million) were born abroad or had at least one parent born abroad. That adds 987,000 people born in the Netherlands to two foreign-born parents and 1.16 million born to one.

The same country, on the same day, is 9%, 17% or 29% "foreign" depending on the question. A Gulf-style nationality count would have put the Netherlands at 9%, not the 16% in the grid above (which uses the UN's 2024 birthplace figure).

The USA is the opposite case: nearly everyone born there is a citizen, whatever their parents' papers, so a count of non-citizens would be much smaller than the 15% born abroad shown here.

## Diverse, or just mixed?

{{ chart src="charts/origin.js" data="data/foreign_born.csv" title="One country supplies about two fifths of the foreign residents in the UAE and Bahrain" subtitle="Share of foreign residents from the single largest origin country, UN estimates, 2024" source="UN DESA International Migrant Stock 2024; own analysis" note="Citizenship in the Gulf, country of birth elsewhere. Gulf origin detail is partly modelled by the UN, so read the shares as approximate." }}

The Gulf is crowded with passports, but narrowly sourced. India alone accounts for 40% of the UAE's foreign residents and 39% in Bahrain; India, Bangladesh, Pakistan and Egypt together make up about three quarters of the UAE's. In the Netherlands the largest single origin, Türkiye, is 7%, and in Denmark, Poland is 6%. The USA is in between, with Mexico at 22%.

So if "diverse" means how many different origins you meet, a Dutch tram may beat a Dubai metro. If it means how few of the people around you share your passport, Dubai wins easily. Both are real; they're different things.

## What the data can't tell you

- The UN counts foreign citizens for the Gulf states and people born abroad for the rest. I've said which is which on each chart, but the two aren't strictly comparable.
- The UAE publishes no nationality split, so its figure is the UN's model. Qatar's 91% covers only people aged 15 and over.
- Origin detail for Gulf destinations is partly modelled, so the top-origin shares are approximate.
- Only the Netherlands has the second-generation figure here. Citizenship and birthplace give different answers, as Finland shows: many people of Russian or Estonian background there hold Finnish passports, so they vanish from a count of foreign citizens.

## How I did it

The UN DESA migrant stock (destination by origin, 2024) and World Population Prospects 2024 give the foreign share and the top origins. The UN counts foreign citizens for the Gulf states and people born abroad elsewhere, which its data-type column says for each country. National figures used as a cross-check come from the Gulf states' own statistics, via the Gulf Labour Markets and Migration programme and national censuses (Qatar: 2020 census, adults only). Dutch figures on nationality, birthplace and parents' birthplace come from Statistics Netherlands (CBS) tables 85524ENG and 85384NED, both for 1 January 2026. The code is in `analysis/foreign-born`; the chart data is in this story's `data` folder.
