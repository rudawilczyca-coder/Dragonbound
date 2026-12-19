#!/usr/bin/env python3
"""The White Stair, Dragonbound T83. Run with --render for a 2x PNG + ink proof.

No external assets. Python 3.11+; rendering needs Chrome CDP, websockets, Pillow
and numpy. Source: sessions/2026-12-04_the_rime_horn_turns.md:690–877.
The plan widens the shelf and compresses the long approaches. Dimensions,
not the spacing of the symbols, govern. The ridge fans are alternatives.
"""

import argparse
import asyncio
import base64
import itertools
import json
import random
import urllib.request
import xml.etree.ElementTree as ET
from html import escape
from io import BytesIO
from math import cos, pi, sin
from pathlib import Path

W, H = 1800, 2160
OUT = Path(__file__).resolve().parents[2] / "reference" / "white_stair_border_notch_t83"
INK, PANEL, PAPER, NOTE = "#081522", "#102434", "#f7f0dc", "#c1d6df"
GOLD, RUST, ROSE, ICE, LINE = "#f5c678", "#ffab70", "#ffbea9", "#88f2ff", "#486476"
WHITE = "#eefcff"
svg = []
add = svg.append
rng = random.Random(83)
u = rng.uniform
pick = rng.choice


def fmt(n):
    return f"{n:.2f}".rstrip("0").rstrip(".")


def path(d, stroke="none", sw=1, fill="none", alpha=1, dash=""):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{alpha}"{extra}/>')


def points(p):
    return "M" + " ".join(f"{fmt(x)},{fmt(y)}" for x, y in p)


def poly(p, fill, stroke="none", sw=1, alpha=1):
    path(points(p) + "Z", stroke, sw, fill, alpha)


def line(p, col, sw=1, alpha=1, dash=""):
    path(points(p), col, sw, alpha=alpha, dash=dash)


def rect(x, y, w, h, fill="none", stroke="none", sw=1, bg=False):
    cls = ' class="bg"' if bg else ""
    add(
        f'<rect{cls} x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def circle(x, y, r, fill, stroke="none", sw=1, alpha=1):
    add(
        f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{alpha}"/>'
    )


def group(x=0, y=0, s=1, a=0):
    add(f'<g transform="translate({x} {y}) rotate({a}) scale({s})">')


def end():
    add("</g>")


def text(x, y, copy, size=21, col=NOTE, style="sans", anchor="start", tracking=0):
    add(
        f'<text x="{x}" y="{y}" class="{style}" font-size="{size}" fill="{col}" text-anchor="{anchor}" letter-spacing="{tracking}">{escape(copy)}</text>'
    )


def caps(x, y, copy, col=GOLD, size=17, tracking=2.6, anchor="start"):
    text(x, y, copy, size, col, "caps", anchor, tracking)


def star(x, y, r, col, core=INK):
    p = []
    for i in range(16):
        k = r * (0.25 if i % 2 else 0.58 if i % 4 else 1)
        p.append((x + k * cos(i * pi / 8), y + k * sin(i * pi / 8)))
    poly(p, col, core, 0.9)
    circle(x, y, r * 0.15, core)


def lead(p, col=GOLD):
    line(p, INK, 4, 0.78)
    line(p, col, 1.65)
    x, y = p[-1]
    circle(x, y, 5, INK, col, 1.6)
    circle(x, y, 1.8, col)


def block(x, y, heading, lines, col=PAPER):
    text(x, y, heading, 29, col, "book")
    for i, s in enumerate(lines):
        text(x, y + 32 + 27 * i, s, 20.5)


def defs():
    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" stroke-linejoin="round" stroke-linecap="round">'
    )
    add("<title>The White Stair — Winter Border Notch | Dragonbound • Turn 83</title>")
    add(
        "<desc>North is up. A silent quarrel stops two riders above a gorge. Eris rounds the blind bend sixty yards behind them. The right margin shows the shelf looking north, and the bolt in the boundary pine.</desc>"
    )
    add("""<style>
    text{font-family:'Segoe UI',Candara,Calibri,'Liberation Sans',sans-serif}
    .book,.italic{font-family:'Palatino Linotype','Book Antiqua',Georgia,'Liberation Serif',serif}
    .italic{font-style:italic}.caps{font-weight:600}
    </style><defs>""")
    for ident, colors, axis in [
        ("sky", ["#d0ebf2", "#fffef0", "#a9cfdf", "#668799"], "v"),
        ("road", ["#354f62", "#97aeb7", "#738e9e", "#a3b6bc", "#496071"], "h"),
        ("ice", ["#102534", "#245074", "#438fb2", "#a6ebf5"], "h"),
        ("cliff", ["#547085", "#273f55", "#0b1a2a", "#071420"], "h"),
        ("glass", ["#3285ab", "#f8ffff", "#75f7ff", "#288ada", "#114577"], "v"),
        ("glow", ["#ecffff", "#3be7ff", "#27caff"], "r"),
        ("coal", ["#ef5140", "#962337", "#4d1128"], "h"),
        ("wine", ["#9a332f", "#651c2c", "#33182b"], "h"),
        ("copper", ["#e18644", "#94412d", "#51202a"], "h"),
        ("ash", ["#637686", "#344859", "#172331"], "h"),
        ("mist", ["#25445a", "#152e41", "#0a1b2b"], "v"),
    ]:
        tag = "radialGradient" if axis == "r" else "linearGradient"
        orient = ' x2="0" y2="1"' if axis == "v" else ""
        add(f'<{tag} id="{ident}"{orient}>')
        for i, c in enumerate(colors):
            opacity = [1, 0.4, 0][i] if axis == "r" else 1
            add(
                f'<stop offset="{i / (len(colors) - 1):.2f}" stop-color="{c}" stop-opacity="{opacity}"/>'
            )
        add(f"</{tag}>")
    add('<clipPath id="map"><rect x="56" y="218" width="1080" height="1868"/></clipPath>')
    add("</defs>")


