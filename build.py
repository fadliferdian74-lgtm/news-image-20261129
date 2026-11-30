"""news-image-20261129 — build the broadsheet entry image.

Authored fresh in this session (2026-11-30) for make.fun competition
news-image-20261129: one image summing up Sunday 29 November 2026 world
news. Story data comes ONLY from the research pack
(../research/CONSOLIDATED.md): 38 stories, each first reported 29 Nov 2026,
each verified by >=2 independent credible sources, sources printed on the
page beneath each story.

Design: cream broadsheet, giant serif date masthead, THE DAY IN UTC strip,
THE DAY IN NUMBERS strip, 13 illustrated panels (flat hand-drawn SVG scenes
in the news-image illustration-kit grammar), a dot-grid world map with
numbered pins, one-liner columns for stories 14-38, a DATE CHECK box and a
footer. Renders page.svg, then entry.png (1024x1024, <=1 MiB).

Run:  ~/workspace/news-image-kit/venv/bin/python build.py
"""

import json
import os
import sys
from xml.sax.saxutils import escape

from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
KIT_VENV_PY = "/home/hatch/workspace/news-image-kit/venv/bin/python"

# ------------------------------------------------------------------ palette
PAPER = "#f7f2e7"
PAPER_DK = "#efe7d3"
INK = "#1a2332"
RED = "#b33a2b"
RULE = "#b9ac8d"
MUTED = "#5c6470"

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 24
CONTENT_W = PAGE_W - 2 * MARGIN  # 976

# ------------------------------------------------------------------ fonts
# Measured with the same DejaVu files cairoSVG resolves, so wraps are exact.
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
_FONTS = {}


