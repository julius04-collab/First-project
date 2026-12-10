import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe! I have an idea!", None, 1.1, 1.15, 0.2, 1.3, None),                                         # 0 walks in
     ("G", "Should I be worried?", None, 0.95, 1.0, 0.2, 0, None),                                             # 1
     ("H", "Let's recreate our first date!", None, 1.1, 1.15, 0.3, 0, None),                                   # 2
     ("G", "Our first date? That sounds amazing!", None, 1.05, 1.1, 0.2, 0, None),                             # 3
     ("H", "Really?", None, 1.0, 1.05, 0.2, 0, None),                                                          # 4
     ("G", "Of course! I remember everything!", None, 1.05, 1.15, 0.6, 0, None),                               # 5
     ("H", "Okay. Where did we go?", None, 1.0, 1.0, 0.2, 0, None),                                           # 6
     ("G", "That restaurant!", None, 1.05, 1.1, 0.2, 0, None),                                                 # 7
     ("H", "Which restaurant?", None, 1.0, 1.0, 0.3, 0, None),                                                 # 8
     ("G", "The one... with the food!", None, 1.0, 1.05, 0.3, 0, None),                                        # 9
     ("H", "Daniel!", "DANIEL!", 1.0, 1.3, 0.2, 0, None),                                                       # 10
     ("G", "Wait! I remember. I ordered a double cheeseburger.", None, 1.05, 1.1, 0.4, 0, None),              # 11 flashback
     ("H", "What did I wear?", None, 0.95, 1.0, 0.3, 0, None),                                                 # 12
     ("G", "Clothes.", None, 0.95, 1.0, 1.0, 0, None),                                                         # 13 stare
     ("G", "Beautiful clothes, obviously.", None, 1.1, 1.05, 0.5, 0, None),                                   # 14
     ("H", "What was the first thing you said to me?", None, 1.0, 1.0, 0.2, 0, None),                         # 15
     ("G", "I said you were beautiful.", None, 1.0, 1.05, 0.3, 0, None),                                       # 16
     ("H", "No. You asked if the seat was taken.", None, 0.95, 1.05, 0.3, 0, None),                           # 17 flashback
     ("G", "Right! Romantic beginnings!", None, 1.05, 1.1, 0.4, 0, None),                                     # 18
     ("H", "And what did we talk about?", None, 1.0, 1.0, 0.2, 0, None),                                       # 19
     ("G", "Food.", None, 1.0, 1.0, 0.3, 0, None),                                                             # 20
     ("H", "We talked about our dreams and our future!", None, 1.05, 1.2, 0.2, 0, None),                      # 21
     ("G", "Exactly. My dream was to order dessert.", None, 1.0, 1.05, 0.7, 0, None),                         # 22 folds arms
     ("H", "So you remember absolutely nothing romantic?", None, 1.0, 1.1, 0.2, 0, None),                     # 23
     ("G", "That's not true!", None, 1.05, 1.15, 0.3, 0, None),                                                # 24
     ("H", "Prove it.", None, 0.9, 1.0, 0.4, 0, None),                                                         # 25
     ("G", "I remember the exact moment I fell in love with you.", None, 0.95, 1.0, 0.3, 0, None),            # 26
     ("H", "Really? When?", None, 1.0, 1.05, 1.0, 0, None),                                                    # 27 pause
     ("G", "When you said we could share your fries.", None, 0.95, 1.0, 1.0, 0, None),                       # 28 pillow
     ("G", "And that's when I knew... you're the one!", None, 1.05, 1.15, 0.0, 0, None)]                      # 29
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
total = t + 1.8
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
