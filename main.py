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
    """Riyadh night: missile intercepted over the skyline."""
    s.R(0, 0, 1, 1, (24, 34, 66))
    for fx, fy in [(0.08, 0.12), (0.22, 0.07), (0.45, 0.15), (0.62, 0.08),
                   (0.8, 0.14), (0.92, 0.06)]:
        s.star5(fx, fy, 0.012, (255, 255, 255))
    s.EC(0.85, 0.16, 0.05, 0.05 * s.w / s.h, (240, 230, 180))
    s.EC(0.87, 0.15, 0.045, 0.045 * s.w / s.h, (24, 34, 66))
    # skyline: Kingdom Centre tower + blocks, lit windows
    s.R(0, 0.62, 1, 1, (12, 18, 38))
    s.R(0.05, 0.72, 0.14, 0.98, (52, 66, 96))
    s.R(0.16, 0.66, 0.26, 0.98, (44, 58, 88))
    s.P([(0.42, 0.98), (0.42, 0.42), (0.50, 0.30), (0.58, 0.42), (0.58, 0.98)],
        fill=(62, 78, 112))
    s.P([(0.46, 0.36), (0.50, 0.31), (0.54, 0.36)], fill=(24, 34, 66))
    s.R(0.64, 0.70, 0.74, 0.98, (48, 62, 92))
    s.R(0.78, 0.76, 0.88, 0.98, (52, 66, 96))
    s.R(0.90, 0.68, 0.97, 0.98, (44, 58, 88))
    for fx in (0.07, 0.11, 0.19, 0.23, 0.46, 0.52, 0.67, 0.71, 0.82, 0.93):
        for fy in (0.74, 0.80, 0.86, 0.92):
            if (int(fx * 100) + int(fy * 100)) % 3:
                s.R(fx, fy, fx + 0.012, fy + 0.02, (255, 214, 120))
    # interceptor trail arcing up to the burst
    s.LN(0.30, 0.95, 0.55, 0.42, (255, 255, 255), width=3)
    s.LN(0.30, 0.95, 0.55, 0.42, (255, 180, 60), width=1)
    s.burst(0.58, 0.38, 0.075, (255, 160, 40))
    s.burst(0.58, 0.38, 0.045, (255, 220, 90))
    s.cloud(0.30, 0.30, 1.0, fill=(200, 210, 230))


def scene2(s):
    """Gulf of Oman: US warship and merchant vessel, smoke over the sea."""
    s.R(0, 0, 1, 0.55, SKY)
    s.cloud(0.18, 0.14, 1.1)
    s.cloud(0.68, 0.10, 0.9)
    s.sun(0.88, 0.16, 0.045)
    s.R(0, 0.55, 1, 1, (28, 88, 128))
    s.R(0, 0.55, 1, 0.62, (52, 128, 170))
    s.waves(0.68, n=4)
    s.waves(0.82, n=4)
    s.waves(0.94, n=4)
    # grey warship, left
    s.R(0.06, 0.58, 0.44, 0.68, (90, 96, 104))
    s.R(0.10, 0.50, 0.20, 0.58, (110, 116, 124))
    s.R(0.24, 0.46, 0.30, 0.58, (110, 116, 124))
    s.LN(0.27, 0.46, 0.27, 0.34, (70, 76, 84), width=2)
    s.LN(0.40, 0.62, 0.48, 0.58, (60, 66, 74), width=3)
    s.R(0.28, 0.34, 0.31, 0.40, (176, 32, 32))
    s.R(0.28, 0.34, 0.31, 0.37, (255, 255, 255))
    # merchant ship with containers, right
    s.R(0.55, 0.62, 0.95, 0.72, (40, 44, 52))
    for i, c in enumerate([(200, 60, 40), (40, 120, 180), (220, 170, 40),
                           (60, 160, 90)]):
        s.R(0.58 + i * 0.09, 0.50, 0.66 + i * 0.09, 0.62, c)
    s.R(0.90, 0.54, 0.94, 0.62, (230, 230, 230))
    # smoke plume above the merchant ship
    s.cloud(0.72, 0.36, 1.4, fill=(120, 120, 120))
    s.cloud(0.78, 0.28, 1.1, fill=(150, 150, 150))
    s.burst(0.70, 0.46, 0.05, (255, 140, 30))