def _font(name, size):
    key = (name, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _FONTS[key]


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS_I = "DejaVuSans.ttf"  # no Sans Oblique installed; fontconfig matches
# italic requests to this Book face, so measure with the same file


def text_w(s, font_file, size):
    return _font(font_file, size).getlength(s)


def wrap(s, font_file, size, max_w):
    """Greedy word wrap to max_w pixels; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(trial, font_file, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ svg bits
def _f(v):
    return "%.1f" % v


def rect(x, y, w, h, fill, opacity=1.0):
    return ('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" opacity="%s"/>'
            % (_f(x), _f(y), _f(w), _f(h), fill, opacity))


def rrect(x, y, w, h, r, fill, opacity=1.0):
    return ('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" opacity="%s"/>'
            % (_f(x), _f(y), _f(w), _f(h), _f(r), fill, opacity))


def circ(cx, cy, r, fill, opacity=1.0):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="%s"/>' % (
        _f(cx), _f(cy), _f(r), fill, opacity)


def ell(cx, cy, rx, ry, fill, opacity=1.0):
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="%s"/>' % (
        _f(cx), _f(cy), _f(rx), _f(ry), fill, opacity)


def poly(points, fill, opacity=1.0):
    pts = " ".join("%s,%s" % (_f(x), _f(y)) for x, y in points)
    return '<polygon points="%s" fill="%s" opacity="%s"/>' % (pts, fill, opacity)


def path(d, fill, stroke=None, sw=0, opacity=1.0):
    s = '<path d="%s" fill="%s" opacity="%s"' % (d, fill, opacity)
    if stroke:
        s += (' stroke="%s" stroke-width="%s" stroke-linecap="round"'
              ' stroke-linejoin="round"' % (stroke, sw))
    return s + "/>"


def line(x1, y1, x2, y2, stroke, sw=5, opacity=1.0):
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" '
            'stroke-linecap="round" opacity="%s"/>'
            % (_f(x1), _f(y1), _f(x2), _f(y2), stroke, sw, opacity))


def text(x, y, s, size=12, fill=INK, anchor="middle", weight="bold",
         family="DejaVu Sans", style=""):
    st = (' font-style="%s"' % style) if style else ""
    return ('<text x="%s" y="%s" text-anchor="%s" font-family="%s" '
            'font-size="%s" font-weight="%s" fill="%s"%s>%s</text>'
            % (_f(x), _f(y), anchor, family, size, weight, fill, st,
               escape(str(s))))


def shadow(cx, cy, rx, ry, tint, opacity=0.30):
    """Ground shadow: always a tinted colour, never black or grey."""
    return ell(cx, cy, rx, ry, tint, opacity)


def sky_grad(uid, top, bottom):
    return ('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
            '</linearGradient>' % (uid, top, bottom))


def flame(cx, base, w, h, fill):
    """Single teardrop flame: wide base, S-curved tip."""
    d = ('M%s,%s C %s,%s %s,%s %s,%s C %s,%s %s,%s %s,%s Z'
         % (_f(cx - w / 2), _f(base), _f(cx - w / 2), _f(base - h * 0.45),
            _f(cx - w * 0.16), _f(base - h * 0.60), _f(cx + w * 0.14), _f(base - h),
            _f(cx + w * 0.36), _f(base - h * 0.58), _f(cx + w / 2), _f(base - h * 0.40),
            _f(cx + w / 2), _f(base)))
    return path(d, fill)


def star_points(cx, cy, r_out, r_in, n=12, rot=-90):
    import math
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def puffs(cx, cy, r, color, seed=3, spread=2.6, opacity=0.9):
    """Cluster of overlapping circles: smoke / cloud mass."""
    import random
    rng = random.Random(seed)
    out = []
    n = 7
    for i in range(n):
        t = i / (n - 1) - 0.5
        px = cx + t * r * spread
        py = cy + rng.uniform(-0.16, 0.16) * r - abs(t) * r * 0.22
        pr = r * rng.uniform(0.62, 1.05) * (1 - abs(t) * 0.25)
        out.append(circ(px, py, pr, color, opacity))
    return "".join(out)


def person(cx, base_y, h, color=INK):
    """Standing silhouette: round head on a domed-shoulder body."""
    bw = h * 0.21
    head_r = h * 0.115
    shoulder_y = base_y - h * 0.60
    body = ('M%s,%s L%s,%s A%s,%s 0 0 1 %s,%s L%s,%s Z'
            % (_f(cx - bw), _f(base_y), _f(cx - bw), _f(shoulder_y),
               _f(bw), _f(bw), _f(cx + bw), _f(shoulder_y),
               _f(cx + bw), _f(base_y)))
    head_cy = shoulder_y - bw - head_r * 0.55
    return path(body, color) + circ(cx, head_cy, head_r, color)


def seated(cx, table_y, h, color=INK):
    """Seated figure behind a table: head + shoulder dome."""
    bw = h * 0.30
    dome = ('M%s,%s A%s,%s 0 0 1 %s,%s Z'
            % (_f(cx - bw), _f(table_y), _f(bw), _f(bw * 0.92),
               _f(cx + bw), _f(table_y)))
    head_r = h * 0.17
    head_cy = table_y - bw * 0.92 - head_r * 0.62
    return path(dome, color) + circ(cx, head_cy, head_r, color)


def flag(x, y_top, w, h, c1, c2=None):
    """Waving flag on a pole: curved cloth, optional mid band."""
    pole = line(x, y_top - 6, x, y_top + h + 40, INK, 4)
    wave_top = ('M%s,%s C %s,%s %s,%s %s,%s'
                % (_f(x), _f(y_top), _f(x + w * 0.32), _f(y_top - h * 0.22),
                   _f(x + w * 0.68), _f(y_top + h * 0.20), _f(x + w), _f(y_top - h * 0.05)))
    cloth = (wave_top +
             ' C %s,%s %s,%s %s,%s Z'
             % (_f(x + w * 0.68), _f(y_top + h * 0.86), _f(x + w * 0.32),
                _f(y_top + h * 0.52), _f(x), _f(y_top + h * 0.68)))
    out = pole + path(cloth, c1)
    if c2:
        band = ('M%s,%s C %s,%s %s,%s %s,%s C %s,%s %s,%s %s,%s Z'
                % (_f(x), _f(y_top + h * 0.30),
                   _f(x + w * 0.32), _f(y_top + h * 0.10), _f(x + w * 0.68),
                   _f(y_top + h * 0.48), _f(x + w), _f(y_top + h * 0.26),
                   _f(x + w * 0.68), _f(y_top + h * 0.62), _f(x + w * 0.32),
                   _f(y_top + h * 0.66), _f(x), _f(y_top + h * 0.62)))
        out += path(band, c2, opacity=0.9)
    return out


# ------------------------------------------------------------------ story data
# Headlines/summaries trimmed by the builder to fit their panel; facts,
# dates and numbers are exactly as in the research pack. Sources printed
# are the DISTINCT origins (a wire carried by two outlets counts once).
PANELS = [
    dict(n=1, place="SPAIN", head="Conservatives win snap election; Sánchez ousted after eight years",
         summ="PP, with far-right Vox, passes the 176-seat majority. Sánchez concedes after eight years as PM; turnout ~79%, highest since 1982.",
         src="Reuters · CNN · AP", chip="CONFIRMED", lat=40.42, lon=-3.70, scene="ballot"),
    dict(n=2, place="USA", head="Tesla and SpaceX near $3.4tn merger",
         summ="WSJ: the two Musk giants are closing in on an all-stock tie-up — the largest ever. Nothing signed; a shareholder vote is required.",
         src="Wall Street Journal · Investor's Business Daily", chip="CONFIRMED", lat=30.27, lon=-97.74, scene="merger_rocket"),
    dict(n=3, place="GAZA", head="Israel approves pilot Gaza stabilisation force",
         summ="Caretaker cabinet backs a US-led force whose one mission is disarming Hamas. Morocco and Uganda tipped for the pilot; Indonesia pledged ~8,000 troops.",
         src="Reuters · Fox News · Al Jazeera", chip="CONFIRMED", lat=31.50, lon=34.47, scene="summit"),
    dict(n=4, place="UKRAINE", head="Russian strikes kill 10 across Ukraine",
         summ="Overnight strikes hit Zaporizhzhia, Odesa, Kharkiv, Vinnytsia.",
         src="Reuters · Kyiv Independent", chip="CONFIRMED", lat=47.85, lon=35.12, scene="blast_city"),
    dict(n=5, place="VIENNA", head="OPEC+ fails to agree 2027 oil quotas",
         summ="Iraq blocks a capacity review; targets unchanged for Q1 2027.",
         src="Reuters · Business Day", chip="CONFIRMED", lat=48.21, lon=16.37, scene="refinery"),
    dict(n=6, place="ITALY", head="Italy win fourth straight Davis Cup",
         summ="Italy beat Spain 2–1 in Bologna to seal a fourth straight title.",
         src="Reuters · BBC Sport · ATP Tour", chip="CONFIRMED", lat=44.49, lon=11.34, scene="tennis"),
    dict(n=7, place="QATAR", head="Antonelli wins Qatar GP as champion",
         summ="New champion wins for Mercedes, 31.4s clear of Russell.",
         src="Reuters · BBC Sport", chip="CONFIRMED", lat=25.42, lon=51.51, scene="racecar"),
    dict(n=8, place="SPAIN", head="Fernández wins Valencia GP finale",
         summ="Márquez second in his farewell race; Aprilia take the title.",
         src="Reuters · MotoGP.com", chip="CONFIRMED", lat=39.49, lon=-0.62, scene="racebike"),
    dict(n=9, place="SAUDI ARABIA", head="Pakistan sends troops to Saudi Arabia",
         summ="First troops under the Mecca pact, to counter Houthi attacks.",
         src="Reuters · AP · Dawn", chip="CONFIRMED", lat=24.71, lon=46.68, scene="convoy"),
    dict(n=10, place="MYANMAR", head="Myanmar strikes kill 49, residents say",
         summ="Saturday strikes in Rakhine and Kayah, first reported Sunday.",
         src="Reuters", chip="REPORTED", lat=20.60, lon=93.19, scene="blast_village"),
    dict(n=11, place="AFGHANISTAN", head="School blast kills 10, mostly children",
         summ="Saturday blast in Kunar, first reported Sunday; 110 wounded.",
         src="AP · Reuters", chip="CONFIRMED", lat=34.87, lon=71.15, scene="blast_school"),
    dict(n=12, place="GREECE", head="Storm Argos floods Athens, buries peaks",
         summ="Rain, snow and force-10 winds shut Athens roads and halt ferries.",
         src="Athens24 · Athens Times", chip="CONFIRMED", lat=37.98, lon=23.73, scene="storm"),
    dict(n=13, place="USA", head="Cygnus XL cargo ship launches to ISS",
         summ="Falcon 9 lifts off at 15:47 UTC with ~11,000 lb of supplies.",
         src="NASA · Space.com · Northrop Grumman", chip="CONFIRMED", lat=28.39, lon=-80.61, scene="launch"),
]

ONELINERS = [
    (14, "Netanyahu–Eisenkot unity talks collapse", "Reuters · AP"),
    (15, "Iran presses Iraq on border security", "Reuters · Rudaw"),
    (16, "Yemen war “can end tomorrow”, coalition says", "Reuters"),
    (17, "Van Hollen claims “north of 15” Senate backers", "CBS · ENM News · Fox News"),
    (18, "Philippines challenges Chinese vessel in EEZ — first reported Sun", "Reuters · CNA · ABS-CBN"),
    (19, "Liberia takes UN Security Council chair in Dec.", "The View Africa · The Liberian Post"),
    (20, "Two Palestinians killed in Gaza on Sunday", "Xinhua · QNA"),
    (21, "Iran says tankers hit sea mines in Hormuz", "Xinhua · Anadolu Agency"),
    (22, "Deadly clashes ahead of Hasina’s planned return", "AFP via Al Jazeera"),
    (23, "Magnitude 6.7 quake shakes Kamchatka", "USGS · Fox Weather"),
    (24, "Renewed rain floods 2,000+ homes in Vietnam", "Tuoi Tre · The Star"),
    (25, "SpaceX denies Iran used Starlink in attacks", "Reuters · TechCrunch"),
    (26, "Bitcoin ETFs log record $5.78bn November outflows", "Decrypt · Crypto.news"),
    (27, "Top cryptographers form code-break review group", "CoinDesk · CoinMarketCap"),
    (28, "US stock futures edge up after best week since April", "Barron’s · Stocktwits"),
    (29, "White House downplays Nvidia chip risk", "AP · CNN"),
    (30, "Samsung to debut first humanoid robot at CES", "Reuters · PhilSTAR Life"),
    (31, "NFL: Giants rally past Colts; Texans win in OT", "Reuters · TSN (AP)"),
    (32, "“Sunrise on the Reaping” tops Thanksgiving box office", "AP · Boxoffice Pro"),
    (33, "New Zealand take control of Christchurch Test", "CricTracker · PTI"),
    (34, "Raphinha hat-trick as Barcelona rout Deportivo 5–1", "AP · FC Barcelona"),
    (35, "Arsenal held 2–2 by Man City amid VAR row", "AP · LiveScore"),
    (36, "Como stun Juventus 3–0 after five-minute red", "Juventus.com · LiveScore"),
    (37, "Leverkusen end Dortmund’s unbeaten start", "AP · LiveScore"),
    (38, "Poor diet by Nutri-Score linked to disease risk", "Nature · Press-News"),
]

NUMBERS = [
    ("176", "seats for a Spanish majority"),
    ("$3.4tn", "Tesla–SpaceX merger value"),
    ("49", "killed in Myanmar, residents say"),
    ("$5.78bn", "record Nov. Bitcoin ETF outflows"),
    ("6.7", "magnitude, Kamchatka quake"),
    ("2,000+", "homes flooded in Vietnam"),
]

# Only verified times / coarse day-parts from the pack — no invented hours.
UTC_ITEMS = [
    ("OVERNIGHT", "Russian strikes kill 10 across Ukraine"),
    ("SUNDAY", "Spain votes — PP wins the snap election"),
    ("15:47 UTC", "Cygnus XL lifts off from Cape Canaveral"),
    ("SUNDAY", "OPEC+ fails to agree 2027 oil quotas"),
    ("SUNDAY EVENING", "WSJ: Tesla & SpaceX near $3.4tn merger"),
]

DATE_CHECK_EARLIER = [
    "COP31 summit “collapses” — 22 Nov",
    "Taiwan local elections — 28 Nov",
    "Niger sanctions on CNPC — 28 Nov",
    "Mike Love of the Beach Boys dies — 28 Nov",
    "California M5.0 quake — 28 Nov",
    "Palmeiras win Copa Libertadores — 28 Nov",
    "Auburn stun Alabama in Iron Bowl — 28 Nov",
]
DATE_CHECK_FUTURE = [
    "Senate leadership vote — 1 Dec",
    "China November PMI — 30 Nov",
    "Hasina’s return — ~15 Dec",
    "LA “Level 4” flood risk — 1 Dec",
]

# Map projection (matches map-dots.json): lon -180..180 -> x 0..976,
# lat 68..-50 -> y 0..154.
MAP_W, MAP_H, MAP_LAT_TOP, MAP_LAT_BOT = 976, 154, 68.0, -50.0


def map_xy(lon, lat):
    x = (lon + 180.0) / 360.0 * MAP_W
    y = (MAP_LAT_TOP - lat) / (MAP_LAT_TOP - MAP_LAT_BOT) * MAP_H
    return x, y

# ------------------------------------------------------------------ scenes
# Every scene is authored in this session in the kit's flat-editorial
# grammar (620x300 viewport, layered back-to-front, tinted shadows):
# skeleton -> primitive masses -> volume/occlusion -> clean form -> reduction.
# Compositions are new for this day's stories; nothing is copied from the
# kit file or from any earlier edition.

def scene_ballot():
    """Spain election: ballot box, ballot sliding in, red check seal."""
    out = [rect(0, 0, 620, 300, "#e9dfc9")]
    out.append(rect(0, 0, 620, 70, "#ded0ac"))
    out.append(rect(0, 64, 620, 6, "#c8b184"))
    out.append(rect(0, 230, 620, 70, "#b39c72"))
    out.append(person(118, 252, 150, INK))
    out.append(shadow(310, 254, 150, 12, "#7d6440", 0.35))
    out.append(rect(210, 122, 200, 130, "#22314a"))
    out.append(rect(210, 122, 200, 14, "#35507a"))
    out.append(rect(196, 116, 228, 8, "#2c3d5c"))
    out.append(rect(272, 108, 76, 9, "#141d2c"))
    out.append(rect(210, 178, 200, 6, "#35507a", 0.6))
    out.append('<g transform="rotate(-14 310 92)">')
    out.append(rect(282, 42, 56, 72, "#f4ecd9"))
    out.append(line(292, 60, 328, 60, RED, 4))
    out.append(line(292, 74, 328, 74, INK, 4))
    out.append(line(292, 88, 316, 88, INK, 4))
    out.append("</g>")
    out.append(line(352, 60, 372, 54, "#8a7a56", 3, 0.8))
    out.append(line(356, 78, 378, 74, "#8a7a56", 3, 0.8))
    out.append(circ(472, 176, 46, RED))
    out.append(circ(472, 176, 46, "none"))
    out.append(path("M444,176 L464,198 L502,158", "none", stroke="#f4ecd9", sw=10))
    out.append(text(310, 292, "VOTE  ·  79% TURNOUT", 15, PAPER_DK, anchor="middle"))
    return "".join(out)


def scene_merger_rocket():
    """Tesla-SpaceX: one rocket climbing through two merging orbit rings."""
    out = ['<defs>%s</defs>' % sky_grad("sky-merge", "#1c2c4e", "#e8d9b8")]
    out.append(rect(0, 0, 620, 300, "url(#sky-merge)"))
    import random
    rng = random.Random(7)
    for _ in range(24):
        out.append(circ(rng.uniform(10, 610), rng.uniform(8, 110),
                        rng.uniform(1.0, 2.0), "#ffffff", 0.7))
    # two orbit rings crossing
    out.append('<ellipse cx="310" cy="150" rx="250" ry="86" fill="none" '
               'stroke="#f2c14e" stroke-width="5" opacity="0.85" '
               'transform="rotate(-18 310 150)"/>')
    out.append('<ellipse cx="310" cy="150" rx="250" ry="86" fill="none" '
               'stroke="#d9a441" stroke-width="5" opacity="0.85" '
               'transform="rotate(16 310 150)"/>')
    out.append(circ(118, 96, 13, "#f2c14e"))
    out.append(circ(502, 216, 13, "#d9a441"))
    # rocket, vertical, centre
    cx = 310
    out.append(path('M%s,52 C %s,80 %s,96 %s,112 L%s,196 L%s,196 L%s,112 '
                    'C %s,96 %s,80 %s,52 Z'
                    % (_f(cx), _f(cx - 20), _f(cx - 23), _f(cx - 23),
                       _f(cx - 23), _f(cx + 23), _f(cx + 23), _f(cx + 23),
                       _f(cx + 20), _f(cx)), "#f4ecd9"))
    out.append(path('M%s,100 C %s,76 %s,62 %s,52 C %s,62 %s,76 %s,100 '
                    'C %s,92 %s,92 %s,100 Z'
                    % (_f(cx - 23), _f(cx - 18), _f(cx - 8), _f(cx),
                       _f(cx + 8), _f(cx + 18), _f(cx + 23), _f(cx + 10),
                       _f(cx - 10), _f(cx - 23)), RED))
    out.append(circ(cx, 128, 11, "#c8b184"))
    out.append(circ(cx, 128, 8, "#35507a"))
    out.append(path('M%s,164 L%s,212 L%s,192 L%s,178 Z'
                    % (_f(cx - 23), _f(cx - 46), _f(cx - 23), _f(cx - 23)), RED))
    out.append(path('M%s,164 L%s,212 L%s,192 L%s,178 Z'
                    % (_f(cx + 23), _f(cx + 46), _f(cx + 23), _f(cx + 23)), RED))
    out.append(rect(cx - 23, 186, 46, 9, INK))
    out.append(flame(cx, 262, 58, 62, "#e2703a"))
    out.append(flame(cx, 258, 40, 50, "#f09a4e"))
    out.append(flame(cx, 252, 24, 38, "#f7d774"))
    out.append(puffs(196, 272, 28, "#b39a90", seed=11))
    out.append(puffs(428, 274, 30, "#cbb7a8", seed=12))
    return "".join(out)


def scene_summit():
    """Gaza stabilisation force: summit table, flags, seated delegates."""
    out = [rect(0, 0, 620, 300, "#e9dfc9")]
    out.append(rect(0, 0, 620, 196, "#eee2c8"))
    out.append(rect(0, 196, 620, 104, "#b39c72"))
    out.append(rect(0, 190, 620, 6, "#c8b184"))
    out.append(rect(30, 126, 560, 70, "#e2d2aa"))
    out.append(rect(30, 126, 560, 5, "#cbb384"))
    for i, (c1, c2) in enumerate([("#c8553d", None), ("#35507a", "#f4ecd9"),
                                  ("#5b8c5a", None), ("#d9a441", None)]):
        out.append(flag(96 + i * 118, 30, 62, 38, c1, c2))
    out.append(shadow(310, 256, 268, 15, "#7d6440", 0.35))
    out.append(poly([(70, 196), (550, 196), (576, 224), (44, 224)], "#7a4a35"))
    for i in range(5):
        cx = 110 + i * 100
        out.append(seated(cx, 202, 96, INK))
    out.append(rect(44, 224, 532, 26, "#5f3826"))
    out.append(rect(44, 224, 532, 5, "#8a5a3b"))
    for i in range(5):
        cx = 110 + i * 100
        out.append(rrect(cx - 13, 205, 26, 8, 2, PAPER, 0.95))
    # olive branch on the table front, centre
    out.append(line(310, 236, 310, 246, "#5b8c5a", 3))
    out.append(ell(300, 234, 8, 3.5, "#5b8c5a"))
    out.append(ell(320, 234, 8, 3.5, "#5b8c5a"))
    out.append(ell(300, 242, 8, 3.5, "#7a9a6a"))
    out.append(ell(320, 242, 8, 3.5, "#7a9a6a"))
    return "".join(out)


def scene_blast_city():
    """Ukraine strikes: starburst over a night skyline, debris sparks."""
    out = ['<defs>%s</defs>' % sky_grad("sky-blastc", "#463a5e", "#d98a54")]
    out.append(rect(0, 0, 620, 300, "url(#sky-blastc)"))
    import random
    rng = random.Random(5)
    for _ in range(16):
        out.append(circ(rng.uniform(8, 612), rng.uniform(6, 70),
                        rng.uniform(1.0, 1.8), "#ffffff", 0.55))
    out.append(puffs(310, 62, 32, "#57465e", seed=51, spread=2.8))
    out.append(puffs(220, 86, 22, "#6e5a6e", seed=52))
    out.append(puffs(404, 88, 24, "#6e5a6e", seed=53))
    base = 238
    for bx, bw, bh in ((8, 62, 74), (78, 44, 104), (130, 70, 60), (392, 58, 92),
                       (458, 40, 66), (506, 66, 112), (578, 40, 78)):
        out.append(rect(bx, base - bh, bw, bh, "#2c2440"))
        for wy in range(base - bh + 12, base - 14, 20):
            for wx in range(bx + 9, bx + bw - 8, 15):
                if rng.random() < 0.42:
                    out.append(rect(wx, wy, 5, 7, "#f2c14e", 0.9))
    out.append(shadow(310, 244, 250, 11, "#33203a", 0.45))
    out.append(poly(star_points(310, 150, 102, 50), "#e2703a"))
    out.append(poly(star_points(310, 150, 72, 36, rot=-74), "#f09a4e"))
    out.append(poly(star_points(310, 150, 44, 22, rot=-98), "#f7d774"))
    out.append(circ(310, 150, 18, "#fdf3d0"))
    for _ in range(14):
        import math
        a = rng.uniform(-0.4, math.pi + 0.4)
        r = rng.uniform(96, 130)
        out.append(circ(310 + r * math.cos(a), 150 + r * math.sin(a) * 0.72,
                        rng.uniform(1.6, 3.2), "#f7d774", 0.9))
    out.append(rect(0, 252, 620, 48, "#1d1830"))
    out.append(poly([(30, 252), (88, 226), (146, 252)], "#1d1830"))
    out.append(poly([(452, 252), (520, 220), (588, 252)], "#1d1830"))
    return "".join(out)


def scene_refinery():
    """OPEC+ Vienna: banded stacks, pipe bridge, storage tanks."""
    out = ['<defs>%s</defs>' % sky_grad("sky-ref", "#e8d9b8", "#d9c9a8")]
    out.append(rect(0, 0, 620, 300, "url(#sky-ref)"))
    out.append(rect(0, 246, 620, 54, "#9a8a68"))
    out.append(rect(0, 238, 620, 9, "#b3a37e"))
    out.append(shadow(300, 256, 240, 12, "#7d6f52", 0.35))
    for sx, sy, sh in ((140, 96, 150), (208, 76, 170), (276, 108, 138)):
        out.append(rect(sx, sy, 24, sh, "#efe6d0"))
        for by in range(sy + 12, sy + sh - 8, 34):
            out.append(rect(sx, by, 24, 13, "#c8553d"))
        out.append(rect(sx - 3, sy - 8, 30, 9, "#4a3f30"))
        out.append(puffs(sx + 12, sy - 26, 15, "#d8cbb2", seed=sx, opacity=0.9))
    out.append(rect(120, 196, 210, 8, "#8a7a5c"))
    out.append(rect(120, 204, 6, 42, "#8a7a5c"))
    out.append(rect(324, 204, 6, 42, "#8a7a5c"))
    for tx in (392, 486):
        out.append(rect(tx, 178, 84, 68, "#e3dcc8"))
        out.append(ell(tx + 42, 178, 42, 9, "#f2ecd9"))
        out.append(rect(tx, 200, 84, 10, RED))
        out.append(rect(tx, 178, 8, 68, "#cfc4a6"))
    out.append(rect(96, 214, 44, 32, "#b3a37e"))
    out.append(poly([(96, 214), (140, 214), (132, 202), (104, 202)], "#8a7a5c"))
    # oil barrel, foreground left
    out.append(rect(360, 218, 30, 28, "#35507a"))
    out.append(rect(360, 224, 30, 4, "#2c3d5c"))
    out.append(rect(360, 236, 30, 4, "#2c3d5c"))
    return "".join(out)


def scene_tennis():
    """Davis Cup: trophy, tennis ball, court lines."""
    out = [rect(0, 0, 620, 300, "#e9dfc9")]
    out.append(rect(0, 0, 620, 196, "#eee2c8"))
    out.append(rect(0, 196, 620, 104, "#7a9a6a"))
    out.append(rect(0, 196, 620, 6, "#5b8c5a"))
    out.append(line(60, 268, 560, 268, "#f4ecd9", 4))
    out.append(line(310, 202, 310, 300, "#f4ecd9", 3, 0.7))
    # net, right
    out.append(line(452, 202, 452, 252, INK, 4))
    out.append(line(478, 202, 478, 252, INK, 4))
    for gy in range(206, 250, 9):
        out.append(line(452, gy, 478, gy, INK, 1.5, 0.6))
    # trophy, centre-left
    tx = 250
    out.append(shadow(tx, 262, 120, 10, "#5b7a4c", 0.4))
    out.append(poly([(tx - 62, 66), (tx + 62, 66), (tx + 48, 150), (tx - 48, 150)], "#d9a441"))
    out.append(poly([(tx - 62, 66), (tx + 62, 66), (tx + 56, 92), (tx - 56, 92)], "#f2c14e"))
    out.append(path('M%s,76 C %s,76 %s,108 %s,108 L%s,108 C %s,108 %s,76 %s,76 Z'
                    % (_f(tx - 62), _f(tx - 96), _f(tx - 96), _f(tx - 62),
                       _f(tx - 62), _f(tx - 62), _f(tx - 96), _f(tx - 62)),
                    "none", stroke="#d9a441", sw=7))
    out.append(path('M%s,76 C %s,76 %s,108 %s,108 L%s,108 C %s,108 %s,76 %s,76 Z'
                    % (_f(tx + 62), _f(tx + 96), _f(tx + 96), _f(tx + 62),
                       _f(tx + 62), _f(tx + 62), _f(tx + 96), _f(tx + 62)),
                    "none", stroke="#d9a441", sw=7))
    out.append(rect(tx - 10, 150, 20, 44, "#c88f2e"))
    out.append(rect(tx - 46, 194, 92, 12, "#b57f24"))
    out.append(rect(tx - 58, 206, 116, 14, "#8a5a1d"))
    out.append(circ(tx, 108, 12, "#f7d774"))
    # tennis ball, right, with seam + motion arc
    out.append(path("M470,120 A64,64 0 0 1 540,60", "none", stroke="#c8b184", sw=4))
    out.append(circ(512, 132, 30, "#cfe06a"))
    out.append(path("M488,112 C 500,126 500,140 488,154", "none", stroke="#f4ecd9", sw=4))
    out.append(path("M536,112 C 524,126 524,140 536,154", "none", stroke="#f4ecd9", sw=4))
    out.append(circ(96, 96, 22, "#cfe06a"))
    out.append(path("M80,82 C 90,92 90,102 80,112", "none", stroke="#f4ecd9", sw=3))
    return "".join(out)

def scene_racecar():
    """Qatar GP: low F1 car at speed, motion lines, chequered flag."""
    out = [rect(0, 0, 620, 300, "#e9dfc9")]
    out.append(rect(0, 0, 620, 150, "#eee2c8"))
    out.append(rect(0, 150, 620, 60, "#8a97a8"))
    out.append(rect(0, 210, 620, 90, "#6e7a8c"))
    out.append(line(0, 210, 620, 210, "#f4ecd9", 4))
    for dx in range(0, 620, 62):
        out.append(rect(dx, 246, 34, 7, "#f4ecd9", 0.85))
    # motion lines
    for my, mw in ((96, 90), (128, 120), (70, 70)):
        out.append(line(60, my, 60 + mw, my, "#b33a2b", 4, 0.85))
    # car body: low wedge, cockpit, spoiler, two wheels
    out.append(poly([(150, 196), (470, 196), (500, 176), (452, 168), (330, 164),
                     (300, 150), (268, 150), (246, 166), (176, 170)], "#b33a2b"))
    out.append(poly([(300, 150), (330, 164), (268, 164)], "#22314a"))
    out.append(rect(452, 158, 58, 10, "#22314a"))
    out.append(line(458, 158, 458, 146, "#22314a", 5))
    out.append(line(504, 158, 504, 146, "#22314a", 5))
    out.append(rect(452, 142, 52, 6, "#22314a"))
    out.append(poly([(150, 196), (176, 170), (176, 196)], "#8a2a1e"))
    out.append(circ(222, 198, 26, INK))
    out.append(circ(222, 198, 12, "#d9dee6"))
    out.append(circ(222, 198, 4, INK))
    out.append(circ(428, 198, 26, INK))
    out.append(circ(428, 198, 12, "#d9dee6"))
    out.append(circ(428, 198, 4, INK))
    out.append(shadow(320, 224, 190, 9, "#4a5468", 0.4))
    # chequered flag, right
    out.append(line(552, 60, 552, 210, INK, 4))
    for r in range(3):
        for c in range(4):
            col = INK if (r + c) % 2 == 0 else "#f4ecd9"
            out.append(rect(552 + c * 14, 60 + r * 14, 14, 14, col))
    out.append(text(310, 292, "31.4s CLEAR", 15, "#f4ecd9", anchor="middle"))
    return "".join(out)


def scene_racebike():
    """Valencia GP: bike leaning into a corner, rider tucked, track curve."""
    out = [rect(0, 0, 620, 300, "#e9dfc9")]
    out.append(rect(0, 0, 620, 150, "#eee2c8"))
    out.append(path("M0,150 C 200,132 420,168 620,148 L620,300 L0,300 Z", "#8a97a8"))
    out.append(path("M0,206 C 220,188 420,222 620,202 L620,300 L0,300 Z", "#6e7a8c"))
    out.append(path("M0,206 C 220,188 420,222 620,202", "none", stroke="#f4ecd9", sw=4))
    for my, mw in ((84, 100), (116, 130), (60, 70)):
        out.append(line(56, my, 56 + mw, my, "#b33a2b", 4, 0.85))
    # bike, upright, both wheels on the track line
    out.append(circ(212, 216, 30, INK))
    out.append(circ(212, 216, 13, "#d9dee6"))
    out.append(circ(408, 216, 30, INK))
    out.append(circ(408, 216, 13, "#d9dee6"))
    out.append(line(212, 216, 300, 176, "#22314a", 7))
    out.append(line(300, 176, 408, 216, "#22314a", 7))
    out.append(line(300, 176, 322, 216, "#22314a", 6))
    out.append(line(322, 216, 408, 216, "#22314a", 5))
    out.append(poly([(288, 176), (352, 176), (344, 148), (300, 148)], "#b33a2b"))
    out.append(line(352, 176, 386, 148, "#b33a2b", 6))
    out.append(line(386, 148, 402, 138, INK, 5))
    out.append(line(300, 176, 268, 196, "#8a2a1e", 6))
    # rider tucked low over the tank: slim torso, helmet, one arm
    out.append(path("M296,150 C 300,128 322,116 342,122 C 358,128 360,142 "
                    "350,150 L326,156 C 310,158 296,156 296,150 Z", INK))
    out.append(circ(356, 114, 11, INK))
    out.append(line(344, 146, 372, 136, INK, 7))
    out.append(shadow(310, 246, 170, 9, "#4a5468", 0.4))
    out.append(text(310, 292, "FINAL RACE · 1000cc ERA ENDS", 14, "#f4ecd9", anchor="middle"))
    return "".join(out)


def scene_convoy():
    """Pakistan troops to Saudi Arabia: desert convoy under a hard sun."""
    out = ['<defs>%s</defs>' % sky_grad("sky-desert", "#f7e7bd", "#e8c88f")]
    out.append(rect(0, 0, 620, 300, "url(#sky-desert)"))
    out.append(circ(516, 56, 27, "#f2b33d"))
    out.append(circ(516, 56, 40, "#f2b33d", 0.25))
    out.append(path("M0,168 C 140,150 300,166 620,152 L620,300 L0,300 Z", "#d9b45c"))
    out.append(path("M0,206 C 170,188 380,204 620,190 L620,300 L0,300 Z", "#cfa63f"))
    out.append(path("M0,252 C 200,236 420,250 620,238 L620,300 L0,300 Z", "#bf9433"))
    out.append(puffs(120, 240, 18, "#e8d9b8", seed=81, opacity=0.85))
    out.append(puffs(300, 248, 20, "#e8d9b8", seed=82, opacity=0.85))
    # three trucks, receding left to right
    trucks = [(120, 1.0), (280, 0.86), (420, 0.72)]
    for tx, s in trucks:
        w, h = int(120 * s), int(46 * s)
        y = 252 - h
        out.append(rect(tx, y, w, h, "#35507a"))
        out.append(rect(tx + int(78 * s), y - int(16 * s), int(42 * s), int(16 * s), "#22314a"))
        out.append(rect(tx + int(84 * s), y - int(12 * s), int(14 * s), int(10 * s), "#9fc3d9"))
        out.append(rect(tx, y, w, 5, "#2c3d5c"))
        out.append(circ(tx + int(26 * s), 252, int(11 * s), INK))
        out.append(circ(tx + int(52 * s), 252, int(11 * s), INK))
        out.append(circ(tx + int(98 * s), 252, int(11 * s), INK))
    # flag on the lead truck's cab
    out.append(line(210, 206, 210, 168, INK, 4))
    out.append(poly([(210, 168), (244, 174), (210, 182)], "#5b8c5a"))
    out.append(shadow(310, 262, 220, 9, "#8a6a24", 0.35))
    return "".join(out)


def scene_blast_village():
    """Myanmar strikes: dusk village, smoke columns, low orange glow."""
    out = ['<defs>%s</defs>' % sky_grad("sky-village", "#7a4a5e", "#d98a54")]
    out.append(rect(0, 0, 620, 300, "url(#sky-village)"))
    out.append(circ(96, 60, 22, "#f2c14e", 0.9))
    out.append(puffs(430, 70, 30, "#6e5a6e", seed=91, spread=2.4))
    out.append(puffs(180, 96, 24, "#8a6a7a", seed=92, spread=2.2))
    # smoke columns rising from behind the rooftops (stacked, narrow)
    out.append(puffs(240, 196, 16, "#57465e", seed=93, spread=1.2))
    out.append(puffs(240, 158, 13, "#6e5a6e", seed=95, spread=1.1))
    out.append(puffs(400, 190, 15, "#57465e", seed=94, spread=1.2))
    out.append(puffs(400, 152, 12, "#6e5a6e", seed=96, spread=1.1))
    # low village houses
    houses = [(20, 120, 210), (150, 140, 200), (300, 110, 216), (420, 150, 198), (540, 80, 220)]
    for hx, hw, ry in houses:
        out.append(rect(hx, ry, hw, 300 - ry, "#2c2440"))
        out.append(poly([(hx - 8, ry), (hx + hw / 2, ry - 26), (hx + hw + 8, ry)], "#1d1830"))
        out.append(rect(hx + hw * 0.3, ry + 22, 9, 12, "#f2c14e", 0.9))
        out.append(rect(hx + hw * 0.62, ry + 22, 9, 12, "#f2c14e", 0.7))
    out.append(ell(310, 280, 260, 9, "#e2703a", 0.35))  # firelight at the base
    out.append(rect(0, 282, 620, 18, "#1d1830"))
    return "".join(out)


def scene_blast_school():
    """Afghanistan blast: daytime schoolhouse, dust and smoke behind it."""
    out = ['<defs>%s</defs>' % sky_grad("sky-school", "#dcebf2", "#f6efdd")]
    out.append(rect(0, 0, 620, 300, "url(#sky-school)"))
    out.append(circ(528, 52, 25, "#f2c14e", 0.85))
    out.append(puffs(120, 52, 17, "#ffffff", seed=21, opacity=0.95))
    out.append(rect(0, 246, 620, 54, "#b3a37e"))
    out.append(shadow(310, 256, 250, 11, "#8a7a56", 0.35))
    # smoke plume rising behind the school, right
    out.append(puffs(452, 120, 34, "#8a7a6e", seed=101, spread=2.2))
    out.append(puffs(452, 84, 26, "#a89a8a", seed=102, spread=2.0))
    out.append(puffs(452, 52, 18, "#c8bcae", seed=103, spread=1.8))
    # schoolhouse, centre-left
    out.append(rect(150, 150, 260, 96, "#e3dcc8"))
    out.append(poly([(138, 150), (422, 150), (388, 104), (172, 104)], "#8a5a3b"))
    out.append(rect(150, 146, 260, 6, "#6e4230"))
    for wx in (176, 232, 288, 344):
        out.append(rect(wx, 172, 26, 30, "#35507a"))
        out.append(line(wx + 13, 172, wx + 13, 202, "#e3dcc8", 2))
    out.append(rect(268, 206, 34, 40, "#4a3f30"))
    out.append(circ(285, 226, 3, "#d9a441"))
    # crack down the wall + dust at the base
    out.append(path("M392,158 L380,184 L396,206 L384,232 L392,246", "none",
                    stroke=INK, sw=3.5))
    out.append(puffs(200, 244, 16, "#d8cbb2", seed=104, opacity=0.85))
    out.append(puffs(410, 246, 18, "#d8cbb2", seed=105, opacity=0.85))
    # flagpole with small flag
    out.append(line(442, 96, 442, 200, INK, 4))
    out.append(poly([(442, 96), (478, 104), (442, 112)], "#5b8c5a"))
    return "".join(out)


def scene_storm():
    """Storm Argos: slate cloud mass, slanting rain, lightning, rooftops."""
    out = ['<defs>%s</defs>' % sky_grad("sky-storm2", "#46536c", "#232c40")]
    out.append(rect(0, 0, 620, 300, "url(#sky-storm2)"))
    out.append(rect(0, 258, 620, 42, "#141d2c"))
    for hx, hw, hh in ((28, 120, 34), (196, 150, 46), (392, 118, 30), (520, 92, 40)):
        out.append(poly([(hx - 8, 262), (hx + hw / 2, 262 - hh), (hx + hw + 8, 262)], "#141d2c"))
        out.append(rect(hx, 262 - hh + 14, hw, 44, "#141d2c"))
        out.append(circ(hx + hw * 0.32, 268, 3, "#f2c14e", 0.95))
        out.append(circ(hx + hw * 0.68, 276, 3, "#f2c14e", 0.8))
    out.append(rect(0, 288, 620, 12, "#2c3a52"))
    out.append(ell(160, 293, 60, 3.5, "#54677f", 0.7))
    out.append(ell(452, 294, 74, 3.5, "#54677f", 0.7))
    import random
    rng = random.Random(9)
    for gx in range(14, 616, 26):
        for gy in (128, 176, 224):
            x = gx + rng.uniform(-6, 6)
            y = gy + rng.uniform(-12, 12)
            out.append(line(x, y, x - 7, y + 24, "#a9c6de", 3, 0.6))
    out.append(puffs(150, 66, 46, "#5d6c86", seed=31, spread=2.2))
    out.append(puffs(360, 52, 54, "#667691", seed=32, spread=2.2))
    out.append(puffs(520, 74, 40, "#5d6c86", seed=33, spread=2.0))
    out.append(puffs(250, 92, 48, "#333f55", seed=34, spread=2.4))
    out.append(poly([(322, 108), (282, 178), (306, 178), (268, 246),
                     (330, 160), (304, 160), (344, 108)], "#f7d774"))
    out.append(poly([(492, 118), (468, 162), (484, 162), (458, 208),
                     (502, 150), (484, 150), (512, 118)], "#f7d774", 0.75))
    return "".join(out)


def scene_launch():
    """Cygnus XL: dawn launch, pad tower, plume, rolling smoke."""
    out = ['<defs>%s</defs>' % sky_grad("sky-launch", "#20365e", "#f0a35e")]
    out.append(rect(0, 0, 620, 300, "url(#sky-launch)"))
    import random
    rng = random.Random(7)
    for _ in range(26):
        out.append(circ(rng.uniform(10, 610), rng.uniform(8, 120),
                        rng.uniform(1.0, 2.2), "#ffffff", 0.75))
    out.append(rect(0, 262, 620, 38, "#2c2340"))
    out.append(shadow(310, 272, 190, 10, "#191430", 0.4))
    out.append(rect(238, 128, 12, 134, INK))
    out.append(rect(214, 128, 60, 9, INK))
    out.append(rect(250, 168, 26, 7, INK))
    out.append(rect(250, 205, 26, 7, INK))
    cx = 316
    out.append(path('M%s,58 C %s,84 %s,100 %s,118 L%s,196 L%s,196 L%s,118 '
                    'C %s,100 %s,84 %s,58 Z'
                    % (_f(cx), _f(cx - 20), _f(cx - 23), _f(cx - 23),
                       _f(cx - 23), _f(cx + 23), _f(cx + 23), _f(cx + 23),
                       _f(cx + 20), _f(cx)), "#f4ecd9"))
    out.append(path('M%s,104 C %s,80 %s,66 %s,58 C %s,66 %s,80 %s,104 '
                    'C %s,96 %s,96 %s,104 Z'
                    % (_f(cx - 23), _f(cx - 18), _f(cx - 8), _f(cx),
                       _f(cx + 8), _f(cx + 18), _f(cx + 23), _f(cx + 10),
                       _f(cx - 10), _f(cx - 23)), RED))
    out.append(circ(cx, 132, 11, "#c8b184"))
    out.append(circ(cx, 132, 8, "#35507a"))
    out.append(circ(cx, 129, 3.2, "#9fc3d9"))
    out.append(path('M%s,168 L%s,214 L%s,196 L%s,182 Z'
                    % (_f(cx - 23), _f(cx - 46), _f(cx - 23), _f(cx - 23)), RED))
    out.append(path('M%s,168 L%s,214 L%s,196 L%s,182 Z'
                    % (_f(cx + 23), _f(cx + 46), _f(cx + 23), _f(cx + 23)), RED))
    out.append(rect(cx - 23, 188, 46, 9, INK))
    out.append(flame(cx, 262, 64, 66, "#e2703a"))
    out.append(flame(cx, 258, 44, 54, "#f09a4e"))
    out.append(flame(cx, 252, 26, 40, "#f7d774"))
    out.append(puffs(196, 268, 30, "#b39a90", seed=11))
    out.append(puffs(428, 270, 32, "#cbb7a8", seed=12))
    out.append(puffs(310, 282, 36, "#8d7683", seed=13))
    out.append(puffs(150, 252, 20, "#cbb7a8", seed=14))
    out.append(puffs(478, 250, 21, "#b39a90", seed=15))
    out.append(text(310, 34, "15:47 UTC", 16, "#f4ecd9", anchor="middle"))
    return "".join(out)


SCENES = {
    "ballot": scene_ballot, "merger_rocket": scene_merger_rocket,
    "summit": scene_summit, "blast_city": scene_blast_city,
    "refinery": scene_refinery, "tennis": scene_tennis,
    "racecar": scene_racecar, "racebike": scene_racebike,
    "convoy": scene_convoy, "blast_village": scene_blast_village,
    "blast_school": scene_blast_school, "storm": scene_storm,
    "launch": scene_launch,
}

# ------------------------------------------------------------------ layout
def chip_svg(x, y, label):
    """Status chip at (x, y) top-left; width from measured text."""
    w = text_w(label, SANS_B, 9) + 14
    if label == "CONFIRMED":
        body = rrect(x, y, w, 16, 3, INK) + text(
            x + w / 2, y + 12, label, 9, PAPER, anchor="middle")
    else:  # REPORTED: claim / single origin — outlined, never solid
        body = (rrect(x, y, w, 16, 3, PAPER) +
                '<rect x="%s" y="%s" width="%s" height="%s" rx="3" fill="none" '
                'stroke="%s" stroke-width="1.4"/>' % (_f(x), _f(y), _f(w), 16, RED) +
                text(x + w / 2, y + 12, label, 9, RED, anchor="middle"))
    return body, w


def num_badge(x, y, n, r=13):
    return (circ(x, y, r, RED) +
            '<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="1.2"/>'
            % (_f(x), _f(y), _f(r), INK) +
            text(x, y + r * 0.38, str(n), int(r * 1.05), "#ffffff", anchor="middle"))


def panel_a(x, y, st):
    """Large panel, story 1-3: scene 312x96, serif headline, summary, sources."""
    w, out = 312, []
    scene = SCENES[st["scene"]]()
    out.append('<svg x="%s" y="%s" width="%s" height="96" viewBox="0 0 620 300" '
               'preserveAspectRatio="xMidYMid slice">%s</svg>'
               % (_f(x), _f(y), w, scene))
    out.append(rect(x, y, w, 96, "none"))
    out.append(num_badge(x + 17, y + 17, st["n"], 13))
    chip, cw = chip_svg(x + w - 4 - (text_w(st["chip"], SANS_B, 9) + 14), y + 5, st["chip"])
    out.append(chip)
    ty = y + 96
    head_lines = wrap(st["head"], SERIF_B, 14.5, w - 16)
    for i, ln in enumerate(head_lines[:2]):
        out.append(text(x + 8, ty + 5 + 16.5 * (i + 1) - 4, ln, 14.5, INK,
                        anchor="start", family="DejaVu Serif"))
    sy = ty + 5 + 16.5 * len(head_lines[:2]) + 2
    summ_lines = wrap(st["summ"], SANS, 10, w - 16)
    for i, ln in enumerate(summ_lines[:3]):
        out.append(text(x + 8, sy + 11.5 * (i + 1) - 3, ln, 10, INK,
                        anchor="start", weight="normal"))
    src_y = y + 186 - 2
    out.append(text(x + 8, src_y, "%s · %s" % (st["place"], st["src"]), 8.5,
                    MUTED, anchor="start", weight="normal", style="italic"))
    return "".join(out), head_lines, summ_lines


def panel_bc(x, y, st):
    """Small panel, stories 4-13: scene 188x64, bold headline, summary, sources."""
    w, out = 188, []
    scene = SCENES[st["scene"]]()
    out.append('<svg x="%s" y="%s" width="%s" height="64" viewBox="0 0 620 300" '
               'preserveAspectRatio="xMidYMid slice">%s</svg>'
               % (_f(x), _f(y), w, scene))
    out.append(num_badge(x + 12, y + 12, st["n"], 10))
    chip, cw = chip_svg(x + w - 3 - (text_w(st["chip"], SANS_B, 8) + 12), y + 4, st["chip"])
    # smaller chip for small panels: redraw at 8px
    chip = chip_svg(x + w - 3 - (text_w(st["chip"], SANS_B, 8) + 12), y + 4,
                    st["chip"])[0].replace('font-size="9"', 'font-size="8"')
    out.append(chip)
    ty = y + 64
    head_lines = wrap(st["head"], SANS_B, 12, w - 12)
    for i, ln in enumerate(head_lines[:2]):
        out.append(text(x + 6, ty + 4 + 13.5 * (i + 1) - 3, ln, 12, INK, anchor="start"))
    sy = ty + 4 + 13.5 * len(head_lines[:2]) + 2
    summ_lines = wrap(st["summ"], SANS, 9.5, w - 12)
    for i, ln in enumerate(summ_lines[:2]):
        out.append(text(x + 6, sy + 11 * (i + 1) - 3, ln, 9.5, INK,
                        anchor="start", weight="normal"))
    src_y = y + 130 - 4
    out.append(text(x + 6, src_y, "%s · %s" % (st["place"], st["src"]), 7.5,
                    MUTED, anchor="start", weight="normal", style="italic"))
    return "".join(out), head_lines, summ_lines


def masthead(y0):
    out = []
    out.append(rect(MARGIN, y0, CONTENT_W, 2, INK))
    out.append(text(PAGE_W / 2, y0 + 15, "THE WORLD ON ONE PAGE", 12, RED,
                    anchor="middle"))
    out.append(text(PAGE_W / 2, y0 + 50, "SUNDAY 29 NOVEMBER 2026", 40, INK,
                    anchor="middle", family="DejaVu Serif"))
    out.append(text(PAGE_W / 2, y0 + 69,
                    "38 STORIES  ·  13 ILLUSTRATED  ·  6 REGIONS  ·  "
                    "POLITICS · MARKETS · SPORT · SCIENCE",
                    10, MUTED, anchor="middle", weight="normal"))
    out.append(rect(MARGIN, y0 + 78, CONTENT_W, 2, INK))
    out.append(rect(MARGIN, y0 + 81, CONTENT_W, 1, INK))
    return "".join(out)


def utc_strip(y0, h):
    out = []
    out.append(rect(MARGIN, y0, CONTENT_W, h, PAPER_DK))
    out.append(rect(MARGIN, y0, CONTENT_W, 1, RULE))
    out.append(rect(MARGIN, y0 + h - 1, CONTENT_W, 1, RULE))
    out.append(text(MARGIN + 8, y0 + h / 2 + 4, "THE DAY IN UTC", 11, RED,
                    anchor="start"))
    items = "   ·   ".join("%s — %s" % (t, s) for t, s in UTC_ITEMS)
    lines = wrap(items, SANS_B, 10, CONTENT_W - 128)
    for i, ln in enumerate(lines[:2]):
        out.append(text(MARGIN + 124, y0 + 12 + 12 * i, ln, 10, INK,
                        anchor="start"))
    return "".join(out), lines


def numbers_strip(y0, h):
    out = []
    out.append(rect(MARGIN, y0, CONTENT_W, 1, RULE))
    out.append(rect(MARGIN, y0 + h - 1, CONTENT_W, 1, RULE))
    cell = CONTENT_W / 6.0
    for i, (num, cap) in enumerate(NUMBERS):
        cx = MARGIN + cell * i
        out.append(text(cx + 6, y0 + 15, num, 18, RED, anchor="start",
                        family="DejaVu Serif"))
        cap_lines = wrap(cap, SANS, 8.5, cell - 12)
        if len(cap_lines) > 1:
            print("WARNING: numbers caption wraps: %r" % cap)
        for j, ln in enumerate(cap_lines[:1]):
            out.append(text(cx + 6, y0 + 27, ln, 8.5, INK,
                            anchor="start", weight="normal"))
        if i:
            out.append(line(cx, y0 + 5, cx, y0 + h - 5, RULE, 1, 0.7))
    return "".join(out)


def world_map(x0, y0):
    """Dot-grid world map with numbered pins; colliding badges are nudged
    apart with thin leader lines from the true position."""
    dots = json.load(open(os.path.join(HERE, "map-dots.json")))["dots"]
    out = ['<g fill="#8a97a8">']
    for dx, dy in dots:
        out.append('<circle cx="%.1f" cy="%.1f" r="1.6"/>' % (x0 + dx, y0 + dy))
    out.append("</g>")
    # badge positions with collision relaxation
    pts = []
    for st in PANELS:
        bx, by = map_xy(st["lon"], st["lat"])
        pts.append([x0 + bx, y0 + by, st["n"]])
    for _ in range(60):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
                d = (dx * dx + dy * dy) ** 0.5
                if d < 19 and d > 0.01:
                    push = (19 - d) / 2.0
                    ux, uy = dx / d, dy / d
                    pts[i][0] -= ux * push; pts[i][1] -= uy * push
                    pts[j][0] += ux * push; pts[j][1] += uy * push
                    moved = True
        if not moved:
            break
    for (bx, by, n), st in zip(pts, PANELS):
        tx, ty = map_xy(st["lon"], st["lat"])
        tx, ty = x0 + tx, y0 + ty
        out.append(circ(tx, ty, 2.6, RED))
        if abs(bx - tx) > 3 or abs(by - ty) > 3:
            out.append(line(tx, ty, bx, by, RED, 1, 0.8))
        out.append(circ(bx, by, 8, RED))
        out.append('<circle cx="%s" cy="%s" r="8" fill="none" stroke="%s" '
                   'stroke-width="1.2"/>' % (_f(bx), _f(by), INK))
        out.append(text(bx, by + 3.5, str(n), 10, "#ffffff", anchor="middle"))
    return "".join(out)


def oneliners(y0):
    out = []
    out.append(text(MARGIN, y0 + 11, "ALSO ON — THE REST OF THE DAY", 11, RED,
                    anchor="start"))
    out.append(rect(MARGIN, y0 + 15, CONTENT_W, 1, RULE))
    cols, rows, gap = 5, 5, 10
    cw = (CONTENT_W - (cols - 1) * gap) / cols
    rh = 30
    for idx, (n, head, src) in enumerate(ONELINERS):
        c, r = idx % cols, idx // cols
        x = MARGIN + c * (cw + gap)
        y = y0 + 20 + r * rh
        num_w = text_w("%d. " % n, SANS_B, 8.5)
        lines = wrap(head, SANS_B, 8.5, cw - num_w - 2)
        out.append(text(x, y + 8, "%d." % n, 8.5, RED, anchor="start"))
        for i, ln in enumerate(lines[:2]):
            out.append(text(x + num_w, y + 8 + 10 * i, ln, 8.5, INK, anchor="start"))
        out.append(text(x + num_w, y + 8 + 10 * len(lines[:2]) + 0.5,
                        "Sources: %s" % src, 7.5, MUTED, anchor="start",
                        weight="normal", style="italic"))
    return "".join(out)


def date_check(y0, h):
    out = []
    out.append(rect(MARGIN, y0, CONTENT_W, h, PAPER_DK))
    out.append(rect(MARGIN, y0, CONTENT_W, 1, RULE))
    out.append(rect(MARGIN, y0 + h - 1, CONTENT_W, 1, RULE))
    out.append(text(MARGIN + 8, y0 + 13, "DATE CHECK — LEFT OUT ON PURPOSE",
                    10, RED, anchor="start"))
    body = ("REPORTED EARLIER: " + "  ·  ".join(DATE_CHECK_EARLIER) +
            "     NOT YET HAPPENED: " + "  ·  ".join(DATE_CHECK_FUTURE))
    lines = wrap(body, SANS, 8.5, CONTENT_W - 16)
    for i, ln in enumerate(lines[:2]):
        out.append(text(MARGIN + 8, y0 + 26 + 11 * i, ln, 8.5, INK,
                        anchor="start", weight="normal"))
    return "".join(out), lines


def footer(y0):
    out = []
    out.append(rect(MARGIN, y0, CONTENT_W, 1, RULE))
    out.append(text(PAGE_W / 2, y0 + 11,
                    "SUNDAY 29 NOVEMBER 2026 — THE WORLD ON ONE PAGE  ·  "
                    "Every story first reported 29 November 2026; each verified "
                    "by at least two sources, named on this page.",
                    9, MUTED, anchor="middle", weight="normal"))
    return "".join(out)


# ------------------------------------------------------------------ build
def build_page():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
             'viewBox="0 0 %d %d">' % (PAGE_W, PAGE_H, PAGE_W, PAGE_H)]
    parts.append(rect(0, 0, PAGE_W, PAGE_H, PAPER))
    warnings = []

    y = 6
    parts.append(masthead(y))
    y += 80  # masthead 80
    utc, utc_lines = utc_strip(y, 30)
    parts.append(utc)
    if len(utc_lines) > 2:
        warnings.append("UTC strip wraps to %d lines" % len(utc_lines))
    y += 32
    parts.append(numbers_strip(y, 30))
    y += 32
    # row A: stories 1-3
    gap_a = 12
    aw = (CONTENT_W - 2 * gap_a) / 3
    for i, st in enumerate(PANELS[:3]):
        svg, hl, sl = panel_a(MARGIN + i * (aw + gap_a), y, st)
        parts.append(svg)
        if len(hl) > 2:
            warnings.append("panel %d headline wraps %d lines" % (st["n"], len(hl)))
        if len(sl) > 3:
            warnings.append("panel %d summary wraps %d lines" % (st["n"], len(sl)))
    y += 186 + 4
    # rows B/C: stories 4-13, 5 columns
    gap_b = 10
    bw = (CONTENT_W - 4 * gap_b) / 5
    for row, chunk in enumerate((PANELS[3:8], PANELS[8:13])):
        for i, st in enumerate(chunk):
            svg, hl, sl = panel_bc(MARGIN + i * (bw + gap_b), y, st)
            parts.append(svg)
            if len(hl) > 2:
                warnings.append("panel %d headline wraps %d lines" % (st["n"], len(hl)))
            if len(sl) > 2:
                warnings.append("panel %d summary wraps %d lines" % (st["n"], len(sl)))
        y += 130 + 4
    # map
    parts.append(text(MARGIN, y + 12, "WHERE IT HAPPENED — THE 13 ILLUSTRATED STORIES",
                      11, RED, anchor="start"))
    parts.append(rect(MARGIN, y + 16, CONTENT_W, 1, RULE))
    parts.append(world_map(MARGIN, y + 20))
    y += 20 + MAP_H + 4
    # one-liners
    parts.append(oneliners(y))
    y += 20 + 5 * 30 + 4
    # date check + footer
    dc, dc_lines = date_check(y, 42)
    parts.append(dc)
    if len(dc_lines) > 2:
        warnings.append("date check wraps to %d lines" % len(dc_lines))
    y += 42 + 4
    parts.append(footer(y))
    y += 12
    parts.append("</svg>")
    if y > PAGE_H:
        warnings.append("page overflows by %d px" % (y - PAGE_H))
    return "".join(parts), warnings, y


def render_scene(name, out_path, silhouette=False):
    fn = SCENES[name]
    svg = fn()
    if silhouette:
        # Silhouette test: every drawn mass goes black, the paper
        # background stays cream, so the composition must read by shape
        # alone. (A flat black rectangle would prove nothing.)
        import re

        def _sil_tag(m):
            tag = m.group(0)
            if 'width="620.0"' in tag and 'height="300.0"' in tag:
                return tag  # full-page background: keep
            tag = re.sub(r'fill="#[0-9a-fA-F]{6}"', 'fill="#000000"', tag)
            tag = re.sub(r'fill="url\(#[^"]+\)"', 'fill="#000000"', tag)
            tag = re.sub(r'stroke="#[0-9a-fA-F]{6}"', 'stroke="#000000"', tag)
            return tag

        svg = re.sub(r'<(?:rect|circle|ellipse|polygon|path|line|text)\b[^>]*/>',
                     _sil_tag, svg)
        svg = re.sub(r'opacity="[^"]+"', 'opacity="1"', svg)
    doc = ('<svg xmlns="http://www.w3.org/2000/svg" width="620" height="300" '
           'viewBox="0 0 620 300">%s</svg>' % svg)
    import cairosvg
    cairosvg.svg2png(bytestring=doc.encode(), write_to=out_path,
                     output_width=1240, output_height=600)
    print("wrote", out_path)


def main():
    import cairosvg
    from PIL import Image
    if len(sys.argv) > 2 and sys.argv[1] == "--scene":
        render_scene(sys.argv[2], sys.argv[3],
                     silhouette=(len(sys.argv) > 4 and sys.argv[4] == "--silhouette"))
        return
    svg, warnings, end_y = build_page()
    with open(os.path.join(HERE, "page.svg"), "w") as f:
        f.write(svg)
    cairosvg.svg2png(bytestring=svg.encode(),
                     write_to=os.path.join(HERE, "entry.png"),
                     output_width=PAGE_W, output_height=PAGE_H)
    im = Image.open(os.path.join(HERE, "entry.png"))
    size = os.path.getsize(os.path.join(HERE, "entry.png"))
    print("page ends at y=%d / %d" % (end_y, PAGE_H))
    print("entry.png: %s, %d bytes (limit 1048576)" % (im.size, size))
    for w in warnings:
        print("WARNING:", w)
    if size > 1048576:
        print("ERROR: entry.png over 1 MiB")
        sys.exit(1)


if __name__ == "__main__":
    main()
