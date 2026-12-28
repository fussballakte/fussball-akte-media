# RECORD FILE v2: transparent graphic layers (PNG) for vidiq_compose image overlays over AI background images.
# Usage: python3 render_layers.py <key> [preview]
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFilter
import render2 as R
from render2 import (W, H, GREEN, RED, WHITE, MUTED, FB, FXB, FBOLD, font, draw_text, stamp,
                     clamp, ease_out, text_w, asset, paste)

GOLD = (255, 200, 50)
GREY = (175, 185, 178)
DARK = (5, 8, 6)
REPO = "https://raw.githubusercontent.com/fussballakte/fussball-akte-media/main"

def panel(d, x0, y0, x1, y1, a=175):
    d.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=(0, 0, 0, a))

def shadow_text(L, txt, f, cx, y, col, a=1.0, spacing=0, anchor="c"):
    draw_text(L, txt, f, cx + 4, y + 5, (0, 0, 0), a * 0.8, spacing=spacing, anchor=anchor)
    draw_text(L, txt, f, cx, y, col, a, spacing=spacing, anchor=anchor)

def big_number(L, G, txt, size, cy, col):
    f = font(FB, max(8, int(size)))
    draw_text(G, txt, f, W / 2, cy, col, 1)
    shadow_text(L, txt, f, W / 2, cy, col)

def header(L, t, tag):
    shadow_text(L, "FUSSBALL AKTE", font(FXB, 34), W / 2, 150, WHITE, 1, spacing=10)
    stamp(L, tag, W / 2, 262, 9, 0, size=46, angle=-3)

def bars(L, G, rows, p_list, y0, fmt=str, maxv=None, invert=False):
    d = L.copy(); dd = ImageDraw.Draw(L); dg = ImageDraw.Draw(G)
    maxv = maxv or max(r[2] for r in rows)
    panel(dd, 50, y0 - 40, W - 50, y0 + len(rows) * 150 + 10)
    for i, (name, yr, v, col) in enumerate(rows):
        p = p_list[i] if i < len(p_list) else 0
        if p <= 0: continue
        y = y0 + i * 150
        draw_text(L, name, font(FB, 46), 90, y, WHITE, 1, anchor="l")
        draw_text(L, yr, font(FBOLD, 36), 90 + text_w(name, font(FB, 46)) + 22, y + 8, GREY, 1, anchor="l")
        x1 = 90 + (900 - 90) * (v / maxv) * p
        dd.rounded_rectangle([90, y + 62, max(100, x1), y + 116], radius=14, fill=col + (255,))
        if i == 0: dg.rounded_rectangle([90, y + 62, max(100, x1), y + 116], radius=14, fill=col + (220,))
        val = fmt(v) if p >= 0.999 else fmt(int(round(v * p)))
        vf = font(FB, 50)
        draw_text(L, val, vf, max(100, x1 - text_w(val, vf) - 16), y + 62, DARK, 1, anchor="l")

def pills(L, labels, y, cols):
    dd = ImageDraw.Draw(L)
    n = len(labels); xs = [W / 2 + (i - (n - 1) / 2) * (W / n) for i in range(n)]
    for lab, x, c in zip(labels, xs, cols):
        f = font(FB, 66); w = text_w(lab, f) + 80
        dd.rounded_rectangle([x - w / 2, y, x + w / 2, y + 104], radius=52, fill=c + (255,))
        draw_text(L, lab, f, x, y + 12, DARK, 1)