def scene3(s):
    """Los Angeles quake: skyline, cracked ground, seismograph line, palms."""
    s.R(0, 0, 1, 0.6, (150, 200, 232))
    s.cloud(0.2, 0.12, 1.0)
    s.cloud(0.7, 0.08, 0.9)
    s.sun(0.86, 0.14, 0.05)
    # skyline
    s.R(0, 0.6, 1, 1, (110, 120, 130))
    s.R(0.04, 0.42, 0.13, 0.98, (70, 82, 100))
    s.R(0.15, 0.30, 0.25, 0.98, (60, 72, 92))
    s.P([(0.15, 0.30), (0.20, 0.22), (0.25, 0.30)], fill=(60, 72, 92))
    s.R(0.28, 0.48, 0.38, 0.98, (76, 88, 106))
    s.R(0.42, 0.38, 0.52, 0.98, (66, 78, 96))
    s.R(0.56, 0.50, 0.66, 0.98, (76, 88, 106))
    s.R(0.70, 0.34, 0.80, 0.98, (60, 72, 92))
    s.R(0.83, 0.46, 0.93, 0.98, (70, 82, 100))
    for fx in (0.07, 0.18, 0.22, 0.32, 0.46, 0.60, 0.74, 0.87):
        for fy in (0.5, 0.58, 0.66, 0.74, 0.82, 0.9):
            if (int(fx * 100) + int(fy * 100)) % 4:
                s.R(fx, fy, fx + 0.014, fy + 0.025, (190, 220, 240))
    # cracked ground in front
    s.R(0, 0.86, 1, 1, (96, 88, 76))
    s.d.line([s.X(0.30), s.Y(0.86), s.X(0.36), s.Y(0.93), s.X(0.32), s.Y(1.0)],
             fill=(30, 26, 22), width=3)
    s.d.line([s.X(0.62), s.Y(0.86), s.X(0.58), s.Y(0.92), s.X(0.64), s.Y(0.97)],
             fill=(30, 26, 22), width=3)
    # seismograph strip across the middle
    s.R(0.30, 0.60, 0.72, 0.74, (255, 255, 255), outline=(40, 40, 40), width=1)
    pts = [(0.32, 0.67), (0.36, 0.67), (0.38, 0.62), (0.40, 0.72), (0.42, 0.63),
           (0.44, 0.71), (0.47, 0.67), (0.52, 0.67), (0.55, 0.61), (0.57, 0.73),
           (0.60, 0.62), (0.62, 0.72), (0.65, 0.67), (0.70, 0.67)]
    s.d.line([(s.X(a), s.Y(b)) for a, b in pts], fill=(176, 32, 32), width=2)
    # palm trees
    for fx in (0.06, 0.94):
        s.LN(fx, 0.98, fx, 0.66, (60, 45, 25), width=4)
        for dx, dy in [(-0.07, -0.02), (-0.04, -0.07), (0.04, -0.07),
                       (0.07, -0.02), (0, -0.08)]:
            s.LN(fx, 0.66, fx + dx, 0.66 + dy, (50, 150, 70), width=3)


