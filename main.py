#!/usr/bin/env python3
"""World Dispatch — Saturday 28 November 2026: The World in One Day.

A one-page newspaper front page, 1312x1199, drawn entirely with PIL.
35 stories from Mana's 28 Nov 2026 summary (7 regions, outside Indonesia).
Layout follows the World Dispatch example of Friday 27 Nov 2026:
masthead + navy ticker, 4x3 featured cards, three numbered lists,
GLOBAL SNAPSHOT map, STORY LOCATOR map, THE DAY IN UTC / DATE CHECK /
EARLIER EVENTS boxes, navy sources strip.

Deterministic: no randomness, no timestamps, no network. Rebuilds
byte-identical. Writes /output/entry.png (literal path, from any cwd).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1312, 1199
M = 14  # outer margin

PAPER = (251, 246, 233)
CREAM = (247, 241, 222)
NAVY = (13, 42, 67)
MAPBG = (18, 58, 90)
RED = (176, 32, 32)
GOLD = (201, 162, 39)
GREEN = (30, 125, 79)
INK = (28, 28, 28)
GREY = (96, 96, 96)
SKY = (146, 196, 228)
SKY_DUSK = (38, 62, 110)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, f, fill, maxw, lh, max_lines=None):
    lines = wrap(d, text, f, maxw)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=f, fill=fill)
    return y + len(lines) * lh


def num_badge(d, cx, cy, n, r=10, bg=NAVY, fg=(255, 255, 255)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg, outline=(255, 255, 255), width=1)
    s = str(n)
    f = font(SANS_B, 11 if len(s) < 2 else 10)
    d.text((cx, cy), s, font=f, fill=fg, anchor="mm")


def card_num_badge(d, x, y, n):
    """Square navy badge with a clean two-digit number, top-left of a card."""
    d.rounded_rectangle([x, y, x + 30, y + 22], radius=3, fill=NAVY)
    d.text((x + 15, y + 11), "%02d" % n, font=font(SANS_B, 13),
           fill=(255, 255, 255), anchor="mm")


def official_badge(d, x, y):
    f = font(SANS_B, 9)
    t = "OFFICIAL"
    w = d.textlength(t, font=f) + 12
    d.rounded_rectangle([x - w, y, x, y + 17], radius=8, fill=GREEN)
    d.text((x - w / 2, y + 8), t, font=f, fill=(255, 255, 255), anchor="mm")


def text_num_badge(d, x, y, n):
    """Small navy number badge for the card text row (left of region label)."""
    d.rounded_rectangle([x, y, x + 26, y + 15], radius=3, fill=NAVY)
    d.text((x + 13, y + 7), "%02d" % n, font=font(SANS_B, 11),
           fill=(255, 255, 255), anchor="mm")


def official_badge_text(d, x_right, y):
    """Small green OFFICIAL pill for the card text row (right end)."""
    f = font(SANS_B, 8)
    t = "OFFICIAL"
    w = d.textlength(t, font=f) + 10
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], radius=7,
                        fill=GREEN)
    d.text((x_right - w / 2, y + 7), t, font=f, fill=(255, 255, 255),
           anchor="mm")


class S:
    """Scene painter: draws inside one card's picture box in 0..1 coords."""

    def __init__(self, d, x0, y0, x1, y1):
        self.d = d
        self.x0, self.y0 = x0, y0
        self.w, self.h = x1 - x0, y1 - y0

    def X(self, fx):
        return self.x0 + fx * self.w

    def Y(self, fy):
        return self.y0 + fy * self.h

    def R(self, fx0, fy0, fx1, fy1, fill, outline=None, width=1):
        self.d.rectangle([self.X(fx0), self.Y(fy0), self.X(fx1), self.Y(fy1)],
                         fill=fill, outline=outline, width=width)

    def E(self, fx0, fy0, fx1, fy1, fill, outline=None, width=1):
        self.d.ellipse([self.X(fx0), self.Y(fy0), self.X(fx1), self.Y(fy1)],
                       fill=fill, outline=outline, width=width)

    def EC(self, fx, fy, rx, ry, fill, outline=None, width=1):
        self.d.ellipse([self.X(fx) - rx * self.w, self.Y(fy) - ry * self.h,
                        self.X(fx) + rx * self.w, self.Y(fy) + ry * self.h],
                       fill=fill, outline=outline, width=width)

    def P(self, pts, fill=None, outline=None):
        self.d.polygon([(self.X(a), self.Y(b)) for a, b in pts],
                       fill=fill, outline=outline)

    def LN(self, fx0, fy0, fx1, fy1, fill, width=1):
        self.d.line([self.X(fx0), self.Y(fy0), self.X(fx1), self.Y(fy1)],
                    fill=fill, width=width)

    def cloud(self, fx, fy, s, fill=(255, 255, 255)):
        for dx, dy, rx in [(-0.055, 0.01, 0.045), (0, -0.015, 0.06),
                           (0.055, 0.01, 0.045), (0, 0.02, 0.055)]:
            self.EC(fx + dx * s, fy + dy * s, rx * s, rx * s * 0.55, fill)

    def sun(self, fx, fy, r, fill=(255, 214, 90)):
        self.EC(fx, fy, r, r * self.w / self.h, fill)

    def star5(self, fx, fy, r, fill=(255, 255, 255)):
        import math
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((fx + rr * math.cos(ang),
                        fy + rr * math.sin(ang) * self.w / self.h))
        self.P(pts, fill=fill)

    def burst(self, fx, fy, r, fill=(255, 160, 40)):
        import math
        pts = []
        for i in range(24):
            ang = i * math.pi / 12
            rr = r if i % 2 == 0 else r * 0.55
            pts.append((fx + rr * math.cos(ang),
                        fy + rr * math.sin(ang) * self.w / self.h))
        self.P(pts, fill=fill)

    def person(self, fx, fy_feet, shirt, skin=(232, 180, 140), s=1.0):
        self.EC(fx, fy_feet - 0.155 * s, 0.028 * s, 0.028 * s * self.w / self.h, skin)
        self.R(fx - 0.022 * s, fy_feet - 0.125 * s, fx + 0.022 * s,
               fy_feet - 0.045 * s, shirt)
        self.LN(fx - 0.012 * s, fy_feet - 0.045 * s, fx - 0.012 * s, fy_feet,
                (40, 40, 40), width=2)
        self.LN(fx + 0.012 * s, fy_feet - 0.045 * s, fx + 0.012 * s, fy_feet,
                (40, 40, 40), width=2)

    def flagpole(self, fx, fy_top, fy_base):
        self.LN(fx, fy_top, fx, fy_base, (70, 70, 70), width=2)
        self.EC(fx, fy_top, 0.008, 0.008 * self.w / self.h, (212, 175, 55))

    def waves(self, fy, fill=(255, 255, 255), n=4):
        for i in range(n):
            fx = 0.06 + i * 0.24
            self.d.arc([self.X(fx), self.Y(fy) - 4, self.X(fx + 0.14),
                        self.Y(fy) + 6], 200, 340, fill=fill, width=2)


# ---------------------------------------------------------------- scenes 1-6
def scene1(s):
    """Riyadh night: missile intercepted over a detailed skyline."""
    s.R(0, 0, 1, 1, (24, 34, 66))
    for fx, fy in [(0.06, 0.10), (0.16, 0.06), (0.28, 0.13), (0.38, 0.07),
                   (0.52, 0.12), (0.66, 0.06), (0.74, 0.13), (0.94, 0.09)]:
        s.star5(fx, fy, 0.011, (255, 255, 255))
    s.EC(0.85, 0.15, 0.05, 0.05 * s.w / s.h, (240, 230, 180))
    s.EC(0.875, 0.14, 0.045, 0.045 * s.w / s.h, (24, 34, 66))
    # searchlight beams sweeping up from the rooftops
    s.d.line([s.X(0.18), s.Y(0.62), s.X(0.10), s.Y(0.20)],
             fill=(190, 200, 225), width=3)
    s.d.line([s.X(0.82), s.Y(0.62), s.X(0.90), s.Y(0.18)],
             fill=(190, 200, 225), width=3)
    # skyline: Kingdom Centre tower + blocks + mosque dome/minaret
    s.R(0, 0.62, 1, 1, (12, 18, 38))
    s.R(0.03, 0.74, 0.11, 0.98, (52, 66, 96))
    s.R(0.13, 0.68, 0.23, 0.98, (44, 58, 88))
    s.P([(0.40, 0.98), (0.40, 0.42), (0.48, 0.28), (0.56, 0.42), (0.56, 0.98)],
        fill=(62, 78, 112))
    s.P([(0.44, 0.37), (0.48, 0.29), (0.52, 0.37)], fill=(24, 34, 66))
    s.R(0.60, 0.72, 0.70, 0.98, (48, 62, 92))
    s.R(0.72, 0.66, 0.82, 0.98, (52, 66, 96))
    s.R(0.84, 0.76, 0.92, 0.98, (44, 58, 88))
    s.R(0.94, 0.70, 0.99, 0.98, (52, 66, 96))
    # mosque dome + minaret, far right of the tower
    s.E(0.315, 0.68, 0.375, 0.76, (72, 88, 122))
    s.R(0.30, 0.76, 0.39, 0.98, (56, 70, 100))
    s.LN(0.345, 0.68, 0.345, 0.60, (72, 88, 122), width=2)
    s.LN(0.945, 0.70, 0.945, 0.50, (72, 88, 122), width=3)
    s.EC(0.945, 0.49, 0.012, 0.012 * s.w / s.h, (255, 214, 120))
    # lit windows, two rows per building
    for fx in (0.05, 0.085, 0.15, 0.19, 0.43, 0.47, 0.51, 0.53, 0.63, 0.67,
               0.75, 0.79, 0.86, 0.90, 0.96, 0.33, 0.36):
        for fy in (0.76, 0.82, 0.88, 0.94):
            if (int(fx * 100) + int(fy * 100)) % 3:
                s.R(fx, fy, fx + 0.012, fy + 0.02, (255, 214, 120))
    # street level: road + car headlights
    s.R(0, 0.95, 1, 1, (8, 12, 26))
    for fx in (0.10, 0.30, 0.55, 0.78, 0.92):
        s.EC(fx, 0.975, 0.008, 0.008 * s.w / s.h, (255, 240, 180))
    # interceptor trail arcing up to the burst + second trail
    s.LN(0.28, 0.95, 0.52, 0.40, (255, 255, 255), width=3)
    s.LN(0.28, 0.95, 0.52, 0.40, (255, 180, 60), width=1)
    s.LN(0.70, 0.95, 0.60, 0.46, (220, 220, 220), width=2)
    s.burst(0.56, 0.36, 0.085, (255, 160, 40))
    s.burst(0.56, 0.36, 0.05, (255, 220, 90))
    for fx, fy in [(0.46, 0.28), (0.66, 0.30), (0.60, 0.24), (0.50, 0.44)]:
        s.EC(fx, fy, 0.008, 0.008 * s.w / s.h, (255, 200, 100))
    s.cloud(0.24, 0.30, 1.0, fill=(200, 210, 230))
    s.cloud(0.78, 0.52, 0.9, fill=(180, 190, 215))


