import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Oh my goodness! He's so handsome!", None, 1.0, 1.05, 0.3, 1.5, None),                         # 0
     ("G", "Who?", None, 1.0, 1.0, 0.25, 0, None),                                                         # 1
     ("H", "My favourite actor!", None, 1.0, 1.05, 0.2, 0, None),                                          # 2
     ("G", "Your favourite actor?", None, 0.95, 1.05, 0.2, 0, None),                                       # 3
     ("H", "Look at his smile!", None, 1.0, 1.05, 1.1, 0, None),                                           # 4 -> insert, he looks
     ("G", "What's wrong with my smile?", None, 1.0, 1.1, 0.2, 0, None),                                   # 5
     ("H", "Nothing, babe. Relax.", None, 1.0, 1.0, 0.2, 0, None),                                         # 6
     ("G", "Does he have a better smile than me?", None, 1.0, 1.1, 0.2, 0, None),                          # 7
     ("H", "Daniel, he's famous!", None, 1.0, 1.1, 0.2, 0, None),                                          # 8
     ("G", "I can be famous too.", None, 1.0, 1.05, 0.2, 0, None),                                         # 9
     ("H", "For what?", None, 1.0, 1.05, 0.2, 0, None),                                                    # 10
     ("G", "For being your boyfriend!", None, 1.05, 1.15, 0.2, 0, None),                                   # 11
     ("H", "Ha ha ha ha ha!", "HAHAHAHA!", 1.15, 1.0, 0.2, 0, None),                                       # 12
     ("G", "Don't laugh. I'm serious.", None, 0.95, 1.05, 0.4, 0, None),                                   # 13
     ("H", "He's so talented too!", None, 1.0, 1.05, 0.2, 0, None),                                        # 14
     ("G", "I can act.", None, 1.0, 1.05, 0.2, 0, None),                                                   # 15
     ("H", "Really? Show me.", None, 1.0, 1.0, 0.6, 0, None),                                              # 16 -> he stands
     ("G", "Oh, Sophia! Why don't you love me anymore?!", None, 0.9, 1.35, 0.4, 0, None),                  # 17 fake cry
     ("H", "What are you doing?", None, 1.0, 1.0, 0.2, 0, None),                                           # 18
     ("G", "Acting! Did you feel the emotion?", None, 1.05, 1.1, 0.4, 0, None),                            # 19
     ("H", "I felt embarrassed.", None, 0.9, 1.0, 1.2, 0, None),                                           # 20 -> dramatic zoom
     ("H", "Babe, you know you're the one I love, right?", None, 0.95, 1.0, 0.2, 0, None),                # 21
     ("G", "Really?", None, 0.95, 1.0, 0.2, 0, None),                                                      # 22
     ("H", "Of course. That actor doesn't even know I exist.", None, 1.0, 1.0, 0.2, 0, None),              # 23
     ("G", "Exactly!", None, 1.05, 1.2, 0.6, 0, None),                                                     # 24
     ("H", "But look at his new picture!", None, 1.05, 1.1, 0.7, 0, None),                                 # 25 -> snatch
     ("G", "That's enough internet for today.", None, 0.95, 1.05, 0.0, 0, None)]                           # 26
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
