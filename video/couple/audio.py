import os, sys, json, numpy as np, soundfile as sf, importlib.util
D = os.path.abspath(sys.argv[1]); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(11)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('cp', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
R._kf_sorted()
def note(m): return 440 * 2 ** ((m - 69) / 12)
def pluck(f, d, damp=0.995):
    n = int(d * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); o = np.zeros(n)
    for i in range(n):
        o[i] = buf[i % p]; buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * damp
    return o
def env_t(d): return np.arange(int(d * SR)) / SR
def put(buf, at, sig, g=1.0):
    i = int(at * SR); L = min(len(sig), len(buf) - i)
    if L > 0 and i >= 0: buf[i:i + L] += (sig[:L] * g).astype(buf.dtype)
def fades(a, b, f=0.25):
    g = np.zeros(N); i, j = int(a * SR), min(N, int(b * SR)); g[i:j] = 1; k = int(f * SR)
    g[i:i + k] *= np.linspace(0, 1, len(g[i:i + k])); g[max(i, j - k):j] *= np.linspace(1, 0, len(g[max(i, j - k):j])); return g
def ep(m, d):
    t = env_t(d); f = note(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.15 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 9)) * np.exp(-t * 2.2) * np.minimum(1, t * 200)
BEDS = {}
def bed(name):
    if name in BEDS: return BEDS[name]
    b = np.zeros(N)
    if name == "sweet":
        b1 = 60 / 104; cache = {}; prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
        for bar in range(int(T / (4 * b1)) + 1):
            ch = prog[bar % 4]
            for q, idx in enumerate([0, 1, 2, 1, 0, 2, 1, 2]):
                m = ch[idx] + 12
                if m not in cache: cache[m] = pluck(note(m), 0.45, 0.993)
                put(b, (bar * 4 + q * 0.5) * b1, cache[m], 0.55)
            t2 = env_t(0.4); put(b, bar * 4 * b1, np.sin(2 * np.pi * note(ch[0] - 24) * t2) * np.exp(-t2 * 5), 0.6)
    elif name == "romantic":
        b2 = 60 / 72; prog2 = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
        for bar in range(int(T / (4 * b2)) + 1):
            for j, m in enumerate(prog2[bar % 4]):
                put(b, bar * 4 * b2 + j * 0.12, ep(m, 4 * b2 + 0.5), 0.3); put(b, (bar * 4 + 2) * b2 + j * 0.1, ep(m + 12, 1.5), 0.12)
    elif name == "tension":
        b3 = 60 / 128; c3 = {}
        for bar in range(int(T / (4 * b3)) + 1):
            for q, m in enumerate([45, 52, 45, 51, 45, 50, 45, 49]):
                if m not in c3: c3[m] = pluck(note(m), 0.3, 0.98)
                put(b, (bar * 4 + q * 0.5) * b3, c3[m], 0.6 if q % 2 == 0 else 0.4)
    elif name == "chase":
        b4 = 60 / 160
        for bar in range(int(T / (4 * b4)) + 1):
            for q, m in enumerate([40, 47, 43, 47, 40, 47, 45, 44]):
                t2 = env_t(0.18); put(b, (bar * 4 + q * 0.5) * b4, np.sign(np.sin(2 * np.pi * note(m) * t2)) * np.exp(-t2 * 14), 0.3)
                t2 = env_t(0.04); put(b, (bar * 4 + q * 0.5 + 0.25) * b4, rng.standard_normal(len(t2)) * np.exp(-t2 * 90), 0.2)
    elif name == "bouncy":   # sneaky/comedic staccato bass + plucks
        b5 = 60 / 116; c5 = {}
        for bar in range(int(T / (4 * b5)) + 1):
            for q, m in enumerate([43, 0, 50, 0, 46, 0, 50, 48]):
                if m == 0: continue
                if m not in c5: c5[m] = pluck(note(m), 0.25, 0.97)
                put(b, (bar * 4 + q * 0.5) * b5, c5[m], 0.7)
            for q, m in enumerate([67, 70, 74, 72]):
                if bar % 2 == 0:
                    if m not in c5: c5[m] = pluck(note(m), 0.3, 0.99)
                    put(b, (bar * 4 + q + 0.5) * b5, c5[m], 0.3)
    b /= max(1e-6, np.abs(b).max()); BEDS[name] = b; return b
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.2):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def tick(at_, g=0.08, f=2200):
    t2 = env_t(0.03); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 120), g)
def scratch(at_, g=0.4):
    tt2 = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt2))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt2)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt2 * 4), g)
def thud(at_, g=0.6, f=70):
    t2 = env_t(0.35); P_(at_, np.sin(2 * np.pi * (f + 60 * np.exp(-t2 * 20)) * t2) * np.exp(-t2 * 12) + rng.standard_normal(len(t2)) * np.exp(-t2 * 40) * 0.3, g)
