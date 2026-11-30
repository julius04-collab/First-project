import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Babe, are you okay?", None, 1.0, 1.0, 0.15, 1.8, None),                                    # 0
     ("H", "I'm fine.", None, 0.9, 0.95, 0.15, 0, None),                                               # 1
     ("G", "Are you sure?", None, 1.0, 1.0, 0.15, 0, None),                                            # 2
     ("H", "I said I'm fine.", None, 0.9, 1.0, 1.2, 0, None),                                          # 3 -> pillow squeeze
     ("G", "Okay... just checking.", "Okay… just checking.", 1.0, 0.95, 1.0, 0, None),                 # 4 -> sits
     ("G", "Did I do something?", None, 1.05, 1.0, 0.15, 0, None),                                     # 5
     ("H", "No.", None, 0.9, 1.0, 0.15, 0, None),                                                      # 6
     ("G", "Did I say something?", None, 1.05, 1.0, 0.15, 0, None),                                    # 7
     ("H", "No.", None, 0.9, 1.0, 0.15, 0, None),                                                      # 8
     ("G", "Are you angry?", None, 1.0, 1.0, 0.15, 0, None),                                           # 9
     ("H", "Daniel, I'm not angry!", "Daniel, I'm NOT angry!", 1.05, 1.4, 2.6, 0, None),               # 10 -> stands, fixes frame
     ("G", "Right. Very peaceful behaviour.", None, 1.0, 0.95, 0.15, 0, None),                         # 11
     ("H", "What did you say?", None, 0.95, 1.1, 0.15, 0, None),                                       # 12
     ("G", "I said you look beautiful!", None, 1.1, 1.1, 0.15, 0, None),                               # 13
     ("H", "Don't try to change the subject!", None, 1.05, 1.2, 1.1, 0, None),                         # 14 -> sits back
     ("G", "Okay, let's talk. What's wrong?", None, 1.05, 1.0, 0.15, 0, None),                         # 15
     ("H", "Nothing!", None, 1.0, 1.2, 0.15, 0, None),                                                 # 16
     ("G", "Fine. I'll give you some space.", None, 1.0, 1.0, 1.2, 0, None),                           # 17 -> walks away
     ("H", "So you're just going to leave me here?!", None, 1.05, 1.3, 0.4, 0, None),                  # 18 -> stops
     ("G", "I thought you wanted space!", None, 1.05, 1.1, 0.15, 0, None),                             # 19
     ("H", "I don't need you telling me what I want!", None, 1.05, 1.2, 0.15, 0, None),                # 20
     ("G", "I'm confused. Should I stay or go?", None, 1.0, 1.0, 0.15, 0, None),                       # 21
     ("H", "Do whatever you want!", None, 1.0, 1.2, 2.0, 0, None),                                     # 22 -> slowly sits, deep breath
     ("G", "Babe, I think we need a better way to communicate.", None, 1.0, 1.0, 0.15, 0, None),       # 23
     ("H", "Oh, so now I'm the problem?", None, 1.0, 1.1, 0.15, 0, None),                              # 24
     ("G", "No! I'm just saying maybe you could tell me when something is bothering you.", None, 1.1, 1.0, 0.9, 0, None),  # 25 -> she pauses
     ("H", "Fine. I'm angry because you ate my last chocolate bar!", None, 1.05, 1.15, 0.5, 0, None),  # 26
     ("G", "That's it?!", "THAT'S IT?!", 1.0, 1.45, 0.15, 0, None),                                    # 27
     ("H", "Yes!", "YES!", 1.0, 1.4, 0.15, 0, None),                                                   # 28
     ("G", "Babe, you could've just said that!", None, 1.05, 1.1, 0.3, 0, None),                       # 29
     ("H", "And you could've bought another one!", "AND YOU COULD'VE BOUGHT ANOTHER ONE!", 1.05, 1.4, 0.8, 0, None),  # 30 -> he gets up
     ("G", "I'm going to the store.", None, 1.0, 1.0, 0.15, 0, None),                                  # 31
     ("H", "Get two!", None, 1.05, 1.2, 0.6, 0, None),                                                 # 32
     ("G", "See? Communication works!", None, 1.05, 1.1, 0.0, 0, None)]                                # 33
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
