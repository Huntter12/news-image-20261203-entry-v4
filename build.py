#!/usr/bin/env python3
"""Render the news-image-20261203 v4 front page to entry.png.

A newspaper front page summing up Thursday 3 December 2026: 40 verified
stories, 9 regions, 28 drawn scenes (3 pictured leads + 25 pictured briefs
+ 12 one-liners). All scenes are drawn in code with Pillow; no AI images,
no network, deterministic output.
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"
REPORT = HERE / "build-report.json"

W, H = 1024, 1024
MARGIN = 8
GUT = 6

PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (10, 42, 94)
NAVY_D = (7, 30, 68)
RED = (176, 30, 36)
RED_D = (140, 22, 28)
GOLD = (201, 162, 39)
GOLD_L = (232, 205, 120)
GREY = (102, 102, 102)
GREY_L = (210, 205, 192)
CARD = (255, 255, 255)
SEA = (198, 222, 235)
LAND = (232, 205, 150)
LAND_D = (214, 182, 120)

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w, max_lines):
    """Greedy word wrap; returns lines; raises if it cannot fit."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise AssertionError("wrap overflow (%d>%d): %r" % (len(lines), max_lines, text))
    return lines


def text_h(fnt):
    a, d = fnt.getmetrics()
    return a + d


# ---------------------------------------------------------------- data
# Leads: the three pictured top stories. (place, category, badge, headline,
# deck, why-it-matters, source, scene)
LEADS = [
    {"n": 1, "place": "BEIJING", "cat": "SUMMIT", "badge": "CONFIRMED", "headline": "Kim rolls into Beijing by armoured train", "deck": "First state visit to China in 15 years. Kim meets Xi Jinping, who pledges stronger ties.", "why": "Pyongyang's closest ally, in person.", "source": "KCNA · Reuters", "scene": "train"},
    {"n": 2, "place": "OMAHA", "cat": "OBITUARY", "badge": "CONFIRMED", "headline": "Warren Buffett dies aged 96", "deck": "The legendary investor led Berkshire Hathaway for six decades. Tributes pour in worldwide.", "why": "The greatest investor of his age.", "source": "Berkshire Hathaway · Reuters", "scene": "ledger"},
    {"n": 3, "place": "ALEUTIAN ISLANDS", "cat": "QUAKE", "badge": "CONFIRMED", "headline": "M7.5 quake shakes Alaska's Aleutians", "deck": "A magnitude 7.5 earthquake strikes near the Aleutian Islands. A tsunami warning is issued.", "why": "A Pacific warning, watched closely.", "source": "USGS · Reuters", "scene": "quake"},
]

# Briefs 4-28: full cards (place, category, badge, headline, deck, source, scene).
BRIEFS = [
    {"n": 4, "place": "LEBANON", "cat": "WAR CRIMES", "badge": "REPORTED", "headline": "UN finds war-crimes grounds", "deck": "UN cites reasonable grounds of war crimes in Lebanon.", "source": "UN · Reuters", "scene": "un"},
    {"n": 5, "place": "MAURITANIA", "cat": "DISASTER", "badge": "CONFIRMED", "headline": "224 migrants dead in boat capsize", "deck": "At least 224 dead after a boat capsizes off Mauritania.", "source": "Reuters · AP", "scene": "boat"},
    {"n": 6, "place": "KYIV", "cat": "WAR", "badge": "REPORTED", "headline": "Strikes damage envoy's residence", "deck": "Russian strikes hit Kyiv and damage the envoy's residence.", "source": "Reuters · BBC", "scene": "kyiv"},
    {"n": 7, "place": "LONDON", "cat": "OBITUARY", "badge": "CONFIRMED", "headline": "Michael Caine, 93, dies", "deck": "The British screen legend dies aged 93.", "source": "BBC · Reuters", "scene": "reel"},
    {"n": 8, "place": "WASHINGTON", "cat": "POLITICS", "badge": "CONFIRMED", "headline": "House forces out Epstein files", "deck": "The House votes 419–4 to force release of more files.", "source": "AP · Reuters", "scene": "capitol"},
    {"n": 9, "place": "TEHRAN", "cat": "WAR", "badge": "REPORTED", "headline": "Iran used Starlink in attacks", "deck": "Post reports Iran used Starlink in attacks on US forces.", "source": "Washington Post", "scene": "satellite"},
    {"n": 10, "place": "NEW DELHI", "cat": "POLITICS", "badge": "CONFIRMED", "headline": "Lok Sabha passes Delimitation Bill", "deck": "Passed by 363 votes: 850 seats, a 33% quota for women.", "source": "Reuters · The Hindu", "scene": "parliament"},
    {"n": 11, "place": "HORMUZ", "cat": "ENERGY", "badge": "REPORTED", "headline": "Brent tops $96 as Hormuz fears grow", "deck": "Brent climbs above $96 as Hormuz shipping fears grow.", "source": "Reuters", "scene": "derrick"},
    {"n": 12, "place": "CALIFORNIA", "cat": "WEATHER", "badge": "REPORTED", "headline": "Storm threatens Southern California", "deck": "A powerful storm brings flash-flood fears to SoCal.", "source": "NWS · AP", "scene": "storm"},
    {"n": 13, "place": "INDIA", "cat": "CRICKET", "badge": "CONFIRMED", "headline": "India–NZ Test drawn; series 0–0", "deck": "The Test ends in a draw; the series stands at 0–0.", "source": "Reuters · ESPNcricinfo", "scene": "cricket"},
    {"n": 14, "place": "GAZA", "cat": "WAR", "badge": "REPORTED", "headline": "Two MSF staff killed in Gaza strike", "deck": "A strike hits a Gaza clinic, killing two MSF workers.", "source": "MSF · Reuters", "scene": "clinic"},
    {"n": 15, "place": "WEST BANK", "cat": "WAR", "badge": "REPORTED", "headline": "Settlers torch West Bank churches", "deck": "Israeli settlers set fire to churches in the West Bank.", "source": "Reuters · AP", "scene": "church"},
    {"n": 16, "place": "BOTSWANA", "cat": "WILDLIFE", "badge": "CONFIRMED", "headline": "41 elephants die in Kalahari", "deck": "At least 41 die in the Kalahari; water shortage suspected.", "source": "BBC", "scene": "elephant"},
    {"n": 17, "place": "LA PAZ", "cat": "PROTEST", "badge": "REPORTED", "headline": "Tear gas fired at La Paz drivers", "deck": "Police fire tear gas on day three of a transport strike.", "source": "AP", "scene": "protest"},
    {"n": 18, "place": "PARIS", "cat": "ECONOMY", "badge": "CONFIRMED", "headline": "French poverty highest since 1996", "deck": "Poverty in metropolitan France hits its highest since 1996.", "source": "Reuters · INSEE", "scene": "eiffel"},
    {"n": 19, "place": "TOKYO", "cat": "ECONOMY", "badge": "CONFIRMED", "headline": "Japan services hit six-month low", "deck": "Japan's services PMI eases to 50.9, a six-month low.", "source": "Reuters · S&P Global", "scene": "gauge"},
    {"n": 20, "place": "BRUSSELS", "cat": "ECONOMY", "badge": "CONFIRMED", "headline": "Eurozone jobless rate rises to 6.6%", "deck": "The eurozone jobless rate rises to 6.6% in October.", "source": "Eurostat · Reuters", "scene": "eustars"},
    {"n": 21, "place": "NEW YORK", "cat": "AID", "badge": "REPORTED", "headline": "US threatens UN food agency funds", "deck": "The US threatens to withhold funds from a UN food agency.", "source": "Reuters", "scene": "foodsack"},
    {"n": 22, "place": "NICOSIA", "cat": "EUROPE", "badge": "CONFIRMED", "headline": "Cyprus approved for Schengen", "deck": "The EU approves Greek Cyprus joining the Schengen area.", "source": "Reuters", "scene": "passport"},
    {"n": 23, "place": "BANGLADESH", "cat": "CRICKET", "badge": "CONFIRMED", "headline": "S. Africa win ODI by six wickets", "deck": "South Africa beat Bangladesh by six wickets in the 1st ODI.", "source": "ESPNcricinfo · Reuters", "scene": "odi"},
    {"n": 24, "place": "KYIV", "cat": "WAR", "badge": "REPORTED", "headline": "Daytime drones kill 25 in Ukraine", "deck": "German embassy and National Opera hit; 10 dead in Kyiv.", "source": "BBC · Washington Post", "scene": "blast"},
    {"n": 25, "place": "KHARKIV", "cat": "WAR", "badge": "REPORTED", "headline": "Bus-station strike kills 6", "deck": "A strike on a bus station kills 6 and wounds 12.", "source": "AP", "scene": "bus"},
    {"n": 26, "place": "JERUSALEM", "cat": "POLITICS", "badge": "REPORTED", "headline": "Eisenkot nears a new government", "deck": "Bloc deals sealed; closer to a government without Netanyahu.", "source": "AP", "scene": "knesset"},
    {"n": 27, "place": "WASHINGTON", "cat": "POLITICS", "badge": "CONFIRMED", "headline": "Senate passes Epstein bill", "deck": "Senate passes a second Epstein bill; it goes to Trump.", "source": "AP", "scene": "gavel"},
    {"n": 28, "place": "BANGKOK", "cat": "CULTURE", "badge": "CONFIRMED", "headline": "Thai dress joins UNESCO list", "deck": "Chud Thai, the national dress, wins UNESCO heritage status.", "source": "UNESCO", "scene": "temple"},
]

