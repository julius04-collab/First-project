import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, how do I look?", None, 1.0, 1.0, 0.25, 1.5, None),                                       # 0 (he walks in)
     ("G", "You look beautiful, Jessica.", None, 1.0, 1.0, 1.9, 0, None),                                     # 1 -> silence, slow turn
     ("H", "Who's Jessica?", None, 0.85, 1.0, 0.25, 0, None),                                                 # 2
     ("G", "What?", None, 1.0, 1.0, 0.2, 0, None),                                                            # 3
     ("H", "You just called me Jessica.", None, 0.95, 1.0, 0.2, 0, None),                                     # 4
     ("G", "No, I said you look fantastic!", None, 1.1, 1.1, 0.2, 0, None),                                   # 5
     ("H", "I know what I heard!", "I KNOW WHAT I HEARD!", 1.05, 1.3, 0.4, 0, None),                           # 6
     ("H", "Who is Jessica?", None, 1.0, 1.05, 0.2, 0, None),                                                 # 7
     ("G", "Nobody!", None, 1.1, 1.1, 0.2, 0, None),                                                          # 8
     ("H", "Then why do you know her name?", None, 1.0, 1.05, 0.2, 0, None),                                  # 9
     ("G", "It's a common name!", None, 1.1, 1.1, 0.2, 0, None),                                              # 10
     ("H", "So you randomly called me by a common name?", None, 1.0, 1.05, 0.2, 0, None),                     # 11
     ("G", "Maybe my brain malfunctioned.", None, 1.0, 1.0, 0.2, 0, None),                                    # 12
     ("H", "Your brain remembered another woman's name, but forgot mine?", None, 1.0, 1.1, 0.4, 0, None),    # 13
     ("G", "Babe, listen. I haven't thought about Jessica in years!", None, 1.05, 1.05, 0.7, 0, None),        # 14 -> eyes widen
     ("H", "Years?!", "YEARS?!", 0.95, 1.35, 0.3, 0, None),                                                    # 15
     ("G", "I mean... I haven't thought about that name in years!", None, 1.1, 1.1, 0.2, 0, None),            # 16
     ("H", "So there is a Jessica!", "So there IS a Jessica!", 1.05, 1.25, 0.4, 0, None),                      # 17
     ("G", "I just made things worse, didn't I?", None, 0.95, 1.0, 0.2, 0, None),                             # 18
     ("H", "Much worse!", "MUCH WORSE!", 1.0, 1.3, 0.5, 0, None),                                              # 19
     ("G", "Okay! Let me prove I only have eyes for you.", None, 1.1, 1.1, 0.2, 0, None),                     # 20
     ("H", "Go ahead.", None, 0.9, 1.0, 0.3, 0, None),                                                        # 21
     ("G", "You're beautiful, intelligent, funny, and... um...", None, 1.0, 1.05, 0.5, 0, None),              # 22
     ("H", "And?", None, 0.9, 1.0, 0.6, 0, None),                                                             # 23
     ("G", "I can't believe I'm sleeping on the couch tonight.", None, 0.95, 1.0, 1.4, 0, None),              # 24 -> pause, pillow
     ("G", "See? I even predicted the future!", None, 1.05, 1.1, 0.0, 0, None)]                               # 25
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
total = t + 1.8
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