def scene2(s):
    """Gulf of Oman: detailed US warship and merchant vessel, smoke."""
    s.R(0, 0, 1, 0.55, SKY)
    s.cloud(0.16, 0.12, 1.1)
    s.cloud(0.60, 0.09, 0.9)
    s.sun(0.88, 0.15, 0.045)
    # seagulls
    for fx, fy in [(0.42, 0.14), (0.50, 0.10), (0.34, 0.20)]:
        s.d.line([s.X(fx - 0.02), s.Y(fy), s.X(fx), s.Y(fy - 0.012),
                  s.X(fx + 0.02), s.Y(fy)], fill=(60, 60, 60), width=1)
    s.R(0, 0.55, 1, 1, (28, 88, 128))
    s.R(0, 0.55, 1, 0.62, (52, 128, 170))
    s.waves(0.68, n=4)
    s.waves(0.82, n=4)
    s.waves(0.94, n=4)
    # grey warship, left: pointed bow, hull, deck, superstructure
    s.P([(0.04, 0.68), (0.06, 0.58), (0.44, 0.58), (0.44, 0.68)],
        fill=(90, 96, 104))
    s.P([(0.04, 0.68), (0.06, 0.62), (0.44, 0.62), (0.44, 0.68)],
        fill=(60, 66, 74))
    s.R(0.10, 0.50, 0.20, 0.58, (110, 116, 124))
    s.R(0.23, 0.44, 0.31, 0.58, (110, 116, 124))
    # bridge windows
    for fx in (0.11, 0.14, 0.17, 0.24, 0.27, 0.30):
        s.R(fx, 0.52, fx + 0.02, 0.55, (30, 50, 70))
    # funnel with black top
    s.R(0.33, 0.46, 0.37, 0.58, (120, 126, 134))
    s.R(0.33, 0.46, 0.37, 0.49, (40, 40, 40))
    # radar mast + rotating bar + antenna
    s.LN(0.27, 0.44, 0.27, 0.30, (70, 76, 84), width=3)
    s.LN(0.23, 0.31, 0.31, 0.31, (70, 76, 84), width=2)
    s.LN(0.27, 0.30, 0.27, 0.26, (70, 76, 84), width=2)
    s.EC(0.27, 0.25, 0.008, 0.008 * s.w / s.h, (220, 40, 40))
    # forward gun turret + long barrel
    s.R(0.075, 0.54, 0.13, 0.58, (80, 86, 94))
    s.LN(0.075, 0.56, 0.02, 0.53, (60, 66, 74), width=3)
    # hull number + lifeboat + wake foam
    s.d.text((s.X(0.16), s.Y(0.615)), "51", font=font(SANS_B, 11),
             fill=(255, 255, 255), anchor="lm")
    s.R(0.36, 0.585, 0.42, 0.615, (220, 110, 30))
    s.d.arc([s.X(0.02), s.Y(0.70) - 3, s.X(0.16), s.Y(0.70) + 5], 200, 340,
            fill=(255, 255, 255), width=2)
    s.d.arc([s.X(0.30), s.Y(0.70) - 3, s.X(0.44), s.Y(0.70) + 5], 200, 340,
            fill=(255, 255, 255), width=2)
    # US flag, bigger, on the stern mast
    s.LN(0.42, 0.58, 0.42, 0.40, (70, 76, 84), width=2)
    s.R(0.42, 0.40, 0.52, 0.50, (178, 34, 52))
    for i in range(3):
        s.R(0.42, 0.42 + i * 0.03, 0.52, 0.44 + i * 0.03, (255, 255, 255))
    s.R(0.42, 0.40, 0.46, 0.45, (30, 50, 110))
    for fx in (0.43, 0.45):
        for fy in (0.415, 0.435):
            s.EC(fx, fy, 0.004, 0.004 * s.w / s.h, (255, 255, 255))
    # merchant ship with two stacked container rows, right
    s.R(0.56, 0.64, 0.97, 0.74, (40, 44, 52))
    s.R(0.56, 0.64, 0.97, 0.67, (70, 74, 82))
    for i, c in enumerate([(200, 60, 40), (40, 120, 180), (220, 170, 40),
                           (60, 160, 90)]):
        s.R(0.585 + i * 0.095, 0.54, 0.665 + i * 0.095, 0.64, c)
        s.R(0.60 + i * 0.095, 0.47, 0.65 + i * 0.095, 0.54,
            (c[0] // 2 + 80, c[1] // 2 + 60, c[2] // 2 + 60))
    s.R(0.93, 0.52, 0.965, 0.64, (230, 230, 230))
    for fy in (0.54, 0.58, 0.61):
        s.R(0.935, fy, 0.955, fy + 0.015, (40, 60, 90))
    # deck crane arm
    s.LN(0.60, 0.64, 0.60, 0.42, (90, 90, 90), width=3)
    s.LN(0.60, 0.42, 0.72, 0.42, (90, 90, 90), width=2)
    s.LN(0.72, 0.42, 0.72, 0.48, (90, 90, 90), width=2)
    # smoke plume above the merchant ship + burst
    s.cloud(0.74, 0.34, 1.5, fill=(110, 110, 110))
    s.cloud(0.80, 0.26, 1.2, fill=(140, 140, 140))
    s.cloud(0.68, 0.42, 1.1, fill=(130, 130, 130))
    s.burst(0.72, 0.48, 0.05, (255, 140, 30))
    s.burst(0.72, 0.48, 0.028, (255, 210, 80))


def scene3(s):
    """Los Angeles quake: leaning tower, cracked road, seismograph on ground."""
    s.R(0, 0, 1, 0.6, (150, 200, 232))
    s.cloud(0.2, 0.12, 1.0)
    s.cloud(0.7, 0.08, 0.9)
    s.sun(0.86, 0.14, 0.05)
    # skyline
    s.R(0, 0.6, 1, 1, (110, 120, 130))
    s.R(0.03, 0.44, 0.12, 0.98, (70, 82, 100))
    s.R(0.14, 0.32, 0.24, 0.98, (60, 72, 92))
    s.P([(0.14, 0.32), (0.19, 0.24), (0.24, 0.32)], fill=(60, 72, 92))
    s.R(0.27, 0.50, 0.37, 0.98, (76, 88, 106))
    s.R(0.40, 0.40, 0.50, 0.98, (66, 78, 96))
    s.R(0.54, 0.52, 0.64, 0.98, (76, 88, 106))
    s.R(0.82, 0.48, 0.92, 0.98, (70, 82, 100))
    # LEANING tower (tilted right) with a jagged crack down its face
    s.P([(0.68, 0.98), (0.68, 0.36), (0.78, 0.30), (0.82, 0.98)],
        fill=(58, 70, 90))
    s.d.line([s.X(0.72), s.Y(0.34), s.X(0.74), s.Y(0.48), s.X(0.71),
              s.Y(0.62), s.X(0.75), s.Y(0.78), s.X(0.73), s.Y(0.95)],
             fill=(20, 22, 28), width=3)
    for fx in (0.05, 0.17, 0.21, 0.30, 0.44, 0.57, 0.85):
        for fy in (0.5, 0.58, 0.66, 0.74, 0.82, 0.9):
            if (int(fx * 100) + int(fy * 100)) % 4:
                s.R(fx, fy, fx + 0.014, fy + 0.025, (190, 220, 240))
    for fy in (0.42, 0.52, 0.62, 0.72, 0.82, 0.92):
        s.R(0.70 + (0.98 - fy) * 0.03, fy, 0.72 + (0.98 - fy) * 0.03,
            fy + 0.02, (190, 220, 240))
    # cracked ground / road in front
    s.R(0, 0.86, 1, 1, (96, 88, 76))
    s.d.line([s.X(0.28), s.Y(0.86), s.X(0.34), s.Y(0.93), s.X(0.30), s.Y(1.0)],
             fill=(30, 26, 22), width=4)
    s.d.line([s.X(0.58), s.Y(0.86), s.X(0.54), s.Y(0.92), s.X(0.60), s.Y(0.97)],
             fill=(30, 26, 22), width=4)
    s.d.line([s.X(0.44), s.Y(0.86), s.X(0.47), s.Y(0.91), s.X(0.43), s.Y(0.96)],
             fill=(30, 26, 22), width=2)
    # dust clouds at the tower base
    s.cloud(0.68, 0.90, 1.2, fill=(210, 195, 170))
    s.cloud(0.80, 0.93, 1.0, fill=(220, 205, 180))
    # seismograph machine ON THE GROUND, right: instrument box + paper roll
    s.R(0.86, 0.86, 0.97, 0.97, (70, 70, 78))
    s.R(0.875, 0.875, 0.955, 0.905, (200, 220, 230))
    s.d.line([s.X(0.88), s.Y(0.89), s.X(0.90), s.Y(0.885), s.X(0.91),
              s.Y(0.90), s.X(0.93), s.Y(0.885), s.X(0.95), s.Y(0.89)],
             fill=(176, 32, 32), width=2)
    s.EC(0.915, 0.845, 0.012, 0.012 * s.w / s.h, (200, 200, 200),
         outline=(40, 40, 40), width=1)
    s.LN(0.915, 0.86, 0.915, 0.885, (40, 40, 40), width=1)
    # fallen traffic-light pole, left
    s.LN(0.06, 0.98, 0.24, 0.88, (50, 50, 50), width=4)
    s.R(0.20, 0.84, 0.26, 0.92, (30, 30, 30))
    s.EC(0.23, 0.855, 0.008, 0.008 * s.w / s.h, (220, 40, 40))
    s.EC(0.23, 0.88, 0.008, 0.008 * s.w / s.h, (230, 180, 40))
    s.EC(0.23, 0.905, 0.008, 0.008 * s.w / s.h, (40, 160, 60))
    # tilted palm + two people running
    s.LN(0.10, 0.98, 0.16, 0.62, (60, 45, 25), width=4)
    for dx, dy in [(-0.07, -0.02), (-0.04, -0.07), (0.04, -0.07),
                   (0.07, -0.02), (0, -0.08)]:
        s.LN(0.16, 0.62, 0.16 + dx, 0.62 + dy, (50, 150, 70), width=3)
    s.person(0.42, 0.99, (200, 60, 40), s=0.85)
    s.person(0.50, 0.99, (40, 90, 180), s=0.85)


def scene4(s):
    """East Coast Thanksgiving storm: snow, houses, buried car, snowman."""
    s.R(0, 0, 1, 0.62, (165, 185, 208))
    s.cloud(0.2, 0.10, 1.4, fill=(220, 228, 236))
    s.cloud(0.65, 0.07, 1.2, fill=(220, 228, 236))
    s.cloud(0.45, 0.20, 1.0, fill=(225, 232, 238))
    s.R(0, 0.62, 1, 1, (235, 240, 246))
    # snow-covered pine trees
    for fx, fy in [(0.46, 0.95), (0.94, 0.95)]:
        s.P([(fx - 0.05, fy), (fx, fy - 0.30), (fx + 0.05, fy)],
            fill=(50, 110, 70))
        s.P([(fx - 0.035, fy - 0.20), (fx, fy - 0.30), (fx + 0.035, fy - 0.20)],
            fill=(255, 255, 255))
    # three snow-covered houses
    for hx, hw, hc in [(0.04, 0.26, (150, 90, 70)), (0.34, 0.24, (90, 110, 150)),
                       (0.62, 0.26, (170, 140, 90))]:
        s.R(hx, 0.72, hx + hw, 0.97, hc)
        s.P([(hx - 0.02, 0.72), (hx + hw / 2, 0.58), (hx + hw + 0.02, 0.72)],
            fill=(255, 255, 255))
        s.R(hx + hw * 0.42, 0.82, hx + hw * 0.58, 0.97, (70, 50, 40))
        s.R(hx + hw * 0.12, 0.78, hx + hw * 0.28, 0.88, (255, 230, 150))
        s.R(hx + hw * 0.68, 0.78, hx + hw * 0.86, 0.88, (255, 230, 150))
        # chimney + smoke
        s.R(hx + hw * 0.70, 0.58, hx + hw * 0.78, 0.68, (120, 90, 80))
        s.cloud(hx + hw * 0.74, 0.50, 0.5, fill=(225, 228, 232))
    # car buried in snow, only roof + windows show
    s.E(0.16, 0.90, 0.30, 0.99, (250, 250, 252))
    s.R(0.19, 0.88, 0.27, 0.93, (150, 180, 200))
    s.R(0.19, 0.88, 0.23, 0.93, (90, 130, 170))
    # fallen power pole with sagging wires + standing pole
    s.LN(0.40, 0.98, 0.58, 0.66, (60, 45, 30), width=4)
    s.LN(0.56, 0.70, 0.62, 0.66, (60, 45, 30), width=3)
    s.d.line([s.X(0.58), s.Y(0.66), s.X(0.72), s.Y(0.78), s.X(0.86), s.Y(0.70)],
             fill=(40, 40, 40), width=1)
    s.d.line([s.X(0.58), s.Y(0.66), s.X(0.70), s.Y(0.84), s.X(0.82), s.Y(0.78)],
             fill=(40, 40, 40), width=1)
    s.LN(0.90, 0.98, 0.90, 0.55, (60, 45, 30), width=4)
    s.LN(0.85, 0.58, 0.95, 0.58, (60, 45, 30), width=3)
    # street lamp glowing in the snow
    s.LN(0.335, 0.98, 0.335, 0.68, (50, 50, 50), width=3)
    s.EC(0.335, 0.66, 0.02, 0.02 * s.w / s.h, (255, 230, 140))
    s.EC(0.335, 0.66, 0.045, 0.045 * s.w / s.h, (255, 230, 140))
    # snowman with carrot + stick arms
    s.EC(0.70, 0.93, 0.035, 0.035 * s.w / s.h, (255, 255, 255))
    s.EC(0.70, 0.85, 0.028, 0.028 * s.w / s.h, (255, 255, 255))
    s.EC(0.70, 0.78, 0.022, 0.022 * s.w / s.h, (255, 255, 255))
    s.P([(0.70, 0.775), (0.70, 0.795), (0.735, 0.785)], fill=(230, 120, 30))
    s.LN(0.675, 0.85, 0.63, 0.80, (90, 60, 40), width=2)
    s.LN(0.725, 0.85, 0.77, 0.80, (90, 60, 40), width=2)
    # mailbox + footprints + snowflakes
    s.R(0.55, 0.90, 0.60, 0.95, (40, 70, 130))
    s.LN(0.575, 0.95, 0.575, 0.99, (60, 60, 60), width=2)
    for fx, fy in [(0.08, 0.20), (0.28, 0.30), (0.50, 0.15), (0.72, 0.28),
                   (0.86, 0.35), (0.40, 0.45), (0.15, 0.50), (0.95, 0.20),
                   (0.60, 0.40), (0.05, 0.40)]:
        s.EC(fx, fy, 0.008, 0.008 * s.w / s.h, (255, 255, 255))
        s.LN(fx - 0.008, fy, fx + 0.008, fy, (255, 255, 255), width=1)
    for i in range(4):
        s.EC(0.44 + i * 0.02, 0.985 - i * 0.004, 0.006,
             0.006 * s.w / s.h, (190, 195, 200))


def scene5(s):
    """El Nino floods: submerged street, rescue boat, rain, sandbags."""
    s.R(0, 0, 1, 0.5, (110, 130, 155))
    s.cloud(0.2, 0.08, 1.4, fill=(195, 200, 208))
    s.cloud(0.65, 0.05, 1.2, fill=(195, 200, 208))
    s.cloud(0.45, 0.18, 1.0, fill=(205, 210, 216))
    # half-submerged houses, one roof only
    s.R(0.04, 0.42, 0.30, 0.72, (170, 120, 80))
    s.P([(0.02, 0.42), (0.17, 0.30), (0.32, 0.42)], fill=(140, 60, 50))
    s.R(0.13, 0.55, 0.21, 0.72, (70, 50, 40))
    s.R(0.70, 0.46, 0.96, 0.74, (120, 140, 170))
    s.P([(0.68, 0.46), (0.83, 0.34), (0.98, 0.46)], fill=(90, 60, 60))
    s.R(0.79, 0.58, 0.87, 0.74, (70, 50, 40))
    s.P([(0.52, 0.66), (0.62, 0.58), (0.72, 0.66)], fill=(150, 70, 60))
    # leaning palm, half-submerged
    s.LN(0.38, 0.72, 0.44, 0.48, (60, 45, 25), width=4)
    for dx, dy in [(-0.06, -0.03), (-0.03, -0.07), (0.04, -0.06),
                   (0.06, -0.02)]:
        s.LN(0.44, 0.48, 0.44 + dx, 0.48 + dy, (50, 150, 70), width=3)
    # flood water
    s.R(0, 0.68, 1, 1, (70, 120, 150))
    s.waves(0.78, fill=(200, 225, 235), n=4)
    s.waves(0.9, fill=(200, 225, 235), n=4)
    # submerged car: roof + antenna poke out of the water
    s.R(0.08, 0.74, 0.20, 0.80, (180, 60, 50))
    s.R(0.11, 0.70, 0.17, 0.75, (140, 180, 200))
    s.LN(0.14, 0.70, 0.14, 0.62, (40, 40, 40), width=2)
    # street sign half under water
    s.LN(0.88, 0.98, 0.88, 0.60, (70, 70, 70), width=3)
    s.R(0.84, 0.60, 0.92, 0.68, (30, 110, 60))
    # rescue boat with three people, one waving
    s.P([(0.34, 0.80), (0.62, 0.80), (0.58, 0.90), (0.38, 0.90)],
        fill=(220, 90, 40))
    s.P([(0.34, 0.80), (0.62, 0.80), (0.60, 0.84), (0.36, 0.84)],
        fill=(240, 120, 60))
    s.person(0.42, 0.81, (30, 110, 200), s=0.9)
    s.person(0.52, 0.81, (220, 180, 40), s=0.9)
    s.person(0.58, 0.81, (40, 140, 90), s=0.9)
    s.LN(0.58, 0.68, 0.62, 0.58, (232, 180, 140), width=2)
    s.LN(0.47, 0.80, 0.47, 0.60, (90, 70, 50), width=2)
    s.R(0.47, 0.60, 0.54, 0.66, (255, 255, 255))
    # life ring floating + debris plank + barrel
    s.EC(0.72, 0.92, 0.035, 0.035 * s.w / s.h, (230, 90, 30),
         outline=(255, 255, 255), width=2)
    s.EC(0.72, 0.92, 0.018, 0.018 * s.w / s.h, (70, 120, 150))
    s.R(0.26, 0.93, 0.34, 0.955, (140, 100, 60))
    s.EC(0.82, 0.84, 0.02, 0.02 * s.w / s.h, (90, 110, 130))
    # sandbag row, right
    for fx in (0.90, 0.94, 0.98):
        s.E(fx - 0.025, 0.94, fx + 0.025, 0.985, (190, 170, 130),
            outline=(140, 120, 90))
    # heavy rain streaks
    for fx in (0.08, 0.20, 0.32, 0.44, 0.56, 0.68, 0.80, 0.92):
        s.LN(fx, 0.14, fx - 0.02, 0.26, (210, 220, 230), width=1)
        s.LN(fx, 0.32, fx - 0.02, 0.44, (210, 220, 230), width=1)
        s.LN(fx, 0.52, fx - 0.02, 0.62, (200, 215, 228), width=1)


def scene6(s):
    """EU budget summit: big EU flag, parliament, large table, big delegates."""
    s.R(0, 0, 1, 0.55, SKY)
    s.cloud(0.78, 0.10, 1.0)
    s.sun(0.90, 0.13, 0.04)
    # EU flag on a pole, left — bigger flag, bigger stars
    s.flagpole(0.06, 0.10, 0.95)
    s.R(0.06, 0.10, 0.40, 0.36, (0, 51, 153))
    for i in range(12):
        import math
        ang = i * math.pi / 6
        s.star5(0.23 + 0.115 * math.cos(ang), 0.23 + 0.10 * math.sin(ang),
                0.018, (255, 215, 0))
    # glass parliament building with hemicycle roof, right
    s.R(0.48, 0.44, 0.98, 0.95, (150, 180, 200))
    s.P([(0.48, 0.44), (0.73, 0.26), (0.98, 0.44)], fill=(170, 195, 212))
    for r in range(3):
        for c in range(6):
            s.R(0.52 + c * 0.07, 0.50 + r * 0.13, 0.57 + c * 0.07,
                0.58 + r * 0.13, (90, 130, 160))
    s.R(0.70, 0.58, 0.76, 0.95, (90, 60, 40))
    s.R(0, 0.72, 1, 1, (120, 130, 120))
    # delegates BEHIND the table — bigger (s=1.3)
    s.person(0.26, 0.82, (30, 60, 120), s=1.3)
    s.person(0.44, 0.82, (120, 30, 30), s=1.3)
    s.person(0.62, 0.82, (40, 100, 60), s=1.3)
    s.person(0.80, 0.82, (90, 60, 140), s=1.3)
    # negotiation table — bigger, with cloth + gold stars on its front
    s.R(0.16, 0.80, 0.88, 0.90, (110, 75, 45))
    s.R(0.16, 0.80, 0.88, 0.84, (0, 51, 153))
    for fx in (0.24, 0.38, 0.52, 0.66, 0.80):
        s.star5(fx, 0.82, 0.010, (255, 215, 0))
    # documents, microphones, glasses on the table
    for fx in (0.22, 0.40, 0.58, 0.76):
        s.R(fx - 0.035, 0.765, fx + 0.035, 0.80, (255, 255, 255))
        s.LN(fx - 0.02, 0.775, fx + 0.02, 0.775, (40, 40, 40), width=1)
        s.LN(fx - 0.02, 0.79, fx + 0.015, 0.79, (40, 40, 40), width=1)
    for fx in (0.31, 0.49, 0.67, 0.84):
        s.LN(fx, 0.80, fx, 0.745, (40, 40, 40), width=1)
        s.EC(fx, 0.74, 0.008, 0.008 * s.w / s.h, (30, 30, 30))
    # small member-state flags on the table
    for fx, c in [(0.28, (0, 51, 153)), (0.52, (220, 40, 40)),
                  (0.76, (30, 110, 60))]:
        s.LN(fx, 0.80, fx, 0.72, (70, 70, 70), width=1)
        s.R(fx, 0.72, fx + 0.05, 0.77, c)


# ---------------------------------------------------------------- scenes 7-12
def scene7(s):
    """Tirana protest: big double-headed eagle flag, clock tower, crowd."""
    s.R(0, 0, 1, 0.5, SKY)
    s.cloud(0.22, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    # Tirana clock tower, left
    s.R(0.04, 0.30, 0.12, 0.62, (200, 185, 150))
    s.P([(0.03, 0.30), (0.08, 0.22), (0.13, 0.30)], fill=(150, 60, 50))
    s.EC(0.08, 0.40, 0.028, 0.028 * s.w / s.h, (255, 255, 255),
         outline=(40, 40, 40), width=1)
    s.LN(0.08, 0.40, 0.08, 0.375, (40, 40, 40), width=1)
    s.LN(0.08, 0.40, 0.095, 0.40, (40, 40, 40), width=1)
    s.R(0.065, 0.48, 0.095, 0.54, (90, 60, 40))
    # city blocks + pyramid of Tirana
    s.R(0.16, 0.36, 0.30, 0.62, (180, 160, 130))
    s.R(0.86, 0.40, 0.98, 0.62, (170, 150, 125))
    s.P([(0.32, 0.62), (0.44, 0.44), (0.56, 0.62)], fill=(235, 235, 230))
    s.R(0, 0.62, 1, 1, (200, 190, 170))
    # Albanian flag on a pole — BIG, with a detailed double-headed eagle
    s.flagpole(0.60, 0.08, 0.62)
    s.R(0.60, 0.08, 0.92, 0.34, (204, 0, 0))
    # eagle body + wings with feather scallops
    s.E(0.74, 0.16, 0.78, 0.30, (15, 15, 15))
    s.P([(0.66, 0.14), (0.74, 0.20), (0.70, 0.30), (0.64, 0.24)],
        fill=(15, 15, 15))
    s.P([(0.86, 0.14), (0.78, 0.20), (0.82, 0.30), (0.88, 0.24)],
        fill=(15, 15, 15))
    for fy in (0.17, 0.21, 0.25):
        s.d.arc([s.X(0.63), s.Y(fy) - 3, s.X(0.73), s.Y(fy) + 5], 90, 270,
                fill=(204, 0, 0), width=1)
        s.d.arc([s.X(0.79), s.Y(fy) - 3, s.X(0.89), s.Y(fy) + 5], 270, 90,
                fill=(204, 0, 0), width=1)
    # two heads with beaks
    s.EC(0.745, 0.125, 0.016, 0.016 * s.w / s.h, (15, 15, 15))
    s.EC(0.775, 0.125, 0.016, 0.016 * s.w / s.h, (15, 15, 15))
    s.P([(0.73, 0.12), (0.715, 0.135), (0.73, 0.14)], fill=(255, 200, 60))
    s.P([(0.79, 0.12), (0.805, 0.135), (0.79, 0.14)], fill=(255, 200, 60))
    # tail feathers fanning down
    for dx in (-0.02, 0, 0.02):
        s.LN(0.76 + dx, 0.30, 0.76 + dx * 2, 0.335, (15, 15, 15), width=2)
    # crowd of demonstrators with placards
    for i, (fx, shirt) in enumerate([(0.14, (200, 60, 40)), (0.26, (40, 90, 180)),
                                     (0.38, (220, 170, 40)), (0.50, (60, 140, 80)),
                                     (0.88, (150, 60, 160)), (0.97, (40, 120, 160))]):
        s.person(fx, 0.97, shirt, s=1.0)
        if i % 2 == 0:
            s.LN(fx, 0.80, fx, 0.62, (90, 70, 50), width=2)
            s.R(fx - 0.05, 0.55, fx + 0.05, 0.62, (255, 255, 255),
                outline=(40, 40, 40), width=1)
            s.LN(fx - 0.035, 0.585, fx + 0.035, 0.585, (176, 32, 32), width=2)
            s.LN(fx - 0.035, 0.60, fx + 0.02, 0.60, (40, 40, 40), width=1)
    # police line with big shields, centre-right
    for fx in (0.62, 0.71, 0.80):
        s.person(fx, 0.97, (20, 30, 60), s=1.05)
        s.R(fx - 0.055, 0.72, fx - 0.005, 0.93, (40, 60, 110),
            outline=(20, 30, 60), width=1)
        s.R(fx - 0.04, 0.78, fx - 0.02, 0.86, (200, 210, 230))
        # helmet
        s.EC(fx, 0.795, 0.028, 0.028 * s.w / s.h, (25, 35, 55))


def scene8(s):
    """Kunar school blast: school, Afghan flag, rubble, ambulance, stretcher."""
    s.R(0, 0, 1, 0.5, (150, 190, 220))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.75, 0.06, 0.9)
    # mountains with snowcaps
    s.P([(0, 0.5), (0.18, 0.24), (0.34, 0.5)], fill=(120, 130, 150))
    s.P([(0.28, 0.5), (0.48, 0.20), (0.66, 0.5)], fill=(100, 112, 135))
    s.P([(0.62, 0.5), (0.82, 0.26), (1, 0.5)], fill=(120, 130, 150))
    s.P([(0.44, 0.27), (0.48, 0.20), (0.52, 0.27)], fill=(255, 255, 255))
    s.P([(0.78, 0.31), (0.82, 0.26), (0.86, 0.31)], fill=(255, 255, 255))
    s.P([(0.15, 0.30), (0.18, 0.24), (0.21, 0.30)], fill=(255, 255, 255))
    s.R(0, 0.5, 1, 1, (170, 160, 130))
    # school building with two window rows + cracked wall
    s.R(0.04, 0.58, 0.44, 0.92, (210, 180, 140))
    s.P([(0.02, 0.58), (0.24, 0.44), (0.46, 0.58)], fill=(150, 60, 50))
    s.R(0.19, 0.72, 0.29, 0.92, (90, 60, 40))
    for cx in (0.08, 0.33):
        s.R(cx, 0.63, cx + 0.07, 0.71, (140, 190, 220))
        s.R(cx, 0.76, cx + 0.05, 0.83, (140, 190, 220))
    s.d.line([s.X(0.36), s.Y(0.58), s.X(0.38), s.Y(0.68), s.X(0.35),
              s.Y(0.78), s.X(0.39), s.Y(0.90)], fill=(90, 60, 40), width=2)
    # Afghan flag on a pole: black-red-green vertical stripes + emblem
    s.flagpole(0.48, 0.14, 0.62)
    s.R(0.48, 0.14, 0.53, 0.32, (0, 0, 0))
    s.R(0.53, 0.14, 0.58, 0.32, (211, 0, 0))
    s.R(0.58, 0.14, 0.63, 0.32, (0, 122, 61))
    s.EC(0.555, 0.23, 0.014, 0.014 * s.w / s.h, (255, 255, 255))
    # rubble pile: broken bricks in front of the school
    s.P([(0.44, 0.92), (0.50, 0.82), (0.58, 0.92)], fill=(150, 130, 110))
    s.R(0.47, 0.86, 0.51, 0.89, (170, 120, 90))
    s.R(0.52, 0.88, 0.56, 0.91, (150, 100, 80))
    s.R(0.49, 0.90, 0.53, 0.92, (180, 140, 110))
    # smoke + burst behind the school
    s.cloud(0.56, 0.40, 1.6, fill=(105, 105, 105))
    s.cloud(0.62, 0.30, 1.3, fill=(140, 140, 140))
    s.cloud(0.50, 0.50, 1.1, fill=(125, 125, 125))
    s.burst(0.56, 0.52, 0.07, (255, 150, 40))
    s.burst(0.56, 0.52, 0.04, (255, 210, 80))
    # ambulance, right — bigger, red cross, light bar
    s.R(0.64, 0.72, 0.97, 0.90, (255, 255, 255), outline=(180, 30, 30), width=2)
    s.R(0.64, 0.72, 0.78, 0.90, (240, 240, 240))
    s.R(0.80, 0.76, 0.86, 0.82, (150, 200, 235))
    s.R(0.88, 0.76, 0.93, 0.82, (150, 200, 235))
    s.R(0.68, 0.76, 0.74, 0.80, (220, 30, 30))
    s.R(0.705, 0.74, 0.715, 0.82, (220, 30, 30))
    s.R(0.66, 0.68, 0.70, 0.72, (220, 30, 30))
    s.R(0.72, 0.68, 0.76, 0.72, (30, 80, 200))
    s.EC(0.71, 0.92, 0.03, 0.03 * s.w / s.h, (30, 30, 30))
    s.EC(0.90, 0.92, 0.03, 0.03 * s.w / s.h, (30, 30, 30))
    s.EC(0.71, 0.92, 0.014, 0.014 * s.w / s.h, (180, 180, 180))
    s.EC(0.90, 0.92, 0.014, 0.014 * s.w / s.h, (180, 180, 180))
    # stretcher with white sheet + two paramedics
    s.R(0.60, 0.90, 0.78, 0.94, (200, 200, 200))
    s.R(0.62, 0.87, 0.76, 0.90, (255, 255, 255))
    s.LN(0.63, 0.94, 0.63, 0.99, (60, 60, 60), width=2)
    s.LN(0.75, 0.94, 0.75, 0.99, (60, 60, 60), width=2)
    s.person(0.58, 0.99, (220, 30, 30), s=0.85)
    s.person(0.82, 0.99, (220, 30, 30), s=0.85)


def scene9(s):
    """Makkah Alliance: three big flags, Saudi calligraphy, mosque, table."""
    s.R(0, 0, 1, 0.55, SKY)
    s.cloud(0.18, 0.08, 1.0)
    s.cloud(0.68, 0.06, 0.9)
    s.sun(0.90, 0.12, 0.04)
    # Faisal Mosque: tent roof + four minarets + arched windows
    s.P([(0.64, 0.62), (0.80, 0.28), (0.96, 0.62)], fill=(240, 240, 235))
    s.P([(0.70, 0.50), (0.80, 0.32), (0.90, 0.50)], fill=(220, 220, 212))
    for fx in (0.60, 0.66, 0.94, 0.99):
        s.LN(fx, 0.62, fx, 0.26, (240, 240, 235), width=3)
        s.P([(fx - 0.012, 0.26), (fx, 0.20), (fx + 0.012, 0.26)],
            fill=(240, 240, 235))
    s.R(0.64, 0.62, 0.96, 0.66, (200, 200, 190))
    for fx in (0.68, 0.74, 0.80, 0.86, 0.92):
        s.E(fx - 0.012, 0.56, fx + 0.012, 0.62, (120, 140, 160))
    s.R(0, 0.62, 1, 1, (150, 140, 120))
    # date palm, left
    s.LN(0.06, 0.66, 0.06, 0.44, (90, 60, 35), width=3)
    for dx, dy in [(-0.05, -0.03), (-0.03, -0.07), (0.03, -0.07), (0.05, -0.03)]:
        s.LN(0.06, 0.44, 0.06 + dx, 0.44 + dy, (50, 140, 70), width=2)
    # three flags on poles — bigger
    # Turkiye: red, white crescent + star
    s.flagpole(0.10, 0.10, 0.62)
    s.R(0.10, 0.10, 0.32, 0.30, (227, 10, 23))
    s.EC(0.195, 0.20, 0.042, 0.042 * s.w / s.h, (255, 255, 255))
    s.EC(0.207, 0.20, 0.034, 0.034 * s.w / s.h, (227, 10, 23))
    s.star5(0.26, 0.20, 0.020, (255, 255, 255))
    # Pakistan: green with white stripe, crescent + star
    s.flagpole(0.38, 0.10, 0.62)
    s.R(0.38, 0.10, 0.44, 0.30, (255, 255, 255))
    s.R(0.44, 0.10, 0.60, 0.30, (0, 102, 0))
    s.EC(0.515, 0.20, 0.036, 0.036 * s.w / s.h, (255, 255, 255))
    s.EC(0.525, 0.20, 0.029, 0.029 * s.w / s.h, (0, 102, 0))
    s.star5(0.555, 0.20, 0.014, (255, 255, 255))
    # Saudi Arabia: green field, FLOWING white calligraphy + sword
    s.flagpole(0.68, 0.10, 0.62)
    s.R(0.68, 0.10, 0.94, 0.30, (0, 110, 60))
    # calligraphy: several flowing curved strokes (arcs), not a flat bar
    s.d.arc([s.X(0.70), s.Y(0.12), s.X(0.80), s.Y(0.24)], 200, 340,
            fill=(255, 255, 255), width=3)
    s.d.arc([s.X(0.76), s.Y(0.13), s.X(0.86), s.Y(0.25)], 180, 330,
            fill=(255, 255, 255), width=3)
    s.d.arc([s.X(0.82), s.Y(0.14), s.X(0.92), s.Y(0.24)], 200, 320,
            fill=(255, 255, 255), width=2)
    s.d.arc([s.X(0.71), s.Y(0.17), s.X(0.78), s.Y(0.26)], 250, 20,
            fill=(255, 255, 255), width=2)
    s.d.line([s.X(0.72), s.Y(0.16), s.X(0.76), s.Y(0.13)],
             fill=(255, 255, 255), width=2)
    s.d.line([s.X(0.84), s.Y(0.15), s.X(0.88), s.Y(0.12)],
             fill=(255, 255, 255), width=2)
    # sword line below the script
    s.d.line([s.X(0.71), s.Y(0.27), s.X(0.91), s.Y(0.27)],
             fill=(255, 255, 255), width=3)
    s.LN(0.71, 0.27, 0.71, 0.245, (255, 255, 255), width=2)
    # conference table with delegates + small table flags + gold crescent
    s.person(0.26, 0.81, (40, 60, 120), s=0.95)
    s.person(0.50, 0.81, (30, 90, 40), s=0.95)
    s.person(0.74, 0.81, (120, 40, 40), s=0.95)
    s.R(0.14, 0.80, 0.86, 0.90, (110, 75, 45))
    s.R(0.14, 0.80, 0.86, 0.84, (0, 110, 60))
    s.EC(0.50, 0.87, 0.014, 0.014 * s.w / s.h, (255, 215, 0))
    s.EC(0.505, 0.87, 0.011, 0.011 * s.w / s.h, (0, 110, 60))
    for fx in (0.20, 0.46, 0.70):
        s.R(fx - 0.04, 0.755, fx + 0.04, 0.80, (255, 255, 255))
        s.LN(fx - 0.025, 0.775, fx + 0.025, 0.775, (40, 40, 40), width=1)
    for fx, c in [(0.30, (227, 10, 23)), (0.50, (0, 102, 0)),
                  (0.70, (0, 110, 60))]:
        s.LN(fx, 0.80, fx, 0.72, (70, 70, 70), width=1)
        s.R(fx, 0.72, fx + 0.04, 0.765, c)


def scene10(s):
    """Taiwan vote: big ballot box, Taiwan flag with sun rays, voter queue."""
    s.R(0, 0, 1, 0.55, SKY)
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.07, 0.9)
    s.sun(0.88, 0.13, 0.04)
    # polling station building with roof + VOTE sign
    s.R(0.04, 0.44, 0.96, 0.95, (220, 210, 190))
    s.P([(0.02, 0.44), (0.50, 0.28), (0.98, 0.44)], fill=(140, 60, 50))
    s.R(0.44, 0.62, 0.56, 0.95, (90, 60, 40))
    s.R(0.08, 0.50, 0.20, 0.58, (255, 255, 255), outline=(60, 60, 60), width=1)
    s.d.line([s.X(0.10), s.Y(0.55), s.X(0.13), s.Y(0.52), s.X(0.18), s.Y(0.46)],
             fill=(30, 140, 60), width=3)
    s.R(0.80, 0.50, 0.92, 0.58, (255, 255, 255), outline=(60, 60, 60), width=1)
    s.d.line([s.X(0.82), s.Y(0.55), s.X(0.85), s.Y(0.52), s.X(0.90), s.Y(0.46)],
             fill=(30, 140, 60), width=3)
    # Taiwan flag on the roof — bigger, sun with rays
    s.flagpole(0.50, 0.08, 0.30)
    s.R(0.50, 0.08, 0.74, 0.26, (254, 0, 0))
    s.R(0.50, 0.08, 0.62, 0.17, (0, 0, 149))
    for i in range(12):
        import math
        ang = i * math.pi / 6
        s.LN(0.56 + 0.028 * math.cos(ang), 0.125 + 0.024 * math.sin(ang),
             0.56 + 0.042 * math.cos(ang), 0.125 + 0.036 * math.sin(ang),
             (255, 255, 255), width=1)
    s.EC(0.56, 0.125, 0.020, 0.020 * s.w / s.h, (255, 255, 255))
    s.star5(0.56, 0.125, 0.010, (0, 0, 149))
    # red lantern by the door
    s.LN(0.60, 0.44, 0.60, 0.50, (40, 40, 40), width=1)
    s.EC(0.60, 0.55, 0.028, 0.028 * s.w / s.h, (220, 30, 30),
         outline=(200, 160, 40), width=1)
    s.R(0.585, 0.515, 0.615, 0.53, (200, 160, 40))
    # ballot box on a table — bigger, with slot + seal + paper going in
    s.R(0.12, 0.80, 0.32, 0.90, (150, 110, 70))
    s.R(0.14, 0.72, 0.30, 0.80, (220, 220, 220), outline=(60, 60, 60), width=1)
    s.LN(0.20, 0.72, 0.25, 0.72, (60, 60, 60), width=2)
    s.EC(0.27, 0.76, 0.012, 0.012 * s.w / s.h, (178, 34, 52))
    s.P([(0.19, 0.60), (0.27, 0.60), (0.25, 0.72), (0.21, 0.72)],
        fill=(255, 255, 255), outline=(60, 60, 60))
    # voting booth with blue curtain, right
    s.R(0.86, 0.66, 0.98, 0.95, (40, 70, 140))
    s.R(0.88, 0.66, 0.96, 0.95, (20, 40, 90))
    s.R(0.86, 0.64, 0.98, 0.68, (60, 90, 160))
    # queue of five voters holding ballot papers
    for i, (fx, shirt) in enumerate([(0.40, (200, 60, 40)), (0.52, (40, 90, 180)),
                                     (0.64, (60, 140, 80)), (0.74, (220, 170, 40)),
                                     (0.84, (150, 60, 160))]):
        s.person(fx, 0.97, shirt, s=1.0)
        s.R(fx + 0.028, 0.74, fx + 0.075, 0.82, (255, 255, 255),
            outline=(60, 60, 60), width=1)
        s.LN(fx + 0.04, 0.77, fx + 0.065, 0.77, (40, 40, 40), width=1)


def scene11(s):
    """Japan baby bonus: Fuji, house, sakura, torii, family + stroller, yen."""
    s.R(0, 0, 1, 0.55, (170, 210, 235))
    s.cloud(0.2, 0.08, 1.0)
    s.cloud(0.68, 0.07, 0.9)
    s.sun(0.86, 0.12, 0.045)
    # Mount Fuji behind
    s.P([(0.30, 0.55), (0.52, 0.22), (0.74, 0.55)], fill=(90, 110, 150))
    s.P([(0.46, 0.30), (0.52, 0.22), (0.58, 0.30), (0.55, 0.34),
         (0.49, 0.34)], fill=(255, 255, 255))
    s.R(0, 0.55, 1, 1, (140, 180, 120))
    # house, left — sliding doors + tiled roof
    s.R(0.03, 0.60, 0.30, 0.92, (220, 200, 170))
    s.P([(0.01, 0.60), (0.165, 0.46), (0.32, 0.60)], fill=(120, 60, 60))
    s.R(0.12, 0.72, 0.20, 0.92, (90, 60, 40))
    s.R(0.06, 0.66, 0.11, 0.74, (150, 200, 230))
    s.R(0.22, 0.66, 0.27, 0.74, (150, 200, 230))
    s.R(0.03, 0.60, 0.30, 0.63, (90, 45, 45))
    # torii gate, right of the house
    s.R(0.33, 0.62, 0.355, 0.95, (190, 40, 40))
    s.R(0.42, 0.62, 0.445, 0.95, (190, 40, 40))
    s.R(0.31, 0.58, 0.465, 0.62, (190, 40, 40))
    s.R(0.325, 0.64, 0.45, 0.67, (190, 40, 40))
    # sakura tree, right
    s.LN(0.84, 0.95, 0.84, 0.55, (90, 60, 40), width=4)
    s.LN(0.84, 0.62, 0.74, 0.48, (90, 60, 40), width=3)
    s.LN(0.84, 0.60, 0.94, 0.46, (90, 60, 40), width=3)
    for fx, fy, r in [(0.72, 0.44, 0.06), (0.82, 0.36, 0.075), (0.92, 0.44, 0.06),
                      (0.78, 0.50, 0.05), (0.88, 0.50, 0.05), (0.82, 0.48, 0.05)]:
        s.EC(fx, fy, r, r * s.w / s.h, (255, 170, 200))
        s.EC(fx, fy, r * 0.45, r * 0.45 * s.w / s.h, (255, 200, 220))
    # falling petals
    for fx, fy in [(0.60, 0.30), (0.68, 0.42), (0.76, 0.34), (0.58, 0.55),
                   (0.94, 0.62), (0.70, 0.62)]:
        s.EC(fx, fy, 0.010, 0.010 * s.w / s.h, (255, 180, 205))
    # family: two parents + baby in a stroller
    s.person(0.48, 0.95, (40, 90, 180), s=1.1)
    s.person(0.66, 0.95, (200, 60, 120), s=1.1)
    s.R(0.52, 0.86, 0.62, 0.93, (90, 130, 190))
    s.P([(0.52, 0.86), (0.57, 0.79), (0.62, 0.86)], fill=(90, 130, 190))
    s.EC(0.57, 0.845, 0.018, 0.018 * s.w / s.h, (232, 180, 140))
    s.EC(0.535, 0.94, 0.016, 0.016 * s.w / s.h, (30, 30, 30))
    s.EC(0.605, 0.94, 0.016, 0.016 * s.w / s.h, (30, 30, 30))
    s.LN(0.62, 0.88, 0.66, 0.82, (60, 60, 60), width=2)
    # gold yen coins: one big + a stack + gift box
    s.EC(0.40, 0.62, 0.045, 0.045 * s.w / s.h, (255, 205, 60),
         outline=(180, 130, 20), width=2)
    s.d.text((s.X(0.40), s.Y(0.62)), "¥", font=font(SANS_B, 16),
             fill=(140, 100, 10), anchor="mm")
    s.R(0.70, 0.90, 0.82, 0.95, (255, 205, 60), outline=(180, 130, 20), width=1)
    s.R(0.72, 0.85, 0.80, 0.90, (255, 215, 90), outline=(180, 130, 20), width=1)
    s.EC(0.76, 0.815, 0.028, 0.028 * s.w / s.h, (255, 205, 60),
         outline=(180, 130, 20), width=1)
    s.R(0.36, 0.88, 0.44, 0.95, (200, 60, 60))
    s.R(0.395, 0.88, 0.405, 0.95, (255, 215, 0))
    s.R(0.36, 0.905, 0.44, 0.915, (255, 215, 0))


def scene12(s):
    """Africa famine warning: cracked earth, dry well, acacia, aid, village."""
    s.R(0, 0, 1, 0.5, (250, 200, 130))
    s.sun(0.84, 0.15, 0.06, fill=(255, 180, 60))
    for i in range(8):
        import math
        ang = i * math.pi / 4 + 0.2
        s.LN(0.84 + 0.075 * math.cos(ang), 0.15 + 0.065 * math.sin(ang),
             0.84 + 0.105 * math.cos(ang), 0.15 + 0.09 * math.sin(ang),
             (255, 190, 90), width=2)
    s.cloud(0.2, 0.10, 0.9, fill=(250, 230, 200))
    # vultures circling
    for fx, fy in [(0.45, 0.14), (0.55, 0.10)]:
        s.d.line([s.X(fx - 0.025), s.Y(fy), s.X(fx), s.Y(fy - 0.014),
                  s.X(fx + 0.025), s.Y(fy)], fill=(40, 30, 25), width=2)
    # distant hills + village huts
    s.P([(0, 0.5), (0.25, 0.38), (0.5, 0.5)], fill=(190, 150, 110))
    s.P([(0.5, 0.5), (0.75, 0.40), (1, 0.5)], fill=(180, 140, 100))
    s.P([(0.60, 0.50), (0.66, 0.42), (0.72, 0.50)], fill=(150, 110, 70))
    s.R(0.61, 0.50, 0.71, 0.55, (170, 140, 100))
    s.P([(0.76, 0.50), (0.81, 0.43), (0.86, 0.50)], fill=(150, 110, 70))
    s.R(0.77, 0.50, 0.85, 0.55, (170, 140, 100))
    s.R(0, 0.5, 1, 1, (205, 160, 105))
    # cracked dry earth — many zigzag cracks
    for pts in [[(0.08, 0.60), (0.14, 0.70), (0.10, 0.80), (0.18, 0.92)],
                [(0.52, 0.58), (0.58, 0.68), (0.50, 0.78), (0.60, 0.92)],
                [(0.30, 0.64), (0.36, 0.74), (0.30, 0.84), (0.40, 0.96)],
                [(0.86, 0.62), (0.90, 0.72), (0.84, 0.82), (0.92, 0.94)],
                [(0.20, 0.58), (0.24, 0.66), (0.20, 0.74), (0.26, 0.82)]]:
        s.d.line([(s.X(a), s.Y(b)) for a, b in pts], fill=(120, 85, 50), width=2)
    # dry well: stone ring + frame + rope + bucket
    s.E(0.30, 0.86, 0.40, 0.94, (150, 140, 125), outline=(100, 85, 70), width=2)
    s.E(0.325, 0.875, 0.375, 0.925, (60, 45, 30))
    s.LN(0.31, 0.86, 0.31, 0.70, (90, 60, 35), width=3)
    s.LN(0.39, 0.86, 0.39, 0.70, (90, 60, 35), width=3)
    s.R(0.29, 0.68, 0.41, 0.71, (90, 60, 35))
    s.LN(0.35, 0.71, 0.35, 0.80, (40, 40, 40), width=1)
    s.R(0.33, 0.80, 0.37, 0.85, (120, 90, 60))
    # acacia tree, left
    s.LN(0.12, 0.95, 0.12, 0.62, (90, 60, 35), width=4)
    s.LN(0.12, 0.68, 0.04, 0.58, (90, 60, 35), width=3)
    s.LN(0.12, 0.66, 0.22, 0.56, (90, 60, 35), width=3)
    s.LN(0.12, 0.74, 0.06, 0.66, (90, 60, 35), width=2)
    s.E(0.02, 0.50, 0.24, 0.58, (90, 140, 60))
    s.E(0.06, 0.54, 0.20, 0.60, (110, 155, 70))
    # empty bowl + spoon + jerry can, centre
    s.P([(0.46, 0.86), (0.62, 0.86), (0.59, 0.95), (0.49, 0.95)],
        fill=(210, 200, 180), outline=(120, 100, 80))
    s.E(0.46, 0.84, 0.62, 0.88, (225, 215, 195), outline=(120, 100, 80))
    s.LN(0.64, 0.84, 0.72, 0.78, (150, 150, 150), width=2)
    s.EC(0.725, 0.775, 0.012, 0.012 * s.w / s.h, (150, 150, 150))
    s.R(0.66, 0.88, 0.74, 0.96, (220, 180, 40), outline=(150, 120, 20), width=1)
    s.R(0.685, 0.855, 0.715, 0.88, (220, 180, 40))
    # aid sacks with red cross, right
    for fx, fy, c in [(0.80, 0.88, (230, 220, 200)), (0.90, 0.88, (220, 210, 190)),
                      (0.85, 0.78, (235, 225, 205))]:
        s.E(fx - 0.05, fy - 0.07, fx + 0.05, fy + 0.02, c,
            outline=(150, 130, 110))
    s.R(0.775, 0.795, 0.825, 0.81, (176, 32, 32))
    s.R(0.795, 0.775, 0.805, 0.83, (176, 32, 32))
    # child holding a bowl + two distant figures walking
    s.person(0.52, 0.72, (120, 60, 40), s=0.7)
    s.E(0.50, 0.64, 0.55, 0.67, (210, 200, 180), outline=(120, 100, 80))
    s.person(0.42, 0.72, (60, 80, 120), s=0.7)


SCENES = [scene1, scene2, scene3, scene4, scene5, scene6,
          scene7, scene8, scene9, scene10, scene11, scene12]


# ---------------------------------------------------------------- world map
# Simplified continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 72), (-55, 60),
     (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15),
     (-95, 17), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-72, -20),
     (-80, -5), (-81, 2)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (20, -35),
     (15, -25), (12, -10), (9, 0), (-8, 5)],
    [(-6, 36), (0, 38), (3, 42), (7, 44), (10, 44), (12, 42), (15, 40),
     (18, 40), (19, 42), (22, 38), (23, 40), (26, 40), (28, 41), (30, 45),
     (30, 52), (30, 60), (30, 68), (28, 70), (20, 70), (15, 68), (12, 65),
     (10, 62), (8, 59), (6, 58), (8, 57), (10, 55), (8, 54), (5, 53),
     (2, 51), (0, 50), (-2, 48), (-2, 46), (-4, 44), (-9, 43), (-9, 38),
     (-8, 37)],
    [(-5, 50), (-4, 53), (-5, 56), (-3, 58.5), (-1, 57.5), (0, 54),
     (1, 52.5), (0, 51), (-2, 50.5)],
    [(30, 62), (40, 68), (60, 69), (80, 73), (100, 77), (120, 73),
     (140, 72), (160, 70), (178, 66), (170, 60), (158, 52), (140, 40),
     (130, 33), (122, 30), (110, 20), (105, 10), (100, 8), (95, 15),
     (90, 22), (80, 15), (75, 8), (70, 20), (60, 25), (50, 29), (43, 12),
     (40, 20), (35, 30), (30, 36), (28, 42), (30, 46), (30, 55)],
    [(116, -24), (116, -31), (121, -34), (130, -33), (139, -37), (148, -38),
     (153, -28), (150, -22), (146, -19), (142, -15), (137, -17), (132, -18),
     (127, -20), (122, -22), (117, -23)],
    [(95, 6), (98, 4), (101, 1), (104, -2), (106, -5), (105, -6.5),
     (103, -4), (100, 0), (97, 3), (95, 5)],
    [(100, -5.5), (104, -5.5), (108, -6), (112, -6.5), (116, -7),
     (118, -7.5), (118, -10), (114, -10), (110, -9.5), (106, -9),
     (102, -8.5), (100, -7.5)],
    [(109, 2), (112, 3), (115, 1), (117, -2), (115, -4), (111, -3), (109, 0)],
    [(133, -2), (137, -3), (141, -4), (141, -8), (137, -8.5), (133, -6)],
]


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=MAPBG)
    mw, mh = x1 - x0, y1 - y0

    def proj(lon, lat):
        return (x0 + (lon + 180) / 360 * mw, y0 + (90 - lat) / 180 * mh)

    for poly in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in poly], fill=CREAM)
    f = font(SANS, 9)
    d.text(proj(-60, 38), "ATLANTIC", font=f, fill=(190, 205, 225))
    d.text(proj(-160, -30), "PACIFIC OCEAN", font=f, fill=(190, 205, 225))
    return proj


