import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, let's play a little game.", None, 1.0, 1.0, 0.15, 1.6, None),                                  # 0
     ("G", "What game?", None, 1.0, 1.0, 0.15, 0, None),                                                         # 1
     ("H", "A memory test. Let's see how well you remember things about us.", None, 1.0, 1.0, 0.15, 0, None),     # 2
     ("G", "Easy! My memory is excellent.", None, 1.05, 1.05, 0.2, 0, None),                                     # 3
     ("H", "Good. What was I wearing on our first date?", None, 1.0, 1.0, 1.0, 0, None),                         # 4 -> freeze
     ("G", "Clothes?", None, 0.92, 1.0, 0.2, 0, None),                                                           # 5
     ("H", "Daniel!", "DANIEL!", 1.0, 1.45, 0.25, 0, None),                                                      # 6
     ("H", "What did I order on our third date?", None, 1.05, 1.0, 0.3, 0, None),                                # 7
     ("G", "Food.", None, 0.92, 1.0, 0.2, 0, None),                                                              # 8
     ("H", "What colour was my dress on my birthday, two years ago?", None, 1.05, 1.05, 0.4, 0, None),           # 9
     ("G", "Beautiful?", None, 0.95, 1.0, 0.15, 0, None),                                                        # 10
     ("H", "That's not a colour!", None, 1.05, 1.3, 0.15, 0, None),                                              # 11
     ("G", "It looked beautiful in every colour.", None, 1.0, 1.0, 0.2, 0, None),                                # 12
     ("H", "What was the name of the restaurant where we had our first argument?", None, 1.05, 1.05, 0.2, 0, None),  # 13
     ("G", "Wait... we had an argument at a restaurant?", "Wait… we had an argument at a restaurant?", 1.0, 1.0, 0.15, 0, None),  # 14
     ("H", "Yes!", "YES!", 1.0, 1.45, 0.15, 0, None),                                                            # 15
     ("G", "Oh! That one. I remember the food was terrible.", None, 1.0, 1.0, 0.7, 0, None),                     # 16 -> glare
     ("H", "Okay. One last question. What's the most important date in our relationship?", None, 1.0, 1.0, 1.0, 0, None),  # 17 -> thinks hard
     ("G", "Our anniversary?", None, 0.95, 1.0, 0.15, 0, None),                                                  # 18
     ("H", "Which date?", None, 1.0, 1.1, 0.15, 0, None),                                                        # 19
     ("G", "The day we met?", None, 0.95, 1.0, 0.15, 0, None),                                                   # 20
     ("H", "Which day?!", "WHICH DAY?!", 1.0, 1.45, 0.2, 0, None),                                               # 21
     ("G", "Babe, why are there so many dates? Are we dating, or keeping a historical archive?", None, 1.05, 1.05, 0.3, 0, None),  # 22
     ("H", "Forget it. You clearly remember nothing!", None, 1.0, 1.2, 0.6, 0, None),                            # 23
     ("G", "Wait! I remember something!", None, 1.05, 1.15, 0.15, 0, None),                                      # 24
     ("H", "What?", None, 1.0, 1.0, 0.2, 0, None),                                                               # 25
     ("G", "Your phone password.", None, 0.95, 1.0, 0.2, 0, None),                                               # 26
     ("H", "How do you know my password?", "How do you know my PASSWORD?", 1.0, 1.25, 0.15, 0, None),            # 27
     ("G", "You've changed it six times. I remember every single one.", None, 1.0, 1.0, 0.2, 0, None),           # 28
     ("H", "So you remember my password, but not our anniversary?", None, 1.05, 1.25, 0.15, 0, None),            # 29
     ("G", "Some information is just... more frequently updated.", "Some information is just… more frequently updated.", 0.98, 1.0, 0.7, 0, None),  # 30 -> pillow
     ("G", "Wait! I also remember where you keep the chocolates!", "WAIT! I ALSO REMEMBER WHERE YOU KEEP THE CHOCOLATES!", 1.12, 1.4, 0.0, 0, None)]  # 31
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
total = t + 1.4
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
