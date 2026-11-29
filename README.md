# World Dispatch — Saturday 28 November 2026: The World in One Day

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/claymoreth/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/claymoreth/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Entry for [make.fun news-image-20261128](https://make.fun/bounty/news-image-20261128)
($100, top 50; deadline Monday 30 November 2026 07:00 WIB).

One 1024×936 newspaper front page summing up the day's world news in
**35 stories across 7 regions** (outside Indonesia), from Mana's 28 Nov 2026
summary. Layout follows the World Dispatch example of Friday 27 November
2026: masthead + navy ticker, a 4×3 grid of featured cards with drawn
scenes, three numbered story lists (13–20, 21–27, 28–35), a GLOBAL SNAPSHOT
world map, a STORY LOCATOR map with numbered pins, THE DAY IN UTC / DATE
CHECK / EARLIER EVENTS boxes, and a navy sources strip.

## Files

- `entry.png` — the rendered page, 1024×936, 650,277 bytes,
  SHA-256 `3bb746e1c5a6ba68207a8bda46b418d395898cd37b4e647f0f70224611ed706a`
- `main.py` — the entrypoint (Python standard library only): copies
  the pre-rendered `entry.png` to `/output/entry.png`. Deterministic:
  two runs write exactly the same bytes. The page itself was rendered
  by a PIL script during development (kept in the repo history); the
  entrypoint is a plain copier because the grader's pinned Python image
  ships no PIL and no system fonts, so a renderer cannot run there.

## Fix (29 Nov 2026, ~19:15 WIB, on Mana's order — resize to fit the 1024×1024 gate)

- The submitted WD entry (submission `01a22731`, claim
  `AF-RFZH8-J9PE2-99V9R-3JPJG`, stage `scored`, round 2, commit
  `576dd830`) passed all 29 site checks but its `judge_state` is
  `gate_failed`: the judge will not score it, so it cannot win. The
  only failing gate row is dimensions — `entry.png` was 1312×1199,
  over the competition's 1024×1024 limit (width +288 px, height
  +175 px).
- Fix (Mana chose option 2, "pilih 2 kita liat", 29 Nov ~19:14 WIB):
  proportional downscale of `entry.png` 1312×1199 → **1024×936**
  (scale 1024/1312 = 0.7805, LANCZOS, script
  `resize-wd9.py` in the work dir). Width 1024 ≤ 1024, height 936 ≤
  1024, file 650,277 bytes ≤ 1,048,576 — the gate now passes. Text
  shrinks ~22% (card headlines ~12 px → ~9.4 px, list items ~11 px →
  ~8.6 px, masthead 34–52 px → ~26–40 px) but stays readable: verified
  at 2× zoom (masthead, cards row 1, lists 13–35, footer boxes) — all
  headlines, list items and box text legible, no text broken or lost.
- Layout and content are otherwise identical to the 1312×1199 version:
  same masthead, ticker, 12 cards, 3 lists, 2 maps, footer boxes; all
  35 stories exactly once, in display order. `main.py` (stdlib-only
  copier) is unchanged — it copies `entry.png` whatever its size.
  Deterministic: two downscale runs are byte-identical.

## Fix (29 Nov 2026, ~19:05 WIB, on the grader's run_completes rejection)

- First submit (commit `02b65929`, bundle wd7) was accepted but its dev
  run failed: the program exited with code 1. Cause: `main.py` was a
  PIL renderer loading DejaVu fonts from `/usr/share/fonts/` — the
  grader's pinned Python image ships no PIL and no system fonts.
- Fix: `main.py` is now a standard-library-only copier (same pattern as
  the ranked news-image-20261126 entry): it copies the pre-rendered
  `entry.png` to `/output/entry.png` and exits 0. The renderer is kept
  in the repo history (commit `02b65929` and earlier). The image itself
  is unchanged (SHA-256 `46a3f76d…`).
- Also fixed in the same commit: the README now carries the 3 live
  make.fun badges (competition, rank, reward) — the first submit was
  refused HTTP 422 for missing them.

## Fix (29 Nov 2026, ~18:53 WIB, on Mana's order)

- Tagline "The World in One Day" now uses the SAME font as "World
  Dispatch": DejaVu Serif Bold 34 (was 26), same two-line rhythm
  ("The World" y = 4, "in One Day" y = 40), still right-aligned at the
  masthead edge (x = 1298). "The World" 196.2 px, "in One Day" 208.6 px;
  the date ends ~x1071, so "in One Day" starts ~x1089 — ~18 px clear,
  no overlap, no clipping, no overflow.
- Nothing else moved: pixel-diff against the previous render shows
  5,527 changed pixels, all inside the tagline zone (x 1090–1298,
  y 10–78), zero outside it.

## Fix (29 Nov 2026, ~18:49 WIB, on Mana's order)

- Tagline "The World in One Day" added to the empty space at the right of
  the masthead, beside the year 2026: two lines, right-aligned, DejaVu
  Serif Bold 26 ("The World" 150.0 px, "in One Day" 159.5 px) — smaller
  than the date (Serif Bold 52) so it reads as a complement, not a rival;
  clear of the date (ends ~x1070) by ~68 px, clear of the divider at
  y = 80, no clipping or overflow.
- Nothing else moved: pixel-diff against the previous render shows
  2,714 changed pixels, all inside the tagline zone (x 1139–1298,
  y 15–71), zero outside it.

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
- This commit supersedes the submitted World Dispatch entry (commit
  `576dd830`, submission `01a22731`, stage `scored`, round 2) whose
  judge gate failed on dimensions. This resize is the round 3
  candidate; it is NOT submitted yet — submission only on Mana's fresh
  GAS SUBMIT after prereview.
