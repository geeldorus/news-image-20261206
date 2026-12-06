#!/usr/bin/env python3
"""Sunday broadsheet for 6 December 2026, drawn entirely with PIL shapes.

Layout, top to bottom: masthead, number strip, pinned world map beside a
UTC timeline, twelve illustrated story cards, twenty-six briefs in two
columns, and a footer carrying the credibility legend and date check.
No photographs, no generated imagery, no randomness.
"""
from PIL import Image, ImageDraw, ImageFont
import math

W = H = 1024
PAPER = (250, 247, 240)
INK = (24, 26, 34)
MUTED = (96, 96, 104)
TEAL = (10, 84, 92)
RED = (176, 34, 30)
GOLD = (196, 138, 24)
CARD = (255, 253, 248)
LINE = (196, 190, 176)

REGIONS = {
    "MIDEAST": (164, 44, 96),
    "ASIA": (204, 92, 20),
    "EUROPE": (34, 92, 168),
    "AFRICA": (30, 128, 72),
    "AMERICAS": (116, 66, 168),
    "OCEANIA": (0, 128, 140),
    "GLOBAL": (96, 96, 96),
}
CRED = {
    "OFFICIAL": (22, 110, 58),
    "CONFIRMED": (28, 88, 164),
    "REPORTED": (178, 108, 8),
    "CLAIM": (176, 34, 30),
}

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


# n, region, grade, source, headline, dek, lon, lat, scene
BIG = [
    (1, "MIDEAST", "OFFICIAL", "Reuters / IDF",
     "Israel says Hamas military chief killed",
     "Sabih, the fifth commander since 2023, died in an overnight Gaza City strike; 4+ dead.",
     34.4, 31.5, "strike"),
    (2, "MIDEAST", "CLAIM", "AP / IRGC",
     "Iran claims 5 tankers ablaze in Hormuz",
     "Unverified: Tehran says violators burned; UKMTO reported 3 vessels struck.",
     56.5, 26.5, "tanker"),
    (3, "ASIA", "CONFIRMED", "AP",
     "Reko Diq attack ends: 8 hostages dead",
     "Pakistan says all 7 attackers were killed at the Balochistan copper-gold camp.",
     62.0, 29.0, "mine"),
    (4, "AMERICAS", "CONFIRMED", "AP",
     "Firing squad executes Nidal Hasan",
     "First US military execution since 1961, at Fort Hood, where he killed 13 in 2009.",
     -97.7, 31.1, "fort"),
    (5, "AFRICA", "REPORTED", "Alkamba Times / AP",
     "Barrow leads Gambia's marble count",
     "About 50% with 64% reported by 10:00 GMT; no official declaration yet.",
     -15.5, 13.4, "marbles"),
    (6, "MIDEAST", "REPORTED", "Reuters",
     "Eisenkot faces Sunday-night deadline",
     "Form a government or seek 14 more days; his bloc holds 47 of 120 seats.",
     35.2, 31.8, "parliament"),
    (7, "OCEANIA", "OFFICIAL", "NSW Police / Reuters",
     "Shark kills surfer, 22, at Narooma",
     "Sunday morning at Handkerchief Beach; 30 km of NSW coast closed.",
     150.1, -36.2, "shark"),
    (8, "ASIA", "REPORTED", "Reuters / families",
     "MH370 search resumes on Sunday",
     "Ocean Infinity restarts the hunt, families say, 12+ years after it vanished.",
     101.7, 3.1, "search"),
    (9, "ASIA", "REPORTED", "Kyodo / Reuters",
     "BOJ to raise rate to 1.5%, Kyodo says",
     "Bank told the government its plan ahead of the 17-18 December meeting.",
     139.7, 35.7, "chart"),
    (10, "OCEANIA", "REPORTED", "Meta / ABC",
     "1.5m under-16 accounts removed",
     "Meta's first-year tally under Australia's world-first social media ban.",
     149.1, -35.3, "phone"),
    (11, "AFRICA", "REPORTED", "Al Jazeera",
     "Fighting nears Uvira; families flee",
     "Clashes spread across the Ruzizi Plain toward Burundi's border.",
     29.1, -3.4, "flight"),
    (12, "AMERICAS", "CONFIRMED", "AP",
     "Georgia beats Texas 34-17 for SEC title",
     "Third straight championship closes out the SEC title-game era.",
     -84.4, 33.8, "stadium"),
]

