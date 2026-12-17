#!/usr/bin/env python3
"""A friendly little kitchen robot proudly holding a crooked sourdough.

Pure standard library. Draws into an RGB pixel buffer with simple shape
fills (rects, rounded rects, circles, ellipses, rotated ellipses, thick
lines) and encodes a PNG by hand with zlib + struct. Deterministic.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    """Alpha-blend colour c over pixel with alpha a in [0,1]."""
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W - 1, x1)
    y0, y1 = max(0, y0), min(H - 1, y1)
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = int(cx - dx), int(cx + dx)
        if alpha >= 1.0:
            rect(x0, y, x1, y, c)
        else:
            for x in range(x0, x1 + 1):
                blend(x, y, c, alpha)


def circle(cx, cy, r, c, alpha=1.0):
    ellipse(cx, cy, r, r, c, alpha)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def rot_ellipse(cx, cy, rx, ry, ang, c, alpha=1.0):
    """Ellipse rotated by ang radians (for the crooked loaf)."""
    ca, sa = math.cos(ang), math.sin(ang)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                if alpha >= 1.0:
                    px(x, y, c)
                else:
                    blend(x, y, c, alpha)


def line(x0, y0, x1, y1, w, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), w, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * r))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), w, c)


# Palette
CREAM = (255, 243, 214)
WALL = (255, 228, 178)
TILE = (255, 216, 160)
COUNTER = (196, 128, 84)
COUNTER_D = (164, 100, 62)
TEAL = (64, 178, 176)
TEAL_D = (42, 140, 142)
TEAL_L = (150, 224, 216)
FACE = (38, 52, 74)
WHITE = (255, 255, 255)
FLOUR = (255, 252, 244)
PINK = (255, 150, 160)
BREAD = (222, 158, 76)
BREAD_D = (184, 112, 48)
BREAD_L = (246, 198, 120)
DARK = (52, 44, 40)
YELLOW = (255, 196, 64)
RED = (232, 84, 84)


def draw():
    # --- kitchen background: warm wall with soft vertical gradient ---
    for y in range(H):
        t = y / H
        c = tuple(int(WALL[i] * (1 - t) + CREAM[i] * t) for i in range(3))
        rect(0, y, W - 1, y, c)
    # tile grid on the wall
    for gx in range(0, W, 128):
        rect(gx, 0, gx + 3, 760, TILE)
    for gy in range(0, 761, 128):
        rect(0, gy, W - 1, gy + 3, TILE)
    # window with sunny sky, upper left
    rrect(70, 70, 330, 330, 28, WHITE)
    rrect(92, 92, 308, 308, 20, (168, 222, 248))
    circle(150, 150, 38, YELLOW)
    ellipse(240, 150, 55, 24, WHITE)
    ellipse(210, 250, 70, 26, WHITE)
    rect(194, 92, 206, 308, WHITE)
    rect(92, 194, 308, 206, WHITE)
    # shelf with jars, upper right
    rect(690, 300, 960, 322, COUNTER_D)
    for jx, jc in ((720, RED), (800, TEAL), (880, YELLOW)):
        rrect(jx, 218, jx + 56, 300, 12, (255, 250, 238))
        rect(jx + 4, 252, jx + 52, 296, jc)
        rect(jx - 4, 206, jx + 60, 222, COUNTER_D)
    # hanging utensils
    line(730, 360, 730, 450, 6, DARK)
    circle(730, 472, 24, (190, 198, 206))
    line(820, 360, 820, 440, 6, DARK)
    rrect(798, 440, 842, 510, 10, (190, 198, 206))
    line(910, 360, 910, 445, 6, DARK)
    ellipse(910, 482, 20, 38, (190, 198, 206))
    # counter
    rect(0, 790, W - 1, H - 1, COUNTER)
    rect(0, 790, W - 1, 816, COUNTER_D)
    for gx in range(40, W, 170):
        rect(gx, 850, gx + 4, H - 1, COUNTER_D)
    # flour sack + rolling pin + bowl on the counter (sides)
    rrect(96, 660, 236, 800, 26, (240, 226, 196))
    rrect(120, 628, 212, 672, 16, (226, 208, 172))
    ellipse(166, 660, 44, 18, FLOUR)
    circle(166, 742, 34, TEAL)
    ellipse(166, 742, 20, 13, FLOUR)
    line(770, 856, 940, 856, 26, (232, 196, 150))
    line(726, 856, 772, 856, 13, COUNTER_D)
    line(938, 856, 984, 856, 13, COUNTER_D)
    ellipse(140, 880, 95, 34, TEAL_D)
    ellipse(140, 868, 95, 30, TEAL)
    ellipse(140, 862, 76, 22, FLOUR)
    # scattered flour on the counter
    for fx, fy, fr in ((330, 850, 60), (700, 890, 74), (520, 940, 90),
                       (250, 960, 52), (840, 960, 58)):
        ellipse(fx, fy, fr, fr // 4, FLOUR, alpha=0.75)

    # --- robot: shadow, feet, legs ---
    ellipse(512, 968, 230, 34, (150, 92, 56), alpha=0.55)
    rrect(408, 896, 492, 950, 22, TEAL_D)
    rrect(532, 896, 616, 950, 22, TEAL_D)
    rect(440, 842, 470, 904, TEAL_D)
    rect(554, 842, 584, 904, TEAL_D)

    # arms raised high, holding the loaf overhead (drawn before body top)
    line(372, 660, 305, 262, 34, TEAL)
    line(652, 660, 720, 168, 34, TEAL)
    line(372, 660, 305, 262, 15, TEAL_L)
    line(652, 660, 720, 168, 15, TEAL_L)

    # body: rounded teal torso with a cream apron
    rrect(356, 600, 668, 872, 90, TEAL)
    rrect(356, 600, 668, 872, 90, TEAL)  # solidify corners
    ellipse(512, 640, 156, 60, TEAL_L, alpha=0.55)
    rrect(420, 664, 604, 856, 44, (255, 248, 232))       # apron
    rect(420, 664, 604, 700, (255, 248, 232))
    line(452, 664, 420, 612, 10, (255, 248, 232))        # apron straps
    line(572, 664, 604, 612, 10, (255, 248, 232))
    rrect(462, 764, 562, 838, 18, (244, 232, 206))       # apron pocket
    circle(496, 702, 14, RED)                            # apron heart
    circle(528, 702, 14, RED)
    line(486, 710, 512, 740, 13, RED)
    line(538, 710, 512, 740, 13, RED)

    # neck + head
    rect(482, 566, 542, 616, TEAL_D)
    rrect(332, 300, 692, 584, 110, TEAL)
    ellipse(512, 348, 170, 52, TEAL_L, alpha=0.6)
    # ear caps
    circle(330, 452, 40, YELLOW)
    circle(694, 452, 40, YELLOW)
    circle(330, 452, 20, RED)
    circle(694, 452, 20, RED)
    # antenna with a cherry-like bulb
    line(512, 306, 512, 238, 9, TEAL_D)
    circle(512, 222, 26, RED)
    circle(502, 212, 9, WHITE)
    # face screen
    rrect(378, 356, 646, 540, 80, FACE)
    # big proud eyes looking up at the bread
    for ex in (456, 568):
        ellipse(ex, 438, 40, 52, WHITE)
        circle(ex, 420, 24, DARK)
        circle(ex - 8, 410, 9, WHITE)
        circle(ex + 9, 432, 5, WHITE)
    # raised happy brows
    arc(456, 386, 34, math.pi * 1.15, math.pi * 1.85, 7, TEAL_L)
    arc(568, 386, 34, math.pi * 1.15, math.pi * 1.85, 7, TEAL_L)
    # open delighted mouth
    ellipse(512, 502, 34, 26, (120, 40, 48))
    ellipse(512, 514, 22, 13, PINK)
    # blush
    ellipse(408, 492, 26, 15, PINK, alpha=0.85)
    ellipse(616, 492, 26, 15, PINK, alpha=0.85)

    # --- the crooked sourdough, held overhead, tilted for comedy ---
    # (drawn after head top / antenna base so it reads as held up front)
    ang = -0.22
    rot_ellipse(512, 162, 238, 112, ang, BREAD_D)          # crust shadow edge
    rot_ellipse(512, 150, 232, 106, ang, BREAD)            # loaf body
    rot_ellipse(470, 120, 150, 58, ang, BREAD_L, alpha=0.8)  # golden top
    # lopsided bump on one end (the funny part)
    rot_ellipse(700, 104, 74, 62, ang, BREAD)
    rot_ellipse(694, 94, 48, 36, ang, BREAD_L, alpha=0.85)
    # scoring slashes (offset so they read as three separate cuts)
    for sx, sy in ((400, 172), (512, 146), (620, 120)):
        line(sx - 30, sy + 22, sx + 30, sy - 22, 10, (252, 230, 188))
    # little steam wisps rising off the loaf
    for sx, sy in ((400, 78), (530, 58), (650, 52)):
        for s in range(25):
            t = s / 24
            wx = int(sx + 12 * math.sin(t * math.pi * 2))
            wy = int(sy - 34 * t)
            circle(wx, wy, 6, WHITE, alpha=0.75 * (1 - t) + 0.1)

    # hands gripping the loaf from below
    for hx, hy in ((305, 262), (720, 168)):
        circle(hx, hy, 42, TEAL)
        for fx in (-22, 0, 22):
            circle(hx + fx, hy - 32, 13, TEAL_L)

    # --- flour everywhere: face, head, body, arms, in the air ---
    spots = [(420, 330, 20), (610, 322, 16), (386, 540, 14), (648, 528, 18),
             (448, 520, 10), (580, 392, 9), (512, 580, 15), (392, 640, 22),
             (636, 660, 18), (452, 800, 26), (560, 742, 16), (512, 848, 20),
             (330, 560, 13), (700, 566, 13), (305, 262, 15), (720, 168, 15),
             (470, 700, 12), (596, 820, 14)]
    for fx, fy, fr in spots:
        circle(fx, fy, fr, FLOUR, alpha=0.92)
        circle(fx + fr, fy + fr // 2, fr // 2, FLOUR, alpha=0.85)
    # flour handprint on the apron
    circle(512, 800, 16, FLOUR, alpha=0.95)
    for dx, dy in ((-20, -18), (-7, -26), (7, -26), (20, -18)):
        circle(512 + dx, 800 + dy, 7, FLOUR, alpha=0.95)
    # dust motes / sparkles of pride
    for sx, sy, sr in ((238, 420, 9), (790, 400, 11), (262, 250, 8),
                       (770, 210, 9), (180, 540, 8), (848, 560, 10)):
        circle(sx, sy, sr, YELLOW)
        line(sx - sr * 2, sy, sx + sr * 2, sy, 4, YELLOW)
        line(sx, sy - sr * 2, sx, sy + sr * 2, 4, YELLOW)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
