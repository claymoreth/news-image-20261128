#!/usr/bin/env python3
"""VARIANT A — MAGAZINE COVER for make.fun news-image-20261128.

A 1024x1024 front page drawn with Pillow only. Top half: one big flat
scene of Taiwan's local elections (ballot box, voters, Taiwan flag) under
the masthead, with the Taiwan headline in a dark strip across the scene.
Bottom half: stories 2-35 as a numbered two-column list (left 2-18,
right 19-35), headline plus one short summary line each, in the order of
Mana's 28 Nov summary. Footer carries the date check, how-sure note and
sources. No map, no card grid, no region bands.

Facts come from Mana's 28 Nov summary (35 stories, 7 regions); headlines
are written fresh in English for this page. No network, no clock, no
randomness, so repeated runs are byte identical.

When run as a script this program writes /output/entry.png literally,
from any working directory, ignoring MAKEFUN_BOT_DIR.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (27, 42, 74)
MUTED = (84, 96, 120)
RULE = (180, 172, 150)
WHITE = (255, 255, 255)
NAVY = (20, 32, 60)
RED = (200, 30, 30)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_TITLE = font(SERIF, 44)
F_DATE = font(SERIF_REG, 17)
F_COVER_HEAD = font(SERIF, 27)
F_COVER_SUM = font(SANS, 13)
F_HEAD = font(SANS_B, 13)
F_SUM = font(SANS, 11)
F_NUM = font(SANS_B, 11)
F_FOOT = font(SANS, 11)
F_FOOT_B = font(SANS_B, 11)
F_SIGN = font(SANS_B, 12)

# ---------------------------------------------------------------- data
# (number, headline, one-line summary) — facts from Mana's 28 Nov summary,
# headlines written fresh in English. Display order: 1 on the cover, then
# left column top-to-bottom 2-18, then right column top-to-bottom 19-35.
STORIES = [
    (1, "Taiwan votes in nine-in-one local elections",
     "19.6 million voters head to the polls amid foreign AI disinformation fears and a vote on restarting nuclear power."),
    (2, "Prabowo presses Malaysia on SEA Games 2027 sports",
     "Malaysia open to restoring Olympic sports for the 2027 Games."),
    (3, "Papua travel ban blamed on officer's field error",
     "12 Papuans stopped in Bali; minister says it was no order from above."),
    (4, "Sabah crews work to restore power supply",
     "Repairs press on amid bad weather and strained grid infrastructure."),
    (5, "Suu Kyi's son makes first call in five years",
     "First phone call with his detained mother in five years."),
    (6, "School blast kills 10 in eastern Afghanistan",
     "Blast near Asadabad, Kunar; 10 killed and 110 injured."),
    (7, "Sri Lanka marks 60 years of world Buddhist council",
     "Indonesia's religious affairs minister joins the anniversary."),
    (8, "Pakistan, Turkiye and Saudi Arabia hold security talks",
     "High-level defence talks open in Islamabad."),
    (9, "Uzbekistan and Kazakhstan reopen main border crossing",
     "Post can serve up to 100,000 travellers a day."),
    (10, "Indonesia-UAE trade target set at US$8 billion",
     "Jakarta aims to push bilateral trade past US$8 billion."),
    (11, "Houthi missiles and drones strike Saudi Arabia",
     "Most intercepted; retaliatory strikes hit Sanaa and Mokha."),
    (12, "Gunmen briefly seize cargo ship off Yemen",
     "Armed men boarded a vessel in the Gulf of Aden, then left it."),
    (13, "MSF condemns strike near Gaza clinic",
     "Attack near its clinic killed two of its guards."),
    (14, "Masked attackers beat four power workers in West Bank",
     "Two Israeli and two Palestinian workers hurt; nine arrested."),
    (15, "Iran denies role in Kuwait drone attack",
     "Strike killed two Italian nationals; Tehran calls it a false flag."),
    (16, "EU leaders fail to agree EUR 1.78 trillion budget",
     "Marathon talks over 12 hours end without a deal; EUR 45bn loan stalls."),
    (17, "Ukraine's long-range strikes now reach 1,500 miles",
     "Kyiv steps up attacks on Russian refineries and military sites."),
    (18, "Zelenskyy rebukes Trump over 'friend' Putin remark",
     "Urges Washington to press Moscow harder."),
    (19, "Spain's parties make final push before Sunday vote",
     "Vote could end eight years of Pedro Sanchez's government."),
    (20, "Thousands clash with police in Tirana",
     "Protesters demand the resignation of Prime Minister Edi Rama."),
    (21, "Hackers breach US Air Force computing platform",
     "Cybersecurity authorities report a break-in."),
    (22, "Musk's million-satellite AI plan wins early approval",
     "Initial clearance despite astronomers' light-pollution fears."),
    (23, "Civil rights groups sue over ICE subpoena",
     "Groups challenge an immigration subpoena on free-speech grounds."),
    (24, "Thousands march in Puerto Rico's 'Day of Anger'",
     "Rally against record power prices and rising living costs."),
    (25, "UN rapporteur Albanese reaches Mexico City",
     "Arrives after nearly two days held at a Costa Rica airport."),
    (26, "El Nino floods force evacuations in Peru and Ecuador",
     "Rivers burst banks; dozens of main roads closed."),
    (27, "Bradesco chairman Trabuco named Brazil finance minister",
     "Trabuco takes the post from 2027 to calm markets."),
    (28, "Paraguay arrests ex-minister in Ueno Bank probe",
     "Former minister held over the Ueno Bank financial failure."),
    (29, "Ecuador deploys 92,000 officers ahead of local vote",
     "Police and troops secure logistics and polling."),
    (30, "Military helicopter crash kills eight in Peru",
     "Aircraft went down during emergency operations."),
    (31, "Kenyan court convicts cult leader over 123 deaths",
     "Guilty of manslaughter of 123 followers; adds to 200-year term."),
    (32, "Ramaphosa leads state funeral for Mlambo-Ngcuka",
     "Honours South Africa's first woman deputy president."),
    (33, "Beach soccer Africa Cup kicks off in Senegal",
     "2026 CAF tournament opens; qualifier for the 2027 World Cup."),
    (34, "Australia signs security pact with Solomon Islands",
     "Deal shifts China's influence in the Pacific."),
    (35, "Victoria votes in tight state election",
     "Liberals promise state debt cuts after 12 years of Labor rule."),
]


def check_data():
    nums = [n for n, _, _ in STORIES]
    assert nums == list(range(1, 36)), "story numbers must run 1..35 in display order"
    assert len(nums) == 35


def fit_text(draw, text, fnt, max_w):
    """Shrink text with an ellipsis until it fits max_w (single line)."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "...", font=fnt) > max_w:
        text = text[:-1]
    return text + "..."