def scene4(s):
    """East Coast Thanksgiving storm: snow, houses, fallen power pole."""
    s.R(0, 0, 1, 0.62, (170, 190, 210))
    s.cloud(0.2, 0.12, 1.3, fill=(225, 232, 238))
    s.cloud(0.65, 0.08, 1.1, fill=(225, 232, 238))
    s.R(0, 0.62, 1, 1, (235, 240, 246))
    # two snow-covered houses
    for hx, hw, hc in [(0.06, 0.30, (150, 90, 70)), (0.52, 0.34, (90, 110, 150))]:
        s.R(hx, 0.72, hx + hw, 0.97, hc)
        s.P([(hx - 0.02, 0.72), (hx + hw / 2, 0.58), (hx + hw + 0.02, 0.72)],
            fill=(255, 255, 255))
        s.R(hx + hw * 0.42, 0.82, hx + hw * 0.58, 0.97, (70, 50, 40))
        s.R(hx + hw * 0.12, 0.78, hx + hw * 0.28, 0.88, (255, 230, 150))
        s.R(hx + hw * 0.68, 0.78, hx + hw * 0.86, 0.88, (255, 230, 150))
    # fallen power pole with sagging wires
    s.LN(0.42, 0.98, 0.62, 0.66, (60, 45, 30), width=4)
    s.LN(0.60, 0.70, 0.66, 0.66, (60, 45, 30), width=3)
    s.d.line([s.X(0.62), s.Y(0.66), s.X(0.75), s.Y(0.78), s.X(0.88), s.Y(0.70)],
             fill=(40, 40, 40), width=1)
    s.d.line([s.X(0.62), s.Y(0.66), s.X(0.72), s.Y(0.84), s.X(0.84), s.Y(0.78)],
             fill=(40, 40, 40), width=1)
    # standing pole, right
    s.LN(0.90, 0.98, 0.90, 0.55, (60, 45, 30), width=4)
    s.LN(0.85, 0.58, 0.95, 0.58, (60, 45, 30), width=3)
    # snowflakes
    for fx, fy in [(0.1, 0.2), (0.3, 0.3), (0.5, 0.15), (0.7, 0.28),
                   (0.85, 0.35), (0.4, 0.45), (0.15, 0.5), (0.95, 0.2)]:
        s.EC(fx, fy, 0.008, 0.008 * s.w / s.h, (255, 255, 255))
    s.R(0, 0.97, 1, 1, (225, 232, 238))


def scene5(s):
    """El Nino floods: submerged street, rescue boat, rain."""
    s.R(0, 0, 1, 0.5, (120, 140, 160))
    s.cloud(0.2, 0.1, 1.3, fill=(200, 205, 210))
    s.cloud(0.65, 0.06, 1.1, fill=(200, 205, 210))
    # half-submerged houses
    s.R(0.04, 0.42, 0.30, 0.72, (170, 120, 80))
    s.P([(0.02, 0.42), (0.17, 0.30), (0.32, 0.42)], fill=(140, 60, 50))
    s.R(0.13, 0.55, 0.21, 0.72, (70, 50, 40))
    s.R(0.70, 0.46, 0.96, 0.74, (120, 140, 170))
    s.P([(0.68, 0.46), (0.83, 0.34), (0.98, 0.46)], fill=(90, 60, 60))
    s.R(0.79, 0.58, 0.87, 0.74, (70, 50, 40))
    # flood water
    s.R(0, 0.68, 1, 1, (70, 120, 150))
    s.waves(0.78, fill=(200, 225, 235), n=4)
    s.waves(0.9, fill=(200, 225, 235), n=4)
    # rescue boat with people
    s.P([(0.36, 0.78), (0.62, 0.78), (0.58, 0.88), (0.40, 0.88)],
        fill=(220, 90, 40))
    s.person(0.44, 0.79, (30, 110, 200), s=0.9)
    s.person(0.54, 0.79, (220, 180, 40), s=0.9)
    s.LN(0.49, 0.78, 0.49, 0.60, (90, 70, 50), width=2)
    s.R(0.49, 0.60, 0.56, 0.66, (255, 255, 255))
    # rain streaks
    for fx in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 0.95):
        s.LN(fx, 0.16, fx - 0.02, 0.28, (210, 220, 230), width=1)
        s.LN(fx, 0.34, fx - 0.02, 0.46, (210, 220, 230), width=1)


