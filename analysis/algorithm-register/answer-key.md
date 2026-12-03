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
