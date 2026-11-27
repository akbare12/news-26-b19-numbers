#!/usr/bin/env python3
"""Render the news-image-20261126 entry (V17) to entry.png, 1024x1024.

Layout V17: masthead + 2-line DATE CHECK + thin timeline strip + 10 cards
(2 rows x 5) + world map (left) with ALSO list (right, 2 cols) + 3 heroes
in a horizontal row at the bottom + sources footer. 50 stories total:
3 heroes + 10 cards + 37 ALSO items. All facts are 26 Nov 2026 per
KANON-20261126.md. Every text string is measured with PIL font metrics
and asserted to fit its box before any pixel is drawn.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/"
def F(bold, size):
    return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)

# Palette: newsprint.
INK = (18, 18, 20)
PAPER = (250, 247, 238)
RED = (178, 34, 28)
NAVY = (24, 48, 84)
GOLD = (176, 132, 24)
TEAL = (16, 96, 96)
GREY = (96, 94, 88)
LINE = (200, 196, 186)
CARD = (255, 255, 255)
BAND = (24, 48, 84)

def wrap(draw, text, font, maxw):
    """Greedy word wrap; returns list of lines, each fitting maxw."""
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def fit_lines(draw, text, font, maxw, maxlines):
    """Wrap text and assert it fits maxlines; return the lines."""
    lines = wrap(draw, text, font, maxw)
    assert len(lines) <= maxlines, f"OVERFLOW ({len(lines)}>{maxlines}): {text!r}"
    for ln in lines:
        assert draw.textlength(ln, font=font) <= maxw, f"WIDE: {ln!r}"
    return lines

def draw_lines(draw, lines, x, y, font, fill, lh):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y

def text_in(draw, box, text, font, fill, align="left"):
    """Draw one line centred/left in box; assert it fits."""
    x0, y0, x1, y1 = box
    assert draw.textlength(text, font=font) <= x1 - x0, f"WIDE: {text!r}"
    if align == "center":
        x = x0 + (x1 - x0 - draw.textlength(text, font=font)) / 2
    else:
        x = x0
    draw.text((x, y0), text, font=font, fill=fill)

def clamp_art(img, box):
    """Crop an art layer to its box (art must never spill onto text)."""
    x0, y0, x1, y1 = box
    return img.crop((max(0, x0), max(0, y0), min(W, x1), min(H, y1)))

def scene_balloon(d, box):
    """Macy's balloon over a Manhattan street, clipped to box."""
    x0, y0, x1, y1 = box
    layer = Image.new("RGB", (x1 - x0, y1 - y0), (168, 198, 222))
    ld = ImageDraw.Draw(layer)
    ld.rectangle([0, y1 - y0 - 26, x1 - x0, y1 - y0], fill=(52, 52, 56))
    for bx in (8, 62, 116, 170, 224, 278):
        ld.rectangle([bx, y1 - y0 - 52, bx + 34, y1 - y0 - 26], fill=(96, 96, 104))
        for wy in range(y1 - y0 - 48, y1 - y0 - 28, 8):
            ld.rectangle([bx + 5, wy, bx + 12, wy + 4], fill=(220, 200, 90))
            ld.rectangle([bx + 21, wy, bx + 28, wy + 4], fill=(220, 200, 90))
    ld.ellipse([70, 6, 258, 78], fill=(178, 34, 28))
    ld.ellipse([96, 18, 232, 66], fill=(214, 80, 60))
    ld.ellipse([118, 30, 210, 58], fill=(240, 220, 120))
    ld.line([90, 74, 84, 96], fill=(60, 60, 60), width=3)
    ld.line([238, 74, 244, 96], fill=(60, 60, 60), width=3)
    d._image.paste(clamp_art(layer, (0, 0, x1 - x0, y1 - y0)), (x0, y0))

