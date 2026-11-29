import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Babe! Are you ready?", None, 1.0, 1.15, 0.3, 1.5, None),                                       # 0
     ("H", "Almost done!", None, 1.0, 0.9, 0.2, 0, "muffled"),                                             # 1 off-screen
     ("G", "You've been saying that for thirty minutes!", "You've been saying that for 30 minutes!", 1.05, 1.2, 0.2, 0, None),  # 2
     ("H", "Relax! I'm just finishing up!", None, 1.0, 0.9, 1.6, 0, "muffled"),                            # 3 -> he sits, she walks out
     ("G", "Finally! Let's go!", None, 1.05, 1.15, 0.2, 0, None),                                          # 4
     ("H", "Wait! I haven't done my hair.", None, 1.0, 1.0, 0.2, 0, None),                                 # 5
     ("G", "Your hair?!", "YOUR HAIR?!", 1.0, 1.45, 0.2, 0, None),                                         # 6
     ("H", "Just five minutes.", None, 0.95, 1.0, 2.6, 0, None),                                           # 7 -> 20 MIN LATER
     ("H", "Okay, I'm ready!", None, 1.0, 1.05, 0.15, 0, None),                                            # 8
     ("G", "Thank goodness!", None, 1.0, 1.1, 0.2, 0, None),                                               # 9
     ("H", "Wait... I need to change my shoes.", "Wait… I need to change my shoes.", 1.0, 1.0, 0.2, 0, None),  # 10
     ("G", "Why?!", "WHY?!", 1.0, 1.45, 0.2, 0, None),                                                     # 11
     ("H", "These shoes don't match the outfit.", None, 1.0, 1.0, 2.8, 0, None),                           # 12 -> ceiling look, 15 MIN LATER
     ("H", "Okay, baby. Let's go!", None, 1.0, 1.05, 0.15, 0, None),                                       # 13
     ("G", "Are you sure?", "Are you SURE?", 0.95, 1.1, 0.15, 0, None),                                    # 14
     ("H", "Yes!", None, 1.0, 1.1, 1.0, 0, None),                                                          # 15 -> he opens door
     ("H", "Wait! My perfume!", None, 1.1, 1.2, 1.0, 0, None),                                             # 16 -> runs back
     ("G", "I'm going to grow old standing here.", None, 0.92, 1.0, 3.2, 0, None),                         # 17 -> card, beard gag
     ("H", "Done! Let's go!", None, 1.05, 1.1, 0.9, 0, None),                                              # 18 -> he stops
     ("H", "What now?", None, 1.0, 1.05, 0.2, 0, None),                                                    # 19
     ("G", "Babe... I need to use the bathroom.", "Babe… I need to use the bathroom.", 0.95, 1.0, 0.4, 0, None),  # 20
     ("H", "You need what?!", "YOU NEED WHAT?!", 1.0, 1.55, 0.2, 0, None),                                 # 21
     ("G", "Nature doesn't check the clock!", None, 1.05, 1.1, 0.6, 0, None),                              # 22 -> pillow
     ("G", "Wait! I'm coming! I'm coming!", "WAIT! I'M COMING! I'M COMING!", 1.15, 1.4, 0.0, 0, None)]     # 23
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