# One-liners 29-40 (place, text, source). No scene, no pin.
ONELINERS = [
    {"n": 29, "place": "BARCELONA", "text": "A blaze kills 4.", "source": "AP"},
    {"n": 30, "place": "FALKLANDS", "text": "A tribunal rejects Argentina's bid to halt UK-led oil drilling.", "source": "Reuters"},
    {"n": 31, "place": "BERLIN", "text": "Germany vows Ukraine support after a drone strike near its Kyiv embassy.", "source": "Reuters"},
    {"n": 32, "place": "CLIMATE", "text": "November: first month over 2°C above pre-industrial levels.", "source": "Copernicus · BBC"},
    {"n": 33, "place": "LONDON", "text": "The BBC launches an independent review of its Israel-Palestine coverage.", "source": "BBC"},
    {"n": 34, "place": "VILNIUS", "text": "Lithuania stations troops at the Kaliningrad border.", "source": "Reuters"},
    {"n": 35, "place": "KYIV", "text": "Ukraine appeals for air defences; 60 Patriot interceptors await US approval.", "source": "Reuters"},
    {"n": 36, "place": "CALIFORNIA", "text": "California sues prediction market Kalshi over illegal sports betting.", "source": "Reuters"},
    {"n": 37, "place": "WASHINGTON", "text": "Trump urges Congress to approve a $1.5 trillion military budget.", "source": "Reuters"},
    {"n": 38, "place": "BEIRUT", "text": "Rebuilding Lebanon after Israeli attacks to cost over $11bn, minister says.", "source": "Reuters"},
    {"n": 39, "place": "FRANCE", "text": "Assad adviser Bassam Hassan extradited from Lebanon over chemical attack.", "source": "AFP"},
    {"n": 40, "place": "JERUSALEM", "text": "Jerusalem bread wins UNESCO heritage status for Palestine.", "source": "UNESCO · AFP"},
]

# Stats strip: (big number, label) — each tied to a pictured story.
STATS = [
    ("96", "WARREN BUFFETT'S AGE"),
    ("7.5", "MAGNITUDE, ALEUTIAN QUAKE"),
    ("224", "MIGRANTS DEAD OFF MAURITANIA"),
    ("363", "VOTES FOR DELIMITATION BILL"),
    ("$96+", "BRENT CRUDE, ABOVE"),
    ("419", "VOTES TO FORCE EPSTEIN FILES"),
]

# Region chips: (label, count, colour).
CHIPS = [
    ("EAST ASIA", 2, (16, 110, 110)),
    ("N. AMERICA", 8, (46, 125, 50)),
    ("S. AMERICA", 1, (150, 90, 20)),
    ("MIDDLE EAST", 8, (140, 40, 40)),
    ("EUROPE", 14, (40, 90, 160)),
    ("S. & C. ASIA", 2, (120, 70, 130)),
    ("AFRICA", 2, (110, 80, 20)),
    ("SE ASIA", 1, (0, 120, 110)),
    ("OCEANIA", 1, (90, 60, 140)),
    ("GLOBAL", 1, (90, 90, 90)),
]

DATECHECK = (
    "Not today's news: Estonia closed its Russia border (1 Dec, AP); the M6.8 Mexico quake "
    "(30 Nov, USGS); the Myanmar school-bus crash (29 Nov, AP); the Wallis Annenberg wildlife "
    "crossing opening (2 Dec, AP); Britain's smart-glasses ban in parliament (2 Dec); the Mexico "
    "electoral-authority protest (2 Dec). Correction: the Iran–Starlink report is the Washington "
    "Post's, citing US officials. The Epstein bill forces release; the files are not yet public. "
    "The UN finding is \u201creasonable grounds\u201d, not a verdict. Kyiv: the British residence "
    "was hit 1 Dec (5 killed); the 25-killed strikes were 2 Dec, reported 3 Dec. Still to come: "
    "the tsunami all-clear; the Epstein release timetable; the full Beijing schedule. Badges: "
    "CONFIRMED = official count or several outlets · REPORTED = a named outlet · CLAIM = one side's word."
)

FOOTER = "Sources: Reuters, KCNA, AP, BBC, AFP, UN, USGS, NWS, Washington Post, The Hindu, ESPNcricinfo, Berkshire Hathaway. Drawn scenes — no AI images."

# ---------------------------------------------------------------- scenes
# Every scene draws into a box (x, y, w, h). Brief boxes are wide flat
# strips (196x20); lead boxes are wider strips (316x36). Keep motifs bold
# and simple: silhouette first, one accent colour, no tiny text.