def scene6(s):
    """EU budget summit: EU flag, parliament glass building, table."""
    s.R(0, 0, 1, 0.55, SKY)
    s.cloud(0.75, 0.12, 1.0)
    s.sun(0.88, 0.14, 0.04)
    # EU flag on a pole, left
    s.flagpole(0.08, 0.12, 0.95)
    s.R(0.08, 0.12, 0.34, 0.34, (0, 51, 153))
    for i in range(12):
        import math
        ang = i * math.pi / 6
        s.star5(0.21 + 0.085 * math.cos(ang), 0.23 + 0.075 * math.sin(ang),
                0.011, (255, 215, 0))
    # glass parliament building, right
    s.R(0.48, 0.42, 0.96, 0.95, (150, 180, 200))
    s.P([(0.48, 0.42), (0.72, 0.28), (0.96, 0.42)], fill=(170, 195, 212))
    for r in range(3):
        for c in range(6):
            s.R(0.52 + c * 0.07, 0.48 + r * 0.13, 0.57 + c * 0.07,
                0.56 + r * 0.13, (90, 130, 160))
    s.R(0, 0.72, 1, 1, (120, 130, 120))
    # negotiation table with documents and people
    s.R(0.30, 0.78, 0.72, 0.86, (120, 80, 50))
    s.R(0.34, 0.74, 0.42, 0.78, (255, 255, 255))
    s.R(0.60, 0.74, 0.68, 0.78, (255, 255, 255))
    s.LN(0.38, 0.76, 0.40, 0.76, (40, 40, 40), width=1)
    s.person(0.36, 0.79, (30, 60, 120), s=0.85)
    s.person(0.66, 0.79, (120, 30, 30), s=0.85)
    s.person(0.51, 0.79, (40, 100, 60), s=0.85)


# ---------------------------------------------------------------- scenes 7-12
def scene7(s):
    """Tirana protest: crowd with placards, police shields, square."""
    s.R(0, 0, 1, 0.5, SKY)
    s.cloud(0.25, 0.1, 1.0)
    s.cloud(0.7, 0.07, 0.9)
    # city blocks behind
    s.R(0.02, 0.34, 0.20, 0.62, (180, 160, 130))
    s.R(0.24, 0.28, 0.42, 0.62, (160, 140, 120))
    s.R(0.80, 0.32, 0.98, 0.62, (170, 150, 125))
    s.R(0, 0.62, 1, 1, (200, 190, 170))
    # Albanian flag on a pole
    s.flagpole(0.60, 0.10, 0.62)
    s.R(0.60, 0.10, 0.76, 0.24, (204, 0, 0))
    s.P([(0.62, 0.15), (0.68, 0.13), (0.68, 0.17), (0.74, 0.15),
         (0.72, 0.20), (0.68, 0.19), (0.68, 0.22), (0.66, 0.18)],
        fill=(20, 20, 20))
    # crowd of demonstrators with placards
    for i, (fx, shirt) in enumerate([(0.12, (200, 60, 40)), (0.24, (40, 90, 180)),
                                     (0.36, (220, 170, 40)), (0.48, (60, 140, 80)),
                                     (0.72, (150, 60, 160)), (0.86, (40, 120, 160))]):
        s.person(fx, 0.97, shirt, s=1.0)
        if i % 2 == 0:
            s.LN(fx, 0.80, fx, 0.62, (90, 70, 50), width=2)
            s.R(fx - 0.045, 0.55, fx + 0.045, 0.62, (255, 255, 255),
                outline=(40, 40, 40), width=1)
            s.LN(fx - 0.03, 0.585, fx + 0.03, 0.585, (176, 32, 32), width=2)
    # police line with shields, right
    for fx in (0.62, 0.70, 0.78):
        s.person(fx, 0.97, (20, 30, 60), s=1.05)
        s.R(fx - 0.05, 0.72, fx - 0.01, 0.92, (40, 60, 110),
            outline=(20, 30, 60), width=1)