# (story no, lon, lat) for the STORY LOCATOR pins (featured 1-12).
LOCATOR_PINS = [
    (1, 46.7, 24.7), (2, 58.5, 24.5), (3, -118.4, 34.0), (4, -76.0, 39.0),
    (5, -80.6, -5.2), (6, 4.4, 50.8), (7, 19.8, 41.3), (8, 71.1, 34.9),
    (9, 73.1, 33.7), (10, 121.0, 23.5), (11, 139.7, 35.7), (12, 30.0, 15.0),
]
PIN_NUDGE = {1: (14, -12), 2: (16, 10), 3: (-16, -12), 4: (14, -12),
             5: (-16, 12), 6: (-16, -12), 7: (16, -12), 8: (12, -14),
             9: (14, 12), 10: (14, -10), 11: (14, 10), 12: (-16, 12)}

# Red dots for GLOBAL SNAPSHOT: one per story location.
SNAPSHOT_DOTS = [
    (46.7, 24.7), (58.5, 24.5), (-118.4, 34.0), (-76.0, 39.0),
    (-80.6, -5.2), (4.4, 50.8), (19.8, 41.3), (71.1, 34.9),
    (73.1, 33.7), (121.0, 23.5), (139.7, 35.7), (30.0, 15.0),
    (35.2, 32.0), (43.0, 12.8), (48.0, 29.3), (58.4, 23.6),
    (34.5, 31.5), (-86.0, 40.0), (-118.4, 34.1), (-57.6, -25.3),
    (-0.1, 51.5), (-0.4, 39.5), (-3.7, 40.4), (67.0, 24.9),
    (77.0, 28.6), (121.0, 14.6), (133.0, -25.0), (-16.0, 18.1),
    (33.8, -13.9), (-15.6, 28.3), (31.2, 30.0),
]