def dragon():
    # A little heraldic wyvern in the cloud glare, viewed from below.
    group(1260, 112, 1.04)
    circle(0, 0, 67, "none", LINE, 1)
    circle(0, 0, 58, "none", LINE, 1)
    for side in (1, -1):
        add(f'<g transform="scale({side} 1)">')
        path(
            "M4 -5 Q19 -16 31 -38 L94 -53 Q70 -37 74 -19 Q55 -21 51 -2 Q38 -8 31 9 Q18 2 6 14Z",
            WHITE,
            1.8,
            "#568aa5",
        )
        path("M5 -4 L31 -38 L94 -53 L35 -32 L51 -2 L30 -28 L31 9 L25 -19Z", fill="#d1f6ff")
        path("M74 -19 L31 -36 L9 3 M14 6L21 16L32 18L23 22L13 19", WHITE, 1.7)
        end()
    path(
        "M-9 9 Q-7 -7 -4 -14 L-11 -30 L-5 -27 L0 -45 L5 -27 L11 -30 L5 -13 Q13 3 7 15 C4 29 -25 36 -8 48 C8 60 23 37 12 34 Q28 36 13 50 L18 48 Q-5 69 -21 47 C-31 32 -3 27 -9 9Z",
        WHITE,
        1.4,
        "#b5e1ec",
    )
    path("M0 -20L3 6L-2 16 L-4 0Z", fill="#5184a1")
    for x, y, r in ((-83, 23, 7), (80, 16, 10), (45, 45, 5), (-36, 56, 4)):
        star(x, y, r, ICE)
    end()


def header():
    rect(0, 0, W, H, INK, bg=True)
    rect(26, 26, W - 52, H - 52, stroke="#725f46", sw=1.4)
    for x, y in ((26, 26), (1774, 26), (26, 2134), (1774, 2134)):
        star(x, y, 13, GOLD)
    group(131, 115)
    for radius in [43, 51]:
        circle(0, 0, radius, "none", LINE, 1.3)
    for i in range(32):
        group(a=i * 11.25)
        line([(0, 42), (0, 50 if i % 4 else 54)], GOLD, 1.2)
        end()
    for i in range(8):
        group(a=i * 45)
        r = 34 if i % 2 else 58
        poly([(0, -r), (9, 0), (-9, 0)], INK, GOLD, 1.3)
        poly([(0, -r), (9, 0), (0, 0)], GOLD if not i else NOTE)
        end()
    circle(0, 0, 9, INK, GOLD, 2)
    circle(0, 0, 4, ICE)
    end()
    for x, y, t in ((131, 50, "N"), (131, 193, "S"), (59, 122, "W"), (203, 122, "E")):
        text(x, y, t, 18, GOLD, "book", "middle")
    caps(248, 69, "DRAGONBOUND    /    TURN 83", GOLD, 19, 4)
    text(244, 143, "The White Stair", 84, PAPER, "book", tracking=1)
    caps(249, 185, "WINTER BORDER NOTCH", NOTE, 22, 6)
    line([(1136, 55), (1136, 184)], LINE, 1.2)
    dragon()
    caps(1380, 76, "PRINCE   /   OFF MAP", ICE, 18, 2)
    for i, t in enumerate(
        [
            "40 ft  ·  high in northern cloud",
            "Miles beyond the sentries’ sight",
            "Mind-linked to Aurelie",
        ]
    ):
        text(1380, 111 + i * 28, t, 20)
    caps(57, 2118, "SOUTH    /    THE RIME-HORN", NOTE, 15, 3)
    caps(1744, 2118, "THE WHITE STAIR     •     83", GOLD, 15, 3, "end")
    line([(445, 2112), (1355, 2112)], LINE)
    star(900, 2112, 10, GOLD)


def ridge(side):
    # Broken arêtes with engraved, tapered gullies descending into the col.
    add(f'<g transform="translate({56 if side == 1 else 1136} 0) scale({side} 1)">')
    peaks = [
        (-10, 332),
        (44, 315),
        (84, 265),
        (116, 292),
        (136, 277),
        (210, 342),
        (234, 328),
        (287, 384),
        (312, 355),
        (370, 409),
        (402, 398),
        (467, 465),
        (514, 493),
    ]
    peaks = [(x, int(y + u(-17, 17))) for x, y in peaks]
    poly(peaks + [(496, 570), (301, 520), (0, 497)], "#314e68")
    for j, ((x, y), (xx, yy)) in enumerate(itertools.pairwise(peaks)):
        foot = (x + u(-66, 49), u(504, 550))
        mid = ((x + xx) / 2 + u(-21, 21), (y + yy) / 2 + u(25, 67))
        poly([(x, y), (xx, yy), foot], pick(["#567995", "#456582", "#87acc3"]))
        poly([(x, y), mid, foot], pick(["#1d3952", "#233c54", "#304f6c"]))
        poly([(x, y), (xx, yy), mid], WHITE if j % 2 else "#bedce9")
        for _ in range(16):
            k = u(0.01, 0.99)
            a, b = x + (xx - x) * k, y + (yy - y) * k
            f = u(0.14, 0.85)
            poly(
                [(a, b), (a + u(1, 6), b + 2), (a + (foot[0] - a) * f, b + (foot[1] - b) * f)],
                pick([WHITE, "#cde8f7", "#6d98b8"]),
                alpha=0.64,
            )
    line(peaks, "#ffffff", 3.5)
    end()


def mountain():
    rect(56, 218, 1080, 325, "url(#sky)")
    for _ in range(150):
        x, y = u(50, 1120), u(330, 521)
        if 382 < x < 713 and y < 380:
            y += 55
        line([(x, y), (x + u(7, 95), y + u(-9, 1))], pick([WHITE, "#729eb6"]), u(0.6, 2), 0.38)
    for side in (1, -1):
        ridge(side)
    # Black slate falls away in stepped fractures under the snow.
    for side in (1, -1):
        add(f'<g transform="translate({56 if side == 1 else 1136} 0) scale({side} 1)">')
        p = [
            (0, 431),
            (62, 453),
            (103, 432),
            (136, 449),
            (228, 459),
            (253, 474),
            (300, 462),
            (326, 490),
            (387, 470),
            (450, 498),
        ]
        poly(p + [(440, 658), (334, 606), (305, 548), (40, 529), (0, 519)], PANEL)
        for i in range(44):
            x = i * 10
            y = 434 + x * 0.135 + u(-13, 19)
            poly(
                [(x, y), (x + u(16, 43), y + 3), (x + u(18, 59), y + u(32, 78))],
                pick(["#162737", "#263e50", "#0a1b2a", "#365168"]),
            )
            line([(x, y), (x + 32, y + 24), (x + 35, y + 48)], "#7a9baa", 1, 0.6)
        end()
    caps(596, 266, "WINTER COURT", "#17374a", 25, 6, "middle")
    text(596, 303, "40 miles of open glacier to Frost-Hollow", 23, "#1f4154", "italic", "middle")
    caps(596, 355, "WHITE NOTCH", "#173749", 17, 3, "middle")


