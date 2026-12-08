import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Daniel, who's Jessica?", None, 0.95, 1.05, 0.2, 0.8, None),                                    # 0
     ("G", "Jessica? I don't know any Jessica.", None, 1.0, 1.0, 0.2, 0, None),                             # 1
     ("H", "Really? Because you were telling her she was beautiful.", None, 1.0, 1.1, 0.2, 0, None),        # 2
     ("G", "When?!", "WHEN?!", 1.0, 1.35, 0.2, 0, None),                                                    # 3
     ("H", "Two years ago.", "2 years ago.", 0.95, 1.0, 0.2, 0, None),                                      # 4
     ("G", "Babe, we weren't even dating!", None, 1.05, 1.25, 0.2, 0, None),                                # 5
     ("H", "So you were complimenting girls before you met me?", None, 1.0, 1.05, 0.2, 0, None),            # 6
     ("G", "Obviously! I had a life before you!", None, 1.05, 1.2, 0.3, 0, None),                           # 7
     ("H", "And who's Emily?", None, 0.95, 1.05, 0.2, 0, None),                                             # 8
     ("G", "Another person from my past.", None, 1.0, 1.0, 0.2, 0, None),                                   # 9
     ("H", "You told her you missed her!", None, 1.05, 1.3, 0.2, 0, None),                                  # 10
     ("G", "I was talking about her dog!", None, 1.05, 1.2, 0.2, 0, None),                                  # 11
     ("H", "You don't even like dogs!", None, 1.05, 1.3, 0.2, 0, None),                                     # 12
     ("G", "I was being polite!", None, 1.0, 1.1, 0.6, 0, None),                                            # 13 -> scrolls
     ("H", "Wait! Who is 'My Sunshine'?", "Wait! Who is \"My Sunshine\"?", 1.0, 1.25, 0.2, 0, None),        # 14
     ("G", "I don't remember!", None, 1.05, 1.2, 0.2, 0, None),                                             # 15
     ("H", "You called her sunshine?", None, 0.95, 1.1, 0.2, 0, None),                                      # 16
     ("G", "Maybe she was standing in the sun!", None, 1.05, 1.1, 1.4, 0, None),                            # 17 -> deadly stare
     ("G", "Okay, that sounded better in my head.", None, 0.95, 1.0, 0.8, 0, None),                         # 18
     ("H", "Daniel... what's this message?", "Daniel… what's this message?", 0.9, 1.0, 1.2, 0, None),       # 19 -> dramatic pause
     ("G", "What?", None, 1.0, 1.0, 0.2, 0, None),                                                          # 20
     ("H", "You texted yourself, don't forget to buy Sophia flowers.", "You texted yourself: \"Don't forget to buy Sophia flowers.\"", 1.0, 1.05, 0.5, 0, None),  # 21
     ("G", "Oh! That was a reminder!", None, 1.05, 1.15, 0.2, 0, None),                                     # 22
     ("H", "From six months ago?", "From 6 MONTHS ago?", 0.95, 1.1, 1.3, 0, None),                          # 23 -> silence
     ("G", "I was planning ahead.", None, 0.95, 1.0, 0.2, 0, None),                                         # 24
     ("H", "You still haven't bought them!", None, 1.05, 1.4, 0.9, 0, None),                                # 25 -> looks at camera
     ("G", "I think I need to delete my entire past.", None, 0.92, 1.0, 0.0, 0, None)]                      # 26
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
