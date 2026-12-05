"""Draw the news-image-20261204 r3 front page with PIL.

Broadsheet front page, 1024x1024: navy masthead, cream paper, 40 dated
stories (3 leads + 12 mid cards + 25-item Also list), UTC timeline,
numbers strip, high-contrast world map, date-check box, footer legend.
Every one of the 15 pictured cards carries a FULL DRAWN MINI-SCENE.
All text is real text rendered with DejaVu fonts. Deterministic output.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (15, 36, 64)
NAVY_DARK = (9, 24, 44)
CREAM = (247, 242, 231)
PAPER = (252, 249, 242)
INK = (22, 22, 22)
GREY = (90, 90, 88)
RED = (185, 28, 28)
RED_DK = (140, 20, 20)
GOLD = (176, 138, 42)
TEAL = (13, 84, 84)
TEAL_LT = (20, 110, 110)
SKY = (168, 205, 225)
SKY_DK = (120, 165, 200)
SEA = (178, 210, 225)
LAND = (196, 178, 138)
LAND_DK = (170, 150, 108)
GREEN = (74, 124, 72)
GREEN_LT = (116, 160, 110)
ORANGE = (224, 122, 40)
YELLOW = (240, 200, 80)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def serif_b(s):
    return ImageFont.truetype(FDIR + "DejaVuSerif-Bold.ttf", s)


def sans(s):
    return ImageFont.truetype(FDIR + "DejaVuSans.ttf", s)


def sans_b(s):
    return ImageFont.truetype(FDIR + "DejaVuSans-Bold.ttf", s)


def mono(s):
    return ImageFont.truetype(FDIR + "DejaVuSansMono.ttf", s)


def wrap_text(d, text, font, width):
    """Greedy word wrap; returns list of lines fitting width px."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, font, fill, width, leading=None):
    """Draw wrapped text; returns y just below the last line."""
    if leading is None:
        leading = int(font.size * 1.22)
    for line in wrap_text(d, text, font, width):
        d.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def text_h(d, text, font, width, leading=None):
    if leading is None:
        leading = int(font.size * 1.22)
    return len(wrap_text(d, text, font, width)) * leading


def badge(d, x, y, text, fill=RED, size=11):
    f = sans_b(size)
    tw = d.textlength(text, font=f)
    pad = 6
    d.rounded_rectangle([x, y, x + tw + pad * 2, y + size + 8],
                        radius=3, fill=fill)
    d.text((x + pad, y + 3), text, font=f, fill=WHITE)
    return tw + pad * 2


def num_badge(d, x, y, n, r=11, fill=RED):
    d.ellipse([x, y, x + r * 2, y + r * 2], fill=fill)
    f = sans_b(13)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((x + r - tw / 2, y + r - 7), t, font=f, fill=WHITE)


# ---------------------------------------------------------------- data
TIMELINE = ("FRIDAY, UTC  \u2014  04:30 RBI hikes to 6.00%  \u00b7  06:30 KOSPI closes "
            "\u22125.01%  \u00b7  13:30 US payrolls \u22126,000  \u00b7  19:30 Tunisia boat: "
            "23 dead  \u00b7  21:00 Nvidia closes \u22127.8%")

NUMBERS = [
    ("13", "mourned in Kyiv"),
    ("\u22125.01%", "Seoul's KOSPI, one day"),
    ("\u22126,000", "US jobs in November"),
    ("6.00%", "India repo rate, +0.5 pt"),
    ("62", "Papua riot dead, police say"),
    ("23", "dead as boat sinks off Tunisia"),
    ("41.7\u00b0C", "Sydney's west, heatwave peak"),
]

LEADS = [
    dict(n=1, kicker="KYIV \u00b7 UKRAINE", head="KYIV MOURNS",
         body=("Day of Mourning in Kyiv for 13 civilians killed in Russian "
               "strikes on 2\u20133 Dec (toll later 14); flags at half-mast; "
               "fresh missiles hit again Friday evening."),
         why="Third straight day of daylight attacks.",
         src="Kyiv city admin \u00b7 Reuters", badge="OFFICIAL",
         scene="kyiv"),
    dict(n=2, kicker="MARKETS \u00b7 ASIA TO WALL STREET", head="AI-STOCK ROUT",
         body=("KOSPI drops 5.01% to 5,241.55 after a WSJ report that "
               "OpenAI's annualised revenue stalled near $50bn, ~20% below "
               "target; Nikkei \u22122.7%; Nvidia \u22127.8% at the close."),
         why="One report shook markets on three continents.",
         src="Korea Exchange \u00b7 WSJ \u00b7 Reuters", badge="CONFIRMED",
         scene="rout"),
    dict(n=3, kicker="GULF \u00b7 STRAIT OF HORMUZ", head="F-16 DOWN OVER HORMUZ",
         body=("US F-16 downed over the Strait of Hormuz; pilot picked up by "
               "an unmanned drone boat; Trump said the jet \u201cmay have "
               "been hit\u201d; cause unconfirmed."),
         why="First US jet lost over the strait.",
         src="CBS \u00b7 AP \u00b7 Reuters", badge="REPORTED",
         scene="f16"),
]

