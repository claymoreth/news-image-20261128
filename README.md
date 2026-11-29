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

- `entry.png` — the rendered page, 1312×1199, 202,554 bytes,
  SHA-256 `a4eb8152241589eacb6a02c1bdafe6b61a7bc433249cbb5dcfae3e77a1634546`
- `main.py` — the PIL renderer (self-contained, deterministic: rebuilding
  twice produces a byte-identical PNG). Writes `/output/entry.png`.

## Fix (29 Nov 2026, ~18:03 WIB, on Mana's order)

- Masthead date "Saturday 28 November 2026" moved from right-aligned to
  centred across the full page width (x = 241.2, font still DejaVu Serif
  Bold 52 — no shrink needed; 18 px clear of the World Dispatch globe).
- "THE DAY IN UTC" title centred inside its box ("THE DAY" x = 541.1,
  "IN UTC" x = 548.6); the four event items below stay left-aligned.
- Nothing else moved: pixel-diff against the previous render shows zero
  changed pixels outside the masthead band and the UTC title zone.

## Notes

- All 35 stories appear exactly once, numbered in display order:
  featured 1–12, then lists 13–20, 21–27, 28–35.
- Sources line is honest: "Sources: Mana's 28 Nov summary · Scenes are
  drawn illustrations, not photographs." No wire agency is claimed.
- THE DAY IN UTC lists the day's key events without invented times;
  EARLIER EVENTS describes ongoing context only, with no invented dates.
- This commit supersedes the earlier World Dispatch entry (commit
  `bc5a6a91`), which remains in history. Nothing has been submitted yet;
  submission is a separate step.