def hillside():
    # Negative space in the outer margins is reserved for marginalia.
    for j in range(16):
        p = []
        for y in range(534, 1420, 19):
            x = 378 + j * 8 + sin(y / 49 + j * 0.15) * 9 + u(-5, 5)
            p.append((x, y))
        line(p, "#4e91ac", 1, 0.35)
    for j in range(14):
        p = [(709 + j * 8 + sin(y / 34 + j * 0.32) * 9 + u(-5, 5), y) for y in range(530, 1481, 18)]
        line(p, "#537998", 0.95, 0.38)
    for y in range(605, 1395, 52):
        x = round(u(366, 413))
        p = [
            (x, y + 25),
            (x + 27, y - 49),
            (475, y - 33),
            (506, y + 27),
            (487, y + 97),
            (x + 51, y + 57),
        ]
        poly(p, "url(#ice)")
        for i in range(9):
            a, b = u(x + 12, 454), y + u(-19, 32)
            poly(
                [(a, b), (a + u(6, 22), b - u(13, 44)), (a + u(11, 60), b + u(20, 78))],
                pick(["#204964", "#a4edff", "#4da0c4", "#5893aa"]),
                alpha=0.65,
            )
        for i in range(5):
            a, b = u(447, 483), y + u(-10, 25)
            d = u(27, 77)
            poly([(a - 6, b), (a + 7, b + 2), (a + 6, b + d)], "#90d1e0", WHITE, 0.7)
            line([(a + 5, b + 6), (a + 6, b + d + 20)], ICE, 1)
            circle(a + 6, b + d + 26, 2.2, WHITE)
    # East-facing cliff, receding to black. Short hachures denote the lip.
    poly([(670, 529), (816, 542), (817, 1452), (633, 1588), (568, 1511)], "url(#cliff)")
    for y in range(538, 1460, 9):
        x = 692 + u(-3, 7)
        d = u(24, 106)
        poly(
            [(x, y), (x + 6, y + 11), (x + d, y + u(36, 109))],
            pick(["#080f1f", "#132b40", "#648298"]),
            alpha=0.72,
        )
    for _ in range(250):
        x, y = u(741, 804), u(605, 1483)
        poly(
            [(x, y), (x + u(2, 8), y + 3), (x + 4, y + u(4, 13))],
            pick(["#425974", "#7596ac"]),
            alpha=0.55,
        )
    # Lower granite shoulder. Radial slabs hide the trailing file from the notch.
    for i in range(42):
        x, y = u(354, 440), u(1319, 1455)
        poly(
            [(x, y), (x + u(0, 37), y - 21), (x + u(11, 46), y + 21), (x - u(0, 45), y + 93)],
            pick(["#334756", "#233847", "#4b6170", "#152738"]),
            "#67818f",
            0.75,
        )
    for k in range(9):
        path(f"M{244 + k * 9} 1310 q200 30 49 205 l-200 210", "#738899", 1, alpha=0.4)


def shelf():
    west = [(493, 487)] + [(int(u(482, 497)), y) for y in range(527, 1390, 23)]
    east = [(696, 483)] + [(int(u(688, 702)), y) for y in range(527, 1430, 23)]
    inner = points(west) + " Q480 1420 386 1488 L152 1769 Q70 1871 182 1996 L293 2116"
    outer = points(east) + " Q688 1480 547 1615 L334 1853 Q309 1883 382 1944 L579 2110"
    road = (
        inner
        + " L579 2116 L382 1944 Q309 1883 334 1853 L547 1615 Q688 1480 694 1424 "
        + points(east[::-1]).replace("M", "L")
        + " L628 451 L574 464 Z"
    )
    path(road, fill="url(#road)")
    add(
        f'<defs><clipPath id="road-bed"><path d="{road}"/></clipPath></defs><g clip-path="url(#road-bed)">'
    )
    for _ in range(1500):
        x, y = (u(480, 700), u(487, 1440)) if _ < 1020 else (u(98, 695), u(1400, 2100))
        d = u(4, 35)
        poly(
            [(x, y), (x + u(1, 11), y + 5), (x + u(-14, 9), y + d)],
            pick([WHITE, "#294659", "#54758d", "#d5e5e2"]),
            alpha=u(0.1, 0.45),
        )
    end()
    line(west, "#dbfdff", 2.4)
    path(outer, INK, 9, alpha=0.8)
    path(outer, "#e7ece3", 3)
    path(inner, "#ccebf1", 2.5)
    for y in range(556, 1418, 18):
        line([(701, y), (715, y + 8)], NOTE, 1.5)
    for y in range(740, 1350, 145):
        x = 759
        path(f"M{x - 11} {y} q20 39 9 90", GOLD, 2.6)
        poly([(x - 2, y + 98), (x - 11, y + 73), (x - 2, y + 79), (x + 10, y + 73)], GOLD)


def hoof(x, y, shod, s=1, a=0):
    group(x, y, s, a)
    if shod:
        path("M-5 5C-12 -12 12 -12 5 5", INK, 3.9)
        path("M-5 5C-12 -12 12 -12 5 5", "#f2cb98", 1.1)
    else:
        path("M-4 5C-12 -10 12 -10 4 5L0 2Z", "#093546", 2.1, ICE)
    end()


def tracks():
    for i in range(38):
        y = 777 + i * 17
        for lane in (553 - 32 * (i / 38) ** 1.15, 651):
            x = lane + (-9 if i % 2 else 9)
            # A bright bearing crosses the older trail; break the hoof motif
            # at that crossing rather than draw a glyph through the arrow.
            if abs(x - (494 + 94 * (y - 574) / 842)) > 13:
                hoof(x, y, True, 0.94, (-1) ** i * 10)
    for i in range(8):
        for lane in (522, 654):
            hoof(lane - 12 * i + (-5 if i % 2 else 5), 1410 + i * 14, True, 0.9, 39)
    path("M596 1406L600 688 Q597 617 534 569 Q554 491 594 388", "#123f54", 12, alpha=0.4)
    path("M596 1406L600 688 Q597 617 534 569 Q554 491 594 388", ICE, 3, alpha=0.7, dash="2 6")
    for i in range(44):
        hoof(598 + (-6 if i % 2 else 6), 1403 - i * 17, False, 0.94)
    for i in range(15):
        y = 653 - i * 17
        x = 534 + (y - 570) * 0.73 if y >= 570 else 534 + (570 - y) * 0.33
        hoof(x + (-6 if i % 2 else 6), y, False, 0.94, -23 if y >= 570 else 16)
    path("M583 398L595 378L602 402", "#13465f", 3.2, ICE)


