import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Aww! Look at this. Jessica's boyfriend surprised her with flowers and a romantic dinner.", None, 1.05, 1.0, 0.2, 0.6, "sweet"),  # 0 dreamy
     ("G", "That's nice.", None, 0.95, 0.95, 0.3, 0, None),                                                        # 1
     ("H", "He even wrote her a love letter!", None, 1.05, 1.05, 0.2, 0, "sweet"),                                  # 2
     ("G", "Wow. Does he have a job?", None, 1.05, 1.0, 0.15, 0, None),                                             # 3
     ("H", "Daniel!", None, 1.0, 1.2, 0.15, 0, None),                                                               # 4
     ("G", "I'm just asking. Romance sounds expensive.", None, 1.1, 1.0, 0.5, 0, None),                             # 5
     ("H", "You know, sometimes I wish you were more romantic.", None, 1.0, 1.0, 0.2, 0, None),                     # 6
     ("G", "Me? I'm extremely romantic.", None, 1.05, 1.05, 0.15, 0, None),                                         # 7
     ("H", "Really? When was the last time you surprised me?", None, 1.05, 1.0, 0.15, 0, None),                     # 8
     ("G", "Yesterday.", None, 1.0, 1.05, 0.15, 0, None),                                                           # 9
     ("H", "What did you do?", None, 1.05, 1.0, 0.3, 0, None),                                                      # 10
     ("G", "I let you have the last chicken nugget.", None, 0.95, 1.05, 1.3, 0, None),                              # 11 proud -> stare
     ("G", "It was a big sacrifice.", None, 0.95, 1.0, 0.6, 0, None),                                               # 12 -> stands up
     ("G", "Fine! Tonight, I'm going to show you romance.", None, 1.05, 1.15, 1.3, 0, None),                        # 13 -> cut: night, flower
     ("H", "Aww! That's actually sweet.", None, 1.0, 1.0, 0.2, 0, "sweet"),                                         # 14
     ("G", "And I also cleaned the kitchen.", None, 1.05, 1.0, 0.15, 0, None),                                      # 15
     ("H", "Really?", None, 1.0, 1.05, 0.15, 0, "sweet"),                                                           # 16
     ("G", "Yes. So technically, you owe me a romantic dinner.", None, 1.05, 1.0, 0.2, 0, None),                    # 17
     ("H", "What?!", "WHAT?!", 0.95, 1.3, 1.0, 0, None),                                                            # 18 pause
     ("G", "What? Romance should be a partnership.", None, 1.05, 1.0, 0.15, 0, None),                               # 19
     ("H", "Jessica's boyfriend takes her out for dinner!", None, 1.1, 1.2, 0.15, 0, None),                         # 20
     ("G", "Then go and date Jessica's boyfriend!", None, 1.1, 1.15, 1.3, 0, None),                                 # 21 awkward silence
     ("G", "But return my flower first. I borrowed it from the neighbour.", None, 1.05, 0.95, 1.0, 0, None),        # 22 slow turn
     ("G", "...I'll be in the kitchen.", "…I'll be in the kitchen.", 1.1, 0.95, 0.6, 0, None)]                      # 23 runs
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
