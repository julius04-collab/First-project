import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, are you ready?", None, 1.0, 1.05, 0.2, 0.8, None),                                         # 0
     ("G", "Almost. Give me five minutes.", None, 1.0, 1.0, 0.2, 0, None),                                   # 1
     ("H", "You said that twenty minutes ago!", "You said that 20 minutes ago!", 1.05, 1.25, 0.2, 0, None),  # 2
     ("G", "Relax. I'm a man of my word.", None, 1.0, 1.0, 0.2, 0, None),                                    # 3
     ("H", "Your word needs a new battery.", None, 1.0, 1.05, 1.3, 0, None),                                 # 4 -> gets up, wardrobe
     ("G", "Which shirt looks better? The black one or the blue one?", None, 1.05, 1.0, 0.2, 0, None),       # 5
     ("H", "Daniel, just wear something!", None, 1.05, 1.3, 1.8, 0, None),                                   # 6 -> shirt montage
     ("G", "Actually, I think the black one makes me look more mysterious.", None, 1.0, 1.0, 0.2, 0, None), # 7
     ("H", "You're not mysterious. You're delaying our lives!", None, 1.05, 1.3, 1.2, 0, None),              # 8 -> shirt on, comb
     ("H", "Are you seriously doing your hair now?", None, 1.0, 1.1, 0.2, 0, None),                          # 9
     ("G", "Appearance matters, babe.", None, 0.95, 1.0, 0.2, 0, None),                                      # 10
     ("H", "We've been waiting for forty minutes!", "We've been waiting for 40 minutes!", 1.05, 1.35, 0.2, 0, None),  # 11
     ("G", "And you expect me to leave looking like this?", None, 1.0, 1.0, 1.2, 0, None),                   # 12 -> mirror poses
     ("G", "Okay. I'm ready!", None, 1.0, 1.1, 1.0, 0, None),                                                # 13 -> keys, door
     ("G", "See? Five minutes. I told you!", "See? 5 minutes. I told you!", 1.0, 1.05, 0.3, 0, None),       # 14
     ("H", "Daniel...", "Daniel…", 0.85, 1.0, 0.2, 0, None),                                                 # 15
     ("G", "What?", None, 1.0, 1.0, 0.3, 0, None),                                                           # 16
     ("H", "I've been ready for the last thirty-five minutes.", "I've been ready for the last 35 minutes.", 0.95, 1.05, 1.3, 0, None),  # 17 -> confused hold
     ("G", "Then why didn't you leave?", None, 1.0, 1.0, 0.2, 0, None),                                      # 18
     ("H", "Because I'm waiting for you!", None, 1.05, 1.4, 0.6, 0, None),                                   # 19 -> looks at camera
     ("G", "So technically... we both wasted forty minutes.", "So technically… we both wasted 40 minutes.", 0.95, 1.0, 1.9, 0, None),  # 20 -> slow pillow
     ("G", "Babe, let's discuss this outside!", "BABE, LET'S DISCUSS THIS OUTSIDE!", 1.15, 1.35, 0.0, 0, None)]  # 21
t = 0.0; buf = np.zeros(SR * 140, np.float32); segs = []
for i, (who, line, cap, sp, gain, pause, pre, fx) in enumerate(L):
    t += pre
    sp = min(1.3, sp * 1.08)
    a, _ = k.create(line, voice=V[who], speed=sp, lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 600): nz[-1] + 1200]
    if fx == "phone":
        a = band(a, 350, 3200) * 1.6; a = np.tanh(a * 1.5) / 1.5
    elif fx == "muffled":
        a = band(a, 80, 900) * 1.5
    a = a * gain
    n0 = int(t * SR); buf[n0:n0 + len(a)] += a
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(a[j*hop:(j+1)*hop] ** 2))) for j in range(len(a) // hop)]
    segs.append(dict(i=i, who=who, fx=fx, text=(cap or line).replace("...", "…"), start=round(t, 3), end=round(t + len(a) / SR, 3), env=env))
    t += len(a) / SR + pause
p = np.percentile(np.concatenate([s["env"] for s in segs]), 95)
for s in segs: s["env"] = [round(min(1, e / p), 3) for e in s["env"]]
total = t + 2.4
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