def mounted(x, y, role, s=1, a=0):
    # Dorsal view: muzzle north, saddle and cloak over the withers.
    group(x, y, s, a)
    hide, trim, cloth = {
        "brille": ("#a35132", ROSE, "#205686"),
        "lucien": ("#984728", RUST, "url(#copper)"),
        "eris": ("#111524", GOLD, "url(#coal)"),
        "caelum": ("#a8bac1", WHITE, "#354c5d"),
        "pack": ("#705041", "#edcea3", "#97724e"),
        "lead": ("#86563e", GOLD, "#997150"),
        "guard": ("#432f2c", "#d6ad72", "#673138"),
    }[role]
    path("M-6 22 Q-15 42 -4 64 Q-4 53 8 42 L5 25", INK, 3, "#221d25")
    path(
        "M-12 -27 C-35 -19 -19 4 -24 20 Q-25 48 0 41 Q25 48 24 20 C19 4 35 -19 12 -27 L9 -55 Q0 -66 -9 -55Z",
        INK,
        5,
        hide,
    )
    path(
        "M-13 -26 C-33 -15 -16 10 -22 23 Q-21 38 -7 38 M13 -26 C33 -15 16 10 22 23 Q21 38 7 38",
        trim,
        2.5,
    )
    path(
        "M-8 -55L-11 -42L-18 -48L-14 -32L-10 -29L0 -14L10 -29L14 -32L18 -48L11 -42L8 -55Z",
        INK,
        2.3,
        hide,
    )
    path("M-9 -48 H9 M-13 -37 Q1 -32 13 -37 M-11 -38 L-19 0 M11 -38 L19 0", trim, 1.9)
    path("M-4 -36 Q8 -24 -1 -12 L-6 -18Z", fill=INK)
    if role in ("pack", "lead"):
        rect(-33, -13, 66, 34, cloth, INK, 4)
        rect(-30, -11, 60, 30, "none", trim, 2.4)
        path("M-17 -11V19 M17 -11 V19 M-30 4 H30", INK, 3.5)
        if role == "lead":
            rect(-18, -16, 36, 32, "#aa5627", GOLD, 3)
            path("M-19 -15 L-23 4L-12 -1L-8 7L2 0L12 6L24 -13Z", INK, 1.7, "#e2dbce")
    else:
        path("M0 -13 Q-33 -16 -29 6 L-25 31 L-11 28 L1 38 L24 28 L29 5 Q33 -16 0 -13Z", INK, 4, cloth)
        path("M-26 3L-22 28L-12 25L1 34L21 25L26 3 M-3 -5L-17 22 M3 -5L13 22", trim, 2)
        circle(0, -6, 13, INK, trim, 2)
        if role == "brille":
            star(0, -6, 16, "#8bf5ff", "#124769")
        elif role == "eris":
            path("M0 4 Q-13 1 -5 -11 L-3 -6 L2 -18 Q3 -9 8 -6 Q12 2 0 4Z", fill=GOLD)
        else:
            circle(0, -6, 7, trim)
        if role == "lucien":
            path("M-20 1L-34 -11L-33 -32", INK, 12)
            path("M-20 1L-34 -11L-33 -32", RUST, 7)
            path("M-37 -29 L-41 -40 L-38 -42 L-38 -49 L-29 -48 L-26 -36 L-32 -29Z", INK, 1.8, "#ffdeaf")
    end()


def bristlecone():
    group(494, 574)
    wood = "M-31 43 Q7 22 -6 5 T-48 -30 L-43 -60 L-35 -40 L-19 -36 L-23 -23 L-12 -15 L7 -34 L21 -57 L17 -27 L-2 -6 L6 4 Q14 27 30 29L5 29L-3 49L-6 32Z"
    path(wood, INK, 3, "#b28b68")
    path(
        "M-43 -53L-42 -33L-31 -23L-61 -29L-78 -50 M-15 -18L-5 -48L-16 -64 M-3 -32L9 -48M-61 -29L-82 -23L-93 -28M-8 26L-45 19L-60 31 M-46 20L-65 8",
        "#c5a789",
        4,
    )
    path("M-20 34Q10 22 -3 2L-40 -29 M-7 -11L14 -30L17 -44 M-40 -37L-29 -33", "#f7dec1", 2)
    for i in range(12):
        x, y = u(-48, 21), u(11, 42)
        line([(x, y), (x + u(2, 10), y - 6)], "#ffd89b", 2.4)
    circle(0, 0, 61, "url(#glow)")
    path("M0 0L51 -23 L63 -37 L35 -27 L0 -4Z", WHITE, 1.5, "url(#glass)")
    star(0, 0, 20, WHITE, "#38deff")
    end()


def scene():
    # Broad, deliberately unlocated fire sectors: no visible sentry symbol.
    for x, xx in [(168, 289), (906, 1031)]:
        poly([(x, 366), (xx, 371), (494, 574)], "#67ebff", alpha=0.27)
        for k in [x, xx]:
            line([(k, 368), (494, 574)], "#124e68", 3, 0.85, "8 8")
            line([(k, 368), (494, 574)], ICE, 1.45, 1, "8 8")
    group(474, 474)
    for x, y, w in [(0, 12, 35), (-7, -1, 29), (0, -14, 22), (4, -25, 15)]:
        poly(
            [(x - w, y + 5), (x - w + 5, y - 7), (x + 8, y - 10), (x + w, y - 4), (x + w - 1, y + 7)],
            "#6d7f84",
            INK,
            2.7,
        )
        line([(x - w + 4, y - 5), (x + 8, y - 10), (x + w - 2, y - 5)], WHITE, 3.4)
    path("M0 -32L-7 -17L1 -10L-5 5L5 16", INK, 3)
    end()
    bristlecone()
    sight = [(588, 1416), (494, 574)]
    line(sight, "#501e26", 7, 0.83)
    line(sight, GOLD, 3.5)
    for t in (0.19, 0.45, 0.71):
        group(588 - 94 * t, 1416 - 842 * t, 1, -6.37)
        poly([(0, -13), (-8, 8), (0, 4), (8, 8)], GOLD, "#572a24", 1.5)
        end()
    mounted(553, 720, "brille", 1.06)
    mounted(652, 720, "lucien", 1.06)
    mounted(588, 1416, "eris", 1.15, 13)
    train = ["caelum", "lead"] + ["pack"] * 3 + ["guard"] * 4
    assert train.count("guard") == 4 and sum(r in ("lead", "pack") for r in train) == 4
    for i, r in enumerate(train):
        mounted(522 - i * 38, 1484 + i * 43, r, 0.43 if i else 0.50, 41 if i < 8 else 22)
    # Buried rib and the fall to the east. The wreck is NOT on the road.
    poly(
        [(172, 1926), (233, 1877), (249, 1888), (309, 1858), (275, 1897), (281, 1903), (197, 1954)],
        "#103453",
        "#6cc8e1",
        3,
    )
    path("M181 1930L234 1894L240 1907L282 1880", "#568eac", 4)
    path("M288 1907 Q391 1873 481 1947", GOLD, 2.8, dash="10 8")
    poly([(492, 1956), (468, 1950), (477, 1943), (478, 1931)], GOLD)
    group(590, 1954, 1, 18)
    for _ in range(78):
        x, y = u(-134, 134), u(-74, 74)
        poly(
            [(x, y), (x + u(3, 15), y + 4), (x + u(-6, 7), y + u(6, 16))],
            pick(["#395568", "#4d6378", "#786347", "#172f41"]),
        )
    path("M-69 31L-77 -28 L-83 -43 Q-6 -62 48 -40 L39 20 L24 28Z", "#baa47e", 2.3, "#090d16")
    for x in (-60, -28, 4):
        rect(x, -30, 24, 28, "#263946", "#cfb081", 1.7)
    path(
        "M-92 34Q-80 48 -50 44 L-23 42L-11 52M5 43L58 41L70 32 M-78 -40L44 -40 M-70 12L38 12",
        "#c3ab88",
        2.6,
    )
    path("M-10 -51 L-18 -21L-5 -11L-24 4L-19 35", INK, 6)
    group(80, 3, 1, -42)
    rect(-28, -19, 56, 38, "#75412a", GOLD, 3)
    path("M-18 -19V19 M18 -19V19 M-27 -6H27", GOLD, 3)
    rect(-4, -7, 8, 9, GOLD)
    end()
    end()


