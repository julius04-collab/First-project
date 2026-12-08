import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("G", "Let's go! That's what I'm talking about!", None, 1.05, 1.1, 0.4, 1.3, None),                  # 0 gaming
     ("H", "What's good, bro?", None, 0.92, 1.05, 0.3, 0, None),                                           # 1
     ("G", "What?", None, 1.0, 1.0, 0.3, 0, None),                                                         # 2
     ("H", "I said, what's good, bro?", None, 0.92, 1.05, 0.2, 0, None),                                   # 3
     ("G", "Why are you talking like me?", None, 1.0, 1.05, 0.2, 0, None),                                 # 4
     ("H", "What do you mean, bro?", None, 0.92, 1.05, 1.3, 0, None),                                      # 5 -> swagger to kitchen
     ("H", "Babe, I'm hungry. Let's get some food.", None, 0.95, 1.0, 0.2, 0, None),                       # 6
     ("G", "Okay, what do you want?", None, 1.0, 1.0, 0.2, 0, None),                                       # 7
     ("H", "Whatever, bro. I'm not picky.", None, 0.92, 1.05, 0.2, 0, None),                               # 8
     ("G", "Stop calling me bro!", None, 1.05, 1.35, 0.2, 0, None),                                        # 9
     ("H", "My bad, bro.", None, 0.92, 1.05, 1.5, 0, None),                                                # 10 -> suspicious look, she flops on couch
     ("G", "I'm going out with the guys later.", None, 1.0, 1.0, 0.2, 0, None),                            # 11
     ("H", "That's crazy, bro. Have fun!", None, 0.95, 1.05, 0.2, 0, None),                                # 12
     ("G", "Sophia, seriously!", None, 1.05, 1.3, 0.2, 0, None),                                           # 13
     ("H", "What? You say it all the time!", None, 1.05, 1.15, 0.5, 0, None),                              # 14
     ("G", "What's good, bro?", None, 1.05, 1.0, 0.15, 0, "phone"),                                        # 15 evidence
     ("G", "That's crazy, bro.", None, 1.05, 1.0, 0.15, 0, "phone"),                                       # 16 evidence
     ("G", "My bad, bro.", None, 1.05, 1.0, 0.5, 0, "phone"),                                              # 17 evidence
     ("G", "Yeah, but it sounds different when you say it!", None, 1.0, 1.1, 0.2, 0, None),                # 18
     ("H", "How?", None, 1.0, 1.05, 0.2, 0, None),                                                         # 19
     ("G", "I don't know! It just does!", None, 1.05, 1.2, 0.9, 0, None),                                  # 20 -> drops phone
     ("G", "Oh, come on!", None, 1.0, 1.25, 1.0, 0, None),                                                 # 21 -> pause
     ("H", "That's tough, bro.", None, 0.88, 1.05, 0.9, 0, None),                                          # 22 -> pause
     ("H", "Skill issue.", None, 0.85, 1.1, 1.0, 0, None),                                                 # 23 -> slow turn
     ("G", "Skill issue?!", None, 1.05, 1.4, 0.2, 0, None),                                                # 24
     ("H", "Yeah. Get good, bro.", None, 0.9, 1.05, 1.0, 0, None),                                         # 25 -> stares at camera
     ("G", "I created a monster.", None, 0.88, 1.0, 0.0, 0, None)]                                         # 26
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
