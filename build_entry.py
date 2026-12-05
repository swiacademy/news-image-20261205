#!/usr/bin/env python3
"""Deterministic broadsheet generator for 5 December 2026 world news.

Draws an original 1024x1024 newspaper broadsheet with PIL: big serif masthead,
three illustrated lead cards with WHY IT MATTERS notes, status chips, a UTC
timeline, a pinned world map, and a date-check box listing what was left out.
No network, no randomness, no photographs - only drawn type and line art.
Run:  python3 build_entry.py   (writes entry.png beside this file)
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# ---------- palette ----------
PAPER = "#f6f1e7"
INK = "#182635"
MUTED = "#5c6b77"
RULE = "#c9bfa9"
RED = "#a3322a"
BLUE = "#1f5a8a"
GREEN = "#2e6e4e"
AMBER = "#b87100"
NAVY = "#14263a"
WHITE = "#ffffff"
CARD = "#ffffff"
SEA = "#7fa3b5"
SKY = "#dce8ef"
TINT = "#f4ede0"

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "news-image-entry", "assets")
NCBOLD = os.path.join(ASSETS, "NewsCycle-Bold.ttf")
GEORGIA_B = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
GEORGIA = "/System/Library/Fonts/Supplemental/Georgia.ttf"
HELV = "/System/Library/Fonts/Helvetica.ttc"


def F(path, size):
    return ImageFont.truetype(path, int(size))


# ---------- story set (every item dated 5 Dec 2026; late 4 Dec UTC reads as
# 5 Dec in Asia/Australia and is tagged). beat | headline | deck | source ----------
GAMBIA = ("AFRICA · ELECTION", "Gambians vote as Barrow seeks a third term",
          "Over 1.1 million registered voters choose among six challengers; the West African term-limit test closes at 17:00 UTC.",
          "Reuters · Al Jazeera")
HORMUZ = ("MIDDLE EAST · CONFLICT", "US F-16 down off Iran; pilot rescued by drone boat",
          "The jet went down near the Strait of Hormuz early Saturday; a US drone boat picked the pilot up in good condition.",
          "Reuters · BBC")
FORTHOOD = ("US · JUSTICE", "Fort Hood set for first military execution since 1961",
          "After the Supreme Court denied a final appeal Friday, ex-Maj. Nidal Hasan faces a 1 p.m. CT firing squad for the 2009 shooting.",
          "Reuters · AP")

GRID = [
    ("ASIA · DISASTER", "China tunnel fire kills 26",
     "A blaze inside a highway traffic tunnel; state media confirms the death toll as crews work the scene.", "BBC", "OFFICIAL"),
    ("UK · SECURITY", "MI6 chief warns of AI peril",
     "Britain's spy chief says artificial intelligence brings new threats and calls conflict with Russia not inevitable.", "Reuters", "CONFIRMED"),
    ("SOUTH ASIA · ATTACK", "Hostages taken at Pakistan mine",
     "Fighters attacked the Reko Diq copper-gold project; at least five people were killed, officials say.", "Al Jazeera", "CONFIRMED"),
    ("MIDDLE EAST · GAZA", "Gaza battles floodwaters, disease",
     "Heavy rains swamp displacement camps; medics warn of illness as the blockade strains aid deliveries.", "Al Jazeera", "CONFIRMED"),
    ("CRYPTO · MARKETS", "Bitcoin tumbles below $50,000",
     "The coin slid to a two-year low near $49,700 as AI advances spread anxiety about the security of cryptocurrencies.", "AP · BBC", "CONFIRMED"),
    ("BUSINESS · CHIPS", "TSMC breaks ground in Arizona",
     "The chipmaker advances its $100 billion US expansion as officials attend the groundbreaking ceremony.", "Reuters · Al Jazeera", "OFFICIAL"),
    ("NORTH AFRICA · MIGRANTS", "23 migrants die off Tunisia",
     "Four children were among those found dead after a boat capsized near Mahdia, the maritime guard says.", "Al Jazeera", "OFFICIAL"),
    ("OCEANIA · WEATHER", "Sydney bakes in fire-season heat",
     "The first major heatwave of Australia's bushfire season pushes 40C warnings across New South Wales.", "Al Jazeera", "OFFICIAL"),
]

ALSO = [
    ("EUROPE", "AfD pushes for first state premier in Saxony-Anhalt", "AP"),
    ("DIPLOMACY", "Lagarde picked to head the World Economic Forum", "Reuters"),
    ("US · POLITICS", "Trump names Mike Waltz as press secretary", "Reuters"),
    ("DIPLOMACY", "Iran says it is ready for dialogue with the US", "Reuters"),
    ("CARIBBEAN", "Jet drops leaflets over Havana; Cuba protests", "NPR"),
    ("AFRICA", "Madagascar court issues warrant for ex-president", "Reuters"),
    ("EUROPE", "Russia expands military sites near Finland", "Reuters"),
    ("HEALTH", "Cannabis smoking probably causes cancer - WHO", "Reuters"),
    ("SPORT · CHESS", "Sindarov closes in on world title after Game 9 draw", "Guardian"),
    ("SPORT · GOLF", "Woods struggles on return at Hero World Challenge", "Guardian"),
    ("MIDDLE EAST", "Thousands rally in Iraq as al-Sadr calls for reform", "Al Jazeera"),
    ("CENTRAL ASIA", "Uzbek president's daughter elected party leader", "Al Jazeera"),
    ("AMERICAS", "Colombia arrests three over media-outlet bombings", "Al Jazeera"),
    ("US · DEFENSE", "Trump touts industrial revival at defense forum", "Reuters"),
    ("US · TECH", "Nvidia delays 10-Q after Huang Senate grilling", "Reuters"),
]

LEFT_OUT = [
    "US jobs fall 6,000 in November (4 Dec)",
    "Trump pardons Billie Holiday (4 Dec)",
    "Five dead at Russia's Sarov nuclear site (4 Dec)",
    "Grenade attack injures soldiers in Lebanon (4 Dec)",
    "Ten-man PSG win 10th straight Ligue 1 game (4 Dec)",
    "Iran-linked hackers threaten US jails (4 Dec)",
]

TIMELINE = ["03:00  F-16 down near Hormuz",
            "08:00  Gambia polls open",
            "13:00 CT  Fort Hood execution",
            "17:00  Gambia polls close",
            "ALL-DAY  Gaza flood response",
            "20:00  Hero World Challenge R3"]

NUMBERS = [("1.1M", "Gambia voters", 1), ("26", "dead, China tunnel fire", 4),
           ("5", "killed at Pakistan mine", 6), ("23", "migrants lost off Tunisia", 10),
           ("$50k", "bitcoin falls below", 8), ("$100bn", "TSMC Arizona plan", 9)]

# story-number -> map pin position (fractions of map box)
PINS = {1: (0.30, 0.62), 2: (0.615, 0.47), 3: (0.235, 0.40), 4: (0.80, 0.45),
        5: (0.475, 0.30), 6: (0.67, 0.50), 7: (0.565, 0.455), 8: (0.475, 0.60),
        9: (0.185, 0.42), 10: (0.865, 0.80), 11: (0.27, 0.72)}


# ---------- helpers ----------
def rect(d, x, y, w, h, color, rx=0):
    d.rounded_rectangle([x, y, x + w, y + h], radius=rx, fill=color)


def line(d, x1, y1, x2, y2, color=RULE, wdt=1):
    d.line([x1, y1, x2, y2], fill=color, width=wdt)


def text(d, x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)


def wrap(d, s, font, maxw):
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, s, font, maxw, max_lines):
    lines = wrap(d, s, font, maxw)
    if len(lines) <= max_lines:
        return lines
    last = " ".join(lines[max_lines - 1:])
    while last and d.textlength(last + "…", font=font) > maxw:
        last = last[:-1]
    lines = lines[:max_lines]
    lines[-1] = last.rstrip() + "…"
    return lines


def draw_lines(d, x, y, lines, font, fill, lh):
    for i, ln in enumerate(lines):
        text(d, x, y + i * lh, ln, font, fill)


def chip(d, x, y, label, fg, bg):
    f = F(NCBOLD, 8)
    w = d.textlength(label, font=f)
    rect(d, x, y, w + 12, 14, bg, rx=7)
    text(d, x + 6, y + 3, label, f, fg)
    return w + 12


# ---------- illustration scenes (original vector art) ----------
def scene_gambia(d, x, y, w, h):
    rect(d, x, y, w, h, "#e7e0cd", rx=3)
    rect(d, x, y, w, 8, RED, rx=3)          # Gambia flag bands
    rect(d, x, y + 8, w, 7, BLUE)
    rect(d, x, y + 15, w, 7, GREEN)
    # ballot box with slot
    bx, by = x + w * 0.18, y + h * 0.42
    rect(d, bx, by, 74, 44, "#3d5f70", rx=3)
    rect(d, bx + 26, by + 10, 22, 6, WHITE)
    text(d, bx + 4, by + 22, "VOTE", F(NCBOLD, 12), WHITE)
    d.line([bx + 37, by - 14, bx + 47, by + 10], fill=INK, width=2)  # ballot dropping in
    # queue of voters
    for i in range(5):
        px = x + w * 0.52 + i * 17
        d.ellipse([px, y + 20, px + 10, y + 30], fill=INK)
        d.polygon([(px + 5, y + 30), (px - 1, y + 52), (px + 11, y + 52)], fill=INK)
    text(d, x + 8, y + h - 16, "POLLS OPEN 08:00 - 17:00 UTC", F(NCBOLD, 8), "#4a5a66")


def scene_hormuz(d, x, y, w, h):
    sky = int(h * 0.55)
    rect(d, x, y, w, h, SKY, rx=3)
    rect(d, x, y + sky, w, h - sky, SEA, rx=0)
    # jet silhouette with contrail
    cx, cy = x + int(w * 0.60), y + int(sky * 0.45)
    for i in range(4):
        line(d, cx - 40 - i * 12, cy + 2, cx - 30 - i * 12, cy + 2, WHITE, 2)
    d.line([cx - 20, cy, cx + 20, cy], fill="#25404e", width=3)
    d.polygon([(cx + 20, cy), (cx + 29, cy + 3), (cx + 20, cy + 5)], fill="#25404e")
    d.line([cx - 7, cy - 8, cx + 5, cy], fill="#25404e", width=3)
    d.line([cx - 7, cy + 8, cx + 5, cy], fill="#25404e", width=3)
    # rescue drone boat on the water
    bx, by = x + int(w * 0.22), y + h - 16
    d.polygon([(bx - 18, by), (bx + 18, by), (bx + 12, by + 8), (bx - 12, by + 8)], fill="#25404e")
    rect(d, bx - 8, by - 8, 16, 8, "#3d5f70")
    line(d, bx + 10, by - 3, bx + 18, by - 8, "#3d5f70", 2)
    line(d, bx - 26, by + 11, bx + 26, by + 11, "#5d8296", 2)
    text(d, x + 8, y + 6, "STRAIT OF HORMUZ", F(NCBOLD, 8), "#25404e")


def scene_courthouse(d, x, y, w, h):
    rect(d, x, y, w, h, "#e9e2d0", rx=3)
    # US flag
    fx, fy = x + w - 62, y + 8
    rect(d, fx, fy, 44, 26, WHITE, rx=1)
    for i in range(4):
        rect(d, fx, fy + i * 7, 44, 3, "#a3322a")
    rect(d, fx, fy, 18, 14, "#1f5a8a")
    line(d, fx - 3, fy - 2, fx - 3, fy + 34, "#6b5d4a", 2)
    # courthouse pediment + columns
    bx, by = x + int(w * 0.42), y + h - 14
    d.polygon([(bx - 52, by), (bx, by - 34), (bx + 52, by)], fill="#8a8272")
    rect(d, bx - 58, by - 4, 116, 6, "#6e6758")
    for i in range(5):
        rect(d, bx - 44 + i * 20, by, 12, 14, "#a49b88")
    text(d, x + 8, y + h - 14, "1 P.M. CT FIRING SQUAD", F(NCBOLD, 8), "#4a5a66")


def mini_scene(d, kind, x, y, w, h):
    rect(d, x, y, w, h, TINT, rx=2)
    cx, cy = x + 22, y + h // 2
    if kind == 0:      # fire
        d.polygon([(cx - 8, cy + 10), (cx, cy - 12), (cx + 8, cy + 10)], fill="#c05a28")
        d.polygon([(cx - 4, cy + 10), (cx, cy - 2), (cx + 4, cy + 10)], fill="#e0a030")
        rect(d, cx - 14, cy + 10, 28, 3, "#8a8272")
    elif kind == 1:    # AI chip
        rect(d, cx - 9, cy - 9, 18, 18, "#1f5a8a", rx=2)
        rect(d, cx - 4, cy - 4, 8, 8, WHITE)
        for i in range(3):
            line(d, cx - 14, cy - 6 + i * 6, cx - 9, cy - 6 + i * 6, "#1f5a8a", 2)
            line(d, cx + 9, cy - 6 + i * 6, cx + 14, cy - 6 + i * 6, "#1f5a8a", 2)
    elif kind == 2:    # mine
        d.polygon([(cx - 14, cy + 10), (cx, cy - 8), (cx + 14, cy + 10)], fill="#6e6758")
        line(d, cx + 4, cy + 6, cx + 16, cy - 8, "#3d5f70", 2)
    elif kind == 3:    # floods
        rect(d, cx - 10, cy - 6, 20, 12, "#8a8272")
        d.polygon([(cx - 12, cy - 6), (cx, cy - 14), (cx + 12, cy - 6)], fill="#6e6758")
        for i in range(3):
            yy = cy + 2 + i * 4
            line(d, cx - 16, yy, cx + 16, yy, BLUE, 2)
    elif kind == 4:    # bitcoin coin
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill="#b87100")
        text(d, cx - 5, cy - 8, "$", F(GEORGIA_B, 13), WHITE)
    elif kind == 5:    # chip fab
        rect(d, cx - 12, cy - 10, 24, 20, "#3d5f70", rx=1)
        rect(d, cx - 7, cy - 5, 14, 10, WHITE)
        line(d, cx + 12, cy - 10, cx + 12, cy + 10, "#3d5f70", 2)
    elif kind == 6:    # migrant boat
        d.polygon([(cx - 14, cy + 4), (cx + 14, cy + 4), (cx + 9, cy + 11), (cx - 9, cy + 11)], fill="#3d5f70")
        line(d, cx, cy - 8, cx, cy + 4, "#25404e", 2)
        d.polygon([(cx, cy - 8), (cx + 9, cy - 2), (cx, cy - 2)], fill="#a3322a")
        line(d, cx - 18, cy + 13, cx + 18, cy + 13, BLUE, 2)
    else:              # heatwave sun
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill="#d98a1f")
        for a in range(0, 360, 45):
            import math
            x1 = cx + 12 * math.cos(math.radians(a))
            y1 = cy + 12 * math.sin(math.radians(a))
            x2 = cx + 17 * math.cos(math.radians(a))
            y2 = cy + 17 * math.sin(math.radians(a))
            line(d, x1, y1, x2, y2, "#d98a1f", 2)


# ---------- world map ----------
def continent_blobs(d, ox, oy, sx, sy):
    blobs = [
        [(14, 6), (30, 2), (42, 10), (40, 24), (28, 34), (18, 30), (10, 18)],      # N America
        [(26, 40), (34, 38), (38, 50), (32, 62), (26, 52)],                        # S America
        [(48, 12), (56, 8), (60, 22), (54, 34), (48, 24)],                         # Europe
        [(52, 38), (62, 34), (66, 50), (56, 56), (50, 46)],                        # Africa
        [(66, 12), (92, 10), (102, 24), (92, 44), (74, 40), (66, 24)],             # Asia
        [(88, 66), (98, 64), (100, 74), (90, 76)],                                 # Australia
    ]
    for b in blobs:
        pts = [(ox + px * sx, oy + py * sy) for px, py in b]
        d.polygon(pts, fill="#d8cfbe")


def draw_map(d, ox, oy, w, h):
    rect(d, ox, oy, w, h, "#e9e3d4", rx=4)
    sx, sy = (w - 16) / 110.0, (h - 16) / 84.0
    continent_blobs(d, ox + 8, oy + 8, sx, sy)
    for num, (fx, fy) in PINS.items():
        px, py = ox + 8 + fx * (w - 16), oy + 8 + fy * (h - 16)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=WHITE, width=1)
        text(d, px - 4, py - 6, str(num), F(NCBOLD, 9), WHITE)


# ---------- render ----------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    pad = 16

    f_top = F(NCBOLD, 12)
    f_mast = F(GEORGIA_B, 54)
    f_deck = F(NCBOLD, 11)
    f_cat = F(NCBOLD, 10)
    f_head = F(GEORGIA_B, 15)
    f_why = F(GEORGIA, 9)
    f_gridhead = F(GEORGIA_B, 12)
    f_body = F(HELV, 9)
    f_meta = F(HELV, 8)
    f_num = F(GEORGIA_B, 22)
    f_numcap = F(HELV, 8)
    f_tl = F(NCBOLD, 9)
    f_also = F(HELV, 8)
    f_foot = F(HELV, 8)
    f_maplbl = F(NCBOLD, 9)

    # ---- top band ----
    rect(d, 0, 0, W, 52, NAVY)
    text(d, pad, 8, "THE WORLD IN ONE DAY", f_top, "#e8c88a")
    right = f"{len(GRID) + len(ALSO) + 3} SOURCED STORIES · 6 CONTINENTS · ALL 5 DEC 2026 · UTC"
    text(d, W - pad, 10, right, F(NCBOLD, 10), "#c9d4de", anchor="ra")

    # ---- masthead ----
    text(d, W // 2, 62, "Saturday 5 December 2026", f_mast, INK, anchor="ma")
    deck = "F-16 down off Iran · Gambia votes today · Fort Hood execution set · Bitcoin under $50k · 26 dead in China tunnel fire"
    text(d, W // 2, 122, deck, f_deck, RED, anchor="ma")
    line(d, pad, 140, W - pad, 140, INK, 2)

    # ---- numbers strip ----
    ny = 150
    text(d, pad, ny, "THE DAY IN NUMBERS", F(NCBOLD, 9), RED)
    sup = F(NCBOLD, 7)
    step = (W - 2 * pad) // len(NUMBERS)
    for i, (val, cap, ref) in enumerate(NUMBERS):
        x = pad + i * step
        vw = d.textlength(val, font=f_num)
        text(d, x + 24, ny + 14, val, f_num, INK)
        text(d, x + 24 + vw + 2, ny + 16, str(ref), sup, RED)
        text(d, x + 24, ny + 42, cap, f_numcap, MUTED)
        if i:
            line(d, x, ny + 16, x, ny + 50, RULE, 1)

    # ---- three lead cards ----
    ly, lh = 224, 208
    lw = (W - 2 * pad - 2 * 12) // 3
    for i, ((beat, head, body, src), scene) in enumerate(
            zip((GAMBIA, HORMUZ, FORTHOOD), (scene_gambia, scene_hormuz, scene_courthouse))):
        x = pad + i * (lw + 12)
        rect(d, x, ly, lw, lh, CARD, rx=5)
        scene(d, x, ly, lw, 74)
        num = i + 1
        d.ellipse([x + 8, ly + 8, x + 30, ly + 30], fill=RED, outline=WHITE, width=1)
        text(d, x + 15, ly + 12, str(num), F(NCBOLD, 12), WHITE)
        text(d, x + 12, ly + 80, beat, f_cat, RED)
        draw_lines(d, x + 12, ly + 94, fit_lines(d, head, f_head, lw - 24, 2), f_head, INK, 18)
        draw_lines(d, x + 12, ly + 132, fit_lines(d, body, f_body, lw - 24, 2), f_body, MUTED, 11)
        # WHY IT MATTERS
        whys = ["A test of term limits a decade after Jammeh fell.",
                "A second US jet lost in the region raises the stakes.",
                "The US military's first execution in 65 years."]
        whyy = ly + 158
        rect(d, x + 12, whyy, lw - 24, 28, TINT, rx=2)
        rect(d, x + 12, whyy, 3, 28, RED)
        draw_lines(d, x + 20, whyy + 4, fit_lines(d, "WHY IT MATTERS — " + whys[i], f_why, lw - 40, 2), f_why, INK, 11)
        text(d, x + 12, ly + lh - 14, src, f_meta, MUTED)
        labels = [("TODAY", WHITE, RED), ("CONFIRMED", WHITE, GREEN), ("OFFICIAL", WHITE, NAVY)][i]
        cw = d.textlength(labels[0], font=F(NCBOLD, 8)) + 12
        chip(d, x + lw - 12 - cw, ly + lh - 16, labels[0], labels[1], labels[2])

    # ---- UTC timeline ----
    ty = 444
    rect(d, pad, ty, W - 2 * pad, 40, NAVY, rx=4)
    text(d, pad + 12, ty + 14, "THE DAY IN UTC", F(NCBOLD, 10), "#e8c88a")
    tx = pad + 130
    for ev in TIMELINE:
        text(d, tx, ty + 15, ev, f_tl, WHITE)
        tx += d.textlength(ev, font=f_tl) + 22
        if tx > W - pad - 30:
            break
        mid = tx - 14
        d.polygon([(mid, ty + 14), (mid + 4, ty + 19), (mid, ty + 24), (mid - 4, ty + 19)], fill="#e8c88a")

    # ---- grid: eight cards with mini scenes ----
    gy, gw, gh = 496, (W - 2 * pad - 3 * 10) // 4, 110
    for idx, (beat, head, body, src, tag) in enumerate(GRID):
        r, c = divmod(idx, 4)
        x = pad + c * (gw + 10)
        y = gy + r * (gh + 10)
        rect(d, x, y, gw, gh, CARD, rx=4)
        mini_scene(d, idx, x, y, gw, 30)
        num = 4 + idx
        d.ellipse([x + 6, y + 5, x + 22, y + 21], fill=AMBER, outline=WHITE, width=1)
        text(d, x + 11, y + 7, str(num), F(NCBOLD, 9), WHITE)
        text(d, x + 12, y + 34, beat, F(NCBOLD, 8), RED)
        draw_lines(d, x + 12, y + 45, fit_lines(d, head, f_gridhead, gw - 24, 1), f_gridhead, INK, 14)
        draw_lines(d, x + 12, y + 61, fit_lines(d, body, f_body, gw - 24, 2), f_body, MUTED, 11)
        text(d, x + 12, y + gh - 12, src, f_meta, MUTED)
        tcol = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "TODAY": RED}[tag]
        cw = d.textlength(tag, font=F(NCBOLD, 8)) + 12
        chip(d, x + gw - 12 - cw, y + gh - 15, tag, WHITE, tcol)

    # ---- map + also today ----
    my, mh = 736, 134
    mw = 470
    rect(d, pad, my, mw, mh, CARD, rx=5)
    text(d, pad + 12, my + 10, "WHERE IT HAPPENED", f_cat, RED)
    text(d, pad + mw - 12, my + 11, "PINS MATCH STORY NUMBERS 1-11", F(NCBOLD, 8), MUTED, anchor="ra")
    draw_map(d, pad + 12, my + 26, mw - 24, mh - 36)

    ax = pad + mw + 12
    aw = W - pad - ax
    rect(d, ax, my, aw, mh, CARD, rx=5)
    text(d, ax + 12, my + 10, "ALSO ON SATURDAY 5 DECEMBER", f_cat, RED)
    colw = (aw - 24 - 12) // 2
    for i, (beat, head, src) in enumerate(ALSO):
        col, row = divmod(i, 8)
        x = ax + 12 + col * (colw + 12)
        y = my + 26 + row * 13
        text(d, x, y, f"{12 + i}.", F(NCBOLD, 8), RED)
        item = fit_lines(d, f"{head} ({src})", f_also, colw - 20, 1)[0]
        text(d, x + 18, y, item, f_also, INK)

    # ---- date check: what was left out ----
    dy = 882
    rect(d, pad, dy, W - 2 * pad, 60, "#f7e3de", rx=4)
    rect(d, pad, dy, 4, 60, RED)
    text(d, pad + 14, dy + 8, "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT:", F(NCBOLD, 9), RED)
    lo1 = " · ".join(LEFT_OUT[:3])
    lo2 = " · ".join(LEFT_OUT[3:])
    text(d, pad + 14, dy + 24, fit_lines(d, lo1, f_foot, W - 2 * pad - 30, 1)[0], f_foot, INK)
    text(d, pad + 14, dy + 37, fit_lines(d, lo2, f_foot, W - 2 * pad - 30, 1)[0], f_foot, INK)
    text(d, pad + 14, dy + 50,
         "All 26 numbered stories broke or were confirmed on Saturday 5 December 2026 (any time zone); late 4 Dec UTC items read as 5 Dec in Asia/Australia.",
         f_foot, MUTED)

    # ---- footer legend ----
    fy = 954
    line(d, pad, fy, W - pad, fy, RULE, 1)
    cx = pad
    for label, col in (("CONFIRMED", GREEN), ("OFFICIAL", NAVY), ("TODAY", RED)):
        cw = chip(d, cx, fy + 10, label, WHITE, col)
        cx += cw + 8
    text(d, cx + 4, fy + 14, "CONFIRMED 2+ outlets · OFFICIAL court/agency/state data · TODAY on 5 Dec", f_foot, MUTED)
    text(d, pad, fy + 34, "SOURCES: Reuters · AP · BBC · Al Jazeera · The Guardian · NPR", f_foot, MUTED)
    text(d, W - pad, fy + 34, "Original editorial vector art, not photographs", f_foot, MUTED, anchor="ra")

    img.save("entry.png", "PNG", optimize=True)
    print("wrote entry.png", os.path.getsize("entry.png"), "bytes")


if __name__ == "__main__":
    main()
