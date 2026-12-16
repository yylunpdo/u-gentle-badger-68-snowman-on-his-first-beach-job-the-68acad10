#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

One original 1024x1024 editorial cartoon, drawn by a pure-stdlib
scanline rasteriser at twice size and box-downsampled.  The joke in
one glance: a snowman in a vendor cap and striped apron, FIRST DAY
badge pinned on, proudly serving a triple scoop from his beach cart
under a huge sun -- while he slumps, drips and puddles, insisting
he is TOTALLY FINE.  A crab and a seagull queue up as customers.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
OUT = 1024

# palette
INK = (24, 42, 74)
SKY_T = (64, 190, 224)
SKY_B = (190, 242, 245)
SEA = (18, 160, 190)
SEA_D = (10, 124, 160)
SAND = (250, 222, 158)
SAND_D = (238, 196, 116)
SUN = (255, 205, 44)
SUN_D = (255, 158, 40)
WHITE = (255, 255, 255)
SNOW = (250, 253, 255)
SNOW_SH = (196, 228, 246)
MELT = (140, 216, 248)
PINK = (245, 92, 130)
PINK_D = (216, 52, 100)
TEAL = (12, 168, 160)
TEAL_D = (8, 124, 128)
RED = (232, 64, 64)
ORANGE = (250, 128, 36)
BROWN = (122, 76, 42)
BROWN_D = (88, 52, 28)
CREAM = (255, 244, 214)
YELLOW = (255, 224, 84)
GREEN = (52, 176, 92)
GREEN_D = (32, 138, 72)
PURPLE = (150, 108, 220)
CHOC = (110, 66, 40)

buf = bytearray(W * H * 3)


def px(x, y):
    return (int(x * S), int(y * S))


def fill_span(y, x0, x1, col):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    n = x1 - x0 + 1
    buf[i:i + n * 3] = bytes(col) * n


def rect(x, y, w, h, col):
    x0, y0 = px(x, y)
    x1, y1 = px(x + w, y + h)
    for yy in range(y0, y1 + 1):
        fill_span(yy, x0, x1, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        fill_span(yy, int(cx - dx), int(cx + dx), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def poly(points, col):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_span(yy, int(xs[i]), int(xs[i + 1]), col)


def line(x0, y0, x1, y1, w, col):
    # thick segment: quad plus round caps
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln * w / 2, dx / ln * w / 2
    poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
          (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], col)
    circle(x0, y0, w / 2, col)
    circle(x1, y1, w / 2, col)


def polyline(points, w, col, closed=False):
    pts = list(points) + ([points[0]] if closed else [])
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, col)


def arc(cx, cy, rx, ry, a0, a1, w, col, steps=40):
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
           for i in range(steps + 1)]
    polyline(pts, w, col)


def blob(cx, cy, rx, ry, col, wob=0.06, seed=0.0):
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        k = 1 + wob * math.sin(3 * a + seed) + wob * 0.6 * math.cos(5 * a + seed * 2)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    poly(pts, col)
    return pts


def outlined_ellipse(cx, cy, rx, ry, col, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, col)


def drop(x, y, r, col=MELT):
    poly([(x, y - r * 2.1), (x + r, y), (x - r, y)], col)
    circle(x, y, r, col)


FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ' ': ["00000"] * 7,
}


def text(x, y, s, size, col, align="left"):
    w = len(s) * 6 * size - size
    if align == "center":
        x -= w / 2
    for ch in s:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == '1':
                    rect(x + c * size, y + r * size, size, size, col)
        x += 6 * size
    return w


def scoop(cx, cy, r, col):
    # ice-cream scoop with drippy bottom edge
    pts = []
    for i in range(25):
        a = math.pi + math.pi * i / 24
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for i in range(8, -1, -1):
        x = cx - r + 2 * r * i / 8
        pts.append((x, cy + (14 if i % 2 else 4)))
    poly(pts, INK)
    pts2 = [(cx + (x - cx) * 0.92, cy + (y - cy) * 0.92 - 2) for x, y in pts]
    poly(pts2, col)
    circle(cx - r * 0.35, cy - r * 0.45, r * 0.16, WHITE)


