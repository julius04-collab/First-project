import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe? What are you doing?", None, 1.0, 1.0, 0.2, 1.4, None),                                    # 0 walks in
     ("G", "Surprise! I'm making you dinner tonight.", None, 1.05, 1.1, 0.2, 0, None),                       # 1
     ("H", "Really? You can cook?", None, 1.0, 1.05, 0.2, 0, None),                                          # 2
     ("G", "Of course! How hard can it be?", None, 1.05, 1.1, 0.5, 0, None),                                 # 3 -> suspicious look
     ("H", "Why is there smoke coming from the pan?", None, 1.0, 1.05, 0.2, 0, None),                        # 4
     ("G", "That's just the flavour developing.", None, 1.0, 1.05, 2.3, 0, None),                            # 5 -> slow-mo flip
     ("H", "Daniel! Your food!", None, 1.1, 1.2, 0.2, 0, None),                                              # 6
     ("G", "Five-second rule!", None, 1.1, 1.15, 0.9, 0, None),                                              # 7 -> picks it up
     ("H", "Please tell me you're not serving that!", "PLEASE TELL ME YOU'RE NOT SERVING THAT!", 1.1, 1.25, 0.2, 0, None),  # 8
     ("G", "Babe, trust the process.", None, 1.0, 1.0, 1.0, 0, None),                                        # 9 -> alarm
     ("H", "What is burning?!", "WHAT IS BURNING?!", 1.1, 1.3, 0.2, 0, None),                                 # 10
     ("G", "Nothing! Just a little extra seasoning!", None, 1.1, 1.1, 0.5, 0, None),                         # 11 -> towel
     ("H", "Move! Let me see what you've done!", None, 1.1, 1.2, 0.7, 0, None),                              # 12 -> looks in pan
     ("H", "Daniel... this chicken is completely black!", None, 1.0, 1.15, 0.2, 0, None),                    # 13
     ("G", "It's grilled.", None, 1.0, 1.0, 0.25, 0, None),                                                  # 14
     ("H", "It's charcoal!", "IT'S CHARCOAL!", 1.05, 1.3, 0.2, 0, None),                                      # 15
     ("G", "Some people pay extra for that smoky flavour.", None, 1.05, 1.05, 0.8, 0, None),                 # 16 -> slow turn
     ("H", "You're cleaning this entire kitchen.", None, 0.85, 1.0, 1.3, 0, None),                           # 17 -> dinner table
     ("H", "Where did you get this?", None, 1.0, 1.05, 0.2, 0, None),                                        # 18
     ("G", "I ordered it.", None, 1.0, 1.05, 0.25, 0, None),                                                 # 19
     ("H", "You ordered food?!", "YOU ORDERED FOOD?!", 1.1, 1.3, 0.2, 0, None),                               # 20
     ("G", "Of course. I never said I was cooking everything.", None, 1.05, 1.05, 0.2, 0, None),             # 21
     ("H", "So what exactly were you doing in the kitchen?", None, 1.0, 1.05, 0.2, 0, None),                 # 22
     ("G", "Creating the atmosphere.", None, 0.95, 1.05, 1.0, 0, None),                                      # 23 -> alarm again
     ("H", "Daniel!", "DANIEL!", 1.0, 1.35, 0.0, 0, None)]                                                    # 24
t = 0.0; buf = np.zeros(SR * 140, np.float32); segs = []
for i, (who, line, cap, sp, gain, pause, pre, fx) in enumerate(L):
    t += pre
    sp = min(1.35, sp * 1.12)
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
total = t + 1.6
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
