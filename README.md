# The World in One Day — Saturday 28 November 2026

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/claymoreth/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/claymoreth/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

One 1024x1024 page summing up Saturday 28 November 2026 in a single
image: 35 dated stories across 7 regions, all from Mana's 28 Nov
summary.

- 19.6 million Taiwanese vote in nine-in-one local elections,
  shadowed by foreign AI disinformation, alongside a referendum on
  restarting a nuclear power plant.
- EU leaders deadlock over a €1.78 trillion seven-year budget and a
  €45 billion loan for Ukraine after more than 12 hours of talks.
- Houthi missiles and drones target Saudi Arabia, including toward
  Riyadh; most are intercepted.

Reference layout — newspaper "Friday 27 November 2026": the
reference front page Mana sent on 29 Nov 2026 ("gunakan layout ini
saja, harus 100% sama"), rebuilt with Mana's 35 stories from
Saturday 28 November 2026. Masthead across the top, big date line
below it, a news ticker strip, region tabs with story counts, a
"THE DAY IN WIB" time strip, hero stories 1–3, a "THE DAY IN
NUMBERS" sidebar, story cards 4–13, briefs 14–35 in a column on the
LEFT, the "WHERE IT HAPPENED" world map on the RIGHT, and a DATE
CHECK footer. Headline numbers and map pins follow display order
(hero 1–3, cards 4–13, briefs 14–35). Built deterministically with
PIL (`main.py` draws the page itself); `main.py` writes
`/output/entry.png`.

This replaces Variant A (MAGAZINE COVER, commit 35da2f0) and the
v2 7-region band layout: Mana cancelled all three variants on
29 Nov 2026 and ordered this reference layout instead.

Scene redraw (29 Nov 2026, on Mana's order "dari 13 headline, ganti
semua gambar headline nya"): all 13 headline scenes (heroes 1–3 +
cards 4–13) were redrawn in detail — a correct Taiwan flag with a
12-ray sun, ballot box and voter queue in Taipei; the EU stars and a
hemicycle in Brussels; a night skyline with missiles in Riyadh; a
stadium in Jakarta; an airport gate in Bali; power pylons in Sabah;
the Shwedagon pagoda in Yangon; a school and ambulance in Asadabad;
a white stupa in Colombo; three flags in Islamabad; a border gate
in Tashkent; skyscrapers in Abu Dhabi; a cargo ship in Aden. Layout,
text, numbers, briefs, map and footer are unchanged from the
reference-layout entry (commit 40f4258a).
