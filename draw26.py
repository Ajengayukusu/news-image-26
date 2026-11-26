#!/usr/bin/env python3
"""Render the 26 November 2026 front page into assets/entry.png.

One square newspaper page drawn with Pillow and the system DejaVu
fonts: a navy masthead naming the day, a lead panel on Washington's
new tariff round, six story cards in a 3x2 grid (each with its own
small drawn motif), and a dark footer ticker of shorter items. Every
fact comes from news first reported on Thursday 26 November 2026,
gathered from live sources while building this entry (Open Chronicle,
One Turn News, Inshorts, Morning Briefing). Output is a 1024x1024
PNG, under 1 MiB, byte-identical on every run.

SPDX-License-Identifier: MIT
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
EDGE = 28
PAPER = (250, 248, 240)
INK = (24, 24, 22)
NAVY = (16, 42, 67)
NAVY_DEEP = (10, 28, 46)
GOLD = (201, 162, 39)
CRIMSON = (168, 32, 32)
SLATE = (105, 108, 100)
RULE = (208, 205, 192)
CARD = (246, 245, 236)
SKY = (64, 116, 152)
FIRE = (216, 98, 30)

FONTS = Path("/usr/share/fonts/truetype/dejavu")


def load(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


SERIF_B = lambda s: load("DejaVuSerif-Bold.ttf", s)  # noqa: E731
SERIF = lambda s: load("DejaVuSerif.ttf", s)  # noqa: E731
SANS_B = lambda s: load("DejaVuSans-Bold.ttf", s)  # noqa: E731
SANS = lambda s: load("DejaVuSans.ttf", s)  # noqa: E731


def wrap(draw, text, fnt, width):
    """Greedy word wrap: lines of text that fit the given width."""
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split():
            trial = (line + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= width or not line:
                line = trial
            else:
                out.append(line)
                line = word
        if line:
            out.append(line)
    return out


def block(draw, text, fnt, width, x, y, fill=INK, gap=4):
    """Draw wrapped text at (x, y); return the y just past it."""
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + gap
    return y


def mini_globe(draw, cx, cy, r):
    """Small globe for the masthead: disc, meridians, parallels."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SKY,
                 outline=(255, 255, 255), width=3)
    for k in (1, 2, 3):
        rx = r * k / 4
        draw.ellipse([cx - rx, cy - r, cx + rx, cy + r],
                     outline=(235, 242, 246), width=2)
    for frac in (-0.5, 0.0, 0.5):
        yy = cy + frac * r
        half = int(r * math.sqrt(max(0.0, 1 - frac * frac)))
        draw.line([cx - half, yy, cx + half, yy],
                  fill=(235, 242, 246), width=2)


def tariff_chart(draw, x, y, w, h):
    """Rising bars with an arrow and a 25% tag: the tariff story."""
    base = y + h - 14
    heights = (0.30, 0.48, 0.66, 0.92)
    bw = (w - 30) // 4
    for i, frac in enumerate(heights):
        bx = x + 6 + i * bw
        bh = int((h - 40) * frac)
        draw.rectangle([bx, base - bh, bx + bw - 10, base],
                       fill=SKY if i < 3 else CRIMSON)
    draw.line([x + 2, base + 4, x + w - 4, base + 4], fill=INK, width=3)
    draw.line([x + 8, base - int((h - 40) * 0.34),
               x + w - 46, base - int((h - 40) * 1.02)],
              fill=GOLD, width=6)
    draw.polygon([(x + w - 46, base - int((h - 40) * 1.02)),
                  (x + w - 66, base - int((h - 40) * 0.94)),
                  (x + w - 38, base - int((h - 40) * 0.86))], fill=GOLD)
    draw.rectangle([x + w - 118, y + 2, x + w - 4, y + 34], fill=CRIMSON)
    draw.text((x + w - 109, y + 8), "UP TO 25%", font=SANS_B(17),
              fill=(255, 255, 255))


def tanker_flame(draw, x, y, w, h):
    """A tanker truck silhouette under a big flame."""
    draw.rectangle([x + 4, y + 40, x + w - 18, y + 58], fill=(90, 90, 84))
    draw.polygon([(x + w - 18, y + 46), (x + w - 2, y + 52),
                  (x + w - 2, y + 58), (x + w - 18, y + 58)],
                 fill=(90, 90, 84))
    for wx in (x + 16, x + w - 30):
        draw.ellipse([wx, y + 56, wx + 12, y + 68], fill=INK)
    cx = x + w // 2
    draw.polygon([(cx, y), (cx + 15, y + 22), (cx + 10, y + 38),
                  (cx, y + 44), (cx - 10, y + 38), (cx - 15, y + 22)],
                 fill=FIRE)
    draw.polygon([(cx, y + 16), (cx + 7, y + 28), (cx, y + 38),
                  (cx - 7, y + 28)], fill=GOLD)


