# RECORD FILE – giant number hook from frame 0, then bar duel. Voice is added later via vidiq_compose.
import sys, math, random, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render2 as R
from render2 import (W, H, FPS, GREEN, RED, WHITE, MUTED, FB, FXB, FBOLD, font, draw_text, stamp,
                     clamp, ease_out, ease_back, asset, paste, text_w, BG)

GREY = (120, 132, 125)
GOLD = (255, 205, 60)
# voice line starts (from vidiq scriptLines)
T = dict(v0=0.0, v1=2.12, v2=4.15, v3=6.66, v4=9.90, v5=13.14, v6=15.10, end=18.0)
T["count_end"] = 1.15
T["smash"] = 7.35
T["chart"] = T["v3"] - 0.1
T["others"] = T["v4"] + 0.3
T["line70"] = T["v4"] + 1.6
T["unbroken"] = T["v5"]
T["cta"] = T["v6"]

ROWS = [("MESSI", "2012", 91, GREEN, "j/messi_barca"),
        ("G. MÜLLER", "1972", 85, WHITE, None),
        ("RONALDO", "2013", 69, GREY, "j/ronaldo"),
        ("LEWANDOWSKI", "2021", 69, GREY, None),
        ("MBAPPÉ", "2025", 66, GREY, "j/mbappe")]

X0, XMAX = 90, 930
def bx(v): return X0 + (XMAX - X0) * v / 91

def scene(L, G, t):
    d = L.copy()  # unused
    R.header(L, G, t, None)
    stamp(L, "RECORD FILE #012", W / 2, 262, t, 0.0, size=46, angle=-3)
    chart_on = t >= T["chart"]
    # ---- big number ----
    n = int(round(91 * ease_out(t / T["count_end"])))
    pulse = 1 + (0.12 * math.exp(-(t - T["count_end"]) * 6) if t >= T["count_end"] else 0)
    if chart_on:
        k = ease_out((t - T["chart"]) / 0.5)
        size = int((330 - 150 * k)); cy = 380 - 40 * k
    else:
        k1 = ease_out((t - T["v1"]) / 0.4) if t >= T["v1"] else 0
        size = int(470 - 140 * k1); cy = 560 - 180 * k1
    f = font(FB, max(8, int(size * pulse)))
    col = GREEN if t >= T["count_end"] else WHITE
    draw_text(G, str(n), f, W / 2, cy, col, 1)
    draw_text(L, str(n), f, W / 2, cy, col, 1)
    lab_y = cy + size * pulse * 1.08
    draw_text(L, "GOALS", font(FXB, 62 if not chart_on else 44), W / 2, lab_y, WHITE, 1, spacing=12)
    # ---- "in one single year" ----
    if not chart_on:
        a, off = R.appear(t, T["v1"])
        draw_text(L, "IN ONE SINGLE YEAR", font(FB, 78), W / 2, 900 + off, WHITE, a)
        # calendar chip
        if t >= T["v1"] + 0.3:
            pa, s = R.pop_in(t, T["v1"] + 0.3, 0.4)
            dd = ImageDraw.Draw(L)
            w = 300 * s
            dd.rounded_rectangle([W / 2 - w / 2, 1010, W / 2 + w / 2, 1010 + 100 * s], radius=22, fill=RED + (int(255 * pa),))
            draw_text(L, "2012", font(FB, int(max(8, 76 * s))), W / 2, 1012, WHITE, pa)
        # messi jersey + name
        if t >= T["v2"]:
            p = clamp((t - T["v2"]) / 0.35)
            paste(L, asset("j/messi_barca", 360), W / 2 + 500 * (1 - ease_out(p)), 1320, clamp(p * 2), 1, angle=-4 + 2 * math.sin(t * 2))
            a, off = R.appear(t, T["v2"] + 0.25)
            draw_text(L, "LIONEL MESSI", font(FB, 70), W / 2, 1520 + off, GREEN, a)
    else:
        fa = clamp((t - T["chart"]) / 0.3)
        # ---- bar chart ----
        dd = ImageDraw.Draw(L); dg = ImageDraw.Draw(G)
        for i, (name, yr, v, colr, _) in enumerate(ROWS):
            st = T["chart"] + 0.15 * i if i < 2 else T["others"] + 0.35 * (i - 2)
            if t < st: continue
            y = 690 + i * 150
            a = clamp((t - st) / 0.25)
            draw_text(L, name, font(FB, 46), X0, y, WHITE if i < 2 else MUTED, a, anchor="l")
            draw_text(L, yr, font(FBOLD, 36), X0 + text_w(name, font(FB, 46)) + 22, y + 8, MUTED, a, anchor="l")
            p = ease_out((t - st) / 0.9)
            x1 = X0 + (bx(v) - X0) * p
            dd.rounded_rectangle([X0, y + 62, max(X0 + 10, x1), y + 116], radius=14, fill=colr + (int(255 * a),))
            if i == 0: dg.rounded_rectangle([X0, y + 62, max(X0 + 10, x1), y + 116], radius=14, fill=GREEN + (200,))
            val = str(int(round(v * p)))
            vf = font(FB, 50)
            tx = x1 - text_w(val, vf) - 16
            draw_text(L, val, vf, max(X0 + 10, tx), y + 62, (5, 8, 6), a, anchor="l")
        # smashed stamp on Müller row
        if t >= T["smash"] and t < T["others"]:
            stamp(L, "RECORD BROKEN", W / 2, 1240, t, T["smash"], size=64, color=RED, angle=-5)
        # line at 70
        if t >= T["line70"]:
            a = clamp((t - T["line70"]) / 0.3)
            x = bx(70)
            p = ease_out((t - T["line70"]) / 0.5)
            ytop, ybot = 660, 660 + (1440 - 660) * p
            yy = ytop
            while yy < ybot:
                dd.line([(x, yy), (x, min(ybot, yy + 22))], fill=RED + (int(255 * a),), width=6)
                yy += 36
            draw_text(L, "70", font(FB, 44), x, 608, RED, a)
            a2, off = R.appear(t, T["line70"] + 0.4)
            if t < T["unbroken"]:
                draw_text(L, "NOBODY HAS REACHED 70 SINCE", font(FB, 52), W / 2, 1460 + off, RED, a2)
        if t >= T["unbroken"]:
            stamp(L, "UNBROKEN · 14 YEARS", W / 2, 1530, t, T["unbroken"], size=58, color=RED, angle=-4)
        if t >= T["v5"] + 0.6 and t < T["cta"]:
            a, off = R.appear(t, T["v5"] + 0.6)
            draw_text(G, "WILL ANYONE BREAK IT?", font(FB, 60), W / 2, 1640 + off, GREEN, a)
            draw_text(L, "WILL ANYONE BREAK IT?", font(FB, 60), W / 2, 1640 + off, GREEN, a)
        if t >= T["cta"]:
            a, s = R.pop_in(t, T["cta"], 0.4)
            pulse = 1 + 0.05 * math.sin((t - T["cta"]) * 9)
            for lab, x, c in (("YES", 240, GREEN), ("NO", 840, RED)):
                f = font(FB, max(8, int(70 * s * pulse)))
                w = text_w(lab, f) + 90
                dd.rounded_rectangle([x - w / 2, 1640, x + w / 2, 1640 + 105 * s], radius=52, fill=c + (int(255 * a),))
                draw_text(L, lab, f, x, 1649, (5, 8, 6), a)
            draw_text(L, "COMMENT", font(FXB, 38), W / 2, 1672, WHITE, a, spacing=6)