# ---------------- reels ----------------
def reel_013(L, G, t):  # Mbappé 22
    V = [0, 1.96, 4.65, 8.44, 12.8, 16.43, 18.70]
    header(L, t, "RECORD FILE #013")
    dd = ImageDraw.Draw(L)
    if t < V[3]:
        k = ease_out((t - V[2]) / 0.3) if t >= V[2] else 0
        n = int(round(22 * ease_out(t / 0.9)))
        size = 470 - 170 * k; cy = 520 - 140 * k
        big_number(L, G, str(n), size, cy, GOLD if t >= 0.9 else WHITE)
        shadow_text(L, "WORLD CUP GOALS", font(FB, 64 - 14 * k), W / 2, cy + size * 1.08, WHITE, spacing=4)
        if t >= V[1]:
            stamp(L, "MOST IN HISTORY", W / 2, 1225 - 150 * k, 9, 0, size=70, color=RED, angle=-4)
        if t >= V[2]:
            panel(dd, 140, 1190, W - 140, 1450)
            shadow_text(L, "KYLIAN MBAPPÉ", font(FB, 76), W / 2, 1220, WHITE)
            shadow_text(L, "ONLY 27 YEARS OLD", font(FB, 56), W / 2, 1335, GOLD)
    else:
        big_number(L, G, "22", 200, 330, GOLD)
        shadow_text(L, "ALL-TIME WORLD CUP GOALS", font(FB, 42), W / 2, 545, WHITE, spacing=3)
        rows = [("MBAPPÉ", "2018–26", 22, GOLD), ("MESSI", "2006–26", 21, WHITE), ("KLOSE", "2002–14", 16, GREY),
                ("RONALDO", "BRA", 15, GREY), ("G. MÜLLER", "1970–74", 14, GREY)]
        p = [clamp((t - V[3] - 0.15 * i) / 0.6) for i in range(5)]
        p = [ease_out(x) for x in p]
        bars(L, G, rows, p, 700)
        if t >= V[3] + 2.0 and t < V[4]:
            stamp(L, "KLOSE'S RECORD: BROKEN", W / 2, 1520, 9, 0, size=54, color=RED, angle=-4)
        if V[4] <= t < V[5]:
            stamp(L, "MESSI: 1 GOAL BEHIND", W / 2, 1520, 9, 0, size=56, color=RED, angle=-4)
        if t >= V[5]:
            shadow_text(L, "HOW MANY WILL HE END WITH?", font(FB, 58), W / 2, 1490, GOLD)
        if t >= V[6]:
            shadow_text(L, "COMMENT YOUR NUMBER", font(FXB, 40), W / 2, 1580, WHITE, spacing=4)
            pills(L, ["25?", "30?", "35?"], 1650, [GREEN, GOLD, RED])

def reel_014(L, G, t):  # Fontaine 13
    V = [0, 1.88, 4.31, 9.56, 13.19, 17.32, 19.28]
    header(L, t, "RECORD FILE #014")
    dd = ImageDraw.Draw(L)
    if t < V[4]:
        k = ease_out((t - V[2]) / 0.3) if t >= V[2] else 0
        n = int(round(13 * ease_out(t / 0.9)))
        size = 470 - 170 * k; cy = 520 - 140 * k
        big_number(L, G, str(n), size, cy, GOLD if t >= 0.9 else WHITE)
        shadow_text(L, "GOALS", font(FB, 70 - 16 * k), W / 2, cy + size * 1.08, WHITE, spacing=10)
        if t >= V[1]:
            shadow_text(L, "IN ONE WORLD CUP", font(FB, 82 - 20 * k), W / 2, 1060 - 160 * k, WHITE)
        if t >= V[2]:
            panel(dd, 120, 1020, W - 120, 1330)
            shadow_text(L, "JUST FONTAINE", font(FB, 80), W / 2, 1050, WHITE)
            shadow_text(L, "SWEDEN 1958", font(FB, 56), W / 2, 1160, GOLD)
            shadow_text(L, "ONLY 6 GAMES", font(FB, 48), W / 2, 1240, WHITE)
        if t >= V[3]:
            stamp(L, "UNBROKEN · 68 YEARS", W / 2, 1480, 9, 0, size=62, color=RED, angle=-4)
    else:
        big_number(L, G, "13", 200, 330, GOLD)
        shadow_text(L, "GOALS IN ONE WORLD CUP", font(FB, 42), W / 2, 545, WHITE, spacing=3)
        rows = [("FONTAINE", "1958", 13, GOLD), ("KOCSIS", "1954", 11, WHITE), ("G. MÜLLER", "1970", 10, GREY),
                ("MBAPPÉ", "2026", 10, GREY), ("MESSI", "2026", 8, GREY)]
        p = [ease_out(clamp((t - V[4] - 0.25 * i) / 0.6)) for i in range(5)]
        bars(L, G, rows, p, 700)
        if t >= V[5]:
            shadow_text(L, "WILL ANYONE BREAK IT?", font(FB, 62), W / 2, 1520, GOLD)
        if t >= V[6]:
            shadow_text(L, "COMMENT", font(FXB, 40), W / 2, 1610, WHITE, spacing=6)
            pills(L, ["YES", "NO"], 1670, [GREEN, RED])