# n, region, grade, source, headline, lon, lat
BRIEFS = [
    (13, "MIDEAST", "CLAIM", "AFP", "Houthis threaten Al Faisaliah and Aramco HQ in Riyadh", 46.7, 24.6),
    (14, "MIDEAST", "CONFIRMED", "BBC", "Two Britons freed after 18 years in Dubai prison", 55.3, 25.2),
    (15, "EUROPE", "CONFIRMED", "PA / Kent Police", "Channel toll: 3 dead in 2 days, incl. girl, 11", 1.3, 51.1),
    (16, "ASIA", "OFFICIAL", "CCTV", "China coast guard expels Japanese boat at Diaoyu", 123.5, 25.7),
    (17, "ASIA", "REPORTED", "Straits Times", "Sri Lanka arrests 120 in online-scam raid", 79.9, 6.9),
    (18, "ASIA", "REPORTED", "The Hindu", "East Java market building collapse kills 3", 112.7, -7.2),
    (19, "AMERICAS", "REPORTED", "Al Jazeera", "Ecuador floods and landslides: 1 dead, 3 missing", -78.5, -0.2),
    (20, "EUROPE", "REPORTED", "Al Jazeera", "Azores flash floods injure 5+, displace dozens", -25.7, 37.7),
    (21, "OCEANIA", "REPORTED", "ABC", "45C in South Australia; fire reported at Tungkillo", 138.9, -34.8),
    (22, "GLOBAL", "REPORTED", "Horizon", "Bitcoin $43,793, down 2.9% in 24 hours", -30.0, -18.0),
    (23, "EUROPE", "REPORTED", "AP", "CIA chief: Russia won't end Ukraine war this winter", 30.5, 50.4),
    (24, "EUROPE", "REPORTED", "Politico", "Lavrov: Moscow will 'never' accept Ukraine in NATO", 37.6, 55.8),
    (25, "MIDEAST", "REPORTED", "Al Jazeera", "Araghchi hints at Iran nuclear doctrine shift", 51.5, 25.3),
    (26, "MIDEAST", "REPORTED", "Reuters", "Hezbollah vows political campaign, more protests", 35.5, 33.9),
    (27, "ASIA", "REPORTED", "The Hindu", "Pakistan-India blame row over Reko Diq attack", 73.1, 33.7),
    (28, "ASIA", "CLAIM", "Manila / Hindu", "Manila: China water-cannoned Philippine vessel", 114.5, 12.0),
    (29, "AFRICA", "REPORTED", "Jeune Afrique", "Madagascar warrant for Rajoelina over Boeing 777s", 47.5, -18.9),
    (30, "OCEANIA", "REPORTED", "Straits Times", "NZ Labour wins second recount; setback for Luxon", 174.8, -41.3),
    (31, "EUROPE", "REPORTED", "Horizon", "French tugboat strike blocks major ports", 0.1, 49.5),
    (32, "AMERICAS", "REPORTED", "Horizon", "Mercosur frets over EU trade curbs; Lula-Milei rift", -56.2, -34.9),
    (33, "ASIA", "REPORTED", "Kyodo", "Honda to name Shikama, 49, president from April", 139.8, 35.6),
    (34, "ASIA", "REPORTED", "Nikkei", "Japan EV share tops 5% of new car sales, a first", 135.5, 34.7),
    (35, "EUROPE", "CONFIRMED", "AP", "Jennifer Hudson sings for Pope Leo at Vatican", 12.45, 41.9),
    (36, "EUROPE", "CONFIRMED", "BBC Sport", "Chelsea beat 10-man Liverpool 3-0", -0.19, 51.48),
    (37, "MIDEAST", "CONFIRMED", "FIA", "F1 finale today: Hadjar on pole in Abu Dhabi", 54.6, 24.5),
    (38, "AFRICA", "REPORTED", "AFP", "Senegal's Faye in Bargny; 11 repatriation flights", -17.2, 14.7),
]