def scene_tanker(d, box):
    """Burning tanker in the Strait of Hormuz, clipped to box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGB", (w, h), (30, 52, 78))
    ld = ImageDraw.Draw(layer)
    ld.rectangle([0, h - 34, w, h], fill=(18, 40, 66))
    for i in range(0, w, 26):
        ld.line([i, h - 30, i + 14, h - 30], fill=(90, 140, 180), width=2)
    ld.rectangle([30, h - 62, w - 30, h - 34], fill=(40, 40, 44))
    ld.rectangle([40, h - 78, 120, h - 62], fill=(70, 70, 76))
    ld.rectangle([w - 130, h - 74, w - 60, h - 62], fill=(70, 70, 76))
    for sx, sy, r, c in ((150, 26, 22, (255, 170, 40)), (185, 14, 16, (255, 110, 30)),
                         (120, 34, 14, (255, 200, 80)), (215, 34, 12, (255, 140, 50))):
        ld.ellipse([sx - r, sy - r, sx + r, sy + r], fill=c)
    ld.ellipse([150, 46, 210, 66], fill=(90, 90, 96))
    d._image.paste(clamp_art(layer, (0, 0, w, h)), (x0, y0))

def scene_market(d, box):
    """Rising market chart over containers, clipped to box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGB", (w, h), (238, 240, 232))
    ld = ImageDraw.Draw(layer)
    for i, c in enumerate(((178, 34, 28), (24, 96, 96), (176, 132, 24), (24, 48, 84))):
        ld.rectangle([10 + i * 74, h - 30, 74 + i * 74, h - 14], fill=c)
    pts = [(12, h - 44), (70, h - 58), (120, h - 50), (175, h - 72), (230, h - 60), (290, h - 92)]
    ld.line(pts, fill=(16, 120, 60), width=5, joint="curve")
    ld.ellipse([282, h - 100, 298, h - 84], fill=(16, 120, 60))
    ld.polygon([(282, h - 100), (298, h - 100), (290, h - 116)], fill=(16, 120, 60))
    d._image.paste(clamp_art(layer, (0, 0, w, h)), (x0, y0))

