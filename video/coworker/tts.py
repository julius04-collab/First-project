import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Babe, we have a new person at work.", None, 1.05, 1.0, 0.2, 2.4, None),                         # 0 walks in, drops bag, sits
     ("H", "Oh really? Who?", None, 1.05, 1.0, 0.2, 0, None),                                                  # 1
     ("G", "Her name is Emily. She's joining my team.", None, 1.05, 1.0, 0.9, 0, None),                       # 2 -> slow turn
     ("H", "Her?", None, 0.85, 1.0, 0.4, 0, None),                                                             # 3
     ("G", "Yeah. She's actually really friendly.", None, 1.05, 1.0, 0.2, 0, None),                           # 4
     ("H", "Friendly?", None, 0.9, 1.05, 0.3, 0, None),                                                        # 5
     ("G", "Very friendly.", None, 1.0, 1.0, 0.6, 0, None),                                                    # 6
     ("H", "How old is she?", None, 1.1, 1.0, 0.15, 0, None),                                                  # 7
     ("G", "I don't know.", None, 1.05, 1.0, 0.15, 0, None),                                                   # 8
     ("H", "Is she pretty?", None, 1.1, 1.05, 0.15, 0, None),                                                  # 9
     ("G", "I didn't really notice.", None, 1.05, 1.0, 0.15, 0, None),                                         # 10
     ("H", "What does she look like?", None, 1.1, 1.05, 0.2, 0, None),                                         # 11
     ("G", "Sophia, why are you interviewing her?", None, 1.05, 1.05, 0.2, 0, None),                         # 12
     ("H", "I'm just interested in your workplace.", None, 1.0, 1.0, 0.25, 0, None),                         # 13
     ("G", "Since when?", None, 1.0, 1.0, 0.5, 0, None),                                                       # 14
     ("H", "Does she sit near you?", None, 1.0, 1.0, 0.2, 0, None),                                            # 15
     ("G", "She's at the desk beside mine.", None, 1.0, 1.0, 0.8, 0, None),                                    # 16 -> freeze, zoom
     ("H", "Beside yours?!", "BESIDE YOURS?!", 1.0, 1.35, 0.3, 0, None),                                       # 17
     ("G", "It's an office, babe. People sit beside each other.", None, 1.1, 1.0, 0.2, 0, None),             # 18
     ("H", "Does she borrow your things?", None, 1.05, 1.0, 0.2, 0, None),                                     # 19
     ("G", "Yesterday, she borrowed my pen.", None, 1.0, 1.0, 0.3, 0, None),                                   # 20
     ("H", "Your pen?!", "YOUR PEN?!", 0.95, 1.35, 1.0, 0, None),                                               # 21 -> pause
     ("G", "Should I have called security?", None, 1.0, 1.0, 0.5, 0, None),                                   # 22
     ("H", "Fine. Tomorrow, tell Emily I said hello.", None, 1.0, 1.0, 0.2, 0, None),                         # 23
     ("G", "You want me to tell her that?", None, 1.05, 1.0, 0.2, 0, None),                                    # 24
     ("H", "Yes. And tell her I appreciate her being such a friendly coworker.", None, 1.0, 1.0, 0.2, 0, "sweet"),   # 25
     ("G", "Okay...", None, 0.9, 1.0, 0.5, 0, None),                                                           # 26
     ("H", "Actually, give me her number. I'll send her a welcome message.", None, 1.0, 1.0, 0.2, 0, "sweet"),       # 27
     ("G", "Why?", None, 1.0, 1.0, 0.2, 0, None),                                                              # 28
     ("H", "Networking, babe.", None, 0.85, 1.0, 0.9, 0, "sweet"),                                            # 29 -> camera
     ("G", "I think I need a transfer.", None, 0.9, 1.0, 0.0, 0, None)]                                         # 30
t = 0.0; buf = np.zeros(SR * 140, np.float32); segs = []
for i, (who, line, cap, sp, gain, pause, pre, fx) in enumerate(L):
    t += pre
    sp = min(1.3, sp * 1.08)
    a, _ = k.create(line, voice=V[who], speed=sp, lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 600): nz[-1] + 1200]
    if fx == "phone":
        a = band(a, 350, 3200) * 1.6; a = np.tanh(a * 1.5) / 1.5
    elif fx == "sweet":
        q = 1.07; a = np.interp(np.arange(0, len(a), q), np.arange(len(a)), a).astype(np.float32) * 1.05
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
