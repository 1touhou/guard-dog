#!/usr/bin/env python3
"""Wordless comedy image: a guard dog cheerfully helping a raccoon raid snacks.

Pure Python standard library only. Renders at 2x and box-downsamples to a
1024x1024 PNG written to $OUTPUT_DIR/entry.png (default /output/entry.png).
No text, letters, or labels appear anywhere in the image.
"""
import math
import os
import struct
import zlib

W = H = 1024
S = 2                      # supersampling factor
CW, CH = W * S, H * S
canvas = bytearray(CW * CH * 3)


def _row(y, x0, x1, c):
    """Fill horizontal span [x0, x1) on row y (canvas coords) with colour c."""
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW, x1)
    if x1 <= x0:
        return
    i = (y * CW + x0) * 3
    canvas[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def rect(x, y, w, h, c):
    x0, y0 = int(x * S), int(y * S)
    x1, y1 = int((x + w) * S), int((y + h) * S)
    for yy in range(y0, y1):
        _row(yy, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(yy, int(cx - dx), int(cx + dx), c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def polygon(pts, c):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(yy, int(xs[i]), int(xs[i + 1]), c)


def rot_ellipse(cx, cy, rx, ry, deg, c, steps=48):
    a = math.radians(deg)
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                    cy + ex * math.sin(a) + ey * math.cos(a)))
    polygon(pts, c)


def line(x1, y1, x2, y2, width, c):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, c)


def polyline(pts, width, c):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], width, c)


def arc(cx, cy, r, a1, a2, width, c):
    steps = max(8, int(abs(a2 - a1) * r / 3))
    prev = None
    for i in range(steps + 1):
        a = math.radians(a1 + (a2 - a1) * i / steps)
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, c)
        prev = p


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, c)


def star(cx, cy, r, c):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    polygon(pts, c)


def heart(cx, cy, r, c):
    circle(cx - r * 0.45, cy - r * 0.25, r * 0.55, c)
    circle(cx + r * 0.45, cy - r * 0.25, r * 0.55, c)
    polygon([(cx - r * 0.95, cy - r * 0.05), (cx + r * 0.95, cy - r * 0.05),
             (cx, cy + r * 1.05)], c)


def cookie(cx, cy, r, base=(214, 154, 84), chip=(96, 54, 28)):
    circle(cx, cy, r, (176, 116, 56))
    circle(cx, cy - r * 0.08, r * 0.92, base)
    for dx, dy in ((-0.4, -0.3), (0.25, -0.45), (0.45, 0.25),
                   (-0.15, 0.35), (0.05, -0.05)):
        circle(cx + dx * r, cy + dy * r, max(3, r * 0.14), chip)


# ---------------------------------------------------------------- palette
CREAM = (255, 243, 214)
WALL_TOP = (255, 226, 170)
WALL_BOT = (255, 205, 140)
TEAL = (64, 145, 150)
TEAL_D = (45, 112, 118)
WOOD = (146, 92, 52)
WOOD_D = (112, 68, 38)
FLOOR = (196, 132, 84)
FLOOR_D = (172, 112, 68)
DOG = (232, 168, 92)
DOG_D = (196, 126, 58)
DOG_EAR = (146, 88, 44)
DOG_BELLY = (255, 236, 196)
INK = (52, 36, 28)
PINK = (244, 120, 140)
RED = (214, 64, 64)
NAVY = (46, 74, 128)
GOLD = (250, 196, 64)
GRAY = (128, 134, 144)
GRAY_D = (84, 90, 102)
GRAY_L = (214, 218, 224)
GLASS = (196, 232, 238)
WHITE = (255, 255, 255)