MIDS = [
    dict(n=4, kicker="TUNISIA \u00b7 MIGRATION", head="Boat sinks off Tunisia: 23 dead",
         body=("Boat left Maloulch near Mahdia bound for Italy; 4 children "
               "among the dead; 14 rescued."),
         why="Deadliest crossing in months.",
         src="Reuters \u00b7 AFP", badge="CONFIRMED", scene="tunisia"),
    dict(n=5, kicker="INDONESIA \u00b7 PAPUA", head="Papua riots killed 62, police say",
         body=("Toll given Friday in Jayapura; 39 dead in Wamena; 69 hurt, "
               "11,111 displaced."),
         why="Worst highland unrest in years.",
         src="Indonesian police \u00b7 AP", badge="OFFICIAL", scene="papua"),
    dict(n=6, kicker="UNITED STATES \u00b7 JOBS", head="US payrolls shrink by 6,000",
         body=("Economists expected about +86,000; jobless rate dipped "
               "to 4.0%."),
         why="First monthly fall since Covid.",
         src="BLS \u00b7 Reuters", badge="OFFICIAL", scene="jobs"),
    dict(n=7, kicker="INDIA \u00b7 ECONOMY", head="India lifts key rate to 6%",
         body=("RBI raised repo from 5.50% to 6.00%, twice the expected "
               "move, as inflation runs above 6%."),
         why="A hike markets did not expect.",
         src="RBI \u00b7 Reuters", badge="OFFICIAL", scene="rbi"),
    dict(n=8, kicker="IRAN \u00b7 STRAIT OF HORMUZ", head="Guards say 3 tankers hit sea mines",
         body=("No ship named, no independent verification; a US official "
               "called a similar claim false."),
         why="Could move oil if proven.",
         src="IRGC via Reuters", badge="CLAIM", scene="tankers"),
    dict(n=9, kicker="USA \u00b7 JUSTICE", head="Bolton gets 6 months for notes",
         body=("Trump's ex-security adviser also fined $2.25m for "
               "classified notes."),
         why="Ex-aide jailed over secrets.",
         src="CNN \u00b7 NPR", badge="CONFIRMED", scene="bolton"),
    dict(n=10, kicker="S. KOREA \u00b7 COURTS", head="Yoon's term cut to 23 years",
         body=("Seoul High Court reduced the ex-president's 30-year "
               "sentence in the drone case."),
         why="Rare cut on appeal.",
         src="Yonhap \u00b7 Reuters", badge="OFFICIAL", scene="yoon"),
    dict(n=11, kicker="RUSSIA \u00b7 NUCLEAR", head="Blast at Sarov institute kills 5",
         body=("Blast at the weapons research centre; officials report "
               "no radiation leak."),
         why="Accident at Russia's bomb heart.",
         src="NBC \u00b7 Reuters", badge="REPORTED", scene="sarov"),
    dict(n=12, kicker="AUSTRALIA \u00b7 WEATHER", head="Sydney tops 41\u00b0C in heatwave",
         body=("Western Sydney 41.7\u00b0C; total fire bans declared."),
         why="Records fall before summer.",
         src="BoM \u00b7 Reuters", badge="CONFIRMED", scene="sydney"),
    dict(n=13, kicker="ITALY \u00b7 LABOUR", head="24-hour strike hits Italy's transport",
         body=("Grassroots unions' general strike; air and motorway staff "
               "also called out."),
         why="Trains and buses stopped nationwide.",
         src="ENAC \u00b7 Reuters", badge="CONFIRMED", scene="italy"),
    dict(n=14, kicker="URUGUAY \u00b7 MERCOSUR", head="Milei takes Mercosur helm",
         body=("At the Montevideo summit, Lula spoke of a \u201cred line\u201d as "
               "Argentina took the bloc's chair."),
         why="The bloc's balance shifts south.",
         src="Reuters \u00b7 Mercopress", badge="CONFIRMED", scene="mercosur"),
    dict(n=15, kicker="LEBANON \u00b7 BEIRUT", head="\u201cDay of rage\u201d ends in 13 arrests",
         body=("Supporters clashed with troops in Beirut; the army said "
               "it arrested 13 people."),
         why="Calmed after troops moved in.",
         src="Lebanese army \u00b7 AFP", badge="OFFICIAL", scene="beirut"),
]