# ---------------------------------------------------------------- content
FEATURED = [
    ("MIDDLE EAST", "Saudi Coalition Intercepts Houthi Missile",
     "Cruise missile bound for Riyadh stopped."),
    ("MIDDLE EAST", "US Hits Ship Breaking Iran Port Blockade",
     "Merchant vessel disabled in Gulf of Oman."),
    ("N. AMERICA", "M5.0 Quake Rattles Los Angeles Coast",
     "40+ aftershocks; light damage at LAX."),
    ("N. AMERICA", "Thanksgiving Storm Emergency on East Coast",
     "Hundreds of thousands lose power."),
    ("S. AMERICA", "El Niño Floods Swamp Piura and Manta",
     "At least 34 dead in Ecuador."),
    ("EUROPE", "EU Budget Summit Ends in Deadlock",
     "7-year budget, €45B Ukraine loan at stake."),
    ("EUROPE", "Clashes Erupt at Albania Independence Day",
     "Protesters face police in Tirana."),
    ("S. ASIA", "Blast Near School Kills 6–10 in Kunar",
     "About 100 hurt in east Afghanistan."),
    ("S. ASIA", "Makkah Alliance Holds 2nd Meeting",
     "Türkiye, Pakistan, Saudi Arabia in Islamabad."),
    ("E. ASIA", "Taiwan Votes in Local Polls, Nuclear Referendum",
     "Voters decide local races and energy."),
    ("E. ASIA", "Japan LDP Proposes ¥10M for Third Child",
     "About US$62,715 per birth to lift births."),
    ("AFRICA", "UN Warns Famine Risk Deepens in Africa",
     "Sudan, Somalia, N. Nigeria face six months."),
]

