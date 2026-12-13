#!/usr/bin/env python3
"""One Image: The Cat Is Innocent

Writes ONE PNG (1024x1024, under 1 MiB) to /output/entry.png: a cat
sitting primly with closed eyes and a halo, beside a tipped-over can
of blue paint. A trail of blue pawprints leads from the spill
straight to the cat, whose one front paw is still blue.

Draft idea was a tipped fishbowl; that reads as "wet floor" at
thumbnail size. Blue pawprints on a pale floor solve the crime in
one glance, so the paint trail carries the whole joke. Pure
standard library: a tiny rasterizer draws the scene and zlib
encodes the PNG, so the program runs anywhere Python 3 does.
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

WALL = (246, 238, 220)
FLOOR = (222, 196, 160)
FLOOR_LINE = (205, 176, 138)
CAT = (240, 150, 70)
CAT_DARK = (214, 118, 48)
CAT_CREAM = (255, 236, 205)
PINK = (244, 150, 160)
INK = (60, 44, 36)
BLUE = (38, 96, 220)
BLUE_DARK = (26, 70, 170)
CAN = (190, 196, 205)
CAN_DARK = (140, 148, 160)
GOLD = (245, 190, 40)
WHITE = (255, 255, 255)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def ring(cx, cy, rx, ry, thick, color):
    for y in range(cy - ry - thick, cy + ry + thick + 1):
        for x in range(cx - rx - thick, cx + rx + thick + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 0.72 <= d <= 1.28:
                set_px(x, y, color)


def triangle(x0, y0, x1, y1, x2, y2, color):
    minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if den == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / den
            b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / den
            if a >= 0 and b >= 0 and a + b <= 1:
                set_px(x, y, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = width // 2
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i // steps
        y = y0 + (y1 - y0) * i // steps
        circle(x, y, r, color)


def arc(cx, cy, r, start_deg, end_deg, width, color):
    steps = 90
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
               width // 2, color)


def pawprint(cx, cy, scale, angle_deg, color):
    """One pawprint: a pad plus four toes, rotated by angle."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)

    def place(dx, dy, rx, ry):
        x = int(cx + (dx * ca - dy * sa) * scale)
        y = int(cy + (dx * sa + dy * ca) * scale)
        ellipse(x, y, max(2, int(rx * scale)), max(2, int(ry * scale)),
                color)

    place(0, 10, 26, 20)
    place(-30, -16, 11, 15)
    place(-10, -26, 11, 16)
    place(11, -26, 11, 16)
    place(31, -15, 11, 15)


