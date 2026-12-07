# Voiceless AKTE VS AKTE duel (beat + stamps only, 0 credits)
import sys, json, subprocess
import render_duel as D
import render2 as R
SP = D.SPEED
D.REELS["011"] = dict(title="AT AGE 23 · PART 3", L=("j/messi_barca", "MESSI"), Rt=("j/ronaldo", "CR7"),
    sub="SAME AGE. WHO WAS BETTER?",
    rows=[("GAMES", 64, 59, 0), ("GOALS", 57, 30, 1), ("ASSISTS", 27, 13, 1)],
    twist="BOTH WON", twist2="THEIR FIRST BALLON D'OR AT 23", twist_col=(255, 60, 60), q="WHO'S THE REAL GOAT?",
    seg=(0.0, (15.9 - 0.8) * SP - 0.2),
    ev={k: v * SP for k, v in dict(hook=0, sub=1.0, r1=2.0, r1n=2.7, r2=3.9, r2n=4.6, r3=5.8, r3n=6.5,
                                   twist=8.2, twist2=8.9, q=10.8, cta=12.0).items()},
    caption="AKTE VS AKTE #011: Messi vs Ronaldo at 23 – Part 3 📁⚽\n\nMessi: 57 goals, 27 assists in 64 games. Ronaldo: 30 goals, 13 assists in 59 games.\n\nBut BOTH won their first Ballon d'Or at 23 (Ronaldo 2008, Messi 2010)...\n\nSo who's the real GOAT? Comment MESSI or CR7 👇\n\n#messi #ronaldo #cr7 #goat #ballondor #football #soccer #footballfacts #barcelona #manchesterunited #fussballakte")
key = "011"
c, dur, s0, s1 = D.build(key)
fn = R.SCENES[0][0]
if len(sys.argv) > 1:
    for ts in sys.argv[1:]:
        D.frame(float(ts), fn).save(f"/tmp/d{key}_{ts}.png")
    sys.exit()
ev = {k: v / SP for k, v in c["ev"].items()}
hits = [(ev[k], 0.55) for k in ("r1n", "r2n", "r3n")] + [(0.05, 0.8), (ev["twist"], 1.0), (ev["cta"], 0.8)]
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-stream_loop", "-1", "-i", "beat.wav"]
for _ in hits: cmd += ["-i", "stamp.wav"]
fc = f"[0:a]volume=0.4,atrim=0:{dur:.2f},afade=t=out:st={dur-0.6:.2f}:d=0.6[b];"
labs = ["[b]"]
for i, (t, v) in enumerate(hits):
    ms = int(t * 1000); fc += f"[{i+1}:a]volume={v},adelay={ms}|{ms}[s{i}];"; labs.append(f"[s{i}]")
fc += "".join(labs) + f"amix=inputs={len(labs)}:duration=first:normalize=0[m]"
subprocess.run(cmd + ["-filter_complex", fc, "-map", "[m]", "-t", f"{dur:.2f}", "-ar", "44100", "-ac", "2", f"a{key}.wav"], check=True)
n = int(dur * R.FPS)
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{R.W}x{R.H}", "-r", str(R.FPS),
    "-i", "-", "-i", f"a{key}.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"akte{key}.mp4"], stdin=subprocess.PIPE)
for i in range(n):
    p.stdin.write(D.frame(i / R.FPS, fn).tobytes())
p.stdin.close(); p.wait()
json.dump({"caption": c["caption"], "duration": dur}, open(f"akte{key}.json", "w"))
print(key, "seconds", round(dur, 2))
