import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella", "D": "bm_george"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("D", "Hello, I have your package.", "Hello, I have your package.", 1.05, 1.0, 0.2, 1.5, "phone"),       # 0 phone rings, jumps
     ("G", "Great! Please leave it at the door.", None, 1.1, 1.05, 0.3, 0, None),                               # 1
     ("H", "What package?", None, 1.0, 1.05, 0.2, 0, None),                                                      # 2 walks in
     ("G", "Package? What package?", None, 1.15, 1.05, 0.15, 0, None),                                          # 3 locks phone
     ("H", "I heard you!", None, 1.05, 1.1, 0.15, 0, None),                                                      # 4
     ("G", "Probably a neighbour's delivery.", None, 1.1, 1.0, 1.4, 0, None),                                   # 5 -> knock, runs
     ("H", "Why are you running?", None, 1.1, 1.05, 0.15, 0, None),                                              # 6
     ("G", "Exercise!", None, 1.1, 1.1, 1.4, 0, None),                                                           # 7 -> grabs box
     ("H", "What's that behind you?", None, 1.05, 1.0, 0.2, 0, None),                                            # 8
     ("G", "My hands.", None, 1.0, 1.0, 0.3, 0, None),                                                           # 9
     ("H", "Daniel, that's a box!", None, 1.1, 1.15, 0.15, 0, None),                                             # 10
     ("G", "Oh. You noticed.", None, 1.0, 1.0, 0.5, 0, None),                                                    # 11 arms crossed
     ("H", "What did you buy?", None, 1.05, 1.0, 0.15, 0, None),                                                 # 12
     ("G", "Nothing important.", None, 1.15, 1.0, 0.15, 0, None),                                                # 13
     ("H", "Then show me.", None, 1.05, 1.0, 0.15, 0, None),                                                     # 14
     ("G", "It's a surprise.", None, 1.1, 1.0, 0.15, 0, None),                                                   # 15
     ("H", "For me?", None, 1.05, 1.05, 0.2, 0, "sweet"),                                                         # 16
     ("G", "Technically... no.", None, 1.05, 1.0, 0.4, 0, None),                                                 # 17
     ("H", "How much did it cost?", "HOW MUCH DID IT COST?", 0.9, 1.3, 1.1, 0, None),                           # 18 -> dramatic pause
     ("G", "Money.", None, 0.95, 1.0, 0.7, 0, None),                                                              # 19 she steps closer
     ("G", "Okay, okay! It was on sale!", None, 1.2, 1.15, 0.15, 0, None),                                       # 20
     ("H", "How much?", None, 1.0, 1.05, 0.15, 0, None),                                                         # 21
     ("G", "Let's focus on the discount, not the price.", None, 1.15, 1.0, 0.6, 0, None),                       # 22 -> opens box
     ("H", "You bought another gaming headset?!", None, 1.1, 1.25, 0.15, 0, None),                               # 23
     ("G", "My old one was getting old.", None, 1.1, 1.0, 0.15, 0, None),                                        # 24
     ("H", "You bought it last month!", None, 1.1, 1.2, 0.15, 0, None),                                          # 25
     ("G", "Exactly. It's already one month old!", None, 1.1, 1.05, 0.7, 0, None),                              # 26 stare
     ("H", "Fine. I'm ordering something too.", None, 1.05, 1.0, 0.15, 0, None),                                # 27
     ("G", "What?", None, 1.0, 1.05, 0.15, 0, None),                                                              # 28
     ("H", "A new handbag.", None, 1.0, 1.0, 0.15, 0, "sweet"),                                                   # 29
     ("G", "But you already have—", "But you already have—", 1.2, 1.05, 0.0, 0, None),                          # 30 cut off
     ("H", "Don't worry. It's on sale.", None, 0.95, 1.0, 0.8, 0, "sweet"),                                      # 31
     ("G", "I should've kept the box outside.", None, 0.9, 1.0, 0.0, 0, None)]                                   # 32
t = 0.0; buf = np.zeros(SR * 140, np.float32); segs = []
for i, (who, line, cap, sp, gain, pause, pre, fx) in enumerate(L):
    t += pre
    sp = min(1.3, sp * 1.08)
    a, _ = k.create(line, voice=V[who], speed=sp, lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 600): nz[-1] + 1200]
    if fx == "phone":
        a = band(a, 350, 3200) * 1.6; a = np.tanh(a * 1.5) / 1.5
    elif fx == "sweet":
        q = 1.07; a = np.interp(np.arange(0, len(a), q), np.arange(len(a)), a).astype(np.float32) * 1.05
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
total = t + 1.8
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
