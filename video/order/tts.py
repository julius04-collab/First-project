import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, please get me a chicken burger, fries and a strawberry milkshake.", None, 1.0, 1.0, 0.15, 1.2, None),  # 0
     ("G", "Got it! Chicken burger, fries, strawberry milkshake.", None, 1.05, 1.05, 0.15, 0, None),        # 1
     ("H", "Please don't forget anything.", None, 0.98, 1.0, 0.15, 0, None),                                # 2
     ("G", "Woman, I have an excellent memory!", None, 1.05, 1.1, 2.6, 0, None),                            # 3 -> walks out, returns
     ("G", "Your delivery has arrived!", None, 1.05, 1.15, 0.5, 0, None),                                   # 4 -> hands bag
     ("H", "Okay! Where's my burger?", None, 1.05, 1.05, 0.15, 0, None),                                    # 5
     ("G", "I got you pizza!", None, 1.05, 1.1, 0.2, 0, None),                                              # 6
     ("H", "I asked for a burger.", None, 0.95, 1.0, 0.15, 0, None),                                        # 7
     ("G", "Pizza is basically a flat burger.", None, 1.0, 1.0, 0.2, 0, None),                              # 8
     ("H", "Where are my fries?", None, 1.0, 1.05, 0.15, 0, None),                                          # 9
     ("G", "I got onion rings.", None, 1.0, 1.0, 0.2, 0, None),                                             # 10
     ("H", "And my strawberry milkshake?!", "AND MY STRAWBERRY MILKSHAKE?!", 1.05, 1.4, 0.15, 0, None),     # 11
     ("G", "I got chocolate.", None, 0.95, 0.95, 1.2, 0, None),                                             # 12 -> she puts it all down
     ("H", "Daniel, did you forget my entire order?", None, 0.95, 1.0, 0.15, 0, None),                      # 13
     ("G", "Not entirely! I remembered you wanted food.", None, 1.05, 1.05, 0.15, 0, None),                 # 14
     ("H", "That's not an order! That's a basic human need!", None, 1.05, 1.2, 0.15, 0, None),              # 15
     ("G", "Babe, I improvised.", None, 1.0, 1.0, 0.15, 0, None),                                           # 16
     ("H", "I didn't ask you to improvise!", None, 1.05, 1.2, 0.15, 0, None),                               # 17
     ("G", "You should appreciate the effort.", None, 1.0, 1.0, 0.15, 0, None),                             # 18
     ("H", "The effort to buy everything except what I wanted?!", None, 1.05, 1.2, 0.8, 0, None),           # 19 -> he looks at food
     ("G", "At least we have options.", None, 0.95, 1.0, 0.9, 0, None),                                     # 20 -> she folds arms
     ("H", "Fine. Since you remembered everything so well, what did I ask you to buy?", None, 1.0, 1.0, 1.0, 0, None),  # 21 -> he thinks
     ("G", "Chicken burger, fries and... strawberry milkshake.", "Chicken burger, fries and… strawberry milkshake.", 0.98, 1.0, 0.2, 0, None),  # 22
     ("H", "So you remembered?!", "SO YOU REMEMBERED?!", 1.05, 1.45, 0.15, 0, None),                       # 23
     ("G", "Of course! I just thought we should try something different.", None, 1.05, 1.05, 0.9, 0, None),  # 24 -> stare
     ("H", "Okay. Tomorrow, I'm ordering your food.", None, 0.95, 1.0, 0.15, 0, None),                      # 25
     ("G", "Great!", None, 1.05, 1.15, 0.2, 0, None),                                                       # 26
     ("H", "I'll get you a salad.", None, 0.9, 1.0, 1.1, 0, None),                                          # 27 -> smile disappears
     ("G", "Wait... let's not make decisions when we're angry.", "Wait… let's not make decisions when we're angry.", 0.98, 1.0, 0.0, 0, None)]  # 28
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