LISTS = [
    ("13 – 20", "MORE TOP STORIES", [
        (13, "M.EAST", "Netanyahu offers Eisenkot lead"),
        (14, "M.EAST", "Armed group seizes ship off Yemen"),
        (15, "M.EAST", "UN chief condemns Kuwait strike"),
        (16, "M.EAST", "Oman bourse best in Gulf, +22%"),
        (17, "M.EAST", "MSF condemns Gaza clinic strike"),
        (18, "N. AMERICA", "Nasdaq +1.1%, Micron +5.2%"),
        (19, "N. AMERICA", "US seizes failed bank, $5.9B"),
        (20, "N. AMERICA", "West Hollywood pile-up hits pump"),
    ]),
    ("21 – 27", "GLOBAL HIGHLIGHTS", [
        (21, "S. AMERICA", "Peru, Ecuador declare emergency"),
        (22, "S. AMERICA", "10 ex-players accuse coach Guacci"),
        (23, "S. AMERICA", "Paraguay arrests ex-minister"),
        (24, "EUROPE", "Lloyds, Bank of Scotland down"),
        (25, "EUROPE", "UEFA probes Besiktas, Marseille"),
        (26, "EUROPE", "Marc Marquez announces retirement"),
        (27, "EUROPE", "Sanchez faces pre-election test"),
    ]),
    ("28 – 35", "KEY UPDATES", [
        (28, "S. ASIA", "Karachi building collapse kills 8"),
        (29, "S. ASIA", "India: Bisleri water unsafe"),
        (30, "E. ASIA", "ICC prepares Duterte trial"),
        (31, "E. ASIA", "Giant cows Frank and Tiny Tim"),
        (32, "AFRICA", "Mauritania Independence Day"),
        (33, "AFRICA", "Severe drought grips Malawi"),
        (34, "AFRICA", "African migrants reach Canary Is."),
        (35, "AFRICA", "Egypt, Qatar discuss security"),
    ]),
]