NUMBERS = [
    ("5", "tankers Iran claims ablaze"),
    ("8", "hostages dead at Reko Diq"),
    ("1961", "last US military execution"),
    ("~50%", "Barrow share, 64% counted"),
    ("1.5m", "under-16 accounts removed"),
    ("$43,793", "Bitcoin, -2.9% in 24h"),
]

TIMELINE = [
    ("00:23", "Hasan execution reported (4)"),
    ("02:36", "CIA chief on Ukraine (23)"),
    ("02:41", "Georgia SEC title (12)"),
    ("03:00", "Gambia count: Barrow ahead (5)"),
    ("06:16", "Hamas chief strike reported (1)"),
    ("06:35", "MH370 search resumes (8)"),
    ("08:01", "Hudson at the Vatican (35)"),
    ("08:13", "BOJ 1.5% plan reported (9)"),
    ("10:00", "Gambia 64% in, Barrow ~50% (5)"),
    ("13:00", "F1 finale, Abu Dhabi (37)"),
]

# crude continent outlines as (lon, lat) polygons, drawn fresh for this page
LAND = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-55, 47), (-65, 44), (-70, 42),
     (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 29),
     (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21),
     (-83, 9), (-79, 9), (-83, 15), (-88, 14), (-92, 15), (-97, 16),
     (-102, 18), (-105, 20), (-110, 24), (-114, 29), (-117, 33),
     (-122, 37), (-124, 46), (-130, 55), (-150, 60), (-162, 61)],
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8),
     (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39),
     (-65, -41), (-65, -45), (-67, -50), (-68, -55), (-71, -54),
     (-73, -46), (-73, -37), (-71, -30), (-70, -20), (-75, -15),
     (-77, -12), (-80, -5), (-80, 1), (-77, 4)],
    [(-17, 15), (-10, 31), (-6, 35), (10, 37), (11, 34), (20, 32),
     (30, 31), (32, 31), (35, 28), (38, 22), (40, 15), (43, 12),
     (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (38, -18),
     (35, -24), (32, -29), (26, -34), (19, -35), (17, -32), (14, -22),
     (13, -12), (9, -1), (9, 4), (-3, 5), (-8, 5), (-13, 8), (-17, 12)],
    [(-9, 43), (-2, 44), (-1, 46), (-5, 48), (0, 49), (2, 51), (5, 53),
     (8, 55), (8, 57), (10, 59), (5, 59), (5, 61), (10, 64), (14, 67),
     (18, 69), (25, 71), (31, 70), (40, 68), (50, 69), (60, 70),
     (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73),
     (130, 72), (140, 72), (150, 70), (160, 70), (170, 67), (178, 65),
     (170, 60), (162, 58), (156, 51), (142, 50), (141, 45), (140, 40),
     (138, 35), (133, 34), (129, 33), (122, 31), (120, 25), (114, 22),
     (108, 15), (107, 9), (103, 2), (100, 6), (98, 10), (95, 16),
     (92, 16), (91, 22), (88, 22), (86, 20), (80, 15), (77, 8),
     (73, 16), (72, 20), (67, 23), (61, 25), (57, 27), (52, 26),
     (50, 29), (48, 30), (43, 12), (40, 15), (38, 21), (35, 28),
     (34, 31), (36, 36), (30, 36), (27, 37), (23, 36), (22, 38),
     (19, 40), (15, 38), (16, 40), (12, 44), (8, 44), (3, 43),
     (0, 39), (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (130, -32), (133, -32), (136, -35), (140, -38), (145, -38),
     (150, -37), (153, -30), (153, -25), (151, -20), (146, -19),
     (143, -15), (142, -11), (141, -13), (141, -17), (136, -15),
     (136, -12), (132, -11), (130, -12), (126, -14), (122, -17),
     (118, -20), (114, -21)],
    [(167, -45), (170, -43), (173, -41), (175, -37), (178, -37),
     (176, -40), (174, -41), (172, -43), (168, -46)],
    [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (-1, 57), (1, 52), (0, 50)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 43), (139, 38), (136, 35), (132, 33), (130, 32)],
    [(95, 5), (100, 0), (104, -3), (106, -6), (110, -7), (114, -8),
     (119, -9), (124, -10), (119, -10), (112, -9), (106, -8), (100, -2), (96, 3)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -2), (113, -3), (110, -1)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (137, -7), (132, -4)],
    [(44, -16), (47, -15), (50, -16), (48, -20), (46, -24), (45, -25),
     (44, -22), (43, -18)],
]


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def pin(draw, x, y, n, color):
    r = 8.5 if n < 10 else 9.5
    draw.ellipse([x - r, y - r, x + r, y + r], fill=color,
                 outline=(255, 255, 255), width=1)
    f = F(SANS_B, 10 if n < 10 else 9)
    tw = draw.textlength(str(n), font=f)
    draw.text((x - tw / 2, y - 6), str(n), font=f, fill=(255, 255, 255))


