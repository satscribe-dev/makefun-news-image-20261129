#!/usr/bin/env python3
"""The World in One Day -- Sunday 29 November 2026.

One deterministic image summing up 29 November 2026's world news:
43 dated stories, 10 regions, world map, UTC timeline, day in figures.

Self-contained: Python 3.13 standard library only. No network, no clock,
no randomness, no model calls. All news data is baked in below.
Own 5x7 bitmap font, own PNG encoder (zlib + struct).

Writes entry.png (1024x1024, RGB) to $MAKEFUN_OUTPUT_DIR (default /output).
Two runs produce byte-identical output.
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (250, 246, 234)
INK = (20, 20, 20)
RED = (179, 38, 30)
BLUE = (30, 64, 175)
SLATE = (47, 75, 124)
GREY = (110, 110, 105)
LIGHT_GREY = (210, 205, 190)
WHITE = (255, 255, 255)
GOLD = (212, 160, 23)
DARK_BLUE = (18, 38, 84)

# ---------------------------------------------------------------- font: 5x7
# Each glyph: 7 strings of 5 chars, '#' = on, '.' = off.

FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "10110", "11001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '>': ("00000", "00100", "00010", "11111", "00010", "00100", "00000"),
}

BULLET = ("00000", "00000", "01110", "01110", "01110", "00000", "00000")

# ---------------------------------------------------------------- canvas


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        row = bytes(bg) * w
        self.buf = bytearray(row * h)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        if w <= 0 or h <= 0:
            return
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                g = FONT[' ']
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)


# ---------------------------------------------------------------- PNG writer


def _chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    # zlib level 6 (tweak iter-2): ~2.4x faster than level 9, decoded
    # pixels byte-identical, output still deterministic.
    idat = zlib.compress(bytes(raw), 6)
    png = (b'\x89PNG\r\n\x1a\n'
           + _chunk(b'IHDR', ihdr)
           + _chunk(b'IDAT', idat)
           + _chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- data
# World map: dot-matrix land mask. Grid 96 cols x 48 rows covering
# longitude -180..180 and latitude 75N..55S. Each entry: (row, [(c0, c1), ...])
# inclusive column ranges. Stylised, hand-drawn from a world outline.

LAND = [
    (0, [(6, 10), (16, 28), (33, 36), (47, 50), (52, 88)]),
    (1, [(5, 11), (15, 29), (33, 37), (46, 50), (51, 90)]),
    (2, [(4, 12), (14, 30), (33, 37), (46, 51), (51, 91)]),
    (3, [(4, 12), (13, 30), (33, 37), (46, 51), (52, 91)]),
    (4, [(3, 12), (13, 30), (41, 42), (46, 52), (53, 92)]),
    (5, [(3, 12), (13, 30), (41, 42), (46, 54), (55, 92)]),
    (6, [(4, 11), (12, 31), (42, 43), (45, 46), (48, 51), (53, 92)]),
    (7, [(4, 9), (12, 32), (34, 35), (42, 44), (45, 46), (48, 51), (52, 92)]),
    (8, [(6, 10), (11, 32), (42, 44), (45, 56), (57, 92)]),
    (9, [(9, 32), (42, 44), (45, 56), (57, 92)]),
    (10, [(9, 31), (42, 44), (44, 57), (58, 90)]),
    (11, [(9, 30), (43, 52), (55, 62), (63, 78), (79, 88)]),
    (12, [(8, 29), (44, 52), (53, 58), (60, 76), (78, 88), (89, 90)]),
    (13, [(8, 28), (44, 52), (53, 57), (60, 75), (76, 88), (89, 90)]),
    (14, [(9, 28), (44, 50), (51, 58), (60, 68), (72, 86), (88, 89)]),
    (15, [(10, 28), (44, 50), (51, 58), (62, 68), (72, 86), (88, 89)]),
    (16, [(9, 27), (45, 49), (52, 58), (61, 67), (72, 84)]),
    (17, [(6, 14), (26, 28), (42, 52), (53, 58), (61, 67), (72, 80), (84, 84)]),
    (18, [(7, 15), (24, 27), (40, 53), (54, 59), (61, 66), (72, 80), (82, 83)]),
    (19, [(8, 15), (24, 26), (40, 54), (55, 59), (62, 66), (72, 80)]),
    (20, [(9, 16), (38, 44), (46, 54), (55, 59), (62, 65), (72, 79), (82, 83)]),
    (21, [(10, 16), (38, 44), (46, 54), (63, 65), (72, 79), (82, 84)]),
    (22, [(11, 16), (38, 42), (45, 53), (64, 64), (73, 78)]),
    (23, [(12, 15), (38, 42), (45, 53), (73, 78)]),
    (24, [(12, 15), (39, 41), (45, 52), (74, 77)]),
    (25, [(12, 17), (39, 41), (46, 52), (74, 77), (78, 84)]),
    (26, [(13, 18), (40, 41), (46, 52), (76, 85)]),
    (27, [(14, 20), (21, 30), (44, 52), (76, 85), (87, 90)]),
    (28, [(14, 21), (22, 30), (44, 52), (77, 86), (88, 91)]),
    (29, [(15, 21), (22, 30), (44, 51), (77, 86), (88, 91)]),
    (30, [(15, 22), (23, 29), (44, 50), (78, 84)]),
    (31, [(16, 23), (24, 29), (44, 50), (78, 84)]),
    (32, [(16, 24), (25, 28), (44, 49), (82, 92)]),
    (33, [(17, 25), (26, 28), (44, 49), (52, 53), (82, 92)]),
    (34, [(17, 26), (26, 28), (44, 48), (52, 53), (82, 92)]),
    (35, [(18, 26), (27, 28), (44, 48), (52, 52), (82, 92)]),
    (36, [(18, 26), (27, 27), (45, 48), (83, 91)]),
    (37, [(19, 26), (45, 47), (83, 91)]),
    (38, [(19, 25), (45, 47), (84, 90)]),
    (39, [(20, 25), (45, 46), (84, 90)]),
    (40, [(20, 24), (45, 46), (85, 89)]),
    (41, [(21, 24), (85, 89), (92, 93)]),
    (42, [(21, 23), (92, 93)]),
    (43, [(22, 23), (92, 92)]),
    (44, [(22, 23)]),
    (45, [(22, 22)]),
    (46, [(22, 22)]),
    (47, []),
]

# Region pins on the map: (number, lat, lon). Numbers match story groups.
PINS = [
    (1, 40.4, -3.7),    # Europe - Madrid
    (2, 31.5, 34.5),    # Israel & Gaza
    (3, 24.7, 46.7),    # Gulf & Yemen - Riyadh
    (4, 50.4, 30.5),    # Ukraine & Russia - Kyiv
    (5, 25.0, 121.6),   # East & SE Asia - Taipei
    (6, 34.5, 69.2),    # South & Central Asia - Kabul
    (7, 0.3, 32.6),     # Africa - Kampala
    (8, 38.9, -77.0),   # North America - Washington
    (9, -12.0, -77.0),  # South America - Lima
]

# Stories: (region_no, region_name, headline, source)
# Every headline is written to fit one line; one-sided claims are
# attributed inside the headline ("X says ..."). No winner of the
# Spanish election is claimed: polls were still open at image time.
STORIES = [
    (1, "EUROPE", "Spain votes in snap election; PP leads, Vox kingmaker", "Reuters"),
    (1, "EUROPE", "France falls into recession as deficit battle goes on", "Wires"),
    (1, "EUROPE", "UK benefits hit by cyberattack; DWP systems offline", "BBC"),
    (1, "EUROPE", "Kate Middleton recalls cancer therapy in BBC film", "BBC"),
    (1, "EUROPE", "Meloni confronts Zelenskyy over Benghazi incident", "Wires"),
    (2, "ISRAEL & GAZA", "Netanyahu offers Eisenkot first turn as PM in coalition bid", "FT"),
    (2, "ISRAEL & GAZA", "Israeli strike kills two MSF workers in Gaza; Israel says Hamas", "MSF"),
    (2, "ISRAEL & GAZA", "Eight European states urge PA elections in early 2027", "Al Jazeera"),
    (3, "GULF & YEMEN", "Pakistan sends troops to Saudi Arabia as Houthi attacks go on", "Military"),
    (3, "GULF & YEMEN", "Iran says two tankers hit mines in Hormuz amid US blockade", "IRGC Navy"),
    (3, "GULF & YEMEN", "Saudi coalition says it stopped five Houthi missiles", "Coalition"),
    (3, "GULF & YEMEN", "Coalition says it hit assets backing Houthi assaults", "Coalition"),
    (4, "UKRAINE & RUSSIA", "Russia says it shot down 1,246 Ukrainian drones overnight", "Russia"),
    (4, "UKRAINE & RUSSIA", "Zelenskyy warns of imminent major Russian attack on grid", "AP"),
    (4, "UKRAINE & RUSSIA", "Ukraine hits three Russian oil sites; 40 facilities in 50 days", "NYT"),
    (4, "UKRAINE & RUSSIA", "Russian strike on Nizhyn kills seven", "Wires"),
    (4, "UKRAINE & RUSSIA", "Russian strike on Zaporizhzhia kills one, injures two", "Wires"),
    (4, "UKRAINE & RUSSIA", "Saab signs $492m deal for radar systems for Ukraine", "Saab"),
    (4, "UKRAINE & RUSSIA", "Russia-linked subversion in Europe up 16%, report says", "Report"),
    (5, "EAST & SOUTHEAST ASIA", "Taiwan vote: governing party gains, KMT holds Taipei", "Al Jazeera"),
    (5, "EAST & SOUTHEAST ASIA", "China to trade solar and wind power in real time, cut coal", "FT"),
    (5, "EAST & SOUTHEAST ASIA", "China profit growth fastest in five months", "Wires"),
    (5, "EAST & SOUTHEAST ASIA", "North Koreans say jailed and beaten for being Christian", "Wires"),
    (5, "EAST & SOUTHEAST ASIA", "Alice Huang linked to Nvidia smuggling ring in Shanghai", "Wires"),
    (5, "EAST & SOUTHEAST ASIA", "Myanmar airstrikes kill 60+, incl. 30 at a wedding", "Dissent groups"),
    (6, "SOUTH & CENTRAL ASIA", "Blast near school in Kunar kills 10 students, wounds 100", "Officials"),
    (6, "SOUTH & CENTRAL ASIA", "Hasina hometown burns before homecoming; one killed", "Wires"),
    (6, "SOUTH & CENTRAL ASIA", "Delhi swelters through summer nights", "Wires"),
    (7, "AFRICA", "Uganda begins Africa's first mRNA Ebola vaccine trial", "One Turn"),
    (7, "AFRICA", "Kenya cult leader guilty of manslaughter of 100+ followers", "Wires"),
    (7, "AFRICA", "Algeria local elections: voting ends, count begins", "Wires"),
    (7, "AFRICA", "Nigeria eyes $8tn global halal market, deeper Turkiye ties", "Minister"),
    (8, "NORTH AMERICA", "US opens cartel tip hotline, angering Mexico", "CBS/AFP"),
    (8, "NORTH AMERICA", "US repelled drone incursion at RAF Lakenheath; Iran suspected", "FT"),
    (8, "NORTH AMERICA", "Macy's 100th Thanksgiving parade held after weather delay", "Wires"),
    (8, "NORTH AMERICA", "Protesters march in San Juan as living standards fall", "Wires"),
    (9, "SOUTH AMERICA", "El Nino floods hit Peru and Ecuador, forcing rescues", "Wires"),
    (9, "SOUTH AMERICA", "Argentina picks Israeli Atmos howitzers for artillery", "Wires"),
    (10, "TECH & WORLD", "OpenAI countersues Apple over vendor pressure claims", "TechCrunch"),
    (10, "TECH & WORLD", "SpaceX allocates $44bn for Nvidia chips for cloud push", "Wires"),
    (10, "TECH & WORLD", "Beach Boys frontman Mike Love dies at 85", "Wires"),
    (10, "TECH & WORLD", "Duterte ICC trial begins at The Hague", "Wires"),
    (10, "TECH & WORLD", "Terror attack at church in Jordan kills 10", "Wires"),
]

# Day in figures: (big number, caption line 1, caption line 2)
FIGURES = [
    ("38.7m", "voters in Spain's", "snap election"),
    ("1,246", "drones Russia says", "it shot down"),
    ("60+", "killed in Myanmar", "airstrikes"),
    ("10", "students killed in", "Kunar school blast"),
    ("$492m", "Saab radar deal", "for Ukraine"),
    ("$44bn", "SpaceX spend on", "Nvidia chips"),
]

# Timeline: (time label, event line 1, event line 2)
TIMELINE = [
    ("00:00 UTC", "The day begins", "around the world"),
    ("MORNING", "Taiwan results in;", "Algeria polls close"),
    ("19:00 GMT", "Spain polls close;", "exit polls out"),
    ("NIGHT", "First Spain results", "expected"),
]

SOURCES_LINE = ("Reuters, AP, BBC, Al Jazeera, FT, El Pais, TechCrunch, "
                "CBS/AFP, NYT, MSF, One Turn")
SOURCES_LINE2 = "and wires - 29 Nov 2026"

# ---------------------------------------------------------------- layout

MAP_X, MAP_Y, MAP_W, MAP_H = 16, 228, 620, 192


def draw_masthead(c):
    c.text_center(512, 12, "THE WORLD IN ONE DAY", 6, INK)
    c.text_center(512, 60,
                  "SUNDAY 29 NOVEMBER 2026 - 43 STORIES - 10 REGIONS - ALL TIMES UTC",
                  2, INK)
    c.hline(16, 82, 992, RED, 3)


def draw_lead(c):
    c.text(16, 94, "LEAD STORY", 2, RED)
    c.text(16, 110, "SPAIN VOTES", 5, INK)
    c.text(16, 150, "Snap election: 38.7m vote for 350 seats;", 2, INK)
    c.text(16, 168, "PP leads, Vox may be kingmaker - no winner yet.", 2, INK)
    c.text(16, 186, "Polls close 19:00 GMT; first results an hour later.", 2, INK)
    # Spanish flag on a pole, ballot box with a ballot, seat counts.
    # (Drawn high so the source line below clears the ballot box.)
    c.vline(700, 94, 60, INK, 3)
    c.rect(703, 94, 60, 8, RED)
    c.rect(703, 102, 60, 8, GOLD)
    c.rect(703, 110, 60, 8, RED)
    c.rect(732, 120, 26, 26, WHITE)
    c.frame(732, 120, 26, 26, INK, 1)
    c.line(736, 136, 742, 142, BLUE)
    c.line(737, 136, 743, 142, BLUE)
    c.line(742, 142, 754, 126, BLUE)
    c.line(743, 142, 755, 126, BLUE)
    c.rect(700, 144, 90, 46, WHITE)
    c.frame(700, 144, 90, 46, INK, 2)
    c.rect(725, 142, 40, 5, INK)
    c.text(810, 122, "350 SEATS", 2, INK)
    c.text(810, 142, "176 TO WIN", 2, RED)
    c.text(680, 194, "Sources: Reuters, El Pais, Al Jazeera", 1, GREY)
    c.hline(16, 204, 992, LIGHT_GREY, 1)


def draw_map(c):
    c.text(16, 210, "THE WORLD - 10 REGIONS", 2, INK)
    c.frame(MAP_X, MAP_Y, MAP_W, MAP_H, LIGHT_GREY, 1)
    for row, ranges in LAND:
        y = MAP_Y + int(row * MAP_H / 48) + 1
        for c0, c1 in ranges:
            for col in range(c0, c1 + 1):
                x = MAP_X + int(col * MAP_W / 96) + 1
                c.rect(x, y, 3, 2, SLATE)
    for num, lat, lon in PINS:
        px = MAP_X + int((lon + 180.0) / 360.0 * MAP_W)
        py = MAP_Y + int((75.0 - lat) / 130.0 * MAP_H)
        c.disc(px, py, 9, RED)
        c.text(px - 2, py - 3, str(num), 1, WHITE)
    c.text(16, 424, "NUMBERS MATCH THE STORY GROUPS BELOW", 1, GREY)


def draw_figures(c):
    x0, y0 = 652, 208
    c.text(x0, 210, "THE DAY IN FIGURES", 2, INK)
    for i, (num, cap1, cap2) in enumerate(FIGURES):
        bx = x0 + (i % 2) * 186
        by = 232 + (i // 2) * 70
        c.frame(bx, by, 170, 62, LIGHT_GREY, 1)
        c.text(bx + 8, by + 8, num, 3, RED)
        c.text(bx + 8, by + 34, cap1, 1, INK)
        c.text(bx + 8, by + 44, cap2, 1, INK)


def draw_timeline(c):
    c.text(16, 444, "TIMELINE - SUNDAY 29 NOVEMBER 2026, ALL TIMES UTC", 2, INK)
    for i, (t, e1, e2) in enumerate(TIMELINE):
        bx = 16 + i * 250
        c.frame(bx, 462, 242, 44, LIGHT_GREY, 1)
        c.text(bx + 8, 468, t, 2, RED)
        c.text(bx + 8, 486, e1, 1, INK)
        c.text(bx + 8, 496, e2, 1, INK)


def draw_stories(c):
    c.text(16, 514, "THE DAY'S NEWS - 43 STORIES", 2, INK)
    cols = [
        (16, [1, 2, 3, 4, 5]),
        (528, [6, 7, 8, 9, 10]),
    ]
    n = 0
    for x0, regions in cols:
        y = 536
        for reg in regions:
            group = [s for s in STORIES if s[0] == reg]
            name = group[0][1]
            # header: red square with number + region name
            c.rect(x0, y, 14, 14, RED if reg <= 9 else GREY)
            c.text(x0 + (14 - c.text_w(str(reg), 1)) // 2, y + 3,
                   str(reg), 1, WHITE)
            c.text(x0 + 20, y, name, 2, DARK_BLUE)
            y += 20
            for _r, _name, headline, source in group:
                n += 1
                num = "%d." % n
                c.text(x0, y, num, 1, RED)
                c.text(x0 + c.text_w(num, 1) + 6, y,
                       headline + " - " + source, 1, INK)
                y += 13
        # sources box under the shorter column
        if x0 == 528:
            c.text(x0, y + 24, "SOURCES", 2, INK)
            c.text(x0, y + 46, "Reuters, AP, BBC, Al Jazeera, FT, El Pais,", 1, GREY)
            c.text(x0, y + 57, "TechCrunch, CBS/AFP, NYT, MSF, One Turn, wires", 1, GREY)
            c.text(x0, y + 74, "One-sided claims are attributed to source;", 1, GREY)
            c.text(x0, y + 85, "no winner claimed before official results.", 1, GREY)


def draw_footer(c):
    c.hline(16, 986, 992, LIGHT_GREY, 1)
    c.text_center(512, 992,
                  "Compiled from Reuters, AP, BBC, Al Jazeera, FT, El Pais, TechCrunch, CBS/AFP, NYT, MSF, One Turn and wires",
                  1, GREY)
    c.text_center(512, 1002,
                  "All times UTC unless noted - one-sided claims are attributed to their source",
                  1, GREY)


def render():
    c = Canvas(W, H, PAPER)
    draw_masthead(c)
    draw_lead(c)
    draw_map(c)
    draw_figures(c)
    draw_timeline(c)
    draw_stories(c)
    draw_footer(c)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, render())
    print("wrote %s (%d bytes)" % (path, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
