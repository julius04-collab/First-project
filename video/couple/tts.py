import json, os, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.abspath(sys.argv[1]); ROOT = os.path.dirname(D)
sys.path.insert(0, D); import lines
k = Kokoro(ROOT + "/tts/kokoro.onnx", ROOT + "/tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella", "R": "am_fenrir", "M": "am_puck"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
t = 0.0; buf = np.zeros(SR * 160, np.float32); segs = []
for i, row in enumerate(lines.L):
    who, line = row[0], row[1]; o = row[2] if len(row) > 2 else {}
    t += o.get("pre", 0)
    sp = min(1.3, o.get("sp", 1.05) * 1.08)
    a, _ = k.create(o.get("say", line), voice=V[who], speed=sp, lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 600): nz[-1] + 1200]
    fx = o.get("fx")
    if fx == "sweet":
        q = 1.07; a = np.interp(np.arange(0, len(a), q), np.arange(len(a)), a).astype(np.float32) * 1.05
    elif fx == "deep":
        q = 0.93; a = np.interp(np.arange(0, len(a), q), np.arange(len(a)), a).astype(np.float32)
    elif fx == "mega":
        a = band(a, 300, 3600) * 2.2; a = np.tanh(a * 2.0) / 1.6
    elif fx == "sleepy":
        q = 0.94; a = np.interp(np.arange(0, len(a), q), np.arange(len(a)), a).astype(np.float32) * 0.85
    elif fx == "muffled":
        a = band(a, 80, 900) * 1.5
    a = a * o.get("gain", 1.0)
    n0 = int(t * SR); buf[n0:n0 + len(a)] += a
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(a[j*hop:(j+1)*hop] ** 2))) for j in range(len(a) // hop)]
    segs.append(dict(i=i, who=who, fx=fx, text=o.get("cap", line).replace("...", "…"), start=round(t, 3), end=round(t + len(a) / SR, 3), env=env))
    t += len(a) / SR + o.get("pause", 0.2)
p = np.percentile(np.concatenate([s["env"] for s in segs]), 95)
for s in segs: s["env"] = [round(min(1, e / p), 3) for e in s["env"]]
total = t + float(getattr(lines, "TAIL", 1.8))
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