def reel_015(L, G, t):  # Mané 2:56
    V = [0, 2.59, 5.51, 9.06, 12.15, 15.93, 18.21]
    header(L, t, "RECORD FILE #015")
    dd = ImageDraw.Draw(L)
    secs = int(round(176 * ease_out(t / 1.0)))
    clock = f"{secs // 60}:{secs % 60:02d}"
    if t < V[2]:
        big_number(L, G, clock, 400, 480, GOLD if t >= 1.0 else WHITE)
        shadow_text(L, "MINUTES", font(FB, 64), W / 2, 940, WHITE, spacing=10)
        if t >= V[1]:
            stamp(L, "FOR A HAT-TRICK", W / 2, 1120, 9, 0, size=70, color=RED, angle=-4)
            panel(dd, 160, 1250, W - 160, 1380)
            shadow_text(L, "SADIO MANÉ", font(FB, 78), W / 2, 1270, WHITE)
    elif t < V[4]:
        big_number(L, G, "2:56", 220, 330, GOLD)
        panel(dd, 50, 640, W - 50, 1240)
        shadow_text(L, "SOUTHAMPTON 6–1 ASTON VILLA", font(FB, 48), W / 2, 680, WHITE)
        shadow_text(L, "16 MAY 2015", font(FBOLD, 38), W / 2, 745, GREY, spacing=4)
        # match clock line 12:00 -> 16:00
        x0, x1, y = 110, W - 110, 960
        dd.rounded_rectangle([x0, y - 6, x1, y + 6], radius=6, fill=(255, 255, 255, 120))
        def xm(m, s): return x0 + (x1 - x0) * ((m * 60 + s) - 720) / 240
        for i, (m, s) in enumerate([(12, 22), (13, 46), (15, 18)]):
            st = V[2] + 0.5 + 0.6 * i
            if t < st: continue
            x = xm(m, s)
            dd.ellipse([x - 34, y - 34, x + 34, y + 34], fill=GOLD + (255,))
            ImageDraw.Draw(G).ellipse([x - 34, y - 34, x + 34, y + 34], fill=GOLD + (255,))
            draw_text(L, str(i + 1), font(FB, 44), x, y - 27, DARK, 1)
            shadow_text(L, f"{m}:{s:02d}", font(FB, 40), x, y + 50, WHITE)
            shadow_text(L, "GOAL", font(FBOLD, 28), x, y - 85, GOLD, spacing=3)
        for m in (12, 13, 14, 15, 16):
            draw_text(L, f"{m}'", font(FBOLD, 28), xm(m, 0), y + 120, GREY, 1)
        if t >= V[3]:
            stamp(L, "FASTEST IN PL HISTORY", W / 2, 1380, 9, 0, size=60, color=RED, angle=-4)
    else:
        big_number(L, G, "2:56", 220, 330, GOLD)
        shadow_text(L, "FASTEST PREMIER LEAGUE HAT-TRICKS", font(FB, 40), W / 2, 590, WHITE, spacing=2)
        rows = [("MANÉ", "2015", 176, GOLD), ("FOWLER", "1994", 273, WHITE)]
        p = [ease_out(clamp((t - V[4] - 0.35 * i) / 0.7)) for i in range(2)]
        bars(L, G, rows, p, 760, fmt=lambda v: f"{int(v) // 60}:{int(v) % 60:02d}", maxv=273)
        if t >= V[4] + 1.2:
            shadow_text(L, "97 SECONDS FASTER", font(FB, 56), W / 2, 1130, GOLD)
        if t >= V[5]:
            shadow_text(L, "COULD ANYONE DO IT FASTER?", font(FB, 56), W / 2, 1330, GOLD)
        if t >= V[6]:
            shadow_text(L, "COMMENT", font(FXB, 40), W / 2, 1430, WHITE, spacing=6)
            pills(L, ["YES", "NO"], 1490, [GREEN, RED])

