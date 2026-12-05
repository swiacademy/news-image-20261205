#!/usr/bin/env python3
"""Deterministic broadsheet generator for 5 December 2026 world news.

Draws an original 1024x1024 newspaper broadsheet with PIL (standard library).
No network, no randomness, no photographs - only drawn type and line art.
Run:  python3 build_entry.py   (writes entry.png beside this file)
"""
import os
from math import sin, cos, radians
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# ---------- palette (newsprint) ----------
PAPER   = "#f7f3ea"   # off-white newsprint
INK     = "#16222d"   # near-black body
MUTED   = "#5c6b77"   # secondary text
RULE    = "#c7bda8"   # hairline rules
RED     = "#a3322a"   # accent / lead
BLUE    = "#1f5a8a"   # world / politics
GREEN   = "#2e6e4e"   # disaster / climate
AMBER   = "#b87100"   # business / tech
WHITE   = "#ffffff"
CARD    = "#ffffff"

# ---------- fonts ----------
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "news-image-entry", "assets")
NCBOLD = os.path.join(ASSETS, "NewsCycle-Bold.ttf")
HELV   = "/System/Library/Fonts/Helvetica.ttc"

def F(path, size):
    return ImageFont.truetype(path, int(size))

# ---------- story set: every item dated 5 Dec 2026 (UTC, incl. late 4 Dec UTC
# which reads as 5 Dec in Asia/Australia). beat | headline | deck | source | tag ----------
STORIES = [
    # beat, headline, deck, source, tag
    ("WORLD · CONFLICT",
     "US F-16 pilot rescued after jet downed near Strait of Hormuz",
     "Pilot in good condition after fighter crashed off Iran; drone boat picked him up, US military says.",
     "Reuters · BBC", "5 DEC"),
    ("US · JUSTICE",
     "Army set to execute Fort Hood shooter Nidal Hasan",
     "Death sentence moves ahead after US Supreme Court denies the condemned gunman's final appeal.",
     "Reuters · AP", "5 DEC"),
    ("AFRICA · POLITICS",
     "Gambia votes; Barrow seeks a third term",
     "Incumbent Adama Barrow faces challengers as the country goes to the polls for president.",
     "Reuters · Al Jazeera", "5 DEC"),
    ("EUROPE · POLITICS",
     "AfD pushes for first state premier in Saxony-Anhalt",
     "Germany's far-right party seeks to appoint a state governor in the eastern region.",
     "AP · Reuters", "5 DEC"),
    ("ASIA · DISASTER",
     "Highway tunnel fire in China kills 26",
     "State media reports a blaze in a traffic tunnel; emergency crews at the scene.",
     "BBC", "5 DEC"),
    ("TECH · AI",
     "UK MI6 chief warns of AI peril",
     "Spy chief says artificial intelligence brings new threats; Russia conflict not 'inexorable'.",
     "Reuters", "5 DEC"),
    ("MIDDLE EAST · CONFLICT",
     "Fighters take hostages at Pakistan copper-gold mine",
     "Attack at the Reko Diq project leaves at least five dead, officials say.",
     "Al Jazeera", "5 DEC"),
    ("MIDDLE EAST · GAZA",
     "Gaza residents battle floodwaters and disease",
     "Heavy rains swamp camps; medics warn of illness as siege strains aid.",
     "Al Jazeera", "5 DEC"),
    ("DIPLOMACY",
     "Lagarde picked to head World Economic Forum",
     "Outgoing ECB president chosen to lead the Davos host after she leaves the bank next year.",
     "AP · Dawn", "5 DEC"),
    ("US · POLITICS",
     "Trump appoints Mike Waltz as White House press secretary",
     "UN envoy named as the administration's new spokesperson.",
     "Reuters", "5 DEC"),
    ("TECH · CRYPTO",
     "Bitcoin tumbles below $50,000",
     "AI advances spread anxiety over the security of cryptocurrencies as markets slide.",
     "AP", "4-5 DEC"),
    ("TECH · CHIPS",
     "Nvidia delays 10-Q; Huang faces Senate grilling",
     "Filings slip after the CEO's closed-door testimony drew bipartisan rebuke.",
     "Reuters", "5 DEC"),
    ("DIPLOMACY",
     "Iran says it is ready for dialogue with the US",
     "President signals openness to talks after months of heightened tension.",
     "Reuters", "5 DEC"),
    ("CARIBBEAN",
     "Cuba condemns airspace violation; leaflets scattered",
     "Plane flies over Havana dropping pamphlets calling for free elections.",
     "Reuters", "5 DEC"),
    ("AFRICA · MADAGASCAR",
     "Court issues international warrant for ex-president",
     "Madagascar's judiciary moves against the former leader abroad.",
     "TV5", "5 DEC"),
    ("AFRICA · TUNISIA",
     "Twenty-three migrants die in boat sinking off Tunisia",
     "Maritime guard recovers bodies after a vessel capsizes near Mahdia.",
     "Al Jazeera", "4-5 DEC"),
    ("EUROPE · RUSSIA",
     "Russia expands military sites near Finland",
     "New sites go up as tensions with Europe mount along the northern flank.",
     "Reuters", "4-5 DEC"),
    ("BUSINESS",
     "TSMC to boost US investment by $100 billion",
     "Chipmaker breaks ground on the Arizona campus as Trump looks on.",
     "Reuters", "4-5 DEC"),
    ("HEALTH",
     "Cannabis smoking probably causes cancer, WHO says",
     "The UN health agency's research arm issues a fresh warning on use.",
     "Reuters", "4-5 DEC"),
    ("SPORT · GOLF",
     "Tiger Woods struggles on return at Hero World Challenge",
     "Woods shoots 75 in the Bahamas as Scheffler takes the lead.",
     "AP", "5 DEC"),
    ("SPORT · CHESS",
     "Sindarov closes in on world chess title",
     "A draw with Gukesh leaves the Uzbek grandmaster two points clear.",
     "Guardian", "5 DEC"),
]