def steps(a, b, gap=0.2, g=0.16):
    for j in range(int((b - a) / gap)):
        t2 = env_t(0.08); P_(a + j * gap, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40) + rng.standard_normal(len(t2)) * np.exp(-t2 * 60) * 0.3, g)
def chime(at_, g=0.06):
    for j, m in enumerate((84, 88, 91)): ding(at_ + j * 0.06, g, note(m))
def typing(a, b, g=0.07):
    j = 0
    while a + j * 0.07 < b:
        tick(a + j * 0.07 + rng.uniform(0, 0.02), g, 3000 + rng.uniform(-400, 400)); j += 1
def notif(at_, g=0.1):
    ding(at_, g, note(88)); ding(at_ + 0.12, g, note(95))
def crunch(at_, g=0.5):
    for j in range(5):
        t2 = env_t(0.06); P_(at_ + j * 0.05, np.convolve(rng.standard_normal(len(t2)), np.ones(3) / 3, 'same') * np.exp(-t2 * 50), g * (1 - j * 0.15))
def gulp(at_, n=4, g=0.35):
    for j in range(n):
        t2 = env_t(0.18); P_(at_ + j * 0.28, np.sin(2 * np.pi * (220 - 300 * t2) * t2) * np.exp(-t2 * 18), g)
def poof(at_, g=0.35):
    whoosh(at_, 0.35, g); chime(at_ + 0.15, 0.05)
def freeze(at_, d=1.2, g=0.25):
    t2 = env_t(d); P_(at_, np.sin(2 * np.pi * 55 * t2) * np.clip(t2 * 4, 0, 1) * np.clip((d - t2) * 4, 0, 1), g)
def crickets(a, b, g=0.05):
    j = 0
    while a + 0.15 + j * 0.3 < b: tick(a + 0.15 + j * 0.3, g, 4400); j += 1
def boing(at_, g=0.3):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * (180 + 120 * np.sin(2 * np.pi * 9 * t2)) * t2) * np.exp(-t2 * 5), g)
def sad_trombone(at_, g=0.25):
    for j, m in enumerate((55, 54, 53, 52)):
        d = 0.45 if j < 3 else 1.2; t2 = env_t(d); f = note(m) * (1 + (0.02 * np.sin(2 * np.pi * 6 * t2) if j == 3 else 0))
        P_(at_ + j * 0.45, (np.sign(np.sin(2 * np.pi * f * t2)) * 0.3 + np.sin(2 * np.pi * f * t2)) * np.exp(-t2 * 1.5) * np.minimum(1, t2 * 30), g)
def drumroll(a, b, g=0.06):
    j = 0
    while a + j * 0.04 < b:
        t2 = env_t(0.04); P_(a + j * 0.04, rng.standard_normal(len(t2)) * np.exp(-t2 * 60), g * (0.5 + 0.5 * (j * 0.04) / (b - a))); j += 1
def gasp(at_, g=0.2):
    t2 = env_t(0.4); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(30) / 30, 'same') * np.sin(np.pi * t2 / 0.4), g * 3)
def beeps(a, b, g=0.08, f=1900):
    j = 0
    while a + j * 0.25 < b:
        if j % 4 != 3:
            t2 = env_t(0.12); P_(a + j * 0.25, np.sign(np.sin(2 * np.pi * f * t2)) * np.minimum(1, t2 * 400) * np.minimum(1, (0.12 - t2) * 400), g)
        j += 1
def ring(a, b, g=0.07):
    j = 0
    while a + j * 1.2 < b:
        for k in range(8):
            t2 = env_t(0.06); P_(a + j * 1.2 + k * 0.07, np.sin(2 * np.pi * (1400 if k % 2 else 1750) * t2) * np.exp(-t2 * 20), g)
        j += 1
def buzz(a, b, g=0.15):
    t2 = env_t(b - a); P_(a, np.sign(np.sin(2 * np.pi * 110 * t2)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 4 * t2))) * np.minimum(1, t2 * 20), g)
def calc(a, n=6, g=0.07):
    for j in range(n): tick(a + j * 0.13, g, 2600 + 200 * (j % 3))
FX = dict(beeps=beeps, ring=ring, buzz=buzz, calc=calc, whoosh=whoosh, pop=pop, ding=ding, tick=tick, scratch=scratch, thud=thud, steps=steps, chime=chime, typing=typing, notif=notif,
          crunch=crunch, gulp=gulp, poof=poof, freeze=freeze, crickets=crickets, boing=boing, sad_trombone=sad_trombone, drumroll=drumroll, gasp=gasp)
mus = np.zeros(N)
for (name, a, b, g) in R.MUSIC():
    mus += bed(name) * fades(a, min(b, T), 0.3) * g
for row in R.SFX():
    FX[row[0]](*row[1:])
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
