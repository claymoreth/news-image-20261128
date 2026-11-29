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
    import math
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    skies = {
        "taipei": (178, 220, 238), "brussels": (0, 51, 153), "riyadh": (12, 18, 40),
        "jakarta": (135, 206, 235), "bali": (140, 210, 235), "sabah": (240, 150, 60),
        "yangon": (245, 170, 80), "asadabad": (228, 202, 172), "colombo": (245, 235, 210),
        "islamabad": (198, 228, 198), "tashkent": (140, 200, 235), "abudhabi": (250, 180, 110),
        "aden": (120, 190, 230),
    }
    grounds = {
        "taipei": (90, 170, 90), "brussels": (120, 125, 110), "riyadh": (30, 32, 50),
        "jakarta": (70, 160, 80), "bali": (120, 120, 125), "sabah": (90, 70, 50),
        "yangon": (200, 140, 60), "asadabad": (150, 140, 120), "colombo": (120, 180, 100),
        "islamabad": (140, 190, 140), "tashkent": (110, 110, 110), "abudhabi": (180, 140, 90),
        "aden": (20, 110, 170),
    }
    sky = skies.get(kind, (180, 180, 170))
    d.rectangle(box, fill=sky)
    gy = y1 - h * 0.24
    d.rectangle([x0, gy, x1, y1], fill=grounds.get(kind, (90, 90, 80)))

    def X(fx):
        return x0 + w * fx

    def Y(fy):
        return y0 + h * fy

    def R(fx0, fy0, fx1, fy1, fill, outline=None, width=1):
        d.rectangle([X(fx0), Y(fy0), X(fx1), Y(fy1)], fill=fill, outline=outline, width=width)

    def E(fx0, fy0, fx1, fy1, fill, outline=None, width=1):
        d.ellipse([X(fx0), Y(fy0), X(fx1), Y(fy1)], fill=fill, outline=outline, width=width)

    def P(pts, fill=None, outline=None):
        d.polygon([(X(a), Y(b)) for a, b in pts], fill=fill, outline=outline)

    def LN(fx0, fy0, fx1, fy1, fill, width=1):
        d.line([X(fx0), Y(fy0), X(fx1), Y(fy1)], fill=fill, width=width)

    def RR(fx0, fy0, fx1, fy1, fill, outline=None):
        px0, py0, px1, py1 = X(fx0), Y(fy0), X(fx1), Y(fy1)
        if (py1 - py0) < 14 or (px1 - px0) < 14:
            d.rectangle([px0, py0, px1, py1], fill=fill, outline=outline)
        else:
            d.rounded_rectangle([px0, py0, px1, py1], radius=2, fill=fill, outline=outline)

    def cloud(fx, fy, s):
        # s = width fraction of one puff
        c = (255, 255, 255)
        E(fx, fy, fx + s, fy + s * 0.55, c)
        E(fx + s * 0.5, fy - s * 0.28, fx + s * 1.3, fy + s * 0.4, c)
        E(fx + s * 1.0, fy, fx + s * 1.8, fy + s * 0.55, c)
        R(fx + s * 0.15, fy + s * 0.3, fx + s * 1.65, fy + s * 0.55, c)

    def sun_disc(fx, fy, r, fill=(255, 214, 90)):
        E(fx - r, fy - r, fx + r, fy + r, fill)

    def star5(fx, fy, r, fill):
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((fx + rr * math.cos(ang), fy + rr * math.sin(ang)))
        d.polygon([(X(a), Y(b)) for a, b in pts], fill=fill)

    def burst(fx, fy, r, fill):
        pts = []
        for i in range(16):
            ang = i * math.pi / 8
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((fx + rr * math.cos(ang), fy + rr * math.sin(ang)))
        d.polygon([(X(a), Y(b)) for a, b in pts], fill=fill)

    def person(fx, fy_feet, shirt, skin=(232, 180, 140), s=1.0):
        # fy_feet: fraction of box height where feet stand; head radius scales with h
        hr = 0.055 * s
        bw = 0.05 * s
        bh = 0.13 * s
        E(fx - hr, fy_feet - bh - 2 * hr, fx + hr, fy_feet - bh, skin)
        RR(fx - bw, fy_feet - bh, fx + bw, fy_feet, shirt)
        LN(fx - bw * 0.6, fy_feet, fx - bw * 0.6, fy_feet + 0.02, (40, 40, 40), 2)
        LN(fx + bw * 0.6, fy_feet, fx + bw * 0.6, fy_feet + 0.02, (40, 40, 40), 2)

    def pole_flag(fx, fy_top, fy_base, stripes):
        # stripes: list of (fy0, fy1, color) fractions relative to flag height
        LN(fx, fy_top, fx, fy_base, (60, 60, 60), 2)
        fw, fh = 0.13, 0.16
        for a, b, col in stripes:
            R(fx, fy_top + a * fh, fx + fw, fy_top + b * fh, col)

    def crescent(fx, fy, r, fill):
        E(fx - r, fy - r, fx + r, fy + r, fill)
        E(fx - r * 0.55, fy - r, fx + r * 1.35, fy + r, sky)

    if kind == "taipei":
        sun_disc(0.85, 0.16, 0.055)
        cloud(0.55, 0.10, 0.07)
        cloud(0.08, 0.06, 0.06)
        # Taiwan flag, left: red field, blue canton, white sun + 12 rays
        R(0.04, 0.12, 0.30, 0.42, (254, 0, 0))
        R(0.04, 0.12, 0.17, 0.27, (0, 0, 149))
        cx, cy, cr = 0.105, 0.195, 0.032
        E(cx - cr, cy - cr, cx + cr, cy + cr, (255, 255, 255))
        for i in range(12):
            a = i * math.pi / 6
            LN(cx + cr * 0.9 * math.cos(a), cy + cr * 0.9 * math.sin(a),
               cx + cr * 1.9 * math.cos(a), cy + cr * 1.9 * math.sin(a), (255, 255, 255), 1)
        # Ballot box centre + ballot paper with green check
        R(0.38, 0.42, 0.62, 0.76, (255, 255, 255), outline=(120, 120, 120))
        R(0.38, 0.42, 0.62, 0.50, (200, 30, 40))
        R(0.47, 0.44, 0.53, 0.48, (40, 40, 40))
        P([(0.50, 0.30), (0.56, 0.30), (0.56, 0.46), (0.50, 0.46)], (255, 255, 255), outline=(150, 150, 150))
        LN(0.515, 0.38, 0.53, 0.42, (0, 160, 60), 2)
        LN(0.53, 0.42, 0.555, 0.33, (0, 160, 60), 2)
        f = font(SANS_B, max(7, int(h * 0.11)))
        d.text((X(0.44), Y(0.55)), "VOTE", font=f, fill=(168, 30, 38))
        # Queue of 4 voters, right (below badge zone)
        person(0.68, 0.98, (30, 90, 180))
        person(0.76, 0.98, (200, 60, 60))
        person(0.84, 0.98, (240, 200, 40))
        person(0.92, 0.98, (40, 160, 90))
        # ground line + small ballot paper on ground
        LN(0.02, 0.76, 0.98, 0.76, (60, 120, 60), 1)
    elif kind == "brussels":
        # EU flag: 12 gold stars in a circle, centre-left
        cx, cy, rr = 0.34, 0.36, 0.24
        for i in range(12):
            a = -math.pi / 2 + i * math.pi / 6
            star5(cx + rr * math.cos(a), cy + rr * 0.62 * math.sin(a), 0.028, (255, 204, 0))
        # Parliament hemicycle building, bottom
        P([(0.42, 0.60), (0.50, 0.40), (0.58, 0.60)], (225, 222, 210))  # dome roof
        E(0.485, 0.37, 0.515, 0.41, (255, 204, 0))
        R(0.40, 0.56, 0.98, 0.76, (210, 205, 190))
        R(0.40, 0.56, 0.98, 0.61, (150, 140, 120))
        for px in (0.44, 0.54, 0.64, 0.74, 0.84):
            R(px, 0.61, px + 0.04, 0.76, (245, 242, 230))
        R(0.585, 0.66, 0.615, 0.76, (60, 60, 70))
        # negotiation table with document stacks, left-bottom
        R(0.04, 0.68, 0.34, 0.74, (120, 85, 50))
        R(0.08, 0.60, 0.16, 0.68, (255, 255, 255), outline=(150, 150, 150))
        R(0.10, 0.62, 0.14, 0.64, (200, 30, 40))
        R(0.20, 0.62, 0.28, 0.68, (255, 255, 255), outline=(150, 150, 150))
        R(0.22, 0.64, 0.26, 0.66, (0, 80, 160))
        LN(0.06, 0.74, 0.06, 0.98, (80, 55, 30), 2)
        LN(0.30, 0.74, 0.30, 0.98, (80, 55, 30), 2)
        # small EU pennant on building
        LN(0.50, 0.52, 0.50, 0.44, (60, 60, 60), 2)
        P([(0.50, 0.44), (0.58, 0.47), (0.50, 0.50)], (255, 204, 0))
    elif kind == "riyadh":
        for sx, sy in [(0.08, 0.12), (0.25, 0.06), (0.45, 0.15), (0.62, 0.08), (0.78, 0.18), (0.92, 0.08), (0.35, 0.25)]:
            star5(sx, sy, 0.02, (255, 255, 255))
        crescent(0.55, 0.12, 0.05, (240, 240, 220))
        # explosion in sky, centre
        burst(0.42, 0.38, 0.09, (255, 140, 0))
        burst(0.42, 0.38, 0.05, (255, 220, 80))
        # 2 missiles with smoke trails
        P([(0.10, 0.30), (0.16, 0.28), (0.16, 0.33), (0.10, 0.33)], (220, 220, 220))
        P([(0.16, 0.28), (0.19, 0.305), (0.16, 0.33)], (255, 140, 0))
        LN(0.02, 0.34, 0.10, 0.31, (255, 255, 255), 2)
        E(0.02, 0.32, 0.06, 0.36, (200, 200, 200))
        P([(0.72, 0.24), (0.78, 0.22), (0.78, 0.27), (0.72, 0.27)], (220, 220, 220))
        P([(0.78, 0.22), (0.81, 0.245), (0.78, 0.27)], (255, 140, 0))
        LN(0.64, 0.28, 0.72, 0.25, (255, 255, 255), 2)
        E(0.60, 0.26, 0.64, 0.30, (200, 200, 200))
        # skyline: 5 towers with lit windows
        for i, (bx, bw_, bh_) in enumerate([(0.03, 0.14, 0.30), (0.20, 0.16, 0.42), (0.39, 0.13, 0.26), (0.55, 0.17, 0.38), (0.75, 0.15, 0.30)]):
            R(bx, 0.76 - bh_, bx + bw_, 0.76, (45, 50, 80))
            R(bx + 0.01, 0.76 - bh_ + 0.02, bx + bw_ - 0.01, 0.76 - bh_ + 0.05, (255, 220, 100))
            for wy in (0.76 - bh_ + 0.10, 0.76 - bh_ + 0.17, 0.76 - bh_ + 0.24):
                if wy < 0.74:
                    R(bx + 0.02, wy, bx + 0.05, wy + 0.03, (255, 220, 100))
                    R(bx + bw_ - 0.05, wy, bx + bw_ - 0.02, wy + 0.03, (255, 220, 100))
        # antenna on tallest tower + red beacon
        LN(0.28, 0.34, 0.28, 0.28, (200, 200, 200), 2)
        E(0.265, 0.255, 0.295, 0.285, (255, 60, 60))
    elif kind == "jakarta":
        sun_disc(0.12, 0.14, 0.06)
        cloud(0.55, 0.08, 0.07)
        cloud(0.30, 0.05, 0.05)
        # stadium bowl: outer wall + 3 tier bands + track
        P([(0.05, 0.72), (0.10, 0.52), (0.90, 0.52), (0.95, 0.72)], (230, 230, 225))
        R(0.10, 0.52, 0.90, 0.57, (200, 60, 40))
        R(0.12, 0.57, 0.88, 0.62, (255, 255, 255))
        R(0.14, 0.62, 0.86, 0.67, (0, 90, 160))
        E(0.30, 0.64, 0.70, 0.74, (200, 60, 40))
        E(0.36, 0.66, 0.64, 0.72, (90, 170, 90))
        LN(0.32, 0.69, 0.68, 0.69, (255, 255, 255), 1)
        # torch with flame, left of track
        R(0.16, 0.66, 0.20, 0.76, (150, 110, 60))
        P([(0.15, 0.66), (0.18, 0.54), (0.21, 0.66)], (255, 140, 0))
        P([(0.165, 0.66), (0.18, 0.58), (0.195, 0.66)], (255, 220, 80))
        # 2 flag poles: Indonesia + Malaysia
        pole_flag(0.80, 0.30, 0.76, [(0, 0.5, (220, 30, 30)), (0.5, 1.0, (255, 255, 255))])
        LN(0.88, 0.30, 0.88, 0.76, (60, 60, 60), 2)
        R(0.88, 0.30, 0.97, 0.33, (220, 30, 30))
        R(0.88, 0.33, 0.97, 0.36, (255, 255, 255))
        R(0.88, 0.36, 0.97, 0.39, (220, 30, 30))
        R(0.88, 0.39, 0.97, 0.42, (255, 255, 255))
        R(0.88, 0.30, 0.915, 0.37, (0, 0, 140))
        star5(0.90, 0.335, 0.012, (255, 220, 0))
        # crowd dots on tiers
        for cx in (0.22, 0.34, 0.46, 0.58, 0.70, 0.82):
            E(cx - 0.012, 0.585, cx + 0.012, 0.615, (30, 30, 30))
    elif kind == "bali":
        sun_disc(0.10, 0.13, 0.055)
        cloud(0.45, 0.08, 0.07)
        cloud(0.70, 0.05, 0.05)
        # runway with dashes
        R(0.0, 0.70, 1.0, 0.86, (90, 90, 95))
        for dx in (0.05, 0.20, 0.35, 0.50, 0.65, 0.80):
            R(dx, 0.77, dx + 0.08, 0.79, (255, 255, 255))
        # airplane: fuselage, tail, wing, windows, nose
        RR(0.08, 0.50, 0.62, 0.62, (255, 255, 255), outline=(120, 120, 120))
        P([(0.08, 0.50), (0.14, 0.38), (0.20, 0.50)], (0, 90, 160))
        P([(0.30, 0.62), (0.38, 0.74), (0.46, 0.62)], (200, 200, 205))
        P([(0.62, 0.52), (0.70, 0.52), (0.66, 0.60)], (0, 90, 160))
        for wx in (0.20, 0.28, 0.36, 0.44, 0.52):
            E(wx, 0.53, wx + 0.03, 0.565, (0, 120, 180))
        R(0.58, 0.52, 0.62, 0.56, (200, 30, 40))
        # control tower, right
        R(0.74, 0.34, 0.80, 0.70, (220, 220, 220), outline=(120, 120, 120))
        R(0.71, 0.26, 0.83, 0.36, (0, 90, 160))
        R(0.73, 0.29, 0.81, 0.33, (180, 230, 250))
        LN(0.77, 0.26, 0.77, 0.18, (60, 60, 60), 2)
        E(0.755, 0.155, 0.785, 0.185, (255, 60, 60))
        # prohibition sign (no-entry), mid-sky above the plane, clear of tower + badge
        E(0.34, 0.12, 0.46, 0.28, (255, 255, 255), outline=(220, 30, 30), width=3)
        LN(0.355, 0.265, 0.445, 0.135, (220, 30, 30), 3)
        # palm tree, far left
        LN(0.03, 0.70, 0.05, 0.52, (120, 85, 50), 3)
        for a in (-0.5, -0.15, 0.2, 0.55):
            LN(0.05, 0.52, 0.05 + 0.09 * math.cos(a - 1.57), 0.52 + 0.09 * math.sin(a - 1.57), (30, 140, 60), 2)
    elif kind == "sabah":
        sun_disc(0.82, 0.30, 0.07, (255, 180, 60))
        cloud(0.10, 0.10, 0.06)
        cloud(0.55, 0.06, 0.05)
        # pylon 1 (left, tall lattice)
        P([(0.10, 0.76), (0.14, 0.30), (0.18, 0.76)], outline=(40, 40, 40))
        LN(0.10, 0.76, 0.18, 0.76, (40, 40, 40), 2)
        LN(0.115, 0.60, 0.165, 0.60, (40, 40, 40), 2)
        LN(0.125, 0.45, 0.155, 0.45, (40, 40, 40), 2)
        LN(0.115, 0.60, 0.155, 0.45, (40, 40, 40), 1)
        LN(0.165, 0.60, 0.125, 0.45, (40, 40, 40), 1)
        LN(0.08, 0.36, 0.20, 0.36, (40, 40, 40), 3)
        LN(0.09, 0.42, 0.19, 0.42, (40, 40, 40), 2)
        # pylon 2 (right, shorter)
        P([(0.62, 0.76), (0.655, 0.42), (0.69, 0.76)], outline=(40, 40, 40))
        LN(0.63, 0.62, 0.68, 0.62, (40, 40, 40), 2)
        LN(0.635, 0.52, 0.675, 0.52, (40, 40, 40), 2)
        LN(0.60, 0.48, 0.71, 0.48, (40, 40, 40), 3)
        # sagging cables between pylons and off-frame
        LN(0.02, 0.34, 0.08, 0.37, (40, 40, 40), 1)
        LN(0.20, 0.37, 0.40, 0.44, (40, 40, 40), 1)
        LN(0.40, 0.44, 0.60, 0.48, (40, 40, 40), 1)
        LN(0.71, 0.48, 0.98, 0.40, (40, 40, 40), 1)
        # lightning bolt, centre
        P([(0.44, 0.10), (0.38, 0.34), (0.43, 0.34), (0.38, 0.56), (0.48, 0.28), (0.43, 0.28)], (255, 230, 0), outline=(200, 150, 0))
        # worker with yellow helmet, centre-bottom
        E(0.47, 0.60, 0.53, 0.68, (232, 180, 140))
        E(0.465, 0.585, 0.535, 0.63, (255, 220, 0))
        R(0.465, 0.615, 0.535, 0.63, (255, 220, 0))
        RR(0.465, 0.68, 0.535, 0.86, (255, 120, 0))
        R(0.49, 0.68, 0.51, 0.76, (255, 255, 255))
        # small house with lit window, far right
        R(0.86, 0.62, 0.97, 0.76, (200, 180, 150))
        P([(0.85, 0.62), (0.915, 0.50), (0.98, 0.62)], (150, 60, 40))
        R(0.895, 0.66, 0.935, 0.72, (255, 220, 100))
    elif kind == "yangon":
        sun_disc(0.85, 0.18, 0.07, (255, 190, 80))
        cloud(0.06, 0.10, 0.06)
        cloud(0.62, 0.06, 0.05)
        # Shwedagon pagoda: tiered base + bell + spire
        R(0.28, 0.70, 0.56, 0.76, (200, 150, 40))
        R(0.31, 0.64, 0.53, 0.70, (220, 170, 50))
        R(0.34, 0.58, 0.50, 0.64, (240, 190, 60))
        P([(0.34, 0.58), (0.42, 0.30), (0.50, 0.58)], (255, 215, 90))
        E(0.385, 0.42, 0.455, 0.52, (255, 230, 130))
        LN(0.42, 0.30, 0.42, 0.12, (180, 140, 40), 2)
        E(0.40, 0.10, 0.44, 0.15, (255, 220, 100))
        R(0.36, 0.20, 0.48, 0.23, (255, 215, 90))
        R(0.38, 0.26, 0.46, 0.29, (255, 215, 90))
        # classic telephone: cradle base + handset resting on top + dark sound arcs
        R(0.62, 0.68, 0.80, 0.76, (30, 30, 40))
        R(0.64, 0.64, 0.66, 0.68, (30, 30, 40))
        R(0.76, 0.64, 0.78, 0.68, (30, 30, 40))
        E(0.60, 0.54, 0.68, 0.66, (30, 30, 40))
        E(0.74, 0.54, 0.82, 0.66, (30, 30, 40))
        R(0.63, 0.56, 0.79, 0.62, (30, 30, 40))
        E(0.645, 0.575, 0.675, 0.605, (200, 200, 210))
        E(0.745, 0.575, 0.775, 0.605, (200, 200, 210))
        LN(0.71, 0.62, 0.71, 0.68, (90, 90, 95), 1)
        for rr in (0.05, 0.09, 0.13):
            d.arc([X(0.88 - rr), Y(0.58 - rr * 0.6), X(0.88 + rr), Y(0.58 + rr * 0.6)], -60, 60, fill=(40, 40, 60), width=2)
        # prayer flags string
        LN(0.02, 0.30, 0.26, 0.38, (60, 60, 60), 1)
        for i, col in enumerate([(220, 30, 30), (255, 220, 0), (0, 120, 60), (0, 80, 180)]):
            fx = 0.06 + i * 0.05
            fy = 0.315 + i * 0.02
            P([(fx, fy), (fx + 0.04, fy + 0.008), (fx + 0.04, fy + 0.07), (fx, fy + 0.07)], col)
        # ground shrubs
        E(0.60, 0.72, 0.70, 0.78, (40, 120, 60))
        E(0.80, 0.72, 0.90, 0.78, (40, 120, 60))
    elif kind == "asadabad":
        cloud(0.70, 0.08, 0.07)
        cloud(0.08, 0.06, 0.05)
        # school building
        R(0.06, 0.44, 0.52, 0.76, (235, 220, 190))
        P([(0.04, 0.44), (0.29, 0.26), (0.54, 0.44)], (180, 60, 40))
        R(0.25, 0.60, 0.33, 0.76, (120, 80, 50))
        for wx in (0.10, 0.18, 0.38, 0.46):
            R(wx, 0.50, wx + 0.06, 0.58, (120, 180, 220), outline=(100, 100, 100))
        LN(0.10, 0.54, 0.16, 0.54, (100, 100, 100), 1)
        LN(0.38, 0.54, 0.44, 0.54, (100, 100, 100), 1)
        # smoke + explosion above roof
        E(0.30, 0.06, 0.44, 0.20, (150, 150, 150))
        E(0.38, 0.02, 0.52, 0.16, (170, 170, 170))
        E(0.46, 0.08, 0.58, 0.20, (140, 140, 140))
        burst(0.44, 0.24, 0.08, (255, 140, 0))
        burst(0.44, 0.24, 0.045, (255, 220, 80))
        # ambulance, right
        RR(0.58, 0.52, 0.92, 0.72, (255, 255, 255), outline=(150, 150, 150))
        P([(0.92, 0.58), (0.98, 0.64), (0.98, 0.72), (0.92, 0.72)], (255, 255, 255))
        R(0.90, 0.55, 0.97, 0.63, (180, 220, 240), outline=(150, 150, 150))
        R(0.66, 0.57, 0.72, 0.63, (220, 30, 30))
        R(0.68, 0.59, 0.70, 0.61, (255, 255, 255))
        E(0.64, 0.70, 0.70, 0.76, (30, 30, 30))
        E(0.86, 0.70, 0.92, 0.76, (30, 30, 30))
        R(0.70, 0.55, 0.82, 0.58, (255, 60, 60))
        LN(0.70, 0.50, 0.70, 0.55, (60, 60, 60), 1)
        E(0.685, 0.48, 0.715, 0.51, (255, 60, 60))
        # fence posts, left foreground
        for fx in (0.08, 0.20, 0.32):
            LN(fx, 0.76, fx, 0.86, (100, 80, 60), 2)
        LN(0.06, 0.80, 0.40, 0.80, (100, 80, 60), 1)
    elif kind == "colombo":
        sun_disc(0.12, 0.14, 0.06)
        cloud(0.72, 0.08, 0.06)
        # white stupa (dagoba): tiers + dome + spire
        R(0.30, 0.70, 0.58, 0.76, (210, 205, 195))
        R(0.33, 0.64, 0.55, 0.70, (225, 220, 210))
        R(0.32, 0.62, 0.56, 0.66, (200, 170, 60))
        E(0.32, 0.34, 0.56, 0.64, (232, 228, 218), outline=(150, 145, 135), width=2)
        R(0.415, 0.28, 0.465, 0.36, (240, 235, 225))
        LN(0.44, 0.28, 0.44, 0.12, (200, 170, 60), 2)
        for yy in (0.16, 0.20, 0.24):
            R(0.42, yy, 0.46, yy + 0.02, (255, 215, 90))
        E(0.425, 0.10, 0.455, 0.14, (255, 220, 100))
        # lotus flower, left
        P([(0.12, 0.62), (0.15, 0.48), (0.18, 0.62)], (255, 150, 180))
        P([(0.06, 0.60), (0.10, 0.50), (0.14, 0.62)], (255, 180, 200))
        P([(0.16, 0.62), (0.20, 0.50), (0.24, 0.60)], (255, 180, 200))
        E(0.125, 0.58, 0.175, 0.64, (255, 220, 0))
        LN(0.15, 0.64, 0.15, 0.76, (40, 120, 60), 2)
        E(0.08, 0.72, 0.15, 0.78, (60, 160, 80))
        E(0.15, 0.72, 0.22, 0.78, (60, 160, 80))
        # monk in orange robe, right
        E(0.66, 0.54, 0.72, 0.62, (200, 150, 110))
        RR(0.645, 0.62, 0.735, 0.86, (255, 130, 0))
        LN(0.66, 0.62, 0.72, 0.76, (200, 90, 0), 2)
        # prayer flags
        LN(0.60, 0.20, 0.98, 0.28, (60, 60, 60), 1)
        for i, col in enumerate([(220, 30, 30), (255, 220, 0), (0, 120, 60), (0, 80, 180), (255, 130, 0)]):
            fx = 0.63 + i * 0.065
            fy = 0.215 + i * 0.013
            P([(fx, fy), (fx + 0.05, fy + 0.008), (fx + 0.05, fy + 0.06), (fx, fy + 0.06)], col)
        # second small lotus
        P([(0.80, 0.70), (0.83, 0.62), (0.86, 0.70)], (255, 150, 180))
        E(0.815, 0.68, 0.845, 0.72, (255, 220, 0))
    elif kind == "islamabad":
        cloud(0.45, 0.07, 0.06)
        cloud(0.08, 0.05, 0.05)
        sun_disc(0.90, 0.12, 0.05)
        # 3 flag poles: Pakistan, Turkiye, Saudi
        LN(0.12, 0.14, 0.12, 0.52, (60, 60, 60), 2)
        R(0.12, 0.14, 0.15, 0.30, (255, 255, 255))
        R(0.15, 0.14, 0.30, 0.30, (0, 100, 60))
        crescent(0.225, 0.22, 0.035, (255, 255, 255))
        star5(0.26, 0.22, 0.015, (255, 255, 255))
        LN(0.40, 0.14, 0.40, 0.52, (60, 60, 60), 2)
        R(0.40, 0.14, 0.58, 0.30, (227, 10, 23))
        crescent(0.49, 0.22, 0.035, (255, 255, 255))
        star5(0.53, 0.22, 0.015, (255, 255, 255))
        LN(0.68, 0.14, 0.68, 0.52, (60, 60, 60), 2)
        R(0.68, 0.14, 0.86, 0.30, (0, 100, 60))
        R(0.71, 0.20, 0.83, 0.22, (255, 255, 255))
        R(0.71, 0.24, 0.83, 0.255, (255, 255, 255))
        # conference table + documents + microphones + chairs
        R(0.10, 0.58, 0.90, 0.68, (120, 85, 50))
        R(0.16, 0.52, 0.28, 0.58, (255, 255, 255), outline=(150, 150, 150))
        R(0.44, 0.52, 0.56, 0.58, (255, 255, 255), outline=(150, 150, 150))
        R(0.72, 0.52, 0.84, 0.58, (255, 255, 255), outline=(150, 150, 150))
        for mx in (0.22, 0.50, 0.78):
            LN(mx, 0.58, mx, 0.50, (40, 40, 40), 1)
            E(mx - 0.015, 0.485, mx + 0.015, 0.515, (40, 40, 40))
        for cx in (0.18, 0.46, 0.74):
            R(cx, 0.68, cx + 0.08, 0.76, (60, 60, 90))
        # 3 seated delegates (heads above table)
        person(0.22, 0.58, (30, 60, 120), s=0.8)
        person(0.50, 0.58, (180, 40, 40), s=0.8)
        person(0.78, 0.58, (40, 120, 60), s=0.8)
    elif kind == "tashkent":
        sun_disc(0.10, 0.13, 0.055)
        cloud(0.55, 0.07, 0.06)
        cloud(0.80, 0.05, 0.04)
        # border gate: 2 pillars + beam + sign
        R(0.08, 0.34, 0.14, 0.70, (200, 200, 200), outline=(120, 120, 120))
        R(0.56, 0.34, 0.62, 0.70, (200, 200, 200), outline=(120, 120, 120))
        R(0.06, 0.28, 0.64, 0.38, (0, 90, 160))
        R(0.26, 0.38, 0.46, 0.52, (255, 255, 255), outline=(120, 120, 120))
        f = font(SANS_B, max(6, int(h * 0.09)))
        d.text((X(0.285), Y(0.40)), "BORDER", font=f, fill=(0, 90, 160))
        # barrier arm, red-white striped (below the sign, clear of the text)
        LN(0.14, 0.57, 0.56, 0.62, (220, 30, 30), 3)
        R(0.20, 0.565, 0.26, 0.595, (255, 255, 255))
        R(0.34, 0.585, 0.40, 0.615, (255, 255, 255))
        R(0.48, 0.60, 0.54, 0.63, (255, 255, 255))
        # road with centre dashes
        R(0.0, 0.70, 1.0, 0.98, (80, 80, 85))
        for dx in (0.05, 0.20, 0.35, 0.50, 0.65, 0.80):
            R(dx, 0.83, dx + 0.08, 0.85, (255, 255, 255))
        # guard booth, right
        R(0.72, 0.50, 0.88, 0.70, (240, 230, 200))
        P([(0.70, 0.50), (0.80, 0.40), (0.90, 0.50)], (180, 60, 40))
        R(0.76, 0.56, 0.84, 0.64, (120, 180, 220), outline=(100, 100, 100))
        # 2 flags: Uzbekistan + Kazakhstan on gate pillars
        LN(0.11, 0.34, 0.11, 0.18, (60, 60, 60), 2)
        R(0.11, 0.18, 0.20, 0.215, (0, 120, 200))
        R(0.11, 0.215, 0.20, 0.24, (255, 255, 255))
        R(0.11, 0.24, 0.20, 0.275, (0, 160, 80))
        crescent(0.135, 0.20, 0.018, (255, 255, 255))
        LN(0.59, 0.34, 0.59, 0.18, (60, 60, 60), 2)
        R(0.59, 0.18, 0.68, 0.275, (0, 170, 220))
        E(0.615, 0.20, 0.645, 0.235, (255, 220, 0))
        for i in range(8):
            a = i * math.pi / 4
            LN(0.63 + 0.02 * math.cos(a), 0.2175 + 0.02 * math.sin(a) * 0.6,
               0.63 + 0.035 * math.cos(a), 0.2175 + 0.035 * math.sin(a) * 0.6, (255, 220, 0), 1)
        # small car on road
        RR(0.30, 0.88, 0.48, 0.96, (200, 30, 40))
        R(0.34, 0.84, 0.44, 0.88, (200, 30, 40))
        E(0.33, 0.94, 0.37, 0.98, (30, 30, 30))
        E(0.42, 0.94, 0.46, 0.98, (30, 30, 30))
    elif kind == "abudhabi":
        # sunset bands
        R(0.0, 0.0, 1.0, 0.34, (255, 190, 120))
        R(0.0, 0.34, 1.0, 0.60, (255, 150, 90))
        R(0.0, 0.60, 1.0, 0.76, (220, 110, 90))
        sun_disc(0.50, 0.30, 0.08, (255, 230, 140))
        # 4 towers, varied shapes + lit windows
        R(0.04, 0.34, 0.18, 0.76, (40, 90, 140))
        P([(0.24, 0.76), (0.26, 0.22), (0.36, 0.22), (0.38, 0.76)], (60, 120, 170))
        R(0.44, 0.44, 0.58, 0.76, (30, 70, 110))
        P([(0.44, 0.44), (0.51, 0.32), (0.58, 0.44)], (30, 70, 110))
        R(0.64, 0.28, 0.78, 0.76, (90, 150, 190))
        E(0.64, 0.24, 0.78, 0.32, (90, 150, 190))
        for bx, bw_ in [(0.04, 0.14), (0.26, 0.10), (0.44, 0.14), (0.64, 0.14)]:
            for wy in (0.40, 0.48, 0.56, 0.64):
                R(bx + 0.02, wy, bx + 0.05, wy + 0.03, (255, 230, 150))
                R(bx + bw_ - 0.05, wy, bx + bw_ - 0.02, wy + 0.03, (255, 230, 150))
        # gold dollar coin + $8bn text, centre-bottom foreground
        E(0.80, 0.52, 0.94, 0.70, (255, 204, 0), outline=(180, 140, 0), width=2)
        f = font(SANS_B, max(8, int(h * 0.14)))
        d.text((X(0.845), Y(0.555)), "$", font=f, fill=(120, 80, 0))
        f2 = font(SANS_B, max(7, int(h * 0.11)))
        d.text((X(0.79), Y(0.70)), "$8bn", font=f2, fill=(255, 255, 255))
        # handshake: two sleeves + big clasped hands, bottom centre
        P([(0.14, 0.88), (0.32, 0.78), (0.36, 0.88), (0.18, 0.98)], (30, 60, 120))
        P([(0.66, 0.88), (0.48, 0.78), (0.44, 0.88), (0.62, 0.98)], (60, 60, 60))
        R(0.30, 0.78, 0.34, 0.88, (255, 255, 255))
        R(0.46, 0.78, 0.50, 0.88, (255, 255, 255))
        RR(0.32, 0.76, 0.48, 0.90, (232, 180, 140))
        LN(0.36, 0.77, 0.36, 0.89, (180, 130, 90), 1)
        LN(0.40, 0.77, 0.40, 0.89, (180, 130, 90), 1)
        LN(0.44, 0.77, 0.44, 0.89, (180, 130, 90), 1)
        # birds
        LN(0.84, 0.14, 0.87, 0.17, (60, 60, 60), 1)
        LN(0.87, 0.17, 0.90, 0.14, (60, 60, 60), 1)
        LN(0.90, 0.10, 0.93, 0.13, (60, 60, 60), 1)
        LN(0.93, 0.13, 0.96, 0.10, (60, 60, 60), 1)
    elif kind == "aden":
        sun_disc(0.12, 0.13, 0.055)
        cloud(0.70, 0.08, 0.07)
        cloud(0.30, 0.05, 0.05)
        # birds
        LN(0.55, 0.12, 0.58, 0.15, (60, 60, 60), 1)
        LN(0.58, 0.15, 0.61, 0.12, (60, 60, 60), 1)
        LN(0.64, 0.09, 0.67, 0.12, (60, 60, 60), 1)
        LN(0.67, 0.12, 0.70, 0.09, (60, 60, 60), 1)
        # sea + waves
        R(0.0, 0.62, 1.0, 1.0, (20, 110, 170))
        for wx in (0.05, 0.25, 0.45, 0.65, 0.85):
            d.arc([X(wx), Y(0.68), X(wx + 0.12), Y(0.78)], 180, 360, fill=(255, 255, 255), width=2)
            d.arc([X(wx), Y(0.86), X(wx + 0.12), Y(0.96)], 180, 360, fill=(200, 230, 250), width=2)
        # cargo ship: hull + 4 containers + bridge + funnel
        P([(0.06, 0.62), (0.94, 0.62), (0.88, 0.76), (0.10, 0.76)], (40, 40, 50))
        R(0.08, 0.64, 0.92, 0.67, (200, 30, 40))
        R(0.14, 0.44, 0.30, 0.62, (220, 60, 40))
        R(0.32, 0.44, 0.48, 0.62, (0, 120, 180))
        R(0.50, 0.50, 0.64, 0.62, (255, 200, 0))
        R(0.50, 0.38, 0.64, 0.50, (40, 160, 80))
        R(0.66, 0.50, 0.80, 0.62, (255, 255, 255), outline=(150, 150, 150))
        for wy in (0.52, 0.57):
            R(0.68, wy, 0.72, wy + 0.03, (0, 120, 180))
            R(0.74, wy, 0.78, wy + 0.03, (0, 120, 180))
        R(0.82, 0.40, 0.88, 0.62, (255, 255, 255), outline=(150, 150, 150))
        R(0.83, 0.44, 0.87, 0.48, (0, 120, 180))
        R(0.83, 0.50, 0.87, 0.54, (0, 120, 180))
        R(0.16, 0.36, 0.22, 0.44, (240, 240, 240))
        R(0.16, 0.36, 0.22, 0.39, (200, 30, 40))
        E(0.17, 0.30, 0.21, 0.34, (150, 150, 150))
        E(0.185, 0.26, 0.225, 0.30, (170, 170, 170))
        # small boat alongside + figure
        P([(0.30, 0.82), (0.46, 0.82), (0.42, 0.88), (0.34, 0.88)], (150, 90, 40))
        person(0.38, 0.82, (30, 30, 30), s=0.7)
        # lighthouse beacon far left on rock
        R(0.02, 0.50, 0.06, 0.62, (240, 240, 240))
        E(0.015, 0.47, 0.065, 0.51, (255, 220, 0))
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
