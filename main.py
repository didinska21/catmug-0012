#!/usr/bin/env python3
"""Paw Still On The Mug - 'Gravity Did It.'
One square picture, 100% stdlib Python, deterministic.
A calm orange tabby sits beside a freshly tipped coffee mug, wearing a
halo and its most innocent face - while one paw is still resting on the
mug, dripping coffee, coffee paw-prints lead straight to it, its wall
shadow replays the push, a witness dog points, and the kitchen camera
rolls. Writes /output/entry.png (1024x1024).
"""
import math
import os
import struct
import zlib

SS = 2                      # supersample factor for anti-aliasing
W = H = 1024
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)


def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))


def blend(x, y, col, a=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = col
        else:
            px[i] = int(px[i] * (1 - a) + col[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + col[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + col[2] * a)


def _span(y, xa, xb, col, a):
    xa, xb = max(0, xa), min(CW, xb)
    if xb <= xa or not (0 <= y < CH):
        return
    base = y * CW * 3
    if a >= 1.0:
        px[base + xa * 3:base + xb * 3] = bytes(col) * (xb - xa)
    else:
        for x in range(xa, xb):
            blend(x, y, col, a)


def rect(x0, y0, x1, y1, col, a=1.0):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    for y in range(max(0, y0), min(CH, y1)):
        _span(y, x0, x1, col, a)


def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.sqrt(rx * rx + ry * ry)
    # per row solve A*dx^2 + B*dx + C <= 0 for the rotated ellipse
    A = (cr / rx) ** 2 + (sr / ry) ** 2
    for y in range(max(0, int(cy - ext)), min(CH, int(cy + ext) + 1)):
        dy = y - cy
        B = 2 * dy * (cr * sr / rx ** 2 - sr * cr / ry ** 2)
        Cc = (dy * sr / rx) ** 2 + (dy * cr / ry) ** 2 - 1.0
        disc = B * B - 4 * A * Cc
        if disc < 0:
            continue
        root = math.sqrt(disc)
        xa = int(cx + (-B - root) / (2 * A))
        xb = int(cx + (-B + root) / (2 * A)) + 1
        _span(y, xa, xb, col, a)


def poly(points, col, a=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(CH, int(max(ys)) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(y, int(nodes[i]), int(nodes[i + 1]) + 1, col, a)


def line(x1, y1, x2, y2, w, col, a=1.0):
    """Thick round-capped line: stamp circles along the segment."""
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist * SS / 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, col, a)


def ring(cx, cy, rx, ry, w, col, a=1.0, rot=0.0, a0=0.0, a1=2 * math.pi):
    steps = max(24, int((a1 - a0) * max(rx, ry) * SS / 3))
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        x = cx + rx * math.cos(t) * math.cos(rot) - ry * math.sin(t) * math.sin(rot)
        y = cy + rx * math.cos(t) * math.sin(rot) + ry * math.sin(t) * math.cos(rot)
        if prev:
            line(prev[0], prev[1], x, y, w, col, a)
        prev = (x, y)


def blob(cx, cy, r, col, a=1.0, wobble=0.18, seed=1):
    pts = []
    for i in range(44):
        t = i / 44 * 2 * math.pi
        rr = r * (1 + wobble * math.sin(seed * 3 + t * 3) * 0.55
                  + wobble * math.cos(seed + t * 5) * 0.3)
        pts.append((cx + rr * math.cos(t), cy + rr * 0.62 * math.sin(t)))
    poly(pts, col, a)


FONT = {
    'A': ".###.#...##...#######...##...##...#", 'B': "####.#...##...#####.#...##...#####.",
    'C': ".####....#.....#.....#.....#....####", 'D': "####.#...##...##...##...##...#####.",
    'E': "######.....#.....####.#.....#.....#####", 'F': "######.....#.....####.#.....#.....#....",
    'G': ".####....#.....#.####...##...#..###.", 'H': "#...##...##...#######...##...##...#",
    'I': ".###...#....#....#....#....#...###.", 'J': "..###...#....#....#....##..#..##...",
    'K': "#...##..#.#.#..##....#.#..#..#.#...#", 'L': "#.....#.....#.....#.....#.....#####",
    'M': "#...###.###.#.##.#.##...##...##...#", 'N': "#...###..###.#.###..###...##...##...#",
    'O': ".###.#...##...##...##...##...#.###.", 'P': "####.#...##...#####.#.....#.....#....",
    'Q': ".###.#...##...##...##.#.##..#...##.#", 'R': "####.#...##...#####.#.#..#..#.#...#",
    'S': ".#####.....#......###......#.....#####.", 'T': "#####..#....#....#....#....#....#..",
    'U': "#...##...##...##...##...##...#.###.", 'V': "#...##...##...##...#.#.#..#.#...#...",
    'W': "#...##...##...##.#.##.#.###.###...#", 'X': "#...#.#.#...#....#....#...#.#.#...#",
    'Y': "#...##...#.#.#...#....#....#....#..", 'Z': "#####....#...#...#...#...#....#####",
    '0': ".###.#..###.#.###..###...##...#.###.", '1': "..#...##...#.#....#....#....#...###",
    '2': ".###.#...#....#...#...#....#....#####", '3': "#####...#....#...###......#...#####.",
    '4': "...#....##...#.#..#..#####....#....#..", '5': "######.....####......#.....##...#.###.",
    '6': ".###.#.....#.....####.#...##...#.###.", '7': "#####....#...#....#....#....#....#..",
    '8': ".###.#...##...#.###.#...##...#.###.", '9': ".###.#...##...#.####.....#.....#.###.",
    ':': "......##....##..............##....##.....", '.': "............................##....##.",
    "'": "..#...#...#.......................", '!': "..#...#...#...#...#......... ..#....".replace(' ', '.'),
    ' ': "...................................",
}


_ROWS = {
 'A': ".###./#...#/#...#/#####/#...#/#...#/#...#",
 'B': "####./#...#/#...#/####./#...#/#...#/####.",
 'C': ".####/#..../#..../#..../#..../#..../.####",
 'D': "####./#...#/#...#/#...#/#...#/#...#/####.",
 'E': "#####/#..../#..../####./#..../#..../#####",
 'F': "#####/#..../#..../####./#..../#..../#....",
 'G': ".####/#..../#..../#.###/#...#/#...#/.###.",
 'H': "#...#/#...#/#...#/#####/#...#/#...#/#...#",
 'I': ".###./..#../..#../..#../..#../..#../.###.",
 'J': "..###/...#./...#./...#./...#./#..#./.##..",
 'K': "#...#/#..#./#.#../##.../#.#../#..#./#...#",
 'L': "#..../#..../#..../#..../#..../#..../#####",
 'M': "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
 'N': "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
 'O': ".###./#...#/#...#/#...#/#...#/#...#/.###.",
 'P': "####./#...#/#...#/####./#..../#..../#....",
 'Q': ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
 'R': "####./#...#/#...#/####./#.#../#..#./#...#",
 'S': ".####/#..../#..../.###./....#/....#/####.",
 'T': "#####/..#../..#../..#../..#../..#../..#..",
 'U': "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
 'V': "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
 'W': "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
 'X': "#...#/.#.#./..#../..#../..#../.#.#./#...#",
 'Y': "#...#/#...#/.#.#./..#../..#../..#../..#..",
 'Z': "#####/....#/...#./..#../.#.../#..../#####",
 '0': ".###./#..##/#.#.#/##..#/#...#/#...#/.###.",
 '1': "..#../.##../..#../..#../..#../..#../.###.",
 '2': ".###./#...#/....#/...#./..#../.#.../#####",
 '3': "#####/...#./..#../...#./....#/#...#/.###.",
 '4': "...#./..##./.#.#./#..#./#####/...#./...#.",
 '5': "#####/#..../####./....#/....#/#...#/.###.",
 '6': ".###./#..../#..../####./#...#/#...#/.###.",
 '7': "#####/....#/...#./..#../..#../..#../..#..",
 '8': ".###./#...#/#...#/.###./#...#/#...#/.###.",
 '9': ".###./#...#/#...#/.####/....#/....#/.###.",
 ':': "...../.##../.##../...../.##../.##../.....",
 '.': "...../...../...../...../...../.##../.##..",
 "'": "..#../..#../.#.../...../...../...../.....",
 '!': "..#../..#../..#../..#../..#../...../..#..",
 ' ': "...../...../...../...../...../...../.....",
}
FONT = {k: v.replace('/', '') for k, v in _ROWS.items()}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def text(s, cx, cy, scale, col):
    """Draw centred 5x7 bitmap text; scale = px per font cell."""
    x = cx - text_width(s, scale) / 2
    y = cy - 3.5 * scale
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for r in range(7):
            for c in range(5):
                if glyph[r * 5 + c] == '#':
                    rect(x + c * scale, y + r * scale,
                         x + (c + 1) * scale, y + (r + 1) * scale, col)
        x += 6 * scale


# palette
INK = C("#2b1d16")
WALL = C("#f6dfba")
WALL2 = C("#eed3a4")
TABLE = C("#a96a38")
TABLE_D = C("#8a5127")
ORANGE = C("#f08c2e")
ORANGE_D = C("#d96f16")
CREAM = C("#fff3df")
PINK = C("#f6a8b8")
COFFEE = C("#4a2a14")
COFFEE_L = C("#6f4423")
MUG = C("#1f8a9e")
MUG_D = C("#14697a")
RED = C("#d93a2b")
GOLD = C("#ffd23f")
WHITE = C("#ffffff")
GREY = C("#8d99ae")
SHADOW = C("#c99a63")
DOG = C("#b08968")
DOG_D = C("#7f5539")



def paw_print(cx, cy, s, col, a=0.9, rot=0.0):
    ellipse(cx, cy, 16 * s, 13 * s, col, a, rot)
    for dx, dy in ((-20, -14), (-7, -20), (7, -20), (20, -14)):
        ca, sa = math.cos(rot), math.sin(rot)
        ellipse(cx + (dx * ca - dy * sa) * s, cy + (dx * sa + dy * ca) * s,
                7 * s, 9 * s, col, a, rot)


def draw_background():
    rect(0, 0, 1024, 1024, WALL)
    # warm wall gradient bands + tiles
    for i in range(14):
        rect(0, i * 52, 1024, i * 52 + 26, WALL2, 0.35)
    for x in range(0, 1025, 128):
        line(x, 0, x, 700, 3, WALL2, 0.8)
    for y in range(0, 701, 116):
        line(0, y, 1024, y, 3, WALL2, 0.8)
    # window with morning light, top-left behind bubble edge
    rect(36, 196, 196, 420, C("#bfe3ea"))
    rect(36, 196, 196, 420, WHITE, 0.0)
    for i, (x, y, w, h) in enumerate([(36, 196, 160, 14), (36, 406, 160, 14),
                                      (36, 196, 14, 224), (182, 196, 14, 224),
                                      (109, 196, 12, 224), (36, 300, 160, 12)]):
        rect(x, y, x + w, y + h, WHITE)
    ellipse(82, 248, 26, 26, GOLD)
    ellipse(150, 352, 34, 16, WHITE, 0.9)
    ellipse(76, 362, 28, 13, WHITE, 0.9)
    # shelf with jars, top right area under CCTV
    rect(742, 300, 1006, 318, TABLE_D)
    for x, col, h in [(772, RED, 64), (838, MUG, 78), (910, GOLD, 58), (962, C("#7fb069"), 70)]:
        rect(x - 24, 318 - h, x + 24, 318, col)
        rect(x - 26, 318 - h - 12, x + 26, 318 - h, INK)
        ellipse(x, 318 - h / 2, 13, 16, WHITE, 0.55)
    # wall shadow replay: silhouette cat shoving a mug (the truth on the wall)
    sh = C("#b9834f")
    ellipse(612, 430, 92, 78, sh, 0.55)                    # shadow head
    poly([(548, 382), (566, 306), (606, 366)], sh, 0.55)  # ear
    poly([(640, 366), (682, 306), (692, 388)], sh, 0.55)  # ear
    ellipse(596, 580, 96, 104, sh, 0.55)                   # shadow body
    line(660, 520, 806, 452, 44, sh, 0.55)                 # shadow pushing arm
    ellipse(822, 446, 34, 30, sh, 0.55)                    # shadow paw
    # shadow mug tipping away
    poly([(852, 408), (916, 428), (896, 492), (836, 470)], sh, 0.55)
    ring(884, 402, 26, 18, 10, sh, 0.55, rot=0.5)
    for dx, dy in [(936, 452), (958, 478), (930, 500)]:
        ellipse(dx, dy, 9, 13, sh, 0.55)
    # table
    rect(0, 700, 1024, 1024, TABLE)
    rect(0, 700, 1024, 724, C("#c07f45"))
    for y in (790, 872, 954):
        line(0, y, 1024, y, 5, TABLE_D, 0.7)
    for x in range(60, 1024, 190):
        line(x, 724, x - 30, 1024, 4, TABLE_D, 0.45)
    # soft light pool on table
    ellipse(520, 830, 470, 150, C("#e8b06a"), 0.35)



def draw_spill_and_mug():
    # coffee spill: big glossy puddle flowing from mug toward viewer
    blob(760, 848, 205, COFFEE, 1.0, 0.13, 3)
    blob(700, 812, 145, COFFEE_L, 0.85, 0.12, 7)
    blob(880, 918, 122, COFFEE, 1.0, 0.14, 5)
    blob(560, 902, 88, COFFEE, 0.95, 0.12, 9)
    ellipse(742, 826, 96, 20, C("#9a6a3d"), 0.8, rot=-0.08)   # gloss
    ellipse(866, 902, 52, 12, C("#9a6a3d"), 0.7, rot=0.1)
    for x, y, r in [(512, 846, 13), (972, 826, 16), (640, 962, 12),
                    (452, 934, 9), (990, 946, 10), (596, 792, 8)]:
        ellipse(x, y, r, r * 0.62, COFFEE)
    # coffee paw-print trail leading straight from spill to the cat
    paw_print(612, 952, 1.0, COFFEE, 0.95, rot=0.5)
    paw_print(508, 978, 0.92, COFFEE, 0.9, rot=0.9)
    paw_print(402, 952, 0.88, COFFEE, 0.85, rot=0.4)
    paw_print(316, 982, 0.82, COFFEE, 0.8, rot=0.8)

    # tipped mug on its side, mouth facing right, coffee pouring out
    # handle (behind body, up)
    ring(688, 688, 46, 58, 20, MUG_D, rot=0.35)
    ring(688, 688, 46, 58, 9, MUG, rot=0.35)
    # body: tapered cylinder lying down
    poly([(648, 694), (806, 730), (806, 824), (648, 806)], MUG)
    poly([(648, 694), (806, 730), (806, 762), (648, 736)], C("#2aa7bd"))
    # bottom cap (left)
    ellipse(650, 750, 26, 58, MUG_D)
    ellipse(650, 750, 15, 42, C("#0f5566"))
    # mouth rim + dark coffee inside (right)
    ellipse(808, 777, 30, 50, WHITE)
    ellipse(808, 777, 23, 42, COFFEE)
    ellipse(812, 762, 12, 20, COFFEE_L)
    # stripe + paw logo on mug
    poly([(700, 708), (736, 716), (736, 816), (700, 810)], GOLD)
    paw_print(766, 776, 0.62, WHITE, 0.95, rot=1.35)
    # pouring stream from mouth into puddle
    poly([(826, 796), (852, 800), (872, 856), (838, 852)], COFFEE)
    ellipse(856, 862, 26, 10, COFFEE_L)
    # splash droplets mid-air
    for x, y, r in [(858, 742, 9), (884, 772, 7), (846, 716, 6), (902, 812, 8)]:
        ellipse(x, y, r, r * 1.35, COFFEE)


def draw_witness_dog():
    # small shocked dog peeking at right edge, pointing at the cat
    ellipse(948, 636, 86, 92, DOG)                       # body/head mass
    ellipse(902, 560, 30, 62, DOG_D, rot=0.35)           # floppy ear
    ellipse(948, 580, 72, 64, C("#c9a27e"))              # face
    ellipse(948, 618, 40, 30, CREAM)                     # muzzle
    ellipse(948, 602, 17, 12, INK)                       # nose
    ellipse(948, 632, 13, 16, C("#7a2e2e"))              # shocked open mouth
    ellipse(948, 640, 8, 8, PINK)
    for ex in (918, 978):                                # wide eyes, looking left
        ellipse(ex, 566, 19, 23, WHITE)
        ellipse(ex - 7, 568, 9, 12, INK)
        ellipse(ex - 10, 562, 3.5, 4.5, WHITE)
    line(896, 532, 932, 522, 8, DOG_D)                   # raised brows
    line(962, 522, 998, 532, 8, DOG_D)
    # pointing foreleg aimed at the cat / mug
    line(892, 668, 800, 622, 34, DOG)
    ellipse(792, 620, 24, 20, CREAM)
    line(776, 614, 736, 604, 13, CREAM)                  # pointing toe
    line(776, 626, 742, 630, 5, DOG_D)                   # toe separation
    # other paw clutching chest in disbelief
    ellipse(930, 706, 26, 20, CREAM, rot=-0.4)



def draw_cat():
    # tail curling around the left, striped, tip stained with coffee
    ring(196, 792, 118, 62, 52, ORANGE, a0=2.6, a1=6.4)
    ring(196, 792, 118, 62, 52, ORANGE_D, a0=3.4, a1=3.75)
    ring(196, 792, 118, 62, 52, ORANGE_D, a0=4.5, a1=4.85)
    ellipse(310, 846, 34, 24, COFFEE, 0.85, rot=0.3)     # coffee-stained tail tip
    # sitting body
    ellipse(368, 664, 182, 176, ORANGE)
    ellipse(368, 700, 118, 132, CREAM)                   # chest/belly
    ellipse(222, 762, 78, 96, ORANGE, rot=0.35)          # haunch L
    ellipse(516, 762, 78, 96, ORANGE, rot=-0.35)         # haunch R
    for i, y in enumerate((600, 648, 696)):              # body stripes
        ring(368, y, 168 - i * 14, 44, 13, ORANGE_D, a0=0.25, a1=1.15)
        ring(368, y, 168 - i * 14, 44, 13, ORANGE_D, a0=1.99, a1=2.89)
    # left front leg planted primly, paw neat
    line(306, 700, 300, 824, 56, ORANGE)
    ellipse(300, 842, 44, 26, CREAM)
    for dx in (-18, 0, 18):
        line(300 + dx, 826, 300 + dx, 846, 5, ORANGE_D)
    # hind paws
    ellipse(196, 856, 56, 28, CREAM, rot=0.12)
    ellipse(540, 856, 56, 28, CREAM, rot=-0.12)
    paw_print(540, 850, 0.7, COFFEE, 0.55, rot=-0.3)     # coffee on hind paw too
    # THE arm: stretched out, paw still resting on the tipped mug
    line(500, 648, 648, 690, 58, ORANGE)
    line(540, 640, 620, 672, 14, ORANGE_D)               # arm stripe
    ellipse(678, 696, 52, 36, CREAM, rot=0.25)           # paw ON the mug
    ellipse(690, 706, 40, 24, COFFEE, 0.75, rot=0.25)    # soaked in coffee
    for dx in (-26, 0, 26):
        line(678 + dx, 716, 678 + dx, 734, 6, COFFEE)
    # coffee dripping from the guilty paw
    for x, y, r in [(652, 762, 8), (682, 792, 10), (712, 758, 7), (682, 838, 6)]:
        ellipse(x, y, r * 0.75, r * 1.4, COFFEE)

    # ears
    poly([(222, 330), (238, 168), (356, 262)], ORANGE)
    poly([(514, 330), (498, 168), (380, 262)], ORANGE)
    poly([(248, 312), (256, 212), (326, 268)], PINK)
    poly([(488, 312), (480, 212), (410, 268)], PINK)
    # big head
    ellipse(368, 402, 198, 172, ORANGE)
    ellipse(368, 470, 132, 96, CREAM)                    # muzzle/cheeks
    # forehead stripes
    for dx, dy in [(-72, 0), (-36, -14), (0, -20), (36, -14), (72, 0)]:
        line(368 + dx, 248 + abs(dx) * 0.35, 368 + dx * 0.82, 300 + dy, 15, ORANGE_D)
    for sx in (-1, 1):                                   # cheek stripes
        line(368 + sx * 182, 420, 368 + sx * 132, 436, 13, ORANGE_D)
        line(368 + sx * 176, 472, 368 + sx * 128, 478, 13, ORANGE_D)
    # huge innocent eyes, pupils slid up-left, away from the mug
    for ex in (292, 444):
        ellipse(ex, 404, 52, 62, WHITE)
        ellipse(ex - 20, 380, 27, 34, C("#2e7d4f"))
        ellipse(ex - 22, 378, 14, 20, INK)
        ellipse(ex - 30, 364, 8, 10, WHITE)
        ellipse(ex - 10, 392, 4.5, 5.5, WHITE)
        ring(ex, 404, 52, 62, 7, INK, a0=3.35, a1=6.05)  # upper lash line
    # raised innocent brows
    ring(292, 330, 46, 26, 9, ORANGE_D, a0=3.5, a1=5.9)
    ring(444, 330, 46, 26, 9, ORANGE_D, a0=3.5, a1=5.9)
    # nose + tiny prim smile
    poly([(350, 470), (386, 470), (368, 492)], PINK)
    ring(348, 492, 22, 16, 7, INK, a0=0.15, a1=2.6)
    ring(388, 492, 22, 16, 7, INK, a0=0.55, a1=3.0)
    ellipse(368, 532, 10, 14, COFFEE, 0.9)               # coffee drop on chin
    # blush
    ellipse(238, 478, 36, 20, PINK, 0.65)
    ellipse(498, 478, 36, 20, PINK, 0.65)
    # whiskers
    for sx in (-1, 1):
        for dy, tilt in [(-16, -26), (2, 0), (20, 26)]:
            line(368 + sx * 92, 478 + dy, 368 + sx * 232, 478 + dy + tilt, 5, WHITE, 0.95)
    # tilted halo, selling the act
    ring(368, 196, 104, 28, 17, GOLD, rot=-0.13)
    ring(368, 196, 104, 28, 6, C("#fff3b0"), rot=-0.13)
    for x, y in [(238, 168), (500, 150), (452, 226)]:
        poly([(x, y - 18), (x + 6, y - 6), (x + 18, y), (x + 6, y + 6),
              (x, y + 18), (x - 6, y + 6), (x - 18, y), (x - 6, y - 6)], GOLD)



def draw_caption_and_cctv():
    # speech bubble: the specific denial
    ellipse(298, 96, 276, 74, WHITE)
    ring(298, 96, 276, 74, 8, INK)
    poly([(416, 154), (466, 150), (444, 220)], WHITE)   # tail toward cat
    line(416, 154, 444, 220, 7, INK)
    line(466, 150, 444, 220, 7, INK)
    text("GRAVITY DID IT.", 300, 80, 5.25, INK)
    text("I WAS NEVER HERE.", 300, 130, 4.2, C("#7a5a44"))
    # CCTV banner top-right
    rect(652, 22, 1002, 88, INK)
    ellipse(680, 55, 12, 12, RED)
    text("REC", 728, 55, 4.4, WHITE)
    text("KITCHEN CAM", 886, 42, 3.0, WHITE)
    text("07:42:13", 886, 70, 3.5, GOLD)
    # camera glyph corner brackets
    for x, y, dx, dy in [(24, 24, 1, 1), (1000, 24, -1, 1),
                         (24, 1000, 1, -1), (1000, 1000, -1, -1)]:
        line(x, y, x + dx * 54, y, 9, INK, 0.55)
        line(x, y, x, y + dy * 54, 9, INK, 0.55)


def save_png(path):
    # box-downsample SSxSS -> 1024x1024
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += px[i]
                    g += px[i + 1]
                    b += px[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw_background()
    draw_spill_and_mug()
    draw_witness_dog()
    draw_cat()          # cat arm/paw drawn over the mug it is "not" touching
    draw_caption_and_cctv()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    size = save_png(out)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
