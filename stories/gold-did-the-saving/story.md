One Jordanian dinar buys about five Qatari riyals. That doesn't make Jordan richer than Qatar. Both currencies are pegged to the US dollar, and the rate is a choice made decades ago. What makes a peg believable is what stands behind it: the foreign reserves a central bank can sell when people want dollars.

On that score Jordan has had a remarkable run. Its usable reserves rose from $20.3 billion at the end of 2024 to $25.4 billion a year later, the IMF says, or 8.6 months of imports. That is a big number for a country with no oil or gas. But one line in the IMF's report stands out: 80% of the increase came from "unrealized valuation gains from gold holdings".

Jordan didn't earn most of that $5 billion. The gold it already had in the vault got more expensive. So I asked whether this was a Jordanian quirk, or whether the whole world's reserves grew the same way.

{{ signal value="59%" label="of the $2 trillion rise in central bank reserves in 2025 came from gold they already owned getting more expensive. Buying gold added 2%." }}

## Where the extra $2 trillion came from

The IMF collects a monthly template of official reserves from central banks and governments. Most also report how much gold they hold, both in dollars and in ounces. With both, a year's change in reserves splits into three parts: the higher price of the gold held at the start, gold bought or sold during the year, and everything else.

{{ chart src="charts/split.js" data="data/split_2025.csv" title="Most of the rise in reserves was the gold price" subtitle="Change in official reserves between December 2024 and December 2025, 86 economies, US$" source="IMF, International Reserves and Foreign Currency Liquidity (IRFCL); own calculation" note="Gold is valued as each country reports it. Hover or tap a bar for its share." size="text" }}

The gold price went from about $2,650 an ounce in December 2024 to about $4,300 in December 2025, a rise of more than 60%. Central banks held roughly 30,000 tonnes between them, and that alone added $1.2 trillion to their reserves. The gold they bought during the year added $45 billion. Everything else, from export earnings to borrowing to interest on bonds, added $786 billion.

## Five countries where gold was the only reason reserves rose

For most countries the gold price made a good year look better. For some it hid a bad one.

{{ chart src="charts/countries.js" data="data/countries_2025.csv" title="In five countries, reserves rose only because gold did" subtitle="Change in reserves in 2025 as a share of end-2024 reserves: higher gold price (red) and everything else (grey). The dot is the net change. Emerging markets with at least $2 billion in reserves where gold added 2% or more." source="IMF IRFCL; own calculation" note="Countries in bold had falling reserves apart from gold. Euro members and dollarised economies are left out. Hover or tap a row for the amounts; the table has all 44 countries." size="wide" }}

Turkey is the clearest case. Its reserves grew by $28.8 billion in 2025, but the higher gold price added $41.8 billion. Without it, Turkey would have ended the year with less than it started. The same is true for Egypt (gold +$7.2 billion, reserves +$4.0 billion), the Philippines (+$7.2 billion against +$4.6 billion), Indonesia (+$4.4 billion against +$0.8 billion) and Angola.

None of this is accounting trickery. Gold is a real reserve asset, and a central bank can sell it or borrow against it. But gold that got more expensive is not the same as dollars earned from exports, tourists or workers abroad. It says nothing about whether the economy is bringing in more foreign currency than it spends.

Jordan is in better shape than that. Of its $4.5 billion rise in total reserves in 2025 (a slightly wider measure than the IMF's "usable" reserves), $4.0 billion was the gold price, $0.2 billion gold bought, and $0.4 billion everything else. The IMF says that without the gold gains, Jordan's reserves would still meet its adequacy benchmark. Gold made up 38% of Jordan's reserves at the end of 2025.

{{ chart src="charts/stack.js" data="data/jordan_monthly.csv" title="Jordan's gold did most of the growing" subtitle="Jordan's official reserves per month, gold (red) and everything else (grey), January 2024 to October 2026, US$ billion" source="IMF IRFCL" note="Hover or tap for the tonnes of gold held." size="wide" }}

## What paper brings, paper takes away

Gold didn't stop at the end of 2025. It went on to average more than $5,000 an ounce in February 2026, and then fell back to about $3,800 by November. Reserves followed.

{{ chart src="charts/world.js" data="data/world_monthly.csv" title="The gold in the world's reserves swelled, then shrank" subtitle="Value of the gold in official reserves per month, the 70 economies that reported every month from January 2024 to October 2026, US$ trillion" source="IMF IRFCL" note="The US and Saudi Arabia value their gold at old fixed prices, so their gold barely moves here. Hover or tap for the amounts, including all other reserves." size="wide" }}

The gold in these 70 countries' reserves went from $1.35 trillion in January 2024 to $3.52 trillion in February 2026, and was back down to $2.69 trillion by October. About $800 billion of reserves vanished in eight months, without anyone spending a dollar of it. Everything else barely moved.

That is the catch with a buffer made of gold. It is real, but its size depends on a price that fell by a quarter in nine months. A country that looks safely covered at the peak can look thinner at the trough, without anything happening in its own economy.

There is one more oddity. Not every country values its gold at the market price. The US still books its 8,134 tonnes at the old official price of $42.22 an ounce, or $11 billion; at the end-2025 market price they were worth more than $1.1 trillion. Saudi Arabia books its 323 tonnes at $41.68 an ounce, or $0.4 billion instead of about $45 billion. For them the gold boom doesn't show up in the reserve figures at all.

## What this can't tell you

| Limit | What it means here |
| --- | --- |
| "Everything else" is not all new money | It also includes valuation changes on currencies. The euro and other currencies gained against the dollar during 2025, which raised the dollar value of reserves held in them. The money that really came in is probably less than $786 billion. |
| Countries that report | 86 economies report gold value and volume to the IMF's monthly template. China and Russia are included; the UAE, Qatar and Kuwait are not. Four reporters that gave a gold value without a volume (Bosnia and Herzegovina, Finland, Rwanda, Slovenia) are left out. |
| End of month only | The split compares December with December. Gold bought during the year is valued at the December price. |
| Total, not "usable" reserves | Country reports sometimes use a narrower measure. Jordan's IMF figures ($20.3 billion to $25.4 billion) are usable reserves; my figures for Jordan ($21.9 billion to $26.5 billion) are total reserves. |
| Reserves aren't the whole buffer | Some governments keep their foreign assets in sovereign wealth funds instead of the central bank. Those don't count as reserves here. |

## How I did it

For each country I took official reserve assets, the dollar value of gold and the volume of gold in fine troy ounces from the IMF's International Reserves and Foreign Currency Liquidity data, monthly, for monetary authorities and central government. The gold price effect is the gold held in December 2024 times the change in that country's gold value per ounce to December 2025. Gold bought or sold is the change in ounces times the December 2025 value per ounce. Everything else is the change in total reserves minus the change in gold. Using each country's own value per ounce keeps the split consistent with what it reports, including countries that book gold at a fixed price. The euro-area total is left out, because the ECB and each member report separately.

The gold prices in the text are monthly averages from the World Bank's Pink Sheet. The Jordan figures from the IMF come from its fifth review of Jordan's Extended Fund Facility (2026). The code and data are in [`analysis/currency-reserves`](https://github.com/jawdat-rana/unexpected-signals/tree/main/analysis/currency-reserves).
