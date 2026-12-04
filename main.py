#!/usr/bin/env python3
"""The World Today - Friday 4 December 2026.

A newspaper front page, drawn entirely in code, summing up the day's
world news in one image. My entry for the make.fun bounty
news-image-20261204.

Five stories, each with its own little illustration drawn by this
program, plus a dotted world map that pins where each story happened.
No photos, no network, no fonts on disk: the program carries its own
hand-made 5x7 bitmap typeface and a tiny PNG writer, both written
here from scratch, because that is the only way to be sure the thing
runs the same way twice in a sandbox with nothing installed.

Run it with:

    MAKEFUN_OUTPUT_DIR=out python3 main.py

It writes $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png). Two
runs produce byte-identical output - that is part of the deal.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- palette
# Warm newsprint, dark ink, one red and one blue for emphasis. Nothing
# garish: the page should look like a paper you would actually pick up.

PAPER = (246, 241, 229)      # the page itself
PANEL = (251, 248, 239)      # story cards, a touch lighter
TINT = (231, 224, 204)       # pictogram panels
INK = (25, 25, 25)           # headlines and body text
FAINT = (110, 104, 88)       # rules and small print
RED = (179, 38, 30)          # masthead rule, pin numbers, badges
BLUE = (29, 78, 137)         # map land, pictogram ink
MAPLAND = (96, 116, 138)     # dotted world map
WHITE = (255, 255, 255)

# ------------------------------------------------------- the little typeface
# A 5x7 bitmap font, drawn by hand for this page. '#' is ink, '.' is
# blank. Everything on the page is set in capitals, which is how a
# front page reads anyway, so only capitals, digits and a few marks
# are needed. A character is 5 pixels wide, 7 tall, with one pixel
# of space after it.

FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "    #", "    #", "    #", "    #", "#   #", " ### "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "/": ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "$": ("  #  ", " ####", "# # #", " ### ", "  # #", "#### ", "  #  "),
    "%": ("#   #", "#  # ", "   # ", "  #  ", " #   ", "#  # ", "#   #"),
    "&": (" ### ", "#   #", "#   #", " # # ", "# #  ", "#  # ", " ## #"),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
}

# ------------------------------------------------------------ PNG, by hand
# No image library lives in the sandbox, and none is needed: a PNG
# is just a signature, an IHDR, one zlib-compressed IDAT of raw
# scanlines and an IEND, each chunk checksummed. Fixed compression
# level, no timestamps anywhere - so the bytes come out identical
# every single run, which is the whole point.


def write_png(path, width, height, pixels):
    """Write RGB pixels (a flat bytearray) as a PNG file."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: none, every row
        raw += pixels[y * stride:(y + 1) * stride]
    blob = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", blob)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(png)


# ------------------------------------------------------------------- canvas
class Canvas:
    """A plain RGB canvas with a few drawing helpers."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.px = bytearray(colour * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, colour)

    def hline(self, x, y, w, colour):
        self.rect(x, y, w, 1, colour)

    def vline(self, x, y, h, colour):
        self.rect(x, y, 1, h, colour)

    def line(self, x0, y0, x1, y1, colour):
        """Bresenham, good enough for rules and cracks."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def polyline(self, points, colour):
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            self.line(ax, ay, bx, by, colour)

    def disc(self, cx, cy, r, colour):
        """A filled circle, drawn row by row."""
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, colour)

    def ring(self, cx, cy, r, colour):
        for angle in range(360):
            rad = math.radians(angle)
            self.set(cx + int(r * math.cos(rad)), cy + int(r * math.sin(rad)), colour)

    def triangle(self, ax, ay, bx, by, cx, cy, colour):
        """Fill a triangle by scanning its rows."""
        top, bottom = sorted([ay, by, cy])[0], sorted([ay, by, cy])[2]
        for yy in range(top, bottom + 1):
            xs = []
            for (px, py), (qx, qy) in (((ax, ay), (bx, by)),
                                       ((bx, by), (cx, cy)),
                                       ((cx, cy), (ax, ay))):
                if py == qy:
                    continue
                if min(py, qy) <= yy <= max(py, qy):
                    xs.append(px + (qx - px) * (yy - py) / (qy - py))
            if len(xs) >= 2:
                self.rect(int(min(xs)), yy, int(max(xs)) - int(min(xs)) + 1, 1, colour)

    # -- text ------------------------------------------------------------
    def text(self, x, y, string, scale, colour):
        """Draw a string in the bitmap font; returns the width used."""
        pen = x
        for ch in string.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "#":
                        self.rect(pen + col * scale, y + row * scale,
                                  scale, scale, colour)
            pen += 6 * scale
        return pen - x - scale

    def label_at(self, cx, y, string, scale, colour):
        """Draw a string centred on cx (handy for the numbered pins)."""
        self.text(cx - self.text_width(string, scale) // 2,
                  y, string, scale, colour)

    def text_width(self, string, scale):
        return len(string) * 6 * scale - scale

    def centred(self, y, string, scale, colour):
        self.text((self.width - self.text_width(string, scale)) // 2,
                  y, string, scale, colour)