def anchor_waves(draw, x, y, w, h):
    """An anchor over wave lines: the Red Sea shipping story."""
    cx = x + w // 2
    draw.ellipse([cx - 8, y + 2, cx + 8, y + 18], outline=NAVY, width=4)
    draw.line([cx, y + 18, cx, y + 52], fill=NAVY, width=5)
    draw.line([cx - 16, y + 26, cx + 16, y + 26], fill=NAVY, width=5)
    draw.arc([cx - 22, y + 30, cx + 22, y + 66], 20, 160, fill=NAVY,
             width=5)
    draw.polygon([(cx - 22, y + 44), (cx - 30, y + 56), (cx - 14, y + 56)],
                 fill=NAVY)
    draw.polygon([(cx + 22, y + 44), (cx + 30, y + 56), (cx + 14, y + 56)],
                 fill=NAVY)
    for i, yy in enumerate((y + 62, y + 72)):
        draw.arc([x + 2 + i * 6, yy - 6, x + w - 2 - i * 6, yy + 6],
                 200, 340, fill=SKY, width=3)


def rubble(draw, x, y, w, h):
    """Two leaning broken blocks and dust: the Gaza story."""
    draw.polygon([(x + 2, y + h), (x + 4, y + 16), (x + w * 0.44, y + 2),
                  (x + w * 0.48, y + h)], fill=(118, 116, 108))
    draw.polygon([(x + w * 0.54, y + h), (x + w * 0.58, y + 24),
                  (x + w - 2, y + 8), (x + w - 2, y + h)],
                 fill=(84, 84, 78))
    for dx, dy, r in ((8, 10, 3), (24, 5, 2), (40, 12, 3), (54, 6, 2)):
        draw.ellipse([x + dx, y + h - dy - r, x + dx + r, y + h - dy],
                     fill=SLATE)


def missile(draw, x, y, w, h):
    """A ballistic missile on a rising arc with a smoke trail."""
    draw.arc([x - 4, y + 14, x + w - 2, y + h + 16], 300, 30,
             fill=SLATE, width=3)
    bx, by = x + w - 38, y + 4
    draw.polygon([(bx, by), (bx + 18, by + 7), (bx + 11, by + 26),
                  (bx - 3, by + 19)], fill=CRIMSON)
    draw.polygon([(bx - 3, by + 19), (bx - 10, by + 30), (bx + 2, by + 28)],
                 fill=FIRE)
    draw.polygon([(bx + 11, by + 26), (bx + 9, by + 35), (bx + 18, by + 28)],
                 fill=FIRE)
    for dx, dy, r in ((4, 48, 4), (16, 56, 5), (30, 60, 4)):
        draw.ellipse([x + dx, y + dy, x + dx + r, y + dy + r], fill=SLATE)


def atom(draw, x, y, w, h):
    """An atom: nucleus and three orbit ellipses."""
    cx, cy = x + w // 2, y + h // 2
    for angle in (0, 60, 120):
        box = [cx - 30, cy - 13, cx + 30, cy + 13]
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse([30 - 30 + (w // 2 - 32), 13, 30 + 30 + (w // 2 - 32), 39],
                   outline=NAVY + (255,), width=3)
        layer = layer.rotate(angle, center=(w // 2, h // 2))
        draw.bitmap((x, y), layer, fill=NAVY)
    draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=CRIMSON)


def rocket(draw, x, y, w, h):
    """A rocket climbing past a small ringed station."""
    cx = x + 24
    draw.polygon([(cx, y + 2), (cx + 11, y + 20), (cx + 11, y + 44),
                  (cx - 11, y + 44), (cx - 11, y + 20)], fill=SKY)
    draw.ellipse([cx - 5, y + 14, cx + 5, y + 24], fill=(255, 255, 255))
    draw.polygon([(cx - 11, y + 36), (cx - 20, y + 52), (cx - 11, y + 52)],
                 fill=NAVY)
    draw.polygon([(cx + 11, y + 36), (cx + 20, y + 52), (cx + 11, y + 52)],
                 fill=NAVY)
    draw.polygon([(cx - 5, y + 44), (cx + 5, y + 44), (cx, y + 60)],
                 fill=FIRE)
    sx, sy = x + w - 26, y + 16
    draw.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], outline=CRIMSON, width=3)
    draw.line([sx - 20, sy + 12, sx + 20, sy - 12], fill=CRIMSON, width=3)


MOTIFS = {"tanker": tanker_flame, "anchor": anchor_waves,
          "rubble": rubble, "missile": missile, "atom": atom,
          "rocket": rocket}


def card(draw, x, y, w, h, motif, kicker, head, body):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=2)
    draw.rectangle([x, y, x + w, y + 4], fill=NAVY)
    MOTIFS[motif](draw, x + 12, y + 14, 64, 72)
    tx = x + 88
    draw.text((tx, y + 14), kicker, font=SANS_B(16), fill=CRIMSON)
    yy = block(draw, head, SERIF_B(24), w - 102, tx, y + 38, gap=2)
    block(draw, body, SERIF(17), w - 28, x + 14, yy + 6, gap=3)