ALSO = [
    (16, "Ukraine says it struck a Russian explosives plant", "Kyiv"),
    (17, "Paris: European leaders meet on Russia's shadow fleet", "Gov.UK"),
    (18, "Gaza: hospitals run out of oxygen", "QNA"),
    (19, "Myanmar: monks march against ICJ Rohingya ruling", "AP"),
    (20, "Hong Kong: life terms for 3 over Abby Choi's murder", "Fed. Court"),
    (21, "Japan: Kobe court recognises a foreign same-sex marriage", "AP"),
    (22, "USA: report says China-linked hackers used AI on CIA, FBI", "Reuters"),
    (23, "USA: judge rules against detaining legal-status refugees", "Reuters"),
    (24, "USA: top court won't halt Hasan execution", "Reuters"),
    (25, "Chess: Sindarov leads 5\u00bd\u20133\u00bd in Geneva", "FIDE"),
    (26, "Syria: Israel says it killed 6 gunmen", "IDF"),
    (27, "Gaza: girl, 3, killed by Israeli fire", "QNA"),
    (28, "DR Congo: army says drones killed 12", "FARDC"),
    (29, "Canada: adds 23,900 jobs; jobless 6.4%", "StatCan"),
    (30, "Arizona: Trump opens site of TSMC's 5th fab", "Reuters"),
    (31, "Markets: Bitcoin slides to a two-year low", "Reuters"),
    (32, "France: police arrest Swedish writer Andreas Malm", "Reuters"),
    (33, "Spain: capsized diesel tanker towed in to remove fuel", "Reuters"),
    (34, "Cricket: Italy beat Nepal in debut ODI", "ICC"),
    (35, "Space: Falcon 9 lifts CHORUS radar sats", "Spaceflight Now"),
    (36, "Faith: Hanukkah's first candle lit at sundown", "Hebcal"),
    (37, "OECD lifts 2026 world growth view to 3.2%", "OECD"),
    (38, "Riyadh: Saudis down Houthi missile late Friday", "Reuters"),
    (39, "Tehran: Pakistan offers to host US\u2013Iran talks", "Reuters"),
    (40, "Shiveluch volcano erupts, ash 10 km high", "KVERT"),
]

DATE_CHECK = ("DATE CHECK \u2014 NOT 4 DECEMBER, SO LEFT OUT: Kim Jong Un's return "
              "to Pyongyang (21:00 UTC 3 Dec) \u00b7 Kyiv Oasis mall strike "
              "(3 Dec) \u00b7 Sverdlov plant hit (23:23 UTC 3 Dec) \u00b7 Reagan "
              "Forum speech & Hasan execution (5 Dec). Kyiv toll: 13 announced, "
              "later updated to 14.")

LEGEND = ("OFFICIAL  authority's own word   \u00b7   CONFIRMED  2+ outlets   "
          "\u00b7   REPORTED  one outlet's figures   \u00b7   CLAIM  one side, "
          "unverified")
FOOTER = ("Times UTC  \u00b7  Drawings are illustrations, not photos  \u00b7  "
          "40 dated stories  \u00b7  6 continents")


# ---------------------------------------------------------------- scenes
# Each scene draws a small flat picture inside box (x, y, w, h).