def scene(draw, kind, x, y, w, h, accent):
    """One small vector vignette per illustrated story."""
    draw.rounded_rectangle([x, y, x + w, y + h], 5, fill=(238, 242, 240),
                           outline=LINE)
    cx, cy = x + w / 2, y + h / 2
    if kind == "strike":
        for i, bh in enumerate((26, 38, 30)):
            bx = x + 10 + i * 20
            draw.rectangle([bx, y + h - 8 - bh, bx + 15, y + h - 8],
                           fill=(120, 118, 112))
        draw.polygon([(cx - 4, y + 6), (cx + 8, y + 20), (cx - 10, y + 20)],
                     fill=RED)
        draw.ellipse([cx - 9, y + 18, cx + 9, y + 32], fill=GOLD)
    elif kind == "tanker":
        draw.rectangle([x + 8, cy + 6, x + w - 8, cy + 16], fill=(52, 60, 72))
        draw.rectangle([x + w - 24, cy - 4, x + w - 12, cy + 6], fill=(52, 60, 72))
        for fx in (x + 18, x + 34, x + 48):
            draw.polygon([(fx, cy + 6), (fx + 5, cy - 14), (fx + 10, cy + 6)],
                         fill=RED)
            draw.polygon([(fx + 2, cy + 6), (fx + 5, cy - 6), (fx + 8, cy + 6)],
                         fill=GOLD)
        draw.line([x + 6, cy + 22, x + w - 6, cy + 22], fill=TEAL, width=3)
    elif kind == "mine":
        draw.polygon([(x + 8, y + h - 8), (cx, y + 12), (x + w - 8, y + h - 8)],
                     fill=(150, 108, 72))
        draw.polygon([(cx - 9, y + h - 8), (cx, y + 26), (cx + 9, y + h - 8)],
                     fill=(60, 44, 30))
        draw.line([cx, y + 12, cx, y + 4], fill=INK, width=2)
        draw.polygon([(cx, y + 4), (cx + 12, y + 7), (cx, y + 10)], fill=RED)
    elif kind == "fort":
        draw.rectangle([x + 14, cy, x + w - 14, y + h - 8], fill=(168, 140, 104))
        for i in range(5):
            bx = x + 14 + i * 13
            draw.rectangle([bx, cy - 7, bx + 8, cy], fill=(168, 140, 104))
        draw.line([cx, cy - 7, cx, y + 6], fill=INK, width=2)
        draw.rectangle([cx, y + 6, cx + 18, y + 15], fill=RED)
        draw.rectangle([cx - 6, y + h - 24, cx + 6, y + h - 8], fill=(80, 62, 42))
    elif kind == "marbles":
        draw.polygon([(x + 16, y + 14), (x + w - 16, y + 14),
                      (x + w - 22, y + h - 8), (x + 22, y + h - 8)],
                     outline=INK, width=3)
        for i, c in enumerate((RED, TEAL, GOLD, (30, 128, 72), (34, 92, 168))):
            mx = x + 24 + i * 11
            draw.ellipse([mx, y + h - 24, mx + 10, y + h - 14], fill=c)
        draw.ellipse([cx - 6, y + 2, cx + 6, y + 14], fill=RED)
    elif kind == "parliament":
        draw.polygon([(x + 10, y + 22), (cx, y + 8), (x + w - 10, y + 22)],
                     fill=TEAL)
        for i in range(4):
            bx = x + 16 + i * 16
            draw.rectangle([bx, y + 26, bx + 7, y + h - 14], fill=(120, 118, 112))
        draw.rectangle([x + 10, y + h - 12, x + w - 10, y + h - 8], fill=INK)
    elif kind == "shark":
        draw.rectangle([x + 4, cy + 4, x + w - 4, y + h - 6], fill=(140, 196, 208))
        draw.polygon([(cx - 14, cy + 8), (cx + 2, cy - 16), (cx + 12, cy + 8)],
                     fill=(84, 96, 108))
        draw.arc([x + 12, cy + 12, x + 40, cy + 26], 0, 180, fill=(255, 255, 255), width=2)
        draw.arc([x + 38, cy + 14, x + 66, cy + 28], 0, 180, fill=(255, 255, 255), width=2)
    elif kind == "search":
        draw.rectangle([x + 4, cy + 8, x + w - 4, y + h - 6], fill=(120, 178, 198))
        draw.polygon([(x + 18, cy + 10), (x + w - 18, cy + 10),
                      (x + w - 26, cy + 20), (x + 26, cy + 20)], fill=INK)
        draw.rectangle([cx - 8, cy - 2, cx + 8, cy + 10], fill=(255, 255, 255),
                       outline=INK)
        draw.ellipse([cx - 17, y + 6, cx + 17, y + 34], outline=RED, width=3)
        draw.line([cx + 12, y + 30, cx + 24, y + 42], fill=RED, width=3)
    elif kind == "chart":
        draw.line([x + 12, y + h - 10, x + w - 8, y + h - 10], fill=INK, width=2)
        draw.line([x + 12, y + 8, x + 12, y + h - 10], fill=INK, width=2)
        pts = [(x + 14, y + h - 16), (x + 30, y + h - 24), (x + 44, y + h - 30),
               (x + 58, y + 16), (x + w - 12, y + 10)]
        draw.line(pts, fill=RED, width=3)
        draw.polygon([(x + w - 12, y + 6), (x + w - 20, y + 12),
                      (x + w - 10, y + 16)], fill=RED)
    elif kind == "phone":
        draw.rounded_rectangle([cx - 13, y + 6, cx + 13, y + h - 6], 5,
                               fill=INK)
        draw.rectangle([cx - 10, y + 12, cx + 10, y + h - 14],
                       fill=(190, 220, 228))
        draw.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], outline=RED, width=3)
        draw.line([cx - 8, cy + 8, cx + 8, cy - 8], fill=RED, width=3)
    elif kind == "flight":
        draw.polygon([(x + 6, y + h - 8), (x + 34, y + 16), (x + 52, y + h - 8)],
                     fill=(110, 150, 104))
        draw.polygon([(x + 34, y + h - 8), (x + 58, y + 22), (x + w - 6, y + h - 8)],
                     fill=(88, 128, 84))
        for i in range(3):
            px, py = x + 22 + i * 16, y + h - 18 - (i % 2) * 5
            draw.ellipse([px, py - 10, px + 7, py - 3], fill=INK)
            draw.line([px + 3, py - 3, px + 3, py + 6], fill=INK, width=2)
    elif kind == "stadium":
        draw.ellipse([x + 8, y + 12, x + w - 8, y + h - 10],
                     fill=(70, 140, 80), outline=INK, width=2)
        draw.ellipse([cx - 14, cy - 10, cx + 14, cy + 10],
                     outline=(255, 255, 255), width=2)
        draw.line([cx, y + 12, cx, y + h - 10], fill=(255, 255, 255), width=2)
        draw.ellipse([cx - 5, y + 8, cx + 5, y + 18], fill=(120, 72, 40))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, W, 78], fill=TEAL)
    d.text((18, 10), "THE WORLD IN ONE DAY", font=F(SERIF_B, 40),
           fill=(255, 255, 255))
    d.text((19, 54), "Sunday 6 December 2026  -  38 stories: 12 illustrated, "
           "26 in brief  -  compiled 11:30 UTC, day still unfolding",
           font=F(SANS_B, 13.5), fill=(210, 232, 234))
    d.text((W - 118, 16), "SUNDAY", font=F(SERIF_B, 22), fill=GOLD)
    d.text((W - 118, 44), "6 DEC 2026", font=F(SANS_B, 15),
           fill=(255, 255, 255))

    # number strip
    y = 84
    cell = (W - 36) / 6
    for i, (num, label) in enumerate(NUMBERS):
        x = 18 + i * cell
        if i:
            d.line([x - 6, y + 4, x - 6, y + 34], fill=LINE, width=1)
        d.text((x, y), num, font=F(SERIF_B, 21), fill=RED)
        d.text((x, y + 26), label, font=F(SANS, 9.5), fill=MUTED)
    d.line([18, 126, W - 18, 126], fill=INK, width=2)

    # map (left) + timeline (right)
    mx, my, mw, mh = 18, 132, 648, 172
    d.rectangle([mx, my, mx + mw, my + mh], fill=(222, 234, 238),
                outline=LINE)
    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw,
                my + (82 - lat) / 140 * mh)
    for poly in LAND:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=(196, 208, 182), outline=(150, 166, 140))
    # nudge clustered pins apart so every number stays readable
    nudge = {1: (-13, 4), 6: (-25, 1), 13: (-4, 14), 14: (14, 6),
             15: (-12, -6), 25: (4, 15), 26: (13, -10), 31: (2, 17),
             35: (10, 10), 36: (-13, 9), 37: (-10, -12), 2: (25, -3),
             5: (-11, -9), 38: (11, 11), 23: (-12, 7), 24: (12, -6),
             3: (21, 19), 9: (-13, -11), 33: (13, 11)}
    for b in BRIEFS:
        px, py = proj(b[5], b[6])
        dx, dy = nudge.get(b[0], (0, 0))
        pin(d, px + dx, py + dy, b[0], REGIONS[b[1]])
    for b in BIG:
        px, py = proj(b[6], b[7])
        dx, dy = nudge.get(b[0], (0, 0))
        pin(d, px + dx, py + dy, b[0], REGIONS[b[1]])
    d.text((mx + 8, my + mh - 20), "Pins match story numbers, coloured by region",
           font=F(SANS_B, 10), fill=TEAL)

    tx = mx + mw + 14
    d.text((tx, my), "THE DAY IN UTC", font=F(SANS_B, 13), fill=TEAL)
    ty = my + 22
    for time, what in TIMELINE:
        d.text((tx, ty), time, font=F(SANS_B, 11), fill=RED)
        d.text((tx + 42, ty), what, font=F(SANS, 11), fill=INK)
        ty += 14.5
    counts = {}
    for b in BIG:
        counts[b[1]] = counts.get(b[1], 0) + 1
    for b in BRIEFS:
        counts[b[1]] = counts.get(b[1], 0) + 1
    order = ["MIDEAST", "ASIA", "EUROPE", "AFRICA", "AMERICAS", "OCEANIA",
             "GLOBAL"]
    d.text((18, 311), "STORIES BY REGION", font=F(SANS_B, 11), fill=TEAL)
    rx = 150
    for region in order:
        label = f"{region} {counts.get(region, 0)}"
        wlab = d.textlength(label, font=F(SANS_B, 10.5)) + 14
        d.ellipse([rx, 312, rx + 9, 321], fill=REGIONS[region])
        d.text((rx + 12, 310), label, font=F(SANS_B, 10.5), fill=INK)
        rx += wlab + 10

    # twelve illustrated cards, 4 x 3
    top = 336
    cw = (W - 36 - 3 * 8) / 4
    ch = 124
    for i, b in enumerate(BIG):
        n, region, grade, source, head, dek, lon, lat, kind = b
        x = 18 + (i % 4) * (cw + 8)
        y = top + (i // 4) * (ch + 8)
        d.rounded_rectangle([x, y, x + cw, y + ch], 6, fill=CARD,
                            outline=LINE)
        d.rectangle([x, y, x + cw, y + 5], fill=REGIONS[region])
        pin(d, x + 15, y + 20, n, REGIONS[region])
        d.text((x + 30, y + 12), f"{region}  ", font=F(SANS_B, 9.5),
               fill=REGIONS[region])
        gw = d.textlength(f"{region}  ", font=F(SANS_B, 9.5))
        d.text((x + 30 + gw, y + 12), grade, font=F(SANS_B, 9.5),
               fill=CRED[grade])
        sw = d.textlength(source, font=F(SANS_B, 8.5))
        d.text((x + cw - 8 - sw, y + 13), source, font=F(SANS_B, 8.5),
               fill=MUTED)
        scene(d, kind, x + 8, y + 32, 76, 52, REGIONS[region])
        hx = x + 90
        hy = y + 32
        for line in wrap(d, head, F(SERIF_B, 13.5), cw - 98)[:4]:
            d.text((hx, hy), line, font=F(SERIF_B, 13.5), fill=INK)
            hy += 16
        dy = y + 88
        for line in wrap(d, dek, F(SANS, 10), cw - 16)[:2]:
            d.text((x + 8, dy), line, font=F(SANS, 10), fill=(52, 52, 58))
            dy += 13

    # briefs in two columns
    by = top + 3 * (ch + 8) + 4
    d.text((18, by), "THE DAY IN BRIEF - 13 TO 38", font=F(SANS_B, 12.5),
           fill=TEAL)
    by += 20
    col_w = (W - 36 - 16) / 2
    row_h = 14.8
    for i, b in enumerate(BRIEFS):
        n, region, grade, source, head, lon, lat = b
        x = 18 + (i // 13) * (col_w + 16)
        y = by + (i % 13) * row_h
        pin(d, x + 9, y + 7, n, REGIONS[region])
        d.text((x + 24, y), head, font=F(SANS, 11), fill=INK)
        meta = f"{grade} - {source}"
        mw2 = d.textlength(meta, font=F(SANS_B, 8.5))
        d.text((x + col_w - mw2, y + 2), meta, font=F(SANS_B, 8.5),
               fill=CRED[grade])

    # footer: legend + date check
    fy = by + 13 * row_h + 8
    d.line([18, fy, W - 18, fy], fill=INK, width=2)
    d.text((18, fy + 6), "HOW SURE:", font=F(SANS_B, 10.5), fill=INK)
    lx = 92
    for grade, meaning in (("OFFICIAL", "authority stated it"),
                           ("CONFIRMED", "independently verified"),
                           ("REPORTED", "named source, not yet verified"),
                           ("CLAIM", "one side asserts it")):
        d.text((lx, fy + 6), grade, font=F(SANS_B, 10.5), fill=CRED[grade])
        lx += d.textlength(grade, font=F(SANS_B, 10.5)) + 5
        d.text((lx, fy + 6), meaning + "   ", font=F(SANS, 10.5), fill=MUTED)
        lx += d.textlength(meaning + "   ", font=F(SANS, 10.5))
    d.text((18, fy + 26), "DATE CHECK - excluded, not 6 December:",
           font=F(SANS_B, 10.5), fill=RED)
    d.text((282, fy + 26),
           "Fujian tunnel fire, 26 dead (4-5 Dec) - Ukraine Kaniv strikes, "
           "12 dead (5 Dec) - US F-16 down (4 Dec)",
           font=F(SANS, 10.5), fill=INK)
    d.text((18, fy + 42),
           "Anthropic/OpenAI crypto statement (5 Dec) - Machado convoy "
           "stoned (5 Dec) - MI6 AI warning (5 Dec). Every story above "
           "happened or was first reported on 6 Dec 2026 in some time zone.",
           font=F(SANS, 10.5), fill=INK)

    img.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
