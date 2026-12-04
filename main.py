#!/usr/bin/env python3
"""Draws the front page of Thursday 3 December 2026 as a 1024x1024 PNG.

A dense newspaper front page: masthead, two lead stories, 36 short stories
in three columns, a UTC timeline and a markets strip - 50 items in all,
every one a real event of 3 December 2026 as reported that day.
Pure standard library: the PNG is encoded by hand with zlib, the type is a
small 5x7 bitmap font scaled up. Deterministic: no clock, no randomness,
no network - the same bytes on every run.
"""
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (248, 243, 230)
INK = (22, 22, 22)
RED = (158, 30, 30)
BLUE = (28, 74, 122)
GREY = (112, 106, 90)
RULE = (70, 64, 50)
LIGHT = (232, 224, 205)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits, "1" = ink.
FONT = {
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ";": ("00000", "01100", "00000", "01100", "01100", "00100", "01000"),
    ":": ("00000", "01100", "00000", "01100", "01100", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


class Canvas:
    """An RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        x, y, d = 0, r, 3 - 2 * r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.set(px, py, c)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def text(self, s, x, y, scale=1, color=INK, bold=False):
        """Draw text; returns the x just past the last glyph."""
        cx = x
        for ch in s:
            rows = FONT.get(ch, FONT[" "])
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == "1":
                        self.fill(cx + rx * scale, y + ry * scale,
                                  scale, scale, color)
                        if bold:
                            self.fill(cx + rx * scale + 1,
                                      y + ry * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=1):
        return max(0, len(s) * 6 * scale - scale)

    def wrap(self, s, max_w, scale):
        """Greedy word wrap; returns a list of lines."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# The news of Thursday 3 December 2026 (UTC day), as reported that day.
# Leads carry a longer summary; column stories are one headline + one line.
# ---------------------------------------------------------------------------
LEADS = [
    ("WAR IN THE GULF",
     "Tanker hit by mine in Strait of Hormuz",
     "The IRGC navy says the tanker struck a mine leaving the strait "
     "by the southern route. Iran also hit ships and US drones as "
     "Trump weighs his next move."),
    ("UKRAINE",
     "Russian strike hits Kyiv shopping centre",
     "At least four dead in Obolon as Russia pounds the capital for a "
     "third day. Germany summons Russia's envoy after its Kyiv "
     "embassy is damaged."),
]

# (tag, headline, one-line summary) - 36 stories, 12 per column.
STORIES = [
    ("IRAN WAR", "US cuts Pakistani bank off over Iran",
     "UBL's UAE branches lose dollar access."),
    ("ISRAEL", "Eisenkot back on track to oust Netanyahu",
     "Allied lawmakers break with their leader."),
    ("UKRAINE", "Ukraine hits Taneco refinery in Tatarstan",
     "Strike lands 1,000 km from the front."),
    ("UKRAINE", "Russia strikes arms ships in Black Sea",
     "Two cargo vessels hit south-west of Odesa."),
    ("EUROPE", "Denmark, France sign nuclear pact",
     "Frederiksen meets Macron in Paris."),
    ("EUROPE", "Moscow summons UK, French envoys",
     "Row over fake Macron-Burnham transcript."),
    ("MIDDLE EAST", "Houthi debris hits Riyadh tower",
     "Four hurt in the Saudi capital."),
    ("MIDDLE EAST", "Syria navy chief killed in Saudi",
     "Four officers die; Houthis claim strike."),
    ("MIDDLE EAST", "Gaza force may deploy 500 in 60 days",
     "US-led force eyes a base in Rafah."),
    ("MIDDLE EAST", "Gaza floods drown boy, displace 1,000s",
     "Heavy rain swamps camps across Gaza."),
    ("AFRICA", "Senegal mourns 100+ boat dead",
     "Migrant boat ran aground off Mauritania."),
    ("AFRICA", "Ethiopia backs Abiy for president",
     "PM tipped to move to the presidency."),
    ("AFRICA", "40 elephants die in Botswana desert",
     "Kalahari deaths blamed on pump failure."),
    ("ASIA", "India expands parliament, 177-65",
     "Rajya Sabha backs bigger legislature."),
    ("ASIA", "China unveils light stealth fighter",
     "AVIC shows crewed, uncrewed versions."),
    ("ASIA", "China moves to regulate robot love",
     "Beijing drafts human-robot rules."),
    ("ASIA", "Nepal declares 3,915 flood dead",
     "Missing since August now legally dead."),
    ("AMERICAS", "Senate votes to release Epstein files",
     "Unanimous vote to force out more files."),
    ("AMERICAS", "Supreme Court split on rifle bans",
     "Justices sceptical of AR-15 bans."),
    ("AMERICAS", "Canada export system hit by AI attack",
     "Permit system taken offline."),
    ("AMERICAS", "Carney drops 2030 climate target",
     "Canada admits it will miss the goal."),
    ("AMERICAS", "Trump pardons boxing legend Joe Louis",
     "Posthumous pardon for the champion."),
    ("AMERICAS", "US charges four Britons in crypto case",
     "Kidnapping-for-crypto charges filed."),
    ("AMERICAS", "Bolivia ex-army chief guilty of uprising",
     "Convicted over the 2024 armed revolt."),
    ("TECH", "Huang grilled over China chips",
     "Nvidia CEO: chips likely smuggled."),
    ("TECH", "Big Tech sounds encryption alarm",
     "AI, quantum threaten encryption: NSA."),
    ("TECH", "Google launches Gemini 4 Live",
     "Real-time AI, three times faster."),
    ("TECH", "Bitcoin falls 14%, crypto below $2tn",
     "Sell-off follows encryption warning."),
    ("TECH", "Perplexity catches AI token thief",
     "Autonomous hacker caught in the act."),
    ("TECH", "RCMP raids 'laptop farm' in BC",
     "Suspected North Korea remote scheme."),
    ("SCIENCE", "Europa Clipper slingshots past Earth",
     "NASA probe heads for Jupiter, Europa."),
    ("SCIENCE", "November heat 2.05C above normal",
     "Copernicus: a record month."),
    ("SCIENCE", "Record El Nino drives global heat",
     "Temperatures pushed to new heights."),
    ("SCIENCE", "Largest wildlife crossing opens",
     "California bridge lets animals cross."),
    ("CLIMATE", "Food output up 62%, hunger persists",
     "645 million still went hungry: FAO."),
    ("CLIMATE", "UK to ban ransom payments",
     "Hospitals, schools barred from paying."),
]

# (UTC time, item) - real BBC timestamps, GMT = UTC in December.
TIMELINE = [
    ("09:33", "UK backs new nuclear plans"),
    ("09:50", "Alstom lands 1.7bn rail deal"),
    ("13:19", "UK grid operator boss resigns"),
    ("14:55", "Tech firms' AI security call"),
    ("17:44", "Scotland to tax landlords"),
    ("18:53", "China rules on robot romance"),
    ("19:10", "Syria navy chief killed"),
    ("21:35", "Huang: chips smuggled to China"),
]

MARKETS = ["BITCOIN -14%", "NASDAQ +0.3%", "S&P 500 FLAT", "DOW -0.2%"]


def draw_page():
    cv = Canvas(W, H, PAPER)
    mx = 20

    # --- masthead ------------------------------------------------------
    title = "THE WORLD IN ONE DAY"
    tw = cv.text_w(title, 6)
    cv.text(title, (W - tw) // 2, 26, 6, INK, bold=True)
    sub = "THURSDAY 3 DECEMBER 2026  -  THE DAY'S NEWS IN ONE IMAGE"
    sw = cv.text_w(sub, 2)
    cv.text(sub, (W - sw) // 2, 82, 2, RED, bold=True)
    cv.hline(mx, 108, W - 2 * mx, RULE, 3)
    cv.hline(mx, 113, W - 2 * mx, RULE, 1)

    # --- date-check strip ----------------------------------------------
    cv.fill(mx, 122, W - 2 * mx, 24, LIGHT)
    cv.hline(mx, 122, W - 2 * mx, RULE, 1)
    cv.hline(mx, 145, W - 2 * mx, RULE, 1)
    cv.text("DATE CHECK: THURSDAY 3 DECEMBER 2026", mx + 8, 129, 2, INK,
            bold=True)
    right = "50 STORIES - 3 DEC 2026 (UTC)"
    cv.text(right, W - mx - 8 - cv.text_w(right, 2), 129, 2, BLUE, bold=True)

    # --- leads -----------------------------------------------------------
    lead_y, lead_h = 156, 138
    half = (W - 2 * mx - 24) // 2
    for i, (tag, head, summ) in enumerate(LEADS):
        lx = mx + i * (half + 24)
        cv.text(tag, lx, lead_y, 2, RED, bold=True)
        cv.hline(lx, lead_y + 18, half, RED, 2)
        hl = cv.wrap(head, half, 3)
        yy = lead_y + 26
        for ln in hl:
            cv.text(ln, lx, yy, 3, INK, bold=True)
            yy += 22
        for ln in cv.wrap(summ, half, 2)[:4]:
            cv.text(ln, lx, yy, 2, INK)
            yy += 15
    cv.hline(mx, lead_y + lead_h, W - 2 * mx, RULE, 2)

    # --- column headers --------------------------------------------------
    col_y = 302
    cols = ["WAR & DIPLOMACY", "THE AMERICAS & EUROPE",
            "TECH, SCIENCE & LIFE"]
    col_w = (W - 2 * mx - 48) // 3
    col_x = [mx, mx + col_w + 24, mx + 2 * (col_w + 24)]
    for i, name in enumerate(cols):
        cv.text(name, col_x[i], col_y, 2, BLUE, bold=True)
        cv.hline(col_x[i], col_y + 18, col_w, BLUE, 2)
    for i in (1, 2):
        cv.vline(col_x[i] - 12, col_y + 26, 560, LIGHT, 1)

    # --- story columns ---------------------------------------------------
    y = col_y + 28
    per_col = 12
    for ci in range(3):
        yy = y
        for tag, head, summ in STORIES[ci * per_col:(ci + 1) * per_col]:
            x = col_x[ci]
            cv.text(tag, x, yy, 1, RED, bold=True)
            yy += 8
            for ln in cv.wrap(head, col_w, 2)[:2]:
                cv.text(ln, x, yy, 2, INK, bold=True)
                yy += 14
            for ln in cv.wrap(summ, col_w, 1)[:1]:
                cv.text(ln, x, yy, 1, GREY)
                yy += 7
            yy += 4
    cv.hline(mx, 898, W - 2 * mx, RULE, 2)

    # --- UTC timeline ------------------------------------------------------
    cv.text("THE DAY IN ORDER (UTC)", mx, 910, 2, INK, bold=True)
    tw2 = (W - 2 * mx) // 4
    for i, (t, item) in enumerate(TIMELINE):
        tx = mx + (i % 4) * tw2
        ty = 932 + (i // 4) * 16
        cv.text(t, tx, ty, 1, RED, bold=True)
        cv.text(item, tx + 34, ty, 1, INK)
    cv.hline(mx, 970, W - 2 * mx, RULE, 1)

    # --- markets + footer --------------------------------------------------
    mkt = "MARKETS:  " + "   -   ".join(MARKETS)
    mw = cv.text_w(mkt, 2)
    cv.text(mkt, (W - mw) // 2, 980, 2, INK, bold=True)
    foot = ("SOURCES: REUTERS - AP - BBC - CNBC - AL JAZEERA - SOUTH CHINA "
            "MORNING POST  -  50 STORIES")
    fw = cv.text_w(foot, 1)
    cv.text(foot, (W - fw) // 2, 1004, 1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(draw_page(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