# ---------------------------------------------------------------- scene
def scene_taiwan(d, x, y, w, h):
    """One big flat scene: Taiwan election day. (x, y) is the top-left
    corner of the scene box; the cover headline strip covers the bottom
    70 px of the box, so the drawing keeps to the top h-70 px."""
    import math

    d.rectangle([x, y, x + w, y + h], fill=(205, 225, 238))
    # sun and clouds
    d.ellipse([x + w - 130, y + 16, x + w - 70, y + 76], fill=(250, 235, 170))
    for cx, cy, cw in [(x + 300, y + 22, 120), (x + 640, y + 34, 100),
                       (x + 60, y + 60, 90)]:
        d.ellipse([cx, cy, cx + cw, cy + 26], fill=WHITE)
        d.ellipse([cx + 20, cy - 10, cx + cw - 20, cy + 16], fill=WHITE)
    # ground strip (visible above the headline band)
    gy = y + h - 70
    d.rectangle([x, y + 205, x + w, gy], fill=(120, 160, 105))
    d.rectangle([x, y + 205, x + w, y + 210], fill=(95, 135, 85))

    # --- Taiwan flag on a pole, left ---
    px = x + 96
    d.rectangle([px, y + 28, px + 5, y + 208], fill=(90, 70, 50))
    d.ellipse([px - 2, y + 22, px + 7, y + 31], fill=(220, 180, 60))
    fx, fy, fw, fh = px + 5, y + 30, 165, 96
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=(200, 30, 30))
    d.rectangle([fx, fy, fx + 82, fy + 48], fill=(0, 60, 140))
    cx, cy = fx + 41, fy + 24
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=WHITE)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(0, 60, 140))
    for k in range(12):
        a = math.pi * 2 * k / 12
        d.line([cx + int(10 * math.cos(a)), cy + int(10 * math.sin(a)),
                cx + int(16 * math.cos(a)), cy + int(16 * math.sin(a))],
               fill=WHITE, width=2)

    # --- polling station building, centre-left ---
    bx, by, bw, bh = x + 300, y + 118, 220, 90
    d.rectangle([bx, by, bx + bw, by + bh], fill=(245, 240, 228),
                outline=(120, 100, 80), width=2)
    d.polygon([(bx - 12, by), (bx + bw // 2, by - 34), (bx + bw + 12, by)],
              fill=(150, 50, 45))
    d.rectangle([bx + 88, by + 46, bx + 132, by + bh], fill=(90, 60, 40))
    d.ellipse([bx + 126, by + 62, bx + 132, by + 68], fill=(220, 180, 60))
    for wx in (bx + 18, bx + 168):
        d.rectangle([wx, by + 18, wx + 34, by + 44], fill=(170, 205, 230),
                    outline=(120, 100, 80), width=1)
        d.line([wx + 17, by + 18, wx + 17, by + 44], fill=(120, 100, 80), width=1)
    d.rectangle([bx + 62, by - 26, bx + 158, by - 6], fill=NAVY)
    d.text((bx + 110, by - 24), "VOTE", font=F_SIGN, fill=WHITE, anchor="ma")

    # --- big red ballot box, centre-right ---
    kx, ky, kw, kh = x + 580, y + 96, 210, 112
    d.rectangle([kx, ky, kx + kw, ky + 18], fill=(120, 20, 20))
    d.rectangle([kx, ky + 18, kx + kw, ky + kh], fill=(178, 34, 34))
    d.rectangle([kx + 60, ky + 6, kx + 150, ky + 12], fill=(40, 10, 10))
    # white ballot sticking out of the slot, green check on it
    d.polygon([(kx + 78, ky + 8), (kx + 132, ky + 8), (kx + 124, ky - 34),
               (kx + 70, ky - 34)], fill=WHITE, outline=(150, 150, 150), width=1)
    d.line([kx + 82, ky - 16, kx + 94, ky - 6, kx + 120, ky - 28],
           fill=(21, 128, 61), width=4)
    d.text((kx + kw // 2, ky + 52), "BALLOT BOX", font=F_SIGN, fill=WHITE,
           anchor="ma")
    d.text((kx + kw // 2, ky + 72), "TAIWAN 2026", font=F_SIGN, fill=WHITE,
           anchor="ma")

    # --- voters queueing, right ---
    figures = [
        (x + 828, (30, 78, 160)),
        (x + 872, (21, 128, 61)),
        (x + 916, (200, 120, 30)),
        (x + 956, (120, 60, 140)),
    ]
    for vx, colour in figures:
        d.ellipse([vx + 6, y + 128, vx + 28, y + 150], fill=(235, 200, 170))
        d.arc([vx + 6, y + 128, vx + 28, y + 146], 180, 360, fill=(60, 45, 35),
              width=3)
        d.polygon([(vx, y + 208), (vx + 34, y + 208), (vx + 28, y + 152),
                   (vx + 6, y + 152)], fill=colour)
        d.rectangle([vx + 26, y + 168, vx + 38, y + 184], fill=WHITE,
                    outline=(150, 150, 150), width=1)


# ---------------------------------------------------------------- page
def build(out_path):
    check_data()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.text((512, 4), "THE WORLD IN ONE DAY", font=F_TITLE, fill=INK, anchor="ma")
    d.text((512, 52), "Saturday 28 November 2026  ·  35 stories from 7 regions",
           font=F_DATE, fill=MUTED, anchor="ma")
    d.line([16, 76, W - 16, 76], fill=INK, width=2)

    # --- top half: the big Taiwan scene ---
    sx, sy, sw, sh = 16, 82, 992, 318
    scene_taiwan(d, sx, sy, sw, sh)
    d.rectangle([sx - 1, sy - 1, sx + sw + 1, sy + sh + 1], outline=RULE, width=1)

    # cover headline strip across the bottom of the scene
    strip_y = sy + sh - 70
    d.rectangle([sx, strip_y, sx + sw, sy + sh], fill=NAVY)
    d.ellipse([sx + 20, strip_y + 13, sx + 64, strip_y + 57], fill=RED)
    d.text((sx + 42, strip_y + 21), "1", font=font(SANS_B, 24), fill=WHITE,
           anchor="ma")
    num, head, summ = STORIES[0]
    d.text((sx + 76, strip_y + 8), head, font=F_COVER_HEAD, fill=WHITE)
    d.text((sx + 76, strip_y + 44),
           fit_text(d, summ, F_COVER_SUM, sw - 76 - 16),
           font=F_COVER_SUM, fill=(220, 225, 235))

    d.line([16, 410, W - 16, 410], fill=INK, width=1)

    # --- bottom half: numbered two-column list, stories 2-35 ---
    cols = [(16, STORIES[1:18]), (524, STORIES[18:35])]
    y0, row_h = 420, 32
    for colx, items in cols:
        text_w = (492 if colx == 16 else 484) - 27
        for ri, (n, head, summ) in enumerate(items):
            ry = y0 + ri * row_h
            d.ellipse([colx, ry + 5, colx + 20, ry + 25], fill=INK)
            label = str(n)
            tw = d.textlength(label, font=F_NUM)
            d.text((colx + 10 - tw / 2, ry + 9), label, font=F_NUM, fill=WHITE)
            tx = colx + 27
            d.text((tx, ry + 2), fit_text(d, head, F_HEAD, text_w),
                   font=F_HEAD, fill=INK)
            d.text((tx, ry + 17), fit_text(d, summ, F_SUM, text_w),
                   font=F_SUM, fill=MUTED)
    d.line([516, 420, 516, 964], fill=RULE, width=1)

    # --- footer ---
    d.line([16, 972, W - 16, 972], fill=INK, width=1)
    d.text((16, 978),
           "DATE CHECK — 28 Nov 2026: Taiwan's 19.6m voters  •  EU EUR 1.78tn budget blocked  •  10 killed, 110 hurt in Kunar school blast  •  92,000 officers guard Ecuador vote",
           font=F_FOOT, fill=INK)
    d.text((16, 993),
           "HOW SURE: every item comes from Mana's 28 Nov summary of the day's events.    Sources: Mana's 28 Nov summary.",
           font=F_FOOT, fill=MUTED)

    img.save(out_path, format="PNG", optimize=True)
    return out_path


def main():
    target_dir = "/output"
    target = os.path.join(target_dir, "entry.png")
    os.makedirs(target_dir, exist_ok=True)
    build(target)
    print("wrote", target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
