"""THE WORLD IN ONE DAY — Saturday 28 November 2026.
Newspaper-style single-page image built from Mana's 35-story summary.
Self-contained; PIL only; deterministic (no network/time/random).
Writes to /output/entry.png (literal path)."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 229)
NAVY = (16, 28, 51)
GOLD = (201, 162, 39)
RED = (168, 30, 38)
INK = (20, 20, 20)
GREY = (90, 90, 90)
YELLOW = (242, 194, 0)
CREAM = (238, 226, 196)
MAPBG = (18, 34, 64)

FB = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FB + "LiberationSerif-Bold.ttf"
SANS_B = FB + "LiberationSans-Bold.ttf"
SANS = FB + "LiberationSans-Regular.ttf"
SANS_I = FB + "LiberationSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, f, fill, maxw, lh):
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def badge(d, x, y, label, bg, fg):
    f = font(SANS_B, 10)
    w = int(d.textlength(label, font=f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=bg)
    d.text((x + 6, y + 2), label, font=f, fill=fg)
    return w


def num_badge(d, cx, cy, n, r=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    f = font(SANS_B, 10)
    t = str(n)
    d.text((cx - d.textlength(t, font=f) / 2, cy - 7), t, font=f, fill=(255, 255, 255))


def scene(d, box, kind, n):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    skies = {
        "taipei": (232, 196, 120), "brussels": (40, 70, 150), "riyadh": (14, 20, 44),
        "jakarta": (60, 140, 90), "bali": (40, 150, 160), "sabah": (230, 170, 60),
        "yangon": (200, 120, 60), "asadabad": (150, 90, 60), "colombo": (220, 160, 90),
        "islamabad": (50, 110, 80), "tashkent": (90, 140, 190), "abudhabi": (210, 160, 70),
        "aden": (30, 90, 130),
    }
    sky = skies.get(kind, (180, 180, 170))
    d.rectangle(box, fill=sky)
    d.rectangle([x0, y1 - h * 0.28, x1, y1], fill=(60, 55, 45))
    if kind == "taipei":
        d.rectangle([x0 + w * 0.35, y1 - h * 0.62, x0 + w * 0.65, y1 - h * 0.28], fill=(255, 255, 255))
        d.rectangle([x0 + w * 0.35, y1 - h * 0.62, x0 + w * 0.65, y1 - h * 0.55], fill=RED)
        d.rectangle([x0 + w * 0.08, y0 + h * 0.10, x0 + w * 0.28, y0 + h * 0.34], fill=(200, 30, 40))
        d.ellipse([x0 + w * 0.13, y0 + h * 0.16, x0 + w * 0.23, y0 + h * 0.28], fill=(255, 255, 255))
        for px in [0.72, 0.80, 0.88]:
            d.ellipse([x0 + w * px - 5, y1 - h * 0.24, x0 + w * px + 5, y1 - h * 0.24 + 10], fill=(30, 30, 30))
            d.rectangle([x0 + w * px - 3, y1 - h * 0.24 + 10, x0 + w * px + 3, y1 - h * 0.10], fill=(30, 30, 30))
    elif kind == "brussels":
        import math
        cx, cy, r = x0 + w * 0.5, y0 + h * 0.42, min(w, h) * 0.30
        for i in range(12):
            a = math.pi * 2 * i / 12 - math.pi / 2
            sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=GOLD)
        d.rectangle([x0 + w * 0.15, y1 - h * 0.30, x0 + w * 0.85, y1 - h * 0.22], fill=(120, 90, 50))
    elif kind == "riyadh":
        for sx, sy in [(0.15, 0.2), (0.5, 0.12), (0.8, 0.25), (0.3, 0.32), (0.65, 0.3)]:
            d.ellipse([x0 + w * sx - 2, y0 + h * sy - 2, x0 + w * sx + 2, y0 + h * sy + 2], fill=(255, 255, 255))
        d.line([x0 + w * 0.1, y0 + h * 0.5, x0 + w * 0.45, y0 + h * 0.15], fill=(255, 200, 80), width=3)
        d.line([x0 + w * 0.55, y0 + h * 0.55, x0 + w * 0.9, y0 + h * 0.2], fill=(255, 200, 80), width=3)
        for i, bh in enumerate([0.35, 0.5, 0.3, 0.45]):
            bx = x0 + w * (0.08 + i * 0.22)
            d.rectangle([bx, y1 - h * 0.28 - h * bh, bx + w * 0.16, y1 - h * 0.28], fill=(40, 45, 70))
            d.rectangle([bx + 3, y1 - h * 0.28 - h * bh + 4, bx + w * 0.16 - 3, y1 - h * 0.28 - h * bh + 8], fill=(255, 220, 100))
    elif kind == "jakarta":
        d.ellipse([x0 + w * 0.7, y0 + h * 0.12, x0 + w * 0.9, y0 + h * 0.35], fill=(255, 255, 255))
        d.ellipse([x0 + w * 0.28, y0 + h * 0.3, x0 + w * 0.72, y0 + h * 0.55], fill=(255, 255, 255), outline=(200, 60, 40), width=3)
        d.line([x0 + w * 0.3, y0 + h * 0.55, x0 + w * 0.7, y0 + h * 0.55], fill=(200, 60, 40), width=2)
    elif kind == "bali":
        d.rectangle([x0 + w * 0.1, y0 + h * 0.35, x0 + w * 0.9, y0 + h * 0.45], fill=(240, 240, 240))
        d.polygon([(x0 + w * 0.2, y0 + h * 0.35), (x0 + w * 0.5, y0 + h * 0.1), (x0 + w * 0.8, y0 + h * 0.35)], fill=(150, 40, 40))
        d.rectangle([x0 + w * 0.45, y1 - h * 0.25, x0 + w * 0.55, y1 - h * 0.05], fill=(30, 30, 30))
    elif kind == "sabah":
        for i in range(3):
            px = x0 + w * (0.15 + i * 0.3)
            d.line([px, y0 + h * 0.1, px, y1 - h * 0.3], fill=(40, 40, 40), width=3)
            d.line([px - 12, y0 + h * 0.2, px + 12, y0 + h * 0.2], fill=(40, 40, 40), width=2)
        d.polygon([(x0 + w * 0.7, y0 + h * 0.5), (x0 + w * 0.85, y0 + h * 0.2), (x0 + w * 0.95, y0 + h * 0.5)], fill=(255, 230, 80))
    elif kind == "yangon":
        d.polygon([(x0 + w * 0.35, y0 + h * 0.55), (x0 + w * 0.5, y0 + h * 0.1), (x0 + w * 0.65, y0 + h * 0.55)], fill=(255, 220, 90))
        d.rectangle([x0 + w * 0.3, y1 - h * 0.4, x0 + w * 0.7, y1 - h * 0.28], fill=(180, 140, 60))
        d.ellipse([x0 + w * 0.78, y0 + h * 0.12, x0 + w * 0.92, y0 + h * 0.3], fill=(255, 255, 255))
    elif kind == "asadabad":
        d.polygon([(x0 + w * 0.1, y1 - h * 0.3), (x0 + w * 0.3, y0 + h * 0.15), (x0 + w * 0.5, y1 - h * 0.3)], fill=(90, 70, 55))
        d.polygon([(x0 + w * 0.45, y1 - h * 0.3), (x0 + w * 0.7, y0 + h * 0.05), (x0 + w * 0.95, y1 - h * 0.3)], fill=(110, 85, 65))
        d.ellipse([x0 + w * 0.68, y0 + h * 0.55, x0 + w * 0.82, y0 + h * 0.72], fill=(255, 220, 120))
    elif kind == "colombo":
        d.ellipse([x0 + w * 0.35, y0 + h * 0.3, x0 + w * 0.65, y0 + h * 0.62], fill=(255, 230, 120))
        d.rectangle([x0 + w * 0.42, y0 + h * 0.45, x0 + w * 0.58, y0 + h * 0.62], fill=(120, 80, 40))
        d.rectangle([x0 + w * 0.1, y1 - h * 0.28, x0 + w * 0.9, y1 - h * 0.2], fill=(60, 120, 60))
    elif kind == "islamabad":
        d.rectangle([x0 + w * 0.3, y0 + h * 0.2, x0 + w * 0.7, y0 + h * 0.55], fill=(240, 240, 240))
        d.polygon([(x0 + w * 0.3, y0 + h * 0.2), (x0 + w * 0.5, y0 + h * 0.05), (x0 + w * 0.7, y0 + h * 0.2)], fill=(60, 120, 80))
        d.rectangle([x0 + w * 0.12, y1 - h * 0.3, x0 + w * 0.3, y1 - h * 0.15], fill=(40, 80, 50))
    elif kind == "tashkent":
        d.rectangle([x0 + w * 0.15, y0 + h * 0.4, x0 + w * 0.4, y0 + h * 0.62], fill=(200, 200, 200))
        d.rectangle([x0 + w * 0.55, y0 + h * 0.3, x0 + w * 0.85, y0 + h * 0.62], fill=(170, 170, 170))
        d.polygon([(x0 + w * 0.55, y0 + h * 0.3), (x0 + w * 0.7, y0 + h * 0.1), (x0 + w * 0.85, y0 + h * 0.3)], fill=(40, 90, 140))
    elif kind == "abudhabi":
        for i, bh in enumerate([0.4, 0.6, 0.35]):
            bx = x0 + w * (0.12 + i * 0.28)
            d.rectangle([bx, y1 - h * 0.28 - h * bh, bx + w * 0.2, y1 - h * 0.28], fill=(220, 210, 190))
        d.ellipse([x0 + w * 0.75, y0 + h * 0.1, x0 + w * 0.92, y0 + h * 0.32], fill=(255, 240, 150))
    elif kind == "aden":
        d.rectangle([x0, y1 - h * 0.35, x1, y1 - h * 0.28], fill=(20, 70, 110))
        d.rectangle([x0 + w * 0.25, y1 - h * 0.55, x0 + w * 0.75, y1 - h * 0.35], fill=(60, 60, 60))
        d.rectangle([x0 + w * 0.45, y1 - h * 0.7, x0 + w * 0.5, y1 - h * 0.55], fill=(40, 40, 40))
        d.ellipse([x0 + w * 0.78, y0 + h * 0.12, x0 + w * 0.9, y0 + h * 0.28], fill=(255, 255, 255))
    num_badge(d, x1 - 13, y0 + 13, n)


def header_row(d, x, y, w, city, tag):
    f1, f2 = font(SANS_B, 12), font(SANS_B, 10)
    d.text((x, y), city, font=f1, fill=INK)
    tw = d.textlength(tag, font=f2)
    d.text((x + w - tw, y + 1), tag, font=f2, fill=RED)


def card_body(d, x, y, w, headline, summary, badge_label, hf_size=15, sf_size=11):
    y = text_block(d, x, y, headline, font(SERIF_B, hf_size), INK, w, hf_size + 3)
    y += 2
    y = text_block(d, x, y, summary, font(SANS, sf_size), (60, 60, 60), w, sf_size + 3)
    y += 4
    f = font(SANS, 10)
    d.text((x, y + 1), "Mana's summary", font=f, fill=GREY)
    bg = YELLOW if badge_label == "REPORTED" else RED
    fg = INK if badge_label == "REPORTED" else (255, 255, 255)
    badge(d, x + w - 78, y, badge_label, bg, fg)
    return y + 18


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 12
    CW = W - 2 * M  # 1000

    # 1. Masthead
    d.rectangle([M, 6, W - M, 36], fill=NAVY)
    f = font(SANS_B, 15)
    d.text((M + 10, 13), "THE WORLD IN ONE DAY", font=f, fill=GOLD)
    t = "35 STORIES · 7 REGIONS"
    d.text((W - M - 10 - d.textlength(t, font=f), 13), t, font=f, fill=GOLD)

    # 2. Date
    f = font(SERIF_B, 34)
    t = "Saturday 28 November 2026"
    d.text(((W - d.textlength(t, font=f)) / 2, 40), t, font=f, fill=INK)

    # 3. Ticker
    f = font(SANS_I, 13)
    t = ("Taiwan votes in nine-in-one local elections · EU budget talks fail after "
         "12-hour marathon · Houthi missiles and drones target Saudi Arabia")
    d.text(((W - d.textlength(t, font=f)) / 2, 80), t, font=f, fill=RED)

    # 4. Region tabs
    tabs = [("EAST & SE ASIA", 5, (46, 125, 70)), ("S & CENTRAL ASIA", 5, (110, 110, 40)),
            ("MIDDLE EAST", 5, (168, 30, 38)), ("EUROPE", 5, NAVY),
            ("N. AMERICA", 5, (110, 60, 130)), ("S. AMERICA", 5, (20, 120, 120)),
            ("AFRICA & OCEANIA", 5, (100, 100, 100))]
    tw = CW / 7
    y = 98
    f = font(SANS_B, 11)
    for i, (name, n, col) in enumerate(tabs):
        x = M + i * tw
        d.rounded_rectangle([x + 2, y, x + tw - 2, y + 22], radius=4, fill=col)
        t = f"{name} {n}"
        d.text((x + tw / 2 - d.textlength(t, font=f) / 2, y + 4), t, font=f, fill=(255, 255, 255))

    # 5. WIB strip
    y = 124
    d.rectangle([M, y, W - M, y + 22], fill=(30, 30, 30))
    f1, f2 = font(SANS_B, 11), font(SANS, 11)
    d.text((M + 8, y + 4), "THE DAY IN WIB", font=f1, fill=GOLD)
    t = ("Taiwan votes · EU budget talks fail · Houthi strikes on Saudi Arabia · "
         "School blast kills 10 in Afghanistan · El Niño floods force evacuations")
    d.text((M + 130, y + 4), t, font=f2, fill=(255, 255, 255))

    # 6-7. Heroes + numbers sidebar (hero block 150..362)
    hero_y = 150
    hero_h = 212
    side_w = 168
    heroes_w = CW - side_w - 8
    hw = heroes_w / 3
    heroes = [
        ("TAIPEI", "ELECTION", "taipei",
         "Taiwan votes in nine-in-one local elections",
         "19.6 million voters head to the polls amid foreign AI disinformation fears and a vote on restarting nuclear power."),
        ("BRUSSELS", "BUDGET", "brussels",
         "EU leaders fail to agree EUR 1.78 trillion budget",
         "Marathon talks run over 12 hours; EUR 45bn loan for Ukraine stalls."),
        ("RIYADH", "STRIKES", "riyadh",
         "Houthi missiles and drones target Saudi Arabia",
         "Most intercepted; retaliatory strikes hit Sanaa and Mokha."),
    ]
    for i, (city, tag, kind, hl, sm) in enumerate(heroes):
        x = M + i * (hw + 4)
        header_row(d, x, hero_y, hw - 4, city, tag)
        scene(d, [x, hero_y + 18, x + hw - 4, hero_y + 106], kind, i + 1)
        card_body(d, x, hero_y + 112, hw - 4, hl, sm, "REPORTED", hf_size=16, sf_size=11)
    # sidebar
    sx = W - M - side_w
    d.rectangle([sx, hero_y, W - M, hero_y + hero_h], fill=NAVY)
    f = font(SANS_B, 12)
    d.text((sx + 10, hero_y + 6), "THE DAY IN NUMBERS", font=f, fill=GOLD)
    nums = [
        ("19.6m", "voters in Taiwan's local elections"),
        ("10 killed, 110 hurt", "in the Kunar school blast"),
        ("EUR 1.78tn", "EU long-term budget blocked"),
        ("92,000", "officers guard Ecuador's local vote"),
        ("US$8bn", "Indonesia-UAE trade target"),
        ("100,000/day", "travellers at reopened border"),
    ]
    yy = hero_y + 28
    for big, cap in nums:
        d.text((sx + 10, yy), big, font=font(SANS_B, 16), fill=(255, 255, 255))
        yy += 19
        d.text((sx + 10, yy), cap, font=font(SANS, 9), fill=(200, 205, 215))
        yy += 12
    hero_end = hero_y + hero_h

    # 8. Cards 4-13, 2 rows x 5 cols, row_h 168
    cards = [
        ("JAKARTA", "SPORTS", "jakarta", "Prabowo courts Malaysia over SEA Games 2027",
         "Malaysia open to restoring Olympic sports for the 2027 Games."),
        ("BALI", "TRAVEL", "bali", "Papua travel ban blamed on officer's field error",
         "12 Papuans barred in Bali; minister says it was no order from above."),
        ("KOTA KINABALU", "POWER", "sabah", "Sabah power crews race to restore supply",
         "Repairs press on amid bad weather and strained grid infrastructure."),
        ("YANGON", "MYANMAR", "yangon", "Suu Kyi's son makes first call in five years",
         "First phone call with his detained mother since 2021."),
        ("ASADABAD", "BLAST", "asadabad", "School blast kills 10 in eastern Afghanistan",
         "Blast near Asadabad, Kunar; 10 killed and 110 injured."),
        ("COLOMBO", "FAITH", "colombo", "Sri Lanka marks 60 years of world Buddhist council",
         "Indonesia's religious affairs minister joins the anniversary."),
        ("ISLAMABAD", "SECURITY", "islamabad", "Pakistan, Turkiye and Saudi Arabia hold security talks",
         "High-level defence talks open in Islamabad amid regional worries."),
        ("TASHKENT", "BORDER", "tashkent", "Uzbekistan and Kazakhstan reopen main border post",
         "Post can serve up to 100,000 travellers a day."),
        ("ABU DHABI", "TRADE", "abudhabi", "Indonesia-UAE trade target set at US$8 billion",
         "Jakarta aims to push bilateral trade past US$8 billion by 2027."),
        ("ADEN", "HIJACK", "aden", "Gunmen briefly seize cargo ship off Yemen",
         "Armed men boarded a Gulf of Aden vessel, then left it."),
    ]
    cw = CW / 5
    row_h = 168
    for r in range(2):
        y0 = hero_end + 8 + r * row_h
        for c in range(5):
            i = r * 5 + c
            city, tag, kind, hl, sm = cards[i]
            x = M + c * cw
            header_row(d, x + 3, y0, cw - 8, city, tag)
            scene(d, [x + 3, y0 + 18, x + cw - 5, y0 + 66], kind, 4 + i)
            card_body(d, x + 3, y0 + 72, cw - 8, hl, sm, "REPORTED", hf_size=13, sf_size=10)
        if r == 0:
            d.line([M, y0 + row_h - 4, W - M, y0 + row_h - 4], fill=(200, 190, 170), width=1)
    cards_end = hero_end + 8 + 2 * row_h

    # 9. Bottom: briefs left, map right
    by = cards_end + 6
    d.line([M, by - 2, W - M, by - 2], fill=(200, 190, 170), width=1)
    map_w = 340
    left_w = CW - map_w - 12
    f = font(SANS_B, 13)
    d.text((M, by + 2), "ALSO ON SATURDAY 28 NOVEMBER", font=f, fill=INK)
    d.text((W - M - map_w, by + 2), "WHERE IT HAPPENED", font=f, fill=INK)
    f2 = font(SANS, 9)
    t = "pins = story numbers"
    d.text((W - M - d.textlength(t, font=f2), by + 4), t, font=f2, fill=GREY)

    briefs = [
        (14, "GAZA", "MSF condemns strike near Gaza clinic"),
        (15, "WEST BANK", "Masked attackers beat four power workers"),
        (16, "TEHRAN", "Iran denies role in Kuwait drone attack"),
        (17, "KYIV", "Ukraine strikes now reach 1,500 miles"),
        (18, "KYIV", "Zelenskyy rebukes Trump over 'friend' Putin"),
        (19, "MADRID", "Spain's parties make final push before vote"),
        (20, "TIRANA", "Thousands clash with police in Tirana"),
        (21, "WASHINGTON", "Hackers breach US Air Force platform"),
        (22, "WASHINGTON", "Musk's million-satellite AI plan approved"),
        (23, "WASHINGTON", "Civil rights groups sue over ICE subpoena"),
        (24, "SAN JUAN", "Puerto Rico's 'Day of Anger' march"),
        (25, "MEXICO CITY", "UN rapporteur Albanese reaches Mexico City"),
        (26, "LIMA", "El Niño floods force evacuations"),
        (27, "BRASILIA", "Trabuco named Brazil finance minister"),
        (28, "ASUNCION", "Paraguay arrests ex-minister in bank probe"),
        (29, "QUITO", "Ecuador deploys 92,000 officers ahead of vote"),
        (30, "LIMA", "Military helicopter crash kills eight"),
        (31, "NAIROBI", "Court convicts cult leader over 123 deaths"),
        (32, "PRETORIA", "Ramaphosa leads funeral for Mlambo-Ngcuka"),
        (33, "DAKAR", "Beach soccer Africa Cup opens in Senegal"),
        (34, "CANBERRA", "Australia signs pact with Solomon Islands"),
        (35, "MELBOURNE", "Victoria votes in tight state election"),
    ]
    fb = font(SANS, 10)
    fbn = font(SANS_B, 10)
    col_w = left_w / 2
    row_h2 = 16
    for idx, (n, city, hl) in enumerate(briefs):
        col = 0 if idx < 11 else 1
        row = idx % 11
        x = M + col * col_w
        y = by + 24 + row * row_h2
        d.text((x, y), f"{n}.", font=fbn, fill=RED)
        d.text((x + 24, y), city + " —", font=fbn, fill=INK)
        cx = x + 24 + d.textlength(city + " — ", font=fbn)
        d.text((cx, y), hl, font=fb, fill=INK)
    # map
    mx0, my0 = W - M - map_w, by + 22
    mx1, my1 = W - M, by + 22 + 190
    d.rectangle([mx0, my0, mx1, my1], fill=MAPBG)
    NA = [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 72), (-55, 60), (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-95, 17), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-165, 60)]
    SA = [(-80, 10), (-75, 5), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-72, -20), (-80, -5), (-81, 2)]
    AF = [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (20, -35), (15, -25), (12, -10), (9, 0), (-8, 5)]
    EU = [(-6, 36), (0, 38), (3, 42), (7, 44), (10, 44), (12, 42), (15, 40), (18, 40), (19, 42), (22, 38), (23, 40), (26, 40), (28, 41), (30, 45), (30, 52), (30, 60), (30, 68), (28, 70), (20, 70), (15, 68), (12, 65), (10, 62), (8, 59), (6, 58), (8, 57), (10, 55), (8, 54), (5, 53), (2, 51), (0, 50), (-2, 48), (-2, 46), (-4, 44), (-9, 43), (-9, 38), (-8, 37)]
    UK = [(-5, 50), (-4, 53), (-5, 56), (-3, 58.5), (-1, 57.5), (0, 54), (1, 52.5), (0, 51), (-2, 50.5)]
    AS = [(30, 62), (40, 68), (60, 69), (80, 73), (100, 77), (120, 73), (140, 72), (160, 70), (178, 66), (170, 60), (158, 52), (140, 40), (130, 33), (122, 30), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (80, 15), (75, 8), (70, 20), (60, 25), (50, 29), (43, 12), (40, 20), (35, 30), (30, 36), (28, 42), (30, 46), (30, 55)]
    AU = [(116, -24), (116, -31), (121, -34), (130, -33), (139, -37), (148, -38), (153, -28), (150, -22), (146, -19), (142, -15), (137, -17), (132, -18), (127, -20), (122, -22), (117, -23)]
    SUMATRA = [(95, 6), (98, 4), (101, 1), (104, -2), (106, -5), (105, -6.5), (103, -4), (100, 0), (97, 3), (95, 5)]
    JAVA = [(100, -5.5), (104, -5.5), (108, -6), (112, -6.5), (116, -7), (118, -7.5), (118, -10), (114, -10), (110, -9.5), (106, -9), (102, -8.5), (100, -7.5)]
    BALI = [(116, -7), (120, -7.5), (124, -8), (128, -8.5), (128, -11), (124, -10.5), (120, -10), (116, -9.5)]
    BORNEO = [(109, 2), (112, 3), (115, 1), (117, -2), (115, -4), (111, -3), (109, 0)]
    NEWGUINEA = [(133, -2), (137, -3), (141, -4), (141, -8), (137, -8.5), (133, -6)]
    mw, mh = mx1 - mx0, my1 - my0

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (90 - lat) / 180 * mh)

    for poly in (NA, SA, AF, EU, UK, AS, AU, SUMATRA, JAVA, BALI, BORNEO, NEWGUINEA):
        d.polygon([proj(lo, la) for lo, la in poly], fill=CREAM)
    f3 = font(SANS_I, 10)
    d.text(proj(-60, 38), "ATLANTIC", font=f3, fill=(200, 210, 230))
    d.text(proj(-150, -5), "PACIFIC OCEAN", font=f3, fill=(200, 210, 230))
    pins = [
        (1, 121.6, 25.0), (2, 4.4, 50.8), (3, 46.7, 24.7), (4, 106.8, -6.2),
        (5, 115.2, -8.7), (6, 116.1, 6.0), (7, 96.2, 16.8), (8, 71.1, 34.9),
        (9, 79.9, 6.9), (10, 73.1, 33.7), (11, 69.2, 41.3), (12, 54.4, 24.5),
        (13, 45.0, 12.8),
    ]
    nudge = {1: (10, -12), 3: (-18, -10), 4: (-4, 1), 5: (10, 1), 6: (14, -10),
             7: (-14, -2), 8: (-20, 6), 9: (2, 12), 10: (16, -14), 11: (-16, -16),
             12: (8, 18), 13: (-12, 10)}
    for n, lo, la in pins:
        px, py = proj(lo, la)
        dx, dy = nudge.get(n, (0, 0))
        num_badge(d, px + dx, py + dy, n)
    map_end = my1

    # 10. Date check
    y = map_end + 8
    d.rectangle([M, y, W - M, y + 42], outline=RED, width=2)
    f = font(SANS_B, 12)
    d.text((M + 10, y + 5), "DATE CHECK", font=f, fill=RED)
    t = ("Every story on this page happened, or was first reported, on Saturday "
         "28 November 2026 (in any time zone). All 35 items come from Mana's "
         "28 Nov summary of the day's events.")
    text_block(d, M + 10, y + 21, t, font(SANS, 11), INK, CW - 20, 14)

    # 11. Sources
    y += 48
    d.text((M, y), "Sources: Mana's 28 Nov summary · Scenes are drawn illustrations, not photographs.",
           font=font(SANS, 10), fill=GREY)

    # 12. Footer
    y += 18
    d.rectangle([M, y, W - M, y + 26], fill=NAVY)
    f = font(SANS_B, 12)
    d.text((M + 10, y + 5), "THE WORLD IN ONE DAY", font=f, fill=GOLD)
    t = "SATURDAY 28 NOVEMBER 2026 · ONE PAGE"
    d.text((W - M - 10 - d.textlength(t, font=f), y + 5), t, font=f, fill=GOLD)

    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png")


if __name__ == "__main__":
    main()
