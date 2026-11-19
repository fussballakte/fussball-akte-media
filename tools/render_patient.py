"""FUSSBALL AKTE – PATIENT FILE design: R9 Ronaldo Nazario comeback"""
import sys, json, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CYAN = (60, 220, 255); RED = (255, 50, 60); GREEN = (70, 255, 140); WHITE = (235, 245, 250); DIM = (90, 130, 150)
GOLD = (255, 205, 70)
MONO = "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf"
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FXB = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
_fc = {}
def font(p, s):
    s = max(6, int(s))
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
def clamp(x, a=0, b=1): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eb(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# timeline (overwritten by patient_timing.json)
T = dict(title=0.0, y98=2.0, seizure=4.0, score98=6.0, y00=8.0, six=10.0, destroyed=11.0, career=12.5,
         y02=14.5, returns=15.5, goals=16.5, boot=17.5, final=18.5, hair=20.0, distract=21.5, q=24.0, cta=25.5, end=28.0)
try: T.update(json.load(open("patient_timing.json")))
except FileNotFoundError: pass

# ---------- background: hospital monitor ----------
bg = Image.new("RGB", (W, H), (4, 12, 20))
d = ImageDraw.Draw(bg)
for y in range(H):
    f = abs(y - H * 0.45) / (H * 0.7)
    c = int(18 * (1 - min(1, f)))
    d.line([(0, y), (W, y)], fill=(4, 12 + c, 22 + c))
grid = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(grid)
for x in range(0, W, 45): g.line([(x, 0), (x, H)], fill=(60, 220, 255, 16 if x % 225 else 34))
for y in range(0, H, 45): g.line([(0, y), (W, y)], fill=(60, 220, 255, 16 if y % 225 else 34))
BG = Image.alpha_composite(bg.convert("RGBA"), grid)
# scanlines
sl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s = ImageDraw.Draw(sl)
for y in range(0, H, 4): s.line([(0, y), (W, y)], fill=(0, 0, 0, 40))
SCAN = sl

def tw(t, f): return f.getlength(t)
def text(L, t, f, cx, y, col, a=1.0, anchor="c"):
    if a <= 0: return
    x = cx - tw(t, f) / 2 if anchor == "c" else cx
    ImageDraw.Draw(L).text((x, y), t, font=f, fill=col + (int(255 * clamp(a)),))
def typed(t, now, start, cps=26): return t[: int(max(0, now - start) * cps)]
def appear(now, start, dur=0.3):
    p = eo((now - start) / dur); return p, (1 - p) * 50

def state(t):
    if t < T["y98"]: return "calm"
    if t < T["y02"]: return "critical"
    return "recovered"

def ecg(L, G, t):
    """heart-monitor line across the top band; erratic in 'critical'"""
    st = state(t)
    col = {"calm": CYAN, "critical": RED, "recovered": GREEN}[st]
    y0, amp = 300, 70
    pts = []
    speed = 1.6 if st != "critical" else 2.6
    head = (t * speed) % 1.0
    for i in range(0, W + 1, 4):
        u = i / W
        ph = (u * (3 if st != "critical" else 6)) % 1.0
        if st == "critical":
            v = math.sin(u * 60 + t * 25) * 0.35 + (1.0 if 0.48 < ph < 0.52 else 0) * (1 if (int(u * 6) % 2) else -0.8)
        else:
            v = 0
            if 0.40 < ph < 0.43: v = -0.25
            elif 0.43 < ph < 0.46: v = 1.0
            elif 0.46 < ph < 0.49: v = -0.45
            elif 0.6 < ph < 0.68: v = 0.18 * math.sin((ph - 0.6) / 0.08 * math.pi)
        pts.append((i, y0 - v * amp))
    # draw only behind the sweeping head (monitor style)
    hx = head * W
    d = ImageDraw.Draw(L); dg = ImageDraw.Draw(G)
    trail = [p for p in pts if p[0] <= hx]
    rest = [p for p in pts if p[0] > hx + 60]
    if len(trail) > 1:
        dg.line(trail, fill=col + (255,), width=6); d.line(trail, fill=col + (255,), width=4)
    if len(rest) > 1:
        d.line(rest, fill=col + (70,), width=3)
    d.ellipse([hx - 9, pts[min(len(pts) - 1, int(hx / 4))][1] - 9, hx + 9, pts[min(len(pts) - 1, int(hx / 4))][1] + 9], fill=WHITE + (255,))
    # vitals
    bpm = {"calm": 72, "critical": 168 + int(10 * math.sin(t * 7)), "recovered": 64}[st]
    label = {"calm": "STABLE", "critical": "CRITICAL", "recovered": "RECOVERED"}[st]
    blink = st != "critical" or int(t * 4) % 2 == 0
    text(L, f"HR {bpm} BPM", font(MONO, 34), 60, 400, col, 1, anchor="l")
    if blink:
        lf = font(MONO, 34)
        text(L, label, lf, W - 60 - tw(label, lf), 400, col, 1, anchor="l")

def header(L, t):
    text(L, "FUSSBALL AKTE", font(MONO, 32), W / 2, 110, DIM, 1)
    text(L, "PATIENT FILE", font(FB, 64), W / 2, 150, WHITE, 1)
    text(L, typed("R9 · RONALDO NAZARIO", t, 0.2), font(MONO, 36), W / 2, 228, CYAN, 1)

def knee(L, G, t, start, crack_t):
    """stylised x-ray: femur + tibia + patella, glowing; red crack after crack_t"""
    a = clamp((t - start) / 0.4)
    if a <= 0: return
    cx, cy = W / 2, 1110
    xr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x = ImageDraw.Draw(xr)
    bone = (170, 235, 255, int(200 * a))
    x.rounded_rectangle([cx - 60, cy - 330, cx + 60, cy - 40], radius=50, fill=bone)        # femur
    x.ellipse([cx - 110, cy - 110, cx + 110, cy - 10], fill=bone)                          # condyles
    x.ellipse([cx - 55, cy - 175, cx + 25, cy - 95], fill=(220, 250, 255, int(230 * a)))   # patella
    x.rounded_rectangle([cx - 95, cy + 10, cx + 95, cy + 80], radius=30, fill=bone)        # tibial plateau
    x.rounded_rectangle([cx - 55, cy + 60, cx + 55, cy + 330], radius=40, fill=bone)       # tibia
    xr = xr.filter(ImageFilter.GaussianBlur(3))
    G.alpha_composite(xr.filter(ImageFilter.GaussianBlur(18)))
    L.alpha_composite(xr)
    if t >= crack_t:
        p = eo((t - crack_t) / 0.25)
        d = ImageDraw.Draw(L)
        path = [(cx - 120, cy - 20), (cx - 60, cy + 5), (cx - 20, cy - 25), (cx + 30, cy + 10), (cx + 80, cy - 15), (cx + 130, cy + 5)]
        n = max(2, int(len(path) * p))
        d.line(path[:n], fill=RED + (255,), width=10)
        ImageDraw.Draw(G).line(path[:n], fill=RED + (255,), width=24)

def alert(L, G, txt, cy, t, start, col=RED, size=100):
    if t < start: return
    p = eb((t - start) / 0.25)
    f = font(FB, size * (0.6 + 0.4 * min(p, 1)))
    w = tw(txt, f) + 70
    on = int((t - start) * 5) % 2 == 0 or t - start > 1.2
    d = ImageDraw.Draw(L)
    if on:
        d.rectangle([W / 2 - w / 2, cy - 18, W / 2 + w / 2, cy + f.size * 1.1], outline=col + (255,), width=8)
        text(G, txt, f, W / 2, cy, col, 1); text(L, txt, f, W / 2, cy, col, 1)

def year(L, G, y, t, start, end, col):
    if not (start <= t < end): return
    p, off = appear(t, start, 0.25)
    text(G, y, font(FB, 230), W / 2, 470 + off, col, p * 0.8)
    text(L, y, font(FB, 230), W / 2, 470 + off, WHITE, p)

def scene(L, G, t):
    header(L, t); ecg(L, G, t)
    # 1998
    year(L, G, "1998", t, T["y98"], T["y00"], RED)
    if T["y98"] <= t < T["y00"]:
        a, off = appear(t, T["y98"] + 0.2)
        text(L, "WORLD CUP FINAL", font(FXB, 64), W / 2, 760 + off, WHITE, a)
        text(L, typed("HOURS BEFORE KICK-OFF:", t, T["y98"] + 0.5), font(MONO, 40), W / 2, 870, DIM, 1)
        alert(L, G, "SEIZURE", 960, t, T["seizure"], RED, 130)
        if t >= T["score98"]:
            a, off = appear(t, T["score98"])
            text(L, "FRANCE 3 – 0 BRAZIL", font(FB, 80), W / 2, 1210 + off, WHITE, a)
    # 2000
    year(L, G, "2000", t, T["y00"], T["y02"], RED)
    if T["y00"] <= t < T["y02"]:
        a, off = appear(t, T["y00"] + 0.2)
        text(L, "FIRST GAME BACK", font(FXB, 60), W / 2, 740 + off, WHITE, a)
        knee(L, G, t, T["y00"] + 0.3, T["destroyed"])
        if t >= T["six"]:
            n = min(6, int((t - T["six"]) * 9) + 1)
            text(G, f"{n} MIN", font(FB, 120), W / 2, 1460, RED, 1); text(L, f"{n} MIN", font(FB, 120), W / 2, 1460, WHITE, 1)
        alert(L, G, "KNEE DESTROYED", 1625, t, T["career"], RED, 70)
    # 2002
    year(L, G, "2002", t, T["y02"], T["q"], GREEN)
    if T["y02"] <= t < T["q"]:
        a, off = appear(t, T["returns"])
        text(L, "HE RETURNS.", font(FXB, 70), W / 2, 740 + off, GREEN, a)
        rows = [("goals", "8", "GOALS"), ("boot", "★", "GOLDEN BOOT"), ("final", "2", "GOALS IN THE FINAL")]
        for i, (k, big, lab) in enumerate(rows):
            if t < T[k]: continue
            a, off = appear(t, T[k])
            y = 860 + i * 165
            bigtxt = str(int(8 * eo((t - T[k]) / 0.5))) if k == "goals" else big
            if big == "★":
                d = ImageDraw.Draw(G); cxs, cys, r = 260, y + 60, 55
                pts = [(cxs + r * math.cos(math.radians(-90 + j * 36)) * (1 if j % 2 == 0 else 0.45),
                        cys + r * math.sin(math.radians(-90 + j * 36)) * (1 if j % 2 == 0 else 0.45)) for j in range(10)]
                d.polygon(pts, fill=GOLD + (int(255 * a),)); ImageDraw.Draw(L).polygon(pts, fill=GOLD + (int(255 * a),))
            else:
                text(G, bigtxt, font(FB, 130), 260, y - 10 + off, GOLD, a); text(L, bigtxt, font(FB, 130), 260, y - 10 + off, GOLD, a)
            text(L, lab, font(FXB, 58), 360, y + 30 + off, WHITE, a, anchor="l")
        if t >= T["hair"]:
            a, off = appear(t, T["hair"])
            text(L, "AND THE HAIRCUT?", font(FB, 72), W / 2, 1380 + off, WHITE, a)
        if t >= T["distract"]:
            a, off = appear(t, T["distract"])
            text(L, typed("A DISTRACTION FROM HIS INJURY.", t, T["distract"], 30), font(MONO, 40), W / 2, 1480, CYAN, 1)
    # ending
    if t >= T["q"]:
        alert(L, G, "FULLY RECOVERED", 560, t, T["q"] - 0.1, GREEN, 86)
        a, off = appear(t, T["q"])
        text(L, "GREATEST", font(FB, 120), W / 2, 820 + off, WHITE, a)
        text(L, "COMEBACK EVER?", font(FB, 104), W / 2, 960 + off, WHITE, a)
        for i, (lab, x, col) in enumerate((("YES", 330, GREEN), ("NO", 750, RED))):
            pa = clamp((t - T["cta"] - i * 0.15) / 0.3)
            if pa <= 0: continue
            f = font(FB, 80); w = tw(lab, f) + 110
            ImageDraw.Draw(L).rounded_rectangle([x - w / 2, 1180, x + w / 2, 1300], radius=60, fill=col + (int(255 * pa),))
            text(L, lab, f, x, 1193, (4, 12, 20), pa)
        text(L, "COMMENT BELOW", font(MONO, 40), W / 2, 1350, DIM, clamp((t - T["cta"]) / 0.3))

def frame(t):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); G = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    scene(L, G, t)
    img = BG.copy()
    glow = G.filter(ImageFilter.GaussianBlur(20))
    img = Image.alpha_composite(img, glow); img = Image.alpha_composite(img, glow)
    img = Image.alpha_composite(img, L); img = Image.alpha_composite(img, SCAN)
    # red flash on critical hits
    for s in (T["seizure"], T["destroyed"]):
        if 0 <= t - s < 0.25:
            fl = Image.new("RGBA", (W, H), RED + (int(90 * (1 - (t - s) / 0.25)),)); img = Image.alpha_composite(img, fl)
    if 0 <= t - T["y02"] < 0.25:
        fl = Image.new("RGBA", (W, H), GREEN + (int(70 * (1 - (t - T["y02"]) / 0.25)),)); img = Image.alpha_composite(img, fl)
    return img.convert("RGB")

