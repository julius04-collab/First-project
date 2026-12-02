import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Babe! Is that my hoodie?", None, 1.05, 1.1, 0.15, 1.8, None),                                  # 0
     ("H", "Our hoodie.", None, 0.95, 1.0, 0.15, 0, None),                                                # 1
     ("G", "Our hoodie?", None, 1.0, 1.05, 0.15, 0, None),                                                # 2
     ("H", "Yes. What's yours is mine, remember?", None, 1.0, 1.0, 0.15, 0, None),                        # 3
     ("G", "I don't remember signing that agreement.", None, 1.0, 1.0, 0.15, 0, None),                    # 4
     ("H", "Well, it's already in effect.", None, 0.98, 1.0, 0.3, 0, None),                               # 5
     ("G", "Okay, but I need it. It's cold outside.", None, 1.0, 1.0, 0.15, 0, None),                     # 6
     ("H", "Then wear something else.", None, 1.0, 1.0, 0.15, 0, None),                                   # 7
     ("G", "That's my favourite hoodie!", None, 1.05, 1.15, 0.15, 0, None),                               # 8
     ("H", "And it's my favourite hoodie now.", None, 1.0, 1.0, 0.15, 0, None),                           # 9
     ("G", "But I bought it!", None, 1.05, 1.2, 0.15, 0, None),                                           # 10
     ("H", "And I made it look better.", None, 0.98, 1.05, 0.9, 0, None),                                 # 11 -> poses
     ("G", "You know what? Fine. Just give it back tomorrow.", None, 1.0, 1.0, 0.15, 0, None),            # 12
     ("H", "Tomorrow?", None, 0.95, 1.0, 0.15, 0, None),                                                  # 13
     ("G", "Yes.", None, 1.0, 1.0, 0.15, 0, None),                                                        # 14
     ("H", "We'll see.", None, 0.9, 1.0, 1.1, 0, None),                                                   # 15 -> phone rings
     ("G", "Wait. Is that my phone in your pocket?", None, 1.0, 1.0, 0.15, 0, None),                      # 16
     ("H", "No.", None, 1.0, 1.0, 0.15, 0, None),                                                         # 17
     ("G", "Then why is my phone ringing inside my hoodie?", None, 1.05, 1.1, 0.9, 0, None),              # 18 -> she freezes
     ("H", "Oh, I was just keeping it safe.", None, 1.0, 1.0, 0.15, 0, None),                             # 19
     ("G", "You stole my hoodie and my phone?", "You stole my hoodie AND my phone?", 1.05, 1.15, 0.15, 0, None),  # 20
     ("H", "Borrowed. There's a difference.", None, 0.98, 1.0, 0.15, 0, None),                            # 21
     ("G", "Can I at least have my hoodie back?", None, 1.0, 1.0, 0.15, 0, None),                         # 22
     ("H", "After you apologise for calling it yours.", None, 1.0, 1.0, 1.0, 0, None),                    # 23 -> sigh
     ("G", "Fine. I'm sorry for calling it my hoodie.", None, 0.95, 0.95, 0.15, 0, None),                 # 24
     ("H", "Good boy.", None, 0.95, 1.0, 1.1, 0, None),                                                   # 25 -> she gets up, walks
     ("G", "Finally!", None, 1.05, 1.15, 0.6, 0, None),                                                   # 26 -> reaches, she turns
     ("H", "Where are you going?", None, 1.0, 1.0, 0.15, 0, None),                                        # 27
     ("G", "To get my hoodie!", None, 1.05, 1.1, 0.15, 0, None),                                          # 28
     ("H", "Oh, this? I'm sleeping in it tonight.", None, 1.0, 1.0, 0.15, 0, None),                       # 29
     ("G", "What?!", "WHAT?!", 1.0, 1.45, 0.15, 0, None),                                                 # 30
     ("H", "Goodnight, baby!", None, 1.05, 1.1, 1.8, 0, None),                                            # 31 -> kiss, exits, door slam
     ("G", "I need a lawyer.", None, 0.9, 1.0, 0.0, 0, None)]                                             # 32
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