def _sky(d, x, y, w, h, top, bot):
    d.rectangle([x, y, x + w, y + h], fill=top)
    d.rectangle([x, y + h // 2, x + w, y + h], fill=bot)


def scene_kyiv(d, x, y, w, h):
    _sky(d, x, y, w, h, (24, 32, 64), (52, 58, 96))
    for sx, sy in [(x + 12, y + 10), (x + w - 26, y + 16), (x + w // 2, y + 7)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=YELLOW)
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(16, 20, 40))
    for bx, bh in [(x + 6, 14), (x + 34, 22), (x + 70, 18), (x + 102, 24),
                   (x + 138, 16), (x + 168, 21), (x + 200, 19)]:
        d.rectangle([bx, y + h - 26 - bh, bx + 24, y + h - 26], fill=(10, 14, 30))
        for wy in range(4, bh - 4, 10):
            d.rectangle([bx + 5, y + h - 26 - bh + wy, bx + 9,
                         y + h - 22 - bh + wy], fill=(240, 200, 90))
    px = x + w - 62
    d.rectangle([px, y + 12, px + 3, y + 44], fill=(220, 220, 210))
    d.polygon([(px + 3, y + 14), (px + 32, y + 20), (px + 3, y + 26)],
              fill=(70, 130, 200))
    d.polygon([(px + 3, y + 26), (px + 32, y + 32), (px + 3, y + 38)],
              fill=(240, 200, 60))
    for cx in range(x + 16, x + w - 40, 26):
        d.rectangle([cx, y + h - 12, cx + 4, y + h - 4], fill=(230, 220, 200))
        d.ellipse([cx - 1, y + h - 17, cx + 5, y + h - 11], fill=(250, 210, 90))


def scene_rout(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(244, 238, 228))
    d.line([x + 8, y + h - 12, x + w - 8, y + h - 12], fill=GREY, width=1)
    d.line([x + 8, y + 10, x + 8, y + h - 12], fill=GREY, width=1)
    pts_k = [(x + 12, y + 16), (x + 70, y + 26), (x + 130, y + 22),
             (x + 185, y + 44), (x + w - 12, y + 62)]
    pts_n = [(x + 12, y + 24), (x + 70, y + 30), (x + 130, y + 40),
             (x + 185, y + 52), (x + w - 12, y + 66)]
    pts_j = [(x + 12, y + 34), (x + 70, y + 46), (x + 130, y + 50),
             (x + 185, y + 62), (x + w - 12, y + 74)]
    d.line(pts_k, fill=RED, width=3)
    d.line(pts_n, fill=(30, 60, 140), width=3)
    d.line(pts_j, fill=(140, 90, 10), width=3)
    f = sans_b(11)
    d.text((x + 14, y + 4), "KOSPI", font=f, fill=RED)
    d.text((x + 100, y + 26), "NASDAQ", font=f, fill=(30, 60, 140))
    d.text((x + 150, y + 52), "NIKKEI", font=f, fill=(140, 90, 10))
    for px, py in pts_k:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)


def scene_f16(d, x, y, w, h):
    _sky(d, x, y, w, h, SKY, SEA)
    d.ellipse([x + w - 34, y + 8, x + w - 10, y + 32], fill=(250, 220, 110))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(40, 90, 130))
    for wx in range(0, w, 26):
        d.arc([x + wx, y + h - 22, x + wx + 22, y + h - 6],
              start=200, end=340, fill=(120, 180, 210), width=2)
    cx, cy = x + w // 2 - 30, y + 22
    d.polygon([(cx, cy + 8), (cx + 62, cy + 8), (cx + 74, cy + 12),
               (cx + 62, cy + 16), (cx, cy + 16)], fill=(60, 70, 80))
    d.polygon([(cx + 20, cy + 8), (cx + 30, cy - 8), (cx + 40, cy + 8)],
              fill=(60, 70, 80))
    d.polygon([(cx + 24, cy + 16), (cx + 34, cy + 30), (cx + 42, cy + 16)],
              fill=(60, 70, 80))
    bx, by = x + w - 78, y + h - 40
    d.rectangle([bx, by, bx + 44, by + 10], fill=(90, 100, 110))
    d.rectangle([bx + 10, by - 8, bx + 18, by], fill=(90, 100, 110))
    d.ellipse([bx + 30, by - 5, bx + 38, by + 3], fill=(200, 60, 60))


def scene_tunisia(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 40, 80), (60, 70, 120))
    d.ellipse([x + w - 30, y + 6, x + w - 12, y + 24], fill=(235, 225, 200))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(24, 52, 92))
    for wx in range(0, w, 30):
        d.arc([x + wx, y + h - 26, x + wx + 26, y + h - 10],
              start=200, end=340, fill=(120, 170, 210), width=2)
    bx, by = x + w // 2 - 34, y + h - 34
    d.polygon([(bx, by + 16), (bx + 68, by + 16), (bx + 58, by + 30),
               (bx + 10, by + 30)], fill=(120, 80, 50))
    d.line([bx + 34, by - 8, bx + 34, by + 16], fill=(90, 60, 40), width=2)
    d.polygon([(bx + 34, by - 8), (bx + 56, by + 10), (bx + 34, by + 14)],
              fill=(220, 220, 210))
    d.ellipse([x + 14, y + h - 24, x + 30, y + h - 8], outline=(240, 90, 60),
              width=4)
    d.ellipse([x + 19, y + h - 19, x + 25, y + h - 13], outline=(240, 90, 60),
              width=2)