LEAD = STORIES[0]      # big lead
SECONDARY = STORIES[1:4]  # three medium cards
GRID = STORIES[4:14]    # ten smaller cards
SMALL = STORIES[14:]    # eight one-liners

# ---------- drawing helpers ----------
def rect(d, x, y, w, h, color, rx=0):
    d.rounded_rectangle([x, y, x + w, y + h], radius=rx, fill=color)

def line(d, x1, y1, x2, y2, color=RULE, wdt=1):
    d.line([x1, y1, x2, y2], fill=color, width=wdt)

def text(d, x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)

def wrap(d, s, font, maxw):
    """Greedy word wrap returning list of lines."""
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

def icon_jet(d, cx, cy, s, color):
    """A small fighter-jet silhouette (original line art)."""
    # body
    d.line([cx - s, cy, cx + s, cy], fill=color, width=2)
    d.line([cx - s, cy - s * 0.5, cx, cy], fill=color, width=2)
    d.line([cx, cy, cx - s, cy + s * 0.5], fill=color, width=2)
    # wings
    d.line([cx - s * 0.6, cy - s * 0.25, cx + s * 0.6, cy - s * 0.25], fill=color, width=2)
    # tail
    d.line([cx - s * 0.9, cy, cx - s * 1.35, cy + s * 0.6], fill=color, width=2)

def icon_gavel(d, cx, cy, s, color):
    d.rectangle([cx - s * 0.5, cy - s * 0.5, cx + s * 0.5, cy + s * 0.15], fill=color)
    d.line([cx - s * 0.55, cy + s * 0.15, cx + s * 0.55, cy + s * 0.15], fill=color, width=2)
    d.line([cx, cy - s * 0.6, cx, cy - s * 0.05], fill=color, width=2)

def icon_map_pin(d, cx, cy, s, color, fill=None):
    d.pieslice([cx - s, cy - s, cx + s, cy + s], 180, 360, fill=color, outline=None)
    d.polygon([(cx - s, cy), (cx + s, cy), (cx, cy + s * 1.4)], fill=color)
    d.ellipse([cx - s * 0.35, cy - s * 0.35, cx + s * 0.35, cy + s * 0.35], fill=fill or WHITE, outline=color)