SR = 44100
def sfx(dur):
    n = int(dur * SR); out = np.zeros(n)
    def add(sig, at):
        i = int(at * SR); j = min(n, i + len(sig))
        if 0 <= i < n: out[i:j] += sig[: j - i]
    tb = np.arange(int(0.12 * SR)) / SR
    beep = np.sin(2 * np.pi * 1000 * tb) * np.minimum(1, (0.12 - tb) * 60) * 0.18
    ta = np.arange(int(0.18 * SR)) / SR
    alarm = np.sign(np.sin(2 * np.pi * 880 * ta)) * 0.10
    tt = np.arange(int(0.5 * SR)) / SR
    thud = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(55 + 150 * np.exp(-tt * 40)) / SR) * np.exp(-tt * 9)) * 0.8
    k = 0.0
    while k < dur:  # heartbeat beeps follow the monitor state
        add(beep * (0.8 if state(k) != "critical" else 0.6), k)
        k += 0.83 if state(k) == "calm" else (0.36 if state(k) == "critical" else 0.94)
    for s in (T["seizure"], T["destroyed"]):
        for r in range(3): add(alarm, s + r * 0.25)
    for s in (0.02, T["seizure"], T["destroyed"], T["y02"], T["q"]): add(thud, s)
    return out

def build_audio(dur, out="patient_audio.wav"):
    s = sfx(dur); s = s / max(1e-6, np.abs(s).max()) * 0.8
    with wave.open("patient_sfx.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-stream_loop", "-1", "-i", "beat.wav", "-i", "patient_sfx.wav",
                    "-filter_complex", f"[0:a]volume=0.2,atrim=0:{dur:.2f},afade=t=out:st={dur-0.6:.2f}:d=0.6[b];[1:a]aformat=channel_layouts=stereo,volume=0.9[s];[b][s]amix=inputs=2:duration=first:normalize=0[m]",
                    "-map", "[m]", "-t", f"{dur:.2f}", "-ar", "44100", "-ac", "2", out], check=True)
    return out

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for ts in sys.argv[2:]: frame(float(ts)).save(f"/tmp/p_{ts}.png")
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else "akte008_patient.mp4"
    dur = T["end"]; audio = build_audio(dur)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print(out, dur)
