import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(D + "/../tts/kokoro.onnx", D + "/../tts/voices.bin")
SR, FPS = 24000, 30
V = {"G": "am_michael", "H": "af_bella"}
def band(a, lo, hi):
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(F, len(a)).astype(np.float32)
L = [("H", "Babe, I had a dream about you last night.", None, 0.95, 1.0, 0.15, 1.7, None),                   # 0
     ("G", "Really? Was I handsome?", None, 1.0, 1.0, 0.25, 0, None),                                       # 1
     ("H", "You were cheating on me.", None, 0.92, 1.05, 0.8, 0, None),                                     # 2 -> stops chewing
     ("G", "Wait... in your dream?", "Wait… in your dream?", 0.95, 1.0, 0.15, 0, None),                     # 3
     ("H", "Yes. With another girl.", None, 0.95, 1.05, 0.2, 0, None),                                      # 4
     ("G", "Okay. Just checking where this conversation is going.", None, 1.0, 1.0, 0.2, 0, None),          # 5
     ("H", "Who was she?", None, 1.0, 1.1, 0.15, 0, None),                                                  # 6
     ("G", "I don't know! I wasn't there!", None, 1.05, 1.1, 0.15, 0, None),                                # 7
     ("H", "Don't lie. You were holding her hand.", None, 1.0, 1.1, 0.15, 0, None),                         # 8
     ("G", "Babe, I was asleep! I had no control over the casting!", None, 1.05, 1.1, 0.15, 0, None),       # 9
     ("H", "And you told her you loved her!", None, 1.05, 1.25, 0.15, 0, None),                             # 10
     ("G", "What?! I can't even remember saying that!", None, 1.05, 1.15, 0.15, 0, None),                   # 11
     ("H", "So now you're denying it?", None, 1.0, 1.15, 0.15, 0, None),                                    # 12
     ("G", "I'm denying the entire production!", None, 1.05, 1.15, 0.3, 0, None),                           # 13
     ("H", "You know what? The worst part is that you brought her flowers.", None, 1.0, 1.1, 0.15, 0, None),  # 14
     ("G", "I don't even buy myself flowers!", None, 1.05, 1.15, 0.15, 0, None),                            # 15
     ("H", "But you bought them for her?", None, 1.0, 1.15, 0.15, 0, None),                                 # 16
     ("G", "In a dream?!", "IN A DREAM?!", 1.0, 1.5, 0.2, 0, None),                                         # 17
     ("H", "Why are you shouting? You're getting defensive!", None, 1.05, 1.25, 0.7, 0, None),              # 18 -> snacks down
     ("G", "So what's my punishment for something I didn't do?", None, 0.95, 1.0, 0.15, 0, None),           # 19
     ("H", "You should know better.", None, 0.92, 1.0, 0.7, 0, None),                                       # 20
     ("G", "Babe, I had a dream too.", None, 0.95, 1.0, 0.15, 0, None),                                     # 21
     ("H", "What happened?", None, 1.0, 1.0, 0.15, 0, None),                                                # 22
     ("G", "You gave me a brand-new gaming console.", None, 1.0, 1.05, 0.2, 0, None),                       # 23
     ("H", "Aww, that's sweet!", None, 1.0, 1.05, 0.2, 0, None),                                            # 24
     ("G", "Then I woke up, and it was gone.", None, 0.95, 1.0, 0.5, 0, None),                              # 25
     ("G", "So... when are you buying it?", "So… when are you buying it?", 0.98, 1.0, 0.2, 0, None),        # 26
     ("H", "Daniel!", "DANIEL!", 1.0, 1.6, 1.4, 0, None)]                                                   # 27 -> pillow, run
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
total = t + 0.6
buf = buf[:int(total * SR)]; buf /= max(1.0, np.abs(buf).max() / 0.95)
sf.write(D + "/vo.wav", buf, SR)
json.dump(dict(segs=segs, total=round(total, 2)), open(D + "/vo.json", "w"))
print("total", round(total, 2)); print(" ".join(f"{s['i']}:{s['start']}" for s in segs))