def _sky(d, x, y, w, h, top, bot=None):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=top)
    if bot is not None:
        d.rectangle([x, y + h // 2, x + w - 1, y + h - 1], fill=bot)


def _sun(d, x, y, r, col=(240, 200, 60)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def _bldg(d, x, y, w, h, col, roof=None):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=col)
    if roof:
        d.polygon([(x - 2, y), (x + w // 2, y - roof), (x + w + 1, y)], fill=col)


def _flame(d, x, y, s):
    d.polygon([(x, y), (x + s * 0.4, y - s), (x + s * 0.7, y - s * 0.4),
               (x + s, y - s * 0.9), (x + s * 1.1, y)], fill=(235, 120, 20))
    d.polygon([(x + s * 0.25, y), (x + s * 0.55, y - s * 0.55),
               (x + s * 0.85, y)], fill=(250, 200, 40))


def _smoke(d, x, y, s, col=(90, 90, 95)):
    for dx, dy, r in ((0, 0, s), (s * 0.9, -s * 0.5, s * 0.8), (s * 1.8, -s * 0.2, s * 0.7)):
        d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=col)


def scene_train(d, x, y, w, h):
    _sky(d, x, y, w, h, (70, 110, 160), (90, 130, 90))
    d.rectangle([x, y + h - 6, x + w - 1, y + h - 1], fill=(60, 60, 60))
    bx, by, bw, bh = x + w // 4, y + 4, w // 2, h - 12
    d.rectangle([bx, by, bx + bw, by + bh], fill=(30, 60, 110))
    d.rectangle([bx, by, bx + bw, by + 5], fill=(200, 40, 40))
    for i in range(5):
        wx = bx + 8 + i * (bw - 16) // 5
        d.rectangle([wx, by + 8, wx + 12, by + 16], fill=(220, 230, 240))
    d.rectangle([bx - 14, by + 2, bx, by + bh], fill=(30, 60, 110))
    d.polygon([(bx - 14, by + 2), (bx - 4, by + 2), (bx, by + 10), (bx - 14, by + 10)], fill=(220, 230, 240))
    for cx in (x + 12, x + w - 12):
        d.ellipse([cx - 4, by + bh - 2, cx + 4, by + bh + 6], fill=(20, 20, 20))


def scene_ledger(d, x, y, w, h):
    _sky(d, x, y, w, h, (40, 60, 90), (24, 40, 66))
    cx = x + w // 2
    d.rectangle([cx - 52, y + 6, cx + 28, y + h - 4], fill=(250, 244, 220))
    d.rectangle([cx - 52, y + 6, cx + 28, y + 11], fill=(150, 30, 30))
    for i, ly in enumerate((y + 15, y + 21, y + 27)):
        d.line([cx - 46, ly, cx + 22, ly], fill=(120, 120, 120), width=1)
    d.text((cx - 40, y + 13), "$", font=font(F_SERIF_B, 16), fill=(150, 30, 30))
    for i, ox in enumerate((cx + 38, cx + 50, cx + 62)):
        d.ellipse([ox, y + h - 12, ox + 10, y + h - 4], fill=GOLD)
        d.ellipse([ox, y + h - 12, ox + 10, y + h - 9], fill=GOLD_L)


def scene_quake(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 90, 60), (30, 60, 110))
    for i, (mx, mh) in enumerate(((x + 10, 14), (x + w // 3, 20), (x + 2 * w // 3, 16))):
        d.polygon([(mx - 26, y + h - 6), (mx, y + h - 6 - mh), (mx + 26, y + h - 6)], fill=(40, 45, 60))
    d.polygon([(x, y + h - 4), (x + w // 4, y + h - 14), (x + w // 2, y + h - 4),
               (x + 3 * w // 4, y + h - 12), (x + w - 1, y + h - 4), (x + w - 1, y + h - 1),
               (x, y + h - 1)], fill=(30, 90, 140))
    tx, ty = x + w - 52, y + 4
    d.polygon([(tx, ty + 18), (tx + 11, ty), (tx + 22, ty + 18)], outline=(255, 220, 60), width=2)
    d.rectangle([tx + 10, ty + 8, tx + 12, ty + 14], fill=(255, 220, 60))
    d.ellipse([tx + 10, ty + 15, tx + 12, ty + 17], fill=(255, 220, 60))


def scene_un(d, x, y, w, h):
    _sky(d, x, y, w, h, (120, 170, 220), (90, 140, 190))
    d.rectangle([x + w // 2 - 30, y + 6, x + w // 2 + 30, y + h - 1], fill=(240, 240, 240))
    d.polygon([(x + w // 2 - 34, y + 6), (x + w // 2, y - 1), (x + w // 2 + 34, y + 6)], fill=(200, 200, 200))
    for i in range(5):
        cx = x + w // 2 - 24 + i * 12
        d.rectangle([cx, y + 10, cx + 4, y + h - 1], fill=(90, 130, 180))
    d.ellipse([x + 8, y + 2, x + 20, y + 14], outline=(255, 255, 255), width=2)
    d.line([x + 8, y + 8, x + 20, y + 8], fill=(255, 255, 255), width=1)


def scene_boat(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 190, 220), (30, 100, 160))
    d.polygon([(x + w // 2 - 30, y + 12), (x + w // 2 + 34, y + 6), (x + w // 2 + 22, y + h - 2),
               (x + w // 2 - 18, y + h - 2)], fill=(120, 70, 40))
    d.line([x + w // 2 + 4, y + 2, x + w // 2 + 4, y + 10], fill=(80, 50, 30), width=2)
    for wx in range(x, x + w, 16):
        d.arc([wx, y + h - 8, wx + 16, y + h + 2], 180, 360, fill=(255, 255, 255), width=2)


def scene_kyiv(d, x, y, w, h):
    _sky(d, x, y, w, h, (90, 110, 140), (60, 70, 90))
    for bx, bh in ((x + 8, 10), (x + 30, 14), (x + 58, 9), (x + 84, 13), (x + 112, 8), (x + 138, 12), (x + 164, 9)):
        d.rectangle([bx, y + h - bh, bx + 16, y + h - 1], fill=(40, 45, 60))
    d.rectangle([x + 116, y + h - 18, x + 118, y + h - 8], fill=(40, 45, 60))
    _smoke(d, x + w - 40, y + 8, 3)


def scene_reel(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 30, 40), (60, 50, 70))
    cx, cy, r = x + w // 2, y + h // 2, 9
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(220, 200, 120), width=2)
    for ang in (0, 72, 144, 216, 288):
        import math
        px, py = cx + 5.5 * math.cos(math.radians(ang)), cy + 5.5 * math.sin(math.radians(ang))
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(220, 200, 120))
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(220, 200, 120))
    d.rectangle([x + 8, y + h - 6, x + 34, y + h - 2], fill=(200, 40, 40))
    d.rectangle([x + w - 34, y + 2, x + w - 8, y + 6], fill=(200, 40, 40))


def scene_capitol(d, x, y, w, h):
    _sky(d, x, y, w, h, (140, 180, 220), (120, 160, 90))
    cx = x + w // 2
    d.rectangle([cx - 34, y + 10, cx + 34, y + h - 1], fill=(245, 245, 240))
    d.ellipse([cx - 12, y + 1, cx + 12, y + 11], fill=(245, 245, 240))
    d.rectangle([cx - 1, y - 1, cx + 1, y + 2], fill=(90, 90, 90))
    for i in range(5):
        px = cx - 28 + i * 13
        d.rectangle([px, y + 12, px + 4, y + h - 1], fill=(200, 200, 190))


def scene_satellite(d, x, y, w, h):
    _sky(d, x, y, w, h, (20, 25, 50), (40, 50, 90))
    cx, cy = x + w // 2, y + h // 2
    d.rectangle([cx - 26, cy - 4, cx - 8, cy + 4], fill=(40, 90, 160))
    d.rectangle([cx - 6, cy - 3, cx + 6, cy + 3], fill=(200, 200, 210))
    d.rectangle([cx + 8, cy - 4, cx + 26, cy + 4], fill=(40, 90, 160))
    for r in (8, 12):
        d.arc([cx - r, cy - r, cx + r, cy + r], 300, 60, fill=(250, 220, 80), width=1)
    d.ellipse([cx - 30, cy - 8, cx - 26, cy - 4], fill=(250, 220, 80))


def scene_parliament(d, x, y, w, h):
    _sky(d, x, y, w, h, (230, 180, 120), (150, 90, 60))
    cx = x + w // 2
    d.polygon([(cx - 40, y + 8), (cx, y - 2), (cx + 40, y + 8)], fill=(170, 60, 40))
    d.rectangle([cx - 36, y + 8, cx + 36, y + h - 1], fill=(240, 225, 200))
    for i in range(5):
        px = cx - 30 + i * 13
        d.rectangle([px, y + 11, px + 4, y + h - 1], fill=(170, 120, 80))
    d.rectangle([cx - 6, y + 14, cx + 6, y + h - 1], fill=(60, 60, 60))


def scene_derrick(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 200, 120), (120, 90, 50))
    _sun(d, x + w - 22, y + 5, 5)
    cx = x + w // 2
    d.polygon([(cx - 14, y + h - 1), (cx - 4, y + 2), (cx + 4, y + 2), (cx + 14, y + h - 1)], outline=(40, 40, 40), width=2)
    d.line([cx - 9, y + 8, cx + 9, y + 8], fill=(40, 40, 40), width=1)
    d.line([cx - 12, y + 13, cx + 12, y + 13], fill=(40, 40, 40), width=1)
    d.rectangle([cx - 24, y + h - 7, cx - 14, y + h - 1], fill=(30, 60, 110))
    d.rectangle([cx + 14, y + h - 7, cx + 24, y + h - 1], fill=(30, 60, 110))


def scene_storm(d, x, y, w, h):
    _sky(d, x, y, w, h, (70, 80, 100), (50, 60, 80))
    cx, cy = x + w // 2 - 20, y + 6
    for dx, dy, r in ((0, 0, 7), (10, -2, 8), (20, 0, 7), (30, 1, 6)):
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=(40, 45, 60))
    d.polygon([(x + w - 40, y + 4), (x + w - 34, y + 12), (x + w - 38, y + 12), (x + w - 30, y + h - 2),
               (x + w - 36, y + h - 2), (x + w - 32, y + 12), (x + w - 38, y + 12)], fill=(250, 220, 60))
    for rx in range(x + 10, x + w - 50, 12):
        d.line([rx, y + 14, rx - 2, y + h - 2], fill=(150, 180, 220), width=1)


def scene_cricket(d, x, y, w, h):
    _sky(d, x, y, w, h, (120, 180, 120), (60, 140, 60))
    d.rectangle([x + w // 2 - 40, y + h - 8, x + w // 2 + 40, y + h - 1], fill=(210, 180, 130))
    for i, sx in enumerate((x + w // 2 - 24, x + w // 2 - 20, x + w // 2 - 16)):
        d.rectangle([sx, y + h - 14, sx + 2, y + h - 8], fill=(240, 220, 160))
    d.rectangle([x + w // 2 + 22, y + 2, x + w // 2 + 30, y + 14], fill=(150, 100, 50))
    d.rectangle([x + w // 2 + 24, y + 12, x + w // 2 + 28, y + h - 8], fill=(120, 80, 40))
    d.ellipse([x + w - 20, y + 3, x + w - 14, y + 9], fill=(180, 30, 30))


def scene_clinic(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 210, 220), (160, 170, 180))
    cx = x + w // 2
    d.rectangle([cx - 30, y + 6, cx + 30, y + h - 1], fill=(250, 250, 250))
    d.rectangle([cx - 4, y + 2, cx + 4, y + 10], fill=(200, 30, 30))
    d.rectangle([cx - 8, y + 5, cx + 8, y + 7], fill=(200, 30, 30))
    d.rectangle([cx - 20, y + 12, cx - 12, y + h - 1], fill=(90, 130, 180))
    d.rectangle([cx + 12, y + 12, cx + 20, y + h - 1], fill=(90, 130, 180))


def scene_church(d, x, y, w, h):
    _sky(d, x, y, w, h, (60, 60, 80), (30, 30, 45))
    cx = x + w // 2 - 10
    d.rectangle([cx - 18, y + 6, cx + 18, y + h - 1], fill=(220, 210, 190))
    d.polygon([(cx - 20, y + 6), (cx, y - 2), (cx + 20, y + 6)], fill=(120, 60, 50))
    d.line([cx, y - 1, cx, y + 4], fill=(220, 200, 80), width=1)
    d.line([cx - 3, y + 1, cx + 3, y + 1], fill=(220, 200, 80), width=1)
    _flame(d, x + w - 40, y + h - 1, 5)
    _flame(d, x + w - 26, y + h - 1, 4)


def scene_elephant(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 200, 130), (200, 160, 90))
    cx, cy = x + w // 2 - 6, y + h - 2
    d.ellipse([cx - 26, cy - 12, cx + 4, cy - 1], fill=(115, 115, 120))
    d.ellipse([cx + 2, cy - 11, cx + 15, cy - 1], fill=(115, 115, 120))
    d.ellipse([cx + 2, cy - 11, cx + 9, cy - 4], fill=(95, 95, 100))
    d.line([cx + 13, cy - 5, cx + 16, cy + 1], fill=(115, 115, 120), width=3)
    d.polygon([(cx + 13, cy - 3), (cx + 21, cy - 1), (cx + 13, cy - 1)], fill=(240, 240, 230))
    d.rectangle([cx - 22, cy - 5, cx - 18, cy], fill=(100, 100, 105))
    d.rectangle([cx - 2, cy - 5, cx + 2, cy], fill=(100, 100, 105))
    d.line([x + w - 26, y + 2, x + w - 26, y + h - 8], fill=(110, 80, 40), width=2)
    d.ellipse([x + w - 34, y + 1, x + w - 18, y + 7], fill=(90, 130, 50))


def scene_protest(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 150, 160), (100, 100, 110))
    for px, py in ((x + 20, y + h - 6), (x + 44, y + h - 8), (x + 68, y + h - 6), (x + 92, y + h - 8)):
        d.ellipse([px - 4, py - 8, px + 4, py], fill=(50, 40, 35))
        d.rectangle([px - 5, py, px + 5, y + h - 1], fill=(70, 90, 130))
    d.rectangle([x + w - 62, y + 2, x + w - 22, y + 12], fill=(250, 245, 230))
    d.line([x + w - 42, y + 12, x + w - 42, y + h - 2], fill=(90, 70, 40), width=2)
    d.text((x + w - 60, y + 3), "NO", font=font(F_SANS_B, 8), fill=(180, 30, 30))
    _smoke(d, x + w // 2 - 40, y + 10, 3, col=(160, 160, 160))


def scene_eiffel(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 190, 220), (150, 140, 170))
    cx = x + w // 2 - 30
    d.polygon([(cx - 12, y + h - 1), (cx, y + 1), (cx + 12, y + h - 1)], outline=(60, 50, 70), width=2)
    d.line([cx - 8, y + h - 7, cx + 8, y + h - 7], fill=(60, 50, 70), width=1)
    d.line([cx - 5, y + h - 13, cx + 5, y + h - 13], fill=(60, 50, 70), width=1)
    for i, bh in enumerate((4, 7, 10, 13)):
        bx = x + w - 52 + i * 12
        d.rectangle([bx, y + h - 1 - bh, bx + 8, y + h - 1], fill=(180, 30, 30))


def scene_gauge(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 50, 80), (20, 35, 60))
    cx, cy, r = x + w // 2 - 20, y + h // 2 + 2, 8
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(220, 220, 220), width=2)
    d.line([cx, cy, cx + 6, cy - 6], fill=(250, 80, 60), width=2)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(220, 220, 220))
    d.text((x + w - 52, y + 3), "50.9", font=font(F_SANS_B, 11), fill=(255, 255, 255))


def scene_eustars(d, x, y, w, h):
    _sky(d, x, y, w, h, (20, 40, 110), (20, 40, 110))
    import math
    cx, cy, r = x + w // 2 - 24, y + h // 2, 8
    for i in range(8):
        ang = math.radians(i * 45 - 90)
        px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
        d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=(250, 220, 60))
    d.text((x + w - 48, y + 4), "6.6%", font=font(F_SANS_B, 11), fill=(255, 255, 255))


def scene_foodsack(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 220, 240), (170, 190, 210))
    cx = x + w // 2
    d.polygon([(cx - 18, y + h - 1), (cx - 14, y + 6), (cx + 14, y + 6), (cx + 18, y + h - 1)], fill=(230, 220, 190))
    d.rectangle([cx - 14, y + 4, cx + 14, y + 7], fill=(180, 160, 120))
    d.line([cx, y + 2, cx - 4, y - 1], fill=(90, 130, 50), width=2)
    d.line([cx, y + 2, cx + 5, y - 1], fill=(90, 130, 50), width=2)
    d.ellipse([x + w - 30, y + 2, x + w - 18, y + 14], outline=(255, 255, 255), width=2)


def scene_passport(d, x, y, w, h):
    _sky(d, x, y, w, h, (90, 120, 170), (60, 90, 140))
    cx = x + w // 2
    d.rectangle([cx - 16, y + 2, cx + 16, y + h - 2], fill=(20, 40, 90))
    d.ellipse([cx - 7, y + 5, cx + 7, y + h - 7], outline=GOLD, width=1)
    d.line([cx - 20, y + h - 5, cx + 20, y + h - 5], fill=(220, 220, 220), width=2)
    for gx in (x + 12, x + w - 16):
        d.line([gx, y + 2, gx, y + h - 2], fill=(200, 200, 200), width=2)


def scene_odi(d, x, y, w, h):
    _sky(d, x, y, w, h, (120, 180, 120), (60, 140, 60))
    d.rectangle([x + w // 2 - 40, y + h - 8, x + w // 2 + 40, y + h - 1], fill=(210, 180, 130))
    d.rectangle([x + w // 2 - 8, y + 2, x + w // 2, y + 14], fill=(150, 100, 50))
    d.rectangle([x + w // 2 - 6, y + 12, x + w // 2 - 2, y + h - 8], fill=(120, 80, 40))
    d.ellipse([x + w // 2 + 12, y + 4, x + w // 2 + 20, y + 12], fill=(200, 40, 40))
    d.text((x + w - 34, y + 1), "6", font=font(F_SERIF_B, 14), fill=(255, 255, 255))


def scene_blast(d, x, y, w, h):
    _sky(d, x, y, w, h, (80, 90, 120), (50, 55, 75))
    for bx, bh in ((x + 8, 9), (x + 30, 13), (x + 58, 8), (x + 84, 12), (x + 112, 9), (x + 140, 11), (x + 166, 8)):
        d.rectangle([bx, y + h - bh, bx + 15, y + h - 1], fill=(35, 40, 55))
    cx, cy = x + w // 2 + 30, y + 8
    d.ellipse([cx - 8, cy - 5, cx + 8, cy + 5], fill=(250, 160, 40))
    d.ellipse([cx - 4, cy - 8, cx + 4, cy + 2], fill=(250, 210, 90))
    _smoke(d, x + w - 60, y + 4, 3)
    _smoke(d, x + 16, y + 6, 2)


def scene_bus(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 180, 210), (120, 130, 140))
    cx = x + w // 2
    d.rectangle([cx - 30, y + 5, cx + 10, y + h - 6], fill=(240, 200, 60))
    d.rectangle([cx + 10, y + 8, cx + 30, y + h - 6], fill=(40, 90, 160))
    for i in range(3):
        wx = cx - 26 + i * 12
        d.rectangle([wx, y + 8, wx + 8, y + 12], fill=(220, 235, 245))
    d.ellipse([cx - 22, y + h - 7, cx - 14, y + h - 1], fill=(20, 20, 20))
    d.ellipse([cx + 16, y + h - 7, cx + 24, y + h - 1], fill=(20, 20, 20))
    _smoke(d, x + w - 30, y + 6, 2)


def scene_knesset(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 190, 230), (120, 160, 200))
    cx = x + w // 2 - 12
    d.rectangle([cx - 30, y + 8, cx + 30, y + h - 1], fill=(235, 230, 215))
    d.polygon([(cx - 32, y + 8), (cx, y - 1), (cx + 32, y + 8)], fill=(200, 190, 170))
    for i in range(4):
        px = cx - 24 + i * 14
        d.rectangle([px, y + 11, px + 4, y + h - 1], fill=(180, 170, 150))
    fx = x + w - 34
    d.rectangle([fx, y + 2, fx + 22, y + h - 4], fill=(255, 255, 255))
    d.rectangle([fx, y + 5, fx + 22, y + 7], fill=(40, 90, 180))
    d.rectangle([fx, y + h - 8, fx + 22, y + h - 6], fill=(40, 90, 180))


def scene_gavel(d, x, y, w, h):
    # A judge's gavel, drawn big and diagonal so it reads at 20 px tall:
    # pale bench background, dark head bar, handle, round sound block.
    _sky(d, x, y, w, h, (238, 224, 196), (214, 196, 160))
    cx, cy = x + w // 2, y + h // 2
    d.ellipse([cx - 52, cy + 3, cx - 28, cy + 9], fill=(120, 85, 45))
    d.ellipse([cx - 50, cy + 3, cx - 30, cy + 7], fill=(150, 110, 60))
    d.line([cx - 30, cy + 6, cx + 34, cy - 6], fill=(140, 100, 55), width=3)
    d.polygon([(cx + 22, cy - 11), (cx + 48, cy - 5), (cx + 44, cy + 1),
               (cx + 18, cy - 5)], fill=(110, 75, 35))
    d.polygon([(cx + 24, cy - 10), (cx + 46, cy - 5), (cx + 44, cy - 2),
               (cx + 22, cy - 7)], fill=(160, 115, 60))
    d.rectangle([x + w - 30, y + h - 8, x + w - 10, y + h - 2], fill=(250, 250, 245))
    d.line([x + w - 28, y + h - 5, x + w - 12, y + h - 5], fill=(140, 140, 140), width=1)


def scene_temple(d, x, y, w, h):
    _sky(d, x, y, w, h, (250, 200, 90), (230, 160, 60))
    cx = x + w // 2
    d.polygon([(cx - 6, y + h - 1), (cx, y + 1), (cx + 6, y + h - 1)], fill=(200, 150, 30))
    d.polygon([(cx - 16, y + h - 1), (cx - 10, y + 10), (cx + 10, y + 10), (cx + 16, y + h - 1)], fill=(170, 120, 40))
    d.rectangle([cx - 24, y + h - 6, cx + 24, y + h - 1], fill=(140, 90, 40))
    d.ellipse([cx - 2, y + 2, cx + 2, y + 6], fill=(255, 230, 120))


SCENES = {
    "train": scene_train, "ledger": scene_ledger, "quake": scene_quake,
    "un": scene_un, "boat": scene_boat, "kyiv": scene_kyiv, "reel": scene_reel,
    "capitol": scene_capitol, "satellite": scene_satellite, "parliament": scene_parliament,
    "derrick": scene_derrick, "storm": scene_storm, "cricket": scene_cricket,
    "clinic": scene_clinic, "church": scene_church, "elephant": scene_elephant,
    "protest": scene_protest, "eiffel": scene_eiffel, "gauge": scene_gauge,
    "eustars": scene_eustars, "foodsack": scene_foodsack, "passport": scene_passport,
    "odi": scene_odi, "blast": scene_blast, "bus": scene_bus, "knesset": scene_knesset,
    "gavel": scene_gavel, "temple": scene_temple,
}

# ---------------------------------------------------------------- map data
# Simplified continent outlines in (lon, lat). Stylised, not survey-grade.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-85, 70), (-80, 73), (-75, 62), (-70, 45), (-75, 35), (-80, 26), (-85, 30), (-90, 21), (-95, 19), (-100, 16), (-105, 20), (-110, 23), (-115, 30), (-120, 34), (-125, 40), (-125, 49), (-135, 58), (-150, 60), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10), (-35, -15), (-40, -25), (-50, -35), (-60, -40), (-70, -50), (-70, -40), (-75, -30), (-75, -20), (-80, -15), (-80, -5)],
    [(-18, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15), (45, 10), (50, 0), (40, -10), (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (10, -5), (5, 5), (-5, 5), (-10, 5), (-15, 10)],
    [(-10, 36), (-10, 44), (0, 48), (-5, 50), (0, 52), (5, 55), (10, 58), (15, 55), (20, 60), (25, 65), (30, 70), (40, 68), (50, 70), (60, 70), (70, 72), (80, 73), (90, 75), (100, 77), (110, 76), (120, 73), (130, 72), (140, 72), (150, 70), (160, 66), (170, 66), (178, 65), (170, 60), (160, 55), (150, 50), (140, 45), (135, 40), (130, 35), (127, 35), (122, 32), (120, 28), (115, 22), (110, 20), (105, 15), (100, 10), (95, 15), (90, 22), (85, 20), (80, 15), (75, 10), (70, 8), (65, 25), (60, 25), (55, 26), (50, 28), (48, 30), (44, 30), (40, 32), (35, 36), (30, 36), (25, 36), (20, 38), (15, 38), (10, 38), (5, 38), (0, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32), (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (150, -25), (146, -20), (142, -15), (140, -12), (135, -12), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (142, 42), (145, 44), (142, 40), (140, 37), (137, 36), (133, 34)],
    [(167, -45), (170, -42), (174, -41), (177, -38), (175, -36), (173, -35), (170, -38)],
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-25, 70), (-35, 75), (-50, 75), (-58, 70)],
]

# Main-map pins: (story n, lon, lat, dx, dy) — dx/dy hand nudges in px so
# crowded coasts stay readable. Inset pins: (n, lon, lat, dx, dy); the
# Levant cluster is hand-spread in the inset corner (see run log).
MAIN_PINS = [
    (1, 116.4, 39.9, 0, 0), (2, -95.9, 41.3, -4, -4), (3, -172.0, 52.0, 4, 0),
    (5, -16.0, 18.1, 0, 0), (8, -77.0, 38.9, -14, 6), (9, 51.4, 35.7, 0, 0),
    (10, 77.2, 28.6, 0, 0), (11, 56.5, 26.5, 8, 4), (12, -119.0, 34.5, 0, 0),
    (13, 174.8, -41.3, -2, 0), (16, 25.0, -22.0, 0, 0), (17, -68.2, -16.5, 0, 0),
    (19, 139.7, 35.7, 0, 0), (21, -74.0, 40.7, 12, -8), (23, 90.4, 23.8, 0, 0),
    (27, -77.0, 38.9, 12, 10), (28, 100.5, 13.8, 0, 0),
]
INSET_PINS = [
    (6, 30.52, 50.45, 0, 0), (7, -0.13, 51.5, 0, 0), (18, 2.35, 48.85, 0, 0),
    (20, 4.35, 50.85, 3, -3), (24, 30.52, 50.45, 12, -8), (25, 36.23, 49.99, 0, 0),
    (4, 35.5, 33.9, -22, -14), (14, 34.45, 31.5, -22, 0), (15, 35.2, 31.95, -6, -8),
    (22, 33.38, 35.19, -34, -16), (26, 35.21, 31.77, 2, -1),
]

# ---------------------------------------------------------------- drawing
TOP_H, MAST_H, LEAD_H, STAT_H = 15, 79, 144, 26
BHEAD_H, GRID_CARD, GRID_GAP = 14, 103, 5
AHEAD_H, ALSO_ROW = 14, 12
MAP_H, FOOT_H = 105, 12
GAP = 2


def badge(d, x, y, text):
    fnt = font(F_SANS_B, 8)
    tw = d.textlength(text, font=fnt)
    bw, bh = int(tw) + 10, 12
    col = (46, 125, 50) if text == "CONFIRMED" else (40, 90, 160)
    d.rounded_rectangle([x, y, x + bw - 1, y + bh - 1], radius=6, fill=col)
    d.text((x + 5, y + 1), text, font=fnt, fill=(255, 255, 255))
    return bw


def draw_top(d, y):
    d.rectangle([0, y, W - 1, y + TOP_H - 1], fill=NAVY)
    fnt = font(F_SANS_B, 10)
    d.text((MARGIN, y + 2), "THE WORLD IN ONE DAY", font=fnt, fill=GOLD_L)
    right = "40 STORIES · 9 REGIONS · 28 DRAWN SCENES"
    d.text((W - MARGIN - d.textlength(right, font=fnt), y + 2), right, font=fnt, fill=(255, 255, 255))


def draw_masthead(d, y):
    fnt = font(F_SERIF_B, 38)
    title = "THURSDAY 3 DECEMBER 2026"
    tw = d.textlength(title, font=fnt)
    d.text(((W - tw) / 2, y), title, font=fnt, fill=INK)
    y += 46
    fnt2 = font(F_SANS_B, 13)
    sub = "Kim in Beijing  ·  Buffett dies at 96  ·  Alaska quake M7.5"
    tw = d.textlength(sub, font=fnt2)
    d.text(((W - tw) / 2, y), sub, font=fnt2, fill=RED)
    y += 17
    fnt3 = font(F_SANS_B, 10)
    total = 0
    widths = []
    for label, count, _ in CHIPS:
        t = "%s %d" % (label, count)
        widths.append(d.textlength(t, font=fnt3) + 16)
        total += widths[-1]
    total += (len(CHIPS) - 1) * 4
    assert total <= W - 2 * MARGIN, "chips overflow: %d" % total
    x = (W - total) / 2
    for (label, count, col), wd in zip(CHIPS, widths):
        d.rounded_rectangle([x, y, x + wd - 1, y + 15], radius=7, fill=col)
        d.text((x + 8, y + 2), "%s %d" % (label, count), font=fnt3, fill=(255, 255, 255))
        x += wd + 4
    return y + 16


def draw_leads(d, y):
    cw = (W - 2 * MARGIN - 2 * GUT) // 3
    for i, lead in enumerate(LEADS):
        x = MARGIN + i * (cw + GUT)
        d.rectangle([x, y, x + cw - 1, y + LEAD_H - 1], fill=CARD, outline=GREY_L)
        d.line([x, y, x + cw - 1, y], fill=RED, width=2)
        cy = y + 2
        SCENES[lead["scene"]](d, x + 2, cy, cw - 4, 36)
        cy += 38
        fnt_h = font(F_SANS_B, 11)
        d.text((x + 6, cy), "%d · %s · %s" % (lead["n"], lead["cat"], lead["place"]), font=fnt_h, fill=RED)
        cy += 13
        fnt_t = font(F_SERIF_B, 20)
        lines = wrap(d, lead["headline"], fnt_t, cw - 12, 2)
        for ln in lines:
            d.text((x + 6, cy), ln, font=fnt_t, fill=INK)
            cy += 22
        while len(lines) < 2:
            cy += 22
            lines.append("")
        fnt_d = font(F_SANS, 10)
        lines = wrap(d, lead["deck"], fnt_d, cw - 12, 2)
        for ln in lines:
            d.text((x + 6, cy), ln, font=fnt_d, fill=INK)
            cy += 12
        while len(lines) < 2:
            cy += 12
            lines.append("")
        fnt_w = font(F_SANS_B, 10)
        d.text((x + 6, cy), "WHY IT MATTERS: " + lead["why"], font=fnt_w, fill=RED_D)
        cy += 12
        fnt_s = font(F_SANS, 9)
        d.text((x + 6, cy), "Source: " + lead["source"], font=fnt_s, fill=GREY)
        badge(d, x + cw - 6 - 62, cy - 1, lead["badge"])
        assert cy + 11 <= y + LEAD_H, "lead %d overflows" % lead["n"]
    return y + LEAD_H


def draw_stats(d, y):
    d.rectangle([0, y, W - 1, y + STAT_H - 1], fill=NAVY)
    cw = W // len(STATS)
    fnt_n = font(F_SANS_B, 17)
    fnt_l = font(F_SANS, 8)
    for i, (num, label) in enumerate(STATS):
        x = i * cw
        if i:
            d.line([x, y + 3, x, y + STAT_H - 4], fill=(120, 140, 180), width=1)
        tw = d.textlength(num, font=fnt_n)
        d.text((x + (cw - tw) / 2, y + 1), num, font=fnt_n, fill=GOLD_L)
        tw = d.textlength(label, font=fnt_l)
        d.text((x + (cw - tw) / 2, y + 17), label, font=fnt_l, fill=(255, 255, 255))
    return y + STAT_H


def draw_brief_header(d, y):
    fnt = font(F_SANS_B, 13)
    d.text((MARGIN, y), "THE DAY IN TWENTY-FIVE", font=fnt, fill=INK)
    fnt2 = font(F_SANS_B, 11)
    right = "STORIES 4–28"
    d.text((W - MARGIN - d.textlength(right, font=fnt2), y + 1), right, font=fnt2, fill=RED)
    d.line([MARGIN, y + 13, W - MARGIN, y + 13], fill=RED, width=1)
    return y + BHEAD_H


def draw_briefs(d, y):
    cw = (W - 2 * MARGIN - 4 * GRID_GAP) // 5
    for row in range(5):
        for col in range(5):
            b = BRIEFS[row * 5 + col]
            x = MARGIN + col * (cw + GRID_GAP)
            yy = y + row * (GRID_CARD + GRID_GAP)
            d.rectangle([x, yy, x + cw - 1, yy + GRID_CARD - 1], fill=CARD, outline=GREY_L)
            SCENES[b["scene"]](d, x + 1, yy + 1, cw - 2, 20)
            cy = yy + 22
            fnt_h = font(F_SANS_B, 10)
            d.text((x + 5, cy), "%d · %s · %s" % (b["n"], b["cat"], b["place"]), font=fnt_h, fill=RED)
            cy += 13
            fnt_t = font(F_SERIF_B, 15)
            lines = wrap(d, b["headline"], fnt_t, cw - 10, 2)
            for ln in lines:
                d.text((x + 5, cy), ln, font=fnt_t, fill=INK)
                cy += 16
            while len(lines) < 2:
                cy += 16
                lines.append("")
            fnt_d = font(F_SANS, 10)
            lines = wrap(d, b["deck"], fnt_d, cw - 10, 2)
            for ln in lines:
                d.text((x + 5, cy), ln, font=fnt_d, fill=INK)
                cy += 12
            while len(lines) < 2:
                cy += 12
                lines.append("")
            fnt_s = font(F_SANS, 9)
            bw = badge(d, x + cw - 5 - 62, cy, b["badge"])
            src = b["source"]
            assert d.textlength(src, font=fnt_s) <= cw - 10 - bw - 4, "source collides: %r" % src
            d.text((x + 5, cy + 1), src, font=fnt_s, fill=GREY)
            assert cy + 12 <= yy + GRID_CARD, "brief %d overflows" % b["n"]
    return y + 5 * GRID_CARD + 4 * GRID_GAP


def draw_also(d, y):
    fnt = font(F_SANS_B, 13)
    d.text((MARGIN, y), "ALSO TODAY", font=fnt, fill=INK)
    fnt2 = font(F_SANS_B, 11)
    right = "STORIES 29–40"
    d.text((W - MARGIN - d.textlength(right, font=fnt2), y + 1), right, font=fnt2, fill=RED)
    d.line([MARGIN, y + 13, W - MARGIN, y + 13], fill=RED, width=1)
    y += AHEAD_H
    fnt_b = font(F_SANS_B, 10)
    fnt_r = font(F_SANS, 10)
    colw = (W - 2 * MARGIN - GUT) // 2
    for i, item in enumerate(ONELINERS):
        cx = MARGIN + (i // 6) * (colw + GUT)
        cy = y + (i % 6) * ALSO_ROW
        num = "%d %s — " % (item["n"], item["place"])
        d.text((cx, cy), num, font=fnt_b, fill=RED_D)
        nx = cx + d.textlength(num, font=fnt_b)
        rest = item["text"] + "  " + item["source"]
        assert d.textlength(rest, font=fnt_r) <= colw - (nx - cx) - 2, "one-liner overflows: %r" % rest
        d.text((nx, cy), rest, font=fnt_r, fill=INK)
    return y + 6 * ALSO_ROW


def _lonlat_to_xy(lon, lat, x0, y0, w, h, lon0, lon1, lat0, lat1):
    px = x0 + (lon - lon0) / (lon1 - lon0) * w
    py = y0 + (lat0 - lat) / (lat0 - lat1) * h
    return px, py


def _draw_pin(d, cx, cy, n):
    r = 5
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=1)
    fnt = font(F_SANS_B, 7)
    t = str(n)
    tw = d.textlength(t, font=fnt)
    d.text((cx - tw / 2, cy - 4), t, font=fnt, fill=(255, 255, 255))


def _check_dist(points, floor, where):
    worst = 999.0
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            (ax, ay, an), (bx, by, bn) = points[i], points[j]
            dist = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
            worst = min(worst, dist)
            assert dist >= floor, "%s pins %s/%s too close: %.1f" % (where, an, bn, dist)
    return worst


def draw_map_row(img, d, y):
    # Three panels: world map | Europe & Med inset | DATE CHECK.
    # Each map is drawn on its own image first and pasted in, so continent
    # polygons that run past the lat/lon window are clipped at the panel
    # edge instead of painting over the rows above.
    map_w, inset_w = 300, 200
    x_map = MARGIN
    x_inset = MARGIN + map_w + GUT
    x_dc = x_inset + inset_w + GUT
    dc_w = W - MARGIN - x_dc
    fnt_h = font(F_SANS_B, 11)
    d.text((x_map, y), "WHERE IT HAPPENED — PINS ARE STORIES 1–28", font=fnt_h, fill=INK)
    d.text((x_inset, y), "EUROPE & THE MED", font=fnt_h, fill=INK)
    d.text((x_dc, y), "DATE CHECK", font=font(F_SANS_B, 12), fill=RED)
    my = y + 14
    mh = MAP_H - 14
    world = Image.new("RGB", (map_w, mh), SEA)
    dm = ImageDraw.Draw(world)
    for poly in CONTINENTS:
        pts = [_lonlat_to_xy(lon, lat, 0, 0, map_w, mh, -180, 180, 75, -55) for lon, lat in poly]
        dm.polygon(pts, fill=LAND, outline=LAND_D)
    pts = []
    for n, lon, lat, dx, dy in MAIN_PINS:
        px, py = _lonlat_to_xy(lon, lat, 0, 0, map_w, mh, -180, 180, 75, -55)
        pts.append((px + dx, py + dy, n))
    worst_main = _check_dist(pts, 9.5, "main")
    for px, py, n in pts:
        _draw_pin(dm, px, py, n)
    img.paste(world, (x_map, my))
    d.rectangle([x_map, my, x_map + map_w - 1, my + mh - 1], outline=GREY_L)
    inset = Image.new("RGB", (inset_w, mh), SEA)
    di = ImageDraw.Draw(inset)
    for poly in CONTINENTS:
        pts2 = [_lonlat_to_xy(lon, lat, 0, 0, inset_w, mh, -11, 38, 61, 30) for lon, lat in poly]
        di.polygon(pts2, fill=LAND, outline=LAND_D)
    pts = []
    for n, lon, lat, dx, dy in INSET_PINS:
        px, py = _lonlat_to_xy(lon, lat, 0, 0, inset_w, mh, -11, 38, 61, 30)
        pts.append((px + dx, py + dy, n))
    worst_inset = _check_dist(pts, 9.0, "inset")
    for px, py, n in pts:
        _draw_pin(di, px, py, n)
    img.paste(inset, (x_inset, my))
    d.rectangle([x_inset, my, x_inset + inset_w - 1, my + mh - 1], outline=GREY_L)
    # DATE CHECK body.
    fnt_dc = font(F_SANS, 9)
    lines = wrap(d, DATECHECK, fnt_dc, dc_w - 4, 12)
    cy = my
    for ln in lines:
        d.text((x_dc + 2, cy), ln, font=fnt_dc, fill=INK)
        cy += 11
    assert cy <= y + MAP_H, "DATE CHECK overflows by %d px" % (cy - (y + MAP_H))
    return y + MAP_H, worst_main, worst_inset, len(lines)


def draw_footer(d, y):
    fnt = font(F_SANS, 8)
    d.text((MARGIN, y + 1), FOOTER, font=fnt, fill=GREY)
    return y + FOOT_H

# ---------------------------------------------------------------- assemble
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0
    draw_top(d, y)
    y += TOP_H
    y = draw_masthead(d, y)
    assert y <= TOP_H + MAST_H, "masthead overflows: y=%d" % y
    y = TOP_H + MAST_H
    y = draw_leads(d, y)
    assert y == TOP_H + MAST_H + LEAD_H, "leads height drift: y=%d" % y
    y += GAP
    y = draw_stats(d, y)
    y += GAP
    y = draw_brief_header(d, y)
    y = draw_briefs(d, y)
    assert y == TOP_H + MAST_H + LEAD_H + GAP + STAT_H + GAP + BHEAD_H + 5 * GRID_CARD + 4 * GRID_GAP, "grid drift: y=%d" % y
    y += GAP
    y = draw_also(d, y)
    y += GAP
    y, worst_main, worst_inset, dc_lines = draw_map_row(img, d, y)
    y = draw_footer(d, y)
    assert y <= H, "page overflows: y=%d" % y
    img.save(OUT, optimize=True)
    report = {
        "stories": 3 + len(BRIEFS) + len(ONELINERS),
        "regions": 9,
        "pictured": 3 + len(BRIEFS),
        "size": [W, H],
        "content_end_y": y,
        "min_pin_distance_main": round(worst_main, 1),
        "min_pin_distance_inset": round(worst_inset, 1),
        "datecheck_lines": dc_lines,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    render()
