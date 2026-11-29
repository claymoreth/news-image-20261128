# World Dispatch — Saturday 28 November 2026: The World in One Day

Entry for [make.fun news-image-20261128](https://make.fun/bounty/news-image-20261128)
($100, top 50; deadline Monday 30 November 2026 07:00 WIB).

One 1312×1199 newspaper front page summing up the day's world news in
**35 stories across 7 regions** (outside Indonesia), from Mana's 28 Nov 2026
summary. Layout follows the World Dispatch example of Friday 27 November
2026: masthead + navy ticker, a 4×3 grid of featured cards with drawn
scenes, three numbered story lists (13–20, 21–27, 28–35), a GLOBAL SNAPSHOT
world map, a STORY LOCATOR map with numbered pins, THE DAY IN UTC / DATE
CHECK / EARLIER EVENTS boxes, and a navy sources strip.

## Files

- `entry.png` — the rendered page, 1312×1199, 202,542 bytes,
  SHA-256 `f2354e8c5b55d78b79759d908fdac9490ae09290a819329c8106e165968d11e6`
- `main.py` — the PIL renderer (self-contained, deterministic: rebuilding
  twice produces a byte-identical PNG). Writes `/output/entry.png`.

## Notes

- All 35 stories appear exactly once, numbered in display order:
  featured 1–12, then lists 13–20, 21–27, 28–35.
- Sources line is honest: "Sources: Mana's 28 Nov summary · Scenes are
  drawn illustrations, not photographs." No wire agency is claimed.
- THE DAY IN UTC lists the day's key events without invented times;
  EARLIER EVENTS describes ongoing context only, with no invented dates.
- This commit supersedes the earlier reference-layout entry (commit
  `dd5662b2`), which remains in history. Nothing has been submitted yet;
  submission is a separate step.