def scene8(s):
    """Kunar school blast: school, mountains, smoke, ambulance."""
    s.R(0, 0, 1, 0.5, (150, 190, 220))
    s.cloud(0.2, 0.1, 1.0)
    # mountains
    s.P([(0, 0.5), (0.18, 0.24), (0.34, 0.5)], fill=(120, 130, 150))
    s.P([(0.28, 0.5), (0.48, 0.20), (0.66, 0.5)], fill=(100, 112, 135))
    s.P([(0.62, 0.5), (0.82, 0.26), (1, 0.5)], fill=(120, 130, 150))
    s.P([(0.44, 0.27), (0.48, 0.20), (0.52, 0.27)], fill=(255, 255, 255))
    s.R(0, 0.5, 1, 1, (170, 160, 130))
    # school building, left
    s.R(0.05, 0.58, 0.42, 0.92, (210, 180, 140))
    s.P([(0.03, 0.58), (0.235, 0.44), (0.44, 0.58)], fill=(150, 60, 50))
    s.R(0.19, 0.72, 0.28, 0.92, (90, 60, 40))
    for cx in (0.09, 0.32):
        s.R(cx, 0.64, cx + 0.07, 0.74, (140, 190, 220))
    # smoke + burst behind the school
    s.cloud(0.52, 0.42, 1.5, fill=(110, 110, 110))
    s.cloud(0.58, 0.32, 1.2, fill=(140, 140, 140))
    s.burst(0.52, 0.52, 0.07, (255, 150, 40))
    s.burst(0.52, 0.52, 0.04, (255, 210, 80))
    # ambulance, right
    s.R(0.62, 0.74, 0.94, 0.90, (255, 255, 255), outline=(180, 30, 30), width=2)
    s.R(0.62, 0.74, 0.76, 0.90, (240, 240, 240))
    s.R(0.77, 0.80, 0.83, 0.84, (220, 30, 30))
    s.R(0.79, 0.78, 0.81, 0.86, (220, 30, 30))
    s.EC(0.69, 0.92, 0.03, 0.03 * s.w / s.h, (30, 30, 30))
    s.EC(0.88, 0.92, 0.03, 0.03 * s.w / s.h, (30, 30, 30))
    s.R(0.62, 0.70, 0.70, 0.74, (220, 30, 30))
    # paramedic
    s.person(0.56, 0.96, (220, 30, 30), s=0.9)


def scene9(s):
    """Makkah Alliance: three flags, conference table, Faisal Mosque."""
    s.R(0, 0, 1, 0.55, SKY)
    s.cloud(0.2, 0.1, 1.0)
    s.cloud(0.7, 0.07, 0.9)
    # Faisal Mosque silhouette, right
    s.P([(0.66, 0.62), (0.80, 0.30), (0.94, 0.62)], fill=(240, 240, 235))
    s.LN(0.60, 0.62, 0.60, 0.28, (240, 240, 235), width=3)
    s.LN(0.97, 0.62, 0.97, 0.34, (240, 240, 235), width=3)
    s.R(0, 0.62, 1, 1, (150, 140, 120))
    # three flags on poles: Turkiye, Pakistan, Saudi Arabia
    # Turkiye: red, white crescent + star
    s.flagpole(0.10, 0.12, 0.62)
    s.R(0.10, 0.12, 0.30, 0.30, (227, 10, 23))
    s.EC(0.185, 0.21, 0.035, 0.035 * s.w / s.h, (255, 255, 255))
    s.EC(0.195, 0.21, 0.028, 0.028 * s.w / s.h, (227, 10, 23))
    s.star5(0.245, 0.21, 0.016, (255, 255, 255))
    # Pakistan: green with white stripe, crescent + star
    s.flagpole(0.38, 0.12, 0.62)
    s.R(0.38, 0.12, 0.43, 0.30, (255, 255, 255))
    s.R(0.43, 0.12, 0.58, 0.30, (0, 102, 0))
    s.EC(0.50, 0.21, 0.03, 0.03 * s.w / s.h, (255, 255, 255))
    s.EC(0.508, 0.21, 0.024, 0.024 * s.w / s.h, (0, 102, 0))
    s.star5(0.535, 0.21, 0.012, (255, 255, 255))
    # Saudi Arabia: green field, white sword line
    s.flagpole(0.66, 0.12, 0.62)
    s.R(0.66, 0.12, 0.86, 0.30, (0, 110, 60))
    s.LN(0.69, 0.26, 0.83, 0.26, (255, 255, 255), width=2)
    s.R(0.70, 0.19, 0.82, 0.225, (255, 255, 255))
    # conference table with delegates
    s.R(0.16, 0.80, 0.84, 0.88, (110, 75, 45))
    s.R(0.22, 0.75, 0.30, 0.80, (255, 255, 255))
    s.R(0.46, 0.75, 0.54, 0.80, (255, 255, 255))
    s.R(0.70, 0.75, 0.78, 0.80, (255, 255, 255))
    s.person(0.26, 0.81, (40, 60, 120), s=0.85)
    s.person(0.50, 0.81, (30, 90, 40), s=0.85)
    s.person(0.74, 0.81, (120, 40, 40), s=0.85)


