import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe! Have you seen my chocolate cookies?", None, 1.05, 1.05, 0.15, 1.6, None),             # 0
     ("G", "What cookies?", None, 0.95, 1.0, 0.15, 0, None),                                          # 1
     ("H", "The ones I kept in the kitchen!", None, 1.05, 1.05, 0.15, 0, None),                       # 2
     ("G", "Oh... those cookies.", "Oh… those cookies.", 0.9, 1.0, 0.2, 0, None),                     # 3
     ("H", "Yes! Where are they?", None, 1.05, 1.05, 0.15, 0, None),                                  # 4
     ("G", "They're no longer available.", None, 0.95, 1.0, 0.9, 0, None),                            # 5 -> slow turn
     ("H", "What do you mean?", None, 0.92, 1.05, 0.2, 0, None),                                      # 6
     ("G", "I ate them.", None, 0.92, 1.0, 0.2, 0, None),                                             # 7
     ("H", "All of them?!", "ALL OF THEM?!", 1.0, 1.5, 0.15, 0, None),                                # 8
     ("G", "I was hungry.", None, 0.95, 1.0, 0.15, 0, None),                                          # 9
     ("H", "Daniel! Those were my favourite!", None, 1.05, 1.25, 0.15, 0, None),                      # 10
     ("G", "I know. That's why I enjoyed them so much.", None, 1.0, 1.0, 0.2, 0, None),               # 11
     ("H", "You knew they were mine?!", None, 1.05, 1.3, 0.15, 0, None),                              # 12
     ("G", "Of course! I even respected your ownership by eating them at home.", None, 1.05, 1.0, 0.15, 0, None),  # 13
     ("H", "That's not how ownership works!", "THAT'S NOT HOW OWNERSHIP WORKS!", 1.05, 1.5, 0.3, 0, None),  # 14
     ("G", "Babe, relax. I'll buy you another pack.", None, 1.0, 1.0, 0.15, 0, None),                 # 15
     ("H", "You said that last time!", None, 1.05, 1.2, 0.15, 0, None),                               # 16
     ("G", "And I meant it last time too.", None, 0.95, 1.0, 0.15, 0, None),                          # 17
     ("H", "There were twelve cookies in that pack!", "There were 12 cookies in that pack!", 1.05, 1.25, 0.15, 0, None),  # 18
     ("G", "Exactly. And I made sure none of them went to waste.", None, 1.0, 1.0, 0.15, 0, None),    # 19
     ("H", "You're unbelievable!", None, 1.0, 1.3, 0.15, 0, None),                                    # 20
     ("G", "Look, I even left you the wrapper.", None, 0.98, 1.0, 0.6, 0, None),                      # 21 -> holds it up
     ("H", "Daniel!", "DANIEL!!!", 1.0, 1.65, 0.4, 0, None),                                          # 22
     ("H", "Fine. Don't touch my snacks ever again!", None, 1.0, 1.15, 0.15, 0, None),                # 23
     ("G", "Okay. I promise.", None, 0.92, 1.0, 2.3, 0, None),                                        # 24 -> she leaves, hidden packet
     ("G", "Good thing I kept these safe.", None, 0.95, 1.0, 0.5, 0, None),                           # 25 -> she appears behind
     ("H", "What is that?!", "WHAT IS THAT?!", 1.0, 1.6, 0.6, 0, None),                               # 26 -> he freezes
     ("G", "Babe... these are emergency supplies.", "Babe… these are emergency supplies.", 0.95, 1.0, 0.3, 0, None),  # 27
     ("H", "Emergency over!", None, 1.0, 1.3, 0.0, 0, None)]                                          # 28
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
total = t + 2.0
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
