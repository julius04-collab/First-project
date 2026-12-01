import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella", "F": "am_adam", "K": "am_puck", "J": "am_eric"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Guys! Come over. We're having a boys' night!", None, 1.05, 1.1, 0.15, 1.7, "phone_call"),       # 0
     ("H", "Boys' night? What boys' night?", None, 1.0, 1.0, 0.15, 0.6, None),                             # 1
     ("G", "Oh, I invited the guys over.", None, 1.0, 1.0, 0.15, 0, None),                                 # 2
     ("H", "You invited people to our house without asking me?", "You invited people to OUR house without asking me?", 1.0, 1.15, 0.15, 0, None),  # 3
     ("G", "Relax, babe. It's just a few friends.", None, 1.0, 1.0, 0.9, 0, None),                         # 4 -> doorbell
     ("G", "Perfect timing!", None, 1.1, 1.1, 2.2, 0, None),                                               # 5 -> friends walk in
     ("G", "Welcome, gentlemen! Make yourselves comfortable!", None, 1.05, 1.1, 0.15, 0, None),            # 6
     ("H", "Oh, welcome, guys!", None, 1.0, 1.05, 0.7, 0, None),                                           # 7 -> he's surprised
     ("F", "Hey, Sophia!", None, 1.0, 1.0, 0.15, 0, None),                                                 # 8
     ("H", "Since you're all here, I need a little favour.", None, 0.98, 1.0, 0.15, 0, None),              # 9
     ("G", "Babe, what favour?", None, 1.0, 1.0, 0.15, 0, None),                                           # 10
     ("H", "Nothing serious. Just help me with a few things around the house.", None, 1.0, 1.0, 0.4, 0, None),  # 11
     ("H", "You can sweep the living room.", None, 1.05, 1.0, 0.35, 0, None),                              # 12 broom
     ("H", "You can clean the kitchen.", None, 1.05, 1.0, 0.35, 0, None),                                  # 13 mop
     ("H", "And you can help with the laundry.", None, 1.05, 1.0, 0.6, 0, None),                           # 14 basket
     ("F", "Daniel, bro... what's happening?", "Daniel, bro… what's happening?", 1.0, 1.0, 0.15, 0, None), # 15
     ("G", "I honestly don't know.", None, 0.95, 0.95, 0.15, 0, None),                                     # 16
     ("K", "You invited us for a boys' night!", None, 1.05, 1.1, 0.15, 0, None),                           # 17
     ("H", "Exactly! Boys working together!", None, 1.05, 1.1, 1.2, 0, None),                              # 18 -> pulls aside
     ("G", "Babe! They're my guests!", None, 1.05, 1.1, 0.15, 0, None),                                    # 19
     ("H", "And this is our house. You should have asked me before inviting them.", None, 1.0, 1.0, 0.15, 0, None),  # 20
     ("G", "So you're making them clean because I didn't ask?", None, 1.05, 1.05, 0.15, 0, None),          # 21
     ("H", "I'm just making everyone feel at home!", None, 1.0, 1.05, 1.0, 0, None),                       # 22 -> looks at friends cleaning
     ("G", "Guys, let's just go.", None, 1.0, 1.0, 0.15, 0, None),                                         # 23
     ("H", "Wait! You haven't had dinner!", None, 1.05, 1.1, 0.8, 0, None),                                # 24 -> smiles
     ("H", "After you finish cleaning, I'll serve you all.", None, 0.95, 1.0, 0.9, 0, None),               # 25 -> smiles vanish
     ("J", "Bro, next time, we're meeting at my house.", None, 1.0, 1.0, 0.15, 0, None),                   # 26
     ("G", "Agreed.", None, 0.95, 1.0, 0.8, 0, None),                                                      # 27 -> mop handed
     ("H", "And since you're the host, you can clean the bathroom.", None, 1.0, 1.0, 0.15, 0, None),       # 28
     ("G", "But I live here!", "BUT I LIVE HERE!", 1.05, 1.45, 0.15, 0, None),                             # 29
     ("H", "Exactly. You should know where everything is!", None, 1.0, 1.05, 0.0, 0, None)]                # 30
t = 0.0; buf = np.zeros(SR * 140, np.float32); segs = []
for i, (who, line, cap, sp, gain, pause, pre, fx) in enumerate(L):
    t += pre
    sp = min(1.3, sp * 1.08)
    a, _ = k.create(line, voice=V[who], speed=sp, lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 600): nz[-1] + 1200]
    if fx == "phone_call": pass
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
