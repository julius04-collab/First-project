import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe! Guess what? We're wearing matching outfits tomorrow!", None, 1.1, 1.15, 0.15, 1.6, None),  # 0
     ("G", "Oh, that's cute. What colour?", None, 1.0, 1.0, 0.15, 0, None),                                  # 1
     ("H", "Black and white!", None, 1.1, 1.15, 0.15, 0, None),                                              # 2
     ("G", "Easy! I have a black shirt and white trousers.", None, 1.05, 1.05, 0.15, 0, None),               # 3
     ("H", "No, baby. It has to match perfectly.", None, 1.0, 1.0, 0.15, 0, None),                           # 4
     ("G", "What's wrong with my combination?", None, 1.0, 1.0, 0.15, 0, None),                              # 5
     ("H", "Everything.", None, 0.92, 1.0, 0.7, 0, None),                                                    # 6
     ("H", "First, we need matching sneakers.", None, 1.05, 1.05, 0.1, 0, None),                             # 7
     ("G", "Okay.", None, 1.0, 1.0, 0.1, 0, None),                                                           # 8
     ("H", "Then matching watches.", None, 1.05, 1.05, 0.1, 0, None),                                        # 9
     ("G", "Sure.", None, 0.95, 0.95, 0.1, 0, None),                                                         # 10
     ("H", "Matching sunglasses.", None, 1.05, 1.05, 0.1, 0, None),                                          # 11
     ("G", "Babe, we're going to a restaurant, not a fashion show!", None, 1.05, 1.1, 0.15, 0, None),        # 12
     ("H", "And our hairstyles need to complement each other.", None, 1.0, 1.0, 0.6, 0, None),               # 13 -> touches hair
     ("G", "What exactly do you want me to do with my hair?!", None, 1.05, 1.2, 0.15, 0, None),              # 14
     ("H", "Just trust me!", None, 1.1, 1.15, 3.2, 0, None),                                                 # 15 -> montage
     ("H", "Turn around.", None, 1.0, 1.0, 0.7, 0, None),                                                    # 16 -> turns
     ("H", "No, the other way.", None, 1.0, 1.0, 0.7, 0, None),                                              # 17 -> turns again
     ("G", "Are we matching or assembling furniture?!", None, 0.9, 0.95, 0.15, 0, None),                     # 18 deadpan
     ("H", "Stop complaining. We're almost done.", None, 1.0, 1.0, 0.6, 0, None),                            # 19 -> steps back
     ("H", "Perfect!", None, 1.05, 1.15, 0.15, 0, None),                                                     # 20
     ("G", "Finally! Can we go now?", None, 1.05, 1.1, 0.15, 0, None),                                       # 21
     ("H", "Wait. One more thing.", None, 0.95, 1.0, 0.8, 0, None),                                          # 22 -> closes eyes
     ("G", "What now?!", None, 1.0, 1.15, 0.15, 0, None),                                                    # 23
     ("H", "We need matching poses for our pictures.", None, 1.05, 1.05, 0.15, 0, None),                     # 24
     ("G", "Poses?!", "POSES?!", 1.0, 1.4, 0.15, 0, None),                                                   # 25
     ("H", "Yes! Stand beside me and put your arm around my waist.", None, 1.05, 1.05, 1.5, 0, None),        # 26 -> pose + photo
     ("H", "Aww! We look so cute!", None, 1.05, 1.1, 0.15, 0, None),                                         # 27
     ("G", "Great. Can I change now?", None, 1.0, 1.0, 0.15, 0, None),                                       # 28
     ("H", "Why?", None, 1.0, 1.0, 0.15, 0, None),                                                           # 29
     ("G", "Because I need to go buy the matching outfits for tomorrow!", None, 1.05, 1.05, 1.2, 0, None),   # 30 -> hold on her face
     ("H", "Daniel! Today is tomorrow!", "DANIEL! TODAY IS TOMORROW!", 1.05, 1.45, 0.9, 0, None),            # 31 -> looks at clock
     ("G", "...We've been preparing for tomorrow since yesterday?!", "…We've been preparing for tomorrow since yesterday?!", 1.0, 1.15, 0.0, 0, None)]  # 32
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
