import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, take a picture of me.", None, 1.0, 1.0, 0.2, 0.9, None),                                   # 0
     ("G", "Sure.", None, 1.0, 1.0, 0.8, 0, None),                                                             # 1 -> click
     ("H", "Let me see.", None, 1.0, 1.0, 0.6, 0, None),                                                       # 2 -> checks
     ("H", "No, my eyes are closed. Take another.", None, 1.0, 1.0, 0.2, 0, None),                             # 3
     ("G", "Okay.", None, 1.0, 1.0, 0.7, 0, None),                                                             # 4 -> click
     ("H", "My smile looks weird. Again!", None, 1.05, 1.05, 0.2, 0, None),                                    # 5
     ("G", "We've got this.", None, 1.0, 1.0, 0.8, 0, None),                                                   # 6 -> montage of poses
     ("H", "Now take one from down here.", None, 1.0, 1.0, 0.7, 0, None),                                      # 7 -> crouch
     ("H", "No, too low. Stand up!", None, 1.05, 1.1, 0.5, 0, None),                                           # 8 -> stands
     ("H", "Turn slightly to the left.", None, 1.0, 1.0, 0.6, 0, None),                                        # 9 -> turns
     ("H", "Your left!", "YOUR LEFT!", 1.05, 1.25, 0.2, 0, None),                                               # 10
     ("G", "I only have one left!", None, 1.05, 1.1, 0.4, 0, None),                                            # 11
     ("H", "One more!", None, 1.05, 1.1, 1.3, 0, None),                                                        # 12 -> rapid montage to 47
     ("G", "Babe, we've taken forty-seven pictures!", "Babe, we've taken 47 pictures!", 1.05, 1.15, 0.2, 0, None),  # 13
     ("H", "And none of them are perfect!", None, 1.05, 1.1, 0.2, 0, None),                                    # 14
     ("G", "You're taking pictures, not applying for a passport!", None, 1.1, 1.15, 0.2, 0, None),             # 15
     ("H", "Can you just focus?", None, 1.0, 1.05, 0.2, 0, None),                                              # 16
     ("G", "I've been focused since breakfast!", None, 1.05, 1.15, 0.6, 0, None),                              # 17
     ("H", "Okay! This is the one. Take it!", None, 1.1, 1.1, 0.6, 0, None),                                   # 18 -> click
     ("H", "Perfect! Let me see.", None, 1.05, 1.05, 0.6, 0, None),                                            # 19 -> looks
     ("H", "Wait... where are you?", None, 0.95, 1.0, 0.2, 0, None),                                           # 20
     ("G", "What?", None, 1.0, 1.0, 0.2, 0, None),                                                             # 21
     ("H", "You're not in the picture!", None, 1.05, 1.1, 0.2, 0, None),                                       # 22
     ("G", "I was the photographer!", "I WAS THE PHOTOGRAPHER!", 1.1, 1.3, 0.2, 0, None),                       # 23
     ("H", "Exactly. Now come here. We need a couple picture.", None, 1.0, 1.05, 0.9, 0, None),                # 24 -> lowers phone
     ("G", "I'm going to need a vacation after this.", None, 0.85, 1.0, 0.0, 0, None)]                         # 25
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