TAG_COLORS = {"M.EAST": (176, 32, 32), "N. AMERICA": (30, 90, 160),
              "S. AMERICA": (40, 120, 80), "EUROPE": (90, 50, 140),
              "S. ASIA": (180, 110, 20), "E. ASIA": (160, 40, 90),
              "AFRICA": (140, 80, 20)}

TICKER = ("LA Quake M5.0 Shakes Coast  •  EU Budget Talks Stall in Brussels  •  "
          "Saudi Coalition Intercepts Houthi Missile")

UTC_ITEMS = [
    "LA quake shakes coast",
    "EU budget talks stall",
    "Saudi intercepts missile",
    "El Niño floods hit Peru, Ecuador",
]
DATE_CHECK_ITEMS = [
    "28 Nov — M5.0 quake off Los Angeles",
    "28 Nov — EU budget summit deadlocks in Brussels",
    "28 Nov — Saudi coalition intercepts Houthi missile",
]
EARLIER_ITEMS = [
    "EU budget talks have run for months without a deal",
    "Houthi conflict in the region continues",
    "Duterte ICC case still proceeding",
]


# ---------------------------------------------------------------- layout
def globe_logo(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(204, 40, 40))
    d.ellipse([cx - r * 0.55, cy - r, cx + r * 0.55, cy + r],
              outline=(255, 255, 255), width=2)
    d.line([cx - r, cy, cx + r, cy], fill=(255, 255, 255), width=2)
    d.line([cx, cy - r, cx, cy + r], fill=(255, 255, 255), width=2)
    d.arc([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45], 0, 360,
          fill=(255, 255, 255), width=2)