def scene10(s):
    """Taiwan vote: ballot box, Taiwan flag, voters queue."""
    s.R(0, 0, 1, 0.55, SKY)
    s.cloud(0.2, 0.1, 1.0)
    s.cloud(0.68, 0.08, 0.9)
    s.sun(0.88, 0.14, 0.04)
    # polling station building
    s.R(0.04, 0.44, 0.96, 0.95, (220, 210, 190))
    s.P([(0.02, 0.44), (0.50, 0.28), (0.98, 0.44)], fill=(140, 60, 50))
    s.R(0.44, 0.62, 0.56, 0.95, (90, 60, 40))
    # Taiwan flag on the roof
    s.flagpole(0.50, 0.10, 0.30)
    s.R(0.50, 0.10, 0.70, 0.24, (254, 0, 0))
    s.R(0.50, 0.10, 0.60, 0.17, (0, 0, 149))
    s.EC(0.55, 0.135, 0.018, 0.018 * s.w / s.h, (255, 255, 255))
    s.star5(0.55, 0.135, 0.010, (0, 0, 149))
    # ballot box on a table
    s.R(0.14, 0.78, 0.34, 0.88, (150, 110, 70))
    s.R(0.16, 0.70, 0.32, 0.78, (220, 220, 220), outline=(60, 60, 60), width=1)
    s.LN(0.22, 0.70, 0.26, 0.70, (60, 60, 60), width=2)
    s.R(0.20, 0.60, 0.28, 0.70, (255, 255, 255), outline=(60, 60, 60), width=1)
    # queue of voters
    for i, (fx, shirt) in enumerate([(0.44, (200, 60, 40)), (0.58, (40, 90, 180)),
                                     (0.72, (60, 140, 80)), (0.86, (220, 170, 40))]):
        s.person(fx, 0.95, shirt, s=1.0)
        if i < 3:
            s.R(fx + 0.03, 0.72, fx + 0.09, 0.80, (255, 255, 255),
                outline=(60, 60, 60), width=1)