def reel_016(L, G, t):  # Messi 8 Ballon d'Ors
    V = [0, 3.24, 6.71, 10.03, 12.46, 15.05, 17.16]
    header(L, t, "RECORD FILE #016")
    dd = ImageDraw.Draw(L); dg = ImageDraw.Draw(G)
    if t < V[4]:
        k = ease_out((t - V[1]) / 0.3) if t >= V[1] else 0
        n = int(round(8 * ease_out(t / 0.9)))
        size = 470 - 250 * k; cy = 520 - 170 * k
        big_number(L, G, str(n), size, cy, GOLD if t >= 0.9 else WHITE)
        shadow_text(L, "BALLON D'ORS", font(FB, 70 - 24 * k), W / 2, cy + size * 1.08, WHITE, spacing=6)
        if 1.6 <= t < V[1]:
            stamp(L, "MOST IN HISTORY", W / 2, 1225, 9, 0, size=70, color=RED, angle=-4)
        if t >= V[1]:
            panel(dd, 160, 660, W - 160, 790)
            shadow_text(L, "LIONEL MESSI", font(FB, 74), W / 2, 680, WHITE)
        years = ["2009", "2010", "2011", "2012", "2015", "2019", "2021", "2023"]
        lit = [V[1] + 0.8, V[2] + 0.3, V[2] + 0.6, V[2] + 0.9,
               V[3] + 0.2, V[3] + 0.45, V[3] + 0.7, V[3] + 0.95]
        if t >= V[1] + 0.8:
            cw, ch, gap, x0 = 220, 100, 20, 70
            for i, yr in enumerate(years):
                x = x0 + (i % 4) * (cw + gap); y = 850 + (i // 4) * (ch + 30)
                on = t >= lit[i]
                if on:
                    dd.rounded_rectangle([x, y, x + cw, y + ch], radius=22, fill=GOLD + (255,))
                    dg.rounded_rectangle([x, y, x + cw, y + ch], radius=22, fill=GOLD + (200,))
                    draw_text(L, yr, font(FB, 56), x + cw / 2, y + 16, DARK, 1)
                else:
                    dd.rounded_rectangle([x, y, x + cw, y + ch], radius=22, fill=(0, 0, 0, 150),
                                         outline=(255, 255, 255, 110), width=3)
                    draw_text(L, "?", font(FB, 56), x + cw / 2, y + 16, GREY, 0.6)
        if V[2] + 1.4 <= t < V[3] + 1.2:
            stamp(L, "4 IN A ROW", W / 2, 1210, 9, 0, size=70, color=RED, angle=-4)
        if t >= V[3] + 1.2:
            stamp(L, "NO. 8 · 2023", W / 2, 1210, 9, 0, size=70, color=RED, angle=-4)
    else:
        big_number(L, G, "8", 220, 330, GOLD)
        shadow_text(L, "MOST BALLON D'OR WINS", font(FB, 42), W / 2, 580, WHITE, spacing=3)
        rows = [("MESSI", "ARG", 8, GOLD), ("C. RONALDO", "POR", 5, WHITE), ("PLATINI", "FRA", 3, GREY),
                ("CRUYFF", "NED", 3, GREY), ("VAN BASTEN", "NED", 3, GREY)]
        p = [ease_out(clamp((t - V[4] - 0.2 * i) / 0.6)) for i in range(5)]
        bars(L, G, rows, p, 720)
        if t >= V[5]:
            shadow_text(L, "WILL ANYONE REACH 8?", font(FB, 62), W / 2, 1530, GOLD)
        if t >= V[6]:
            shadow_text(L, "COMMENT", font(FXB, 40), W / 2, 1620, WHITE, spacing=6)
            pills(L, ["YES", "NO"], 1680, [GREEN, RED])

def reel_017(L, G, t):  # Pelé 3 World Cups
    V = [0, 3.87, 5.59, 9.95, 14.0, 18.05, 20.32]
    header(L, t, "RECORD FILE #017")
    dd = ImageDraw.Draw(L); dg = ImageDraw.Draw(G)
    if t < V[4]:
        k = ease_out((t - V[1]) / 0.3) if t >= V[1] else 0
        n = int(round(3 * ease_out(t / 0.9)))
        size = 470 - 250 * k; cy = 520 - 170 * k
        big_number(L, G, str(n), size, cy, GOLD if t >= 0.9 else WHITE)
        shadow_text(L, "WORLD CUPS", font(FB, 70 - 24 * k), W / 2, cy + size * 1.08, WHITE, spacing=6)
        if 1.6 <= t < V[1]:
            stamp(L, "ONLY ONE PLAYER EVER", W / 2, 1225, 9, 0, size=64, color=RED, angle=-4)
        if t >= V[1]:
            panel(dd, 160, 650, W - 160, 830)
            shadow_text(L, "PELÉ", font(FB, 84), W / 2, 668, WHITE, spacing=4)
            shadow_text(L, "BRAZIL", font(FB, 44), W / 2, 770, GOLD, spacing=8)
        years = ["1958", "1962", "1970"]
        lit = [V[2] + 0.5, V[3] + 0.2, V[3] + 1.8]
        if t >= V[2]:
            cw, ch, gap, x0 = 280, 110, 30, 90
            for i, yr in enumerate(years):
                x = x0 + i * (cw + gap); y = 890
                if t >= lit[i]:
                    dd.rounded_rectangle([x, y, x + cw, y + ch], radius=24, fill=GOLD + (255,))
                    dg.rounded_rectangle([x, y, x + cw, y + ch], radius=24, fill=GOLD + (200,))
                    draw_text(L, yr, font(FB, 64), x + cw / 2, y + 16, DARK, 1)
                else:
                    dd.rounded_rectangle([x, y, x + cw, y + ch], radius=24, fill=(0, 0, 0, 150),
                                         outline=(255, 255, 255, 110), width=3)
                    draw_text(L, "?", font(FB, 64), x + cw / 2, y + 16, GREY, 0.6)
        if 8.3 <= t < 12.5:
            stamp(L, "AGED JUST 17", W / 2, 1180, 9, 0, size=70, color=RED, angle=-4)
        if t >= 12.5:
            stamp(L, "3 TITLES · 12 YEARS", W / 2, 1180, 9, 0, size=64, color=RED, angle=-4)
    else:
        big_number(L, G, "3", 220, 330, GOLD)
        shadow_text(L, "MOST WORLD CUP WINS", font(FB, 42), W / 2, 580, WHITE, spacing=3)
        rows = [("PELÉ", "1958·62·70", 3, GOLD), ("CAFU", "1994·02", 2, WHITE),
                ("RONALDO", "BRA", 2, WHITE), ("MESSI", "2022", 1, GREY)]
        p = [ease_out(clamp((t - V[4] - 0.25 * i) / 0.6)) for i in range(4)]
        bars(L, G, rows, p, 720)
        if t >= V[5]:
            shadow_text(L, "WILL ANYONE WIN 3?", font(FB, 62), W / 2, 1440, GOLD)
        if t >= V[6]:
            shadow_text(L, "COMMENT", font(FXB, 40), W / 2, 1530, WHITE, spacing=6)
            pills(L, ["YES", "NO"], 1590, [GREEN, RED])

def reel_018(L, G, t):  # Ronaldo 146 international goals
    V = [0, 5.64, 8.07, 11.86, 15.99, 21.24, 23.20]
    header(L, t, "RECORD FILE #018")
    dd = ImageDraw.Draw(L); dg = ImageDraw.Draw(G)
    if t < V[4]:
        k = ease_out((t - V[1]) / 0.3) if t >= V[1] else 0
        n = int(round(146 * ease_out(t / 0.9)))
        size = 400 - 180 * k; cy = 520 - 170 * k
        big_number(L, G, str(n), size, cy, GOLD if t >= 0.9 else WHITE)
        shadow_text(L, "INTERNATIONAL GOALS", font(FB, 62 - 18 * k), W / 2, cy + size * 1.08, WHITE, spacing=4)
        if 1.6 <= t < V[1]:
            stamp(L, "NO MAN HAS MORE", W / 2, 1225, 9, 0, size=70, color=RED, angle=-4)
        if t >= V[1]:
            panel(dd, 90, 675, W - 90, 855)
            shadow_text(L, "CRISTIANO RONALDO", font(FB, 66), W / 2, 693, WHITE)
            shadow_text(L, "PORTUGAL", font(FB, 44), W / 2, 795, GOLD, spacing=8)
        if t >= V[2]:
            for i, (num, lab) in enumerate([("234", "GAMES"), ("23", "YEARS")]):
                if t < V[2] + 0.4 * i: continue
                x = 120 + i * 440; y = 915
                dd.rounded_rectangle([x, y, x + 400, y + 170], radius=26, fill=GOLD + (255,))
                dg.rounded_rectangle([x, y, x + 400, y + 170], radius=26, fill=GOLD + (200,))
                draw_text(L, num, font(FB, 84), x + 200, y + 8, DARK, 1)
                draw_text(L, lab, font(FXB, 32), x + 200, y + 116, DARK, 1, spacing=6)
        if t >= V[3]:
            stamp(L, "RETIRED · RECORD FINAL", W / 2, 1275, 9, 0, size=60, color=RED, angle=-4)
    else:
        big_number(L, G, "146", 220, 330, GOLD)
        shadow_text(L, "MEN'S INTERNATIONAL GOALS", font(FB, 42), W / 2, 580, WHITE, spacing=3)
        rows = [("C. RONALDO", "POR", 146, GOLD), ("MESSI", "ARG", 125, WHITE), ("ALI DAEI", "IRN", 108, GREY)]
        p = [ease_out(clamp((t - V[4] - 0.4 * i) / 0.6)) for i in range(3)]
        bars(L, G, rows, p, 720)
        if t >= V[5]:
            shadow_text(L, "WILL ANYONE BREAK IT?", font(FB, 62), W / 2, 1300, GOLD)
        if t >= V[6]:
            shadow_text(L, "COMMENT", font(FXB, 40), W / 2, 1400, WHITE, spacing=6)
            pills(L, ["YES", "NO"], 1460, [GREEN, RED])

def reel_019(L, G, t):  # Haaland 36 PL goals in a season
    V = [0, 3.63, 7.34, 9.77, 14.21, 16.90, 18.78]
    header(L, t, "RECORD FILE #019")
    dd = ImageDraw.Draw(L); dg = ImageDraw.Draw(G)
    if t < V[3]:
        k = ease_out((t - V[1]) / 0.3) if t >= V[1] else 0
        n = int(round(36 * ease_out(t / 0.9)))
        size = 470 - 250 * k; cy = 520 - 170 * k
        big_number(L, G, str(n), size, cy, GOLD if t >= 0.9 else WHITE)
        shadow_text(L, "PREMIER LEAGUE GOALS", font(FB, 62 - 20 * k), W / 2, cy + size * 1.08, WHITE, spacing=4)
        if 1.6 <= t < V[1]:
            stamp(L, "IN ONE SEASON", W / 2, 1225, 9, 0, size=70, color=RED, angle=-4)
        if t >= V[1]:
            panel(dd, 110, 650, W - 110, 830)
            shadow_text(L, "ERLING HAALAND", font(FB, 74), W / 2, 668, WHITE)
            shadow_text(L, "2022/23 · FIRST SEASON", font(FB, 42), W / 2, 772, GOLD, spacing=4)
        if t >= V[2]:
            x, y = 240, 910
            dd.rounded_rectangle([x, y, x + 600, y + 170], radius=26, fill=GOLD + (255,))
            dg.rounded_rectangle([x, y, x + 600, y + 170], radius=26, fill=GOLD + (200,))
            draw_text(L, "35", font(FB, 84), x + 300, y + 8, DARK, 1)
            draw_text(L, "GAMES", font(FXB, 32), x + 300, y + 116, DARK, 1, spacing=6)
            if t >= V[2] + 0.6:
                stamp(L, "ALL-TIME PL RECORD", W / 2, 1230, 9, 0, size=62, color=RED, angle=-4)
    else:
        big_number(L, G, "36", 220, 330, GOLD)
        shadow_text(L, "MOST GOALS IN ONE PL SEASON", font(FB, 42), W / 2, 580, WHITE, spacing=3)
        rows = [("HAALAND", "2022/23", 36, GOLD), ("A. COLE", "1993/94", 34, WHITE),
                ("SHEARER", "1994/95", 34, WHITE)]
        p = [ease_out(clamp((t - V[3] - 0.4 * i) / 0.6)) for i in range(3)]
        bars(L, G, rows, p, 720)
        if V[4] <= t < V[5]:
            stamp(L, "THEY HAD 42 GAMES", W / 2, 1300, 9, 0, size=64, color=RED, angle=-4)
        if t >= V[5]:
            shadow_text(L, "WILL ANYONE BREAK IT?", font(FB, 62), W / 2, 1300, GOLD)
        if t >= V[6]:
            shadow_text(L, "COMMENT", font(FXB, 40), W / 2, 1400, WHITE, spacing=6)
            pills(L, ["YES", "NO"], 1460, [GREEN, RED])

REELS = {
 "019": dict(fn=reel_019, dur=20.9, samples=[0, .12, .24, .36, .5, .7, .9, 1.6, 3.63, 3.78, 3.93, 7.34, 7.94, 9.77, 9.97, 10.17, 10.37, 10.57, 10.77, 10.97, 11.17, 11.37, 14.21, 16.90, 18.78]),
 "018": dict(fn=reel_018, dur=25.3, samples=[0, .12, .24, .36, .5, .7, .9, 1.6, 5.64, 5.79, 5.94, 8.07, 8.47, 11.86, 15.99, 16.2, 16.4, 16.6, 16.8, 17.0, 17.2, 17.4, 17.6, 21.24, 23.20]),
 "017": dict(fn=reel_017, dur=22.4, samples=[0, .12, .24, .36, .5, .7, .9, 1.6, 3.87, 4.02, 4.17, 5.59, 6.09, 8.3, 10.15, 11.75, 12.5, 14.0, 14.2, 14.4, 14.6, 14.8, 15.05, 15.3, 15.6, 18.05, 20.32]),
 "016": dict(fn=reel_016, dur=19.2, samples=[0, .12, .24, .36, .5, .7, .9, 1.6, 3.24, 3.39, 3.54, 4.04, 6.71, 7.01, 7.31, 7.61, 8.11, 10.03, 10.23, 10.48, 10.73, 10.98, 11.23, 12.46, 12.6, 12.8, 13.0, 13.2, 13.45, 13.7, 14.0, 15.05, 17.16]),
 "013": dict(fn=reel_013, dur=20.0, samples=[0, .12, .24, .36, .5, .7, .9, 1.96, 4.65, 4.8, 4.95, 8.44, 8.6, 8.76, 8.92, 9.1, 9.35, 10.44, 12.8, 16.43, 18.70]),
 "014": dict(fn=reel_014, dur=21.3, samples=[0, .12, .24, .36, .5, .7, .9, 1.88, 4.31, 4.46, 4.61, 9.56, 13.19, 13.4, 13.6, 13.85, 14.1, 14.4, 14.7, 15.1, 17.32, 19.28]),
 "015": dict(fn=reel_015, dur=20.0, samples=[0, .12, .24, .36, .5, .65, .8, 1.0, 2.59, 5.51, 6.01, 6.61, 7.21, 9.06, 12.15, 12.35, 12.55, 12.8, 13.05, 13.35, 15.93, 18.21]),
}

def layer(fn, t):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); G = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fn(L, G, t)
    g = G.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(6)).resize((W, H))
    out = Image.alpha_composite(g, g); out = Image.alpha_composite(out, L)
    return out