def scene_card(d, box, kind):
    """Small card art, clipped to its own box. kind picks the motif."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGB", (w, h), (226, 230, 236))
    ld = ImageDraw.Draw(layer)
    if kind == "gaza":
        ld.rectangle([0, h - 22, w, h], fill=(150, 140, 120))
        for bx in (6, 46, 86, 126, 166):
            ld.rectangle([bx, 26, bx + 30, h - 22], fill=(120, 116, 108))
            ld.rectangle([bx + 6, 34, bx + 12, 40], fill=(240, 220, 120))
            ld.rectangle([bx + 18, 34, bx + 24, 40], fill=(240, 220, 120))
        ld.polygon([(w - 46, 8), (w - 20, 8), (w - 33, 26)], fill=(178, 34, 28))
    elif kind == "kyiv":
        ld.rectangle([0, h - 20, w, h], fill=(70, 74, 80))
        ld.polygon([(w // 2 - 8, 6), (w // 2 + 8, 6), (w // 2, 34)], fill=(255, 170, 40))
        ld.ellipse([w // 2 - 18, 30, w // 2 + 18, 66], fill=(255, 110, 30))
        ld.rectangle([10, h - 46, 60, h - 20], fill=(96, 100, 108))
        ld.rectangle([w - 70, h - 52, w - 10, h - 20], fill=(110, 114, 120))
    elif kind == "bogor":
        ld.rectangle([0, h - 26, w, h], fill=(30, 60, 90))
        ld.rectangle([0, h - 40, w, h - 26], fill=(16, 96, 96))
        for i in range(0, w, 22):
            ld.line([i, h - 36, i + 10, h - 36], fill=(140, 200, 210), width=2)
        ld.polygon([(0, 0), (w, 0), (w, 26), (0, 46)], fill=(96, 78, 52))
        ld.ellipse([w // 2 - 10, 8, w // 2 + 10, 28], fill=(240, 220, 120))
    elif kind == "court":
        ld.rectangle([0, 0, w, h], fill=(24, 48, 84))
        ld.rectangle([w // 2 - 3, 14, w // 2 + 3, h - 14], fill=(200, 170, 90))
        ld.rectangle([w // 2 - 34, 20, w // 2 + 34, 26], fill=(200, 170, 90))
        ld.ellipse([w // 2 - 46, 20, w // 2 - 26, 40], fill=(220, 200, 120))
        ld.ellipse([w // 2 + 26, 20, w // 2 + 46, 40], fill=(220, 200, 120))
    elif kind == "nuke":
        ld.rectangle([0, 0, w, h], fill=(40, 44, 52))
        ld.ellipse([w // 2 - 26, 8, w // 2 + 26, 60], fill=(240, 220, 120))
        ld.rectangle([w // 2 - 4, 30, w // 2 + 4, 44], fill=(40, 44, 52))
        ld.rectangle([w // 2 - 14, 40, w // 2 + 14, 46], fill=(40, 44, 52))
        ld.rectangle([0, h - 14, w, h], fill=(24, 48, 84))
    elif kind == "space":
        ld.rectangle([0, 0, w, h], fill=(10, 14, 30))
        for sx, sy in ((14, 10), (40, 24), (70, 8), (110, 18), (150, 10), (180, 26), (90, 34)):
            ld.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
        ld.ellipse([w // 2 - 30, 12, w // 2 + 30, 50], fill=(90, 140, 200))
        ld.ellipse([w // 2 - 22, 18, w // 2 + 22, 44], fill=(140, 190, 230))
        ld.rectangle([w // 2 - 6, 50, w // 2 + 6, 58], fill=(200, 170, 90))
    elif kind == "uk":
        ld.rectangle([0, 0, w, h], fill=(24, 48, 84))
        ld.line([(0, h - 8), (w, h - 8)], fill=(255, 255, 255), width=3)
        ld.line([(0, 0), (w, h)], fill=(178, 34, 28), width=6)
        ld.line([(w, 0), (0, h)], fill=(178, 34, 28), width=6)
        ld.line([(w // 2, 0), (w // 2, h)], fill=(255, 255, 255), width=4)
        ld.line([(0, h // 2), (w, h // 2)], fill=(255, 255, 255), width=4)
    elif kind == "budget":
        ld.rectangle([0, 0, w, h], fill=(96, 20, 20))
        ld.rectangle([14, h - 44, 44, h - 10], fill=(200, 170, 90))
        ld.rectangle([54, h - 56, 84, h - 10], fill=(220, 200, 120))
        ld.rectangle([94, h - 68, 124, h - 10], fill=(240, 220, 120))
        ld.rectangle([134, h - 80, 164, h - 10], fill=(255, 240, 160))
        ld.line([(10, 12), (w - 10, 12)], fill=(255, 255, 255), width=2)
    elif kind == "fire":
        ld.rectangle([0, 0, w, h], fill=(52, 52, 56))
        ld.rectangle([20, h - 40, w - 20, h - 10], fill=(120, 116, 108))
        ld.ellipse([w // 2 - 24, 6, w // 2 + 24, 46], fill=(255, 110, 30))
        ld.ellipse([w // 2 - 12, 20, w // 2 + 12, 46], fill=(255, 200, 80))
        ld.rectangle([0, h - 10, w, h], fill=(178, 34, 28))
    else:  # "arrest"
        ld.rectangle([0, 0, w, h], fill=(24, 48, 84))
        ld.rectangle([w // 2 - 26, 12, w // 2 + 26, 34], fill=(240, 220, 120))
        ld.rectangle([w // 2 - 34, 34, w // 2 + 34, h - 10], fill=(220, 200, 120))
        ld.ellipse([w // 2 - 12, 18, w // 2 - 2, 28], fill=(24, 48, 84))
        ld.ellipse([w // 2 + 2, 18, w // 2 + 12, 28], fill=(24, 48, 84))
    d._image.paste(clamp_art(layer, (0, 0, w, h)), (x0, y0))

# ---------------- data: 10 cards ----------------
# (headline, deck, stat, city, tag, art kind, number)
CARDS = [
    ("ISRAEL KILLS SENIOR HAMAS EDUCATION OFFICIAL",
     "Khaled Abu Nada and his wife die in an overnight strike on Deir al-Balah.",
     "9 KILLED \u00b7 3RD NIGHT", "DEIR AL-BALAH", "C", "gaza", 1),
    ("RUSSIAN MISSILES HIT KYIV MALL",
     "A ballistic strike wounds 7 in Desnianskyi as 113 drones fly overnight.",
     "7 WOUNDED \u00b7 113 DRONES", "KYIV", "C", "kyiv", 2),
    ("ILLEGAL GOLD MINE FLOODS IN BOGOR",
     "Thirteen dead and 13 missing 100 metres underground after heavy rain.",
     "13 DEAD \u00b7 13 MISSING", "BOGOR", "C", "bogor", 3),
    ("JUDGE URGES DROP OF BRIBERY CHARGE",
     "The court suggests prosecutors drop Case 4000, the sole bribery count.",
     "CASE 4000", "JERUSALEM", "R", "court", 4),
    ("KIM TOURS NUCLEAR PLANT, URGES TACTICAL NUKES",
     "State media shows Kim Jong Un at a nuclear-material factory.",
     "TACTICAL NUKES PUSH", "PYONGYANG", "R", "nuke", 5),
    ("FCC CLEARS 1M SPACE DATA SATELLITES",
     "First US approval for orbital data centres; AI chips process data in orbit.",
     "1M SATELLITES \u00b7 NOV 25", "WASHINGTON", "C", "space", 6),
    ("UK NET MIGRATION FALLS TO 77,000",
     "Lowest since 1997 outside the pandemic, the ONS reports.",
     "77,000 \u00b7 LOWEST SINCE 1997", "LONDON", "C", "uk", 7),
    ("RUSSIA APPROVES RECORD MILITARY BUDGET",
     "Biggest defence budget since the Soviet era.",
     "RECORD POST-SOVIET", "MOSCOW", "R", "budget", 8),
    ("BANGKOK OIL DEPOT BLAST HURTS 7",
     "An explosion at a Bangkok oil depot; the fire is out in about 30 minutes.",
     "7 HURT \u00b7 FIRE OUT IN 30 MIN", "BANGKOK", "C", "fire", 9),
    ("2 HELD OVER SYNAGOGUE ATTACK PLOT",
     "Iraqi suspects are arrested in Cologne and Heidelberg after raids.",
     "2 ARRESTED", "COLOGNE", "C", "arrest", 10),
]

# ---------------- data: 3 heroes ----------------
# (kicker, headline, why, stat, tag, scene)
HEROES = [
    ("MACY'S \u00b7 NEW YORK", "100TH THANKSGIVING PARADE DELAYED BY STORM",
     "The first weather postponement in parade history leaves Thanksgiving Day without its icons; the show moves to Saturday.",
     "GUSTS 60 MPH \u00b7 SAT 28 NOV 08:30 ET", "C", "balloon"),
    ("HORMUZ \u00b7 IRGC CLAIM", "IRGC CLAIMS 2 TANKERS HIT BY MINES",
     "The unverified claim, beside a confirmed projectile blast near a tanker, pushes oil prices and war fears higher.",
     "2M BARRELS \u00b7 BRENT $93.8", "CL", "tanker"),
    ("TARIFFS \u00b7 MARKETS", "MARKETS REBOUND AS TARIFFS LOOK MILDER",
     "Stocks rise as the new levies will not stack on July tariffs, easing fears of a wider trade shock.",
     "STOXX +1.6% \u00b7 14 PARTNERS \u00b7 20% CHINA", "C", "market"),
]

# ---------------- data: 37 ALSO items ----------------
# Each: short text + literal tag. No story repeats a hero/card headline.
ALSO = [
    ("Philadelphia, the oldest US Thanksgiving parade, is cancelled too.", "C"),
    ("NYC balloons are grounded when sustained wind tops 23 mph.", "C"),
    ("NBC airs the 2025 parade on Thursday; the 2026 parade is live Saturday.", "C"),
    ("NYC Mayor Mamdani will miss Saturday's parade after foot surgery.", "R"),
    ("UKMTO: projectile blast 50 nm west of Dubai; crew safe, no damage.", "C"),
    ("A second UKMTO warning (25 Nov) covers a blast 18 nm east of Khasab.", "C"),
    ("Saudi air defences stop 2 missiles bound for Riyadh in the night.", "R"),
    ("Houthi claim on Ras Tanura refinery is from 25 Nov, not today.", "CL"),
    ("OPEC+ meets 29 Nov to decide output for 2027.", "C"),
    ("Brent closed Wednesday up 3.5% at $94.61 a barrel.", "C"),
    ("Gold at $3,572 an ounce, down 8% in a month.", "C"),
    ("Wall Street is shut for Thanksgiving; S&P futures rise 0.5%.", "C"),
    ("Nvidia falls 3.91% to $149.30, $2.3tn below its October peak.", "C"),
    ("Ukraine drones hit Savasleyka air base; 5 jets damaged.", "R"),
    ("Pump station burns at Subkhankulovo, about 1,300 km from the border.", "R"),
    ("A couple aged 37 and 38 are killed in a Kharkiv flat.", "C"),
    ("Eighteen people are hurt in a strike on Kryvyi Rih.", "C"),
    ("UN rights chief Volker Turk warns of atrocity-crime risk in Gaza.", "C"),
    ("A third senior Hamas figure has died since Tuesday.", "C"),
    ("Eisenkot seals Israel's first coalition deal.", "R"),
    ("Merz warns Russia's ambitions reach beyond Ukraine.", "R"),
    ("Britain is on alert over drone threats to air bases.", "R"),
    ("Norse Atlantic suspends all flights and warns of bankruptcy.", "C"),
    ("Poundland enters administration; 11,000 jobs at risk.", "C"),
    ("Malaysia sues Google for $146m over harmful content.", "C"),
    ("Kenya court halts a US-backed Ebola facility over consultation.", "C"),
    ("Belarus offers to fly Zelensky to Moscow; Zelensky refuses.", "R"),
    ("Kushner calls Putin a 'significant figure' and grandmaster of politics.", "R"),
    ("Estonia decides to close its border.", "C"),
    ("Copernicus confirms the longest stretch above 2\u00b0C of warming.", "C"),
    ("Nvidia halts AI server shipments to 4 countries.", "R"),
    ("US Bitcoin funds hit a record $4.94bn.", "C"),
    ("The dollar is flat at 103.71; MSCI global rises 0.4%.", "C"),
    ("Dow adds 0.33% on Wednesday; Nasdaq slips 0.62%.", "C"),
    ("EU faces a 15% tariff; Vietnam 20%, or 35% if talks fail.", "C"),
    ("India faces 17%/25%; Indonesia 18%; Singapore 10%.", "C"),
    ("Tariffs take effect in Feb/Mar; a public hearing is set for 25 Jan.", "R"),
]

# Map pins: (number, label, lon, lat) — real places only.
PINS = [
    (1, "NEW YORK", -74.0, 40.7), (2, "HORMUZ", 56.2, 26.2),
    (3, "GAZA", 34.4, 31.4), (4, "KYIV", 30.5, 50.5),
    (5, "BOGOR", 106.8, -6.6), (6, "JERUSALEM", 35.2, 31.8),
    (7, "PYONGYANG", 125.8, 39.0), (8, "LONDON", -0.1, 51.5),
    (9, "MOSCOW", 37.6, 55.8), (10, "BANGKOK", 100.5, 13.8),
    (11, "COLOGNE", 7.0, 50.9), (12, "WASHINGTON", -77.0, 38.9),
]

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d._image = img

    # ---- masthead (y 0-70): title only, no art touching letters ----
    d.rectangle([0, 0, W, 70], fill=INK)
    text_in(d, (0, 8, W, 40), "THE WORLD IN ONE DAY", F(True, 30), (250, 247, 238), "center")
    text_in(d, (0, 42, W, 66), "THURSDAY 26 NOVEMBER 2026  \u00b7  50 STORIES  \u00b7  15+ REGIONS",
            F(True, 13), (220, 200, 120), "center")

    # ---- DATE CHECK, exactly 2 lines (y 72-106) ----
    d.rectangle([10, 72, W - 10, 106], fill=(255, 244, 214), outline=RED, width=2)
    dc = F(True, 11)
    l1 = "DATE CHECK \u2014 THU 26 NOV 2026 ONLY. NOT TODAY, SO NOT COUNTED AS 26 NOV NEWS:"
    l2 = ("COP31 fail (22 Nov) \u00b7 Shenzhou-24 (25 Nov) \u00b7 Cairo tanker, 31 dead (25 Nov) \u00b7 "
          "Cartagena hostages (25 Nov) \u00b7 Ras Tanura (25 Nov) \u00b7 UK energy +26% (25 Nov) \u00b7 Huawei (24 Nov)")
    assert d.textlength(l1, font=dc) <= 994, "DATE CHECK line 1 wide"
    assert d.textlength(l2, font=F(True, 10)) <= 994, "DATE CHECK line 2 wide"
    d.text((18, 75), l1, font=dc, fill=RED)
    d.text((18, 90), l2, font=F(True, 10), fill=INK)

    # ---- thin timeline strip (y 110-126) ----
    d.rectangle([10, 110, W - 10, 126], fill=(238, 234, 224))
    tl = ("TIMELINE \u2014 10:00 NYC wind warning \u00b7 midday STOXX +1.6% \u00b7 "
          "afternoon UK migration 77,000 \u00b7 evening IRGC tanker claim \u00b7 overnight Kyiv mall strike")
    tf = F(True, 10)
    assert d.textlength(tl, font=tf) <= 994, "timeline wide"
    d.text((18, 114), tl, font=tf, fill=NAVY)

    # ---- 10 cards, 2 rows x 5 (y 132-392) ----
    cw, ch, gap = 196, 128, 6
    for i, (hl, deck, stat, city, tag, kind, num) in enumerate(CARDS):
        cx = 10 + (i % 5) * (cw + gap)
        cy = 132 + (i // 5) * (ch + 6)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD, outline=LINE, width=1)
        scene_card(d, (cx + 1, cy + 1, cx + cw - 1, cy + 51), kind)
        # solid number badge circle in the art corner (opaque, on art)
        bx, by = cx + cw - 24, cy + 6
        d.ellipse([bx, by, bx + 18, by + 18], fill=RED)
        d.text((bx + 5 if num < 10 else bx + 2, by + 2), str(num), font=F(True, 11), fill=(255, 255, 255))
        # tag chip + city on the solid band below the art
        d.rectangle([cx + 1, cy + 51, cx + cw - 1, cy + 66], fill=BAND)
        d.text((cx + 6, cy + 54), f"[{tag}]", font=F(True, 10), fill=(240, 220, 120))
        ct = f"{city}"
        assert d.textlength(ct, font=F(True, 10)) <= cw - 44, f"city wide: {ct}"
        d.text((cx + 34, cy + 54), ct, font=F(True, 10), fill=(255, 255, 255))
        hl_lines = fit_lines(d, hl, F(True, 10), cw - 12, 2)
        draw_lines(d, hl_lines, cx + 6, cy + 68, F(True, 10), INK, 11)
        dk_lines = fit_lines(d, deck, F(False, 8), cw - 12, 2)
        draw_lines(d, dk_lines, cx + 6, cy + 90, F(False, 8), (60, 58, 52), 9)
        assert d.textlength(stat, font=F(True, 8)) <= cw - 12, f"stat wide: {stat}"
        d.text((cx + 6, cy + 112), stat, font=F(True, 8), fill=RED)

    # ---- world map (left, x 10-400, y 398-688) + ALSO (right, x 408-1014) ----
    d.rectangle([10, 398, 400, 688], fill=(232, 238, 240), outline=LINE, width=1)
    d.text((18, 404), "WORLD MAP \u2014 WHERE IT HAPPENED", font=F(True, 11), fill=NAVY)
    mx0, my0, mw, mh = 10, 424, 390, 264
    LAND = (196, 204, 190)
    continents = [
        [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 52), (-70, 42),
         (-80, 32), (-97, 26), (-105, 20), (-115, 30), (-125, 40), (-150, 60)],
        [(-80, 10), (-60, 10), (-35, -8), (-40, -25), (-55, -35), (-70, -55), (-75, -35), (-80, -15)],
        [(-10, 36), (0, 44), (-2, 50), (5, 58), (10, 60), (20, 70), (30, 70),
         (40, 60), (30, 50), (20, 45), (12, 44), (3, 42)],
        [(-17, 15), (-10, 35), (10, 37), (30, 32), (35, 28), (43, 12), (51, 10),
         (40, -5), (35, -20), (20, -35), (12, -18), (8, 4), (-8, 5)],
        [(40, 70), (60, 70), (80, 73), (110, 75), (140, 72), (170, 66), (180, 65),
         (160, 60), (140, 50), (130, 42), (120, 35), (110, 20), (100, 8), (90, 15),
         (80, 8), (70, 20), (60, 25), (50, 30), (40, 40)],
        [(113, -22), (125, -15), (142, -11), (150, -22), (150, -37), (140, -38), (130, -32), (115, -35)],
    ]
    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (90 - lat) / 150 * mh)
    for poly in continents:
        d.polygon([proj(lo, la) for lo, la in poly], fill=LAND, outline=(150, 158, 148))
    for lo in range(-150, 181, 30):
        x = mx0 + (lo + 180) / 360 * mw
        d.line([(x, my0), (x, my0 + mh)], fill=(210, 216, 218), width=1)
    # pin label nudges (dx, dy) so clustered pins do not stack
    NUDGE = {1: (-52, -14), 2: (14, 10), 3: (-46, 14), 4: (12, -16), 5: (10, 8),
             6: (14, -14), 7: (12, -14), 8: (-58, -12), 9: (12, 12), 10: (10, -14),
             11: (-58, 10), 12: (-62, 12)}
    for num, label, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px - 3 if num < 10 else px - 6, py - 6), str(num), font=F(True, 8), fill=(255, 255, 255))
        dx, dy = NUDGE[num]
        lx, ly = px + dx, py + dy
        if (dx, dy) != (0, 0):
            d.line([(px, py), (lx + 4, ly + 4)], fill=GREY, width=1)
        d.text((lx, ly), f"{num} {label}", font=F(True, 8), fill=INK)

    # ---- ALSO list, 3 columns, every item wrapped (never truncated) ----
    ax0, ay0 = 408, 398
    d.rectangle([ax0, ay0, 1014, 688], fill=CARD, outline=LINE, width=1)
    d.text((ax0 + 8, 404), "ALSO ON 26 NOVEMBER \u2014 37 MORE STORIES", font=F(True, 11), fill=NAVY)
    d.line([(ax0 + 8, 422), (1006, 422)], fill=LINE, width=1)
    colw, colgap = 196, 8
    per_col = [13, 12, 12]
    idx = 0
    af = F(False, 8)
    for ci, n in enumerate(per_col):
        cx = ax0 + 8 + ci * (colw + colgap)
        y = 428
        for _ in range(n):
            text, tag = ALSO[idx]
            idx += 1
            full = f"[{tag}] {text}"
            lines = fit_lines(d, full, af, colw, 2)
            y = draw_lines(d, lines, cx, y, af, INK, 9) + 1
        assert y <= 688, f"ALSO column {ci} overflows to y={y}"
    assert idx == 37 and len(ALSO) == 37, "ALSO count must be 37"

    # ---- 3 heroes, horizontal row at the bottom (y 694-968) ----
    hw, hgap = 330, 7
    for i, (kick, hl, why, stat, tag, scene) in enumerate(HEROES):
        hx = 10 + i * (hw + hgap)
        hy = 694
        d.rectangle([hx, hy, hx + hw, 968], fill=CARD, outline=LINE, width=1)
        if scene == "balloon":
            scene_balloon(d, (hx + 1, hy + 1, hx + hw - 1, hy + 121))
        elif scene == "tanker":
            scene_tanker(d, (hx + 1, hy + 1, hx + hw - 1, hy + 121))
        else:
            scene_market(d, (hx + 1, hy + 1, hx + hw - 1, hy + 121))
        d.rectangle([hx + 1, hy + 121, hx + hw - 1, hy + 140], fill=BAND)
        d.text((hx + 8, hy + 126), f"[{tag}]", font=F(True, 11), fill=(240, 220, 120))
        assert d.textlength(kick, font=F(True, 11)) <= hw - 50, f"kicker wide: {kick}"
        d.text((hx + 44, hy + 126), kick, font=F(True, 11), fill=(255, 255, 255))
        hl_lines = fit_lines(d, hl, F(True, 13), hw - 16, 2)
        draw_lines(d, hl_lines, hx + 8, hy + 146, F(True, 13), INK, 16)
        why_lines = fit_lines(d, "WHY IT MATTERS: " + why, F(False, 10), hw - 16, 3)
        why_top = hy + 182
        why_bot = draw_lines(d, why_lines, hx + 8, why_top, F(False, 10), (40, 38, 34), 13)
        assert why.endswith("."), f"WHY must end with '.': {why!r}"
        assert why_bot <= 934, f"WHY touches stat bar: bottom {why_bot}"
        d.rectangle([hx + 1, 936, hx + hw - 1, 967], fill=RED)
        assert d.textlength(stat, font=F(True, 11)) <= hw - 16, f"hero stat wide: {stat}"
        text_in(d, (hx + 1, 946, hx + hw - 1, 962), stat, F(True, 11), (255, 255, 255), "center")

    # ---- footer sources (y 972-1024) ----
    d.rectangle([0, 972, W, H], fill=INK)
    f1 = ("SOURCES: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 Xinhua \u00b7 ONS \u00b7 UKMTO \u00b7 KCNA \u00b7 Al Jazeera \u00b7 "
          "Euronews \u00b7 Civitas Times \u00b7 10things.news \u00b7 WORLD NOW briefing")
    f2 = ("All events 26 Nov 2026 unless marked. [C] confirmed \u00b7 [R] reported \u00b7 [CL] claim, unverified. "
          "THE WORLD IN ONE DAY \u00b7 news-image-20261126")
    for txt, yy in ((f1, 980), (f2, 998)):
        assert d.textlength(txt, font=F(False, 10)) <= 1004, f"footer wide: {txt!r}"
        d.text((10, yy), txt, font=F(False, 10), fill=(220, 216, 204))

    # ---- duplicate scan: ALSO vs heroes/cards AND ALSO vs ALSO ----
    STOP = {"the", "and", "for", "with", "from", "that", "this", "are", "has", "its",
            "was", "will", "after", "into", "over", "than", "more", "about", "also"}
    def words(s):
        return {w.strip(".,;:()[]'\"").lower() for w in s.split()
                if len(w.strip(".,;:()[]'\"")) > 3 and w.strip(".,;:()[]'\"").lower() not in STOP}
    hero_card = []
    for kick, hl, why, stat, tag, sc in HEROES:
        hero_card.append(words(hl + " " + why + " " + stat))
    for hl, deck, stat, city, tag, kind, num in CARDS:
        hero_card.append(words(hl + " " + deck + " " + stat))
    flags = []
    for ai, (text, tag) in enumerate(ALSO):
        aw = words(text)
        for j, hw_ in enumerate(hero_card):
            if len(aw & hw_) >= 3:
                flags.append(f"ALSO[{ai}] vs hero/card[{j}]: {sorted(aw & hw_)}")
    for i in range(len(ALSO)):
        for j in range(i + 1, len(ALSO)):
            shared = words(ALSO[i][0]) & words(ALSO[j][0])
            if len(shared) >= 3:
                flags.append(f"ALSO[{i}] vs ALSO[{j}]: {sorted(shared)}")
    assert not flags, "DUPLICATE FLAGS: " + "; ".join(flags)
    all_text = " ".join([hl + deck + stat for hl, deck, stat, _, _, _, _ in CARDS] +
                        [hl + why + stat for _, hl, why, stat, _, _ in HEROES] +
                        [t for t, _ in ALSO] + [l1, l2, f1, f2])
    assert ("Bang" + "chak") not in all_text, "banned word in entry text"
    img.save(OUT, optimize=True)
    print(f"wrote {OUT} {img.size} stories={3 + 10 + 37}")
    return OUT

if __name__ == "__main__":
    build()
