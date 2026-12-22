#!/usr/bin/env python3
"""A Cat Working the Night Shift at a Convenience Store.

Stdlib-only 1024x1024 PNG renderer: draws the scene with simple vector
shapes into a pixel buffer (2x supersampled, then box-downsampled) and
writes a PNG by hand with zlib/struct. No Pillow, no assets.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersample factor
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

# palette
INK    = (43, 32, 48)
WALL_T = (24, 52, 74)
WALL_B = (38, 92, 104)
CREAM  = (255, 243, 214)
ORANGE = (246, 141, 44)
ORANGE_D = (214, 102, 28)
ORANGE_L = (255, 184, 92)
PINK   = (244, 114, 152)
TEAL   = (16, 148, 140)
TEAL_D = (10, 102, 104)
RED    = (224, 62, 62)
YELLOW = (255, 204, 64)
WHITE  = (255, 255, 255)
NIGHT  = (14, 22, 58)
NEON   = (255, 84, 196)


def _put(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x, y, w, h, c):
    x0, y0 = int(x * SS), int(y * SS)
    x1, y1 = int((x + w) * SS), int((y + h) * SS)
    row = bytes(c) * max(0, x1 - x0)
    for yy in range(max(0, y0), min(SH, y1)):
        i = (yy * SW + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        ellipse(cx, cy, r, r, c)


def ellipse(cx, cy, rx, ry, c):
    x0, x1 = int((cx - rx) * SS), int((cx + rx) * SS)
    y0, y1 = int((cy - ry) * SS), int((cy + ry) * SS)
    for yy in range(max(0, y0), min(SH, y1)):
        dy = ((yy / SS) - cy) / ry
        if abs(dy) >= 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        xa, xb = int((cx - dx) * SS), int((cx + dx) * SS)
        row = bytes(c) * max(0, xb - xa)
        i = (yy * SW + max(0, xa)) * 3
        buf[i:i + len(row)] = row


def poly(pts, c):
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys) * SS), int(max(ys) * SS)
    n = len(pts)
    for yy in range(max(0, y0), min(SH, y1)):
        y = yy / SS
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) / (yy2 - yy1) * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa, xb = int(xs[i] * SS), int(xs[i + 1] * SS)
            row = bytes(c) * max(0, xb - xa)
            j = (yy * SW + max(0, xa)) * 3
            buf[j:j + len(row)] = row


def line(x1, y1, x2, y2, w, c):
    r = w / 2
    x0, x9 = int((min(x1, x2) - r) * SS), int((max(x1, x2) + r) * SS)
    y0, y9 = int((min(y1, y2) - r) * SS), int((max(y1, y2) + r) * SS)
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1
    for yy in range(max(0, y0), min(SH, y9)):
        y = yy / SS
        for xx in range(max(0, x0), min(SW, x9)):
            x = xx / SS
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / L2))
            if (x - (x1 + t * dx)) ** 2 + (y - (y1 + t * dy)) ** 2 <= r * r:
                _put(xx, yy, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = max(24, int(abs(a1 - a0) * 40))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


FONT = {
    'A': "01110 10001 10001 11111 10001 10001 10001",
    'C': "01110 10001 10000 10000 10000 10001 01110",
    'E': "11111 10000 10000 11110 10000 10000 11111",
    'F': "11111 10000 10000 11110 10000 10000 10000",
    'G': "01110 10001 10000 10111 10001 10001 01111",
    '2': "01110 10001 00001 00110 01000 10000 11111",
    '4': "00010 00110 01010 10010 11111 00010 00010",
    'H': "10001 10001 10001 11111 10001 10001 10001",
    'I': "01110 00100 00100 00100 00100 00100 01110",
    'K': "10001 10010 10100 11000 10100 10010 10001",
    'L': "10000 10000 10000 10000 10000 10000 11111",
    'M': "10001 11011 10101 10101 10001 10001 10001",
    'N': "10001 11001 10101 10011 10001 10001 10001",
    'O': "01110 10001 10001 10001 10001 10001 01110",
    'P': "11110 10001 10001 11110 10000 10000 10000",
    'R': "11110 10001 10001 11110 10100 10010 10001",
    'S': "01111 10000 10000 01110 00001 00001 11110",
    'T': "11111 00100 00100 00100 00100 00100 00100",
    'U': "10001 10001 10001 10001 10001 10001 01110",
    'W': "10001 10001 10001 10101 10101 11011 10001",
    'Z': "11111 00010 00100 01000 10000 10000 11111",
    '0': "01110 10001 10011 10101 11001 10001 01110",
    '3': "11110 00001 00001 01110 00001 00001 11110",
    ':': "00000 00100 00100 00000 00100 00100 00000",
    '!': "00100 00100 00100 00100 00100 00000 00100",
    ' ': "00000 00000 00000 00000 00000 00000 00000",
}


def text(s, x, y, scale, c, align="left"):
    w = len(s) * 6 * scale - scale
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split()
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale, scale, scale, c)
        x += 6 * scale
    return w


def shelf(x, y, w, seed):
    """One bright snack shelf."""
    cols = [(232, 76, 76), (255, 176, 32), (64, 190, 120), (70, 140, 240),
            (170, 100, 230), (245, 110, 170), (40, 200, 200), (250, 220, 80)]
    rect(x, y + 78, w, 12, (90, 60, 44))
    rect(x, y + 90, w, 6, (60, 40, 30))
    px = x + 8
    i = seed
    while px < x + w - 44:
        pw = 40 + (i * 13) % 18
        ph = 58 + (i * 7) % 20
        c = cols[i % len(cols)]
        rrect(px, y + 78 - ph, pw, ph, 6, c)
        rect(px + 5, y + 78 - ph + 10, pw - 10, 14, WHITE)
        ellipse(px + pw / 2, y + 78 - ph / 2 + 8, 9, 9, CREAM)
        px += pw + 8
        i += 1


def draw():
    # ---- wall gradient + ceiling lights
    for yy in range(H):
        t = yy / H
        c = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t) for i in range(3))
        rect(0, yy, W, 1, c)
    for lx in (90, 400, 710):
        rrect(lx, 18, 230, 26, 13, (255, 250, 205))
        rrect(lx + 10, 24, 210, 14, 7, WHITE)

    # ---- shop sign
    rrect(330, 56, 360, 74, 18, INK)
    rrect(338, 64, 344, 58, 14, YELLOW)
    text("MEOW MART", 510, 76, 6, INK, "center")

    # ---- window (right): night, moon, neon OPEN
    rrect(748, 64, 252, 360, 16, INK)
    rrect(760, 76, 228, 336, 12, NIGHT)
    for sx, sy in ((800, 120), (860, 100), (930, 150), (810, 300), (950, 330), (890, 260)):
        ellipse(sx, sy, 4, 4, WHITE)
    ellipse(918, 128, 34, 34, (255, 240, 170))
    ellipse(900, 118, 30, 30, NIGHT)
    line(874, 76, 874, 412, 10, INK)
    rrect(788, 196, 172, 76, 14, (30, 16, 52))
    arc(874, 234, 80, 32, 0, math.tau, 5, NEON)
    text("OPEN", 874, 218, 5, NEON, "center")
    text("24H", 874, 356, 5, (120, 230, 255), "center")

    # ---- snack shelves (left)
    rrect(22, 120, 300, 520, 14, (52, 38, 58))
    rrect(34, 132, 276, 496, 10, (255, 236, 196))
    for i, sy in enumerate((150, 272, 394, 516)):
        shelf(42, sy, 260, i * 3 + 1)
    text("SNACKS", 172, 128, 3, RED, "center")

    # ---- wall clock: 3:00
    ellipse(716, 108, 48, 48, INK)
    ellipse(716, 108, 40, 40, WHITE)
    for k in range(12):
        a = k * math.pi / 6
        line(716 + 31 * math.cos(a), 108 + 31 * math.sin(a),
             716 + 37 * math.cos(a), 108 + 37 * math.sin(a), 4, INK)
    line(716, 108, 716, 80, 6, INK)
    line(716, 108, 742, 108, 7, RED)
    ellipse(716, 108, 6, 6, INK)

    # ---- sleepy Zzz drifting from the cat
    text("Z", 312, 196, 5, (170, 225, 255))
    text("Z", 282, 150, 7, (140, 205, 255))
    text("Z", 240, 92, 9, (110, 185, 255))

    # ================= CAT (centre, big) =================
    # tail curling up behind the counter, left of the body
    arc(352, 640, 66, 92, math.pi * 0.55, math.pi * 1.75, 34, ORANGE_D)
    arc(352, 640, 66, 92, math.pi * 0.55, math.pi * 1.75, 24, ORANGE)
    ellipse(322, 556, 20, 20, ORANGE_L)

    # body + vest
    ellipse(512, 668, 168, 150, INK)
    ellipse(512, 662, 158, 142, ORANGE)
    rect(486, 540, 52, 220, CREAM)
    poly([(392, 560), (486, 540), (486, 760), (386, 760)], TEAL)       # vest L
    poly([(632, 560), (538, 540), (538, 760), (638, 760)], TEAL)       # vest R
    poly([(486, 540), (538, 540), (512, 620)], CREAM)                  # shirt V
    rect(392, 700, 240, 14, TEAL_D)
    # name tag
    rrect(548, 562, 104, 42, 8, WHITE)
    text("MOCHI", 600, 573, 3, INK, "center")

    # ears
    poly([(356, 300), (372, 138), (486, 226)], INK)
    poly([(668, 300), (652, 138), (538, 226)], INK)
    poly([(368, 286), (382, 164), (472, 232)], ORANGE)
    poly([(656, 286), (642, 164), (552, 232)], ORANGE)
    poly([(386, 262), (394, 192), (448, 236)], PINK)
    poly([(638, 262), (630, 192), (576, 236)], PINK)

    # head
    ellipse(512, 368, 196, 172, INK)
    ellipse(512, 362, 186, 163, ORANGE)
    # forehead stripes
    for sx, sy in ((452, 222), (512, 210), (572, 222)):
        line(sx, sy, sx, sy + 44, 15, ORANGE_D)
    line(340, 330, 392, 344, 13, ORANGE_D)
    line(684, 330, 632, 344, 13, ORANGE_D)
    # muzzle
    ellipse(512, 452, 104, 70, CREAM)
    ellipse(512, 428, 26, 17, PINK)                                     # nose
    arc(486, 452, 26, 20, 0.15 * math.pi, 0.95 * math.pi, 7, INK)       # mouth L
    arc(538, 452, 26, 20, 0.05 * math.pi, 0.85 * math.pi, 7, INK)       # mouth R
    ellipse(512, 486, 20, 12, (190, 80, 90))                            # tiny yawn
    # sleepy half-closed eyes (heavy lids)
    for ex in (420, 604):
        ellipse(ex, 368, 42, 34, WHITE)
        ellipse(ex, 378, 17, 17, INK)
        ellipse(ex + 6, 372, 6, 6, WHITE)
        poly([(ex - 46, 330), (ex + 46, 330), (ex + 46, 366), (ex - 46, 372)], ORANGE)
        arc(ex, 366, 44, 26, 0.08 * math.pi, 0.92 * math.pi, 9, INK)   # lid line
        line(ex - 34, 318, ex + 30, 308, 10, ORANGE_D)                  # droopy brow
    # blush + whiskers
    ellipse(368, 440, 30, 16, (250, 160, 140))
    ellipse(656, 440, 30, 16, (250, 160, 140))
    for wy, tilt in ((424, -14), (448, 0), (472, 14)):
        line(402, wy, 292, wy + tilt, 6, WHITE)
        line(622, wy, 732, wy + tilt, 6, WHITE)

    # left paw propping up the chin
    line(408, 648, 424, 516, 62, INK)
    line(408, 648, 424, 516, 50, ORANGE)
    ellipse(430, 500, 42, 34, INK)
    ellipse(430, 496, 36, 29, ORANGE_L)
    for tx in (412, 430, 448):
        line(tx, 478, tx, 492, 5, ORANGE_D)

    # ================= COUNTER =================
    poly([(0, 716), (1024, 716), (1024, 786), (0, 786)], (255, 226, 168))
    rect(0, 716, 1024, 10, (214, 170, 110))
    rect(0, 786, 1024, 238, TEAL_D)
    for px in (36, 286, 536, 786):
        rrect(px, 820, 202, 168, 14, TEAL)
    rrect(352, 852, 320, 96, 16, YELLOW)
    text("NIGHT SHIFT", 512, 880, 4, INK, "center")
    text("3 AM", 512, 912, 4, RED, "center")

    # cash register (left)
    rrect(66, 596, 196, 124, 14, INK)
    rrect(78, 608, 172, 76, 10, (52, 64, 84))
    rrect(92, 620, 144, 52, 8, (150, 240, 170))
    text("3:00", 164, 632, 5, INK, "center")
    for bx in range(4):
        for by in range(2):
            rrect(92 + bx * 40, 692 + by * 0, 30, 16, 4, (200, 210, 225))
    ellipse(164, 586, 30, 14, RED)

    # coffee cup keeping the cat awake
    poly([(292, 646), (348, 646), (340, 716), (300, 716)], WHITE)
    rect(288, 632, 64, 16, RED)
    ellipse(320, 684, 16, 16, ORANGE)
    arc(320, 612, 10, 16, math.pi, math.tau, 5, (200, 225, 240))
    arc(338, 604, 8, 13, math.pi, math.tau, 5, (200, 225, 240))

    # scanner + tuna can sliding away (right of cat)
    for mx in range(3):  # motion lines behind the can
        line(736 + mx * 4, 606 + mx * 14, 776 + mx * 4, 606 + mx * 14, 6, (170, 225, 255))
    rrect(592, 664, 140, 58, 14, INK)
    rrect(604, 674, 116, 26, 8, (255, 90, 90))
    for lx in range(614, 712, 16):
        line(lx, 676, lx + 22, 698, 5, (255, 200, 200))
    ellipse(662, 664, 18, 10, RED)
    # tuna can with barcode
    rrect(748, 620, 92, 98, 10, INK)
    rrect(754, 626, 80, 86, 8, (64, 150, 220))
    ellipse(794, 626, 40, 12, (200, 220, 235))
    text("TUNA", 794, 640, 4, WHITE, "center")
    rrect(766, 668, 56, 36, 4, WHITE)
    bx = 771
    for bw in (4, 2, 6, 2, 3, 7, 2, 4, 3, 5):
        rect(bx, 672, bw, 28, INK)
        bx += bw + 3
    # red scan beam from scanner to barcode
    poly([(726, 682), (766, 676), (766, 700), (726, 696)], (255, 70, 70))

    # cat's right paw on the scanner (drawn over counter)
    line(610, 612, 662, 676, 62, INK)
    line(610, 612, 662, 676, 50, ORANGE)
    ellipse(666, 678, 40, 30, INK)
    ellipse(666, 674, 34, 25, ORANGE_L)
    for tx in (648, 666, 684):
        line(tx, 656, tx, 670, 5, ORANGE_D)

    # ================= SLEEPY CUSTOMER (right) =================
    ellipse(926, 790, 104, 168, INK)                 # hoodie body
    ellipse(926, 782, 96, 160, (122, 92, 196))
    ellipse(926, 560, 86, 92, INK)                   # hood
    ellipse(926, 556, 78, 84, (150, 118, 220))
    ellipse(926, 572, 62, 66, (246, 196, 150))       # face
    arc(926, 536, 62, 44, math.pi, math.tau, 30, (70, 48, 40))   # hair
    for ex in (900, 952):                            # closed sleepy eyes
        arc(ex, 576, 16, 10, 0.1 * math.pi, 0.9 * math.pi, 6, INK)
    ellipse(926, 616, 16, 20, (150, 70, 70))         # big yawn
    ellipse(926, 626, 10, 8, PINK)
    ellipse(882, 604, 14, 9, (250, 160, 140))
    ellipse(970, 604, 14, 9, (250, 160, 140))
    text("Z", 1010, 470, 6, (170, 225, 255), "right")
    # arms holding an instant-noodle cup
    line(866, 720, 896, 790, 44, (122, 92, 196))
    line(986, 720, 956, 790, 44, (122, 92, 196))
    poly([(876, 764), (976, 764), (960, 858), (892, 858)], WHITE)
    rect(870, 748, 112, 20, RED)
    text("RAMEN", 926, 796, 3, RED, "center")
    for nx in (902, 926, 950):                       # noodle squiggles
        arc(nx, 836, 11, 7, 0, math.pi, 5, (240, 190, 90))
    ellipse(874, 822, 18, 15, (246, 196, 150))       # hands
    ellipse(978, 822, 18, 15, (246, 196, 150))


def png_bytes():
    # box-downsample SSxSS -> 1024x1024
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    targets = []
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out:
        targets.append(os.path.join(out, "entry.png"))
    targets.append("/output/entry.png")
    targets.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    targets.append(os.path.join(os.getcwd(), "entry.png"))
    seen = set()
    for path in targets:
        path = os.path.abspath(path)
        if path in seen:
            continue
        seen.add(path)
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            print(f"wrote {path} ({len(data)} bytes, {W}x{H})")
        except OSError as e:
            print(f"skip {path}: {e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
