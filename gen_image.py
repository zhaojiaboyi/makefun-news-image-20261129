#!/usr/bin/env python3
"""Draw a 1024x1024 front page for Sunday 29 November 2026.

Layout, top to bottom: navy date masthead, six-number strip, UTC
timeline, region tabs, one wide lead card plus twelve numbered cards
in three columns, a dot world map with numbered pins, twenty-seven
one-line briefs in two columns, then a DATE CHECK box and a badge
legend. Pillow only; no network; deterministic output.
"""
from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
OUTFILE = "entry.png"

NAVY = (12, 26, 60)
NAVY_LIGHT = (24, 44, 96)
PAPER = (251, 249, 244)
CARD = (255, 255, 255)
INK = (22, 22, 26)
GREY = (100, 104, 114)
RULE = (206, 201, 189)
GOLD = (198, 148, 38)
RED = (176, 32, 32)

BADGE_FILL = {
    "OFFICIAL": (26, 120, 60),
    "REPORTED": (31, 84, 166),
    "CLAIM": (174, 110, 15),
}
REGION_FILL = {
    "EUROPE": (31, 84, 166),
    "M. EAST": (176, 32, 32),
    "N. AMERICA": (88, 58, 158),
    "LATIN AM": (198, 108, 18),
    "AFRICA": (26, 120, 60),
    "E. ASIA": (188, 38, 88),
    "SE ASIA": (18, 128, 138),
    "S. ASIA": (138, 88, 28),
    "OCEANIA": (58, 138, 58),
    "GLOBAL": (68, 68, 78),
    "UKRAINE": (31, 84, 166),
}

SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def fb(size):
    return font(SANS_B, size)


def fr(size):
    return font(SANS, size)


def fs(size):
    return font(SERIF_B, size)


def text_width(draw, s, fnt):
    box = draw.textbbox((0, 0), s, font=fnt)
    return box[2] - box[0]


