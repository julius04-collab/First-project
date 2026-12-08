import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella", "W": "bm_george"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "What would you like to order, babe?", None, 1.0, 1.05, 0.2, 1.4, None),                       # 0
     ("G", "Nothing. I'm not hungry.", None, 1.0, 1.0, 0.2, 0, None),                                       # 1
     ("H", "Are you sure?", None, 1.0, 1.05, 0.2, 0, None),                                                 # 2
     ("G", "Absolutely. I ate before we left.", None, 1.0, 1.05, 0.2, 0, None),                             # 3
     ("H", "Okay. I'll just get a burger and fries.", None, 1.0, 1.0, 0.2, 0, None),                       # 4
     ("G", "Sounds good.", None, 1.0, 1.0, 2.2, 0, None),                                                   # 5 -> food arrives, she bites, his eyes
     ("G", "Is it good?", None, 0.95, 1.0, 0.2, 0, None),                                                   # 6
     ("H", "Very good.", None, 0.95, 1.0, 0.2, 0, None),                                                    # 7
     ("G", "Let me just taste it.", None, 1.0, 1.0, 1.1, 0, None),                                          # 8 -> huge bite
     ("H", "I thought you weren't hungry?", None, 1.05, 1.3, 0.2, 0, None),                                 # 9
     ("G", "I'm not. I'm just checking the quality.", None, 1.0, 1.0, 0.2, 0, None),                       # 10
     ("H", "You checked half my burger!", None, 1.05, 1.35, 0.3, 0, None),                                  # 11
     ("H", "Daniel, order your own food!", None, 1.05, 1.3, 0.2, 0, None),                                  # 12
     ("G", "I don't need a whole meal. Just a few fries.", None, 1.0, 1.0, 0.8, 0, None),                  # 13 -> grabs fries
     ("H", "Those are MY fries!", "Those are MY fries!", 1.05, 1.4, 0.2, 0, None),                          # 14
     ("G", "Relationships are about sharing.", None, 1.0, 1.05, 0.2, 0, None),                              # 15
     ("H", "Then share your money and buy me another one!", None, 1.05, 1.3, 1.1, 0, None),                # 16 -> puts fries back
     ("W", "Would you like anything else?", None, 1.0, 1.05, 0.2, 0, None),                                 # 17
     ("G", "Actually, can I get two burgers, large fries and a milkshake?", "Actually, can I get 2 burgers, large fries and a milkshake?", 1.0, 1.0, 1.4, 0, None),  # 18 -> dramatic pause
     ("H", "I thought you weren't hungry!", None, 1.05, 1.4, 0.2, 0, None),                                 # 19
     ("G", "I'm ordering for later.", None, 1.0, 1.0, 0.7, 0, None),                                        # 20 -> waiter leaves
     ("H", "Later? We're eating now!", None, 1.05, 1.3, 0.2, 0, None),                                      # 21
     ("G", "Exactly. I don't want to be hungry later.", None, 1.0, 1.0, 1.4, 0, None),                     # 22 -> she moves seats
     ("G", "Babe, where are you going?", None, 1.05, 1.1, 0.2, 0, None),                                    # 23
     ("H", "Somewhere my food can feel safe.", None, 0.95, 1.05, 0.0, 0, None)]                             # 24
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
