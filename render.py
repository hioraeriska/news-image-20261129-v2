#!/usr/bin/env python3
"""Render the news-image-20261129 v2 entry: 'The World in One Day' atlas edition.

One 1024x1024 PNG, fully deterministic: same input -> byte-identical output.
Masthead + KPI strip + hero trio + world map with numbered pins + UTC spine
+ 48-story regional grid + date-check footer. All stories dated 29 Nov 2026
(local time where shown) or first reported that day; claims labelled as claims.
Written fresh in this session; no network, no randomness, no timestamps.
"""
import hashlib
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (22, 19, 14)
MUTED = (96, 88, 70)
RED = (166, 30, 34)
NAVY = (30, 58, 92)
TEAL = (15, 91, 77)
OCHRE = (185, 122, 31)
LAND = (231, 220, 192)
LAND_LINE = (154, 138, 95)
GRID_LINE = (216, 205, 176)
PANEL = (255, 252, 244)
PIN = (193, 39, 45)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SANS = FD + "DejaVuSans.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Wrap text to fit pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- continents
# Coarse hand-drawn polygons (lon, lat). Stylised editorial map; lat is
# squashed by LAT_SQUASH below so the world fits a wide band.
NA = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
      (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
      (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9),
      (-79, 9), (-80, 7), (-77, 8), (-81, 13), (-84, 16), (-87, 21),
      (-90, 21), (-91, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
      (-81, 26), (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45),
      (-65, 44), (-60, 47), (-55, 52), (-60, 55), (-65, 60), (-68, 58),
      (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70),
      (-140, 70), (-155, 71), (-165, 68), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
             (-22, 70), (-25, 76), (-35, 77), (-50, 76), (-58, 74), (-58, 64)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-70, -30), (-73, -37), (-73, -44), (-70, -50), (-68, -55),
      (-66, -55), (-65, -45), (-62, -41), (-57, -38), (-52, -33), (-48, -28),
      (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
      (-50, 0), (-52, 4), (-60, 8), (-68, 11), (-72, 12), (-76, 10), (-79, 9)]
AFRICA = [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
          (10, 37), (11, 34), (19, 32), (25, 32), (32, 31), (34, 28),
          (37, 22), (39, 18), (43, 12), (48, 11), (51, 10), (46, 5),
          (42, 0), (40, -5), (40, -10), (39, -18), (36, -25), (33, -29),
          (28, -33), (20, -35), (17, -32), (15, -27), (13, -18), (12, -6),
          (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15)]
EURASIA = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
           (-2, 50), (0, 51), (3, 53), (8, 54), (8, 57), (10, 59), (5, 60),
           (5, 62), (12, 64), (18, 69), (25, 71), (30, 70), (40, 68),
           (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 76),
           (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 70),
           (170, 67), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52),
           (150, 59), (142, 55), (142, 50), (140, 45), (135, 43), (130, 42),
           (127, 40), (127, 35), (122, 38), (120, 32), (121, 28), (118, 25),
           (110, 21), (108, 18), (105, 10), (104, 9), (103, 2), (100, 7),
           (98, 10), (95, 16), (92, 21), (89, 22), (86, 20), (83, 18),
           (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (66, 25),
           (62, 25), (58, 25), (56, 27), (52, 26), (50, 29), (48, 30),
           (50, 26), (54, 24), (58, 22), (56, 17), (52, 15), (48, 14),
           (44, 13), (42, 15), (39, 21), (38, 24), (36, 28), (34, 31),
           (33, 36), (30, 36), (27, 37), (23, 36), (22, 37), (19, 40),
           (16, 40), (14, 42), (12, 44), (8, 44), (6, 43), (3, 43),
           (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
      (-3, 50)]
JAPAN = [(130, 31), (133, 34), (137, 35), (139, 38), (141, 41), (143, 43),
         (141, 45), (139, 42), (136, 37), (132, 33), (130, 31)]
INDONESIA = [(95, 5), (98, 3), (101, -1), (104, -3), (106, -6), (110, -7),
             (114, -8), (118, -9), (120, -10), (124, -10), (127, -8),
             (130, -4), (131, -1), (128, 1), (124, 1), (120, 0), (115, 1),
             (110, 0), (105, 1), (100, 2), (97, 5)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
             (113, -22)]
NZ = [(167, -45), (170, -42), (173, -40), (176, -38), (178, -38),
      (175, -41), (172, -43), (168, -46), (167, -45)]
CONTINENTS = [NA, GREENLAND, SA, AFRICA, EURASIA, UK, JAPAN, INDONESIA,
              AUSTRALIA, NZ]

# Map geometry: equirectangular, latitude squashed so the world fits a band.
MAP_X0, MAP_X1 = 16, 1008
MAP_Y0, MAP_Y1 = 330, 514
LAT_TOP, LAT_BOT = 82, -58


def project(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    frac = (LAT_TOP - lat) / (LAT_TOP - LAT_BOT)
    y = MAP_Y0 + frac * (MAP_Y1 - MAP_Y0)
    return x, y


# ---------------------------------------------------------------- story data
# Heroes (1-3) then grid columns A-D in reading order; numbers assigned in
# that order. Text verified against 29 Nov 2026 reporting (AP/Reuters/AFP/
# BBC/Al Jazeera/Xinhua/USGS/Swiss FSO). Pin = (lon, lat) or None.
HEROES = [
    dict(pin=(-3.7, 40.4), color=RED, tag="SPAIN · SNAP ELECTION",
         head="THE RIGHT WINS\n186 OF 350",
         body="PP 132, PSOE 116, Vox 52 (+19). The right bloc clears the 176 "
              "majority line. Sánchez concedes; Feijóo will be PM.",
         src="AP · El País · BBC"),
    dict(pin=(56.5, 26.5), color=NAVY, tag="STRAIT OF HORMUZ · CLAIM",
         head="IRGC CLAIMS 3 TANKERS\nHIT BY MINES",
         body="Tehran says three tankers struck mines under US escort. "
              "Unverified — no ships named. Brent holds near $97.",
         src="Reuters · AFP · AP"),
    dict(pin=(30.5, 50.4), color=TEAL, tag="UKRAINE · CEASEFIRE OFFER",
         head="ZELENSKYY: READY FOR\nA FRONT-LINE CEASEFIRE",
         body="He calls a front-line truce “a very big compromise”, won't "
              "recognise annexations, and rejects a deal that makes Kyiv pay.",
         src="Al Jazeera · Reuters"),
]

# Each grid item: (region, text, pin). One self-contained line of text.
COL_A = [
    ("WESTERN EUROPE", "SWISS VOTE: ARMS EXPORTS EASED 54.3% — fireworks ban passes; VAT rise rejected.", (7.4, 46.9)),
    ("WESTERN EUROPE", "BIARRITZ PROTESTS INJURE 7 POLICE — street clashes injure seven officers.", None),
    ("WESTERN EUROPE", "MELONI CHALLENGES ZELENSKYY — Italian PM presses Kyiv over Benghazi sinking.", (12.5, 41.9)),
    ("WESTERN EUROPE", "EU BUDGET SUMMIT COLLAPSES — no deal on the €1.78tn budget in Brussels.", (4.35, 50.85)),
    ("WESTERN EUROPE", "BRENTFORD STUN MAN UTD 4–0 — at Old Trafford, United's heaviest home defeat.", None),
    ("WESTERN EUROPE", "QATAR FUND EYES €15BN IN GERMANY — sovereign fund plans major investment.", (13.4, 52.5)),
    ("EASTERN EUROPE", "GAGAUZIA ELECTS STOIANOGLO ~58% — pro-Russian wins Moldova region run-off.", (28.8, 46.3)),
    ("EASTERN EUROPE", "ESTONIA SHUTS BORDER WITH RUSSIA — crossings close on the EU's eastern edge.", (24.7, 59.4)),
    ("EASTERN EUROPE", "TIRANA PETROL-BOMB PROTESTS — opposition hurls petrol bombs on Independence Day.", (19.8, 41.3)),
    ("EASTERN EUROPE", "BOSNIA EXPELS 4 IRANIANS — four diplomats expelled over suspected espionage.", (18.4, 43.9)),
    ("EASTERN EUROPE", "MOSCOW CLAIMS 1,000+ DRONES DOWN — Russia says it intercepted a drone wave.", (37.6, 55.8)),
    ("EASTERN EUROPE", "RUSSIAN STRIKES KILL ≥5 IN UKRAINE — overnight attacks hit towns as talks go on.", (36.2, 49.9)),
]
COL_B = [
    ("EASTERN EUROPE", "RUSSIA SIGNS N. KOREA PACT — Moscow and Pyongyang sign cooperation protocol.", (131.9, 43.1)),
    ("MIDDLE EAST", "ISRAEL BACKS GAZA FORCE — pilot deployment of a stabilisation force approved.", (34.5, 31.5)),
    ("MIDDLE EAST", "STRIKE KILLS 2 AT MSF CLINIC — two watchmen killed at a Gaza clinic.", None),
    ("MIDDLE EAST", "ISRAELI STRIKE KILLS ONE IN GAZA — a strike kills one as ceasefire talks go on.", None),
    ("MIDDLE EAST", "COALITION TO HOUTHIS: TAKE UN PLAN — Saudis urge Houthis to accept the UN plan.", (44.2, 15.4)),
    ("MIDDLE EAST", "PAKISTAN SENDS TROOPS TO SAUDI — Islamabad announces a troop deployment.", (46.7, 24.7)),
    ("AFRICA", "EBOLA DEATHS PASS 6,000 IN CONGO — 6,025 dead, 12,254 cases, 8 provinces.", (15.3, -4.3)),
    ("AFRICA", "EBOLA BABY CURED IN EASTERN CONGO — newborn cured after both parents died.", (29.2, -1.7)),
    ("AFRICA", "UGANDA STARTS mRNA EBOLA TRIAL — Africa's first mRNA Ebola vaccine trial opens.", (32.6, 0.3)),
    ("AFRICA", "PIRATES HIJACK SHIP OFF SOMALIA — armed pirates seize a vessel off the coast.", (51.0, 10.5)),
    ("AFRICA", "DANGOTE REFINERY RAISES ~$2BN — Africa's biggest IPO prices in Lagos.", (3.4, 6.5)),
]
COL_C = [
    ("AFRICA", "S. AFRICA JOBLESS 32.9%, IMF WARNS — IMF sees 1% growth; joblessness near record.", (28.0, -26.2)),
    ("SOUTH ASIA", "KUNAR SCHOOL BLAST: 10 KILLED — blast near a school kills 10, wounds 110.", (69.2, 34.5)),
    ("SOUTH ASIA", "AMBUSH KILLS 11 COAL MINERS — gunmen ambush miners in Pakistan's west.", (67.0, 30.2)),
    ("SOUTH ASIA", "2 DEAD IN CLASHES OVER HASINA — violence as ex-PM's return divides Bangladesh.", (90.4, 23.8)),
    ("EAST ASIA", "TAIWAN: KMT KEEPS TAIPEI — Chiang re-elected narrowly; DPP more than doubles seats.", (121.6, 25.0)),
    ("EAST ASIA", "TAIWAN VOTES NUCLEAR BACK — referendum backs reversing the nuclear-free policy.", None),
    ("EAST ASIA", "BEIJING: REUNIFICATION 'CANNOT BE STOPPED' — 33 jets, 12 ships circle Taiwan.", (120.0, 24.0)),
    ("EAST ASIA", "KIM BOARDS TRAIN FOR CHINA — North Korea's leader heads to Beijing for a visit.", (125.8, 39.0)),
    ("EAST ASIA", "SEOUL DENIES CHINA INTEL SWAP — South Korea denies sharing China intel in a swap.", (127.0, 37.5)),
    ("SOUTHEAST ASIA", "MYANMAR STRIKES KILL 49 — military strikes kill 49 in Rakhine and Kayah.", (93.0, 20.0)),
    ("SOUTHEAST ASIA", "ICJ RULING STRAINS MYANMAR — genocide ruling leaves Suu Kyi's case harder abroad.", None),
]
COL_D = [
    ("SOUTHEAST ASIA", "MANILA: CHINA IN OUR EEZ — Philippines accuses China of unauthorised research.", (121.0, 14.6)),
    ("NORTH AMERICA", "M7.4 QUAKE ROCKS ALEUTIANS — strongest Alaska quake since 2021; warning cancelled.", (-178.0, 52.0)),
    ("NORTH AMERICA", "TRUMP PREPS PUTIN MEETING — Trump coordinates with Paris, Berlin, Kyiv for Nov 30.", (-77.0, 38.9)),
    ("NORTH AMERICA", "ACLU SUES OVER SECRET SUBPOENAS — suit challenges secret subpoenas of critics.", None),
    ("NORTH AMERICA", "WASHINGTON SIRENS FALSE ALARM — tsunami sirens sound wrongly on the coast.", (-122.3, 47.6)),
    ("LATIN AMERICA", "RIVERS OVERFLOW IN PERU, ECUADOR — heavy rain floods towns; El Niño hits Piura.", (-77.0, -12.0)),
    ("LATIN AMERICA", "ECUADOR MURDER RATE WORST IN REGION — 50.9 per 100,000, Latin America's highest.", (-78.5, -0.2)),
    ("LATIN AMERICA", "EX-BANKER LIMA HELD IN FRAUD PROBE — Brazil arrests ex-banker Augusto Lima.", (-47.9, -15.8)),
    ("GLOBAL", "BRENT NEAR $97, OPEC+ DELAYS — OPEC+ postpones output calls; Hormuz tension lifts oil.", None),
    ("GLOBAL", "IEA WARNS OF WINTER ENERGY SQUEEZE — energy markets face winter pressure.", None),
    ("SCIENCE & SPACE", "SHENZHOU-23 LANDS PAKISTAN'S FIRST ASTRONAUT — first foreigner on Tiangong.", (111.0, 42.5)),
]
COLUMNS = [COL_A, COL_B, COL_C, COL_D]

# Numbering: heroes 1-3, then grid columns in reading order.
NUMBERED = []
for h in HEROES:
    NUMBERED.append(h)
for col in COLUMNS:
    for region, text, pin in col:
        NUMBERED.append(dict(region=region, text=text, pin=pin))
for i, item in enumerate(NUMBERED, start=1):
    item["num"] = i

# ---------------------------------------------------------------- drawing
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def rule(y, color=INK, width=2, x0=16, x1=1008):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


def center(x0, x1, y, text, fnt, color=INK):
    d.text(((x0 + x1) / 2, y), text, font=fnt, fill=color, anchor="ma")


# --- masthead -------------------------------------------------------------
center(0, W, 6, "THE WORLD IN ONE DAY", font(SERIF_B, 40), INK)
center(0, W, 50, "S U N D A Y  ·  2 9  N O V E M B E R  2 0 2 6",
       font(SANS_B, 14), RED)
center(0, W, 70, "48 dated stories  ·  11 regions  ·  west to east, in one image",
       font(SANS, 11), MUTED)
rule(86, RED, 3)

# --- KPI strip ------------------------------------------------------------
kpis = [("186 / 350", "Spain: the right wins"),
        ("6,025", "Ebola deaths in Congo"),
        ("M7.4", "Aleutian quake, Alaska"),
        ("54.3%", "Swiss yes: ease arms exports")]
seg_w = (W - 32) / 4
for i, (num, label) in enumerate(kpis):
    cx = 16 + seg_w * i + seg_w / 2
    total = d.textlength(num + "  " + label, font(SANS_B, 12))
    x = cx - total / 2
    d.text((x, 94), num, font=font(SANS_B, 13), fill=RED)
    d.text((x + d.textlength(num + "  ", font=font(SANS_B, 13)), 95), label,
           font=font(SANS, 11), fill=INK)
rule(118, INK, 1)

# --- hero trio ------------------------------------------------------------
def ballot_box(x0, y0, s, color):
    """Ballot box with a paper slip: Spain."""
    d.rectangle([x0, y0 + 14 * s, x0 + 46 * s, y0 + 40 * s], fill=color)
    d.rectangle([x0 + 4 * s, y0 + 8 * s, x0 + 42 * s, y0 + 14 * s], fill=color)
    d.rectangle([x0 + 16 * s, y0 + 9 * s, x0 + 30 * s, y0 + 12 * s], fill=PAPER)
    d.rectangle([x0 + 12 * s, y0 - 8 * s, x0 + 34 * s, y0 + 10 * s],
                fill=(255, 255, 255), outline=INK, width=1)
    d.line([(x0 + 16 * s, y0 + 2 * s), (x0 + 21 * s, y0 + 7 * s),
            (x0 + 30 * s, y0 - 5 * s)], fill=RED, width=2)
    d.text((x0 + 52 * s, y0 + 4 * s), "186/350", font=font(SANS_B, 20),
           fill=color, anchor="la")


def tanker(x0, y0, s, color):
    """Tanker on waves with a spiked mine: Hormuz."""
    d.polygon([(x0, y0 + 22 * s), (x0 + 8 * s, y0 + 34 * s),
               (x0 + 44 * s, y0 + 34 * s), (x0 + 50 * s, y0 + 22 * s)],
              fill=color)
    d.rectangle([x0 + 34 * s, y0 + 10 * s, x0 + 42 * s, y0 + 22 * s], fill=color)
    d.rectangle([x0 + 44 * s, y0 + 14 * s, x0 + 47 * s, y0 + 22 * s], fill=color)
    d.rectangle([x0 + 8 * s, y0 + 16 * s, x0 + 28 * s, y0 + 22 * s],
                fill=(255, 255, 255))
    for k in range(3):
        wx = x0 + k * 20 * s
        d.arc([wx, y0 + 36 * s, wx + 16 * s, y0 + 44 * s], 0, 180, fill=NAVY,
              width=2)
    cx, cy, r = x0 + 62 * s, y0 + 12 * s, 7 * s
    for a in range(0, 360, 45):
        import math
        x1 = cx + r * math.cos(math.radians(a))
        y1 = cy + r * math.sin(math.radians(a))
        x2 = cx + (r + 4 * s) * math.cos(math.radians(a))
        y2 = cy + (r + 4 * s) * math.sin(math.radians(a))
        d.line([(x1, y1), (x2, y2)], fill=INK, width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
    d.text((x0 + 76 * s, y0 + 4 * s), "×3", font=font(SANS_B, 18), fill=RED,
           anchor="la")


def white_flag(x0, y0, s, color):
    """White flag on a pole over a dashed front line: ceasefire."""
    d.line([(x0 + 6 * s, y0), (x0 + 6 * s, y0 + 44 * s)], fill=INK, width=2)
    d.polygon([(x0 + 6 * s, y0), (x0 + 40 * s, y0 + 7 * s),
               (x0 + 6 * s, y0 + 15 * s)], fill=(255, 255, 255), outline=INK)
    for k in range(5):
        x = x0 + 4 * s + k * 16 * s
        d.line([(x, y0 + 38 * s), (x + 8 * s, y0 + 38 * s)], fill=color, width=3)
    d.text((x0 + 52 * s, y0 + 4 * s), "CEASEFIRE", font=font(SANS_B, 17),
           fill=color, anchor="la")


ICONS = [ballot_box, tanker, white_flag]
panel_w = 326
gap = 8
for i, hero in enumerate(HEROES):
    x0 = 16 + i * (panel_w + gap)
    y0 = 126
    d.rectangle([x0, y0, x0 + panel_w, y0 + 178], fill=PANEL,
                outline=(200, 190, 160), width=1)
    d.rectangle([x0, y0, x0 + panel_w, y0 + 6], fill=hero["color"])
    d.text((x0 + 12, y0 + 14), hero["tag"], font=font(SANS_B, 10),
           fill=hero["color"])
    d.text((x0 + panel_w - 12, y0 + 14), "Nº %d" % hero["num"],
           font=font(SANS_B, 10), fill=MUTED, anchor="ra")
    ICONS[i](x0 + 14, y0 + 34, 1.0, hero["color"])
    lines = hero["head"].split("\n")
    yy = y0 + 82
    for ln in lines:
        d.text((x0 + 12, yy), ln, font=font(SERIF_B, 17), fill=INK)
        yy += 21
    body = wrap(d, hero["body"], font(SANS, 11), panel_w - 24)
    for ln in body[:3]:
        d.text((x0 + 12, yy), ln, font=font(SANS, 11), fill=INK)
        yy += 14
    d.text((x0 + 12, y0 + 178 - 12), "Sources: " + hero["src"],
           font=font(SANS, 9), fill=MUTED)

# --- map band -------------------------------------------------------------
center(0, W, 308, "THE DAY ON THE MAP — NUMBERS MATCH THE STORY LIST BELOW",
       font(SANS_B, 11), INK)
# graticule
for lon in range(-180, 181, 30):
    x, _ = project(lon, 0)
    d.line([(x, MAP_Y0), (x, MAP_Y1)], fill=GRID_LINE, width=1)
for lat in range(-60, 90, 30):
    _, y = project(0, lat)
    d.line([(MAP_X0, y), (MAP_X1, y)], fill=GRID_LINE, width=1)
for poly in CONTINENTS:
    pts = [project(lon, lat) for lon, lat in poly]
    d.polygon(pts, fill=LAND, outline=LAND_LINE)
# region labels
for label, lon, lat in [("NORTH AMERICA", -100, 48), ("SOUTH AMERICA", -85, -20),
                        ("EUROPE", 0, 63), ("AFRICA", 20, 5),
                        ("MIDDLE EAST", 58, 40), ("ASIA", 95, 48),
                        ("OCEANIA", 140, -32)]:
    x, y = project(lon, lat)
    d.text((x, y), label, font=font(SANS_B, 9), fill=(140, 128, 96), anchor="mm")
# numbered pins
f_pin = font(SANS_B, 9)
for item in NUMBERED:
    if not item.get("pin"):
        continue
    lon, lat = item["pin"]
    x, y = project(lon, lat)
    x = max(MAP_X0 + 10, min(MAP_X1 - 10, x))
    y = max(MAP_Y0 + 9, min(MAP_Y1 - 9, y))
    r = 9
    d.ellipse([x - r, y - r, x + r, y + r], fill=PIN, outline=(255, 255, 255),
              width=1)
    d.text((x, y), str(item["num"]), font=f_pin, fill=(255, 255, 255),
           anchor="mm")
rule(520, INK, 1)

# --- timeline spine -------------------------------------------------------
center(0, W, 528, "THE DAY, IN ORDER — TIMES AS REPORTED, LOCAL ZONES",
       font(SANS_B, 11), INK)
events = [
    ("16:00 CST", "Taiwan polls close"),
    ("AFTERNOON CET", "Swiss referendums decided"),
    ("23:42 CST", "Shenzhou-23 undocks"),
    ("23:20 CET", "Sánchez concedes in Spain"),
    ("18:07 AKST", "M7.4 quake, Aleutians"),
    ("AIRED TODAY", "Zelenskyy ceasefire interview"),
]
n_ev = len(events)
for i, (t, label) in enumerate(events):
    cx = 40 + i * (W - 80) / (n_ev - 1)
    if i == 0:
        anchor_t, anchor_l, tx = "la", "la", 16
    elif i == n_ev - 1:
        anchor_t, anchor_l, tx = "ra", "ra", W - 16
    else:
        anchor_t, anchor_l, tx = "ma", "ma", cx
    d.ellipse([cx - 4, 552 - 4, cx + 4, 552 + 4], fill=RED)
    d.text((tx, 540), t, font=font(SANS_B, 9), fill=RED, anchor=anchor_t)
    d.text((tx, 560), label, font=font(SANS, 9), fill=INK, anchor=anchor_l)
d.line([(40, 552), (W - 40, 552)], fill=(180, 168, 140), width=1)
rule(576, INK, 1)

# --- regional grid --------------------------------------------------------
center(0, W, 584, "48 STORIES — EVERY ONE DATED 29 NOVEMBER 2026",
       font(SANS_B, 11), INK)
col_w = 239
col_x = [16, 16 + col_w + 12, 16 + 2 * (col_w + 12), 16 + 3 * (col_w + 12)]
f_head = font(SANS_B, 10)
f_body = font(SANS, 10)
f_reg = font(SANS_B, 9)
n = 3  # heroes already numbered 1-3
for ci, col in enumerate(COLUMNS):
    x = col_x[ci]
    y = 604
    last_region = None
    for region, text, pin in col:
        n += 1
        if region != last_region:
            d.text((x, y), region, font=f_reg, fill=RED)
            y += 14
            last_region = region
        # number chip
        d.text((x, y), "%d." % n, font=f_head, fill=RED)
        num_w = d.textlength("%d. " % n, font=f_head)
        lines = wrap(d, text, f_body, col_w - num_w)
        yy = y
        for ln in lines[:2]:
            d.text((x + num_w, yy), ln, font=f_body, fill=INK)
            yy += 11
        y = yy + 4
    # column divider
    if ci < 3:
        d.line([(x + col_w + 6, 604), (x + col_w + 6, 960)], fill=GRID_LINE,
               width=1)

# --- footer: date-check audit ---------------------------------------------
rule(968, RED, 3)
foot1 = ("DATE CHECK — every story here is dated 29 November 2026 (local time where shown) "
         "or first reported that day. Claims are labelled as claims where unconfirmed. "
         "Alaska quake: 29 Nov local (03:07 UTC 30 Nov).")
foot2 = ("Sources: AP · Reuters · AFP · BBC · Al Jazeera · Xinhua · USGS · Swiss Federal "
         "Chancellery. Compiled 30 November 2026. One image, one day. "
         "make.fun bounty news-image-20261129.")
for ln in wrap(d, foot1, font(SANS, 9), 992):
    d.text((16, 976), ln, font=font(SANS, 9), fill=INK)
for ln in wrap(d, foot2, font(SANS, 9), 992):
    d.text((16, 990), ln, font=font(SANS, 9), fill=MUTED)

# --- save -----------------------------------------------------------------
img.save("entry.png", optimize=True)
raw = img.tobytes()
print("saved entry.png")
print("sha256:", hashlib.sha256(open("entry.png", "rb").read()).hexdigest())
print("stories:", len(NUMBERED), "| heroes:", len(HEROES))
