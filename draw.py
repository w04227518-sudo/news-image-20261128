#!/usr/bin/env python3
"""Draw the news-image-20261128 front page: one day of world news,
Saturday 28 November 2026. Deterministic, no network, PIL only.
Writes entry.png (1024x1024) next to this file."""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

CREAM = (247, 243, 232)
PAPER = (250, 247, 238)
INK = (24, 24, 24)
RED = (158, 24, 24)
DARKRED = (120, 16, 16)
BLACK = (16, 16, 16)
GREY = (90, 88, 82)
LIGHT = (232, 226, 210)
TAN = (222, 210, 182)

REGIONS = [
    ("N AMERICA", (158, 24, 24), 6),
    ("EUROPE", (31, 78, 121), 9),
    ("MID EAST", (122, 122, 0), 8),
    ("ASIA-PAC", (46, 125, 50), 8),
    ("AFRICA", (123, 31, 162), 3),
    ("LATIN AM", (198, 105, 0), 3),
    ("BUSINESS", (85, 85, 85), 2),
    ("TECH", (0, 121, 107), 1),
    ("SPORT", (109, 76, 65), 3),
]
RCOL = {name: col for name, col, _ in REGIONS}


def font(name, size):
    paths = {
        "serif_b": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "sans_b": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    }
    try:
        return ImageFont.truetype(paths[name], size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    lh = leading or int(fnt.size * 1.28)
    for ln in wrap(draw, text, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def headline(draw, x, y, text, size, max_w, fill=INK):
    f = font("sans_b", size)
    while draw.textlength(text, font=f) > max_w and size > 11:
        size -= 1
        f = font("sans_b", size)
    draw.text((x, y), text, font=f, fill=fill)
    return y + int(size * 1.15)


def tag(draw, x, y, text, col):
    f = font("sans_b", 11)
    w = int(draw.textlength(text, font=f)) + 10
    draw.rectangle([x, y, x + w, y + 16], fill=col)
    draw.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- data
LEADS = [
    {
        "kicker": "TAIPEI", "badge": "C", "col": RCOL["ASIA-PAC"],
        "art": "ballot",
        "head": "Taiwan votes as China",
        "head2": "sends warplanes",
        "body": "Voters pick mayors and county chiefs as Beijing surges jets around the island on polling day.",
        "why": "A gauge of mood before the 2028 presidential race.",
        "src": "Sources: Reuters",
    },
    {
        "kicker": "GAZA CITY", "badge": "C", "col": RCOL["MID EAST"],
        "art": "clinic",
        "head": "Israeli strike kills 2",
        "head2": "MSF guards at clinic",
        "body": "MSF says two watchmen died in a strike on a Gaza clinic; Israel says both were Hamas.",
        "why": "17 MSF staff now killed since Oct 2023, the charity says.",
        "src": "Sources: AP \u00b7 ABC News",
    },
    {
        "kicker": "WASHINGTON", "badge": "C", "col": RCOL["N AMERICA"],
        "art": "storm",
        "head": "400,000 still without",
        "head2": "power after US storm",
        "body": "Thanksgiving storm soaks the East Coast; Virginia declares an emergency as crews restore power lines.",
        "why": "Holiday travel chaos lingers into the weekend.",
        "src": "Sources: AP \u00b7 Anadolu",
    },
]

SECONDARY = [
    ("ENERGY WAR", "EUROPE", "Russia and Ukraine hit energy sites; 10 killed in overnight strikes on both sides."),
    ("RIYADH INTERCEPT", "MID EAST", "Saudi Arabia intercepts Houthi cruise missile aimed at Riyadh; Sanaa strikes wound 15."),
    ("MECCA PACT", "MID EAST", "T\u00fcrkiye, Pakistan, Saudi Arabia agree joint command HQ in Islamabad."),
    ("DELHI DIVIDE", "ASIA-PAC", "India opposition unites against delimitation bill; Lok Sabha set to grow to 850 seats."),
    ("OLD TRAFFORD SHOCK", "SPORT", "Brentford thrash Man Utd 4-0; Leeds beat Coventry 3-0 in the Premier League."),
    ("M\u00c1RQUEZ QUITS", "SPORT", "Eight-time MotoGP champion Marc M\u00e1rquez retires after Sunday's Valencia finale."),
]

NUMBERS = [
    ("400,000", "US homes w/o power"),
    ("15", "wounded in Sanaa strikes"),
    ("10", "killed in Ukraine energy strikes"),
    ("850", "Lok Sabha seats planned"),
    ("2", "MSF guards killed in Gaza"),
    ("34", "Ecuador flood dead"),
    ("8-1", "Paderborn rout Schalke"),
]

TIMELINE = [
    ("05:33", "DMK backs Delhi's delimitation bill"),
    ("10:03", "MSF condemns Gaza clinic strike"),
    ("10:06", "DRC detains 15 French ex-soldiers"),
    ("15:00", "Qatar GP qualifying: Russell on pole"),
    ("21:41", "El Ni\u00f1o floods hit Peru & Ecuador"),
]

# (number, region, badge, text)  badge: C confirmed 2+ outlets, R reported, O official
BRIEFS = [
    (10, "N AMERICA", "R", "42 US states seek to block Character.AI sale over child safety"),
    (11, "N AMERICA", "R", "Mexico complains to US over DEA tip line on traffickers"),
    (12, "N AMERICA", "O", "Canada court upholds most of Quebec secularism law, Bill 21"),
    (13, "N AMERICA", "C", "Trump points to flooding at his DC golf course after storm"),
    (14, "N AMERICA", "C", "Steelers beat Broncos 27-5 in Saturday NFL action"),
    (15, "EUROPE", "C", "Russia charges air force deputy chief over large bribe"),
    (16, "EUROPE", "R", "Russia extends jet-fuel export ban until 31 March 2027"),
    (17, "EUROPE", "C", "Lloyds and Bank of Scotland apps down on Black Friday"),
    (18, "EUROPE", "R", "UK benefits services offline after cyber incident found"),
    (19, "EUROPE", "R", "Germany, Austria push EU ownership of TikTok operations"),
    (20, "EUROPE", "C", "UEFA probes fan violence at Besiktas and Marseille games"),
    (21, "EUROPE", "C", "Hamburg hold Bayern 0-0; Kimmich sent off for hair-pull"),
    (22, "EUROPE", "C", "Paderborn thrash Schalke 8-1; K\u00f6ln hit Elversberg 5-0"),
    (23, "MID EAST", "C", "Iran and US swap messages through Qatar and Pakistan"),
    (24, "MID EAST", "R", "Kuwait summons Iran envoy over deadly drone attack"),
    (25, "MID EAST", "R", "Iraq closes two border crossings with Iran and Syria"),
    (26, "MID EAST", "R", "Amnesty: Gaza war's toll on women and girls laid bare"),
    (27, "MID EAST", "C", "Football returns to Gaza's Khan Younis amid the rubble"),
    (28, "ASIA-PAC", "C", "China court: ex-Guangxi chief gets death term, reprieved"),
    (29, "ASIA-PAC", "R", "Japan LDP proposes \u00a510m per third child to lift births"),
    (30, "ASIA-PAC", "C", "Delhi air 'poor' at AQI 242; worse forecast for Sunday"),
    (31, "ASIA-PAC", "C", "India reach hockey final with 6-2 win over Malaysia"),
    (32, "ASIA-PAC", "C", "Pant passes Stokes as top six-hitter in Test history"),
    (33, "ASIA-PAC", "C", "Russell takes Qatar GP pole; champion Antonelli 2nd"),
    (34, "AFRICA", "R", "DRC holds 15 French ex-soldiers over 'Kabila plot'"),
    (35, "AFRICA", "R", "Sudan army retakes Maqanza; 14,000 flee to S. Sudan"),
    (36, "AFRICA", "R", "Namibia plans $2.9bn railways to Walvis Bay port"),
    (37, "LATIN AM", "R", "Costa Rica bars UN rapporteur Albanese from entry"),
    (38, "LATIN AM", "C", "Paraguay ex-minister surrenders in bank-collapse probe"),
    (39, "LATIN AM", "C", "El Ni\u00f1o floods kill 34 in Ecuador; rivers overflow in Peru"),
    (40, "BUSINESS", "C", "Amazon workers strike in 20+ countries to Cyber Monday"),
    (41, "TECH", "R", "AI labs sit on 'bombshell' findings, experts warn"),
    (42, "TECH", "R", "Talkie chatbot blocks Australia and UK after app removal"),
    (43, "SPORT", "C", "Ipswich draw Villa 2-2; F2's Stenshorne wins in Qatar"),
]

DATECHECK_L = [
    "27 Nov \u00b7 US ship disabled off Iran",
    "27 Nov \u00b7 EU summit: no budget deal",
    "27 Nov \u00b7 NZ hung parliament",
]
DATECHECK_R = [
    "27 Nov \u00b7 Zelenskyy BBC interview",
    "26 Nov \u00b7 Anita DeFrantz dies, 74",
]
NOTYET = "NOT YET: Spain votes Sun 29 Nov \u00b7 Qatar GP race Sun 29 Nov"


def art_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(31, 78, 121))
    # ballot box
    bx, by = x + w // 2 - 52, y + 18
    d.rectangle([bx, by, bx + 104, by + 44], fill=(247, 243, 232), outline=INK, width=2)
    d.rectangle([bx + 18, by - 10, bx + 86, by + 2], fill=(247, 243, 232), outline=INK, width=2)
    d.line([bx + 30, by + 22, bx + 46, by + 36, bx + 76, by + 8], fill=RED, width=5)
    d.text((x + 14, y + h - 22), "TAIWAN \u00b7 VOTING DAY", font=font("sans_b", 13), fill=(255, 255, 255))


def art_clinic(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(122, 30, 30))
    # clinic building + cross
    bx, by = x + w // 2 - 70, y + 16
    d.rectangle([bx, by, bx + 140, by + 48], fill=(247, 243, 232))
    d.rectangle([bx + 56, by + 6, bx + 84, by + 42], fill=RED)
    d.rectangle([bx + 42, by + 18, bx + 98, by + 30], fill=RED)
    d.rectangle([bx, by + 48, bx + 140, by + 54], fill=INK)
    d.text((x + 14, y + h - 22), "GAZA CITY \u00b7 MSF CLINIC", font=font("sans_b", 13), fill=(255, 255, 255))


def art_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 58, 74))
    cx, cy = x + w // 2, y + 34
    for ox, oy, r in [(-58, 6, 24), (-28, -8, 30), (8, -6, 32), (40, 8, 24)]:
        d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r], fill=(200, 205, 210))
    d.polygon([(cx + 6, cy + 22), (cx - 12, cy + 48), (cx + 2, cy + 48), (cx - 8, cy + 66)],
              fill=(255, 214, 64))
    for rx in (-70, -40, -10, 20, 50, 76):
        d.line([cx + rx, cy + 50, cx + rx - 6, cy + 62], fill=(140, 180, 220), width=3)
    d.text((x + 14, y + h - 22), "US EAST COAST \u00b7 AFTER THE STORM", font=font("sans_b", 13), fill=(255, 255, 255))