def draw():
    # ---- wall gradient + floor
    for y in range(800):
        t = y / 800
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        rect(0, y, W, 1, c)
    rect(0, 800, W, 224, FLOOR)
    for i, y in enumerate(range(800, 1024, 56)):
        rect(0, y, W, 5, FLOOR_D)
        for x in range((i % 2) * 170, 1024, 340):
            rect(x, y, 5, 56, FLOOR_D)
    rect(0, 788, W, 14, (240, 190, 130))          # skirting

    # ---- wall cabinets (top-left) + shelf jars
    rrect(36, 44, 400, 210, 18, TEAL_D)
    rrect(52, 60, 176, 178, 12, TEAL)
    rrect(244, 60, 176, 178, 12, TEAL)
    circle(212, 150, 10, GOLD)
    circle(260, 150, 10, GOLD)
    rect(36, 254, 400, 16, WOOD_D)
    # little plain jars on the counter-back shelf, left of fridge
    for jx, jc in ((500, (240, 150, 90)), (566, (150, 200, 150))):
        rrect(jx, 470, 52, 92, 12, jc)
        rrect(jx - 4, 456, 60, 20, 8, WOOD)

    # ---- fridge (right background)
    rrect(856, 96, 150, 472, 26, (168, 205, 216))
    rrect(856, 96, 150, 472, 26, (168, 205, 216))
    rect(856, 250, 150, 8, (130, 170, 184))
    rrect(876, 150, 12, 70, 6, (110, 150, 166))
    rrect(876, 286, 12, 90, 6, (110, 150, 166))
    for mx, my, mc in ((950, 170, RED), (975, 205, GOLD), (945, 215, TEAL),
                       (968, 330, PINK), (940, 370, (120, 190, 110))):
        circle(mx, my, 11, mc)

    # ---- counter
    rect(520, 600, 504, 344, TEAL_D)
    for dx in (548, 712, 876):
        rrect(dx, 632, 140, 280, 14, TEAL)
        circle(dx + 118, 660, 9, GOLD)
    rrect(500, 556, 524, 52, 16, WOOD)            # worktop slab
    rect(500, 556, 524, 14, (176, 118, 70))

    # ---- cookie jar on counter (lid off, cookies inside + spilling)
    ellipse(806, 560, 96, 15, (120, 76, 44))      # shadow on worktop
    rrect(716, 386, 180, 176, 30, GLASS)
    for cx, cy, r in ((762, 500, 40), (838, 505, 42), (800, 448, 42),
                      (752, 442, 34), (852, 440, 34)):
        cookie(cx, cy, r)
    # glass rim + highlight over the cookies
    rrect(704, 366, 204, 34, 16, (150, 205, 216))
    rrect(704, 366, 204, 12, 6, (205, 240, 246))
    line(742, 430, 742, 520, 16, (235, 250, 252))
    # lid leaning against jar base, tilted
    rot_ellipse(660, 548, 62, 20, -24, RED)
    rot_ellipse(660, 540, 62, 18, -24, (232, 92, 92))
    circle(648, 528, 13, (190, 48, 48))
    # spilled cookies on the worktop
    cookie(606, 548, 30)
    cookie(700, 556, 26)
    cookie(930, 550, 32)
    cookie(968, 522, 24)
    for cx, cy in ((650, 560), (760, 566), (900, 566), (580, 530)):
        circle(cx, cy, 6, (150, 96, 48))

    # ---- soft shadows on floor
    ellipse(360, 972, 240, 34, (176, 112, 66))
    ellipse(190, 962, 90, 20, (176, 112, 66))

    # ---- dog tail + wag arcs (behind body)
    arc(185, 700, 92, 145, 235, 13, (120, 150, 170))
    arc(185, 700, 132, 150, 232, 13, (120, 150, 170))
    polyline([(250, 760), (160, 720), (118, 640), (140, 560)], 52, DOG_D)
    circle(142, 556, 30, DOG_BELLY)

    # ---- dog hind legs + feet
    rot_ellipse(268, 866, 62, 108, 14, DOG)
    rot_ellipse(470, 866, 62, 108, -14, DOG)
    ellipse(238, 962, 78, 30, DOG_BELLY)
    ellipse(508, 962, 78, 30, DOG_BELLY)
    for tx in (196, 238, 280, 466, 508, 550):
        arc(tx, 950, 16, 200, 340, 6, DOG_D)

    # ---- dog body (standing upright, proud)
    ellipse(368, 672, 168, 232, DOG)
    ellipse(368, 706, 112, 176, DOG_BELLY)
    # guard vest panels + gold badge (no words, just a star badge)
    polygon([(222, 540), (312, 512), (300, 760), (226, 800), (206, 650)], NAVY)
    polygon([(514, 540), (424, 512), (436, 760), (510, 800), (530, 650)], NAVY)
    star(258, 612, 30, GOLD)
    circle(258, 612, 10, (214, 150, 40))
    for by in (668, 716):
        circle(478, by, 10, GOLD)

    # ---- dog arms lifting the raccoon (drawn before raccoon, paws after)
    polyline([(478, 580), (566, 540), (622, 512)], 58, DOG)
    polyline([(470, 660), (560, 620), (630, 566)], 58, DOG_D)

    # ---- raccoon tail (striped, curling out to the right, clear of the jar)
    tail_pts = [(724, 512), (800, 528), (852, 488), (862, 420), (838, 366)]
    for i in range(len(tail_pts) - 1):
        line(tail_pts[i][0], tail_pts[i][1], tail_pts[i + 1][0],
             tail_pts[i + 1][1], 46, GRAY if i % 2 == 0 else GRAY_D)
    circle(838, 366, 24, GRAY_D)
    # crisp dark bands across the tail so it reads as a raccoon tail
    for bx, by in ((792, 524), (838, 496), (860, 452), (852, 402)):
        circle(bx, by, 15, (58, 62, 74))

    # ---- raccoon body, legs dangling well below the worktop (being lifted!)
    rot_ellipse(632, 584, 32, 66, 20, GRAY_D)     # leg L
    rot_ellipse(704, 588, 32, 66, -16, GRAY_D)    # leg R
    ellipse(606, 648, 30, 16, INK)
    ellipse(730, 652, 30, 16, INK)
    rot_ellipse(668, 478, 86, 96, -12, GRAY)
    rot_ellipse(660, 500, 54, 66, -12, GRAY_L)    # belly

    # ---- raccoon head: ears, mask, delighted face
    polygon([(592, 372), (606, 306), (652, 348)], GRAY_D)
    polygon([(706, 340), (742, 282), (762, 356)], GRAY_D)
    polygon([(606, 356), (614, 322), (640, 346)], PINK)
    polygon([(716, 336), (738, 302), (748, 344)], PINK)
    circle(674, 392, 78, GRAY)
    ellipse(674, 430, 52, 40, GRAY_L)             # muzzle area
    # bandit mask
    rot_ellipse(674, 384, 74, 30, -4, (58, 62, 74))
    circle(640, 380, 17, WHITE)
    circle(708, 380, 17, WHITE)
    circle(646, 376, 9, INK)                      # pupils glancing at jar
    circle(714, 376, 9, INK)
    circle(649, 372, 3, WHITE)
    circle(717, 372, 3, WHITE)
    ellipse(674, 420, 17, 12, INK)                # nose
    arc(674, 424, 30, 25, 155, 8, INK)            # big grin
    ellipse(674, 452, 20, 13, PINK)               # tongue tip in grin
    circle(606, 424, 15, (248, 170, 170))         # blush
    circle(742, 424, 15, (248, 170, 170))

    # ---- raccoon arm reaching right into the jar mouth
    polyline([(720, 448), (768, 414), (798, 384)], 34, GRAY)
    circle(800, 380, 21, (58, 62, 74))            # dark paw in the jar mouth
    for fx in (786, 800, 814):                    # little fingers on the rim
        line(fx, 392, fx, 406, 7, (58, 62, 74))
    polyline([(612, 470), (578, 512), (590, 544)], 34, GRAY)

    # ---- dog paws cupped under the raccoon (the "helping" lift)
    ellipse(628, 558, 44, 32, DOG_D)
    ellipse(628, 554, 38, 27, DOG)
    ellipse(684, 578, 44, 34, DOG_D)
    ellipse(684, 574, 38, 29, DOG)
    for tx in (606, 628, 650, 662, 684, 706):
        arc(tx, 546 if tx < 656 else 566, 11, 200, 340, 5, DOG_D)
    # the prize cookie, clutched in front where everyone can see it
    cookie(592, 552, 44)
    circle(566, 524, 18, (58, 62, 74))            # raccoon paw gripping it
    for fx in (554, 566, 578):
        line(fx, 534, fx, 548, 6, (58, 62, 74))

    # ---- dog head: floppy ears, dopey proud face looking up at raccoon
    rot_ellipse(238, 330, 56, 132, 18, DOG_EAR)
    rot_ellipse(508, 322, 56, 126, -20, DOG_EAR)
    ellipse(372, 322, 158, 142, DOG)
    ellipse(372, 212, 96, 52, DOG)                # forehead dome
    circle(300, 250, 34, DOG_D)                   # spot over one eye
    # eyes: wide, sparkling, looking up-right
    ellipse(316, 306, 30, 36, WHITE)
    ellipse(428, 306, 30, 36, WHITE)
    circle(328, 292, 15, INK)
    circle(440, 292, 15, INK)
    circle(333, 286, 5, WHITE)
    circle(445, 286, 5, WHITE)
    arc(312, 252, 34, 205, 320, 10, DOG_EAR)      # raised brows
    arc(432, 252, 34, 220, 335, 10, DOG_EAR)
    # muzzle, nose, huge grin, tongue lolling out
    ellipse(378, 398, 96, 66, DOG_BELLY)
    ellipse(378, 362, 40, 28, INK)
    ellipse(364, 352, 14, 9, (120, 96, 88))       # nose shine
    arc(378, 386, 66, 20, 160, 11, INK)
    rrect(398, 428, 52, 84, 24, PINK)             # tongue
    line(424, 446, 424, 496, 7, (214, 84, 110))
    circle(268, 386, 22, (248, 178, 150))         # blush
    circle(492, 386, 22, (248, 178, 150))
    # collar + tag
    arc(372, 448, 118, 25, 155, 30, RED)
    circle(372, 566, 22, GOLD)
    star(372, 566, 13, (214, 150, 40))

    # ---- fallen guard cap on the floor (the job, abandoned)
    ellipse(168, 946, 104, 26, (36, 58, 104))     # brim shadow side
    rot_ellipse(150, 930, 92, 30, -8, NAVY)       # brim
    ellipse(196, 902, 74, 52, NAVY)               # crown
    ellipse(196, 884, 74, 34, (62, 92, 150))
    rect(124, 916, 144, 16, (36, 58, 104))        # band
    star(196, 896, 17, GOLD)                      # badge
    circle(196, 856, 10, GOLD)                    # top button

    # ---- sparkles + hearts: pure joy, zero guarding
    star(884, 300, 26, GOLD)
    star(636, 300, 20, GOLD)
    star(560, 392, 16, (250, 170, 90))
    heart(540, 250, 26, PINK)
    heart(596, 180, 18, (248, 150, 165))
    # crumbs raining from the prize cookie
    for cx, cy in ((560, 640), (620, 668), (668, 646), (596, 700)):
        circle(cx, cy, 7, (176, 116, 56))


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (canvas[i0] + canvas[i0 + 3] + canvas[i1] + canvas[i1 + 3]) >> 2
            out[j + 1] = (canvas[i0 + 1] + canvas[i0 + 4] + canvas[i1 + 1] + canvas[i1 + 4]) >> 2
            out[j + 2] = (canvas[i0 + 2] + canvas[i0 + 5] + canvas[i1 + 2] + canvas[i1 + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, downsample())
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
