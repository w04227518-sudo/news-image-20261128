#!/usr/bin/env python3
"""news-image-20261128 v2 — draws one 1024x1024 newspaper front page.

Fresh code written for this entry. Draws with PIL only; no network, no
timestamps, no randomness, so repeated runs are byte-identical.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 10                      # outer margin
CW = W - 2 * M              # content width = 1004

PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (27, 42, 74)
RED = (176, 30, 36)
GREY = (90, 90, 90)
LGREY = (210, 205, 190)
GREEN = (46, 125, 50)
AMBER = (176, 124, 0)
CREAM = (255, 251, 240)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF = FD + "DejaVuSerif.ttf"
SERIFB = FD + "DejaVuSerif-Bold.ttf"
SANS = FD + "DejaVuSans.ttf"
SANSB = FD + "DejaVuSans-Bold.ttf"

_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def wrap(text, font, max_w, draw):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, font, fill, max_w, lh, max_lines=None):
    """Draw wrapped text; returns (lines_used, height)."""
    lines = wrap(text, font, max_w, d)
    if max_lines:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return len(lines), len(lines) * lh


def vgrad(d, box, c1, c2, steps=24):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(c1[j] + (c2[j] - c1[j]) * t) for j in range(3))
        yy0 = y0 + i * h // steps
        yy1 = y0 + (i + 1) * h // steps
        d.rectangle([x0, yy0, x1, yy1], fill=c)


def pill(d, x, y, text, font, fg, bg, pad=5, h=16):
    w = int(d.textlength(text, font=font)) + 2 * pad
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + pad, y + (h - font.size) // 2 - 1), text, font=font, fill=fg)
    return w


BADGE_FILL = {"OFFICIAL": NAVY, "CONFIRMED": GREEN, "REPORTED": AMBER,
              "CLAIM": RED}


def badge(d, x, y, text, font=None):
    font = font or F(SANSB, 9)
    return pill(d, x, y, text, font, (255, 255, 255),
                BADGE_FILL[text], pad=5, h=14)


def num_circle(d, cx, cy, n, r=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=1)
    f = F(SANSB, 11 if r >= 9 else 9)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, cy - f.size / 2 - 1), t, font=f, fill=(255, 255, 255))


def chip(d, box, text, font=None):
    """Dark data chip at the top-right of a scene box."""
    font = font or F(SANSB, 10)
    x0, y0, x1, y1 = box
    tw = d.textlength(text, font=font)
    w, h = int(tw) + 12, 16
    x = x1 - w - 4
    y = y0 + 4
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=(20, 20, 20))
    d.text((x + 6, y + 2), text, font=font, fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
def _buildings(d, box, n, color, win=(255, 220, 120), seed=7):
    """Row of simple buildings with lit windows (deterministic)."""
    x0, y0, x1, y1 = box
    w = (x1 - x0) / n
    for i in range(n):
        bh = (y1 - y0) * (0.45 + 0.13 * ((i * seed + 3) % 4))
        bx0 = x0 + i * w + 1
        bx1 = x0 + (i + 1) * w - 1
        by0 = y1 - bh
        d.rectangle([bx0, by0, bx1, y1], fill=color)
        for wy in range(int(by0) + 5, int(y1) - 4, 9):
            for wx in range(int(bx0) + 3, int(bx1) - 3, 7):
                if (wx + wy) % 11 < 4:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=win)


def scene(img, box, kind):
    # Render onto a temp image and paste: clips any shape that would spill
    # outside the scene box into neighbouring cards (e.g. the Tiangong
    # earth arc, which extends below and beside its box).
    bx0, by0, bx1, by1 = box
    w, h = bx1 - bx0, by1 - by0
    tmp = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(tmp)
    x0, y0, x1, y1 = 0, 0, w, h
    box = (0, 0, w, h)
    if kind == "taipei":
        vgrad(d, box, (168, 205, 235), (232, 240, 244))
        d.polygon([(x0, y1), (x0 + w * 0.30, y0 + h * 0.45),
                   (x0 + w * 0.55, y1)], fill=(150, 168, 140))
        d.polygon([(x0 + w * 0.55, y1), (x0 + w * 0.85, y0 + h * 0.55),
                   (x1, y1)], fill=(165, 180, 150))
        # Taipei 101: stacked narrowing tiers
        cx = x0 + w * 0.62
        tw = w * 0.16
        y = y1
        for i, f in enumerate([1.0, 0.86, 0.72, 0.58, 0.44, 0.30]):
            hh = h * 0.13
            d.rectangle([cx - tw * f / 2, y - hh, cx + tw * f / 2, y],
                        fill=(52, 84, 120) if i % 2 == 0 else (66, 100, 138))
            y -= hh
        d.rectangle([cx - 2, y - h * 0.08, cx + 2, y], fill=(52, 84, 120))
        _buildings(d, (x0, y0 + h * 0.55, x1, y1), 6, (90, 105, 125))
        d.ellipse([x0 + w * 0.12, y0 + h * 0.10, x0 + w * 0.22, y0 + h * 0.28],
                  fill=(255, 214, 90))
    elif kind == "kunar":
        vgrad(d, box, (238, 222, 190), (226, 205, 165))
        d.polygon([(x0, y1), (x0 + w * 0.35, y0 + h * 0.40),
                   (x0 + w * 0.65, y1)], fill=(170, 150, 115))
        d.polygon([(x0 + w * 0.60, y1), (x0 + w * 0.90, y0 + h * 0.50),
                   (x1, y1)], fill=(182, 162, 125))
        # school building
        sx, sy = x0 + w * 0.10, y0 + h * 0.48
        d.rectangle([sx, sy, sx + w * 0.52, y1 - h * 0.06], fill=(250, 244, 228))
        d.rectangle([sx - 4, sy - h * 0.05, sx + w * 0.52 + 4, sy],
                    fill=(150, 60, 50))
        for i in range(4):
            d.rectangle([sx + 8 + i * w * 0.12, sy + 10,
                         sx + 18 + i * w * 0.12, sy + 26], fill=(90, 120, 150))
        d.rectangle([sx + w * 0.24, sy + h * 0.22, sx + w * 0.32, y1 - h * 0.06],
                    fill=(110, 70, 50))
        # ambulance
        ax, ay = x0 + w * 0.68, y0 + h * 0.62
        d.rectangle([ax, ay, ax + w * 0.26, ay + h * 0.22], fill=(255, 255, 255))
        d.rectangle([ax + w * 0.11, ay - 3, ax + w * 0.15, ay + h * 0.22],
                    fill=(200, 30, 30))
        d.rectangle([ax + w * 0.06, ay + h * 0.07, ax + w * 0.20, ay + h * 0.11],
                    fill=(200, 30, 30))
        d.ellipse([ax + 3, ay + h * 0.22, ax + 11, ay + h * 0.30],
                  fill=(30, 30, 30))
        d.ellipse([ax + w * 0.26 - 11, ay + h * 0.22, ax + w * 0.26 - 3,
                   ay + h * 0.30], fill=(30, 30, 30))
        # dust cloud
        for cx, cy, r in [(0.55, 0.42, 12), (0.62, 0.36, 15), (0.70, 0.42, 11)]:
            d.ellipse([x0 + w * cx - r, y0 + h * cy - r * 0.7,
                       x0 + w * cx + r, y0 + h * cy + r * 0.7],
                      fill=(214, 196, 160))
    elif kind == "russia":
        vgrad(d, box, (16, 24, 48), (40, 58, 96))
        for sx, sy in [(0.12, 0.18), (0.30, 0.10), (0.55, 0.22), (0.78, 0.12),
                       (0.92, 0.25), (0.45, 0.30), (0.65, 0.08)]:
            d.ellipse([x0 + w * sx - 1, y0 + h * sy - 1, x0 + w * sx + 1,
                       y0 + h * sy + 1], fill=(255, 255, 255))
        _buildings(d, (x0, y0 + h * 0.45, x1, y1), 7, (10, 14, 30))
        # drones with trails
        for dx, dy in [(0.20, 0.30), (0.45, 0.22), (0.68, 0.32), (0.85, 0.20)]:
            px, py = x0 + w * dx, y0 + h * dy
            d.line([px - 14, py + 8, px, py], fill=(255, 220, 120), width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 240, 160))
        # explosion burst top right
        ex, ey = x0 + w * 0.86, y0 + h * 0.30
        for ang in range(0, 360, 30):
            import math
            r1 = 12
            x2 = ex + r1 * math.cos(math.radians(ang))
            y2 = ey + r1 * math.sin(math.radians(ang))
            d.line([ex, ey, x2, y2], fill=(255, 170, 40), width=2)
        d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=(255, 200, 60))
    elif kind == "victoria":
        vgrad(d, box, (190, 220, 235), (240, 244, 238))
        # parliament: base + columns + dome
        bx, by = x0 + w * 0.12, y0 + h * 0.42
        d.rectangle([bx, by, bx + w * 0.76, y1 - h * 0.10],
                    fill=(238, 230, 210))
        for i in range(6):
            cx = bx + 12 + i * (w * 0.76 - 24) / 5
            d.rectangle([cx - 3, by + 6, cx + 3, y1 - h * 0.10],
                        fill=(255, 255, 255))
        d.rectangle([bx - 4, by - 6, bx + w * 0.76 + 4, by], fill=(200, 190, 165))
        d.pieslice([bx + w * 0.30, by - h * 0.34, bx + w * 0.46, by + 4],
                   180, 360, fill=(120, 140, 120))
        d.rectangle([x0, y1 - h * 0.10, x1, y1], fill=(110, 160, 100))
        # ballot box
        qx, qy = x0 + w * 0.80, y0 + h * 0.62
        d.rectangle([qx, qy, qx + w * 0.12, qy + h * 0.22], fill=(176, 30, 36))
        d.rectangle([qx - 2, qy - 4, qx + w * 0.12 + 2, qy], fill=(140, 20, 26))
        d.line([qx + 3, qy + h * 0.12, qx + w * 0.05, qy + h * 0.18,
                qx + w * 0.10, qy + h * 0.04], fill=(255, 255, 255), width=2)
    elif kind == "macys":
        vgrad(d, box, (140, 190, 230), (210, 230, 245))
        _buildings(d, (x0, y0 + h * 0.50, x1, y1), 6, (70, 85, 110))
        # balloon: round red balloon with face
        bx, by = x0 + w * 0.38, y0 + h * 0.10
        d.ellipse([bx, by, bx + w * 0.30, by + h * 0.42], fill=(214, 48, 48))
        d.ellipse([bx + w * 0.07, by + h * 0.10, bx + w * 0.11, by + h * 0.18],
                  fill=(30, 30, 30))
        d.ellipse([bx + w * 0.19, by + h * 0.10, bx + w * 0.23, by + h * 0.18],
                  fill=(30, 30, 30))
        d.arc([bx + w * 0.08, by + h * 0.16, bx + w * 0.22, by + h * 0.32],
              20, 160, fill=(30, 30, 30), width=2)
        d.line([bx + w * 0.15, by + h * 0.42, bx + w * 0.10, y0 + h * 0.62],
               fill=(90, 90, 90), width=1)
        d.line([bx + w * 0.15, by + h * 0.42, bx + w * 0.22, y0 + h * 0.62],
               fill=(90, 90, 90), width=1)
        # confetti
        for cx, cy, c in [(0.10, 0.30, RED), (0.85, 0.18, (255, 200, 60)),
                          (0.72, 0.45, (60, 140, 90)), (0.25, 0.55, (60, 90, 180)),
                          (0.92, 0.55, RED)]:
            d.rectangle([x0 + w * cx, y0 + h * cy, x0 + w * cx + 4,
                         y0 + h * cy + 3], fill=c)
    elif kind == "myanmar":
        vgrad(d, box, (240, 200, 150), (250, 230, 200))
        d.polygon([(x0, y1), (x0 + w * 0.30, y0 + h * 0.45),
                   (x0 + w * 0.60, y1)], fill=(140, 160, 110))
        # wedding venue: long low building with pitched roof
        vx, vy = x0 + w * 0.14, y0 + h * 0.52
        d.polygon([(vx - 6, vy), (vx + w * 0.30, vy - h * 0.14),
                   (vx + w * 0.60 + 6, vy)], fill=(150, 70, 55))
        d.rectangle([vx, vy, vx + w * 0.60, y1 - h * 0.08],
                    fill=(245, 235, 215))
        for i in range(5):
            d.rectangle([vx + 6 + i * w * 0.11, vy + 8,
                         vx + 14 + i * w * 0.11, vy + 22], fill=(120, 90, 60))
        # smoke plume
        for cx, cy, r in [(0.70, 0.30, 10), (0.74, 0.20, 13), (0.78, 0.12, 10)]:
            d.ellipse([x0 + w * cx - r, y0 + h * cy - r,
                       x0 + w * cx + r, y0 + h * cy + r], fill=(120, 120, 120))
        d.rectangle([x0, y1 - h * 0.08, x1, y1], fill=(120, 140, 95))
    elif kind == "eisenkot":
        vgrad(d, box, (200, 220, 235), (242, 240, 228))
        bx, by = x0 + w * 0.10, y0 + h * 0.44
        d.rectangle([bx, by, bx + w * 0.80, y1 - h * 0.10],
                    fill=(240, 234, 214))
        for i in range(7):
            cx = bx + 10 + i * (w * 0.80 - 20) / 6
            d.rectangle([cx - 3, by + 6, cx + 3, y1 - h * 0.10],
                        fill=(255, 255, 255))
        d.rectangle([bx - 4, by - 6, bx + w * 0.80 + 4, by], fill=(190, 180, 155))
        d.pieslice([bx + w * 0.32, by - h * 0.30, bx + w * 0.48, by + 4],
                   180, 360, fill=(150, 160, 140))
        # two flags
        for fx, c in [(0.06, (0, 60, 160)), (0.90, (0, 60, 160))]:
            px = x0 + w * fx
            d.line([px, y0 + h * 0.30, px, y0 + h * 0.62], fill=(60, 60, 60),
                   width=2)
            d.polygon([(px, y0 + h * 0.30), (px + 12, y0 + h * 0.34),
                       (px, y0 + h * 0.40)], fill=(255, 255, 255))
            d.polygon([(px, y0 + h * 0.30), (px + 12, y0 + h * 0.34),
                       (px, y0 + h * 0.40)], outline=c)
        d.rectangle([x0, y1 - h * 0.10, x1, y1], fill=(130, 160, 110))
    elif kind == "falklands":
        vgrad(d, box, (120, 180, 220), (200, 225, 240))
        d.ellipse([x0 + w * 0.78, y0 + h * 0.08, x0 + w * 0.90, y0 + h * 0.28],
                  fill=(255, 214, 90))
        # sea
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=(40, 110, 170))
        for wy in [0.62, 0.74, 0.86]:
            for wx in [0.05, 0.30, 0.55, 0.80]:
                d.arc([x0 + w * wx, y0 + h * wy, x0 + w * wx + 22,
                       y0 + h * wy + 8], 180, 360, fill=(255, 255, 255), width=2)
        # oil platform
        px = x0 + w * 0.38
        d.line([px, y0 + h * 0.55, px - 8, y1 - 4], fill=(40, 40, 40), width=3)
        d.line([px + w * 0.22, y0 + h * 0.55, px + w * 0.22 + 8, y1 - 4],
               fill=(40, 40, 40), width=3)
        d.rectangle([px - 6, y0 + h * 0.38, px + w * 0.22 + 6, y0 + h * 0.55],
                    fill=(60, 60, 60))
        d.line([px + w * 0.10, y0 + h * 0.38, px + w * 0.16, y0 + h * 0.12],
               fill=(200, 60, 40), width=3)
        d.rectangle([px + w * 0.05, y0 + h * 0.30, px + w * 0.17, y0 + h * 0.38],
                    fill=(230, 220, 200))
    elif kind == "libertadores":
        vgrad(d, box, (30, 60, 110), (70, 110, 170))
        # floodlights
        for fx in [0.08, 0.92]:
            px = x0 + w * fx
            d.line([px, y0 + h * 0.10, px, y0 + h * 0.42], fill=(200, 200, 200),
                   width=2)
            d.ellipse([px - 7, y0 + h * 0.04, px + 7, y0 + h * 0.12],
                      fill=(255, 240, 180))
        # stands
        d.rectangle([x0, y0 + h * 0.42, x1, y0 + h * 0.62], fill=(40, 50, 70))
        for i in range(24):
            cx = x0 + 6 + i * (w - 12) / 24
            cy = y0 + h * 0.48 + ((i * 7) % 3) * 5
            d.ellipse([cx, cy, cx + 3, cy + 3],
                      fill=[(255, 255, 255), (255, 200, 60), (220, 60, 60)][i % 3])
        # pitch
        d.rectangle([x0, y0 + h * 0.62, x1, y1], fill=(50, 140, 70))
        for i in range(1, 5):
            d.rectangle([x0 + i * w / 5, y0 + h * 0.62,
                         x0 + (i + 0.5) * w / 5, y1], fill=(44, 128, 62))
        d.ellipse([x0 + w * 0.47, y0 + h * 0.72, x0 + w * 0.53, y0 + h * 0.82],
                  fill=(255, 255, 255))
        # goal
        gx, gy = x0 + w * 0.68, y0 + h * 0.66
        d.rectangle([gx, gy, gx + w * 0.20, gy + 2], fill=(255, 255, 255))
        d.rectangle([gx, gy, gx + 2, gy + h * 0.16], fill=(255, 255, 255))
        d.rectangle([gx + w * 0.20, gy, gx + w * 0.20 + 2, gy + h * 0.16],
                    fill=(255, 255, 255))
    elif kind == "tiangong":
        d.rectangle(box, fill=(8, 12, 28))
        for sx, sy in [(0.08, 0.15), (0.25, 0.30), (0.40, 0.10), (0.60, 0.25),
                       (0.85, 0.12), (0.93, 0.35), (0.15, 0.45), (0.70, 0.42)]:
            d.ellipse([x0 + w * sx - 1, y0 + h * sy - 1, x0 + w * sx + 1,
                       y0 + h * sy + 1], fill=(255, 255, 255))
        # earth arc at bottom
        d.ellipse([x0 - w * 0.2, y1 - h * 0.12, x1 + w * 0.2, y1 + h * 0.75],
                  fill=(50, 110, 190))
        d.ellipse([x0 + w * 0.15, y1 - h * 0.05, x0 + w * 0.35, y1 + h * 0.18],
                  fill=(70, 150, 90))
        # station: central module + two side modules + panels
        cx, cy = x0 + w * 0.50, y0 + h * 0.42
        d.rectangle([cx - w * 0.20, cy - 5, cx - w * 0.06, cy + 5],
                    fill=(30, 90, 160))
        d.rectangle([cx + w * 0.06, cy - 5, cx + w * 0.20, cy + 5],
                    fill=(30, 90, 160))
        d.rounded_rectangle([cx - w * 0.06, cy - 8, cx + w * 0.06, cy + 8],
                            radius=6, fill=(200, 205, 210))
        d.rectangle([cx - w * 0.02, cy - 16, cx + w * 0.02, cy - 8],
                    fill=(180, 185, 190))
        d.ellipse([cx - 3, cy - 20, cx + 3, cy - 14], fill=(220, 225, 230))
    elif kind == "kamchatka":
        vgrad(d, box, (150, 170, 190), (210, 220, 225))
        # volcano
        vx = x0 + w * 0.30
        d.polygon([(vx - w * 0.28, y1), (vx, y0 + h * 0.22),
                   (vx + w * 0.28, y1)], fill=(110, 90, 75))
        d.polygon([(vx - w * 0.08, y0 + h * 0.38), (vx, y0 + h * 0.22),
                   (vx + w * 0.08, y0 + h * 0.38)], fill=(255, 255, 255))
        for cx, cy, r in [(0.30, 0.16, 9), (0.34, 0.08, 12), (0.28, 0.06, 8)]:
            d.ellipse([x0 + w * cx - r, y0 + h * cy - r * 0.7,
                       x0 + w * cx + r, y0 + h * cy + r * 0.7],
                      fill=(190, 190, 190))
        # seismograph line
        pts = []
        for i in range(21):
            px = x0 + w * 0.62 + i * (w * 0.36 / 20)
            py = y0 + h * 0.78 + (10 if i % 4 == 2 else (-10 if i % 4 == 0 else 0))
            pts.append((px, py))
        d.line(pts, fill=RED, width=2)
        d.rectangle([x0 + w * 0.58, y0 + h * 0.62, x1 - 4, y1 - 4],
                    outline=(60, 60, 60), width=1)
    elif kind == "la":
        vgrad(d, box, (250, 190, 130), (250, 220, 180))
        d.ellipse([x0 + w * 0.72, y0 + h * 0.08, x0 + w * 0.86, y0 + h * 0.32],
                  fill=(255, 200, 90))
        _buildings(d, (x0, y0 + h * 0.42, x1, y0 + h * 0.66), 6, (90, 80, 95))
        # beach + waves
        d.rectangle([x0, y0 + h * 0.66, x1, y1], fill=(238, 214, 160))
        d.rectangle([x0, y0 + h * 0.78, x1, y1], fill=(60, 130, 180))
        for wy in [0.82, 0.90]:
            for wx in [0.05, 0.35, 0.65, 0.90]:
                d.arc([x0 + w * wx, y0 + h * wy, x0 + w * wx + 18,
                       y0 + h * wy + 6], 180, 360, fill=(255, 255, 255), width=2)
        # palm trees
        for px in [0.14, 0.86]:
            tx = x0 + w * px
            ty = y0 + h * 0.66
            d.line([tx, ty, tx + 3, ty - h * 0.22], fill=(120, 85, 50), width=3)
            for ang in [-50, -20, 10, 40]:
                import math
                ex = tx + 3 + 12 * math.cos(math.radians(ang - 90))
                ey = ty - h * 0.22 + 10 * math.sin(math.radians(ang - 90))
                d.line([tx + 3, ty - h * 0.22, ex, ey], fill=(50, 130, 70),
                       width=2)
    elif kind == "crete":
        vgrad(d, box, (130, 185, 225), (200, 225, 240))
        d.ellipse([x0 + w * 0.80, y0 + h * 0.08, x0 + w * 0.92, y0 + h * 0.28],
                  fill=(255, 214, 90))
        # coast top right
        d.polygon([(x0 + w * 0.62, y0), (x1, y0), (x1, y0 + h * 0.30),
                   (x0 + w * 0.72, y0 + h * 0.30)], fill=(210, 190, 140))
        # sea
        d.rectangle([x0, y0 + h * 0.30, x1, y1], fill=(45, 115, 175))
        for wy in [0.42, 0.58, 0.74, 0.88]:
            for wx in [0.05, 0.30, 0.55, 0.80]:
                d.arc([x0 + w * wx, y0 + h * wy, x0 + w * wx + 20,
                       y0 + h * wy + 7], 180, 360, fill=(255, 255, 255), width=2)
        # boat with people
        bx, by = x0 + w * 0.30, y0 + h * 0.52
        d.polygon([(bx, by), (bx + w * 0.30, by), (bx + w * 0.24, by + h * 0.14),
                   (bx + w * 0.06, by + h * 0.14)], fill=(30, 30, 40))
        for i in range(5):
            px = bx + 6 + i * (w * 0.30 - 12) / 4
            d.ellipse([px - 3, by - 8, px + 3, by - 2],
                      fill=[(255, 220, 180), (220, 230, 240), (240, 200, 160),
                            (200, 210, 220), (255, 210, 170)][i])
    else:
        d.rectangle(box, fill=(200, 200, 200))
    img.paste(tmp, (bx0, by0))


# ---------------------------------------------------------------- data
TOP3 = [
    dict(n=1, kind="taipei", tag="TAIPEI · ELECTION", badge="CONFIRMED",
         chip="53.7% IN TAIPEI",
         head="KMT holds Taipei as Taiwan votes",
         body=("Chiang is re-elected Taipei mayor with 53.7%. KMT takes 11 "
               "of 22 seats; DPP doubles to 10. Nuclear vote passes."),
         why=("KMT keeps the capital; the DPP nearly doubles its haul — "
              "a readout before 2028."),
         src="Focus Taiwan · CNA · AP — 08:00 UTC polls close"),
    dict(n=2, kind="kunar", tag="KUNAR · DISASTER", badge="CONFIRMED",
         chip="10 DEAD · 110 HURT",
         head="Blast beside Afghan school kills 10",
         body=("A depot blast beside a school in Asadabad kills 10 and hurts "
               "110, the Interior Ministry says."),
         why=("Officials blame depot negligence. UNICEF: schools must be "
              "safe."),
         src="AP · DW · Interior Ministry — 05:30 UTC"),
    dict(n=3, kind="russia", tag="KYIV · WAR", badge="CLAIM",
         chip="1,246 DOWNED",
         head="Russia says it downed 1,246 drones",
         body=("Moscow claims a near-record night: 1,246 drones downed, "
               "400+ aimed at the capital. Nine killed in Ukraine."),
         why="Among the war's highest nightly drone counts, Moscow says.",
         src="Reuters · AP — overnight"),
]

SMALL = [
    dict(n=4, kind="victoria", tag="MELBOURNE · ELECTION", badge="CONFIRMED",
         chip="12 YEARS",
         head="Labor loses Victoria after 12 years",
         body=("Coalition wins; Wilson to be premier. Carroll concedes, "
               "loses own seat."),
         src="ABC · Politico"),
    dict(n=5, kind="macys", tag="NEW YORK · CULTURE", badge="CONFIRMED",
         chip="100TH PARADE",
         head="Macy's 100th parade marches, 2 days late",
         body=("Storm forced the first postponement in 100 years. Parade "
               "steps off Saturday."),
         src="AP"),
    dict(n=6, kind="myanmar", tag="MOE BYE · WAR", badge="REPORTED",
         chip="30+ DEAD",
         head="Myanmar strikes hit wedding, school",
         body=("Air strikes hit a wedding and a school, killing 30+; "
               "5 children among the dead."),
         src="AFP · BBC"),
    dict(n=7, kind="eisenkot", tag="JERUSALEM · POLITICS", badge="CONFIRMED",
         chip="UNITY OFFER",
         head="Netanyahu offers rival first turn as PM",
         body=("Eisenkot offered first turn as PM; he offers talks, "
               "has not accepted."),
         src="Times of Israel · Haaretz"),
    dict(n=8, kind="falklands", tag="FALKLANDS · LAW", badge="OFFICIAL",
         chip="18–3",
         head="Tribunal rejects Argentina bid on Falklands oil",
         body=("ITLOS votes 18-3 not to halt UK drilling. The Sea Lion "
               "project goes ahead."),
         src="AP · Reuters"),
    dict(n=9, kind="libertadores", tag="MONTEVIDEO · SPORT", badge="OFFICIAL",
         chip="1–0 · 52'",
         head="Palmeiras win the Copa Libertadores",
         body=("Sosa's header, minute 52, beats Estudiantes 1-0. "
               "A fourth title."),
         src="CONMEBOL"),
    dict(n=10, kind="tiangong", tag="ORBIT · SPACE", badge="OFFICIAL",
         chip="CREW HANDOVER",
         head="Tiangong crews hand over in orbit",
         body=("Shenzhou crews hand over; Pakistan's Zeeshan Ali "
               "heads home."),
         src="Xinhua · CMSA"),
    dict(n=11, kind="kamchatka", tag="KAMCHATKA · DISASTER",
         badge="CONFIRMED", chip="M6.7",
         head="M6.7 quake hits Kamchatka",
         body=("A deep M6.7 quake strikes Kamchatka. No damage reported."),
         src="USGS · ANI"),
    dict(n=12, kind="la", tag="LOS ANGELES · DISASTER", badge="CONFIRMED",
         chip="M5.0",
         head="M5.0 quake shakes Los Angeles",
         body=("Strongest there in 12 years, off Manhattan Beach. "
               "No injuries."),
         src="USGS · AP"),
    dict(n=13, kind="crete", tag="CRETE · MIGRATION", badge="CONFIRMED",
         chip="~1,100 IN 2 DAYS",
         head="About 1,100 migrants reach Crete in two days",
         body=("Boats from North Africa land on Crete and Gavdos. "
               "Two bodies recovered."),
         src="AP · Al Jazeera"),
]

ALSO = [
    (14, "Funerals for two MSF guards killed in Gaza", "AP", "C"),
    (15, "400,000 still without power after US storm", "Anadolu", "C"),
    (16, "S. Africa buries Mlambo-Ngcuka, 1st woman deputy president",
     "SAnews", "C"),
    (17, "Russia and Ukraine hit energy sites; 10 killed", "Al Jazeera", "C"),
    (18, "Saudi intercepts Houthi missile aimed at Riyadh", "AP", "C"),
    (19, "Türkiye, Pakistan, Saudi agree joint command HQ", "Anadolu", "R"),
    (20, "India opposition unites against delimitation bill",
     "Indian Express", "C"),
    (21, "Brentford thrash Man Utd 4-0; Leeds 3-0 Coventry", "ESPN", "C"),
    (22, "Marc Márquez retires, 8-time MotoGP champion", "Anadolu", "C"),
    (23, "Steelers beat Broncos 27-5", "ESPN", "C"),
    (24, "Russia extends jet-fuel export ban to Mar 2027", "Anadolu", "R"),
    (25, "Germany, Austria push EU ownership of TikTok", "Anadolu", "R"),
    (26, "UEFA probes Besiktas / Marseille fan violence", "Anadolu", "R"),
    (27, "Hamburg hold Bayern 0-0; Kimmich sent off", "ESPN", "C"),
    (28, "Amnesty: Gaza war's toll on women and girls", "Anadolu", "R"),
    (29, "Football returns to Gaza's Khan Younis", "MEM", "R"),
    (30, "China court: ex-Guangxi chief gets death term, reprieved",
     "Anadolu", "R"),
    (31, "India reach hockey final, 6-2 over Malaysia", "Indian Express", "C"),
    (32, "Russell takes Qatar GP pole; Antonelli 2nd", "F1", "O"),
    (33, "DRC holds 15 French ex-soldiers over 'Kabila plot'",
     "Africa Intel.", "R"),
    (34, "Sudan army retakes Maqanza; 14,000 flee", "Anadolu", "R"),
    (35, "Namibia plans $2.9bn railways to Walvis Bay", "Anadolu", "R"),
    (36, "Costa Rica bars UN rapporteur Albanese", "Anadolu", "R"),
    (37, "Paraguay ex-minister surrenders in bank probe", "Al Jazeera", "C"),
    (38, "El Niño floods kill 34 in Ecuador", "PBS/AP", "C"),
    (39, "Amazon workers strike in 20+ countries", "Anadolu", "R"),
    (40, "AI labs sit on 'bombshell' findings, experts warn", "Guardian", "R"),
    (41, "Black Friday online spend hits record $13.1bn", "Reuters", "C"),
]

TIMELINE = [
    ("05:30", "Kunar blast"),
    ("08:00", "Taiwan polls close"),
    ("09:30", "Victoria concession"),
    ("≈13:15", "Kamchatka quake"),
    ("13:30", "Macy's parade"),
    ("17:30", "LA quake"),
]

NUMBERS = [
    ("53.7%", "Chiang, Taipei"),
    ("110", "hurt, Kunar blast"),
    ("1,246", "drones claimed downed"),
    ("12 yrs", "of Labor rule ends"),
    ("18–3", "tribunal vote, Falklands"),
    ("$13.1bn", "Black Friday record"),
    ("M6.7", "Kamchatka quake"),
]

REGIONS = [
    ("N AMERICA", 3, (60, 90, 160)), ("EUROPE", 6, (40, 110, 170)),
    ("MID EAST", 6, (150, 60, 50)), ("ASIA-PAC", 2, (70, 130, 70)),
    ("E ASIA", 1, (150, 60, 50)), ("S ASIA", 2, (200, 140, 30)),
    ("SE ASIA", 1, (160, 110, 30)), ("AFRICA", 4, (140, 80, 160)),
    ("LATIN AM", 5, (220, 120, 20)), ("OCEANIA", 1, (40, 130, 140)),
    ("SPORT", 6, (90, 90, 90)), ("BUSINESS", 2, (110, 110, 110)),
    ("TECH", 1, (40, 140, 140)), ("SPACE", 1, (60, 60, 120)),
]

MAP_ROWS = [
    "",
    "",
    "   .........               ..            ............",
    "  ...........             ....          ..............",
    "  ............            .....         ...............",
    "   ...........            ....          ..............",
    "    .........             ...           ............",
    "    ........              ....          ..........",
    "     ......               ......         .........",
    "      .....               .....          ........",
    "       .....              ....           .......",
    "         .....            ...",
    "          .....           ...",
    "          .....           ..",
    "           ....           ..",
    "           ...                      .....",
    "            ...                     ......",
    "            ..                      ....",
    "                                      ...",
    "             ..",
    "",
    "",
    "",
    "",
]

MAP_PINS = [
    (1, 42, 8, "Taipei"), (2, 35, 7, "Kunar"), (3, 29, 4, "Moscow"),
    (4, 44, 17, "Melbourne"), (5, 9, 6, "New York"), (6, 38, 9, "Moe Bye"),
    (7, 28, 7, "Jerusalem"), (8, 13, 19, "Falklands"),
    (9, 13, 16, "Montevideo"), (10, 46, 2, "Orbit"),
    (11, 45, 4, "Kamchatka"), (12, 4, 7, "Los Angeles"),
    (13, 27, 7, "Crete"),
]


def draw_top3(img, d, x, y, w, h, card):
    d.rectangle([x, y, x + w, y + h], fill=CREAM, outline=INK, width=1)
    sx0, sy0, sx1, sy1 = x + 1, y + 1, x + w - 1, y + 101
    scene(img, (sx0, sy0, sx1, sy1), card["kind"])
    num_circle(d, sx0 + 12, sy0 + 12, card["n"], r=10)
    chip(d, (sx0, sy0, sx1, sy1), card["chip"])
    ty = sy1 + 5
    d.text((x + 7, ty), card["tag"], font=F(SANSB, 10), fill=RED)
    bf = F(SANSB, 9)
    bw = int(d.textlength(card["badge"], font=bf)) + 10
    pill(d, x + w - 7 - bw, ty, card["badge"], bf, (255, 255, 255),
         BADGE_FILL[card["badge"]], pad=5, h=14)
    cy = ty + 18
    _, hh = text_block(d, x + 7, cy, card["head"], F(SANSB, 15), INK,
                       w - 14, 18, max_lines=2)
    by = cy + hh + 3
    _, bh = text_block(d, x + 7, by, card["body"], F(SANS, 10), INK,
                       w - 14, 13, max_lines=2)
    wy = by + bh + 4
    d.text((x + 7, wy), "WHY IT MATTERS ", font=F(SANSB, 9), fill=RED)
    wl = d.textlength("WHY IT MATTERS ", font=F(SANSB, 9))
    text_block(d, x + 7 + wl, wy, card["why"], F(SANS, 9), INK,
               w - 14 - wl, 12, max_lines=2)
    d.text((x + 7, y + h - 16), "Sources: " + card["src"],
           font=F(SANS, 8), fill=GREY)


def draw_small(img, d, x, y, w, h, card):
    d.rectangle([x, y, x + w, y + h], fill=CREAM, outline=INK, width=1)
    sx0, sy0, sx1, sy1 = x + 1, y + 1, x + w - 1, y + 53
    scene(img, (sx0, sy0, sx1, sy1), card["kind"])
    num_circle(d, sx0 + 10, sy0 + 10, card["n"], r=8)
    chip(d, (sx0, sy0, sx1, sy1), card["chip"], font=F(SANSB, 8))
    ty = sy1 + 4
    d.text((x + 6, ty), card["tag"], font=F(SANSB, 8), fill=RED)
    bw = int(d.textlength(card["badge"], font=F(SANSB, 8))) + 10
    pill(d, x + w - 6 - bw, ty - 1, card["badge"], F(SANSB, 8),
         (255, 255, 255), BADGE_FILL[card["badge"]], pad=5, h=12)
    cy = ty + 14
    _, hh = text_block(d, x + 6, cy, card["head"], F(SANSB, 11), INK,
                       w - 12, 13, max_lines=2)
    by = cy + hh + 2
    text_block(d, x + 6, by, card["body"], F(SANS, 9), INK, w - 12, 11,
               max_lines=2)
    d.text((x + 6, y + h - 10), card["src"], font=F(SANS, 8), fill=GREY)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 235), outline=INK,
                width=1)
    # dotted continents
    cols = max(len(r) for r in MAP_ROWS)
    rows = len(MAP_ROWS)
    dx = w / cols
    dy = (h - 34) / rows
    dot_r = 1.6
    for ri, row in enumerate(MAP_ROWS):
        for ci, ch in enumerate(row):
            if ch == ".":
                cx = x + ci * dx + dx / 2
                cy = y + ri * dy + dy / 2
                d.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r],
                          fill=(120, 140, 110))
    # pins
    for n, col, row, _name in MAP_PINS:
        cx = x + col * dx + dx / 2
        cy = y + row * dy + dy / 2
        num_circle(d, cx, cy, n, r=7)


# ---------------------------------------------------------------- layout
def main():
    import os
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([M, 10, W - M, 34], fill=NAVY)
    d.text((16, 15), "THE WORLD IN ONE DAY", font=F(SANSB, 13),
           fill=(255, 255, 255))
    rt = "41 STORIES · 14 REGIONS · 13 DRAWN SCENES"
    d.text((W - M - 6 - d.textlength(rt, font=F(SANSB, 12)), 16), rt,
           font=F(SANSB, 12), fill=(255, 255, 255))

    # date headline
    hf = F(SERIFB, 54)
    ht = "Saturday 28 November 2026"
    d.text(((W - d.textlength(ht, font=hf)) / 2, 38), ht, font=hf, fill=INK)

    # red subhead
    sf = F(SERIFB, 17)
    st = ("Taiwan votes as KMT holds Taipei · Afghan school blast kills 10 · "
          "Russia claims 1,246 drones downed")
    d.text(((W - d.textlength(st, font=sf)) / 2, 96), st, font=sf, fill=RED)

    # region pills
    py = 118
    widths = []
    pf = F(SANSB, 10)
    for name, cnt, _c in REGIONS:
        widths.append(int(d.textlength(f"{name} {cnt}", font=pf)) + 14)
    gap = (CW - sum(widths)) / (len(REGIONS) - 1)
    px = M
    for (name, cnt, col), wdt in zip(REGIONS, widths):
        d.rounded_rectangle([px, py, px + wdt, py + 18], radius=9, fill=col)
        d.text((px + 7, py + 3), f"{name} {cnt}", font=pf,
               fill=(255, 255, 255))
        px += wdt + gap

    # UTC timeline (dots start right of the label so 05:30 never collides)
    ty = 138
    d.text((M, ty), "SATURDAY IN UTC", font=F(SANSB, 11), fill=RED)
    d.line([M, ty + 24, W - M, ty + 24], fill=NAVY, width=2)
    tx0 = M + 140
    seg = (W - M - tx0) / len(TIMELINE)
    for i, (tm, lbl) in enumerate(TIMELINE):
        cx = tx0 + seg * (i + 0.5)
        d.ellipse([cx - 4, ty + 20, cx + 4, ty + 28], fill=RED)
        tf = F(SANSB, 11)
        d.text((cx - d.textlength(tm, font=tf) / 2, ty + 2), tm, font=tf,
               fill=RED)
        lf = F(SANS, 9)
        d.text((cx - d.textlength(lbl, font=lf) / 2, ty + 29), lbl, font=lf,
               fill=INK)

    # numbers strip
    ny = 180
    d.text((M, ny), "THE DAY IN NUMBERS", font=F(SANSB, 11), fill=RED)
    d.line([M, ny + 15, W - M, ny + 15], fill=LGREY, width=1)
    nseg = CW / len(NUMBERS)
    for i, (num, lbl) in enumerate(NUMBERS):
        cx = M + nseg * (i + 0.5)
        nf = F(SERIFB, 23)
        d.text((cx - d.textlength(num, font=nf) / 2, ny + 18), num, font=nf,
               fill=INK)
        lf = F(SANS, 8)
        d.text((cx - d.textlength(lbl, font=lf) / 2, ny + 42), lbl, font=lf,
               fill=GREY)

    # top 3 large cards
    ty3 = 234
    cw3 = 326
    for i, card in enumerate(TOP3):
        draw_top3(img, d, M + i * (cw3 + 13), ty3, cw3, 238, card)

    # small cards: two rows of five
    sw = 193
    for row in range(2):
        for col in range(5):
            card = SMALL[row * 5 + col]
            draw_small(img, d, M + col * (sw + 9), 476 + row * 136, sw, 132, card)

    # ALSO header + map header
    d.text((M, 748), "ALSO ON SATURDAY 28 NOVEMBER — 28 MORE STORIES",
           font=F(SANSB, 12), fill=INK)
    d.text((690, 742), "WHERE IT HAPPENED — pins = pictured stories",
           font=F(SANSB, 10), fill=INK)

    # ALSO list: two columns of 14
    ay = 752
    row_h = 178 / 14
    for ci in range(2):
        col_x = M + ci * 338
        for ri in range(14):
            n, text, src, letter = ALSO[ci * 14 + ri]
            yy = ay + ri * row_h
            d.text((col_x, yy), f"{n}.", font=F(SANSB, 8), fill=RED)
            tx = col_x + 20
            # shrink font until the line fits the column
            fs = 8.5
            while fs > 7:
                fnt = F(SANS, int(fs * 2) // 2 if fs == 8.5 else int(fs))
                full = f"{text} ({src})"
                if d.textlength(full, font=fnt) <= 300:
                    break
                fs -= 0.5
            fnt = F(SANS, 8 if fs >= 8 else 7)
            d.text((tx, yy), f"{text} ({src})", font=fnt, fill=INK)
            # status letter circle at right edge of column
            ccx = col_x + 330
            ccy = yy + 5
            fill = {"C": GREEN, "R": AMBER, "O": NAVY}[letter]
            d.ellipse([ccx - 5, ccy - 5, ccx + 5, ccy + 5], fill=fill)
            lf = F(SANSB, 7)
            d.text((ccx - d.textlength(letter, font=lf) / 2, ccy - 4),
                   letter, font=lf, fill=(255, 255, 255))

    # map + legend
    draw_map(d, 690, 752, 324, 120)
    ly = 876
    leg = [(n, name) for n, _c, _r, name in MAP_PINS]
    for i, (n, name) in enumerate(leg):
        lx = 694 + (i % 3) * 108
        lyy = ly + (i // 3) * 9
        d.text((lx, lyy), f"{n} {name}", font=F(SANS, 7), fill=INK)

    # DATE CHECK
    dy = 936
    d.rectangle([M, dy, W - M, dy + 52], outline=RED, width=2)
    d.text((M + 8, dy + 4), "DATE CHECK — NOT ON THIS PAGE",
           font=F(SANSB, 11), fill=RED)
    ef = F(SANS, 9)
    d.text((M + 8, dy + 19),
           "27 Nov · US ship disabled off Iran · EU summit, no budget deal · "
           "NZ hung parliament · Zelenskyy BBC interview · MSF Gaza strike · "
           "Uganda Ebola trial",
           font=ef, fill=INK)
    d.text((M + 8, dy + 31),
           "27 Nov · US bank failure · Kenya cult verdict · Germany €556bn "
           "budget · Peru helicopter crash (26–27) · 26 Nov · Anita DeFrantz dies",
           font=ef, fill=INK)
    d.text((M + 8, dy + 43),
           "NOT YET: Spain votes Sun 29 Nov · Qatar GP race Sun 29 Nov · "
           "No markets open on a Saturday: no closing prices shown.",
           font=F(SANSB, 9), fill=RED)

    # footer
    ff = F(SANS, 8)
    fl1 = ("HOW SURE — OFFICIAL: an authority's word or count · CONFIRMED: "
           "2+ outlets · REPORTED: one named outlet · CLAIM: one side's "
           "word, unverified")
    d.text(((W - d.textlength(fl1, font=ff)) / 2, 994), fl1, font=ff, fill=INK)
    fl2 = ("Every story happened or was first reported on Saturday "
           "28 November 2026 (UTC). Scenes are drawn, not photographs.")
    d.text(((W - d.textlength(fl2, font=ff)) / 2, 1005), fl2, font=ff,
           fill=GREY)

    # outer borders
    d.rectangle([4, 4, W - 4, H - 4], outline=RED, width=2)
    d.rectangle([8, 8, W - 8, H - 8], outline=RED, width=1)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, "PNG", optimize=False)
    data = open(out, "rb").read()
    print(f"entry.png: {len(data)} bytes")
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