def map_labels():
    block(86, 572, "Treaty cairn", ["Frost-split on black slate", "10 paces from the halt"])
    lead([(287, 563), (330, 563), (396, 495), (442, 478)], PAPER)
    block(
        86,
        697,
        "Bristlecone pine",
        ["Blue ice in the bare trunk", "2 yd (6 ft) from Brille’s nose"],
        ICE,
    )
    lead([(313, 688), (352, 688), (420, 587), (475, 574)], ICE)
    block(86, 838, "Aurelie & Brille", ["Copper-bay mare", "Halted against the wall"], ROSE)
    lead([(298, 830), (350, 830), (429, 741), (516, 721)], ROSE)
    block(86, 1006, "West glacier", ["Meltwater strings fall", "from a cracking cornice."], ICE)
    lead([(260, 998), (342, 998), (438, 968)], ICE)
    block(
        86,
        1174,
        "The sightline",
        ["60 yd (180 ft) up the chute", "Eris sees past the saddles", "to the rime on the pine."],
        GOLD,
    )
    lead([(271, 1166), (342, 1166), (421, 1117), (555, 1117)])
    block(86, 1394, "Blind bend", ["Lower granite buttress", "The train is still turning."])
    lead([(252, 1386), (286, 1386), (341, 1415)], PAPER)
    block(836, 570, "Winter’s ridges", ["Glare on both crests", "No shooter in sight"], ICE)
    lead([(828, 554), (797, 524), (939, 396)], ICE)
    block(836, 712, "Lucien", ["Tall chestnut courser", "Left palm raised at the lip"], RUST)
    text(836, 808, "“Hold her.”", 26, PAPER, "italic")
    lead([(819, 704), (746, 704), (685, 720)], RUST)
    block(836, 910, "The snow-eater", ["Warm foehn blowing", "south, down the pass"], GOLD)
    lead([(818, 902), (760, 902)])
    block(836, 1066, "Black gorge", ["No rail  ·  400 ft sheer", "to the frozen scree"])
    lead([(819, 1058), (797, 1058), (723, 1012)], NOTE)
    block(836, 1224, "The White Stair", ["12 ft of granite under", "ankle-deep slush"])
    lead([(817, 1216), (764, 1216), (679, 1243)], NOTE)
    block(
        836,
        1410,
        "Eris Vanserra",
        ["Black stallion  ·  first into view", "at a walk on the tenth minute"],
        GOLD,
    )
    lead([(818, 1402), (723, 1402), (629, 1416)])
    block(790, 1540, "Caelum Brennec", ["Dapple-grey gelding"], PAPER)
    lead([(772, 1532), (632, 1532), (545, 1491)], NOTE)
    block(
        696,
        1652,
        "Four pack draughts",
        [
            "Unhitched and fitted with pack-pads",
            "Lead: cedar valise, Autumn velvets",
            "and a wolf-fur cloak",
        ],
        GOLD,
    )
    lead([(679, 1644), (580, 1644), (502, 1543)], GOLD)
    block(596, 1816, "Four Ashgrove outriders", ["Rear guard behind the pack train"])
    lead([(578, 1808), (488, 1808), (365, 1738), (320, 1734)], NOTE)
    caps(773, 1914, "THIRD SWITCHBACK", GOLD, 17, 2.4)
    text(773, 1952, "The ravine wreck", 30, PAPER, "book")
    for i, t in enumerate(
        [
            "~50 yd below the bend",
            "Rear axle sheared on the ice rib.",
            "Empty berline and brass trunk",
            "of wools pried over the lip.",
        ]
    ):
        text(773, 1983 + 26 * i, t, 20)
    lead([(752, 1950), (713, 1950), (688, 1963)], GOLD)


def main_map():
    rect(56, 218, 1080, 1868, PANEL, bg=True)
    add('<g clip-path="url(#map)">')
    mountain()
    hillside()
    shelf()
    tracks()
    scene()
    end()
    rect(56, 218, 1080, 1868, stroke="#7d98a5", sw=1.6)
    map_labels()


def panel(y, bottom, kicker, title):
    rect(1166, y, 578, bottom - y, PANEL, bg=True)
    rect(1166, y, 578, bottom - y, stroke=LINE, sw=1.6)
    caps(1200, y + 43, kicker, GOLD, 17, 2.5)
    text(1199, y + 93, title, 39, PAPER, "book")


