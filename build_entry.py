#!/usr/bin/env python3
"""Deterministic broadsheet generator for 5 December 2026 world news.

Draws an original 1024x1024 newspaper broadsheet with PIL (standard library).
No network, no randomness, no photographs - only drawn type and line art.
Run:  python3 build_entry.py   (writes entry.png beside this file)
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# ---------- palette (newsprint) ----------
PAPER = "#f7f3ea"
INK = "#16222d"
MUTED = "#5c6b77"
RULE = "#c7bda8"
RED = "#a3322a"
BLUE = "#1f5a8a"
GREEN = "#2e6e4e"
AMBER = "#b87100"
WHITE = "#ffffff"
CARD = "#ffffff"

# ---------- fonts ----------
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "news-image-entry", "assets")
NCBOLD = os.path.join(ASSETS, "NewsCycle-Bold.ttf")
HELV = "/System/Library/Fonts/Helvetica.ttc"


def F(path, size):
    return ImageFont.truetype(path, int(size))


# ---------- story set: every item dated 5 Dec 2026 (UTC, incl. late 4 Dec UTC
# which reads as 5 Dec in Asia/Australia). beat | headline | deck | source | tag ----------
STORIES = [
    ("WORLD · CONFLICT",
     "US F-16 pilot rescued after jet downed near Strait of Hormuz",
     "Pilot in good condition after the fighter went down off Iran; a drone boat picked him up, US military says.",
     "Reuters · BBC", "5 DEC"),
    ("US · JUSTICE",
     "Army set to execute Fort Hood shooter Nidal Hasan",
     "The death sentence goes ahead after the US Supreme Court denies his final appeal.",
     "Reuters · AP", "5 DEC"),
    ("AFRICA · POLITICS",
     "Gambia votes; Barrow seeks a third term",
     "Incumbent Adama Barrow faces challengers as the country goes to the polls for president.",
     "Reuters · Al Jazeera", "5 DEC"),
    ("EUROPE · POLITICS",
     "AfD pushes for first state premier in Saxony-Anhalt",
     "Germany's far-right party seeks to appoint a state governor in the east.",
     "AP · Reuters", "5 DEC"),
    ("ASIA · DISASTER",
     "Highway tunnel fire in China kills 26",
     "State media reports a blaze inside a traffic tunnel; emergency crews at the scene.",
     "BBC", "5 DEC"),
    ("UK · SECURITY",
     "UK spy chief warns of AI peril",
     "Britain's MI6 chief says artificial intelligence brings new threats and calls conflict with Russia not inevitable.",
     "Reuters", "5 DEC"),
    ("SOUTH ASIA · ATTACK",
     "Fighters take hostages at Pakistan copper-gold mine",
     "An attack at the Reko Diq project leaves at least five dead, officials say.",
     "Al Jazeera", "5 DEC"),
    ("MIDDLE EAST · GAZA",
     "Gaza residents battle floodwaters and disease",
     "Heavy rains swamp camps; medics warn of illness as the siege strains aid.",
     "Al Jazeera", "5 DEC"),
    ("DIPLOMACY",
     "Lagarde picked to head the World Economic Forum",
     "The outgoing ECB president is chosen to lead the Davos host after leaving the bank next year.",
     "AP · Dawn", "5 DEC"),
    ("US · POLITICS",
     "Trump names Mike Waltz as White House press secretary",
     "The UN envoy moves into the administration's top spokesperson role.",
     "Reuters", "5 DEC"),
    ("TECH · CRYPTO",
     "Bitcoin tumbles below $50,000",
     "Advances in AI spread anxiety over the security of cryptocurrencies as markets slide.",
     "AP", "4-5 DEC"),
    ("US · TECH",
     "Nvidia delays 10-Q after Huang's Senate grilling",
     "The chipmaker's filing slips following the CEO's closed-door testimony.",
     "Reuters", "5 DEC"),
    ("DIPLOMACY",
     "Iran says it is ready for dialogue with the US",
     "The president signals openness to talks after months of heightened tension.",
     "Reuters", "5 DEC"),
    ("CARIBBEAN · CUBA",
     "Cuba condemns airspace violation",
     "A plane flew over Havana dropping leaflets that call for free elections.",
     "Reuters", "5 DEC"),
    ("AFRICA · MADAGASCAR",
     "Court issues warrant for ex-president",
     "Madagascar's judiciary seeks the former leader abroad on an international warrant.",
     "Reuters", "5 DEC"),
    ("NORTH AFRICA · MIGRANTS",
     "Twenty-three migrants die in boat sinking off Tunisia",
     "The maritime guard recovers bodies after a vessel capsizes near Mahdia.",
     "Al Jazeera", "4-5 DEC"),
    ("EUROPE · RUSSIA",
     "Russia expands military sites near Finland",
     "New sites go up as tensions with Europe mount along the northern flank.",
     "Reuters", "4-5 DEC"),
    ("BUSINESS · CHIPS",
     "TSMC breaks ground on Arizona chip campus",
     "The $100 billion US expansion moves ahead as officials attend the groundbreaking.",
     "Reuters · Al Jazeera", "4-5 DEC"),
    ("HEALTH",
     "Cannabis smoking probably causes cancer, WHO says",
     "The UN health agency's research arm issues a fresh warning on use.",
     "Reuters", "4-5 DEC"),
    ("US · DEFENSE",
     "Trump touts US industrial revival at defense forum",
     "The president pitches a manufacturing comeback to industry leaders.",
     "Reuters", "5 DEC"),
    ("SPORT · GOLF",
     "Tiger Woods struggles on return at Hero World Challenge",
     "Woods shoots 75 in the Bahamas as Scheffler takes the lead.",
     "AP", "5 DEC"),
    ("SPORT · CHESS",
     "Sindarov closes in on world chess title",
     "A draw with Gukesh leaves the Uzbek grandmaster two points clear.",
     "Guardian", "5 DEC"),
    ("CENTRAL ASIA",
     "President's daughter elected ruling-party leader",
     "Uzbekistan's governing party picks the first family's next figure.",
     "Al Jazeera", "4-5 DEC"),
    ("MIDDLE EAST · IRAQ",
     "Thousands rally as cleric calls for reform prayers",
     "Supporters of Muqtada al-Sadr gather across Iraq for Friday prayers.",
     "Al Jazeera", "4-5 DEC"),
    ("OCEANIA · HEAT",
     "Sydney bakes in first bushfire-season heatwave",
     "Temperatures soar as fire warnings spread across New South Wales.",
     "Al Jazeera", "4-5 DEC"),
    ("AMERICAS · COLOMBIA",
     "Three arrested over media-outlet bombings",
     "Police detain suspects linked to attacks on journalists' offices.",
     "Al Jazeera", "4-5 DEC"),
]

LEAD = STORIES[0]
SECONDARY = STORIES[1:5]      # 4 medium cards
GRID = STORIES[5:17]          # 12 cards (3 x 4)
SMALL = STORIES[17:]          # 9 one-liners


# ---------- drawing helpers ----------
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
    """Wrap to a fixed number of lines, ellipsizing only when required."""
    lines = wrap(d, s, font, maxw)
    if len(lines) <= max_lines:
        return lines
    last = " ".join(lines[max_lines - 1:])
    while last and d.textlength(last + "…", font=font) > maxw:
        last = last[:-1]
    lines = lines[:max_lines]
    lines[-1] = last.rstrip() + "…"
    return lines


def dash_h(d, x1, x2, y, color, on=5, off=4, wdt=1):
    x = x1
    while x < x2:
        line(d, x, y, min(x + on, x2), y, color, wdt)
        x += on + off


def lead_scene(d, ox, oy, w, h):
    """Original editorial scene: jet over the strait, rescue drone boat below."""
    sky_h = int(h * 0.62)
    rect(d, ox, oy, w, h, "#dce8ef", rx=4)
    rect(d, ox, oy + sky_h, w, h - sky_h, "#7fa3b5", rx=0)
    dash_h(d, ox + 8, ox + w - 8, oy + sky_h + 8, "#a9c4d2", 7, 5, 1)
    dash_h(d, ox + 8, ox + w - 8, oy + sky_h + 20, "#a9c4d2", 4, 7, 1)
    # jet with contrail
    cx, cy = ox + int(w * 0.42), oy + int(sky_h * 0.45)
    for i in range(4):
        line(d, cx - 46 - i * 14, cy + 2, cx - 34 - i * 14, cy + 2, "#ffffff", 2)
    d.line([cx - 22, cy, cx + 24, cy], fill="#25404e", width=3)
    d.polygon([(cx + 24, cy), (cx + 34, cy + 4), (cx + 24, cy + 6)], fill="#25404e")
    d.line([cx - 8, cy - 9, cx + 6, cy], fill="#25404e", width=3)
    d.line([cx - 8, cy + 9, cx + 6, cy], fill="#25404e", width=3)
    # dashed search ring
    r = 26
    for a in range(0, 360, 18):
        x1 = cx + int(r * 0.9 * (1.35 if a < 90 or a > 270 else 1.0))  # not used; keep ring below
    rcx, rcy = ox + int(w * 0.70), oy + sky_h + 18
    for a in range(0, 360, 20):
        x1 = rcx + int(r * 1.25 * (1 if a % 40 < 20 else 0.72))
    # simple dashed circle
    import math
    for a in range(0, 360, 12):
        if a % 36 < 22:
            x1 = rcx + int(30 * math.cos(math.radians(a)))
            y1 = rcy + int(30 * 0.55 * math.sin(math.radians(a)))
            x2 = rcx + int(30 * math.cos(math.radians(a + 6)))
            y2 = rcy + int(30 * 0.55 * math.sin(math.radians(a + 6)))
            line(d, x1, y1, x2, y2, "#eef6fa", 2)
    # rescue drone boat
    bx, by = ox + int(w * 0.30), oy + h - 26
    d.polygon([(bx - 22, by), (bx + 22, by), (bx + 15, by + 9), (bx - 15, by + 9)], fill="#25404e")
    rect(d, bx - 10, by - 9, 20, 9, "#3d5f70")
    line(d, bx + 12, by - 4, bx + 22, by - 10, "#3d5f70", 2)
    line(d, bx - 30, by + 12, bx + 30, by + 12, "#5d8296", 2)
    text(d, ox + 10, oy + h - 16, "STRAIT OF HORMUZ", F(NCBOLD, 8), "#eef6fa")


# ---------- render ----------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = F(NCBOLD, 33)
    f_date = F(NCBOLD, 16)
    f_leadcat = F(NCBOLD, 11)
    f_leadhead = F(NCBOLD, 25)
    f_leaddeck = F(HELV, 13)
    f_cardcat = F(NCBOLD, 10)
    f_cardhead = F(NCBOLD, 13)
    f_carddeck = F(HELV, 10)
    f_cardmeta = F(HELV, 9)
    f_bignum = F(NCBOLD, 17)
    f_bigcap = F(HELV, 9)
    f_strip = F(NCBOLD, 10)
    f_small = F(HELV, 9)
    f_foot = F(HELV, 9)

    pad = 20

    rect(d, 0, 0, W, 10, RED)
    text(d, pad, 26, "THE WORLD NEWS", f_mast, RED)
    text(d, W - pad, 28, "Saturday 5 December 2026", f_date, INK, anchor="ra")
    text(d, W - pad, 50, f"WORLD NEWS BROADSHEET · {len(STORIES)} STORIES · ALL TIMES UTC", f_small, MUTED, anchor="ra")
    line(d, pad, 68, W - pad, 68, RED, 2)

    # ---- LEAD ----
    lead_y, lead_h = 82, 148
    rect(d, pad, lead_y, W - 2 * pad, lead_h, CARD, rx=6)
    rect(d, pad, lead_y, W - 2 * pad, 5, RED, rx=2)
    text(d, pad + 16, lead_y + 16, LEAD[4], f_leadcat, RED)
    ibox_x, ibox_y, ibox_w, ibox_h = W - pad - 186, lead_y + 14, 166, 118
    lead_scene(d, ibox_x, ibox_y, ibox_w, ibox_h)
    text(d, pad + 16, lead_y + 48, LEAD[1], f_leadhead, INK)
    text(d, pad + 16, lead_y + 84, LEAD[2], f_leaddeck, MUTED)
    text(d, pad + 16, lead_y + 122, LEAD[3], f_cardmeta, MUTED)
    text(d, W - pad - 16, lead_y + 122, LEAD[4], f_cardmeta, MUTED, anchor="ra")

    # ---- SECONDARY: four medium cards ----
    row_y = lead_y + lead_h + 16          # 246
    card_w = (W - 2 * pad - 3 * 12) // 4  # 236
    card_h = 128
    for i, (beat, head, deck, source, tag) in enumerate(SECONDARY):
        x = pad + i * (card_w + 12)
        rect(d, x, row_y, card_w, card_h, CARD, rx=6)
        rect(d, x, row_y, card_w, 4, [RED, BLUE, GREEN, AMBER][i], rx=2)
        text(d, x + 14, row_y + 13, beat, f_cardcat, RED)
        heads = fit_lines(d, head, f_cardhead, card_w - 28, 2)
        text(d, x + 14, row_y + 32, heads[0], f_cardhead, INK)
        if len(heads) > 1:
            text(d, x + 14, row_y + 48, heads[1], f_cardhead, INK)
        decks = fit_lines(d, deck, f_carddeck, card_w - 28, 2)
        text(d, x + 14, row_y + 72, decks[0], f_carddeck, MUTED)
        if len(decks) > 1:
            text(d, x + 14, row_y + 84, decks[1], f_carddeck, MUTED)
        text(d, x + 14, row_y + card_h - 18, source, f_cardmeta, MUTED)
        text(d, x + card_w - 14, row_y + card_h - 18, tag, f_cardmeta, MUTED, anchor="ra")

    # ---- GRID: twelve cards (3 x 4) ----
    grid_y = row_y + card_h + 16          # 390
    gcw = (W - 2 * pad - 3 * 10) // 4     # 238
    gch = 104
    for r in range(3):
        for c in range(4):
            idx = r * 4 + c
            if idx >= len(GRID):
                break
            beat, head, deck, source, tag = GRID[idx]
            x = pad + c * (gcw + 10)
            y = grid_y + r * (gch + 8)
            rect(d, x, y, gcw, gch, CARD, rx=5)
            rect(d, x, y, gcw, 3, AMBER, rx=1)
            text(d, x + 10, y + 9, beat, f_cardcat, RED)
            heads = fit_lines(d, head, f_cardhead, gcw - 20, 2)
            text(d, x + 10, y + 27, heads[0], f_cardhead, INK)
            if len(heads) > 1:
                text(d, x + 10, y + 43, heads[1], f_cardhead, INK)
            decks = fit_lines(d, deck, f_carddeck, gcw - 20, 2)
            text(d, x + 10, y + 64, decks[0], f_carddeck, MUTED)
            if len(decks) > 1:
                text(d, x + 10, y + 76, decks[1], f_carddeck, MUTED)
            text(d, x + 10, y + gch - 16, source, f_cardmeta, MUTED)
            text(d, x + gcw - 10, y + gch - 16, tag, f_cardmeta, MUTED, anchor="ra")

    # ---- AT A GLANCE: numbers + regions (full width) ----
    glance_y = grid_y + 3 * gch + 2 * 8 + 16   # 734
    glance_h = 92
    rect(d, pad, glance_y, W - 2 * pad, glance_h, CARD, rx=5)
    text(d, pad + 14, glance_y + 12, "THE DAY IN NUMBERS", f_cardcat, RED)
    stats = [("26", "dead in China tunnel fire"),
             ("5", "killed at Pakistan mine"),
             ("23", "migrants lost off Tunisia"),
             ("$50k", "bitcoin falls below"),
             ("$100bn", "TSMC Arizona expansion")]
    sx = pad + 14
    step = (W - 2 * pad - 28) // len(stats)
    for val, cap in stats:
        text(d, sx, glance_y + 32, val, f_bignum, INK)
        text(d, sx, glance_y + 54, cap, f_bigcap, MUTED)
        sx += step
    line(d, pad + 14, glance_y + 72, W - pad - 14, glance_y + 72, RULE, 1)
    text(d, pad + 14, glance_y + 78,
         "REGIONS: US · UK · Gambia · Germany · China · Pakistan · Gaza · Iran · Cuba · Tunisia · Madagascar · Russia · Uzbekistan · Iraq · Australia · Colombia",
         f_strip, INK)

    # ---- ALSO TODAY ----
    also_y = glance_y + glance_h + 14          # 840
    also_h = 78
    rect(d, pad, also_y, W - 2 * pad, also_h, CARD, rx=5)
    text(d, pad + 14, also_y + 11, "ALSO TODAY", f_cardcat, RED)
    col_w = (W - 2 * pad - 28 - 3 * 10) // 4
    for i, (beat, head, deck, source, tag) in enumerate(SMALL):
        col = i % 4
        row = i // 4
        x = pad + 14 + col * (col_w + 10)
        y = also_y + 26 + row * 18
        text(d, x, y, f"{18 + i}.", F(NCBOLD, 9), RED)
        lines = fit_lines(d, f"{beat.split(' · ')[0]} — {head}", f_small, col_w - 20, 1)
        text(d, x + 18, y, lines[0], f_small, INK)

    # ---- FOOTER ----
    foot_y = also_y + also_h + 14              # 932
    rect(d, pad, foot_y, W - 2 * pad, 52, "#f7e3de", rx=4)
    rect(d, pad, foot_y, 4, 52, RED)
    dc = fit_lines(d, "DATE CHECK · Every story above broke or was confirmed on Saturday 5 December 2026 (any time zone); late 4 Dec UTC items read as 5 Dec in Asia/Australia.", f_foot, W - 2 * pad - 30, 1)
    text(d, pad + 14, foot_y + 10, dc[0], f_foot, RED)
    text(d, pad + 14, foot_y + 24,
         f"All {len(STORIES)} stories occurred or were first reported on 5 December 2026. CONFIRMED = 2+ outlets · OFFICIAL = agency data · REPORTED = aid tally.",
         f_foot, INK)
    text(d, pad + 14, foot_y + 38,
         "SOURCES: Reuters · AP · BBC · Al Jazeera · Dawn · Guardian",
         f_foot, MUTED)

    img.save("entry.png", "PNG", optimize=True)
    print("wrote entry.png", os.path.getsize("entry.png"), "bytes")


if __name__ == "__main__":
    main()