def scene_papua(d, x, y, w, h):
    _sky(d, x, y, w, h, SKY, (200, 225, 190))
    d.polygon([(x, y + h), (x + w // 3, y + 8), (x + 2 * w // 3, y + h)],
              fill=GREEN_LT)
    d.polygon([(x + w // 2, y + h), (x + w - 20, y + 20), (x + w, y + h)],
              fill=GREEN)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(110, 140, 80))
    for hx, hw, hc in [(x + 10, 34, (200, 120, 70)), (x + 58, 28, (170, 90, 60)),
                       (x + 104, 36, (200, 120, 70)), (x + 152, 30, (150, 80, 55))]:
        d.polygon([(hx, y + h - 22), (hx + hw // 2, y + h - 44),
                   (hx + hw, y + h - 22)], fill=RED_DK)
        d.rectangle([hx + 3, y + h - 22, hx + hw - 3, y + h - 8], fill=hc)
        d.rectangle([hx + hw // 2 - 3, y + h - 16, hx + hw // 2 + 3, y + h - 8],
                    fill=(60, 40, 30))


def scene_jobs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(244, 238, 228))
    base = y + h - 14
    d.line([x + 8, base, x + w - 8, base], fill=INK, width=2)
    vals = [14, 18, 16, 22, 10]
    bw = (w - 24) // 5
    for i, v in enumerate(vals):
        bx = x + 12 + i * bw
        col = RED if i == 4 else (40, 90, 140)
        d.rectangle([bx, base - v, bx + bw - 6, base], fill=col)
    f = sans_b(11)
    d.text((x + 12, y + 4), "+86k expected", font=f, fill=GREY)
    d.text((x + w - 62, y + 4), "\u22126k", font=f, fill=RED)


def scene_rbi(d, x, y, w, h):
    _sky(d, x, y, w, h, SKY, (225, 232, 222))
    bx, by = x + w // 2 - 52, y + 6
    d.polygon([(bx - 6, by + 10), (bx + 48, by - 4), (bx + 102, by + 10)],
              fill=(200, 60, 60))
    d.rectangle([bx, by + 10, bx + 96, by + 34], fill=(235, 225, 205))
    for cx in range(bx + 8, bx + 92, 20):
        d.rectangle([cx, by + 14, cx + 8, by + 34], fill=(250, 244, 228))
    d.rectangle([bx - 8, by + 34, bx + 104, by + 38], fill=(90, 90, 90))
    d.line([x + 16, y + h - 10, x + w - 70, y + 18], fill=RED, width=4)
    d.polygon([(x + w - 72, y + 12), (x + w - 56, y + 20), (x + w - 72, y + 28)],
              fill=RED)
    f = sans_b(12)
    d.text((x + 8, y + 4), "6.00%", font=f, fill=RED)


def scene_tankers(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 170, 185), (120, 145, 165))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(70, 95, 115))
    for tx, tw in [(x + 8, 62), (x + 84, 54), (x + 150, 58)]:
        d.rectangle([tx, y + h - 36, tx + tw, y + h - 24], fill=(40, 50, 60))
        d.rectangle([tx + tw // 3, y + h - 44, tx + tw // 3 + 8, y + h - 36],
                    fill=(40, 50, 60))
    mx, my = x + w - 26, y + h - 40
    d.ellipse([mx, my, mx + 12, my + 12], fill=(30, 30, 30))
    for dx, dy in [(-6, -6), (6, -6), (-6, 6), (6, 6), (0, -8), (0, 8)]:
        d.line([mx + 6 + dx, my + 6 + dy, mx + 6, my + 6], fill=(30, 30, 30),
               width=2)
    d.ellipse([mx - 2, my - 2, mx + 14, my + 14], outline=RED, width=2)


def scene_bolton(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 220))
    bx, by = x + w // 2 - 46, y + h - 32
    d.rectangle([bx - 6, by + 24, bx + 92, by + 30], fill=(90, 90, 90))
    d.rectangle([bx, by + 6, bx + 80, by + 26], fill=(225, 215, 195))
    for cx in range(bx + 6, bx + 76, 18):
        d.rectangle([cx, by + 10, cx + 7, by + 24], fill=(245, 240, 228))
    d.polygon([(bx - 4, by + 8), (bx + 40, by - 8), (bx + 84, by + 8)],
              fill=(180, 50, 50))
    gx, gy = x + 14, y + 10
    d.line([gx + 14, gy, gx + 14, gy + 26], fill=(80, 70, 60), width=2)
    d.line([gx, gy + 4, gx + 28, gy + 4], fill=(80, 70, 60), width=2)
    d.ellipse([gx - 2, gy + 22, gx + 8, gy + 30], fill=(200, 170, 60))
    d.ellipse([gx + 20, gy + 22, gx + 30, gy + 30], fill=(200, 170, 60))


def scene_yoon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 220))
    cx, cy = x + w // 2, y + 12
    d.line([cx, cy, cx, cy + 30], fill=(90, 80, 70), width=3)
    d.line([cx - 34, cy + 6, cx + 34, cy + 6], fill=(90, 80, 70), width=2)
    d.line([cx - 34, cy + 6, cx - 34, cy + 26], fill=(90, 80, 70), width=2)
    d.line([cx + 34, cy + 6, cx + 34, cy + 26], fill=(90, 80, 70), width=2)
    d.ellipse([cx - 46, cy + 24, cx - 22, cy + 32], fill=(200, 170, 60))
    d.ellipse([cx + 22, cy + 24, cx + 46, cy + 32], fill=(200, 170, 60))
    d.rectangle([cx - 8, y + h - 12, cx + 8, y + h - 4], fill=(90, 80, 70))
    f = sans_b(16)
    d.text((x + 10, y + h - 34), "30 \u2192 23", font=f, fill=RED)
    d.text((x + w - 92, y + h - 34), "YEARS", font=f, fill=INK)


def scene_sarov(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 205, 200), (170, 175, 170))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 110, 105))
    for fx, fh in [(x + 10, 16), (x + 60, 22), (x + 120, 18), (x + 168, 12)]:
        d.rectangle([fx, y + h - 12 - fh, fx + 34, y + h - 12], fill=(90, 90, 88))
        d.rectangle([fx + 12, y + h - 12 - fh - 6, fx + 20,
                     y + h - 12 - fh], fill=(70, 70, 68))
    cx, cy = x + w // 2 + 20, y + 16
    d.ellipse([cx - 12, cy - 8, cx + 18, cy + 18], fill=(230, 200, 120))
    d.ellipse([cx + 4, cy - 16, cx + 30, cy + 8], fill=(220, 190, 110))
    d.ellipse([cx + 18, cy - 4, cx + 40, cy + 20], fill=(240, 210, 130))
    f = sans_b(11)
    d.text((x + 8, y + 4), "NO LEAK", font=f, fill=(40, 90, 40))