def rider(x, y, lucien=False):
    # Rear elevation. Use the same throat datum for both riders.
    group(x, y)
    coat = "url(#copper)" if lucien else "url(#wine)"
    bay = "#ae542b" if lucien else "#8d4129"
    trim = RUST if lucien else ROSE
    for side in (-1, 1):
        add(f'<g transform="scale({side} 1)">')
        path("M13 -92Q41 -89 34 -56L29 -40L32 -10L37 0H20L18 -12L18 -34L8 -60Z", INK, 3, bay)
        path("M13 -59L9 -37L10 -11L14 -3H2L-3 -46Z", INK, 2, "#532722")
        path("M20 -12L31 -12L36 0H20Z", INK, 1.7, "#242733")
        path("M27 -97Q44 -75 26 -47L23 -23", trim, 1.8)
        end()
    path(
        "M-35 -53 Q-56 -111 -27 -128 L-21 -165L-23 -181L-8 -170H8L23 -181L21 -165L27 -128Q56 -111 35 -53C28 -42 -28 -42 -35 -53Z",
        INK,
        3,
        bay,
    )
    path("M-34 -72 C-28 -93 28 -93 34 -72 M-38 -78Q-42 -57 -25 -52", trim, 1.6)
    path("M-7 -78C-25 -57 -2 -25 -20 -7Q-4 -10 3 -26 L0 -10Q26 -43 8 -78Z", INK, 2, "#291c24")
    path("M4 -72 Q12 -42 -4 -25 M-5 -70Q-14 -50 -9 -29", "#885445", 1.6)
    path(
        "M-31 -120L-48 -96L-49 -64L-58 -57L-39 -56L-26 -89H26L39 -56L58 -57L49 -64L48 -96L31 -120Z",
        INK,
        3,
        "#33232a",
    )
    if lucien:
        path("M-20 -157 L-49 -140 L-66 -181", INK, 19)
        path("M-20 -157 L-49 -140 L-66 -181", "#ae5734", 13)
        path(
            "M-71 -178L-80 -197Q-82 -203 -78 -201L-74 -194L-77 -208Q-76 -212 -73 -210L-69 -197L-70 -214Q-68 -218 -66 -214L-64 -198L-62 -211Q-58 -215 -58 -208L-58 -192L-52 -198L-49 -196L-59 -177Z",
            INK,
            1.8,
            "#efb281",
        )
    path(
        "M-11 -183L-32 -171L-40 -149L-30 -145L-28 -125L-47 -92L-18 -96L-6 -89L14 -94L47 -89L30 -130L39 -148L31 -170L11 -183Z",
        INK,
        3,
        coat,
    )
    path(
        "M-29 -166L-23 -131L-41 -96L-19 -100L-6 -93L12 -99L42 -94L25 -132L29 -165M-13 -145L-23 -109M13 -144L22 -111",
        trim,
        1.6,
    )
    path(
        "M-17 -184Q-25 -217 -1 -218 Q22 -218 17 -184 L26 -171Q17 -154 0 -149Q-17 -154 -26 -171Z",
        INK,
        2.6,
        "#a8502e" if lucien else "#392332",
    )
    path("M-14 -200 Q-14 -216 1 -214 M-18 -179 Q-15 -166 1 -159 L20 -172", trim, 2)
    if lucien:
        path(
            "M-4 -197 Q-21 -168 5 -153 T-6 -113 L3 -118 L1 -107Q32 -143 14 -174L12 -202Z",
            "#782f25",
            1.5,
            "#d87436",
        )
        path("M5 -190Q-4 -175 10 -154Q21 -140 6 -123", "#ffc375", 1.8)
    else:
        star(0, -125, 18, ICE, "#174c77")
    end()


def section():
    panel(218, 952, "01    /    SECTION  •  LOOKING NORTH", "The twelve-foot shelf")
    group(1166, 218)
    caps(32, 140, "W   /   ICE", ICE, 16, 1.8)
    caps(546, 140, "E   /   GORGE", NOTE, 16, 1.8, "end")
    # Upper ice and ledge are separate from the vertical distance break.
    poly(
        [
            (1, 165),
            (162, 165),
            (210, 185),
            (195, 215),
            (149, 237),
            (132, 327),
            (142, 392),
            (132, 471),
            (0, 471),
        ],
        "url(#ice)",
    )
    for i in range(29):
        a, b = u(2, 125), u(170, 419)
        poly(
            [(a, b), (a + u(1, 13), b - 5), (a + u(-12, 12), b + u(24, 74))],
            pick(["#86ddec", "#487c9b", "#204463"]),
            alpha=0.55,
        )
    for i in range(8):
        a = 121 + 10 * i
        d = u(242, 321)
        poly([(a, 198), (a + 16, 200), (a + 5, d)], "url(#glass)", WHITE, 1)
        if i % 2:
            line([(a + 5, d - 5), (a + 5, d + 37)], ICE, 1.1)
            circle(a + 5, d + 43, 2.4, ICE)
    path("M0 165H162L210 185L195 215L167 218L159 228L128 223L101 253L85 326", WHITE, 2.7)
    path("M114 164L153 184L119 189L134 211L118 219L102 252", INK, 2.7)
    # Fractured rock profile with compressed depth.
    add(
        '<defs><clipPath id="cut"><path clip-rule="evenodd" d="M0 444H435V590H0Z M0 495H414V568H0Z"/></clipPath></defs><g clip-path="url(#cut)">'
    )
    poly(
        [(0, 448), (431, 448), (422, 495), (431, 515), (421, 547), (432, 560), (415, 588), (0, 588)],
        "#2b4355",
    )
    for i in range(35):
        a, b = u(0, 400), u(451, 539)
        poly(
            [(a, b), (a + u(13, 28), b + 3), (a + u(0, 18), b + u(8, 40))],
            pick(["#182c3a", "#3d5665", "#475d69"]),
        )
    end()
    path(
        "M0 448L136 448L148 443L165 449L237 446L296 450L346 444L431 448L422 495L431 515L421 547L432 560L415 588",
        "#c4e5ed",
        3,
    )
    path("M134 445L430 445", "#e1f5f8", 6)
    # Project the pine onto the west edge; the point is 2 yd up-trail.
    path("M134 441Q126 390 139 356T131 281L112 256 M134 323L157 296", INK, 14)
    path("M134 441Q126 390 139 356T131 281L112 256 M134 323L157 296", "#be9673", 8)
    circle(135, 267, 40, "url(#glow)")
    path("M131 267H192L207 260H183L167 267L183 273H207L192 267", WHITE, 2.4, "#59dcec")
    path("M140 267H453", ICE, 1.8, dash="5 7")
    rider(222, 445)
    rider(371, 445, True)
    # The dimension strip is a clean cut through the rock (no texture under type).
    rect(1, 495, 412, 73, "#152c3b", bg=True)
    path("M136 510V550M431 510V550M136 530H238M330 530H431", PAPER, 1.7)
    for x, s in [(136, 1), (431, -1)]:
        poly([(x, 530), (x + s * 13, 525), (x + s * 13, 535)], PAPER)
    text(284, 539, "12 ft", 27, PAPER, "book", "middle")
    path("M459 446H482 M471 446V493L464 501L478 508L471 515V581", GOLD, 2)
    poly([(471, 587), (464, 570), (478, 570)], GOLD)
    text(520, 508, "400", 25, GOLD, "book", "middle")
    caps(520, 534, "FT", GOLD, 15, 2, "middle")
    for i in range(25):
        a = u(439, 559)
        poly([(a, 589), (a + u(6, 14), u(565, 588)), (a + 17, 589)], pick(["#274153", "#476578"]))
    caps(35, 632, "AURELIE   /   INNER", ROSE, 17, 1.6)
    caps(545, 632, "LUCIEN   /   OUTER", RUST, 17, 1.6, "end")
    line([(34, 657), (88, 657)], ICE, 2, dash="5 6")
    text(104, 664, "Mounted throat height", 20, ICE)
    text(34, 702, "Pine projected from 2 yd ahead. Drop shortened.", 20)
    end()


