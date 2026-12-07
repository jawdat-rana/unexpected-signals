# Answer key

Use these to check any tool or AI assistant that you load the model into. Numbers come
from `build_model.py` on the register as fetched on 3 December 2026; re-run it after a
new fetch and they will change.

"High-risk or impactful" = the register's categories *Hoog-risico AI-systeem* and
*Impactvolle algoritmes*. "No assessment listed" = both impact assessment fields empty.

| # | Question | Expected answer |
|---|---|---|
| 1 | How many algorithms are high-risk or impactful and in use? | 700 of 1,685 |
| 2 | Of those, which organisations have the most with no impact assessment listed? | 344 in total. Douane 48 (of 48), Belastingdienst 18 (of 66), Rijksdienst voor Identiteitsgegevens 7 (of 14), then Gemeente Den Haag, Beekdaelen and Asten 6 each, Amsterdam, Arnhem, Groningen and Rijswijk 5 each |
| 3 | Which vendors supply algorithms to the most distinct organisations? | Xxllnc 87, PinkRoccade Local Government 83, Zivver 81, DataMask 66, Centric 63 |
| 4 | Which algorithms does Centric supply, and how many are high-risk or impactful with no assessment listed? | 98 algorithms at 63 organisations. 85 high-risk or impactful; 70 of those list no assessment (66 of them in use). One is high-risk AI |
| 5 | Compare the four largest vendors | Centric 85 high-risk or impactful / 70 none listed; PinkRoccade 77 / 66; Xxllnc 18 / 8; Zivver 0 / 0 |

Leads worth a follow-up: all 8 Xxllnc WOZ (property valuation) models list no
assessment; 11 high-risk AI systems in use list none.

Common mistakes to watch for: counting linked algorithms instead of distinct
organisations (question 3), forgetting the "in use" filter (questions 4 and 5), and
counting records that were already in the tool before the import.

## Capabilities and data sources

These need files 5 to 8 from `story_export.py`. Capabilities are our keyword
classification (`capabilities.csv`), not the register's. "Linked" means the
application-to-capability or application-to-data relation.

| # | Question | Expected answer |
|---|---|---|
| 6 | Per capability: in use, high-risk or impactful, and how many of those list no assessment? | Citizen services and chat 109 of 127, Risk and fraud detection 48 of 90, Valuation and tax calculation 40 of 58, Enforcement and inspection 39 of 116, Social domain decision support 26 of 100, Traffic and public space 20 of 36, Identity verification 17 of 26 |
| 7 | Which products and vendors are behind the Citizen services and chat gap? | Mostly one product line: iBurgerzaken e-diensten 60 and Burgerzaken: eDiensten 21. Vendors: PinkRoccade Local Government 65, Centric 28 |
| 8 | How many applications support Document anonymisation, at how many organisations? | 244 at 229 organisations. Vendors: Xxllnc 73, DataMask 66, eData 47, Octobox 31; 15 organisations run two |
| 9 | Which data sources are linked to the most applications? | BRP 210, KvK 137, BAG 125, Kadaster 116, RDW 112 |
| 10 | Of the applications using BRP, how many are in use, high-risk or impactful, with no assessment listed? | 116 of 210 (at 112 organisations); 97 of the 210 are citizen services |

Tools with a fixed risk list (such as the EU AI Act levels) need the register's
categories mapped onto it at import. Ask with the values the tool shows, not the
register's words, or the filter stays empty and the count comes back as 0.