def scene_sydney(d, x, y, w, h):
    _sky(d, x, y, w, h, (250, 220, 150), (235, 190, 110))
    d.ellipse([x + w - 52, y + 4, x + w - 10, y + 42], fill=(240, 130, 30))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(200, 150, 80))
    for gx in range(x + 8, x + w - 30, 34):
        d.polygon([(gx, y + h - 20), (gx + 8, y + h - 34),
                   (gx + 16, y + h - 20)], fill=(170, 120, 60))
    tx, ty = x + 14, y + 6
    d.rectangle([tx, ty, tx + 8, ty + 26], fill=(255, 255, 255))
    d.rectangle([tx, ty, tx + 8, ty + 18], fill=RED)
    d.ellipse([tx - 2, ty + 24, tx + 10, ty + 36], fill=RED)
    f = sans_b(13)
    d.text((x + 34, y + 12), "41.7\u00b0C", font=f, fill=RED_DK)


def scene_italy(d, x, y, w, h):
    _sky(d, x, y, w, h, SKY, (205, 225, 225))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(120, 120, 118))
    d.line([x + 6, y + h - 12, x + w - 6, y + h - 12], fill=(70, 70, 70),
           width=2)
    tx, ty = x + w // 2 - 52, y + 8
    d.rounded_rectangle([tx, ty, tx + 104, ty + 32], radius=6,
                        fill=(30, 90, 160))
    d.rectangle([tx + 8, ty + 6, tx + 44, ty + 18], fill=(200, 225, 245))
    d.rectangle([tx + 52, ty + 6, tx + 88, ty + 18], fill=(200, 225, 245))
    d.ellipse([tx + 16, ty + 24, tx + 30, ty + 32], fill=(40, 40, 40))
    d.ellipse([tx + 74, ty + 24, tx + 88, ty + 32], fill=(40, 40, 40))
    d.line([tx - 4, ty + 36, tx + 108, ty + 4], fill=RED, width=5)
    f = sans_b(12)
    d.text((x + 8, y + h - 34), "SCIOPERO", font=f, fill=RED_DK)


