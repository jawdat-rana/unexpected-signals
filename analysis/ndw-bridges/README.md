# NDW bridge openings

Planned bridge openings from NDW's open data feed (CC0), collected by
`src/unexpected_signals` onto the `data` branch.

```bash
git fetch origin data
git worktree add data-branch origin/data
python analysis/ndw-bridges/prepare.py data-branch/data   # writes stories/canal-bridges/data/*.csv
```

The planned openings repeat almost exactly from one weekday to the next, so
they work as a timetable of slots, not confirmed openings.

## What Botlekbrug openings cost drivers

`botlek.py` lines up the Botlekbrug's live openings with the two traffic
sensors on its lanes (kept since 27 November 2026), measures how long the road
is shut and estimates vehicles stopped and hours lost. It writes
`stories/botlekbrug-cost/data/*.csv`.

```bash
python analysis/ndw-bridges/botlek.py data-branch/data 2026-11-28 2026-12-17
```