def impact():
    panel(979, 1426, "02    /    THE BOUNDARY PINE", "The blue-ice quarrel")
    group(1166, 979)
    # Cutaway: short buried point, clear shaft, three razor vanes.
    path(
        "M0 123L80 124L102 140L129 134L149 159L134 191L149 205L145 220L165 254L142 295L0 294Z",
        fill="#624842",
    )
    for i in range(23):
        a = i * 5.7
        path(f"M{a} 128 q-15 31 0 59 t-4 54 l8 46", pick(["#987862", "#3b3033", "#debd8e"]), u(0.8, 3))
    path(
        "M143 193L116 170L119 191L88 192L111 218L98 248L123 228L145 242L138 220L159 209Z",
        WHITE,
        1,
        "#103145",
    )
    circle(148, 207, 102, "url(#glow)")
    for i in range(8):
        a, b = 138 + i * 6, 200 - i * 2
        path(f"M{a} {b} c-56 -34 84 -34 27 -75", ICE, 1 + i * 0.65, alpha=0.65 - i * 0.065)
    for _ in range(85):
        a, b = u(101, 266), u(127, 289)
        circle(a, b, u(0.6, 2.4), WHITE, alpha=u(0.3, 0.9))
    for i in range(10):
        a, b = u(161, 304), u(245, 292)
        poly([(a, b), (a + 4, b + 2), (a + u(6, 25), b - 9)], "#ecc796")
    poly(
        [(92, 207), (135, 195), (484, 196), (506, 207), (484, 218), (135, 219)], "url(#glass)", WHITE, 2
    )
    poly([(92, 207), (134, 202), (495, 207), (147, 211)], WHITE, alpha=0.82)
    for k in (-1, 1):
        poly(
            [(339, 207), (419, 207 + k * 43), (529, 207 + k * 48), (484, 207 + k * 9)],
            "url(#glass)",
            ICE,
            2,
        )
        for i in range(6):
            line([(364 + i * 20, 207 + k * 6), (417 + i * 19, 207 + k * 42)], WHITE, 1.2, 0.72)
    poly([(330, 207), (502, 198), (530, 207), (499, 216)], "#ceffff", WHITE, 1)
    path("M91 309V321H149V309", GOLD, 1.7)
    caps(169, 327, "4 IN  /  INTO THE TRUNK", GOLD, 16, 2)
    text(34, 373, "Three rime vanes smoke in the warm wind.", 21, PAPER)
    text(34, 407, "Dry splinters on slush. Silent shot, under 2 min old.", 20)
    end()


def key():
    panel(1453, 1861, "03    /    PLAN KEY", "Tracks & bearings")
    group(1166, 1453)
    for i in range(3):
        hoof(45 + i * 20, 139 + (i % 2) * 10, False, 1.22, 90)
        hoof(45 + i * 20, 225 + (i % 2) * 10, True, 1.16, 90)
    text(114, 148, "Unshod grey pony  ·  3–5 h ahead", 21, ICE, "caps")
    text(114, 176, "Kallias’s scout  ·  the “pot-boy” at a trot", 20)
    text(114, 201, "Silver-blue wind-craft muffles the hooves.", 20)
    text(114, 238, "Iron shoes  ·  both mounts halt", 21, PAPER)
    line([(34, 267), (94, 267)], GOLD, 3)
    poly([(80, 267), (65, 261), (65, 273)], GOLD)
    text(114, 274, "Eris’s line of sight", 21, GOLD)
    poly([(34, 291), (34, 315), (94, 303)], "#265062", ICE, 1.3)
    text(114, 310, "Possible shot angle  ·  origin unknown", 20, ICE)
    line([(34, 334), (544, 334)], LINE)
    caps(34, 365, "SCALE", GOLD, 16, 1.9)
    text(114, 365, "Shelf widened; distances as marked.", 20)
    end()
    rect(1166, 1888, 578, 198, "#201c26", bg=True)
    rect(1166, 1888, 578, 198, stroke="#855442", sw=1.8)
    caps(1200, 1934, "THREAT CLOCK", RUST, 17, 3)
    text(1199, 1987, "Winter’s Border Teeth", 32, PAPER, "book")
    text(1199, 2043, "3 / 4", 38, GOLD, "book")
    for i in range(4):
        group(1642, 1987, 1, 90 * i)
        path(
            "M4 -70 A70 70 0 0 1 70 -4 H40 A40 40 0 0 0 4 -40Z",
            GOLD if i < 3 else "#81614f",
            1.4,
            "#d9573c" if i < 3 else "none",
        )
        end()
    star(1642, 1987, 31, GOLD, "#571b29")


def build():
    rng.seed(83)
    svg.clear()
    defs()
    header()
    main_map()
    section()
    impact()
    key()
    add("</svg>")
    result = "\n".join(svg)
    ids = [n.get("id") for n in ET.fromstring(result).iter() if n.get("id")]
    assert len(ids) == len(set(ids)), "Duplicate SVG paint or clip ID"
    return result