def scene_mercosur(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 220))
    d.rectangle([x + 10, y + h - 26, x + w - 10, y + h - 14],
                fill=(120, 85, 50))
    for fx, col in [(x + 22, (120, 180, 230)), (x + 62, (240, 240, 240)),
                    (x + 102, (120, 200, 130)), (x + 142, (230, 200, 80))]:
        d.rectangle([fx, y + 12, fx + 4, y + h - 26], fill=(90, 80, 70))
        d.rectangle([fx - 2, y + 14, fx + 22, y + 34], fill=col)
    d.ellipse([x + w // 2 - 8, y + h - 36, x + w // 2 + 8, y + h - 22],
              fill=(200, 170, 60))
    d.rectangle([x + w // 2 - 2, y + h - 44, x + w // 2 + 2, y + h - 36],
                fill=(90, 70, 50))


def scene_beirut(d, x, y, w, h):
    _sky(d, x, y, w, h, (210, 200, 185), (190, 175, 155))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(140, 130, 115))
    for sx in range(x + 12, x + w // 2 - 6, 22):
        d.ellipse([sx, y + h - 36, sx + 10, y + h - 26], fill=(60, 55, 50))
        d.polygon([(sx - 2, y + h - 26), (sx + 12, y + h - 26),
                   (sx + 8, y + h - 6), (sx + 2, y + h - 6)],
                  fill=(60, 55, 50))
        d.line([sx + 8, y + h - 24, sx + 20, y + h - 34], fill=(60, 55, 50),
               width=2)
    for sx in range(x + w // 2 + 8, x + w - 10, 24):
        d.rounded_rectangle([sx, y + h - 32, sx + 18, y + h - 6], radius=4,
                            fill=(50, 60, 90))
        d.ellipse([sx + 4, y + h - 40, sx + 14, y + h - 30], fill=(70, 80, 110))
    f = sans_b(12)
    d.text((x + w - 44, y + 6), "13", font=f, fill=RED_DK)


SCENES = {
    "kyiv": scene_kyiv, "rout": scene_rout, "f16": scene_f16,
    "tunisia": scene_tunisia, "papua": scene_papua, "jobs": scene_jobs,
    "rbi": scene_rbi, "tankers": scene_tankers, "bolton": scene_bolton,
    "yoon": scene_yoon, "sarov": scene_sarov, "sydney": scene_sydney,
    "italy": scene_italy, "mercosur": scene_mercosur, "beirut": scene_beirut,
}


# ---------------------------------------------------------------- layout
MARGIN = 8
MH, TL_H, NUM_H = 60, 15, 32
LEAD_H, MID_H = 206, 166
MAP_H, ALSO_H, DC_H, FT_H = 56, 100, 24, 20


def fit_one_line(d, text, font, width):
    if d.textlength(text, font=font) <= width:
        return text
    while text and d.textlength(text + "\u2026", font=font) > width:
        text = text[:-1]
    return text + "\u2026"


def draw_wrapped_max(d, x, y, text, font, fill, width, max_lines,
                     leading=None):
    if leading is None:
        leading = int(font.size * 1.22)
    lines = wrap_text(d, text, font, width)[:max_lines]
    for i, line in enumerate(lines):
        if i == max_lines - 1 and len(wrap_text(d, text, font, width)) > max_lines:
            line = fit_one_line(d, line, font, width)
        d.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def draw_masthead(d, y):
    d.rectangle([0, 0, W, y + MH], fill=NAVY)
    d.text((MARGIN, y + 4), "THE WORLD IN ONE DAY \u00b7 ONE DAY \u00b7 ONE PAGE",
           font=sans_b(11), fill=(150, 175, 205))
    d.text((MARGIN, y + 16), "Friday 4 December 2026", font=serif_b(30),
           fill=WHITE)
    d.text((MARGIN, y + 48),
           "Kyiv mourns 13 \u00b7 AI-stock rout from Seoul to Wall Street \u00b7 "
           "F-16 down over Hormuz",
           font=sans(12), fill=(210, 220, 235))
    right = ("40 STORIES \u00b7 6 CONTINENTS \u00b7 15 PICTURED\n"
             "ALL DATED 4 DEC \u00b7 TIMES UTC")
    f = sans_b(10)
    for i, line in enumerate(right.split("\n")):
        tw = d.textlength(line, font=f)
        d.text((W - MARGIN - tw, y + 8 + i * 13), line, font=f,
               fill=(150, 175, 205))
    return y + MH


def draw_timeline(d, y):
    d.rectangle([0, y, W, y + TL_H], fill=TEAL)
    f = sans_b(11)
    tw = d.textlength(TIMELINE, font=f)
    d.text(((W - tw) / 2, y + 2), TIMELINE, font=f, fill=WHITE)
    return y + TL_H


def draw_numbers(d, y):
    d.rectangle([0, y, W, y + NUM_H], fill=(235, 228, 210))
    x0, gap = MARGIN, 4
    bw = (W - 2 * MARGIN - gap * (len(NUMBERS) - 1)) // len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        x = x0 + i * (bw + gap)
        d.rectangle([x, y + 3, x + bw, y + NUM_H - 3], fill=WHITE,
                    outline=(200, 190, 170))
        f1, f2 = sans_b(15), sans(9)
        tw = d.textlength(num, font=f1)
        d.text((x + (bw - tw) / 2, y + 4), num, font=f1, fill=RED_DK)
        tw = d.textlength(label, font=f2)
        d.text((x + (bw - tw) / 2, y + 20), label, font=f2, fill=INK)
    return y + NUM_H


def draw_lead(d, x, y, w, h, lead):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=(200, 190, 170))
    SCENES[lead["scene"]](d, x + 1, y + 1, w - 2, 52)
    num_badge(d, x + 8, y + 8, lead["n"], r=11, fill=RED)
    tx = x + 10
    ty = y + 58
    d.text((tx, ty), lead["kicker"], font=sans_b(10), fill=RED_DK)
    ty += 14
    ty = draw_wrapped_max(d, tx, ty, lead["head"], serif_b(22), INK, w - 20, 1,
                          leading=26)
    ty = draw_wrapped_max(d, tx, ty, lead["body"], sans(14), INK, w - 20, 4,
                          leading=17)
    why = "WHY: " + lead["why"]
    d.text((tx, y + h - 26), fit_one_line(d, why, sans_b(9), w - 20),
           font=sans_b(9), fill=(40, 60, 90))
    src = "Fri 4 Dec \u00b7 " + lead["src"]
    d.text((tx, y + h - 13), fit_one_line(d, src, sans(9), w - 90),
           font=sans(9), fill=GREY)
    badge(d, x + w - 78, y + h - 15, lead["badge"], fill=TEAL, size=9)
    return y + h


def draw_mid(d, x, y, w, h, mid):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=(200, 190, 170))
    SCENES[mid["scene"]](d, x + 1, y + 1, w - 2, 44)
    num_badge(d, x + 6, y + 6, mid["n"], r=10, fill=RED)
    tx = x + 8
    ty = y + 48
    d.text((tx, ty), mid["kicker"], font=sans_b(9), fill=RED_DK)
    ty += 12
    ty = draw_wrapped_max(d, tx, ty, mid["head"], sans_b(16), INK, w - 16, 2,
                          leading=18)
    ty = draw_wrapped_max(d, tx, ty, mid["body"], sans(13), INK, w - 16, 3,
                          leading=15)
    why = "WHY: " + mid["why"]
    d.text((tx, y + h - 25), fit_one_line(d, why, sans_b(9), w - 16),
           font=sans_b(9), fill=(40, 60, 90))
    src = "Fri 4 Dec \u00b7 " + mid["src"]
    d.text((tx, y + h - 13), fit_one_line(d, src, sans(9), w - 76),
           font=sans(9), fill=GREY)
    badge(d, x + w - 68, y + h - 15, mid["badge"], fill=TEAL, size=9)
    return y + h


def draw_map(d, y):
    d.rectangle([0, y, W, y + MAP_H], fill=(222, 234, 240))
    d.text((MARGIN, y + 4), "WHERE IT HAPPENED \u00b7 PINS 1\u201315",
           font=sans_b(11), fill=NAVY)
    d.text((W - MARGIN - 150, y + 4), "RED PINS = LEAD STORIES",
           font=sans_b(9), fill=RED_DK)
    my = y + 18
    mh = MAP_H - 22
    # rough continents as flat blobs
    d.ellipse([60, my + 4, 200, my + mh - 4], fill=LAND_DK)      # N America
    d.ellipse([205, my + mh - 20, 258, my + mh - 2], fill=LAND_DK)  # S America
    d.ellipse([440, my + mh - 22, 498, my + mh - 2], fill=LAND_DK)  # Africa
    d.ellipse([480, my + 2, 645, my + mh - 10], fill=LAND_DK)    # Eurasia
    d.ellipse([800, my + mh - 20, 880, my + mh - 4], fill=LAND_DK)  # Australia
    pins = [(505, 12), (618, 18), (528, 20), (452, 28), (828, 24),
            (118, 16), (578, 24), (550, 30), (108, 24), (632, 28),
            (560, 10), (845, 28), (478, 22), (238, 26), (492, 28)]
    for i, (px, py) in enumerate(pins, start=1):
        col = RED if i <= 3 else NAVY
        cx, cy = MARGIN + px, my + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=col)
        f = sans_b(8)
        t = str(i)
        tw = d.textlength(t, font=f)
        d.text((cx - tw / 2, cy - 4), t, font=f, fill=WHITE)
    return y + MAP_H