ARTS = {"ballot": art_ballot, "clinic": art_clinic, "storm": art_storm}


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # borders
    d.rectangle([6, 6, W - 7, H - 7], outline=RED, width=3)
    d.rectangle([12, 12, W - 13, H - 13], outline=RED, width=1)

    x0, x1 = 22, W - 22
    y = 20
    # kicker
    d.text((x0, y), "ONE DAY OF WORLD NEWS", font=font("sans_b", 13), fill=RED)
    right = "43 STORIES  \u00b7  9 REGIONS  \u00b7  EVERY ONE FROM SATURDAY 28 NOVEMBER 2026"
    d.text((x1 - d.textlength(right, font=font("sans_b", 12)), y + 1), right,
           font=font("sans_b", 12), fill=INK)
    y += 22
    # masthead
    title = "Saturday 28 November 2026"
    tf = font("serif_b", 60)
    while d.textlength(title, font=tf) > (x1 - x0):
        tf = font("serif_b", tf.size - 1)
    d.text((x0, y), title, font=tf, fill=INK)
    y += 70
    d.line([x0, y, x1, y], fill=INK, width=3)
    y += 5
    # ticker
    d.rectangle([x0, y, x1, y + 22], fill=BLACK)
    tick = "TAIWAN VOTES  \u00b7  MSF OUTRAGE IN GAZA  \u00b7  STORM CLEAN-UP  \u00b7  BRENTFORD 4-0 MAN UTD  \u00b7  M\u00c1RQUEZ RETIRES"
    d.text((x0 + 8, y + 4), tick, font=font("sans_b", 13), fill=(255, 255, 255))
    y += 30
    # region colour bar
    total = sum(c for _, _, c in REGIONS)
    bx = x0
    for name, col, cnt in REGIONS:
        wseg = int((x1 - x0) * cnt / total)
        d.rectangle([bx, y, bx + wseg - 1, y + 8], fill=col)
        bx += wseg
    y += 12
    lx = x0
    for name, col, cnt in REGIONS:
        lab = f"{name} {cnt}"
        f = font("sans_b", 10)
        d.rectangle([lx, y + 1, lx + 8, y + 9], fill=col)
        d.text((lx + 11, y), lab, font=f, fill=INK)
        lx += int(d.textlength(lab, font=f)) + 24
    y += 20
    # timeline
    d.text((x0, y), "THE DAY IN UTC", font=font("sans_b", 12), fill=RED)
    y += 14
    d.text((x0, y), "", font=font("sans_b", 11))
    tl_y = y + 16
    d.line([x0 + 4, tl_y, x1 - 4, tl_y], fill=GREY, width=1)
    n = len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = x0 + 30 + i * ((x1 - x0 - 60) // (n - 1))
        d.ellipse([cx - 5, tl_y - 5, cx + 5, tl_y + 5], fill=RED, outline=(255, 255, 255), width=1)
        tx = max(x0, min(cx - 18, x1 - 36))
        d.text((tx, tl_y - 15), t, font=font("sans_b", 11), fill=RED)
        lx = max(x0, min(cx - 84, x1 - 172))
        lines = wrap(d, txt, font("sans", 11), 168)
        yy = tl_y + 9
        for ln in lines[:2]:
            d.text((lx, yy), ln, font=font("sans", 11), fill=INK)
            yy += 13
    y = tl_y + 40
    # numbers
    d.text((x0, y), "THE DAY IN NUMBERS", font=font("sans_b", 12), fill=RED)
    y += 16
    colw = (x1 - x0) // len(NUMBERS)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = x0 + i * colw
        nf = font("serif_b", 26)
        while d.textlength(num, font=nf) > colw - 8 and nf.size > 14:
            nf = font("serif_b", nf.size - 1)
        d.text((cx, y), num, font=nf, fill=INK)
        lines = wrap(d, lab, font("sans", 10), colw - 8)
        yy = y + 30
        for ln in lines[:2]:
            d.text((cx, yy), ln, font=font("sans", 10), fill=GREY)
            yy += 11
    y += 54
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 6
    # lead cards
    cardw = (x1 - x0 - 16) // 3
    lead_top = y
    for i, L in enumerate(LEADS):
        cx = x0 + i * (cardw + 8)
        ARTS[L["art"]](d, cx, y, cardw, 96)
        yy = y + 100
        d.text((cx, yy), L["kicker"], font=font("sans_b", 11), fill=L["col"])
        yy += 15
        yy = headline(d, cx, yy, L["head"], 21, cardw)
        yy = headline(d, cx, yy - 2, L["head2"], 21, cardw)
        yy += 2
        yy = draw_wrapped(d, cx, yy, L["body"], font("sans", 12), cardw, leading=15)
        yy += 3
        d.text((cx, yy), "WHY IT MATTERS: ", font=font("sans_b", 11), fill=RED)
        w0 = d.textlength("WHY IT MATTERS: ", font=font("sans_b", 11))
        yy = draw_wrapped(d, cx + int(w0), yy, L["why"], font("sans", 11), cardw - int(w0), fill=INK, leading=14)
        d.text((cx, lead_top + 224), L["src"], font=font("sans", 10), fill=GREY)
    y = lead_top + 236
    d.line([x0, y, x1, y], fill=INK, width=1)
    y += 6
    # secondary cards: 2 rows x 3
    sec_h = 58
    for r in range(2):
        for c in range(3):
            idx = r * 3 + c
            kicker, region, text = SECONDARY[idx]
            cx = x0 + c * (cardw + 8)
            cy = y + r * (sec_h + 6)
            tag(d, cx, cy, kicker, RCOL[region])
            draw_wrapped(d, cx, cy + 19, text, font("sans_b", 12), cardw, leading=15)
            d.text((cx, cy + 47), region, font=font("sans", 10), fill=GREY)
    y += 2 * sec_h + 8
    # briefs header
    d.text((x0, y), "ALSO ON SATURDAY 28 NOVEMBER  \u00b7  34 MORE, BY REGION",
           font=font("sans_b", 13), fill=INK)
    y += 18
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 6
    list_top = y
    col_w = (x1 - x0 - 20) // 2
    half = (len(BRIEFS) + 1) // 2
    bf = font("sans", 11)
    for ci in range(2):
        cx = x0 + ci * (col_w + 20)
        for j, (num, region, badge, text) in enumerate(BRIEFS[ci * half:(ci + 1) * half]):
            yy = list_top + j * 13
            d.text((cx, yy), f"{num}.", font=font("sans_b", 11), fill=INK)
            bx0 = cx + 26
            d.ellipse([bx0, yy + 1, bx0 + 12, yy + 13], outline=RCOL[region], width=1)
            d.text((bx0 + 3, yy + 1), badge, font=font("sans_b", 9), fill=RCOL[region])
            tx = bx0 + 16
            line = text
            while d.textlength(line, font=bf) > col_w - (tx - cx) and len(line) > 10:
                line = line[:-1]
            if line != text:
                line = line.rsplit(" ", 1)[0] + "\u2026"
            d.text((tx, yy), line, font=bf, fill=INK)
    y = list_top + half * 13 + 5
    d.line([x0, y, x1, y], fill=INK, width=1)
    y += 6
    # bottom: DATE CHECK box (full width) + footer
    bot_top = y
    d.rectangle([x0, bot_top, x1, bot_top + 43], outline=RED, width=1)
    d.text((x0 + 8, bot_top + 2), "DATE CHECK \u2014 HELD BACK ON PURPOSE",
           font=font("sans_b", 10), fill=RED)
    midx = x0 + (x1 - x0) // 2
    for j, t in enumerate(DATECHECK_L):
        d.text((x0 + 8, bot_top + 13 + j * 10), t, font=font("sans", 10), fill=INK)
    for j, t in enumerate(DATECHECK_R):
        d.text((midx + 8, bot_top + 13 + j * 10), t, font=font("sans", 10), fill=INK)
    d.text((midx + 8, bot_top + 13 + 2 * 9), NOTYET, font=font("sans_b", 10), fill=RED)
    # footer
    fy = H - 24
    d.text((x0, fy), "BADGES:  C = CONFIRMED (2+ outlets)  \u00b7  R = REPORTED (single outlet)  \u00b7  O = OFFICIAL (govt / company statement or official data)",
           font=font("sans", 10), fill=GREY)
    img.save(os.path.join(HERE, "entry.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