def scene11(s):
    """Japan baby bonus: family, yen coins, sakura tree."""
    s.R(0, 0, 1, 0.55, (170, 210, 235))
    s.cloud(0.2, 0.1, 1.0)
    s.cloud(0.68, 0.08, 0.9)
    s.sun(0.86, 0.14, 0.045)
    s.R(0, 0.55, 1, 1, (140, 180, 120))
    # house, left
    s.R(0.04, 0.60, 0.30, 0.92, (220, 200, 170))
    s.P([(0.02, 0.60), (0.17, 0.46), (0.32, 0.60)], fill=(120, 60, 60))
    s.R(0.13, 0.72, 0.21, 0.92, (90, 60, 40))
    s.R(0.07, 0.66, 0.12, 0.74, (150, 200, 230))
    # sakura tree, right
    s.LN(0.82, 0.95, 0.82, 0.55, (90, 60, 40), width=4)
    s.LN(0.82, 0.62, 0.72, 0.48, (90, 60, 40), width=3)
    s.LN(0.82, 0.60, 0.92, 0.46, (90, 60, 40), width=3)
    for fx, fy, r in [(0.72, 0.44, 0.06), (0.82, 0.38, 0.07), (0.92, 0.44, 0.06),
                      (0.78, 0.50, 0.05), (0.88, 0.50, 0.05)]:
        s.EC(fx, fy, r, r * s.w / s.h, (255, 170, 200))
    # family: two parents + baby
    s.person(0.42, 0.95, (40, 90, 180), s=1.1)
    s.person(0.56, 0.95, (200, 60, 120), s=1.1)
    s.EC(0.49, 0.80, 0.022, 0.022 * s.w / s.h, (232, 180, 140))
    s.R(0.47, 0.82, 0.51, 0.90, (255, 220, 220))
    # gold yen coins falling / stacked
    for fx, fy in [(0.36, 0.60), (0.64, 0.58), (0.50, 0.50)]:
        s.EC(fx, fy, 0.035, 0.035 * s.w / s.h, (255, 205, 60),
             outline=(180, 130, 20), width=2)
        s.d.text((s.X(fx), s.Y(fy)), "¥", font=font(SANS_B, 13),
                 fill=(140, 100, 10), anchor="mm")
    s.R(0.62, 0.90, 0.78, 0.95, (255, 205, 60), outline=(180, 130, 20), width=1)
    s.R(0.64, 0.85, 0.76, 0.90, (255, 215, 90), outline=(180, 130, 20), width=1)