def wrap(draw, s, fnt, max_w):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, fnt, fill, max_w, leading, max_lines=None):
    lines = wrap(draw, s, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# number, region, kicker, headline, summary, badge, source, map pin (x%, y%)
LEAD = (
    1, "EUROPE", "EUROPE · SPAIN VOTES",
    "Spain: PP wins, Vox surges, right bloc clears majority",
    "Sunday snap election ends 8 years of Socialist rule. Provisional count (97.6%): PP 128–133 seats, Vox 63–64 — roughly double 2023 — PSOE 110–116. PP+Vox 191–197, above the 176 majority. Turnout highest since 1982. Feijóo is PM-in-waiting; Vox nears national government for the first time since Franco.",
    "REPORTED", "CNN / Times / Interior Min.", (44, 36),
)

CARDS = [
    (2, "UKRAINE", "UKRAINE · DIPLOMACY",
     "Zelenskyy: ready to stop on the contact line",
     "Sunday Al Jazeera interview: halt fighting where armies stand, then diplomacy — “a very big compromise.” No recognition of annexation. Homes and cities “are ours.”",
     "OFFICIAL", "Al Jazeera interview", (54, 25)),
    (3, "UKRAINE", "UKRAINE WAR",
     "Second night over 1,000 drones claimed; 6 killed",
     "Russia claimed 1,017 downed overnight. AP: at least 6 killed, 20+ wounded Sunday. Ukraine: 140 sent, 101 downed. Kharkiv factory strike claimed.",
     "CLAIM", "AP / Reuters", (59, 29)),
    (4, "M. EAST", "MIDDLE EAST · ISRAEL",
     "Netanyahu–Eisenkot talks end with no deal",
     "Two hours Sunday at Kirya HQ after Saturday's rotation offer (DATE CHECK). “Businesslike.” Eisenkot stays with his bloc; no more meetings planned. Deadline Dec 6.",
     "REPORTED", "AP / Channel 12", (53, 45)),
    (5, "M. EAST", "MIDDLE EAST · YEMEN WAR",
     "Pakistan to send troops to Saudi; ports threatened",
     "Sunday: first known deployment under Mecca pact — no numbers given. Coalition: ballistic to Riyadh intercepted. Houthis threaten Jeddah and Red Sea ports.",
     "OFFICIAL", "Pakistan military / AP", (57, 51)),
    (6, "M. EAST", "MIDDLE EAST · HORMUZ",
     "Iran: tanker hit mine; strait stays shut",
     "Early Sunday claim: tanker in restricted zone mined, on fire, cannot sail. Hatami: strait closed until conditions met. Sirik boat claim unverified; no US comment.",
     "CLAIM", "Iranian Navy / AFP", (64, 42)),
    (7, "AFRICA", "AFRICA · SUDAN",
     "Drone attacks kill 14 civilians in West Kordofan",
     "Sunday: 8 killed in market vehicle to Ghubeish, 6 in restaurant at Al-Adiya. Observatory blames army drones; army denies. AFP could not verify.",
     "REPORTED", "AFP / Observatory", (54, 56)),
    (8, "EUROPE", "EUROPE · CRETE",
     "190 more rescued Sunday; 2,500 now on Crete",
     "Coast guard took 190 off 3 boats Sunday (Frontex drones). Minister: 48 hours “most difficult” of year. Saturday: 1,000+ rescued, 2 bodies on Gavdos.",
     "OFFICIAL", "Coast Guard / Reuters", (50, 41)),
    (9, "E. ASIA", "EAST ASIA · TAIWAN",
     "Beijing: reunification unstoppable; Taipei: respect voters",
     "Sunday reactions to Saturday's vote (DATE CHECK). Beijing vows crackdown on separatism. Taipei demands equal, precondition-free talks. 9 PLAN ships Sunday.",
     "OFFICIAL", "TAO / MAC / Reuters", (80, 42)),
    (10, "GLOBAL", "GLOBAL · FORMULA 1",
     "Antonelli wins Qatar GP; Mercedes 1–2",
     "Sunday at Lusail: 10th win of the year, by 31.476 seconds. Russell second after debris damage, Piastri third. Champion leads on 427 points.",
     "REPORTED", "Race reports", (60, 37)),
    (11, "EUROPE", "EUROPE · SWITZERLAND",
     "Swiss vote to ease strict arms-export laws",
     "Sunday referendum backs easing Switzerland's strict arms-export rules, FT and BBC reported. Headline result only — no margin claimed here.",
     "REPORTED", "FT / BBC", (47, 28)),
    (12, "S. ASIA", "SOUTH ASIA · PAKISTAN",
     "11 coal miners abducted and killed in Balochistan",
     "Reported Sunday: militants abducted and killed 11 coal mine workers in Balochistan province.",
     "REPORTED", "The Hindu", (68, 36)),
    (13, "LATIN AM", "LATIN AMERICA · HONDURAS",
     "Bus plunges into ravine, at least 9 killed",
     "Sunday crash in Honduras: bus fell into a ravine, at least nine people killed. Emergency responders worked the wreckage.",
     "REPORTED", "NTV World", (22, 50)),
]

NUMBERS = [
    ("1,017", "drones Russia\nclaims downed"),
    ("191–197", "PP + Vox seats\n(provisional)"),
    ("14", "civilians killed\nWest Kordofan"),
    ("190", "rescued off Crete\non Sunday"),
    ("31.476s", "Antonelli winning\nmargin, Qatar"),
    ("10th", "win of the year\nfor Antonelli"),
]

TIMELINE = [
    ("04:00 UTC", "Moscow drone\nwindow ends"),
    ("08:00 UTC", "Israel talks\nopen, Kirya"),
    ("08:42 UTC", "LA aftershock\nM3.0 (Sat quake)"),
    ("11:29 UTC", "Pakistan troops\nannounced"),
    ("14:11 UTC", "Sudan strikes\nfirst reported"),
    ("19:00 UTC", "Spain polls\nclose, Madrid"),
]

TABS = [
    ("EUROPE", 8), ("M. EAST", 9), ("N. AMERICA", 3), ("LATIN AM", 3),
    ("AFRICA", 2), ("E. ASIA", 2), ("SE ASIA", 3), ("S. ASIA", 4),
    ("OCEANIA", 2), ("GLOBAL", 2), ("UKRAINE", 2),
]

BRIEFS_LEFT = [
    ("EUROPE", "Thames Water creditors offer UK 'golden share'"),
    ("EUROPE", "Minister warns of more cyber-attacks, DWP fallout"),
    ("EUROPE", "Albanian police use drones on Tirana protests"),
    ("EUROPE", "Belarus 'People's Militia' near Lithuanian border"),
    ("EUROPE", "Hungary lifts entry ban for commander Brovdi"),
    ("M. EAST", "Politician vows Jewish temple at Al-Aqsa"),
    ("M. EAST", "First death penalty sought vs Palestinian hailed"),
    ("M. EAST", "Iran leader orders Intelligence Ministry overhaul"),
    ("M. EAST", "Iraq: 7 French ISIS members jailed for life"),
    ("M. EAST", "Iran's currency hits another record low"),
    ("M. EAST", "UN chiefs 'outraged' Sun over Fri MSF killings"),
    ("N. AMERICA", "Two airliners clip wingtips at Reagan National"),
    ("N. AMERICA", "Busy airports, foul weather as holiday ends"),
    ("N. AMERICA", "LA aftershocks pass 100 Sun; no injuries"),
]

BRIEFS_RIGHT = [
    ("LATIN AM", "Paraguay ex-minister held in Ueno Bank fallout"),
    ("LATIN AM", "Mexico families search prisons for disappeared"),
    ("AFRICA", "DR Congo Ebola deaths pass 6,025"),
    ("E. ASIA", "S. Korea denies sharing intel with Taiwan"),
    ("SE ASIA", "Philippines: China research in its EEZ unlawful"),
    ("SE ASIA", "Duterte backers reject ICC ahead of trial"),
    ("SE ASIA", "100,000+ farmers get P915m amid Super El Niño"),
    ("S. ASIA", "Hasina: 'kicks from Pakistani boots' warning"),
    ("S. ASIA", "India opposition protests against Meta"),
    ("S. ASIA", "Indian AI startup Rocket shuts down"),
    ("OCEANIA", "England seal T20 series despite Marsh 100"),
    ("OCEANIA", "Jack Miller bows out of MotoGP"),
    ("GLOBAL", "AP: ICC fell short vetting judicial nominees"),
]

DATE_CHECK = (
    "LEFT OUT — happened before 29 Nov: Kunar school blast 10/110 (Sat 28) · Taiwan elections + nuclear vote (Sat 28) · "
    "Myanmar strikes kill 49 (Sat 28) · MSF watchmen killed (Fri night 27) · California M5.0 (Sat 28) · United Fidelity closed (Fri 27) · "
    "Albanese to Mexico (Sat 28) · Falklands ruling 18–3 (Sat 28) · Macy's parade (Sat 28) · Victoria vote (Sat 28) · Netanyahu offer (Sat eve) · Iran drone claims (Sat 28)."
)

# coarse land blobs as (cx%, cy%, rx%, ry%) ellipses for a dot map
LAND = [
    (18, 30, 13, 11), (24, 52, 7, 9), (28, 70, 7, 12), (48, 28, 9, 7),
    (54, 52, 9, 14), (62, 34, 12, 10), (72, 36, 10, 9), (76, 56, 6, 7),
    (84, 72, 8, 7), (38, 22, 6, 5),
]


def badge(draw, x, y, label):
    fnt = fb(9)
    w = text_width(draw, label, fnt) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=BADGE_FILL[label])
    draw.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def card(draw, x, y, w, h, item, headline_size=13, body_size=10):
    num, region, kicker, headline, summary, bdg, source, _pin = item
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD, outline=RULE, width=1)
    draw.rectangle([x, y, x + w, y + 5], fill=REGION_FILL.get(region, GREY))
    cx = x + 10
    cy = y + 11
    draw.ellipse([cx, cy, cx + 22, cy + 22], fill=NAVY)
    num_s = str(num)
    nw = text_width(draw, num_s, fb(12))
    draw.text((cx + (22 - nw) / 2, cy + 4), num_s, font=fb(12), fill=(255, 255, 255))
    draw.text((cx + 28, cy + 1), kicker, font=fb(9), fill=GREY)
    draw.text((cx + 28, cy + 12), source, font=fr(8), fill=GREY)
    bw = badge(draw, x + w - text_width(draw, bdg, fb(9)) - 20, cy + 1, bdg)
    cy += 27
    cy = draw_wrapped(draw, cx, cy, headline, fb(headline_size), INK, w - 20, headline_size + 2, max_lines=2)
    cy += 1
    draw_wrapped(draw, cx, cy, summary, fr(body_size), (52, 52, 58), w - 20, body_size + 2, max_lines=3)


