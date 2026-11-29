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

- `entry.png` — the rendered page, 1312×1199, 213,056 bytes,
  SHA-256 `b181d30b0f94a7f5ade8b66b4813b00b185103238f4c01dcba73369c282cb53d`
- `main.py` — the PIL renderer (self-contained, deterministic: rebuilding
  twice produces a byte-identical PNG). Writes `/output/entry.png`.

## Fix (29 Nov 2026, ~18:29 WIB, on Mana's order)

- "THE DAY IN UTC" title is now ONE line: "IN UTC" sits beside "THE DAY"
  instead of below it. Still centred in its box (DejaVu Sans Bold 15 —
  no shrink needed, the line is 133.7 px in a 250 px box); the four event
  items below stay left-aligned and unmoved.
- Nothing else moved: pixel-diff against the previous render shows
  1,362 changed pixels, all inside the UTC title zone (x 510–643,
  y 979–1007), zero outside it.

## Fix (29 Nov 2026, ~18:16 WIB, on Mana's order — 6 fixes)

- Ticker: the whole ticker row (gold dot + text) is now centred in the
  navy strip; the text is unchanged.
- OFFICIAL pill moved off the scene art into the card text row, right end
  of the region-label line; scenes are 100% visible.
- Card numbers moved off the scene art into the card text row: small navy
  badge (26×15) left of the region label, still 01–12 in display order.
- List headers centred in their columns: range + title as one centred
  group per column (13–20 / 21–27 / 28–35), and GLOBAL SNAPSHOT centred
  in its column; list items below stay left-aligned.
- Footer titles centred in their boxes: STORY LOCATOR, DATE CHECK,
  EARLIER EVENTS; box contents stay left-aligned. THE DAY IN UTC stays
  centred (unchanged from the 18:03 fix).
- All 12 headline scenes redrawn with more detail: leaning cracked tower
  + ground seismograph in Los Angeles (floating strip removed), bigger EU
  flag and delegates in Brussels, a bigger double-headed eagle in Tirana,
  a more detailed warship in the Gulf of Oman, flowing calligraphy (not a
  flat bar) on the Saudi flag, and richer detail on the other seven.
- Masthead date and THE DAY IN UTC remain centred; all headline, summary,
  list, map and box text unchanged; all 35 stories still exactly once.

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
- This commit supersedes the earlier World Dispatch rebuild (commit
  `1b5e8a07`), which remains in history. Nothing has been submitted yet;
  submission is a separate step.
