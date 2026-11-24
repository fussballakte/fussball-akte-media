"""FUSSBALL AKTE – GUESS THE AKTE (no voice): #009 Miroslav Klose"""
import sys, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_case as C
from render_case import W, H, FPS, RED, GREEN, WHITE, BLACK, INK, TYPE, FB, FXB, font, clamp, eo, eb, card, put, text, typed, stamp, redact_reveal, pin, string, BG

T = dict(classified=0.25, hook=1.5, c1=4.0, c2=7.8, c3=11.6, c4=15.6, cd3=19.6, cd2=20.4, cd1=21.2, reveal=22.0,
         ident=23.4, cta=24.6, closed=27.4, end=29.5)

def folder(L, op, cy=960):
    fw, fh = 900, 620
    x0, y0 = W / 2 - fw / 2, cy - fh / 2
    d = ImageDraw.Draw(L)
    d.rounded_rectangle([x0, y0 - 40, x0 + 300, y0 + 20], radius=14, fill=(20, 70, 40, 255))
    d.rounded_rectangle([x0, y0, x0 + fw, y0 + fh], radius=16, fill=(16, 58, 33, 255))
    ch = fh * (1 - op)
    if ch > 4:
        d.rounded_rectangle([x0 + 8, y0 + fh - ch, x0 + fw - 8, y0 + fh], radius=16, fill=(28, 92, 52, 255))
        if ch > 200:
            text(L, "FUSSBALL AKTE", font(TYPE, 58), W / 2, y0 + fh - ch / 2 - 80, (220, 240, 225), 1)
            text(L, "CASE #009", font(TYPE, 84), W / 2, y0 + fh - ch / 2 - 10, (240, 250, 240), 1)

CLUES = [  # key, x, y, angle, lines
    ("c1", 290, 640, -3, ["I TRAINED AS", "A CARPENTER."]),
    ("c2", 790, 700, 3, ["I REFUSED A", "PENALTY. I WAS", "NOT FOULED."]),
    ("c3", 290, 1090, 2, ["I TOLD THE REF", "TO CANCEL MY", "OWN GOAL.", "(HANDBALL)"]),
    ("c4", 790, 1150, -2, None),
]

def clue_card(key, lines, t):
    c = card(480, 380)
    cd = Image.new("RGBA", c.size, (0, 0, 0, 0)); cd.alpha_composite(c)
    n = key[1]
    text(cd, f"CLUE #{n}", font(TYPE, 40), c.width / 2, 44, RED)
    if lines is None:
        v = int(16 * eo((t - T[key] - 0.2) / 1.0))
        text(cd, str(v), font(FB, 150), c.width / 2, 92, INK)
        text(cd, "WORLD CUP GOALS.", font(TYPE, 36), c.width / 2, 272, INK)
        text(cd, "MOST EVER.", font(TYPE, 36), c.width / 2, 318, RED)
    else:
        full = " / ".join(lines)
        shown = typed(full, t, T[key] + 0.15, 30)
        parts = shown.split(" / ")
        for i, ln in enumerate(parts):
            text(cd, ln, font(TYPE, 38), c.width / 2, 110 + i * 58, INK)
    return cd

