import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, something happened at work today.", None, 1.0, 1.0, 0.2, 0.9, None),                         # 0
     ("G", "Hmm.", None, 1.0, 0.9, 0.3, 0, None),                                                               # 1
     ("H", "My colleague blamed me for something I didn't even do!", None, 1.05, 1.1, 0.2, 0, None),          # 2
     ("G", "That's crazy.", None, 1.0, 0.95, 0.3, 0, None),                                                     # 3
     ("H", "And my manager actually believed her!", None, 1.05, 1.1, 0.2, 0, None),                           # 4
     ("G", "Unbelievable.", None, 0.95, 0.95, 0.7, 0, None),                                                    # 5 -> keeps playing
     ("H", "Daniel, are you listening?", None, 1.0, 1.05, 0.2, 0, None),                                       # 6
     ("G", "Of course, babe. Every word.", None, 1.0, 1.0, 0.3, 0, None),                                      # 7
     ("H", "Okay. What did I just say?", None, 0.95, 1.0, 0.5, 0, None),                                       # 8 -> slow zoom
     ("G", "You said... something about your colleague.", None, 0.95, 1.0, 0.2, 0, None),                      # 9
     ("H", "What about her?", None, 0.95, 1.0, 0.4, 0, None),                                                  # 10
     ("G", "She... did something?", None, 0.9, 1.0, 0.7, 0, None),                                             # 11 -> folds arms
     ("H", "Interesting.", None, 0.85, 1.0, 1.0, 0, None),                                                     # 12 -> deep breath
     ("H", "Anyway, I think we should get a divorce.", None, 0.95, 1.0, 0.3, 0, None),                         # 13
     ("G", "Hmm. That's unfortunate.", None, 0.95, 0.95, 1.1, 0, None),                                        # 14 -> stare
     ("H", "A divorce?!", "A DIVORCE?!", 1.0, 1.35, 0.6, 0, None),                                              # 15 -> phone drop
     ("G", "What?!", "WHAT?!", 1.05, 1.35, 0.25, 0, None),                                                      # 16
     ("H", "So now you're listening?!", "So NOW you're listening?!", 1.05, 1.25, 0.2, 0, None),                 # 17
     ("G", "Babe, what happened?!", None, 1.15, 1.2, 1.0, 0, None),                                            # 18 -> pause
     ("H", "Nothing. I was testing you.", None, 0.9, 1.0, 0.2, 0, None),                                        # 19
     ("G", "You can't joke about divorce like that!", None, 1.1, 1.15, 0.2, 0, None),                          # 20
     ("H", "And you can't pretend to listen when I'm talking!", None, 1.05, 1.15, 0.3, 0, None),              # 21
     ("G", "Okay, okay. I'm sorry. Tell me what happened at work.", None, 1.0, 1.0, 0.6, 0, None),             # 22
     ("H", "Actually, I forgot.", None, 0.95, 1.0, 0.2, 0, None),                                               # 23
     ("G", "You forgot?!", "YOU FORGOT?!", 1.05, 1.3, 0.2, 0, None),                                            # 24
     ("H", "I was distracted.", None, 0.95, 1.0, 0.8, 0, None),                                                 # 25 -> looks at camera
     ("G", "I live with a professional.", None, 0.9, 1.0, 0.0, 0, None)]                                        # 26
t = 0.0; buf = np.zeros(SR * 140, np.float32); segs = []
for i, (who, line, cap, sp, gain, pause, pre, fx) in enumerate(L):
    t += pre
    sp = min(1.35, sp * 1.14)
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
