import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Babe...", "Babe…", 0.9, 0.95, 0.2, 2.2, None),                                               # 0
     ("H", "What?", None, 0.95, 1.0, 0.2, 0, None),                                                       # 1
     ("G", "I just wanted to say...", "I just wanted to say…", 0.95, 0.95, 0.2, 0, None),                 # 2
     ("H", "Yes?", None, 0.95, 1.0, 0.6, 0, None),                                                        # 3
     ("G", "Never mind.", None, 0.95, 0.95, 0.2, 0, None),                                                # 4
     ("H", "Good. Because I wasn't listening anyway.", None, 1.0, 1.0, 0.9, 0, None),                     # 5 -> both look away
     ("G", "Okay, I'm sorry.", None, 1.0, 1.0, 0.15, 0, None),                                            # 6
     ("H", "For what?", None, 1.0, 1.0, 0.15, 0, None),                                                   # 7
     ("G", "You know... what happened.", "You know… what happened.", 0.98, 0.95, 0.15, 0, None),          # 8
     ("H", "I need specifics.", None, 0.95, 1.0, 0.15, 0, None),                                          # 9
     ("G", "Fine. I'm sorry for whatever I did that made you upset.", None, 1.05, 1.0, 0.15, 0, None),    # 10
     ("H", "That's not an apology!", None, 1.05, 1.2, 0.15, 0, None),                                     # 11
     ("G", "Okay, then you go first.", None, 1.0, 1.0, 0.15, 0, None),                                    # 12
     ("H", "I was actually about to!", None, 1.05, 1.1, 0.1, 0, None),                                    # 13
     ("G", "No, I started!", None, 1.1, 1.15, 0.1, 0, None),                                              # 14
     ("H", "You stopped!", None, 1.1, 1.2, 0.1, 0, None),                                                 # 15
     ("G", "I was building up courage!", None, 1.1, 1.2, 0.4, 0, None),                                   # 16
     ("H", "Fine! I'm sorry I ate your last slice of pizza.", None, 1.05, 1.1, 0.15, 0, None),            # 17
     ("G", "Wait! You ate my pizza?!", "WAIT! YOU ATE MY PIZZA?!", 1.05, 1.45, 0.15, 0, None),            # 18
     ("H", "I thought you were apologising for eating my chocolate!", None, 1.1, 1.1, 0.15, 0, None),     # 19
     ("G", "I was going to!", None, 1.05, 1.05, 0.15, 0, None),                                           # 20
     ("H", "You ate my chocolate too?!", "YOU ATE MY CHOCOLATE TOO?!", 1.05, 1.45, 1.1, 0, None),         # 21 -> stare
     ("G", "So... we're both terrible people?", "So… we're both terrible people?", 0.95, 1.0, 0.15, 0, None),  # 22
     ("H", "Apparently.", None, 0.9, 1.0, 1.1, 0, None),                                                  # 23 -> move closer
     ("G", "Truce?", None, 0.92, 1.0, 0.2, 0, None),                                                      # 24
     ("H", "Truce.", None, 0.92, 1.0, 1.1, 0, None),                                                      # 25 -> hug
     ("G", "I forgive you.", None, 0.92, 1.0, 0.15, 0, None),                                             # 26
     ("H", "I forgive you too.", None, 0.92, 1.0, 0.6, 0, None),                                          # 27 -> pulls away
     ("G", "So... about that pizza. You owe me one.", "So… about that pizza. You owe me one.", 1.0, 1.0, 0.15, 0, None),  # 28
     ("H", "And you owe me chocolate!", None, 1.05, 1.1, 0.15, 0, None),                                  # 29
     ("G", "Fine. I'll buy both.", None, 0.95, 1.0, 0.15, 0, None),                                       # 30
     ("H", "Good. And you're paying for delivery.", None, 1.0, 1.0, 0.15, 0, None),                       # 31
     ("G", "Why am I paying for everything?!", "WHY AM I PAYING FOR EVERYTHING?!", 1.05, 1.45, 0.8, 0, None),  # 32 -> pillow
     ("G", "I take back the apology!", "I TAKE BACK THE APOLOGY!", 1.1, 1.45, 0.0, 0, None)]              # 33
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
