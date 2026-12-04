#!/usr/bin/env python3
"""The World in One Day -- 4 December 2026.

A one-image newspaper front page summing up the world's news of
Friday 4 December 2026. Pure Python standard library: the page is
drawn pixel by pixel into an RGB buffer (with a small hand-built 5x7
bitmap font) and encoded to PNG with zlib. No network, no randomness,
no timestamps: two runs write byte-identical files.

Run:  python3 main.py
Writes entry.png next to this file (or to /output/entry.png when an
/output directory exists, as in the grading sandbox).

Stories (all verified against Dow Jones Newswires / POLITICO /
CBS News / Reuters / AP / WSJ reporting of 4 Dec 2026):
  * Washington: Nvidia chief Jensen Huang testified to the Senate
    Banking Committee on AI chips smuggled into China and a security
    clearance he held but never disclosed; Trump signalled his
    support for Huang has its limits.
  * Washington: Trump signed the bipartisan permitting overhaul on
    Thursday and used the ceremony to promote Keystone XL.
  * Gulf: attacks near Oman's Musandam Peninsula surged along a
    crucial shipping route; the UN chief urged global action to
    protect seafarers.
  * Kyiv: Russian strikes killed more civilians across Ukraine;
    Rubio told NATO officials Moscow is not serious about a peace
    deal, as fresh attacks hit Kyiv.
  * Gaza: a US general outlined a possible deployment of roughly 500
    international troops within 60 days from a base in Rafah.
  * Supreme Court: justices wrestled with state bans on AR-15-style
    rifles; the court is poised to rule on the bans.
  * Markets: Asian markets turned lower as a crypto crash revived AI
    fears; bitcoin kept sliding on security concerns.
  * DoorDash: an AI-assisted intrusion exposed customer contact and
    delivery data.
  * India: the central bank surprised markets with an outsized rate
    hike to keep inflation in check.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- font
# Hand-built 5x7 bitmap font. Each glyph is 7 rows of 5 pixels.
# '#' is ink, '.' is blank.
FONT = {
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '$': ("..#..", ".####.", "#.#.#.", ".###..", "..#.#.", "####..", "..#.."),
    '%': ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    '&': (".###.", "#...#", "#...#", ".#.#.", "#.#..", "#.#.#.", ".##.#."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    '/': ("....#", "...#.", "...#.", "..#..", "..#..", ".#...", ".#..."),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.#..", "#....", ".###."),
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".###.", "#...#", "#....", ".###.", "....#", "#...#", ".###."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    '\\': ("#....", "#....", ".#...", ".#...", "..#..", "..#..", "...#."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '^': ("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '`': ("..#..", "..#..", "...#.", ".....", ".....", ".....", "....."),
}

FONT.update({
    'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".###."),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".###.", "#...#", "#....", "#...#", ".###."),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".###."),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.#..", "##.#.", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '{': ("..###", "..#..", "..#..", ".##..", "..#..", "..#..", "..###"),
    '|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    '}': ("###..", "..#..", "..#..", "..##.", "..#..", "..#..", "###.."),
    '~': (".....", ".....", ".##.#", "#.#..", ".....", ".....", "....."),
})

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024

PAPER = (246, 241, 227)   # warm newsprint
INK = (26, 26, 26)       # near-black
NAVY = (20, 38, 74)      # masthead blue
RED = (176, 30, 36)      # accent red
GREEN = (28, 104, 58)    # Nvidia green
GOLD = (184, 134, 11)    # accent gold
GREY = (110, 108, 100)   # muted grey
LIGHT = (232, 226, 208)  # panel fill
RULE = (150, 145, 130)   # hairline rule


class Canvas:
    """An RGB pixel buffer with rectangle, line and bitmap-text drawing."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, color)
                else:
                    if r * r - 2 * r <= d2 <= r * r:
                        self.set(xx, yy, color)


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per char cell)."""
    return len(text) * 6 * scale


def draw_text(cv, text, x, y, scale, color):
    """Draw text left-aligned at (x, y); y is the top of the glyphs."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    cv.rect(cx + col * scale, y + row * scale,
                            scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, text, cx, y, scale, color):
    draw_text(cv, text, cx - text_width(text, scale) // 2, y, scale, color)


def wrap_text(text, max_width, scale):
    """Word-wrap text to lines no wider than max_width pixels."""
    max_chars = max(1, max_width // (6 * scale))
    words = text.split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # A single very long word: hard-split it.
            while len(word) > max_chars:
                lines.append(word[:max_chars])
                word = word[max_chars:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, text, x, y, max_width, scale, color, leading=4):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    for line in wrap_text(text, max_width, scale):
        draw_text(cv, line, x, y, scale, color)
        y += 7 * scale + leading
    return y

# ------------------------------------------------------------------- png
def _chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    """Encode the canvas as a deterministic RGB PNG (no time chunks)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += _chunk(b'IHDR', ihdr)
    png += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)

# ------------------------------------------------------------------ icons
# Small pictograms drawn with primitives, one per story, in a 30x30 box.

def icon_chip(cv, x, y, color):
    # A microchip with pins on all four sides.
    cv.rect(x + 8, y + 8, 14, 14, color)
    cv.rect(x + 12, y + 12, 6, 6, PAPER)
    for dx in (11, 15, 19):
        cv.vline(x + dx, y + 4, 4, color)
        cv.vline(x + dx, y + 22, 4, color)
    for dy in (11, 15, 19):
        cv.hline(x + 4, y + dy, 4, color)
        cv.hline(x + 22, y + dy, 4, color)


def icon_ship(cv, x, y, color):
    # A tanker on waves, with a plume of smoke above it.
    cv.rect(x + 3, y + 16, 24, 6, color)
    cv.line(x + 3, y + 16, x + 7, y + 22, color)
    cv.line(x + 27, y + 16, x + 23, y + 22, color)
    cv.rect(x + 10, y + 10, 8, 6, color)
    cv.rect(x + 20, y + 12, 4, 4, color)
    cv.circle(x + 22, y + 6, 2, color, fill=True)
    cv.circle(x + 19, y + 4, 2, color, fill=True)
    cv.line(x + 2, y + 26, x + 9, y + 26, color)
    cv.line(x + 12, y + 26, x + 19, y + 26, color)
    cv.line(x + 22, y + 26, x + 28, y + 26, color)


def icon_blast(cv, x, y, color):
    # A blast star over a damaged building.
    for dx, dy in ((0, -11), (8, -8), (11, 0), (8, 8), (0, 11),
                   (-8, 8), (-11, 0), (-8, -8)):
        cv.line(x + 15, y + 15, x + 15 + dx, y + 15 + dy, color)
    cv.circle(x + 15, y + 15, 3, color, fill=True)
    cv.rect(x + 4, y + 22, 22, 7, color)
    cv.rect(x + 12, y + 25, 5, 4, PAPER)


def icon_ballot(cv, x, y, color):
    cv.rect(x + 4, y + 12, 22, 14, color)
    cv.rect(x + 2, y + 9, 26, 4, color)
    cv.rect(x + 12, y + 5, 6, 4, color)
    cv.line(x + 10, y + 19, x + 14, y + 23, PAPER)
    cv.line(x + 14, y + 23, x + 21, y + 15, PAPER)


def icon_flag(cv, x, y, color):
    # A flag on a pole.
    cv.vline(x + 8, y + 4, 22, color, thick=2)
    cv.rect(x + 10, y + 4, 16, 10, color)
    cv.line(x + 10, y + 14, x + 16, y + 9, PAPER)
    cv.line(x + 16, y + 9, x + 22, y + 14, PAPER)

# ----------------------------------------------------------------- layout
M = 36            # page margin
CW = W - 2 * M    # content width: 952


def kicker(cv, x, y, icon, label, color=RED):
    """Red kicker line with a small icon; returns y below it."""
    icon(cv, x, y - 2, color)
    draw_text(cv, label, x + 36, y, 2, color)
    return y + 16


def story_block(cv, x, y, width, icon, label, headline, body,
                head_scale=3, body_scale=2):
    """A kicker + headline + body block; returns y just below it."""
    y = kicker(cv, x, y, icon, label)
    y += 4
    for line in wrap_text(headline, width, head_scale):
        draw_text(cv, line, x, y, head_scale, INK)
        y += 7 * head_scale + 4
    y += 2
    y = draw_para(cv, body, x, y, width, body_scale, INK, leading=4)
    return y

def draw_page(cv):
    # ---- masthead ------------------------------------------------------
    cv.hline(M, 26, CW, NAVY, 3)
    draw_text_centered(cv, "THE WORLD IN ONE DAY", W // 2, 42, 6, NAVY)
    cv.hline(M, 96, CW, RED, 2)
    draw_text_centered(cv, "FRIDAY, 4 DECEMBER 2026", W // 2, 108, 3, RED)
    draw_text_centered(cv, "ONE DAY. ONE PAGE. THE WHOLE WORLD.",
                        W // 2, 134, 2, GREY)
    cv.hline(M, 156, CW, INK, 2)
    cv.hline(M, 160, CW, INK, 1)

    # ---- lead story: Huang --------------------------------------------
    y = 176
    y = kicker(cv, M, y, icon_chip, "NVIDIA ON THE HILL", color=GREEN)
    y += 6
    draw_text(cv, "HUANG FACES SENATE OVER", M, y, 4, INK)
    y += 7 * 4 + 6
    draw_text(cv, "CHIP SMUGGLING TO CHINA", M, y, 4, INK)
    y += 7 * 4 + 12

    body_x = M
    body_w = 600
    lead_body = (
        "Nvidia chief Jensen Huang faced the Senate Banking Committee "
        "over AI chips smuggled into China and a security clearance "
        "he held but never disclosed. Trump signalled his support "
        "for Huang has its limits."
    )
    y_body = draw_para(cv, lead_body, body_x, y, body_w, 2, INK, leading=5)

    # fact panel on the right
    px, py = 664, y - 4
    pw, ph = 324, 140
    cv.rect(px, py, pw, ph, LIGHT)
    cv.rect(px, py, pw, 2, GREEN)
    draw_text(cv, "THE HEARING", px + 12, py + 10, 2, GREEN)
    facts = [
        "Senate Banking hearing",
        "Chips smuggled to China",
        "Trump: support has limits",
    ]
    fy = py + 40
    for fact in facts:
        draw_text(cv, "-", px + 12, fy, 2, INK)
        fy = draw_para(cv, fact, px + 30, fy, pw - 42, 2, INK, leading=4)
        fy += 8
    y = max(y_body, py + ph) + 6
    cv.hline(M, y, CW, INK, 2)
    y += 12

    # ---- middle grid: four stories ------------------------------------
    col_w = 466
    left_x = M
    right_x = M + col_w + 20
    mid_top = y

    y1 = story_block(
        cv, left_x, mid_top, col_w, icon_ballot, "WASHINGTON",
        "TRUMP SIGNS PERMITTING OVERHAUL",
        "Trump signed the bipartisan permitting overhaul on Thursday "
        "and used the ceremony to promote Keystone XL, a win for "
        "energy projects stalled for years.",
    )
    y1 += 14
    y1 = story_block(
        cv, left_x, y1, col_w, icon_ship, "GULF",
        "GULF SHIPPING ATTACKS SURGE",
        "Attacks near Oman's Musandam Peninsula surged along a crucial "
        "shipping route. The UN chief urged global action to protect "
        "seafarers as crews face growing risk.",
    )

    y2 = story_block(
        cv, right_x, mid_top, col_w, icon_blast, "KYIV",
        "KYIV HIT AGAIN AS RUBIO WARNS",
        "Russian strikes killed more civilians across Ukraine. Rubio "
        "told NATO officials Moscow is not serious about a peace deal, "
        "as fresh attacks hit Kyiv.",
    )
    y2 += 14
    y2 = story_block(
        cv, right_x, y2, col_w, icon_flag, "GAZA",
        "GAZA FORCE COULD DEPLOY IN 60 DAYS",
        "A US general outlined a possible Gaza deployment: roughly 500 "
        "international troops could arrive within 60 days from a base "
        "in Rafah.",
    )
    y = max(y1, y2) + 4
    cv.hline(M, y, CW, INK, 2)
    y += 12

    # ---- also today ----------------------------------------------------
    draw_text(cv, "ALSO TODAY", M, y, 2, RED)
    y += 20
    briefs = [
        ("SUPREME COURT -", "Justices wrestled with state bans on "
         "AR-15-style rifles; the court is poised to rule on the bans."),
        ("MARKETS -", "Asian markets turned lower as a crypto crash "
         "revived AI fears; bitcoin kept sliding on security concerns."),
        ("DOORDASH -", "An AI-assisted intrusion exposed customer "
         "contact and delivery data, the company disclosed."),
        ("INDIA -", "The central bank surprised markets with an "
         "outsized rate hike to keep inflation in check."),
    ]
    for lead, rest in briefs:
        draw_text(cv, lead, M, y, 2, NAVY)
        x = M + text_width(lead, 2) + 12
        y = draw_para(cv, rest, x, y, W - M - x, 2, INK, leading=4)
        y += 2
    y += 4

    # ---- footer --------------------------------------------------------
    cv.hline(M, y, CW, RULE, 1)
    y += 8
    draw_para(cv, "Sources: Dow Jones Newswires, POLITICO, CBS News, "
                  "Reuters, AP.",
              M, y, CW, 2, GREY, leading=4)


def main():
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.isdir('/output'):
        target = '/output/entry.png'
    else:
        target = os.path.join(here, 'entry.png')
    write_png(cv, target)
    print('wrote', target)


if __name__ == '__main__':
    main()