def fit_headline(d, text, maxw):
    for size in (17, 16, 15, 14):
        f = font(SERIF_B, size)
        if len(wrap(d, text, f, maxw)) <= 2:
            return f
    return font(SERIF_B, 14)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # 1. Masthead
    d.text((M, 4), "World", font=font(SERIF_B, 34), fill=NAVY)
    d.text((M, 40), "Dispatch", font=font(SERIF_B, 34), fill=NAVY)
    globe_logo(d, 202, 38, 21)
    date = "Saturday 28 November 2026"
    f_date = font(SERIF_B, 52)
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, 12), date, font=f_date, fill=NAVY)
    # tagline in the empty space right of the date (Mana 29 Nov 18:49 WIB):
    # two lines, right-aligned, Serif Bold 34 — same font AND size as
    # "World Dispatch" (Mana 29 Nov 18:53 WIB). "The World" ~196 px,
    # "in One Day" ~209 px; date ends ~x1071, "in One Day" starts ~x1089.
    f_tag = font(SERIF_B, 34)
    d.text((W - M, 4), "The World", font=f_tag, fill=NAVY, anchor="ra")
    d.text((W - M, 40), "in One Day", font=f_tag, fill=NAVY, anchor="ra")
    d.line([M, 80, W - M, 80], fill=NAVY, width=2)

    # 2. Ticker
    d.rectangle([M, 86, W - M, 116], fill=NAVY)
    f_tick = font(SANS_B, 15)
    while d.textlength(TICKER, font=f_tick) > W - 2 * M - 24:
        f_tick = font(SANS_B, f_tick.size - 1)
    tw = d.textlength(TICKER, font=f_tick)
    total = 8 + 6 + tw  # gold dot (8px) + gap + text
    tx0 = (W - total) / 2
    d.ellipse([tx0, 97, tx0 + 8, 105], fill=GOLD)
    d.text((tx0 + 14, 101), TICKER, font=f_tick, fill=(255, 255, 255),
           anchor="lm")

    # 3. Featured grid 4 x 3
    cw, ch, gap = 315, 198, 8
    scene_h = 116
    gy = 124
    for row in range(3):
        for col in range(4):
            i = row * 4 + col
            x = M + col * (cw + gap)
            y = gy + row * (ch + gap)
            region, headline, summary = FEATURED[i]
            d.rectangle([x, y, x + cw, y + ch], fill=(255, 255, 255),
                        outline=(200, 190, 170), width=1)
            sc = S(d, x + 1, y + 1, x + cw - 1, y + scene_h)
            SCENES[i](sc)
            by = y + scene_h + 7
            text_num_badge(d, x + 8, by, i + 1)
            d.text((x + 38, by), region, font=font(SANS_B, 11), fill=RED)
            official_badge_text(d, x + cw - 8, by)
            hf = fit_headline(d, headline, cw - 16)
            text_block(d, x + 8, by + 16, headline, hf, INK, cw - 16, 19,
                       max_lines=2)
            sf = font(SANS, 11)
            text_block(d, x + 8, by + 56, summary, sf, (60, 60, 60),
                       cw - 16, 13, max_lines=1)

    # 4. Numbered lists + GLOBAL SNAPSHOT
    ly = 738
    list_w = 313
    snap_x = 977
    for li, (rng, title, items) in enumerate(LISTS):
        x = M + li * (list_w + gap)
        d.rectangle([x, ly, x + list_w, ly + 26], fill=NAVY)
        f_rng = font(SANS_B, 13)
        f_ttl = font(SANS_B, 12)
        rw = d.textlength(rng, font=f_rng)
        tw2 = d.textlength(title, font=f_ttl)
        gx = x + (list_w - (rw + 12 + tw2)) / 2
        d.text((gx, ly + 13), rng, font=f_rng,
               fill=(255, 255, 255), anchor="lm")
        d.text((gx + rw + 12, ly + 13), title, font=f_ttl,
               fill=GOLD, anchor="lm")
        d.rectangle([x, ly + 26, x + list_w, ly + 218], fill=CREAM,
                    outline=(200, 190, 170), width=1)
        ry = ly + 30
        for n, tag, text in items:
            d.text((x + 6, ry), str(n), font=font(SANS_B, 12), fill=RED)
            d.text((x + 32, ry), tag, font=font(SANS_B, 9),
                   fill=TAG_COLORS[tag])
            text_block(d, x + 102, ry, text, font(SANS, 11), INK,
                       list_w - 108, 13, max_lines=2)
            ry += 24
            if n != items[-1][0]:
                d.line([x + 6, ry - 3, x + list_w - 6, ry - 3],
                       fill=(220, 210, 190), width=1)
    # snapshot map
    d.rectangle([snap_x, ly, W - M, ly + 26], fill=NAVY)
    d.text((snap_x + (W - M - snap_x) / 2, ly + 13), "GLOBAL SNAPSHOT",
           font=font(SANS_B, 13), fill=(255, 255, 255), anchor="mm")
    proj = draw_map(d, snap_x, ly + 26, W - M, ly + 218)
    for lo, la in SNAPSHOT_DOTS:
        px, py = proj(lo, la)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(220, 40, 40),
                  outline=(255, 255, 255), width=1)

    # 5. Footer row: locator / UTC / date check / earlier events
    fy = 964
    fh = 178
    # STORY LOCATOR
    loc_x, loc_w = M, 430
    d.rectangle([loc_x, fy, loc_x + loc_w, fy + 24], fill=NAVY)
    d.text((loc_x + loc_w / 2, fy + 12), "STORY LOCATOR",
           font=font(SANS_B, 13), fill=(255, 255, 255), anchor="mm")
    proj2 = draw_map(d, loc_x, fy + 24, loc_x + loc_w, fy + fh)
    for n, lo, la in LOCATOR_PINS:
        px, py = proj2(lo, la)
        dx, dy = PIN_NUDGE[n]
        num_badge(d, px + dx, py + dy, n, r=10)
    # THE DAY IN UTC
    utc_x, utc_w = 452, 250
    d.rectangle([utc_x, fy, utc_x + utc_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    d.text((utc_x + utc_w / 2, fy + 12), "THE DAY IN UTC",
           font=font(SANS_B, 15), fill=NAVY, anchor="ma")
    uy = fy + 58
    for item in UTC_ITEMS:
        d.ellipse([utc_x + 12, uy + 4, utc_x + 18, uy + 10], fill=RED)
        uy = text_block(d, utc_x + 24, uy, item, font(SANS, 11.5), INK,
                        utc_w - 34, 14, max_lines=2) + 8
    # DATE CHECK
    dc_x, dc_w = 710, 200
    d.rectangle([dc_x, fy, dc_x + dc_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    d.text((dc_x + dc_w / 2, fy + 12), "DATE CHECK", font=font(SANS_B, 14),
           fill=RED, anchor="ma")
    dy = fy + 38
    for item in DATE_CHECK_ITEMS:
        dy = text_block(d, dc_x + 10, dy, item, font(SANS, 11), INK,
                        dc_w - 20, 14, max_lines=2) + 10
    # EARLIER EVENTS
    ee_x, ee_w = 918, 380
    d.rectangle([ee_x, fy, ee_x + ee_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    d.text((ee_x + ee_w / 2, fy + 12), "EARLIER EVENTS",
           font=font(SANS_B, 14), fill=RED, anchor="ma")
    ey = fy + 38
    for item in EARLIER_ITEMS:
        d.ellipse([ee_x + 12, ey + 4, ee_x + 18, ey + 10], fill=RED)
        ey = text_block(d, ee_x + 24, ey, item, font(SANS, 11), INK,
                        ee_w - 34, 14, max_lines=2) + 10

    # 6. Navy footer strip
    sy = 1150
    d.rectangle([M, sy, W - M, sy + 34], fill=NAVY)
    src = ("Sources: Mana's 28 Nov summary · Scenes are drawn illustrations, "
           "not photographs.")
    f_src = font(SANS, 11)
    d.text((M + 10, sy + 17), src, font=f_src, fill=(255, 255, 255),
           anchor="lm")
    claim = "CLAIM: attributed  |  CLOSE: final prices  |  REPORT: press"
    f_cl = font(SANS_B, 11)
    d.text((W - M - 10 - d.textlength(claim, font=f_cl), sy + 17), claim,
           font=f_cl, fill=GOLD, anchor="lm")

    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png")


if __name__ == "__main__":
    main()
