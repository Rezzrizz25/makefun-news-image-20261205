#!/usr/bin/env python3
"""Render the front page of 'The World Today' for Saturday 5 December 2026.

Deterministic: fixed colours, fixed geometry, fixed fonts, no clock, no
network, no randomness. Pillow only. Output: entry.png, 1024x1024.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (246, 241, 227)      # newsprint cream
INK = (24, 24, 22)           # near-black ink
NAVY = (18, 33, 61)          # masthead navy
NAVY_LT = (38, 58, 96)
GOLD = (201, 162, 39)        # masthead rule
RED = (168, 32, 26)          # lead accent
SKY_TOP = (58, 92, 140)      # dusk sky, top
SKY_BOT = (196, 178, 138)    # dusk sky, horizon
CARD_BG = (255, 252, 244)
RULE = (190, 182, 160)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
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


def draw_centered(draw, cx, y, text, fnt, fill):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text,
              font=fnt, fill=fill)


def skyline(draw, x0, y_base, scale, colour):
    """Havana rooftops with the Capitol dome, drawn from rectangles."""
    heights = [46, 30, 58, 38, 70, 34, 52, 28, 62, 40, 48, 32]
    x = x0
    for h in heights:
        wdt = 52 * scale
        draw.rectangle([x, y_base - h * scale, x + wdt, y_base],
                       fill=colour)
        x += wdt + 6
    # Capitol dome: a half-ellipse whose flat edge sits exactly on the
    # drum top, so the dome never floats above its building.
    cx = x0 + 300 * scale
    dome_top = y_base - 176 * scale
    dome_bot = y_base - 96 * scale
    draw.pieslice([cx - 40 * scale, dome_top,
                   cx + 40 * scale, dome_bot],
                  180, 360, fill=colour)
    flat = (dome_top + dome_bot) / 2
    draw.rectangle([cx - 40 * scale, flat,
                    cx + 40 * scale, y_base], fill=colour)
    draw.rectangle([cx - 5 * scale, dome_top - 14 * scale,
                    cx + 5 * scale, dome_top], fill=colour)


def plane(draw, cx, cy, s):
    """Small propeller plane, nose to the right, seen from the side."""
    body = [(cx - 34 * s, cy), (cx - 20 * s, cy - 8 * s),
            (cx + 22 * s, cy - 8 * s), (cx + 36 * s, cy),
            (cx + 22 * s, cy + 7 * s), (cx - 20 * s, cy + 7 * s)]
    draw.polygon(body, fill=(245, 245, 240), outline=INK, width=2)
    draw.polygon([(cx - 6 * s, cy - 8 * s), (cx + 4 * s, cy - 22 * s),
                  (cx + 12 * s, cy - 8 * s)], fill=(245, 245, 240),
                 outline=INK, width=2)
    draw.polygon([(cx - 22 * s, cy + 7 * s), (cx - 14 * s, cy + 18 * s),
                  (cx - 6 * s, cy + 7 * s)], fill=(245, 245, 240),
                 outline=INK, width=2)
    draw.ellipse([cx + 30 * s, cy - 14 * s, cx + 40 * s, cy + 14 * s],
                 outline=INK, width=2)
    draw.line([cx + 35 * s, cy - 14 * s, cx + 35 * s, cy + 14 * s],
              fill=INK, width=2)
    # peace sign + heart on the wing, as witnesses described
    draw.ellipse([cx - 2 * s, cy - 4 * s, cx + 8 * s, cy + 4 * s],
                 outline=RED, width=2)


def leaflets(draw, spots):
    """Falling white leaflets at fixed positions and angles."""
    for (x, y, ang) in spots:
        # a small white rectangle rotated by ang degrees, drawn by hand
        import math
        a = math.radians(ang)
        dx, dy = 7 * math.cos(a), 7 * math.sin(a)
        px, py = -5 * math.sin(a), 5 * math.cos(a)
        pts = [(x + dx + px, y + dy + py), (x - dx + px, y - dy + py),
               (x - dx - px, y - dy - py), (x + dx - px, y + dy - py)]
        draw.polygon(pts, fill=(255, 255, 255), outline=(120, 120, 110))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=GOLD)
    draw_centered(d, W // 2, 14, "THE WORLD TODAY",
                  font(SERIF, 58), (250, 246, 232))
    draw_centered(d, W // 2, 82, "SATURDAY  5  DECEMBER  2026",
                  font(SANS_B, 26), GOLD)
    d.text((28, 88), "ONE DAY", font=font(SANS_B, 16), fill=(200, 205, 220))
    d.text((W - 28 - d.textlength("ONE IMAGE", font=font(SANS_B, 16)), 88),
           "ONE IMAGE", font=font(SANS_B, 16), fill=(200, 205, 220))

    # ---- lead story: sky over Havana -----------------------------------
    LX, LY, LW, LH = 28, 140, 968, 300
    for yy in range(LH):
        t = yy / LH
        r = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        d.line([(LX, LY + yy), (LX + LW, LY + yy)], fill=(r, g, b))
    # sun low over the city
    d.ellipse([LX + 790, LY + 30, LX + 862, LY + 102], fill=(232, 190, 110))
    skyline(d, LX + 30, LY + LH - 118, 1.0, (30, 32, 46))
    d.rectangle([LX, LY + LH - 118, LX + LW, LY + LH - 118],
                fill=(30, 32, 46))
    plane(d, LX + 640, LY + 78, 1.15)
    leaflets(d, [(LX + 560, LY + 130, 18), (LX + 610, LY + 165, -22),
                 (LX + 660, LY + 140, 30), (LX + 700, LY + 178, -12),
                 (LX + 520, LY + 185, 8), (LX + 740, LY + 150, 40)])
    # caption strip over the sky
    d.rectangle([LX, LY + LH - 118, LX + LW, LY + LH], fill=(24, 24, 22))
    d.text((LX + 16, LY + LH - 106),
           "HAVANA, FRIDAY — A small plane drops leaflets over the Capitol;",
           font=font(SANS, 19), fill=(240, 238, 228))
    d.text((LX + 16, LY + LH - 80),
           "a Cuban military jet scrambles in pursuit.",
           font=font(SANS, 19), fill=(240, 238, 228))
    d.text((LX + 16, LY + LH - 54),
           "D\u00edaz-Canel calls it a \u201cclear counterrevolutionary "
           "provocation\u201d.",
           font=font(SANS, 19), fill=(240, 238, 228))

    # ---- lead headline ---------------------------------------------------
    hy = 458
    d.text((28, hy), "MYSTERY PLANE OVER HAVANA",
           font=font(SERIF, 44), fill=RED)
    deck = ("Cuba denounces a \u201cflagrant violation\u201d of its airspace as "
            "leaflets rain on the capital \u2014 the latest flashpoint in "
            "rising US\u2013Cuba tensions.")
    y = hy + 58
    for line in wrap(d, deck, font(SERIF_R, 24), 968):
        d.text((28, y), line, font=font(SERIF_R, 24), fill=INK)
        y += 30
    d.line([(28, y + 8), (996, y + 8)], fill=RULE, width=2)

    # ---- six more stories, two columns x three rows --------------------
    cards = [
        ("MARKETS", (176, 92, 20),
         "BITCOIN CRASHES BELOW $50,000",
         "First time since August 2024. AI encryption fears \u2014 after the "
         "NSA\u2019s warning \u2014 turn a rout into a crash; down 15% in a week."),
        ("RUSSIA", (120, 60, 60),
         "BLAST AT SAROV NUCLEAR CENTRE KILLS FIVE",
         "A gunpowder charge detonates at Russia\u2019s top weapons lab; "
         "officials say no radiation was released."),
        ("INDIA", (20, 110, 90),
         "RBI HIKES RATES BY 50 POINTS TO 6%",
         "Biggest rise since September 2022 as inflation tops 6% \u2014 "
         "markets had expected only half the move."),
        ("ASIA", (150, 60, 30),
         "62 KILLED IN PAPUA UNREST, POLICE SAY",
         "39 dead in Wamena; 11,000 displaced after days of rioting "
         "across Indonesia\u2019s Papua region."),
        ("SPORT", (30, 90, 140),
         "CHESS: GUKESH SURVIVES GAME 9",
         "A wild 41-move draw in Geneva after Sindarov misses the win; "
         "the challenger still leads 5\u00bd\u20133\u00bd."),
        ("DIPLOMACY", (60, 90, 130),
         "KIM HEADS HOME AFTER CHINA STATE VISIT",
         "First state visit by a North Korean leader in 44 years ends; "
         "ties taken to \u201ca new higher stage\u201d."),
    ]
    top = y + 22
    cw, ch, gap = 472, 118, 24
    for i, (tag, col, head, deck) in enumerate(cards):
        cx = 28 + (i % 2) * (cw + gap)
        cy = top + (i // 2) * (ch + 10)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD_BG,
                    outline=RULE, width=1)
        d.rectangle([cx, cy, cx + 8, cy + ch], fill=col)
        tx = cx + 22
        d.text((tx, cy + 10), tag, font=font(SANS_B, 15), fill=col)
        hy2 = cy + 32
        for line in wrap(d, head, font(SANS_B, 21), cw - 36):
            d.text((tx, hy2), line, font=font(SANS_B, 21), fill=INK)
            hy2 += 24
        for line in wrap(d, deck, font(SANS, 16), cw - 36):
            d.text((tx, hy2), line, font=font(SANS, 16), fill=(70, 68, 62))
            hy2 += 19

    # ---- footer ----------------------------------------------------------
    fy = top + 3 * ch + 2 * 10 + 14
    d.line([(28, fy), (996, fy)], fill=RULE, width=2)
    draw_centered(d, W // 2, fy + 12,
                  "THE WORLD TODAY  \u00b7  SATURDAY 5 DECEMBER 2026  \u00b7  "
                  "make.fun / news-image-20261205",
                  font(SANS_B, 17), (90, 88, 80))

    img.save("entry.png", format="PNG", compress_level=6)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    build()
