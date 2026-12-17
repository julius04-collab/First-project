import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, can I ask you something?", None, 1.0, 1.0, 0.15, 0.9, None),                               # 0
     ("G", "Sure.", None, 1.0, 1.0, 0.2, 0, None),                                                              # 1
     ("H", "What do you honestly think about my friends?", None, 1.05, 1.0, 0.2, 0, None),                     # 2
     ("G", "All of them?", None, 1.0, 1.0, 0.2, 0, None),                                                       # 3
     ("H", "Yes. Be honest. I won't get upset.", None, 1.0, 1.0, 0.2, 0, "sweet"),                             # 4
     ("G", "Are you sure?", None, 1.0, 1.0, 0.15, 0, None),                                                     # 5
     ("H", "Of course!", None, 1.05, 1.0, 0.6, 0, "sweet"),                                                     # 6 phone down
     ("G", "Okay. Let's start with Jessica.", None, 1.0, 1.0, 0.3, 0, None),                                   # 7
     ("G", "Jessica talks a lot. Sometimes I think she gets paid per word.", None, 1.1, 1.0, 0.2, 0, None),   # 8
     ("H", "Excuse me?", None, 1.0, 1.1, 0.2, 0, None),                                                         # 9
     ("G", "And Emily... I think she has a personal problem with silence.", None, 1.1, 1.0, 0.2, 0, None),    # 10
     ("H", "Daniel!", "DANIEL!", 1.0, 1.3, 0.15, 0, None),                                                      # 11
     ("G", "You asked!", None, 1.05, 1.05, 0.2, 0, None),                                                       # 12
     ("H", "What about Rachel?", None, 1.0, 1.0, 0.2, 0, None),                                                 # 13
     ("G", "Rachel is actually nice.", None, 1.0, 1.0, 0.6, 0, None),                                           # 14 she smiles
     ("G", "But she eats like she's preparing for winter.", None, 1.05, 1.0, 0.8, 0, None),                  # 15 folds arms
     ("H", "So you don't like any of my friends?", None, 1.05, 1.05, 0.15, 0, None),                           # 16
     ("G", "I didn't say that!", None, 1.1, 1.1, 0.15, 0, None),                                                # 17
     ("H", "You just insulted all three of them!", None, 1.1, 1.2, 0.15, 0, None),                             # 18
     ("G", "I gave constructive feedback.", None, 1.0, 1.0, 0.2, 0, None),                                      # 19
     ("H", "Nobody asked you to construct anything!", None, 1.1, 1.2, 0.15, 0, None),                          # 20
     ("G", "Babe, you said you wanted honesty!", None, 1.1, 1.1, 0.15, 0, None),                               # 21
     ("H", "I wanted your opinion, not a performance review!", "I wanted YOUR opinion, not a performance review!", 1.1, 1.2, 0.6, 0, None),  # 22
     ("H", "Fine. I'll ask your friends what they think about you.", None, 1.0, 1.0, 0.2, 0, None),          # 23
     ("G", "Wait. Why do they need to be involved?", None, 1.1, 1.05, 0.2, 0, None),                          # 24
     ("H", "You wanted honesty, right?", None, 0.95, 1.0, 0.5, 0, "sweet"),                                    # 25 typing
     ("G", "Babe, let's not make this a group project.", None, 1.1, 1.05, 0.2, 0, None),                      # 26
     ("H", "Too late. Jessica is already typing.", None, 0.9, 1.0, 1.0, 0, None),                              # 27 dramatic pause
     ("G", "Jessica?!", "JESSICA?!", 1.0, 1.35, 0.0, 0, None)]                                                  # 28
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