HITS = [T["count_end"], T["v1"] + 0.3, T["v2"], T["smash"], T["unbroken"], T["cta"]]

def frame(t):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); G = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    scene(L, G, t)
    img = BG.copy()
    glow = G.filter(ImageFilter.GaussianBlur(24))
    img = Image.alpha_composite(img, glow); img = Image.alpha_composite(img, glow)
    img = Image.alpha_composite(img, G); img = Image.alpha_composite(img, L)
    for s in (T["count_end"], T["smash"], T["unbroken"]):
        if 0 <= t - s < 0.18:
            k = int(16 * (1 - (t - s) / 0.18))
            img = img.transform(img.size, Image.AFFINE, (1, 0, random.randint(-k, k), 0, 1, random.randint(-k, k)))
    return img.convert("RGB")

SR = 44100
def build_audio(dur, out="record_audio.wav"):
    n = int(dur * SR); s = np.zeros(n)
    def add(sig, t):
        i = int(t * SR); j = min(n, i + len(sig))
        if 0 <= i < n: s[i:j] += sig[: j - i]
    tt = np.arange(int(0.5 * SR)) / SR
    thud = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(55 + 150 * np.exp(-tt * 40)) / SR) * np.exp(-tt * 9)) * 0.9
    tk = np.arange(int(0.03 * SR)) / SR
    for h in HITS: add(thud, h)
    # counter ticks rising in pitch
    last = -1
    for i in range(int(T["count_end"] * 60)):
        tm = i / 60; v = int(round(91 * ease_out(tm / T["count_end"])))
        if v != last and i % 2 == 0:
            add(np.sin(2 * np.pi * (900 + 8 * v) * tk) * np.exp(-tk * 250) * 0.3, tm)
        last = v
    # bar whooshes (tonal sweep)
    sw_t = np.arange(int(0.35 * SR)) / SR
    sweep = np.sin(2 * np.pi * np.cumsum(300 + 900 * sw_t / 0.35) / SR) * np.sin(np.pi * sw_t / 0.35) * 0.18
    for st in [T["chart"], T["chart"] + 0.15, T["others"], T["others"] + 0.35, T["others"] + 0.7]: add(sweep, st)
    s = s / max(1e-6, np.abs(s).max()) * 0.9
    with wave.open("record_sfx.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-stream_loop", "-1", "-i", "beat.wav", "-i", "record_sfx.wav",
                    "-filter_complex", f"[0:a]volume=0.22,atrim=0:{dur:.2f},afade=t=out:st={dur-0.6:.2f}:d=0.6[b];[1:a]aformat=channel_layouts=stereo,volume=0.8[x];[b][x]amix=inputs=2:duration=first:normalize=0[m]",
                    "-map", "[m]", "-t", f"{dur:.2f}", "-ar", "44100", "-ac", "2", out], check=True)
    return out

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for ts in sys.argv[2:]: frame(float(ts)).save(f"/tmp/r_{ts}.png")
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else "akte012_record.mp4"
    dur = T["end"]; audio = build_audio(dur)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("done", out)