def scene(L, t):
    d = ImageDraw.Draw(L)
    text(L, "FUSSBALL AKTE", font(TYPE, 34), W / 2, 120, (200, 190, 170), 1)
    d.line([(W / 2 - 220, 168), (W / 2 + 220, 168)], fill=(120, 30, 35, 255), width=3)
    sy = (t * 520) % (H + 400) - 200
    d.rectangle([0, sy, W, sy + 3], fill=(255, 40, 50, 60))

    if t < T["hook"] + 0.3:
        slam = eb(t / 0.3); op = eo((t - 1.0) / 0.5)
        fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); folder(fl, op)
        put(L, fl, W / 2, H / 2 + (1 - min(slam, 1)) * 300, 0, 1, clamp(1 - (t - T["hook"]) / 0.3))
        stamp(L, "CLASSIFIED", W / 2, 1360, t, T["classified"], size=96, angle=-9)
        if t < T["hook"]: return

    # header line during the game
    if t >= T["hook"]:
        a = clamp((t - T["hook"]) / 0.3)
        text(L, "GUESS THE PLAYER", font(FB, 92), W / 2, 230, WHITE, a)
        if t < T["c1"]:
            text(L, typed("4 CLUES. CAN YOU NAME HIM?", t, T["hook"] + 0.4, 26), font(TYPE, 44), W / 2, 360, (230, 220, 200), 1)
            # unknown suspect silhouette card
            c = card(520, 560); cd = Image.new("RGBA", c.size, (0, 0, 0, 0)); cd.alpha_composite(c)
            text(cd, "SUSPECT", font(TYPE, 40), c.width / 2, 50, RED)
            text(cd, "?", font(FB, 300), c.width / 2, 110, INK)
            ImageDraw.Draw(cd).rectangle([60, 470, c.width - 60, 530], fill=BLACK + (255,))
            put(L, cd, W / 2, 1000, -2, 1, a)
        else:
            text(L, "PAUSE IF YOU NEED TIME", font(TYPE, 34), W / 2, 345, (170, 160, 140), clamp((t - T["c1"]) / 0.3) * (1 - clamp((t - T["cd3"]) / 0.3)))

    # clue board
    board = 1 - clamp((t - T["cd3"]) / 0.3) * 0.8
    pins = []
    for key, x, y, ang, lines in CLUES:
        if t < T[key]: continue
        p = eb((t - T[key]) / 0.35)
        put(L, clue_card(key, lines, t), x, y + (1 - min(p, 1)) * 120, ang, 0.85 + 0.15 * min(p, 1), clamp(p * 2) * board)
        pins.append((x, y - 175))
    for i in range(1, len(pins)):
        string(L, pins[i - 1], pins[i], eo((t - T[CLUES[i][0]] - 0.2) / 0.5) * board)
    for (x, y) in pins: pin(L, x, y)

    # countdown
    for k, n in (("cd3", "3"), ("cd2", "2"), ("cd1", "1")):
        if T[k] <= t < T[k] + 0.8 and t < T["reveal"]:
            p = (t - T[k]) / 0.8
            f = font(FB, 420 * (1.3 - 0.3 * eo(p * 2)))
            text(L, n, f, W / 2, 680, RED, 1 - max(0, p - 0.7) / 0.3)
    # reveal
    if t >= T["reveal"]:
        a = clamp((t - T["reveal"]) / 0.25)
        d.rectangle([0, 380, W, 1700], fill=(10, 9, 8, int(200 * a)))
        c = card(760, 520); cd = Image.new("RGBA", c.size, (0, 0, 0, 0)); cd.alpha_composite(c)
        text(cd, "SUSPECT IDENTIFIED", font(TYPE, 42), c.width / 2, 50, RED)
        lyr = Image.new("RGBA", c.size, (0, 0, 0, 0))
        redact_reveal(lyr, "MIROSLAV", font(FB, 110), c.width / 2, 140, INK, t, T["reveal"] + 0.3)
        redact_reveal(lyr, "KLOSE", font(FB, 150), c.width / 2, 270, INK, t, T["reveal"] + 0.6)
        cd.alpha_composite(lyr)
        put(L, cd, W / 2, 820, -2, 1, a)
        if t >= T["ident"]:
            stamp(L, "IDENTIFIED", W / 2, 1110, t, T["ident"], size=96, color=GREEN, angle=-7)
    if t >= T["cta"]:
        a = clamp((t - T["cta"]) / 0.3)
        text(L, "DID YOU GET IT?", font(FB, 86), W / 2, 1250, WHITE, a)
        text(L, "COMMENT THE CLUE THAT GAVE IT AWAY", font(TYPE, 34), W / 2, 1360, (230, 220, 200), a)
        for i, lab in enumerate(("#1", "#2", "#3", "#4")):
            pa = clamp((t - T["cta"] - 0.3 - i * 0.12) / 0.3)
            x = 210 + i * 220
            d.rounded_rectangle([x - 85, 1420, x + 85, 1510], radius=45, fill=(214, 35, 45, int(255 * pa)))
            text(L, lab, font(FB, 62), x, 1430, WHITE, pa)
    if t >= T["closed"]:
        stamp(L, "CASE CLOSED", W / 2, 1590, t, T["closed"], size=90, angle=-8)

def frame(t):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); scene(L, t)
    img = Image.alpha_composite(BG, L)
    for s in (T["classified"], T["ident"], T["closed"]):
        if 0 <= t - s < 0.18:
            k = int(14 * (1 - (t - s) / 0.18))
            img = img.transform(img.size, Image.AFFINE, (1, 0, random.randint(-k, k), 0, 1, random.randint(-k, k)))
    return img.convert("RGB")

SR = 44100
def build_audio(dur, out="guess_audio.wav"):
    n = int(dur * SR); s = np.zeros(n)
    def add(sig, at):
        i = int(at * SR); j = min(n, i + len(sig))
        if 0 <= i < n: s[i:j] += sig[: j - i]
    tt = np.arange(int(0.5 * SR)) / SR
    thud = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(55 + 150 * np.exp(-tt * 40)) / SR) * np.exp(-tt * 9)) * 0.9
    tb = np.arange(int(0.15 * SR)) / SR
    tick = np.sin(2 * np.pi * 1200 * tb) * np.exp(-tb * 25) * 0.4
    tk = np.arange(int(0.025 * SR)) / SR
    click = np.sin(2 * np.pi * 1800 * tk) * np.exp(-tk * 400) * 0.22
    rt = np.arange(int(0.25 * SR)) / SR
    rip = np.sin(2 * np.pi * np.cumsum(900 - 700 * rt / 0.25) / SR) * np.exp(-rt * 10) * 0.3
    for at in (0.05, T["classified"], T["ident"], T["closed"]): add(thud, at)
    for k in ("c1", "c2", "c3", "c4"): add(thud * 0.45, T[k])
    for k in ("cd3", "cd2", "cd1"): add(tick, T[k])
    for at in (T["reveal"] + 0.3, T["reveal"] + 0.6): add(rip, at)
    for key, _, _, _, lines in CLUES:
        if lines:
            for i in range(len(" / ".join(lines))): add(click, T[key] + 0.15 + i / 30)
    s = s / max(1e-6, np.abs(s).max()) * 0.9
    with wave.open("guess_sfx.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-stream_loop", "-1", "-i", "beat.wav", "-i", "guess_sfx.wav",
                    "-filter_complex", f"[0:a]volume=0.5,atrim=0:{dur:.2f},afade=t=out:st={dur-0.6:.2f}:d=0.6[b];[1:a]aformat=channel_layouts=stereo,volume=0.9[x];[b][x]amix=inputs=2:duration=first:normalize=0[m]",
                    "-map", "[m]", "-t", f"{dur:.2f}", "-ar", "44100", "-ac", "2", out], check=True)
    return out

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for ts in sys.argv[2:]: frame(float(ts)).save(f"/tmp/g9_{ts}.png")
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else "akte009_guess.mp4"
    dur = T["end"]; audio = build_audio(dur)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print(out, dur)