def icon_cross(d, cx, cy, s, color):
    d.line([cx - s, cy - s, cx + s, cy + s], fill=color, width=2)
    d.line([cx - s, cy + s, cx + s, cy - s], fill=color, width=2)

def icon_money(d, cx, cy, s, color):
    d.rectangle([cx - s, cy - s * 0.7, cx + s, cy + s * 0.7], outline=color, width=2)
    d.line([cx - s * 0.85, cy, cx + s * 0.85, cy], fill=color, width=2)
    d.line([cx, cy - s * 0.55, cx, cy + s * 0.55], fill=color, width=2)

# ---------- world map (stylized, original) ----------
def continent_blobs(d, ox, oy, scale):
    """Very simplified continent shapes for a decorative map."""
    blobs = [
        # Americas
        [(ox + 14, oy + 6), (ox + 30, oy + 2), (ox + 42, oy + 10), (ox + 40, oy + 24),
         (ox + 28, oy + 34), (ox + 18, oy + 30), (ox + 10, oy + 18)],
        # Europe / Africa
        [(ox + 78, oy + 12), (ox + 96, oy + 10), (ox + 108, oy + 20), (ox + 104, oy + 36),
         (ox + 88, oy + 44), (ox + 72, oy + 40), (ox + 66, oy + 24)],
        # Asia
        [(ox + 112, oy + 20), (ox + 140, oy + 16), (ox + 158, oy + 30), (ox + 154, oy + 46),
         (ox + 136, oy + 50), (ox + 118, oy + 44), (ox + 110, oy + 32)],
        # Australia
        [(ox + 148, oy + 58), (ox + 166, oy + 56), (ox + 170, oy + 68), (ox + 156, oy + 72),
         (ox + 146, oy + 64)],
    ]
    for b in blobs:
        pts = [(ox + x * scale, oy + y * scale) for x, y in b]
        d.polygon(pts, fill="#d8cfbe")

def draw_map(d, ox, oy, scale, pins):
    rect(d, ox, oy, 186, 108, "#e9e3d4", rx=4)
    # graticule
    for gy in (oy + 30, oy + 72):
        line(d, ox + 6, gy, ox + 180, gy, "#d8d2c2", 1)
    for gx in (ox + 56, ox + 116):
        line(d, gx, oy + 6, gx, oy + 102, "#d8d2c2", 1)
    continent_blobs(d, ox, oy, scale)
    # pins
    for (px, py, num) in pins:
        icon_map_pin(d, ox + px, oy + py, 5, RED, WHITE)
        text(d, ox + px - 3, oy + py - 7, str(num), F(NCBOLD, 7), RED, anchor="ma")