def scene12(s):
    """Africa famine warning: cracked dry earth, empty bowl, acacia, aid sacks."""
    s.R(0, 0, 1, 0.5, (250, 200, 130))
    s.sun(0.82, 0.16, 0.06, fill=(255, 180, 60))
    s.cloud(0.2, 0.12, 0.9, fill=(250, 230, 200))
    # distant hills
    s.P([(0, 0.5), (0.25, 0.38), (0.5, 0.5)], fill=(190, 150, 110))
    s.P([(0.5, 0.5), (0.75, 0.40), (1, 0.5)], fill=(180, 140, 100))
    s.R(0, 0.5, 1, 1, (205, 160, 105))
    # cracked earth
    for pts in [[(0.10, 0.62), (0.16, 0.72), (0.12, 0.82), (0.20, 0.92)],
                [(0.55, 0.60), (0.60, 0.70), (0.52, 0.80), (0.62, 0.92)],
                [(0.35, 0.66), (0.40, 0.76), (0.34, 0.86), (0.44, 0.96)]]:
        s.d.line([(s.X(a), s.Y(b)) for a, b in pts], fill=(120, 85, 50), width=2)
    # acacia tree, left
    s.LN(0.16, 0.95, 0.16, 0.62, (90, 60, 35), width=4)
    s.LN(0.16, 0.68, 0.08, 0.58, (90, 60, 35), width=3)
    s.LN(0.16, 0.66, 0.26, 0.56, (90, 60, 35), width=3)
    s.E(0.05, 0.50, 0.28, 0.58, (90, 140, 60))
    # empty bowl + spoon, centre
    s.P([(0.44, 0.86), (0.60, 0.86), (0.57, 0.95), (0.47, 0.95)],
        fill=(210, 200, 180), outline=(120, 100, 80))
    s.LN(0.62, 0.84, 0.70, 0.78, (150, 150, 150), width=2)
    # aid sacks, right
    for fx, fy, c in [(0.74, 0.88, (230, 220, 200)), (0.84, 0.88, (220, 210, 190)),
                      (0.79, 0.78, (235, 225, 205))]:
        s.E(fx - 0.05, fy - 0.07, fx + 0.05, fy + 0.02, c, outline=(150, 130, 110))
    s.R(0.72, 0.80, 0.78, 0.83, (176, 32, 32))
    # two distant figures walking
    s.person(0.40, 0.72, (120, 60, 40), s=0.7)
    s.person(0.48, 0.72, (60, 80, 120), s=0.7)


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
    d.line([M, 80, W - M, 80], fill=NAVY, width=2)

    # 2. Ticker
    d.rectangle([M, 86, W - M, 116], fill=NAVY)
    f_tick = font(SANS_B, 15)
    while d.textlength(TICKER, font=f_tick) > W - 2 * M - 24:
        f_tick = font(SANS_B, f_tick.size - 1)
    d.text((M + 20, 101), TICKER, font=f_tick, fill=(255, 255, 255),
           anchor="lm")
    d.ellipse([M + 8, 97, M + 16, 105], fill=GOLD)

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
            card_num_badge(d, x + 6, y + 6, i + 1)
            official_badge(d, x + cw - 6, y + 6)
            by = y + scene_h + 7
            d.text((x + 8, by), region, font=font(SANS_B, 11), fill=RED)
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
        d.text((x + 8, ly + 13), rng, font=font(SANS_B, 13),
               fill=(255, 255, 255), anchor="lm")
        d.text((x + 78, ly + 13), title, font=font(SANS_B, 12),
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
    d.text((snap_x + 8, ly + 13), "GLOBAL SNAPSHOT", font=font(SANS_B, 13),
           fill=(255, 255, 255), anchor="lm")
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
    d.text((loc_x + 8, fy + 12), "STORY LOCATOR", font=font(SANS_B, 13),
           fill=(255, 255, 255), anchor="lm")
    proj2 = draw_map(d, loc_x, fy + 24, loc_x + loc_w, fy + fh)
    for n, lo, la in LOCATOR_PINS:
        px, py = proj2(lo, la)
        dx, dy = PIN_NUDGE[n]
        num_badge(d, px + dx, py + dy, n, r=10)
    # THE DAY IN UTC
    utc_x, utc_w = 452, 250
    d.rectangle([utc_x, fy, utc_x + utc_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    f_utc = font(SANS_B, 15)
    d.text((utc_x + (utc_w - d.textlength("THE DAY", font=f_utc)) / 2, fy + 12),
           "THE DAY", font=f_utc, fill=NAVY)
    d.text((utc_x + (utc_w - d.textlength("IN UTC", font=f_utc)) / 2, fy + 30),
           "IN UTC", font=f_utc, fill=NAVY)
    uy = fy + 58
    for item in UTC_ITEMS:
        d.ellipse([utc_x + 12, uy + 4, utc_x + 18, uy + 10], fill=RED)
        uy = text_block(d, utc_x + 24, uy, item, font(SANS, 11.5), INK,
                        utc_w - 34, 14, max_lines=2) + 8
    # DATE CHECK
    dc_x, dc_w = 710, 200
    d.rectangle([dc_x, fy, dc_x + dc_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    d.text((dc_x + 10, fy + 12), "DATE CHECK", font=font(SANS_B, 14),
           fill=RED)
    dy = fy + 38
    for item in DATE_CHECK_ITEMS:
        dy = text_block(d, dc_x + 10, dy, item, font(SANS, 11), INK,
                        dc_w - 20, 14, max_lines=2) + 10
    # EARLIER EVENTS
    ee_x, ee_w = 918, 380
    d.rectangle([ee_x, fy, ee_x + ee_w, fy + fh], fill=CREAM,
                outline=(200, 190, 170), width=1)
    d.text((ee_x + 10, fy + 12), "EARLIER EVENTS", font=font(SANS_B, 14),
           fill=RED)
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