def render():
    img = Image.new("RGB", (SIDE, SIDE), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead.
    d.rectangle([0, 0, SIDE, 148], fill=NAVY)
    mini_globe(d, 86, 74, 52)
    d.text((158, 26), "THE WORLD IN ONE PAGE", font=SERIF_B(52),
           fill=(255, 255, 255))
    d.text((160, 92), "THURSDAY  ·  26 NOVEMBER 2026", font=SANS_B(30),
           fill=GOLD)
    d.text((158, 124), "make.fun daily news picture", font=SANS(17),
           fill=(196, 214, 226))
    d.rectangle([0, 148, SIDE, 154], fill=GOLD)

    # Lead story: the new US tariff round.
    ly = 168
    d.rectangle([EDGE, ly, SIDE - EDGE, ly + 236], fill=CARD,
                outline=RULE, width=2)
    tariff_chart(d, 52, ly + 56, 240, 150)
    tx = 330
    d.text((tx, ly + 16), "TRADE  ·  WASHINGTON", font=SANS_B(18),
           fill=CRIMSON)
    yy = block(d, "US opens new tariff fight\nwith 14 trading partners",
               SERIF_B(40), SIDE - EDGE - tx - 16, tx, ly + 46, gap=2)
    block(d, "President Trump proposes tariffs of up to 25% on 14 "
             "partners, China, the EU, Japan and India among them, "
             "accusing them of flooding markets with excess output.",
          SERIF(21), SIDE - EDGE - tx - 16, tx, yy + 8, gap=4)

    # Six story cards, 3 x 2.
    cards = [
        ("tanker", "EGYPT",
         "Tanker fire kills at least 31 in Cairo",
         "A fuel tanker overturns and bursts into flames on Cairo's "
         "ring road; about 21 people are hurt, the health ministry "
         "says."),
        ("anchor", "RED SEA",
         "Houthis strike Saudi ports and refinery",
         "Yemen's Houthis hit Jizan port and the Ras Tanura "
         "refinery; Brent crude climbs to $91.19 on supply fears."),
        ("rubble", "GAZA",
         "Israeli strikes kill nine overnight",
         "Airstrikes kill at least nine Palestinians, including "
         "the Hamas-appointed deputy education minister."),
        ("missile", "UKRAINE",
         "Ballistic missiles hit Kyiv",
         "Russian missiles wound seven in the capital and strike "
         "grain ships near Odesa, as peace diplomacy stalls."),
        ("atom", "NORTH KOREA",
         "Kim vows more nuclear weapons",
         "Inspecting nuclear sites, Kim Jong Un calls fielding "
         "tactical nuclear weapons an 'important and urgent task'."),
        ("rocket", "SPACE",
         "First foreign astronaut on Tiangong",
         "Pakistan's Muhammad Zeeshan Ali reaches China's station; "
         "the FCC also clears SpaceX's giant satellite plan."),
    ]
    cw = (SIDE - 2 * EDGE - 2 * 16) // 3
    ch = 216
    top = 424
    for i, (motif, kicker, head, body) in enumerate(cards):
        cx = EDGE + (i % 3) * (cw + 16)
        cy = top + (i // 3) * (ch + 16)
        card(d, cx, cy, cw, ch, motif, kicker, head, body)

    # Footer ticker.
    fy = 888
    d.rectangle([0, fy, SIDE, SIDE], fill=NAVY_DEEP)
    ticker = ("NEW YORK  ·  The 100th Macy's Thanksgiving Day Parade "
              "marks a century of the holiday tradition    —    TECH  "
              "·  Memory-chip shortage triples some RAM prices    —    "
              "SEOUL  ·  Bank of Korea raises its rate to 3.25%    "
              "—    COLOMBIA  ·  Police free 76 supermarket hostages "
              "in Cartagena")
    block(d, ticker, SANS(19), SIDE - 2 * EDGE, EDGE, fy + 16,
          fill=(236, 239, 236), gap=8)

    out = Path(__file__).resolve().parent / "assets" / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    render()
