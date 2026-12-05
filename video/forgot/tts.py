import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "You can't just do whatever you want and expect me to be okay with it!", None, 1.1, 1.3, 0.15, 0.6, None),  # 0
     ("G", "Well, you do whatever you want too!", None, 1.1, 1.3, 0.15, 0, None),                          # 1
     ("H", "That's not even the point!", None, 1.1, 1.35, 0.15, 0, None),                                   # 2
     ("G", "Exactly! That's what I'm saying!", None, 1.1, 1.35, 1.9, 0, None),                              # 3 -> turn away
     ("G", "And another thing!", None, 1.05, 1.35, 0.2, 0, None),                                           # 4
     ("H", "What?", None, 1.0, 1.1, 0.2, 0, None),                                                          # 5
     ("G", "You know exactly what you did!", None, 1.05, 1.3, 0.2, 0, None),                                # 6
     ("H", "Then tell me what I did.", None, 0.95, 1.0, 1.4, 0, None),                                      # 7 -> blank pause
     ("G", "Don't change the subject!", None, 1.05, 1.3, 0.2, 0, None),                                     # 8
     ("H", "I'm asking you to explain the subject!", None, 1.05, 1.3, 0.5, 0, None),                        # 9 -> pacing
     ("G", "You came in here, then you said something, and I said something...", "You came in here, then you said something, and I said something…", 0.95, 1.0, 0.2, 0, None),  # 10
     ("H", "Yes?", None, 0.95, 1.0, 0.2, 0, None),                                                          # 11
     ("G", "Then you started doing that thing you always do!", None, 1.05, 1.2, 0.2, 0, None),             # 12
     ("H", "What thing?", None, 1.0, 1.0, 0.2, 0, None),                                                    # 13
     ("G", "That thing! You know!", None, 1.05, 1.2, 0.7, 0, None),                                         # 14 -> she folds arms
     ("H", "Daniel, have you forgotten what we're arguing about?", None, 0.95, 1.0, 1.9, 0, None),          # 15 -> long pause
     ("G", "No!", "NO!", 1.0, 1.3, 0.3, 0, None),                                                           # 16
     ("H", "Then what is it?", None, 0.95, 1.0, 0.3, 0, None),                                              # 17
     ("G", "I... I just need a minute.", "I… I just need a minute.", 0.9, 1.0, 0.6, 0, None),               # 18
     ("H", "Fine. I'm getting something to eat.", None, 0.95, 1.0, 0.2, 0, None),                          # 19 -> walks out
     ("G", "Don't think food is going to distract me!", None, 1.05, 1.3, 1.9, 0, None),                    # 20 -> she returns with pizza
     ("G", "Is that the last slice?", None, 0.95, 1.0, 0.25, 0, None),                                      # 21
     ("H", "Yes.", None, 0.9, 1.0, 0.7, 0, None),                                                           # 22 -> realisation
     ("G", "WAIT! That's what started this argument!", "WAIT! THAT'S WHAT STARTED THIS ARGUMENT!", 1.1, 1.45, 0.2, 0, None),  # 23
     ("H", "Exactly!", None, 1.0, 1.05, 0.7, 0, None),                                                      # 24 -> bite
     ("G", "I KNEW I was right!", "I KNEW I WAS RIGHT!", 1.1, 1.5, 0.0, 0, None)]                           # 25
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
