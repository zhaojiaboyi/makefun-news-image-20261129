#!/usr/bin/env python3
"""Render the news-image-20261129 front page (1024x1024 PNG) with Pillow.

This is the local build tool: it draws entry.png from the story data below.
main.py (stdlib only) is what runs in the grader sandbox; it copies the
committed entry.png to the output directory. Run this file here whenever the
page changes, then commit the new entry.png.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------------------------------
# Palette and type
# --------------------------------------------------------------------------

PAPER = (247, 243, 234)
INK = (26, 24, 21)
SOFT = (84, 78, 68)
RULE = (26, 24, 21)
RED = (168, 32, 26)
NAVY = (29, 58, 110)
GREEN = (30, 122, 60)
AMBER = (146, 102, 0)
CARD_BG = (255, 253, 248)
CARD_EDGE = (203, 196, 180)
MAP_DOT = (150, 143, 126)

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_B = os.path.join(FONT_DIR, "liberation", "LiberationSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "liberation", "LiberationSans-Regular.ttf")
SANS_B = os.path.join(FONT_DIR, "liberation", "LiberationSans-Bold.ttf")
SANS_I = os.path.join(FONT_DIR, "liberation", "LiberationSans-Italic.ttf")

W = H = 1024
MARGIN = 22
CONTENT_W = W - 2 * MARGIN


def font(path, size):
    return ImageFont.truetype(path, size)


# --------------------------------------------------------------------------
# Story data for Sunday 29 November 2026 (researched that day; see notes)
# --------------------------------------------------------------------------

CARDS = [
    {
        "kicker": "EUROPE · ELECTION",
        "level": "REPORTED",
        "head": "Spain: PP wins, Vox surges, right bloc clears majority",
        "body": "Snap election, 97.6% counted: PP 128–133, Vox 63–64 (double 2023), PSOE 110–116. PP+Vox 191–197 clears the 176 majority. Sánchez out after 8 years; turnout highest since 1982.",
        "src": "CNN · The Times · AP · Interior Ministry count, 29 Nov",
        "pin": (-3.7, 40.4),
    },
    {
        "kicker": "UKRAINE · DIPLOMACY",
        "level": "OFFICIAL",
        "head": "Zelenskyy: ready to stop on the contact line",
        "body": "Zelenskyy told Al Jazeera Ukraine is ready to halt fighting along the current front and move to diplomacy — “a very big compromise”. No formal recognition of annexation.",
        "src": "Al Jazeera interview, reported 29 Nov",
        "pin": (30.5, 50.4),
    },
    {
        "kicker": "UKRAINE WAR",
        "level": "CLAIM",
        "head": "Second night over 1,000 drones claimed; strikes kill 6",
        "body": "Russia claimed 1,017 Ukrainian drones downed in 19 regions; AP put Sunday's dead at 6+. Ukraine said Russia launched 140, 101 stopped. Zaporizhzhia, Odesa, Vinnytsia hit.",
        "src": "AP · Reuters · Ukraine Air Force, 29 Nov",
        "pin": (37.5, 47.0),
    },
    {
        "kicker": "MIDDLE EAST · ISRAEL",
        "level": "REPORTED",
        "head": "Netanyahu–Eisenkot talks end with no deal",
        "body": "Two hours at the Kirya in Tel Aviv ended “businesslike”, no agreement, no further meetings planned. Eisenkot's mandate runs to 6 Dec. Saturday's rotation offer led here.",
        "src": "Reuters/Channel 12 · AP, 29 Nov",
        "pin": (34.8, 32.1),
    },
    {
        "kicker": "MIDDLE EAST · YEMEN",
        "level": "OFFICIAL",
        "head": "Pakistan to send troops to Saudi; Houthis threaten ports",
        "body": "Pakistan announced troops for Saudi defence under the Mecca pact — its first deployment, no numbers given. Coalition said a missile toward Riyadh was intercepted.",
        "src": "AP · coalition statement, 29 Nov",
        "pin": (45.0, 20.0),
    },
    {
        "kicker": "MIDDLE EAST · HORMUZ",
        "level": "CLAIM",
        "head": "Iran: tanker mined, strait stays shut",
        "body": "Iranian Navy: a tanker in the restricted eastern Hormuz hit a naval mine and caught fire. Army chief Hatami: the strait stays closed until Iran's conditions are met.",
        "src": "Iranian Navy via Mehr/Al Jazeera, 29 Nov",
        "pin": (58.0, 28.0),
    },
    {
        "kicker": "AFRICA · SUDAN",
        "level": "REPORTED",
        "head": "Drone attacks kill 14 civilians in West Kordofan",
        "body": "Eight died when a drone hit a vehicle heading to Ghubeish market; six of one family died at Khuwairat market. Monitors blamed army drones; the military denied it.",
        "src": "AFP · Radio Dabanga, 29 Nov",
        "pin": (28.5, 12.5),
    },
    {
        "kicker": "EUROPE · MIGRATION",
        "level": "OFFICIAL",
        "head": "Crete: 190 more rescued Sunday; 2,500 now on island",
        "body": "Coast guard took 190 people off 3 boats spotted by Frontex drones; ~2,500 migrants are now on Crete, facilities overwhelmed. Saturday: 1,000+ rescued, 2 bodies on Gavdos.",
        "src": "Reuters · Greek Coast Guard, 29 Nov",
        "pin": (24.8, 35.3),
    },
    {
        "kicker": "EAST ASIA · TAIWAN",
        "level": "OFFICIAL",
        "head": "Beijing: reunification cannot be stopped; Taipei: respect voters",
        "body": "Beijing said Saturday's results cannot alter the cross-strait direction; Taipei urged respect for voters. MND Sunday: 9 PLAN vessels, no aircraft in 24h.",
        "src": "Reuters · TAO/MAC statements, 29 Nov",
        "pin": (121.0, 23.7),
    },
    {
        "kicker": "GLOBAL · SPORT",
        "level": "REPORTED",
        "head": "Antonelli wins Qatar GP; Mercedes 1–2",
        "body": "Kimi Antonelli won at Lusail by 31.476s — his 10th win of the year, first as world champion. Russell 2nd, Piastri 3rd, Verstappen 4th. Fastest lap 1:25.407.",
        "src": "SpeedwayMedia · PaddockNote, 29 Nov",
        "pin": (51.5, 25.4),
    },
    {
        "kicker": "EUROPE · SWITZERLAND",
        "level": "REPORTED",
        "head": "Swiss vote to ease strict arms-export laws",
        "body": "Sunday's referendum backed easing Switzerland's strict arms-export rules, the FT and BBC reported. Headline fact only — no margin claimed here.",
        "src": "FT · BBC World, 29 Nov",
        "pin": (8.2, 46.8),
    },
    {
        "kicker": "SOUTH ASIA · PAKISTAN",
        "level": "REPORTED",
        "head": "11 coal miners abducted and killed in Balochistan",
        "body": "Eleven coal mine workers were abducted and killed by militants in Balochistan, reported Sunday.",
        "src": "The Hindu, 29 Nov",
        "pin": (66.5, 29.5),
    },
    {
        "kicker": "LATIN AMERICA · HONDURAS",
        "level": "REPORTED",
        "head": "Bus plunges into ravine, at least 9 killed",
        "body": "A bus plunged into a ravine in Honduras on Sunday; at least nine people were killed. Emergency responders worked at the wreck of the yellow bus.",
        "src": "NTV World, 29 Nov",
        "pin": (-86.5, 15.2),
    },
]

NUMBERS = [
    ("1,017", "drones Russia claimed downed overnight"),
    ("191–197", "PP+Vox seats, provisional (176 = majority)"),
    ("14", "civilians killed in West Kordofan"),
    ("190", "rescued off Crete on Sunday"),
    ("31.476s", "Antonelli's winning margin, Qatar GP"),
    ("10th", "Antonelli win of the year"),
]

TIMELINE = [
    ("04:00", "Moscow drone window ends — 542 toward the region"),
    ("08:00", "Netanyahu–Eisenkot talks open, Tel Aviv"),
    ("08:42 / 09:53", "LA aftershocks M3.0 / M2.5 (Sat M5.0 mainshock)"),
    ("11:29", "Pakistan troops announcement published"),
    ("14:11", "Sudan West Kordofan attacks first reported"),
    ("19:00", "Spain polls close; results through the evening"),
]

REGION_TABS = [
    ("EUROPE", 8),
    ("MIDDLE EAST", 9),
    ("UKRAINE", 2),
    ("AFRICA", 2),
    ("EAST ASIA", 2),
    ("SE ASIA", 3),
    ("SOUTH ASIA", 2),
    ("N. AMERICA", 2),
    ("LATIN AMERICA", 3),
    ("OCEANIA", 2),
    ("GLOBAL", 5),
]

BRIEFS = [
    ("EUROPE", "Thames Water creditors offer UK govt 'golden share'"),
    ("EUROPE", "Minister warns of more cyber-attacks after DWP hack"),
    ("EUROPE", "Albanian police use drones on Tirana protests"),
    ("EUROPE", "Belarus 'People's Militia' exercise near Lithuania"),
    ("EUROPE", "Hungary lifts entry ban for commander Brovdi"),
    ("M. EAST", "Politician vows Jewish temple at Al-Aqsa (Al Jazeera)"),
    ("M. EAST", "Minister hails death penalty sought vs Palestinian"),
    ("M. EAST", "Iran supreme leader orders intelligence overhaul"),
    ("M. EAST", "Iraq jails 7 French ISIS members for life"),
    ("M. EAST", "Iran's currency hits another record low (AP)"),
    ("M. EAST", "UN chief 'outraged' Sun over Fri MSF killings"),
    ("N. AMERICA", "Two AA jets clip wingtips at Reagan National"),
    ("N. AMERICA", "LA aftershocks pass 100 after Sat M5.0 (USGS)"),
    ("LATIN AM", "Paraguay ex-minister held in Ueno Bank fallout"),
    ("LATIN AM", "Mexico families search prisons for disappeared"),
    ("AFRICA", "DR Congo Ebola deaths pass 6,025"),
    ("E. ASIA", "S. Korea denies sharing intel with Taiwan"),
    ("SE ASIA", "Philippines: China research in its EEZ unauthorized"),
    ("SE ASIA", "Duterte backers reject ICC jurisdiction (GMA)"),
    ("SE ASIA", "100,000+ Filipino farmers get P915m aid (GMA)"),
    ("S. ASIA", "Indian AI startup Rocket shuts down (TechCrunch)"),
    ("OCEANIA", "England seal T20 series by 7 runs (ABC)"),
    ("OCEANIA", "Jack Miller bows out of MotoGP (ABC)"),
    ("GLOBAL", "AP: ICC came up short vetting judges"),
    ("GLOBAL", "Bitcoin ETFs: ~$5.5bn November outflow"),
    ("GLOBAL", "New Balance Japan breach: 3.7m records"),
    ("GLOBAL", "NZ take lead over India in cricket Test"),
]

DATE_CHECK = [
    "Kunar school blast, 10 dead — Sat 28 Nov",
    "Taiwan nine-in-one elections — Sat 28 Nov",
    "Myanmar strikes kill 49 — Sat 28 Nov",
    "MSF watchmen killed, Gaza — Fri 27 Nov",
    "California M5.0, Manhattan Beach — Sat 28 Nov",
    "United Fidelity Bank closed — Fri 27 Nov",
    "Albanese arrives Mexico — Sat 28 Nov",
    "Falklands ITLOS ruling 18–3 — Sat 28 Nov",
    "Macy's 100th parade — Sat 28 Nov",
    "Victoria election, Jess Wilson win — Sat 28 Nov",
    "Iran drone-downing claims — Sat 28 Nov",
    "Black Friday shopping — Fri 27 Nov",
]

# Rough continent outlines (lon, lat) for the dot-grid map. Schematic only.
LAND = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-78, 58), (-70, 55), (-65, 50), (-60, 46), (-65, 44), (-70, 42), (-74, 40),
     (-76, 37), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26),
     (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-83, 9), (-79, 9), (-77, 7),
     (-83, 15), (-90, 14), (-95, 16), (-105, 20), (-110, 23), (-114, 29), (-117, 33),
     (-122, 37), (-124, 46), (-130, 54), (-145, 60), (-158, 58), (-165, 60)],
    [(-45, 60), (-30, 68), (-22, 70), (-20, 76), (-30, 82), (-50, 80), (-58, 76),
     (-55, 70), (-52, 64)],
    [(-77, 7), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -22), (-48, -26), (-52, -33), (-58, -39), (-62, -41),
     (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-73, -47), (-73, -40),
     (-71, -30), (-70, -20), (-70, -18), (-75, -15), (-77, -12), (-81, -5),
     (-80, 1), (-77, 4)],
    [(-17, 15), (-16, 21), (-13, 27), (-9, 31), (-5, 35), (0, 36), (10, 37),
     (11, 34), (20, 32), (30, 31), (32, 31), (34, 28), (35, 24), (37, 22),
     (39, 20), (40, 15), (43, 12), (48, 11), (51, 12), (50, 15), (48, 10),
     (44, 5), (41, -2), (40, -10), (39, -18), (35, -24), (33, -27), (28, -33),
     (20, -35), (17, -32), (15, -27), (13, -20), (12, -15), (13, -10), (9, -5),
     (9, 0), (9, 4), (4, 6), (-2, 5), (-7, 4), (-12, 8), (-15, 11)],
    [(-9, 37), (-9, 43), (-2, 44), (0, 46), (-4, 48), (-1, 50), (2, 51), (5, 53),
     (8, 55), (8, 57), (10, 59), (5, 59), (5, 61), (10, 63), (14, 67), (18, 69),
     (25, 71), (30, 70), (40, 67), (50, 68), (60, 69), (70, 72), (80, 73),
     (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 67), (178, 66), (178, 64), (170, 60), (162, 60), (158, 52),
     (156, 50), (150, 45), (142, 42), (140, 40), (135, 35), (129, 33), (122, 31),
     (120, 26), (115, 23), (110, 20), (108, 15), (107, 12), (105, 8), (103, 5),
     (100, 7), (98, 10), (97, 15), (92, 16), (91, 22), (88, 22), (86, 20),
     (80, 13), (77, 8), (72, 20), (66, 25), (61, 25), (57, 26), (52, 25),
     (50, 29), (48, 30), (50, 26), (55, 24), (59, 22), (55, 17), (52, 15),
     (45, 12), (43, 12), (40, 15), (39, 20), (35, 28), (36, 36), (30, 36),
     (27, 37), (23, 36), (22, 38), (19, 40), (15, 38), (16, 40), (12, 44),
     (8, 44), (3, 43), (3, 42), (0, 39), (-2, 37)],
    [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 42),
     (138, 38), (135, 34), (131, 32)],
    [(95, 5), (100, 2), (105, -3), (110, -6), (115, -7), (120, -9), (125, -9),
     (130, -4), (135, -3), (140, -3), (145, -5), (140, -7), (132, -8), (125, -10),
     (115, -9), (105, -7), (98, 0)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (143, -15),
     (142, -11), (141, -13), (140, -18), (136, -15), (135, -12), (132, -11),
     (126, -14), (122, -17), (117, -20)],
    [(167, -45), (171, -42), (174, -39), (176, -38), (178, -37), (175, -40),
     (172, -43), (169, -46)],
]


# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------

def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, max_w, max_lines=None):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and text_w(draw, lines[-1] + "…", fnt) > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
        if lines:
            lines[-1] += "…"
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, x, y, level, fnt):
    """Draw a verification badge with its left edge at x; return its width."""
    colors = {"OFFICIAL": GREEN, "REPORTED": NAVY, "CLAIM": AMBER}
    bg = colors[level]
    pad = 5
    w = int(text_w(draw, level, fnt)) + 2 * pad
    h = 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + pad, y + 2), level, font=fnt, fill=(255, 255, 255))
    return w


# --------------------------------------------------------------------------
# Map
# --------------------------------------------------------------------------

def _inside(lon, lat, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > lat) != (y2 > lat):
            x_at = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if lon < x_at:
                inside = not inside
    return inside


def draw_map(draw, x, y, w, h, fnt_pin):
    lon0, lon1, lat_top, lat_bot = -180, 180, 80, -60

    def px(lon):
        return x + (lon - lon0) / (lon1 - lon0) * w

    def py(lat):
        return y + (lat_top - lat) / (lat_top - lat_bot) * h

    step = 3.0
    lon = lon0 + step / 2
    while lon < lon1:
        lat = lat_bot + step / 2
        while lat < lat_top:
            if any(_inside(lon, lat, poly) for poly in LAND):
                cx, cy = px(lon), py(lat)
                draw.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=MAP_DOT)
            lat += step
        lon += step

    for idx, card in enumerate(CARDS, start=1):
        lon, lat = card["pin"]
        cx, cy = px(lon), py(lat)
        r = 7
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=1)
        label = str(idx)
        tw = text_w(draw, label, fnt_pin)
        draw.text((cx - tw / 2, cy - 5.5), label, font=fnt_pin, fill=(255, 255, 255))


# --------------------------------------------------------------------------
# Page sections
# --------------------------------------------------------------------------

def draw_masthead(draw):
    f_kick = font(SANS_B, 13)
    kicker = "THE DAY IN ONE PAGE  ·  40 DATED STORIES  ·  11 REGIONS  ·  EVERY STORY CHECKED AGAINST THE DATE"
    draw.text((MARGIN, 14), kicker, font=f_kick, fill=RED)

    title = "SUNDAY 29 NOVEMBER 2026"
    size = 54
    f_title = font(SERIF_B, size)
    while text_w(draw, title, f_title) > CONTENT_W and size > 30:
        size -= 2
        f_title = font(SERIF_B, size)
    draw.text((MARGIN, 30), title, font=f_title, fill=INK)

    y = 30 + size + 6
    draw.rectangle([MARGIN, y, MARGIN + CONTENT_W, y + 3], fill=RULE)
    f_sub = font(SANS, 12.5)
    sub = "Every story below happened or was first reported on Sunday 29 November 2026. Saturday context is labelled where it is used."
    draw.text((MARGIN, y + 6), sub, font=f_sub, fill=SOFT)
    return y + 6 + 16


def draw_numbers(draw, y):
    f_num = font(SANS_B, 21)
    f_lab = font(SANS, 10)
    n = len(NUMBERS)
    cell_w = CONTENT_W / n
    for i, (num, lab) in enumerate(NUMBERS):
        cx = MARGIN + i * cell_w
        if i:
            draw.line([cx, y + 2, cx, y + 36], fill=CARD_EDGE, width=1)
        draw.text((cx + 8, y), num, font=f_num, fill=RED)
        lines = wrap(draw, lab, f_lab, cell_w - 14, max_lines=2)
        draw_lines(draw, cx + 8, y + 24, lines, f_lab, SOFT, 10.5)
    y2 = y + 46
    draw.line([MARGIN, y2, MARGIN + CONTENT_W, y2], fill=CARD_EDGE, width=1)
    return y2 + 5


def draw_timeline(draw, y):
    f_head = font(SANS_B, 11)
    f_time = font(SANS_B, 12)
    f_lab = font(SANS, 10)
    draw.text((MARGIN, y), "SUNDAY IN UTC", font=f_head, fill=NAVY)
    n = len(TIMELINE)
    cell_w = CONTENT_W / n
    ly = y + 28
    draw.line([MARGIN, ly, MARGIN + CONTENT_W, ly], fill=NAVY, width=2)
    for i, (t, lab) in enumerate(TIMELINE):
        cx = MARGIN + i * cell_w + 6
        draw.ellipse([cx - 3, ly - 3, cx + 3, ly + 3], fill=NAVY)
        draw.text((cx, ly - 15), t, font=f_time, fill=INK)
        lines = wrap(draw, lab, f_lab, cell_w - 14, max_lines=2)
        draw_lines(draw, cx, ly + 7, lines, f_lab, SOFT, 10.5)
    return ly + 7 + 22


def draw_tabs(draw, y):
    f_tab = font(SANS_B, 10.5)
    x = MARGIN
    for name, count in REGION_TABS:
        label = f"{name} {count}"
        w = int(text_w(draw, label, f_tab)) + 12
        draw.rounded_rectangle([x, y, x + w, y + 17], radius=3, outline=NAVY, width=1)
        draw.text((x + 6, y + 3), label, font=f_tab, fill=NAVY)
        x += w + 5
    return y + 17 + 8


def draw_card(draw, x, y, w, h, idx, card, fonts):
    f_kick, f_head, f_body, f_src, f_badge, f_num = fonts
    draw.rounded_rectangle([x, y, x + w, y + h], radius=5, fill=CARD_BG, outline=CARD_EDGE, width=1)
    pad = 7
    # number chip
    r = 8
    cx, cy = x + pad + r, y + pad + r
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
    label = str(idx)
    tw = text_w(draw, label, f_num)
    draw.text((cx - tw / 2, cy - 6.5), label, font=f_num, fill=(255, 255, 255))
    # kicker
    draw.text((x + pad + 2 * r + 5, y + pad + 2), card["kicker"], font=f_kick, fill=RED)
    # badge right-aligned
    bw = int(text_w(draw, card["level"], f_badge)) + 10
    badge(draw, x + w - pad - bw, y + pad + 1, card["level"], f_badge)
    # headline
    hy = y + pad + 19
    head_lines = wrap(draw, card["head"], f_head, w - 2 * pad, max_lines=2)
    hy = draw_lines(draw, x + pad, hy, head_lines, f_head, INK, 14)
    # body
    body_lines = wrap(draw, card["body"], f_body, w - 2 * pad, max_lines=3)
    by = draw_lines(draw, x + pad, hy + 1, body_lines, f_body, (45, 42, 38), 10.5)
    # source pinned to card bottom
    draw.text((x + pad, y + h - 13), card["src"], font=f_src, fill=SOFT)
    return by


def draw_date_check(draw, x, y, w, h):
    f_head = font(SANS_B, 11)
    f_dc = font(SANS, 9.5)
    f_leg = font(SANS, 9.5)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=5, fill=(250, 244, 230), outline=RED, width=1)
    pad = 8
    draw.text((x + pad, y + pad), "DATE CHECK — LEFT OUT, NOT SUNDAY'S NEWS", font=f_head, fill=RED)
    cols = 3
    col_w = (w - 2 * pad - (cols - 1) * 10) / cols
    per_col = (len(DATE_CHECK) + cols - 1) // cols
    for c in range(cols):
        cx = x + pad + c * (col_w + 10)
        cy = y + pad + 15
        for item in DATE_CHECK[c * per_col:(c + 1) * per_col]:
            lines = wrap(draw, "✕ " + item, f_dc, col_w, max_lines=2)
            cy = draw_lines(draw, cx, cy, lines, f_dc, SOFT, 10.5)
    legend = "Badges: OFFICIAL = on the record · REPORTED = named outlet · CLAIM = one side's account, unverified."
    draw.text((x + pad, y + h - 14), legend, font=f_leg, fill=INK)


def draw_cards(draw, y):
    fonts = (
        font(SANS_B, 10),
        font(SANS_B, 13),
        font(SANS, 9.5),
        font(SANS_I, 8.5),
        font(SANS_B, 8.5),
        font(SANS_B, 10.5),
    )
    cols = 3
    gap = 6
    cw = (CONTENT_W - (cols - 1) * gap) / cols
    ch = 100
    rows = (len(CARDS) + cols - 1) // cols
    for i, card in enumerate(CARDS):
        r, c = divmod(i, cols)
        x = MARGIN + c * (cw + gap)
        yy = y + r * (ch + gap)
        draw_card(draw, x, yy, cw, ch, i + 1, card, fonts)
    # DATE CHECK fills the two empty cells of the last row
    last_row_y = y + (rows - 1) * (ch + gap)
    dc_x = MARGIN + 1 * (cw + gap)
    draw_date_check(draw, dc_x, last_row_y, 2 * cw + gap, ch)
    return y + rows * (ch + gap)


def draw_briefs(draw, x, y, w):
    f_head = font(SANS_B, 11)
    f_reg = font(SANS_B, 10)
    f_txt = font(SANS, 9.5)
    draw.text((x, y), "ALSO ON SUNDAY — 27 MORE, BY REGION", font=f_head, fill=NAVY)
    y += 15
    half = (len(BRIEFS) + 1) // 2
    col_w = (w - 12) / 2
    leading = 10.5
    for col, chunk in enumerate((BRIEFS[:half], BRIEFS[half:])):
        cx = x + col * (col_w + 12)
        cy = y
        for region, text in chunk:
            draw.text((cx, cy), region, font=f_reg, fill=RED)
            rw = text_w(draw, region, f_reg) + 5
            lines = wrap(draw, text, f_txt, col_w - rw, max_lines=2)
            draw_lines(draw, cx + rw, cy - 0.5, lines, f_txt, INK, 10)
            cy += leading + (10 if len(lines) > 1 else 0)
    return y + half * leading + 16


def draw_side(draw, x, y, w):
    f_head = font(SANS_B, 11)
    f_pin = font(SANS_B, 9.5)
    f_leg = font(SANS, 9.5)
    draw.text((x, y), "WHERE IT HAPPENED — PINS MATCH THE CARDS", font=f_head, fill=NAVY)
    map_y = y + 15
    map_h = 150
    draw_map(draw, x, map_y, w, map_h, f_pin)
    y = map_y + map_h + 8
    note = "Pins are numbered as the cards above, 1–13. Map is schematic (dot grid), positions approximate."
    lines = wrap(draw, note, f_leg, w, max_lines=3)
    y = draw_lines(draw, x, y, lines, f_leg, SOFT, 11)
    return y


def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    y = draw_masthead(draw)
    y = draw_numbers(draw, y + 2)
    y = draw_timeline(draw, y + 2)
    y = draw_tabs(draw, y + 2)
    y = draw_cards(draw, y)

    bottom_y = y + 4
    briefs_w = 640
    draw_briefs(draw, MARGIN, bottom_y, briefs_w)
    side_x = MARGIN + briefs_w + 16
    draw_side(draw, side_x, bottom_y, CONTENT_W - briefs_w - 16)

    f_foot = font(SANS, 9.5)
    foot = "Compiled from Sunday 29 November 2026 reporting; every card names its sources. Full count: 13 numbered stories + 27 briefs = 40 dated stories, 11 regions."
    draw.line([MARGIN, H - 26, MARGIN + CONTENT_W, H - 26], fill=CARD_EDGE, width=1)
    draw.text((MARGIN, H - 21), foot, font=f_foot, fill=SOFT)

    img.save(out_path, format="PNG", optimize=True)
    data = open(out_path, "rb").read()
    print(f"wrote {out_path}: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()}")
    return out_path


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    render(os.path.join(here, "entry.png"))
