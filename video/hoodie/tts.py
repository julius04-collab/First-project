import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Babe, is that my hoodie?", None, 1.0, 1.0, 0.15, 1.7, None),                                       # 0
     ("H", "Our hoodie.", None, 0.95, 1.0, 0.15, 0, None),                                                    # 1
     ("G", "No, I bought that hoodie.", None, 1.0, 1.0, 0.15, 0, None),                                       # 2
     ("H", "And I look better in it.", None, 0.98, 1.0, 0.15, 0, None),                                       # 3
     ("G", "That's not the point. I need it back.", None, 1.0, 1.05, 0.15, 0, None),                          # 4
     ("H", "For what?", None, 1.0, 1.0, 0.15, 0, None),                                                       # 5
     ("G", "Because it's cold!", None, 1.05, 1.15, 0.15, 0, None),                                            # 6
     ("H", "Then wear a jacket.", None, 0.95, 1.0, 1.1, 0, None),                                             # 7 -> stare, sits
     ("G", "Okay, let's make a deal. Give me my hoodie, and I'll buy you one.", None, 1.05, 1.0, 0.15, 0, None),  # 8
     ("H", "I don't want a new one. I want this one.", None, 1.0, 1.0, 0.15, 0, None),                        # 9
     ("G", "I'll buy you two!", None, 1.05, 1.1, 0.15, 0, None),                                              # 10
     ("H", "No.", None, 0.95, 1.0, 0.15, 0, None),                                                            # 11
     ("G", "Three?", None, 1.0, 1.05, 0.15, 0, None),                                                         # 12
     ("H", "Daniel, I like this hoodie.", "Daniel, I like THIS hoodie.", 1.0, 1.05, 0.15, 0, None),           # 13
     ("G", "What's so special about it?", None, 1.0, 1.0, 0.2, 0, None),                                      # 14
     ("H", "It smells like you.", None, 0.88, 0.95, 1.0, 0, None),                                            # 15 -> pause
     ("G", "That's sweet... but I still need my hoodie.", "That's sweet… but I still need my hoodie.", 0.98, 1.0, 0.2, 0, None),  # 16
     ("H", "Fine. You can have it back.", None, 1.0, 1.0, 0.5, 0, None),                                      # 17 -> he reaches
     ("H", "But there's a condition.", None, 0.95, 1.0, 0.15, 0, None),                                       # 18
     ("G", "Here we go.", None, 0.92, 1.0, 0.15, 0, None),                                                    # 19
     ("H", "You have to cuddle me for the next two hours.", None, 1.0, 1.0, 0.15, 0, None),                   # 20
     ("G", "Two hours?!", "TWO HOURS?!", 1.0, 1.45, 0.15, 0, None),                                           # 21
     ("H", "Or the hoodie stays with me.", None, 0.98, 1.0, 0.15, 0, None),                                   # 22
     ("G", "That's not a negotiation. That's blackmail!", None, 1.05, 1.2, 0.15, 0, None),                    # 23
     ("H", "Take it or leave it.", None, 0.95, 1.0, 0.8, 0, None),                                            # 24 -> sigh
     ("G", "Fine. Deal.", None, 0.9, 0.95, 2.0, 0, None),                                                     # 25 -> hoodie swap
     ("G", "Finally! My hoodie!", None, 1.05, 1.15, 0.3, 0, None),                                            # 26
     ("H", "Aww. You're so warm.", None, 0.92, 1.0, 1.3, 0, None),                                            # 27 -> falls asleep
     ("G", "Wait... I thought we agreed on two hours?", "Wait… I thought we agreed on two hours?", 1.0, 1.0, 0.5, 0, None),  # 28 -> tries to move
     ("H", "Don't move.", None, 0.82, 0.75, 0.6, 0, None),                                                    # 29 sleepy
     ("G", "I think I just lost my hoodie... and my freedom.", "I think I just lost my hoodie… and my freedom.", 0.92, 1.0, 0.0, 0, None)]  # 30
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