def cone(cx, cy, w, h):
    poly([(cx - w / 2, cy), (cx + w / 2, cy), (cx, cy + h)], INK)
    poly([(cx - w / 2 + 7, cy + 4), (cx + w / 2 - 7, cy + 4),
          (cx, cy + h - 12)], (232, 168, 92))
    for i in range(-2, 3):
        line(cx + i * w / 5, cy + 8, cx + i * w / 14, cy + h - 26, 4, BROWN)


def draw():
    # ---- sky gradient, sun, clouds, gulls
    for i in range(0, 580, 4):
        t = i / 580
        col = tuple(int(SKY_T[k] + (SKY_B[k] - SKY_T[k]) * t) for k in range(3))
        rect(0, i, 1024, 5, col)
    for i in range(12):  # sun rays
        a = 2 * math.pi * i / 12 + 0.2
        line(848 + 118 * math.cos(a), 148 + 118 * math.sin(a),
             848 + 168 * math.cos(a), 148 + 168 * math.sin(a), 17, SUN_D)
    outlined_ellipse(848, 148, 104, 104, SUN, 7)
    circle(812, 118, 13, INK)
    circle(884, 118, 13, INK)
    arc(848, 150, 48, 36, 0.25, math.pi - 0.25, 9, INK)  # sun grins
    ellipse(782, 152, 20, 12, ORANGE)
    ellipse(914, 152, 20, 12, ORANGE)
    for cx, cy, s in [(150, 110, 1.0), (430, 78, 0.75), (640, 120, 0.6)]:
        for dx, dy, r in [(-58, 8, 36), (0, -14, 48), (58, 8, 38), (0, 14, 44)]:
            circle(cx + dx * s, cy + dy * s, r * s, WHITE)
    for gx, gy in [(300, 170), (560, 205), (120, 250)]:
        arc(gx - 24, gy, 24, 14, math.pi * 1.05, math.pi * 1.95, 6, INK)
        arc(gx + 24, gy, 24, 14, math.pi * 1.05, math.pi * 1.95, 6, INK)

    # ---- sea and sand
    rect(0, 452, 1024, 190, SEA)
    rect(0, 452, 1024, 26, SEA_D)
    for row, yy in enumerate(range(492, 630, 34)):
        pts = [(x, yy + 9 * math.sin(x / 46 + row * 1.7)) for x in range(-10, 1040, 26)]
        polyline(pts, 7, (190, 240, 248))
    # little sailboat
    poly([(96, 500), (176, 500), (158, 528), (112, 528)], RED)
    line(136, 500, 136, 428, 7, BROWN_D)
    poly([(142, 434), (142, 494), (186, 494)], WHITE)
    poly([(130, 444), (130, 494), (100, 494)], YELLOW)
    # sand with a curved shoreline
    shore = [(x, 618 + 34 * math.sin(x / 210 + 0.6)) for x in range(0, 1025, 32)]
    poly(shore + [(1024, 1024), (0, 1024)], SAND)
    polyline(shore, 12, WHITE)
    shore2 = [(x, y + 30) for x, y in shore]
    polyline(shore2, 6, SAND_D)
    seed = 7
    for _ in range(260):  # sand speckle, deterministic LCG
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 660 + seed % 350
        circle(x, y, 3, SAND_D)

    # ---- palm leaning in from the left
    pts = [(34 + 66 * (i / 20) ** 1.6, 700 - 430 * i / 20) for i in range(21)]
    polyline(pts, 34, BROWN)
    polyline(pts, 15, (160, 108, 64))
    for a in (-2.9, -2.35, -1.8, -1.25, -0.7, -0.15):
        frond = [(100 + 190 * t * math.cos(a),
                  272 + 150 * t * math.sin(a) + 120 * t * t)
                 for t in [i / 16 for i in range(17)]]
        polyline(frond, 17, GREEN_D)
        polyline(frond, 8, GREEN)
    circle(88, 292, 20, BROWN_D)
    circle(122, 298, 18, BROWN_D)

    # ---- ice-cream cart (right)
    # canopy: striped scalloped awning
    for i in range(8):
        col = PINK if i % 2 == 0 else WHITE
        x0 = 596 + i * 48
        poly([(x0, 398), (x0 + 48, 398), (x0 + 34, 306), (x0 + 14, 306)], col)
        ellipse(x0 + 24, 402, 25, 17, col)
    polyline([(596, 398), (650, 304), (926, 304), (980, 398)], 8, INK)
    for i in range(8):  # scallop outline under the awning
        arc(620 + i * 48, 402, 25, 17, 0.1, math.pi - 0.1, 5, INK)
    line(626, 398, 626, 560, 12, BROWN_D)
    line(950, 398, 950, 560, 12, BROWN_D)
    # sign
    rect(668, 416, 240, 58, INK)
    rect(676, 424, 224, 42, CREAM)
    text(788, 433, "ICE CREAM", 4.4, PINK_D, "center")
    # tubs of flavours on the counter
    rect(606, 540, 364, 26, BROWN_D)
    for i, col in enumerate([PINK, (150, 230, 170), YELLOW, PURPLE, CHOC]):
        x = 636 + i * 72
        rect(x - 30, 506, 60, 38, (210, 222, 232))
        ellipse(x, 508, 30, 13, col)
        circle(x - 9, 500, 11, col)
        circle(x + 10, 501, 10, col)
    # cart body with stripes + big cone emblem
    rect(616, 566, 344, 238, INK)
    rect(626, 576, 324, 218, WHITE)
    for i in range(6):
        if i % 2 == 0:
            rect(626 + i * 54, 576, 54, 218, (255, 214, 228))
    cone(788, 668, 74, 104)
    scoop(788, 664, 46, PINK)
    circle(788, 612, 13, RED)
    line(788, 600, 800, 584, 5, BROWN_D)
    # wheels + handle
    for wx in (672, 904):
        outlined_ellipse(wx, 838, 44, 44, BROWN_D, 6)
        circle(wx, 838, 15, YELLOW)
        for a in range(0, 360, 60):
            line(wx, 838, wx + 36 * math.cos(math.radians(a)),
                 838 + 36 * math.sin(math.radians(a)), 6, CREAM)
    line(616, 640, 566, 610, 13, BROWN_D)

    # ---- puddle he stands in (drawn before him)
    blob(386, 934, 268, 58, INK, 0.05, 1.0)
    blob(386, 930, 256, 52, MELT, 0.05, 1.0)
    blob(386, 924, 200, 38, (196, 238, 252), 0.05, 2.0)
    for x, y in [(250, 922), (430, 942), (540, 918)]:
        arc(x, y, 34, 10, 0.15, math.pi - 0.15, 5, WHITE)
    ellipse(386, 902, 190, 30, (120, 200, 240))  # his shadow in the puddle

    # ---- stick arms (behind body)
    line(300, 540, 176, 420, 17, BROWN_D)          # waving arm
    for a in (-0.9, -0.35, 0.2):
        line(176, 420, 176 + 52 * math.cos(a - 1.2), 420 + 52 * math.sin(a - 1.2), 11, BROWN_D)
    line(492, 536, 604, 402, 17, BROWN_D)          # serving arm
    for a in (-0.5, 0.0, 0.5):
        line(604, 402, 604 + 44 * math.cos(a - 0.6), 402 + 44 * math.sin(a - 0.6), 11, BROWN_D)

    # ---- snowman: slumping base, middle, tilted head
    blob(386, 772, 214, 168, INK, 0.045, 0.5)
    blob(386, 766, 202, 158, SNOW, 0.045, 0.5)
    blob(386, 812, 196, 112, SNOW_SH, 0.05, 1.4)   # shaded slump
    blob(386, 766, 202, 150, SNOW, 0.045, 0.5)
    blob(390, 552, 162, 146, INK, 0.04, 2.2)
    blob(390, 546, 150, 136, SNOW, 0.04, 2.2)
    # head, sliding a little to his left
    blob(366, 322, 124, 118, INK, 0.035, 3.1)
    blob(366, 316, 113, 108, SNOW, 0.035, 3.1)
    ellipse(322, 272, 44, 30, WHITE)               # head highlight
    # melt drips running down head and body
    for x, y, ln in [(272, 360, 66), (462, 344, 92), (500, 560, 80),
                     (282, 600, 70), (548, 720, 96), (238, 742, 84)]:
        line(x, y, x, y + ln, 17, MELT)
        drop(x, y + ln + 14, 13)
    drop(486, 252, 12)
    drop(250, 300, 10)

    # ---- vendor cap, tilted, with stripes
    cap = [(366 + 112 * math.cos(math.pi + math.pi * i / 24),
            252 + 74 * math.sin(math.pi + math.pi * i / 24) - (i - 12) * 1.1)
           for i in range(25)]
    poly(cap + [(478, 258), (254, 232)], INK)
    cap2 = [(366 + 102 * math.cos(math.pi + math.pi * i / 24),
             252 + 66 * math.sin(math.pi + math.pi * i / 24) - (i - 12) * 1.1)
            for i in range(25)]
    poly(cap2 + [(468, 252), (264, 228)], TEAL)
    for i in range(5):
        x = 292 + i * 38
        line(x, 196 - abs(i - 2) * -6, x + 6, 244 - (i - 2) * 4, 15, WHITE)
    ellipse(366, 252, 128, 24, INK)
    ellipse(366, 246, 120, 20, TEAL_D)
    circle(366, 182, 17, PINK)                     # cap button

    # ---- face: brave grin, one coal eye sliding down
    arc(318, 292, 26, 16, math.pi * 1.08, math.pi * 1.92, 8, INK)   # brow
    arc(414, 284, 26, 16, math.pi * 1.08, math.pi * 1.92, 8, INK)
    circle(320, 322, 15, INK)
    circle(326, 316, 5, WHITE)
    line(414, 306, 444, 352, 7, MELT)              # eye sliding in a drip
    circle(448, 366, 14, INK)
    circle(454, 360, 5, WHITE)
    # drooping carrot nose, tip sagging toward his grin
    poly([(360, 332), (360, 362), (486, 402)], INK)
    poly([(362, 337), (362, 357), (468, 394)], ORANGE)
    line(402, 348, 400, 364, 5, (196, 92, 24))
    line(434, 362, 432, 378, 5, (196, 92, 24))
    drop(486, 410, 9)
    # brave open grin: dark mouth, white teeth along the top
    arc(356, 388, 54, 42, 0.1, math.pi - 0.1, 11, INK)
    poly([(312, 400), (400, 400), (388, 432), (324, 432)], INK)
    rect(320, 402, 72, 13, WHITE)
    for x in (338, 356, 374):
        line(x, 403, x, 414, 4, INK)
    ellipse(356, 425, 18, 7, PINK)
    ellipse(282, 382, 24, 15, (255, 170, 180))     # rosy cheeks
    ellipse(452, 372, 22, 14, (255, 170, 180))
    drop(258, 330, 11)                             # sweat-melt drops
    drop(492, 310, 10)

    # ---- bow tie + striped apron + FIRST DAY badge
    poly([(366, 448), (306, 424), (306, 472)], RED)
    poly([(366, 448), (426, 424), (426, 472)], RED)
    polyline([(366, 448), (306, 424), (306, 472)], 6, INK, closed=True)
    polyline([(366, 448), (426, 424), (426, 472)], 6, INK, closed=True)
    circle(366, 448, 15, PINK_D)
    # apron: narrow bib, flaring skirt, snow belly showing at the sides
    line(330, 470, 318, 512, 13, TEAL_D)           # neck straps
    line(442, 470, 454, 512, 13, TEAL_D)
    apron = [(312, 500), (460, 500), (516, 848), (256, 848)]
    poly(apron, INK)
    poly([(322, 510), (450, 510), (502, 838), (270, 838)], WHITE)
    for i in range(4):  # apron stripes following the flare
        x0 = 322 + i * 34
        poly([(x0, 510), (x0 + 17, 510), (x0 + 38, 838), (x0 + 4, 838)],
             TEAL if i % 2 == 0 else (255, 214, 228))
    polyline([(322, 510), (450, 510), (502, 838), (270, 838)], 7, INK, closed=True)
    rect(300, 636, 172, 20, TEAL_D)                # waist strap + bow
    poly([(472, 646), (516, 622), (516, 670)], TEAL_D)
    poly([(472, 646), (516, 670), (500, 646)], TEAL)
    poly([(322, 724), (450, 724), (438, 812), (334, 812)], INK)  # pocket
    poly([(331, 732), (441, 732), (431, 804), (341, 804)], CREAM)
    polyline([(340, 742), (432, 742), (424, 796), (348, 796)], 4,
             (214, 178, 128), closed=True)         # pocket stitching
    cone(386, 752, 38, 50)                         # spare cone in pocket
    scoop(386, 748, 25, (150, 230, 170))
    # badge, text sized to fit inside the circle
    circle(470, 566, 56, INK)
    circle(470, 566, 49, YELLOW)
    text(470, 538, "FIRST", 2.7, INK, "center")
    text(470, 562, "DAY!", 2.7, PINK_D, "center")
    # coal buttons sliding off the apron side
    circle(258, 640, 13, INK)
    line(262, 612, 260, 628, 6, MELT)
    circle(540, 668, 12, INK)

    # ---- the triple scoop he is proudly serving
    cone(622, 330, 86, 150)
    for a in (-0.7, -0.15, 0.4):  # twig fingers gripping the cone
        line(604, 402, 604 + 52 * math.cos(a), 402 + 40 * math.sin(a), 11, BROWN_D)
    scoop(622, 326, 54, (150, 230, 170))
    scoop(622, 272, 48, PINK)
    scoop(622, 222, 41, YELLOW)
    circle(622, 176, 15, RED)
    line(622, 164, 638, 144, 6, BROWN_D)
    for x, y in [(588, 300), (656, 286), (640, 350)]:  # drips off the scoops
        line(x, y, x, y + 34, 11, PINK)
        drop(x, y + 44, 9, PINK)
    for a in range(8):  # sparkle of pride around the cone
        ang = a * math.pi / 4
        x, y = 622 + 108 * math.cos(ang), 268 + 108 * math.sin(ang)
        line(x - 10, y, x + 10, y, 6, SUN_D)
        line(x, y - 10, x, y + 10, 6, SUN_D)

    # ---- speech bubble: brave pretense
    blob(196, 150, 150, 66, INK, 0.03, 0.7)
    blob(196, 146, 140, 58, WHITE, 0.03, 0.7)
    poly([(268, 196), (316, 252), (224, 202)], WHITE)
    polyline([(268, 196), (316, 252), (224, 202)], 6, INK)
    text(196, 116, "TOTALLY", 5.2, INK, "center")
    text(196, 158, "FINE!", 5.2, PINK_D, "center")

    # ---- heat squiggles rising off his shoulders
    for x in (238, 540):
        pts = [(x + 13 * math.sin(i / 1.9), 470 - i * 11) for i in range(8)]
        polyline(pts, 7, ORANGE)

    # ---- customers: crab with sunglasses + coin, seagull queueing
    # crab
    ellipse(892, 928, 62, 40, INK)
    ellipse(892, 922, 54, 34, RED)
    circle(830, 884, 26, RED)
    circle(954, 884, 26, RED)
    arc(830, 884, 20, 20, -0.6, 0.9, 8, (255, 190, 170))
    arc(954, 884, 20, 20, math.pi - 0.9, math.pi + 0.6, 8, (255, 190, 170))
    for dx in (-46, -20, 20, 46):
        line(892 + dx, 952, 892 + dx * 1.7, 986, 10, RED)
    line(868, 896, 864, 872, 8, RED)
    line(916, 896, 920, 872, 8, RED)
    rect(846, 856, 34, 20, INK)
    rect(904, 856, 34, 20, INK)
    line(880, 864, 904, 864, 6, INK)
    line(852, 862, 866, 862, 4, WHITE)
    line(910, 862, 924, 862, 4, WHITE)
    arc(892, 922, 24, 16, 0.2, math.pi - 0.2, 7, INK)
    circle(954, 842, 20, YELLOW)                   # coin in claw
    circle(954, 842, 20, YELLOW)
    arc(954, 842, 13, 13, 0, 2 * math.pi, 4, SUN_D)
    # seagull with a tiny cone already bought
    ellipse(128, 876, 62, 44, INK)
    ellipse(128, 870, 54, 37, WHITE)
    circle(178, 828, 30, INK)
    circle(178, 826, 24, WHITE)
    poly([(198, 826), (244, 838), (198, 846)], ORANGE)
    circle(186, 820, 6, INK)
    arc(116, 868, 40, 24, 0.2, math.pi * 0.9, 8, SNOW_SH)   # wing
    line(112, 912, 112, 952, 7, ORANGE)
    line(144, 912, 144, 952, 7, ORANGE)
    line(96, 954, 128, 954, 7, ORANGE)
    line(128, 954, 160, 954, 7, ORANGE)
    cone(238, 812, 34, 54)
    scoop(238, 810, 24, PURPLE)

    # ---- beach props: ball, bucket of melting ice, starfish, shells
    circle(96, 742, 46, INK)
    circle(96, 742, 39, WHITE)
    arc(96, 742, 39, 39, -1.2, 0.6, 20, PINK)
    arc(96, 742, 39, 39, 1.4, 3.2, 20, TEAL)
    circle(96, 742, 12, YELLOW)
    poly([(612, 884), (700, 884), (688, 972), (624, 972)], INK)
    poly([(620, 892), (692, 892), (682, 964), (630, 964)], PINK)
    rect(620, 916, 70, 16, WHITE)
    for x, y, r in [(636, 884, 17), (664, 876, 19), (688, 886, 15)]:
        circle(x, y, r, MELT)
        circle(x - 5, y - 6, 5, WHITE)
    drop(656, 972, 10)
    # starfish
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 42 if i % 2 == 0 else 19
        pts.append((770 + r * math.cos(a), 952 + r * math.sin(a)))
    poly(pts, ORANGE)
    for x, y in [(770, 952), (752, 938), (788, 938), (762, 968), (782, 968)]:
        circle(x, y, 5, (255, 214, 160))
    for x, y, col in [(180, 972, (255, 190, 205)), (540, 982, (255, 214, 160)),
                      (96, 640, (255, 190, 205))]:
        arc(x, y, 26, 20, math.pi, 2 * math.pi, 9, col)
        arc(x, y, 15, 11, math.pi, 2 * math.pi, 6, col)


def downsample():
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * OUT * 3
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) >> 2
    return bytes(out)


def png(rgb):
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png(downsample())
    assert len(data) <= 1048576, len(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    with open(path, "rb") as f:
        assert f.read() == data
    # gate check: PNG signature + IHDR dimensions read back
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), (w, h)
    print(f"entry.png {len(data)} bytes 1024x1024")


if __name__ == "__main__":
    main()