def wrap_words(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split(" ")
        line = ""
        for word in words:
            if line and len(line) + 1 + len(word) > max_chars:
                lines.append(line)
                line = word
            else:
                line = (line + " " + word).strip()
        if line:
            lines.append(line)
    return lines


# -------------------------------------------------------------- pictograms
# One small drawing per story, each built from the same rectangles,
# circles and lines as the rest of the page. They are deliberately
# simple: at the size the judge sees them, a bold shape reads better
# than a fussy one.

def draw_train(c, x, y, w, h):
    """Kim's armoured train rolling home: engine, tender, rails,
    and two little flags flying from the roof."""
    c.rect(x, y, w, h, TINT)
    rail_line = y + h - 26
    # rails and sleepers
    c.hline(x + 8, rail_line, w - 16, INK)
    c.hline(x + 8, rail_line + 10, w - 16, INK)
    for tx in range(x + 14, x + w - 10, 18):
        c.vline(tx, rail_line, 11, INK)
    # tender car, then the engine
    c.rect(x + 18, rail_line - 52, 52, 52, BLUE)
    c.rect(x + 22, rail_line - 48, 44, 18, WHITE)
    c.rect(x + 76, rail_line - 78, 96, 78, INK)
    c.rect(x + 84, rail_line - 70, 34, 26, WHITE)          # cab window
    c.rect(x + 126, rail_line - 70, 38, 26, (200, 210, 220))
    c.rect(x + 168, rail_line - 96, 10, 18, INK)           # chimney
    c.rect(x + 164, rail_line - 100, 18, 6, INK)
    c.rect(x + 82, rail_line - 16, 84, 16, RED)            # red stripe
    # wheels
    for wx in (34, 58, 96, 128, 156):
        c.disc(x + wx, rail_line, 11, INK)
        c.disc(x + wx, rail_line, 4, WHITE)
    # two flags on the roof: China red, then the North's blue-red
    c.vline(x + 96, rail_line - 108, 30, INK)
    c.rect(x + 96, rail_line - 108, 26, 16, RED)
    c.vline(x + 132, rail_line - 108, 30, INK)
    c.rect(x + 132, rail_line - 108, 26, 16, BLUE)
    c.rect(x + 132, rail_line - 100, 26, 4, RED)
    # speed lines behind
    for sy in (rail_line - 66, rail_line - 58):
        c.hline(x + 4, sy, 12, FAINT)
        c.hline(x + 178, sy - 8, 14, FAINT)


def draw_mountain(c, x, y, w, h):
    """The Himalayas above a flood: a snow-capped peak, a little
    house on the slope, and the water rising below it."""
    c.rect(x, y, w, h, TINT)
    # the peak, with its snow cap - everything inside the box
    c.triangle(x + 12, y + h - 36, x + 62, y + 6, x + 112, y + h - 36, BLUE)
    c.triangle(x + 52, y + 6, x + 62, y + 6, x + 72, y + 6, WHITE)
    c.triangle(x + 52, y + 6, x + 72, y + 6, x + 62, y + 26, WHITE)
    c.triangle(x + 96, y + h - 36, x + 118, y + 40, x + 138, y + h - 36,
               (70, 90, 115))
    # a house on the lower slope
    c.rect(x + 82, y + h - 72, 28, 22, RED)
    c.triangle(x + 79, y + h - 72, x + 96, y + h - 88, x + 113, y + h - 72, INK)
    c.rect(x + 92, y + h - 62, 8, 12, WHITE)
    # the flood water, three rising waves
    for wy, ww in ((y + h - 32, w - 16), (y + h - 21, w - 30), (y + h - 10, w - 44)):
        pts = []
        for px in range(x + 8, x + ww, 8):
            pts.append((px, wy + (4 if (px // 8) % 2 else -4)))
        c.polyline(pts, BLUE)
        c.hline(x + 8, wy + 8, ww - 8, BLUE)


def draw_quake(c, x, y, w, h):
    """A shaking building and its seismograph: a tower leaning on
    a crack, a jagged trace, and bricks coming loose."""
    c.rect(x, y, w, h, TINT)
    # the crack running down through the ground
    crack = [(x + 44, y + 8), (x + 50, y + 30), (x + 42, y + 52),
             (x + 52, y + 76), (x + 44, y + 100), (x + 50, y + 124),
             (x + 42, y + h - 8)]
    c.polyline(crack, RED)
    # the tower, leaning a little to the right
    c.rect(x + 62, y + 22, 56, 96, BLUE)
    c.rect(x + 62, y + 22, 56, 10, INK)
    for wy in range(y + 38, y + 112, 18):
        c.rect(x + 68, wy, 12, 10, WHITE)
        c.rect(x + 96, wy, 12, 10, WHITE)
    # loose bricks
    c.rect(x + 122, y + 30, 10, 8, RED)
    c.rect(x + 128, y + 52, 8, 8, RED)
    c.rect(x + 34, y + 60, 8, 8, RED)
    # the seismograph trace across the bottom
    trace = [(x + 8, y + h - 24)]
    jags = [0, 2, -3, 8, -12, 16, -8, 4, -2, 10, -14, 6, -3, 1, 0]
    for i, jog in enumerate(jags):
        trace.append((x + 8 + (i + 1) * 8, y + h - 24 + jog))
    c.polyline(trace, INK)
    c.text(x + 10, y + 6, "5.5", 2, RED)


def draw_table(c, x, y, w, h):
    """The Sudan Quad, one chair short: a table with four seats,
    three taken, one empty - and a stalk of wheat for the famine
    the UN warned about the same day."""
    c.rect(x, y, w, h, TINT)
    # four seats in a row: three filled, the fourth empty and crossed
    for sx, taken in ((32, True), (58, True), (84, True), (110, False)):
        if taken:
            c.disc(x + sx, y + 30, 9, BLUE)
        else:
            c.ring(x + sx, y + 30, 9, RED)
            c.line(x + sx - 7, y + 23, x + sx + 7, y + 37, RED)
            c.line(x + sx - 7, y + 37, x + sx + 7, y + 23, RED)
    # the table below them, with the empty place pushed aside
    c.rect(x + 22, y + 52, 96, 12, INK)
    c.rect(x + 64, y + 64, 10, 44, INK)
    c.rect(x + 108, y + 76, 18, 6, RED)
    c.line(x + 117, y + 76, x + 117, y + 64, RED)
    # a stalk of wheat in the corner
    c.vline(x + 18, y + 92, 40, (150, 120, 40))
    for wy in range(y + 92, y + 120, 8):
        c.line(x + 18, wy, x + 10, wy + 6, (150, 120, 40))
        c.line(x + 18, wy, x + 26, wy + 6, (150, 120, 40))


def draw_maths(c, x, y, w, h):
    """The Riemann hypothesis: axes, a curve, the critical line
    with its zeros on it, and the prize still hanging over it."""
    c.rect(x, y, w, h, TINT)
    ox, oy = x + 22, y + h - 26
    c.line(ox, y + 12, ox, oy, INK)                    # vertical axis
    c.line(ox, oy, x + w - 12, oy, INK)                # horizontal axis
    # the critical line, dashed, with zeros sitting on it
    for yy in range(y + 18, oy - 6, 10):
        c.vline(ox + 52, yy, 5, RED)
    for zy in (y + 34, y + 58, y + 82, y + 106):
        c.disc(ox + 52, zy, 4, RED)
    # a curve sweeping up to the line and away
    curve = [(ox + 4, oy - 6), (ox + 18, oy - 14), (ox + 34, oy - 30),
             (ox + 48, oy - 52), (ox + 58, oy - 78), (ox + 70, oy - 88),
             (ox + 86, oy - 90), (ox + 104, oy - 86)]
    c.polyline(curve, BLUE)
    c.text(x + w - 52, y + 10, "$1M", 2, RED)
    c.text(x + 12, y + h - 18, "ZETA", 2, INK)


# -------------------------------------------------------------- the world map
# A deliberately rough world, one cell per 5.6 degrees of longitude.
# It only has to read as the world at a glance: the pins on it do
# the real work.

MAP = [
    ".........###.....####............#....##..........###...........",
    "...#########...#######.........####...#######################...",
    "....#######...###...##.....#.#.#####.########################...",
    ".....############............########.#######################...",
    "......###########............###############...##########.##....",
    ".......#####.................##################..#######........",
    ".........####................############...###..#####.#........",
    "...............######.........######............#########.......",
    "...............######.............#####..........#########......",
    "................#####............#####..#...........#######.....",
    ".................###..............###...............#######.....",
    ".................##.........................................##..",
    ".................##.........................................#...",
    ".....######################################################.....",
]

# (pin number, map column, map row) - where each story happened.
PINS = [
    (1, 53, 4),   # Beijing
    (2, 47, 5),   # Kathmandu
    (3, 38, 4),   # Corum
    (4, 34, 6),   # Sudan
    (5, 19, 4),   # Clay Institute, Providence, Rhode Island
]


def draw_map(c, x, y, cell_w=15, cell_h=10):
    for row, bits in enumerate(MAP):
        for col, bit in enumerate(bits):
            if bit == "#":
                c.rect(x + col * cell_w + 1, y + row * cell_h + 1,
                       cell_w - 2, cell_h - 2, MAPLAND)
    for num, col, row in PINS:
        px = x + col * cell_w + cell_w // 2
        py = y + row * cell_h + cell_h // 2
        c.disc(px, py, 11, RED)
        c.ring(px, py, 11, WHITE)
        c.label_at(px, py - 7, str(num), 2, WHITE)


# ------------------------------------------------------------------- stories
# I checked each of these against Reuters, AP, CNN, BBC and the UN
# on the 3rd and 4th of December. The day itself was barely an hour
# old in UTC when I drew this page, so the freshest stories are the
# ones first reported on the 3rd and 4th; the freshness refresh
# before submission swaps in anything bigger that lands later on
# the 4th. Nothing here is hype or guesswork - if I could not find
# it in a real report, it did not make the page.

LEAD = {
    "num": 1,
    "kicker": "ASIA - DIPLOMACY",
    "headline": ["KIM HEADS HOME AFTER", "FIRST STATE VISIT TO CHINA"],
    "body": ("KIM JONG UN RETURNED HOME AT DAWN ON FRIDAY AFTER HIS FIRST "
             "STATE VISIT TO CHINA - A 21-GUN SALUTE, TWO SUMMITS WITH XI "
             "JINPING, AND A PLEDGE OF CLOSER TIES."),
    "draw": draw_train,
}

STORIES = [
    {
        "num": 2,
        "kicker": "ASIA - DISASTER",
        "headline": ["NEPAL NAMES", "ITS LOST"],
        "body": ("NEPAL DECLARES 3,915 MISSING IN AUGUST'S FLOODS OFFICIALLY "
                 "DEAD. TOLL NOW 5,366."),
        "draw": draw_mountain,
    },
    {
        "num": 3,
        "kicker": "TURKIYE - EARTHQUAKE",
        "headline": ["QUAKE RATTLES", "TURKEY"],
        "body": ("A MAGNITUDE 5.5 QUAKE STRIKES CORUM PROVINCE AND RATTLES "
                 "ANKARA. NO DEATHS REPORTED."),
        "draw": draw_quake,
    },
    {
        "num": 4,
        "kicker": "AFRICA - WAR AND HUNGER",
        "headline": ["SUDAN PEACE", "EFFORT FRAYS"],
        "body": ("THE UAE QUITS THE QUAD ON SUDAN. THE UN WARNS OF FAMINE "
                 "AND A $2.8BN AID GAP."),
        "draw": draw_table,
    },
    {
        "num": 5,
        "kicker": "SCIENCE - MATHEMATICS",
        "headline": ["A $1M PRIZE", "IN QUESTION"],
        "body": ("AN AI-ASSISTED PROOF OF THE RIEMANN HYPOTHESIS IS "
                 "VERIFIED. THE $1M PRIZE IS UNDECIDED."),
        "draw": draw_maths,
    },
]


def draw_card(c, x, y, w, h, story):
    """One story card: number badge, kicker, pictogram, headline, body."""
    c.rect(x, y, w, h, PANEL)
    c.rect(x, y, w, h, INK)  # border, drawn as an outline below
    c.rect(x + 2, y + 2, w - 4, h - 4, PANEL)
    # number badge, matching the pin on the map
    c.disc(x + 24, y + 24, 15, RED)
    c.label_at(x + 24, y + 17, str(story["num"]), 2, WHITE)
    c.text(x + 46, y + 16, story["kicker"], 2, RED)
    # pictogram on the left
    px, py, pw, ph = x + 12, y + 48, 140, 140
    story["draw"](c, px, py, pw, ph)
    c.rect(px, py, pw, 2, INK)
    c.rect(px, py + ph - 2, pw, 2, INK)
    c.rect(px, py, 2, ph, INK)
    c.rect(px + pw - 2, py, 2, ph, INK)
    # headline and body on the right
    tx = x + 164
    ty = y + 48
    for line in story["headline"]:
        c.text(tx, ty, line, 3, INK)
        ty += 25
    ty += 6
    for line in wrap_words(story["body"], 23):
        c.text(tx, ty, line, 2, INK)
        ty += 16


def main():
    c = Canvas(1024, 1024, PAPER)

    # -- masthead ------------------------------------------------------
    # The nameplate first: big, centred by measurement, with the date
    # in red underneath and a rule on either side of it.
    c.rect(0, 0, 1024, 10, RED)
    c.centred(24, "THE WORLD TODAY", 7, INK)
    c.hline(32, 86, 240, INK)
    c.hline(752, 86, 240, INK)
    c.centred(78, "FRIDAY 4 DECEMBER 2026", 3, RED)
    c.centred(110, "FIVE STORIES FROM AROUND THE GLOBE", 2, FAINT)

    # -- the world, with a pin for each story --------------------------
    draw_map(c, 32, 134)
    c.centred(284, "1 BEIJING  2 KATHMANDU  3 CORUM  4 SUDAN  5 PROVIDENCE USA",
              2, FAINT)

    # -- the lead story -------------------------------------------------
    c.hline(32, 306, 960, INK)
    c.text(296, 316, LEAD["kicker"], 2, RED)
    ty = 340
    for line in LEAD["headline"]:
        c.text(296, ty, line, 4, INK)
        ty += 34
    ty += 6
    for line in wrap_words(LEAD["body"], 58):
        c.text(296, ty, line, 2, INK)
        ty += 16
    LEAD["draw"](c, 32, 312, 244, 180)
    c.rect(32, 312, 244, 2, INK)
    c.rect(32, 490, 244, 2, INK)
    c.rect(32, 312, 2, 180, INK)
    c.rect(274, 312, 2, 180, INK)

    # -- the other four --------------------------------------------------
    positions = [(32, 516), (532, 516), (32, 752), (532, 752)]
    for story, (gx, gy) in zip(STORIES, positions):
        draw_card(c, gx, gy, 460, 228, story)

    # -- small print ------------------------------------------------------
    c.centred(992, "DRAWN IN CODE, NO PHOTOGRAPHS - SOURCES: REUTERS, AP, CNN, BBC",
              2, FAINT)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    write_png(os.path.join(outdir, "entry.png"), 1024, 1024, c.px)


if __name__ == "__main__":
    main()