def shade():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        f = y / H
        a = 115 + 95 * abs(f - 0.45) / 0.55
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(min(225, a))))
    return im

if __name__ == "__main__":
    key = sys.argv[1]; c = REELS[key]
    od = f"../layers/{key}"; os.makedirs(od, exist_ok=True)
    if not os.path.exists("../layers/shade.png"): shade().save("../layers/shade.png")
    S = c["samples"] + [c["dur"]]
    overlays = []
    for i, t in enumerate(S[:-1]):
        fn = f"{od}/{i:02d}.png"
        layer(c["fn"], t + 0.001).save(fn)
        overlays.append(dict(kind="image", src=f"{REPO}/layers/{key}/{i:02d}.png", start=round(t, 3),
                             duration=round(S[i + 1] - t, 3), position=dict(x=0, y=0, width=1, height=1)))
    json.dump(overlays, open(f"{od}/overlays.json", "w"))
    if len(sys.argv) > 2:
        bg = Image.open(sys.argv[2]).convert("RGBA").resize((W, H))
        bg = Image.alpha_composite(bg, Image.open("../layers/shade.png"))
        ims = []
        for t in [float(x) for x in sys.argv[3].split(",")]:
            ims.append(Image.alpha_composite(bg, layer(c["fn"], t)).resize((360, 640)))
        sheet = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im.convert("RGB"), (i * 360, 0))
        sheet.save(f"/tmp/prev_{key}.png")
    print(key, len(overlays), "overlays")