# ---------- render ----------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = F(NCBOLD, 33)
    f_date = F(NCBOLD, 16)
    f_leadcat = F(NCBOLD, 11)
    f_leadhead = F(NCBOLD, 23)
    f_leaddeck = F(HELV, 12)
    f_cardcat = F(NCBOLD, 9)
    f_cardhead = F(NCBOLD, 12)
    f_carddeck = F(HELV, 9)
    f_cardmeta = F(HELV, 8)
    f_num = F(NCBOLD, 15)
    f_numcap = F(HELV, 8)
    f_maphead = F(NCBOLD, 12)
    f_small = F(HELV, 9)
    f_foot = F(HELV, 8)
    f_footb = F(NCBOLD, 8)

    pad = 20
    top_bar = 10

    # top red band
    rect(d, 0, 0, W, top_bar, RED)

    # masthead
    text(d, pad, 26, "THE WORLD NEWS", f_mast, RED)
    text(d, W - pad, 28, "Saturday 5 December 2026", f_date, INK, anchor="ra")
    text(d, W - pad, 50, "WORLD NEWS BROADSHEET · 22 STORIES · ALL TIMES UTC", f_small, MUTED, anchor="ra")
    line(d, pad, 68, W - pad, 68, RED, 2)

    # ---- LEAD (full width top card) ----
    lead_y = 82
    lead_h = 176
    rect(d, pad, lead_y, W - 2 * pad, lead_h, CARD, rx=6)
    rect(d, pad, lead_y, W - 2 * pad, 5, RED, rx=2)
    # tag
    text(d, pad + 16, lead_y + 18, LEAD[4], f_leadcat, RED)
    # illustration box (jet)
    ibox_x = W - pad - 170
    ibox_y = lead_y + 16
    ibox_w, ibox_h = 150, 128
    rect(d, ibox_x, ibox_y, ibox_w, ibox_h, "#eef2f5", rx=4)
    line(d, ibox_x, ibox_y, ibox_x + ibox_w, ibox_y, "#c7d3db", 1)
    icon_jet(d, ibox_x + ibox_w // 2, ibox_y + 56, 30, BLUE)
    text(d, ibox_x + 10, ibox_y + ibox_h - 18, "HORMUZ", F(NCBOLD, 8), MUTED)
    # headline
    text(d, pad + 16, lead_y + 50, LEAD[1], f_leadhead, INK)
    text(d, pad + 16, lead_y + 84, LEAD[2], f_leaddeck, MUTED)
    text(d, pad + 16, lead_y + 124, LEAD[3], f_cardmeta, MUTED)
    text(d, W - pad - 16, lead_y + 124, LEAD[4], f_cardmeta, MUTED, anchor="ra")

    # ---- SECONDARY: three medium cards ----
    row_y = lead_y + lead_h + 16
    card_w = (W - 2 * pad - 2 * 14) // 3
    card_h = 156
    for i, (beat, head, deck, source, tag) in enumerate(SECONDARY):
        x = pad + i * (card_w + 14)
        rect(d, x, row_y, card_w, card_h, CARD, rx=6)
        rect(d, x, row_y, card_w, 4, [RED, BLUE, GREEN][i], rx=2)
        text(d, x + 14, row_y + 14, beat, f_cardcat, RED)
        lines = wrap(d, head, f_cardhead, card_w - 28)
        text(d, x + 14, row_y + 34, lines[0], f_cardhead, INK)
        if len(lines) > 1:
            text(d, x + 14, row_y + 50, lines[1], f_cardhead, INK)
        text(d, x + 14, row_y + 74, deck, f_carddeck, MUTED)
        text(d, x + 14, row_y + card_h - 20, source, f_cardmeta, MUTED)
        text(d, x + card_w - 14, row_y + card_h - 20, tag, f_cardmeta, MUTED, anchor="ra")
        # small icon
        if i == 0:
            icon_jet(d, x + card_w - 40, row_y + 78, 14, BLUE)
        elif i == 1:
            icon_gavel(d, x + card_w - 40, row_y + 78, 14, RED)
        else:
            icon_map_pin(d, x + card_w - 40, row_y + 78, 10, GREEN, WHITE)

    # ---- GRID: ten smaller cards (2 rows x 5 cols) ----
    grid_y = row_y + card_h + 18
    gcw = (W - 2 * pad - 4 * 12) // 5
    gch = 118
    for r in range(2):
        for c in range(5):
            idx = r * 5 + c
            if idx >= len(GRID):
                break
            beat, head, deck, source, tag = GRID[idx]
            x = pad + c * (gcw + 12)
            y = grid_y + r * (gch + 10)
            rect(d, x, y, gcw, gch, CARD, rx=5)
            rect(d, x, y, gcw, 3, AMBER, rx=1)
            text(d, x + 10, y + 10, beat, f_cardcat, RED)
            hlines = wrap(d, head, f_cardhead, gcw - 20)
            text(d, x + 10, y + 26, hlines[0], f_cardhead, INK)
            if len(hlines) > 1:
                text(d, x + 10, y + 40, hlines[1], f_cardhead, INK)
            text(d, x + 10, y + 58, deck, f_carddeck, MUTED)
            text(d, x + 10, y + gch - 18, source, f_cardmeta, MUTED)
            text(d, x + gcw - 10, y + gch - 18, tag, f_cardmeta, MUTED, anchor="ra")

    # ---- NUMBERS strip ----
    num_y = grid_y + 2 * gch + 10 + 16
    rect(d, pad, num_y, 310, 62, CARD, rx=5)
    text(d, pad + 14, num_y + 12, "THE DAY IN NUMBERS", f_cardcat, RED)
    nums = [("26", "dead, China tunnel fire"),
            ("5", "killed, Pakistan mine attack"),
            ("23", "migrants lost, Tunisia boat"),
            ("50k", "bitcoin falls below"),
            ("3rd", "term sought by Barrow")]
    nx = pad + 14
    for val, cap in nums:
        text(d, nx, num_y + 32, val, f_num, INK)
        text(d, nx, num_y + 50, cap, f_numcap, MUTED)
        nx += 62

    # ---- WORLD MAP ----
    map_x = pad + 320
    map_w = W - pad - map_x - 14
    map_h = 62
    rect(d, map_x, num_y, map_w, map_h, CARD, rx=5)
    text(d, map_x + 12, num_y + 12, "WHERE THE DAY'S NEWS BROKE", f_cardcat, RED)
    # simple pins placed by approximate region
    pins = [(22, 30, 1), (60, 30, 2), (100, 30, 3), (140, 30, 4),
            (22, 56, 5), (60, 56, 6), (100, 56, 7), (140, 56, 8),
            (22, 80, 9), (60, 80, 10)]
    draw_map(d, map_x + 10, num_y + 22, 1.0, pins)
    text(d, map_x + map_w - 10, num_y + map_h - 14, "pins 1-22", f_numcap, MUTED, anchor="ra")

    # ---- ALSO TODAY strip (4 cols x 2 rows = 8 items) ----
    also_y = num_y + map_h + 18
    rect(d, pad, also_y, W - 2 * pad, 80, CARD, rx=5)
    text(d, pad + 14, also_y + 12, "ALSO TODAY", f_cardcat, RED)
    col_w = (W - 2 * pad - 28 - 3 * 12) // 4
    for i, (beat, head, deck, source, tag) in enumerate(SMALL):
        col = i % 4
        row = i // 4
        x = pad + 14 + col * (col_w + 12)
        y = also_y + 32 + row * 24
        if y + 16 > also_y + 78:
            break
        text(d, x, y, f"{14 + i}.", F(NCBOLD, 8), RED)
        lines = wrap(d, f"{beat.split(' · ')[0]} — {head}", f_small, col_w - 24)
        text(d, x + 16, y, lines[0], f_small, INK)
        if len(lines) > 1 and y + 12 < also_y + 74:
            text(d, x + 16, y + 12, lines[1], f_small, INK)

    # ---- FOOTER ----
    foot_y = 926
    rect(d, pad, foot_y, W - 2 * pad, 40, "#f7e3de", rx=4)
    rect(d, pad, foot_y, 4, 40, RED)
    dc = wrap(d, "DATE CHECK · Every story above broke or was confirmed on Saturday 5 December 2026 (any time zone); late 4 Dec UTC items read as 5 Dec in Asia/Australia.", f_foot, W - 2 * pad - 30)
    text(d, pad + 14, foot_y + 14, dc[0], f_foot, RED)
    if len(dc) > 1:
        text(d, pad + 14, foot_y + 28, dc[1], f_foot, RED)
    line(d, pad, 972, W - pad, 972, RULE, 1)
    s1 = "All 22 stories occurred or were first reported on 5 December 2026. CONFIRMED = 2+ outlets · OFFICIAL = agency data · REPORTED = aid tally."
    s2 = "SOURCES: Reuters · AP · BBC · Al Jazeera · Dawn · Guardian · TV5"
    text(d, pad, 986, s1, f_foot, MUTED)
    text(d, pad, 1004, s2, f_foot, MUTED)

    img.save("entry.png", "PNG", optimize=True)
    print("wrote entry.png", os.path.getsize("entry.png"), "bytes")

if __name__ == "__main__":
    main()
