import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella", "W": "bm_george"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, this place is beautiful!", None, 1.05, 1.1, 0.15, 2.4, None),                            # 0
     ("G", "I know! I wanted us to have a special evening.", None, 1.0, 1.0, 0.9, 0, None),                # 1 -> opens menu
     ("G", "Wow... these prices are special too.", "Wow… these prices are special too.", 0.95, 1.0, 0.15, 0, None),  # 2
     ("H", "What?", None, 1.0, 1.0, 0.15, 0, None),                                                        # 3
     ("G", "Nothing, baby. Nothing.", None, 1.05, 1.0, 1.0, 0, None),                                       # 4 -> waiter arrives
     ("W", "What would you like to order?", None, 1.0, 1.0, 0.15, 0, None),                                # 5
     ("H", "I'll have the pasta and a lemonade.", None, 1.0, 1.0, 0.15, 0, None),                          # 6
     ("G", "And I'll have... a glass of water.", "And I'll have… a glass of water.", 1.0, 1.0, 0.15, 0, None),  # 7
     ("H", "Just water?", None, 1.0, 1.05, 0.15, 0, None),                                                 # 8
     ("G", "I'm staying hydrated.", None, 1.0, 1.0, 0.9, 0, None),                                         # 9 -> waiter leaves
     ("H", "Daniel, why aren't you ordering food?", None, 1.0, 1.0, 0.15, 0, None),                        # 10
     ("G", "I ate before coming.", None, 1.0, 1.0, 0.15, 0, None),                                         # 11
     ("H", "You told me you were starving!", None, 1.05, 1.15, 0.15, 0, None),                             # 12
     ("G", "My hunger has changed.", None, 0.95, 1.0, 1.8, 0, None),                                       # 13 -> food arrives
     ("H", "Do you want to try some?", None, 1.0, 1.0, 0.15, 0, None),                                     # 14
     ("G", "No, no. I'm fine.", None, 1.0, 1.0, 2.2, 0, None),                                             # 15 -> sneaky bite
     ("H", "Daniel!", None, 1.0, 1.35, 0.15, 0, None),                                                     # 16
     ("G", "What? I'm checking if it's safe.", None, 1.05, 1.05, 1.6, 0, None),                            # 17 -> bill arrives
     ("G", "Excuse me, can we get separate bills?", None, 1.0, 1.0, 0.15, 0, None),                        # 18
     ("H", "Separate bills?!", None, 1.05, 1.35, 0.15, 0, None),                                           # 19
     ("G", "Yes. Financial independence is important.", None, 1.0, 1.0, 0.15, 0, None),                    # 20
     ("H", "But you invited me!", None, 1.05, 1.2, 0.15, 0, None),                                         # 21
     ("G", "Exactly. I'm encouraging independence.", None, 1.0, 1.0, 0.9, 0, None),                        # 22 -> stare
     ("H", "You know what? Let's go somewhere else.", None, 0.98, 1.0, 0.15, 0, None),                     # 23
     ("G", "Great idea!", None, 1.1, 1.15, 1.1, 0, None),                                                  # 24 -> stand, walk
     ("H", "Wait. What's this?", None, 1.0, 1.0, 0.6, 0, None),                                            # 25
     ("H", "Dinner for two. Paid in full.", "\"Dinner for two. Paid in full.\"", 0.9, 1.0, 1.4, 0, None),  # 26 -> freeze
     ("H", "You already paid?!", "YOU ALREADY PAID?!", 1.05, 1.45, 0.15, 0, None),                         # 27
     ("G", "I was... testing your financial independence.", "I was… testing your financial independence.", 1.0, 1.0, 0.15, 0, None),  # 28
     ("H", "Daniel!", "DANIEL!", 1.0, 1.45, 0.4, 0, None),                                                 # 29 -> drag
     ("G", "Wait! Can we at least get dessert somewhere cheaper?!", None, 1.1, 1.25, 0.0, 0, None)]        # 30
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