# Three passes at the delivery resolution. All lettering is live SVG type.
BOUNDS = """document.fonts.ready.then(()=>new Promise(resolve=>setTimeout(()=>{
    const ctx=document.createElement('canvas').getContext('2d');
    resolve([...document.querySelectorAll('svg text')].map(t=>{
        // Segoe UI line boxes include generous internal leading: measure
        // the glyph ascenders/descenders instead of the line spacing.
        const s=getComputedStyle(t), p=t.getScreenCTM();
        const baseline=t.y.baseVal[0].value*p.d+p.f;
        ctx.font=`${s.fontStyle} ${s.fontWeight} ${s.fontSize} ${s.fontFamily}`;
        const m=ctx.measureText(t.textContent), {left,right}=t.getBoundingClientRect();
        return [t.textContent,left,baseline-m.actualBoundingBoxAscent,right,baseline+m.actualBoundingBoxDescent];
    }))
},250)))"""


# Chrome sometimes parks the compositor of a background target. Rasterise
# in that very target without needing its compositor or a foreground frame.
RASTER = """(async () => {
    const svg=document.querySelector('svg').cloneNode(true);
    const c=document.createElement('canvas');
    c.width=2*svg.viewBox.baseVal.width;
    c.height=2*svg.viewBox.baseVal.height;
    svg.setAttribute('width',c.width);
    svg.setAttribute('height',c.height);
    const context=c.getContext('2d');
    context.fillStyle='#ff00ff'; context.fillRect(0,0,c.width,c.height);
    const xml=new XMLSerializer().serializeToString(svg);
    const img=new Image();
    img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(xml);
    await img.decode();
    context.drawImage(img,0,0,c.width,c.height);
    return c.toDataURL('image/png').split(',')[1];
})()"""


async def capture(source, port):
    import websockets

    def browser_url():
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=6) as r:
            return json.load(r)["webSocketDebuggerUrl"]

    url = await asyncio.wait_for(asyncio.to_thread(browser_url), 8)
    async with websockets.connect(url, max_size=None, open_timeout=10, close_timeout=5) as ws:
        seq = 0

        async def call(method, params=None, sid=None):
            nonlocal seq
            seq += 1
            msg = {"id": seq, "method": method, "params": params or {}}
            if sid:
                msg["sessionId"] = sid

            async def exchange():
                await ws.send(json.dumps(msg))
                while True:
                    reply = json.loads(await ws.recv())
                    if reply.get("id") == seq:
                        if "error" in reply:
                            raise RuntimeError((method, reply["error"]))
                        return reply["result"]

            return await asyncio.wait_for(exchange(), 35)

        tid = (await call("Target.createTarget", {"url": "about:blank", "background": True}))[
            "targetId"
        ]
        try:
            sid = (await call("Target.attachToTarget", {"targetId": tid, "flatten": True}))["sessionId"]
            await call(
                "Emulation.setDeviceMetricsOverride",
                {"width": W, "height": H, "deviceScaleFactor": 2, "mobile": False},
                sid,
            )
            frame = (await call("Page.getFrameTree", sid=sid))["frameTree"]["frame"]["id"]
            passes = [
                "",
                "svg{background:#ff00ff}text,.bg{visibility:hidden}",
                "svg{background:#ff00ff}svg *{visibility:hidden}svg text{visibility:visible}",
            ]
            images = []
            for css in passes:
                html = (
                    '<!doctype html><meta charset="utf-8"><style>body{margin:0;overflow:hidden}svg{display:block}</style>'
                    + source.replace("<style>", "<style>" + css, 1)
                )
                await call("Page.setDocumentContent", {"frameId": frame, "html": html}, sid)
                result = await call(
                    "Runtime.evaluate",
                    {"expression": BOUNDS, "awaitPromise": True, "returnByValue": True},
                    sid,
                )
                boxes = result["result"]["value"]
                page = await call(
                    "Runtime.evaluate",
                    {"expression": RASTER, "awaitPromise": True, "returnByValue": True},
                    sid,
                )
                if "exceptionDetails" in page:
                    raise RuntimeError(page["exceptionDetails"])
                images.append(base64.b64decode(page["result"]["value"]))
            return images, boxes
        finally:
            await call("Target.closeTarget", {"targetId": tid})
            assert not any(
                t["targetId"] == tid for t in (await call("Target.getTargets"))["targetInfos"]
            )


def audit(images, boxes):
    import numpy as np
    from PIL import Image, ImageFilter

    def ink(data):
        a = np.asarray(Image.open(BytesIO(data)).convert("RGB"))
        return (a[:, :, 0] != 255) | (a[:, :, 1] != 0) | (a[:, :, 2] != 255)

    art, letters = map(ink, images[1:])
    assert art.shape == letters.shape == (H * 2, W * 2)
    assert 10000 < letters.sum() < art.sum() < art.size * 0.95
    direct = art & letters
    dilated = np.asarray(
        Image.fromarray(letters.astype("uint8")).filter(ImageFilter.MaxFilter(5)), bool
    )
    tight = art & dilated
    print(
        f"ink={art.sum()} type={letters.sum()} overlap={direct.sum()} px; 2px dilation={tight.sum()} px"
    )
    errors = []
    assert len(boxes) == 97, len(boxes)
    for i, (label, x, y, r, b) in enumerate(boxes):
        if min(x, y, W - r, H - b) < 3:
            errors.append(("clipping", label))
        for other, l, t, right, bottom in boxes[:i]:
            if min(r, right) > max(x, l) and min(b, bottom) > max(y, t):
                errors.append(("type boxes", other, label))
        xx, yy = max(0, int(2 * x) - 5), max(0, int(2 * y) - 5)
        v, u = np.nonzero(tight[yy : int(2 * b) + 6, xx : int(2 * r) + 6])
        if len(u):
            print(
                label,
                len(u),
                "near",
                ((xx + u.min()) / 2, (yy + v.min()) / 2, (xx + u.max()) / 2, (yy + v.max()) / 2),
            )
    print(f"{len(boxes)} text runs | bounds and type-pair issues:", errors)
    if tight.any() or errors:
        raise SystemExit("Layout proof failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--render", action="store_true", help="capture a 2x PNG and check lettering against art"
    )
    parser.add_argument("--port", type=int, default=9222)
    args = parser.parse_args()
    data = build()
    OUT.parent.mkdir(exist_ok=True)
    OUT.with_suffix(".svg").write_text(data, encoding="utf-8")
    print(OUT.with_suffix(".svg"))
    if args.render:
        from PIL import Image

        for attempt in range(3):
            try:
                images, boxes = asyncio.run(capture(data, args.port))
                break
            except TimeoutError:
                if attempt == 2:
                    raise
        png = OUT.with_suffix(".png")
        png.write_bytes(images[0])
        with Image.open(png) as im:
            print(png, im.size)
            assert im.size == (W * 2, H * 2)
            im.verify()
        audit(images, boxes)


if __name__ == "__main__":
    main()
