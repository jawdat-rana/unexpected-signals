When a country votes no at the UN General Assembly, everyone notices. When it doesn't turn up, almost no one does. But the empty seats are on the record too: next to every recorded vote, the UN lists the countries that didn't vote at all.

So I counted them. In the session that ended in September 2026, the Assembly held 192 recorded votes. On the average vote, 19 of its 193 seats were empty. That's one country in ten, missing on a decision the whole world is supposed to take together.

{{ signal value="500 of 500" label="Venezuela has missed every recorded General Assembly vote since January 2022. It lost its vote over unpaid UN dues and owes more than $115 million to get it back." }}

## One seat in ten

{{ chart src="charts/empty.js" data="data/empty_by_session.csv" title="On a typical UN vote, one seat in ten is empty" subtitle="Share of General Assembly seats left empty on the average recorded vote, per regular session, 1946–2025" source="UN Dag Hammarskjöld Library, General Assembly voting data; own analysis" note="Hover or tap a bar for the session's numbers." }}

The room has never been full. In the 1950s, with about 60 members, one to three seats were usually empty. The share grew with the membership and peaked in 2001–02, when 34 seats were empty on an average vote. Today it's 19, and for twenty years it has stayed between 13 and 21.

There are two ways to end up with an empty seat. A country can lose its vote, or it can keep its vote and not use it. The second is far more common.

## Barred: the countries that can't pay

Article 19 of the UN Charter is blunt. A member whose unpaid dues add up to two full years of contributions "shall have no vote in the General Assembly". Every January, the Secretary-General sends the Assembly a list. In January 2025 there were ten countries on it. Most owed small sums and paid within months: Congo needed $11,454 to get its vote back, Grenada $16,964. By September 2025 the list was down to four.

**Venezuela** is the exception. It lost its vote in January 2022, after its economy collapsed, and partly because US sanctions made it hard to move money through American banks. Since then it has missed all 500 recorded votes. To vote again, it would need to pay at least $115.6 million, the largest amount on the list by far.

**Afghanistan** is the other barred seat. It has missed every recorded vote since September 2024 and is still on the arrears list.

But together those two account for only two of the 19 empty seats. The other 17 belong to countries that could have voted.

## Allowed, and still absent

Article 19 has a second sentence. The Assembly can let a country vote anyway if it finds that "the failure to pay is due to conditions beyond the control of the Member". **São Tomé and Príncipe**, an island nation of about 230,000 people off the coast of Central Africa, has asked for that exemption again and again, and the Assembly has granted it. I checked the resolutions for 2014, 2016, 2024 and 2025: each time, São Tomé was allowed to keep its vote.

It hardly uses it. In the last four sessions, São Tomé missed 428 of 478 recorded votes, nine in ten. The Assembly keeps a seat open for it, and the seat stays empty.

{{ chart src="charts/seats.js" data="data/seats.csv" title="Some seats are empty because the country lost its vote. Most are empty for other reasons" subtitle="Share of recorded General Assembly votes each country missed, per session, 2015–2025" source="UN Dag Hammarskjöld Library, General Assembly voting data; Secretary-General's Article 19 letters; own analysis" note="Darker red: more votes missed. Hover or tap a cell for the numbers." size="wide" }}

**Bolivia** shows the same thing. It lost its vote in 2025, and on 14 October 2025 the Assembly let it vote again until September 2026. It then missed 151 of the session's 192 votes.

Other seats emptied when governments fell. **Syria** missed 1% of votes in 2023–24. After the Assad government fell in December 2024, it missed 55% in 2025–26. **Madagascar** missed 177 of 192 votes in the session that began a month before its military took power in October 2025. **Dominica**, **Nauru**, **South Sudan** and **Kiribati** each missed more than 70%. Dominica then lost its vote over unpaid dues in January 2026.

At the other end, 50 countries didn't miss a single vote. The Netherlands missed two.

## The votes people skip

Empty seats aren't spread evenly across votes either. Some resolutions come back every year, so I compared how many seats were empty on each.

{{ chart src="charts/topics.js" data="data/topics.csv" title="Countries turn up to vote on the Cuba embargo. They stay away from Crimea, Lebanon's peacekeepers and the Law of the Sea" subtitle="Empty seats on the average recorded vote on each resolution, 2015–2026, against a typical vote in the same sessions" source="UN Dag Hammarskjöld Library, General Assembly voting data; own analysis" note="Red: at least twice as many empty seats as a typical vote." }}

The yearly vote to end the US embargo on Cuba fills the room: on average, only three seats are empty. Votes on the right to food and on a moratorium on the death penalty come close. Then there are the votes where 45 to 62 seats sit empty: the situation in Afghanistan, the militarisation of Crimea, the report of the International Criminal Court, the budget of the UN force in Lebanon, and the Law of the Sea, the resolution Türkiye has voted against alone for decades ([part 2](../alone-against-the-world/)).

Part of this is timing. Some of these votes are held on their own, on days when small delegations are busy elsewhere. But the Cuba vote is held on its own too, and the room is full. An empty seat can be a choice: a way to avoid voting no against an ally, or yes against a neighbour, without having to explain an abstention.

## The unexpected part

**The empty seats almost never change the outcome, by design.** A General Assembly resolution needs a majority of the members "present and voting". An empty seat doesn't count for or against, so staying away is the one vote that can never decide anything. In 80 years, there have been 35 recorded votes where the empty seats outnumbered the winning margin. The most striking was in April 2008, on refugees from Abkhazia in Georgia: 14 yes, 11 no, 105 abstentions and 62 empty seats. A resolution that only 25 of 192 countries were willing to vote for or against passed anyway.

That makes Venezuela's case stranger. It lost its vote as a punishment, but on paper, losing your vote and not showing up have the same effect. São Tomé, which the Assembly spared, has missed nearly as many votes as Venezuela, which it didn't.

## What the data can't tell you

- **Why a seat was empty.** The UN records a "non-voting" member, nothing more. It can mean the delegation was out of the room, was in the room and didn't press the button, or had lost its vote. I matched the Article 19 cases to the Secretary-General's letters.
- **How big each delegation is.** Small island states often have a handful of diplomats in New York to cover every committee at once. That probably explains many absences, but the voting data doesn't include mission sizes.
- **Votes without a recorded vote.** Most resolutions are adopted without a vote, and some by a show of hands. Only recorded votes list each country, so only they are counted here.
- **Paragraph votes.** The dataset only has votes on whole resolutions.

## How I did it

The UN's Dag Hammarskjöld Library publishes every country's vote on every recorded General Assembly vote since 1946. A member marked as non-voting is an empty seat. The per-session numbers cover regular sessions only, from September to September. For the recurring resolutions I matched exact titles, from the 2015–16 session on, and compared each vote with the average for its session. Who was barred, and who was exempted, comes from the Secretary-General's Article 19 letters ([January 2025](https://digitallibrary.un.org/record/4071940), [September 2025](https://digitallibrary.un.org/record/4087751)), the Assembly's exemption resolutions ([2024](https://digitallibrary.un.org/record/4064022), [2025](https://digitallibrary.un.org/record/4091275)) and, for January 2026, [PassBlue's report](https://passblue.com/2026/02/03/us-myanmar-libya-congo-and-the-38-other-countries-that-owe-the-un-money/) of the Secretary-General's letter.

The code is in [`analysis/un-votes`](https://github.com/jawdat-rana/unexpected-signals/tree/main/analysis/un-votes). The UN data may be reused for non-commercial purposes with attribution.
