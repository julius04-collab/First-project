import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, guess what? We have a new guy on my team.", None, 1.05, 1.05, 0.2, 2.0, None),          # 0 walks in, drops bag
     ("G", "Oh nice. What's his name?", None, 1.0, 1.0, 0.2, 0, None),                                         # 1 (chewing)
     ("H", "Ryan. He's really helpful.", None, 1.0, 1.0, 0.9, 0, None),                                         # 2 -> stops chewing
     ("G", "Helpful?", None, 0.85, 1.0, 0.3, 0, None),                                                          # 3
     ("H", "Very helpful.", None, 1.0, 1.0, 0.5, 0, None),                                                      # 4
     ("G", "How tall is he?", None, 1.15, 1.0, 0.15, 0, None),                                                  # 5
     ("H", "I don't know. Normal height?", None, 1.05, 1.0, 0.15, 0, None),                                     # 6
     ("G", "Does he go to the gym?", None, 1.15, 1.0, 0.15, 0, None),                                           # 7
     ("H", "Daniel, I didn't ask him that.", None, 1.05, 1.0, 0.15, 0, None),                                   # 8
     ("G", "Does he have a beard?", None, 1.15, 1.05, 0.2, 0, None),                                            # 9
     ("H", "Why are you building a character?", None, 1.05, 1.05, 0.2, 0, None),                              # 10
     ("G", "I'm just interested in your workplace.", None, 1.0, 1.0, 0.6, 0, None),                           # 11
     ("H", "That's my line.", None, 0.9, 1.0, 0.4, 0, None),                                                    # 12
     ("G", "Where does he sit?", None, 1.05, 1.0, 0.15, 0, None),                                               # 13
     ("H", "Across the office.", None, 1.0, 1.0, 0.2, 0, None),                                                 # 14
     ("G", "Across. Good. Very good.", None, 1.0, 1.0, 0.3, 0, None),                                           # 15
     ("H", "But he brings me coffee every morning.", None, 1.0, 1.0, 0.3, 0, None),                           # 16
     ("G", "Every morning?!", "EVERY MORNING?!", 1.0, 1.35, 0.3, 0, None),                                      # 17
     ("H", "It's one coffee, babe.", None, 1.0, 1.0, 0.2, 0, None),                                             # 18
     ("G", "That's how it starts! First coffee, then croissants!", None, 1.1, 1.2, 0.5, 0, None),            # 19
     ("G", "Fine. Tomorrow, tell Ryan I said hi.", None, 1.0, 1.0, 0.2, 0, None),                              # 20
     ("H", "Okay...", None, 0.9, 1.0, 0.3, 0, None),                                                            # 21
     ("G", "Actually, give me his number. I'll send him a welcome message.", None, 1.05, 1.0, 0.6, 0, None),  # 22
     ("H", "Babe... Ryan is sixty-two. He has nine grandchildren.", None, 0.95, 1.0, 1.2, 0, "sweet"),         # 23 -> reveal
     ("G", "Tell Ryan I said hi to the grandkids.", None, 0.95, 1.0, 0.7, 0, None),                           # 24
     ("H", "Networking, babe.", None, 0.85, 1.0, 0.0, 0, "sweet")]                                              # 25 to camera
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
