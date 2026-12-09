import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, can I ask you something?", None, 0.95, 1.05, 0.2, 1.3, None),                           # 0
     ("G", "Sure.", None, 1.0, 1.0, 0.2, 0, None),                                                         # 1
     ("H", "What would you do if I disappeared?", None, 0.95, 1.05, 0.2, 0, None),                         # 2
     ("G", "Disappeared where?", None, 1.0, 1.0, 0.2, 0, None),                                            # 3
     ("H", "Just disappeared! You couldn't find me anywhere!", None, 1.05, 1.1, 0.2, 0, None),             # 4
     ("G", "I'd call you.", None, 1.0, 1.0, 0.2, 0, None),                                                 # 5
     ("H", "What if my phone was switched off?", None, 1.0, 1.05, 0.2, 0, None),                           # 6
     ("G", "I'd call again.", None, 1.0, 1.0, 1.0, 0, None),                                               # 7 -> she stares
     ("H", "Daniel! Wouldn't you look for me?", None, 1.05, 1.2, 0.2, 0, None),                            # 8
     ("G", "Of course! I'd check the house, call your friends, contact the police...", None, 1.1, 1.05, 0.2, 0, None),   # 9
     ("H", "Aww! You really love me.", None, 0.95, 1.05, 0.2, 0, None),                                    # 10
     ("G", "Obviously. But I'd also check your location history.", None, 1.0, 1.0, 0.2, 0, None),          # 11
     ("H", "Why?", None, 1.0, 1.05, 0.2, 0, None),                                                         # 12
     ("G", "Because you never go anywhere without telling me where you're going.", None, 1.1, 1.0, 0.3, 0, None),        # 13
     ("H", "What if you searched everywhere and still couldn't find me?", None, 1.0, 1.0, 0.2, 0, None),   # 14
     ("G", "I'd probably panic.", None, 1.0, 1.0, 0.2, 0, None),                                           # 15
     ("H", "And?", None, 1.0, 1.05, 0.2, 0, None),                                                         # 16
     ("G", "I'd miss you terribly.", None, 0.95, 1.0, 0.8, 0, None),                                       # 17 -> warm smile
     ("H", "How terribly?", None, 0.92, 1.0, 0.3, 0, None),                                                # 18
     ("G", "Very terribly.", None, 0.95, 1.0, 0.9, 0, None),                                               # 19 -> pause before cooking
     ("G", "Especially when it's time to cook.", None, 1.0, 1.0, 0.9, 0, None),                            # 20 -> smile disappears
     ("H", "Excuse me?!", None, 1.0, 1.35, 0.2, 0, None),                                                  # 21
     ("G", "I'm just saying, you make really good food.", None, 1.05, 1.0, 0.2, 0, None),                 # 22
     ("H", "So you'd miss my cooking more than me?!", None, 1.05, 1.3, 0.2, 0, None),                      # 23
     ("G", "No! I'd miss both equally.", None, 1.0, 1.05, 0.9, 0, None),                                   # 24 -> dramatic zoom
     ("H", "Equally?!", "EQUALLY?!", 0.95, 1.45, 0.3, 0, None),                                            # 25
     ("G", "Actually, I'd miss you slightly more.", None, 1.0, 1.0, 0.7, 0, None),                         # 26 -> folds arms
     ("H", "Slightly?!", None, 0.95, 1.4, 0.3, 0, None),                                                   # 27
     ("G", "Okay, this question has too many traps.", None, 1.05, 1.05, 0.8, 0, None),                    # 28 -> pillow
     ("G", "And now I'm the one disappearing!", None, 1.1, 1.2, 0.0, 0, None)]                             # 29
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
total = t + 2.0
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