def draw_also(d, y):
    d.rectangle([0, y, W, y + ALSO_H], fill=NAVY_DARK)
    d.text((MARGIN, y + 4), "ALSO ON FRIDAY 4 DECEMBER",
           font=sans_b(12), fill=GOLD)
    cols, gap = 4, 10
    cw = (W - 2 * MARGIN - gap * (cols - 1)) // cols
    rows = (len(ALSO) + cols - 1) // cols
    f = sans(11)
    for idx, (n, text, outlet) in enumerate(ALSO):
        c, r = idx % cols, idx // cols
        x = MARGIN + c * (cw + gap)
        yy = y + 20 + r * 11
        if yy + 10 > y + ALSO_H:
            break
        item = f"{n}. {text}"
        d.text((x, yy), fit_one_line(d, item, f, cw - 52), font=f, fill=WHITE)
        ow = d.textlength(outlet, font=f)
        d.text((x + cw - ow, yy), outlet, font=f, fill=(150, 175, 205))
    return y + ALSO_H


def draw_datecheck(d, y):
    d.rectangle([MARGIN, y, W - MARGIN, y + DC_H], outline=RED, width=2,
                fill=(255, 244, 240))
    draw_wrapped(d, MARGIN + 6, y + 2, DATE_CHECK, sans_b(10), RED_DK,
                 W - 2 * MARGIN - 12, leading=11)
    return y + DC_H


def draw_footer(d, y):
    d.text((MARGIN, y + 1), LEGEND, font=sans(9), fill=GREY)
    d.text((MARGIN, y + 11), FOOTER, font=sans(9), fill=GREY)
    return y + FT_H


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    y = 0
    y = draw_masthead(d, y)
    y = draw_timeline(d, y)
    y = draw_numbers(d, y)
    # leads row
    gap = 6
    lw = (W - 2 * MARGIN - gap * 2) // 3
    for i, lead in enumerate(LEADS):
        draw_lead(d, MARGIN + i * (lw + gap), y, lw, LEAD_H, lead)
    y += LEAD_H
    # mid grid 4 x 3
    mw = (W - 2 * MARGIN - gap * 3) // 4
    for r in range(3):
        for c in range(4):
            mid = MIDS[r * 4 + c]
            draw_mid(d, MARGIN + c * (mw + gap), y, mw, MID_H, mid)
        y += MID_H + (gap if r < 2 else 0)
    y = draw_map(d, y)
    y = draw_also(d, y)
    y = draw_datecheck(d, y)
    y = draw_footer(d, y)
    print("rendered height used:", y, "of", H)
    return img


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img = render()
    img.save(out, optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")