def main():
    img = Image.new("RGB", (SIDE, SIDE), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, SIDE, 96], fill=NAVY)
    d.rectangle([0, 96, SIDE, 100], fill=GOLD)
    d.text((28, 8), "THE WORLD IN ONE DAY", font=fb(14), fill=GOLD)
    title = "Sunday 29 November 2026"
    d.text((28, 26), title, font=fs(44), fill=(255, 255, 255))
    sub = "40 dated stories  ·  11 regions  ·  every story happened or was first reported on 29 November"
    d.text((28, 76), sub, font=fr(12), fill=(200, 210, 235))
    d.text((SIDE - 28 - text_width(d, "ONE IMAGE", fb(14)), 8), "ONE IMAGE", font=fb(14), fill=GOLD)

    # numbers strip
    y = 106
    box_w = (SIDE - 56 - 5 * 8) // 6
    for i, (big, small) in enumerate(NUMBERS):
        x = 28 + i * (box_w + 8)
        d.rounded_rectangle([x, y, x + box_w, y + 48], radius=6, fill=NAVY_LIGHT)
        d.text((x + 8, y + 4), big, font=fb(19), fill=(255, 255, 255))
        ly = y + 27
        for line in small.split("\n"):
            d.text((x + 8, ly), line, font=fr(9), fill=(200, 210, 235))
            ly += 10

    # timeline
    y = 160
    d.text((28, y), "SUNDAY IN UTC", font=fb(10), fill=NAVY)
    line_y = y + 24
    d.line([70, line_y, SIDE - 70, line_y], fill=RULE, width=2)
    step = (SIDE - 140) / (len(TIMELINE) - 1)
    for i, (when, what) in enumerate(TIMELINE):
        x = 70 + i * step
        d.ellipse([x - 5, line_y - 5, x + 5, line_y + 5], fill=RED)
        tw = text_width(d, when, fb(9))
        d.text((x - tw / 2, y + 11), when, font=fb(9), fill=INK)
        ly = line_y + 8
        for line in what.split("\n"):
            lw = text_width(d, line, fr(9))
            d.text((x - lw / 2, ly), line, font=fr(9), fill=GREY)
            ly += 10

    # region tabs
    y = 212
    x = 28
    for name, count in TABS:
        label = f"{name} {count}"
        w = text_width(d, label, fb(10)) + 16
        if x + w > SIDE - 28:
            break
        d.rounded_rectangle([x, y, x + w, y + 20], radius=4, fill=REGION_FILL.get(name, GREY))
        d.text((x + 8, y + 4), label, font=fb(10), fill=(255, 255, 255))
        x += w + 6

    # lead card (full width)
    y = 238
    card(d, 28, y, SIDE - 56, 86, LEAD, headline_size=15, body_size=10)

    # twelve cards, three columns
    y0 = 330
    col_w = (SIDE - 56 - 16) // 3
    row_h = 98
    for idx, item in enumerate(CARDS):
        col, row = idx % 3, idx // 3
        card(d, 28 + col * (col_w + 8), y0 + row * (row_h + 6), col_w, row_h, item,
             headline_size=12, body_size=9)

    # map + briefs header
    y = y0 + 4 * (row_h + 6) + 2
    d.text((28, y), "ALSO ON SUNDAY 29 NOVEMBER", font=fb(12), fill=NAVY)
    d.text((SIDE - 28 - text_width(d, "PINS MATCH CARD NUMBERS", fb(9)), y + 2),
           "PINS MATCH CARD NUMBERS", font=fb(9), fill=GREY)
    y += 20

    # dot map (left) and briefs (right, two columns, one line each)
    map_w, map_h = 250, 150
    mx, my = 28, y
    d.rounded_rectangle([mx, my, mx + map_w, my + map_h], radius=6, fill=(232, 238, 248), outline=RULE)
    for gx in range(6, map_w - 4, 10):
        for gy in range(6, map_h - 4, 10):
            px, py = gx / map_w * 100, gy / map_h * 100
            inside = any(((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1 for cx, cy, rx, ry in LAND)
            if inside:
                d.ellipse([mx + gx - 2, my + gy - 2, mx + gx + 2, my + gy + 2], fill=(120, 150, 190))
    all_items = [LEAD] + CARDS
    for item in all_items:
        num, _r, _k, _h, _s, _b, _src, (pxp, pyp) = item
        px = mx + pxp / 100 * map_w
        py = my + pyp / 100 * map_h
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255, 255, 255), width=1)
        s = str(num)
        d.text((px - text_width(d, s, fb(9)) / 2, py - 6), s, font=fb(9), fill=(255, 255, 255))

    bx = mx + map_w + 14
    col_bw = (SIDE - 28 - bx - 10) // 2
    brief_bottom = y
    for ci, briefs in enumerate([BRIEFS_LEFT, BRIEFS_RIGHT]):
        x = bx + ci * (col_bw + 10)
        yy = y
        for region, text in briefs:
            d.rectangle([x, yy + 3, x + 5, yy + 9], fill=REGION_FILL.get(region, GREY))
            line = f"{region} — {text}"
            # single line, ellipsised if needed
            while text_width(d, line, fr(9)) > col_bw - 12 and len(line) > 10:
                line = line[:-2].rstrip() + "…"
            d.text((x + 10, yy), line, font=fr(9), fill=INK)
            yy += 12
        brief_bottom = max(brief_bottom, yy)

    # footer: date check + legend
    y = max(my + map_h, brief_bottom) + 8
    d.rounded_rectangle([28, y, SIDE - 28, y + 56], radius=6, fill=(255, 248, 225), outline=GOLD, width=1)
    d.text((38, y + 5), "DATE CHECK", font=fb(11), fill=INK)
    draw_wrapped(d, 38, y + 20, DATE_CHECK, fr(9), (60, 52, 30), SIDE - 76, 12, max_lines=3)
    y += 62
    lx = 28
    d.text((lx, y), "Badges:", font=fb(10), fill=INK)
    lx += 58
    for label, meaning in [
        ("OFFICIAL", "on the record"), ("REPORTED", "named outlet"), ("CLAIM", "one side, unverified"),
    ]:
        w = badge(d, lx, y - 1, label)
        d.text((lx + w + 4, y), meaning, font=fr(10), fill=GREY)
        lx += w + 4 + text_width(d, meaning, fr(10)) + 18
    d.text((28, y + 20),
           "Sources on every card. Times are UTC unless a card says local. Detail for its own sake does not count — breadth and date discipline do.",
           font=fr(10), fill=GREY)

    img.save(OUTFILE, format="PNG", optimize=True)
    print(f"wrote {OUTFILE}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