def draw():
    # Room: pale wall, warm floor, skirting line.
    rect(0, 0, W, 700, WALL)
    rect(0, 700, W, H, FLOOR)
    rect(0, 692, W, 706, FLOOR_LINE)
    for x in range(0, W, 170):
        rect(x, 706, x + 4, H, FLOOR_LINE)

    # A picture frame knocked crooked, fish inside looking alarmed.
    rect(120, 150, 400, 380, (150, 105, 70))
    rect(142, 172, 378, 358, (190, 220, 235))
    ellipse(245, 265, 78, 38, (90, 160, 200))
    triangle(315, 265, 365, 228, 365, 302, (90, 160, 200))
    circle(205, 255, 9, WHITE)
    circle(205, 255, 5, INK)
    rect(120, 150, 400, 168, (120, 82, 52))

    # Tipped paint can on the left, mouth toward the cat.
    ellipse(205, 845, 130, 34, (200, 172, 132))          # shadow
    rect(105, 720, 275, 850, CAN)                        # can body
    rect(105, 720, 275, 752, CAN_DARK)                   # rim band
    ellipse(275, 795, 34, 52, BLUE_DARK)                 # open mouth
    ellipse(275, 795, 24, 40, BLUE)
    rect(105, 790, 215, 850, BLUE)                       # label drip
    circle(155, 770, 15, BLUE)
    ellipse(150, 885, 52, 16, CAN_DARK)  # lid, rolled away
    ellipse(150, 880, 44, 13, CAN)

    # The spill: a blue puddle spreading right from the can.
    ellipse(360, 862, 150, 40, BLUE)
    ellipse(300, 838, 90, 30, BLUE)
    ellipse(455, 880, 80, 26, BLUE)
    circle(520, 852, 14, BLUE)
    circle(250, 890, 12, BLUE)

    # Cat shadow.
    ellipse(700, 925, 215, 42, (200, 172, 132))

    # Tail curling around the right side, tip up like a question mark
    # it refuses to answer.
    arc(845, 800, 95, -40, 150, 46, CAT)
    arc(845, 800, 95, -40, 60, 46, CAT_DARK)
    circle(918, 742, 30, CAT_CREAM)

    # Body: prim, upright, chest out.
    ellipse(700, 745, 175, 195, CAT)
    ellipse(700, 790, 105, 140, CAT_CREAM)
    # Stripes on the flanks.
    for i, y in enumerate((665, 715, 765)):
        thick_line(548, y, 600, y + 22, 16, CAT_DARK)
        thick_line(852, y, 800, y + 22, 16, CAT_DARK)

    # Haunches and the two front legs, placed together like a saint.
    ellipse(575, 885, 95, 62, CAT)
    ellipse(825, 885, 95, 62, CAT)
    rect(648, 800, 692, 918, CAT)
    rect(708, 800, 752, 918, CAT)
    # Clean paw (left) and the guilty blue paw (right, nearest trail).
    ellipse(670, 922, 34, 22, CAT_CREAM)
    ellipse(730, 922, 34, 22, BLUE)
    circle(712, 906, 10, BLUE)
    circle(730, 900, 11, BLUE)
    circle(748, 906, 10, BLUE)

    # Ears.
    triangle(585, 330, 560, 185, 680, 265, CAT)
    triangle(815, 330, 840, 185, 720, 265, CAT)
    triangle(600, 305, 590, 225, 655, 270, PINK)
    triangle(800, 305, 810, 225, 745, 270, PINK)

    # Head, held high.
    circle(700, 400, 165, CAT)
    ellipse(700, 470, 95, 72, CAT_CREAM)
    # Forehead stripes.
    for dx in (-52, 0, 52):
        thick_line(700 + dx, 258, 700 + dx, 305, 15, CAT_DARK)

    # Closed, serene eyes: butter would not melt.
    arc(632, 392, 34, 15, 165, 11, INK)
    arc(768, 392, 34, 15, 165, 11, INK)
    # Nose and a small, satisfied smile.
    triangle(686, 452, 714, 452, 700, 472, PINK)
    arc(678, 468, 24, 20, 120, 8, INK)
    arc(722, 468, 24, 60, 160, 8, INK)
    # Whiskers, perfectly still.
    for dy, tilt in ((-14, -16), (4, 0), (22, 16)):
        thick_line(600, 462 + dy, 470, 462 + dy + tilt, 6, INK)
        thick_line(800, 462 + dy, 930, 462 + dy + tilt, 6, INK)
    # One blue speck on the cheek, for anyone still doubting.
    circle(800, 505, 12, BLUE)

    # The halo, worn with total confidence.
    ring(700, 168, 92, 26, 10, GOLD)

    # Second pass: the pawprint trail runs across the foreground,
    # from the puddle to directly under the guilty blue paw, so it
    # survives thumbnail size instead of hiding behind the haunch.
    pawprint(440, 945, 1.05, -12, BLUE)
    pawprint(535, 970, 1.1, 10, BLUE)
    pawprint(625, 945, 1.15, -10, BLUE)
    pawprint(708, 968, 1.15, 8, BLUE)


def chunk(kind, data):
    body = kind + data
    return (struct.pack(">I", len(data)) + body +
            struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


def main():
    draw()
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    # Second pass after viewing the render: guard the gate itself --
    # a whole PNG, exactly 1024x1024, inside the 1 MiB cap.
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise SystemExit("output is not a PNG")
    if len(png) > 1_048_576:
        raise SystemExit(f"PNG too large: {len(png)} bytes")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(png)
    print(f"wrote {W}x{H} PNG ({len(png)} bytes) to {out_path}")


if __name__ == "__main__":
    main()
