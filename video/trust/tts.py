import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Babe, can I ask you something?", None, 0.95, 1.0, 0.15, 1.0, None),                      # 0
     ("H", "Sure.", None, 1.0, 1.0, 0.15, 0, None),                                                 # 1
     ("G", "Do you trust me?", None, 0.92, 1.0, 0.2, 0, None),                                      # 2
     ("H", "Of course! Why wouldn't I?", None, 1.0, 1.05, 0.2, 0, None),                            # 3
     ("G", "Good. That's what I like to hear.", None, 0.95, 1.0, 1.1, 0, None),                     # 4 -> buzz, face down
     ("H", "Who's that?", None, 1.0, 1.0, 0.15, 0, None),                                           # 5
     ("G", "Nobody.", None, 0.95, 1.0, 0.15, 0, None),                                              # 6
     ("H", "Nobody has a name?", None, 1.0, 1.05, 0.15, 0, None),                                   # 7
     ("G", "Just a notification.", None, 0.95, 1.0, 1.7, 0, None),                                  # 8 -> buzz 2, walks away
     ("H", "Why are you walking away?", None, 1.0, 1.1, 0.15, 0, None),                             # 9
     ("G", "Better network reception.", None, 0.95, 1.0, 0.15, 0, None),                            # 10
     ("H", "Daniel, we're in the same house!", None, 1.05, 1.25, 0.15, 0, None),                    # 11
     ("G", "Exactly. I don't want to disturb your peace.", None, 1.0, 1.0, 1.1, 0, None),           # 12 -> she gets up
     ("H", "Give me your phone.", None, 0.95, 1.1, 0.15, 0, None),                                  # 13
     ("G", "Why?", None, 1.0, 1.0, 0.15, 0, None),                                                  # 14
     ("H", "Because you're acting suspicious.", None, 1.0, 1.05, 0.15, 0, None),                    # 15
     ("G", "So you don't trust me?", None, 1.0, 1.0, 0.15, 0, None),                                # 16
     ("H", "I did! Five minutes ago!", None, 1.05, 1.25, 0.15, 0, None),                            # 17
     ("G", "Wow. Trust these days is very fragile.", None, 0.95, 1.0, 0.15, 0, None),               # 18
     ("H", "Then unlock your phone.", None, 0.95, 1.05, 0.8, 0, None),                              # 19 -> hesitates
     ("H", "What's the password?", None, 1.0, 1.05, 0.2, 0, None),                                  # 20
     ("G", "Privacy.", None, 0.9, 1.0, 0.2, 0, None),                                               # 21
     ("H", "That's not a password!", "That's NOT a password!", 1.05, 1.3, 0.6, 0, None),            # 22 -> reaches, he pulls away
     ("G", "Wait! I can explain!", "WAIT! I can explain!", 1.1, 1.2, 0.15, 0, None),                # 23
     ("H", "Explain what?!", "Explain WHAT?!", 1.0, 1.4, 0.15, 0, None),                            # 24
     ("G", "I was secretly planning your birthday surprise!", None, 1.05, 1.1, 0.8, 0, None),       # 25 -> she pauses
     ("H", "My birthday is in six months.", None, 0.95, 1.0, 0.2, 0, None),                         # 26
     ("G", "Exactly. I'm a man who plans ahead.", None, 0.95, 1.0, 1.4, 0, None),                   # 27 -> buzz 3, notification
     ("H", "What's the order?", None, 1.0, 1.05, 0.5, 0, None),                                     # 28
     ("G", "...A birthday surprise?", "…A birthday surprise?", 0.92, 1.0, 0.3, 0, None),            # 29
     ("H", "Daniel!", "DANIEL!", 1.0, 1.6, 1.3, 0, None)]                                           # 30 -> pillow, run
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
total = t + 0.5
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
