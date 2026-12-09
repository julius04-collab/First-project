import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(11)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('rr', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
S, E = R.S, R.E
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
def ep(m, d):  # electric-piano-ish tone
    t = env_t(d); f = note(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.15 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 9)) * np.exp(-t * 2.2) * np.minimum(1, t * 200)
# 1) sweet/curious: light plucked ukulele-ish bounce (C - Am - F - G)
sw = np.zeros(N); b1 = 60 / 104; cache = {}
prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
for bar in range(int(T / (4 * b1)) + 1):
    ch = prog[bar % 4]
    for q, idx in enumerate([0, 1, 2, 1, 0, 2, 1, 2]):
        m = ch[idx] + 12
        if m not in cache: cache[m] = pluck(note(m), 0.45, 0.993)
        put(sw, (bar * 4 + q * 0.5) * b1, cache[m], 0.55)
    t2 = env_t(0.4); put(sw, bar * 4 * b1, np.sin(2 * np.pi * note(ch[0] - 24) * t2) * np.exp(-t2 * 5), 0.6)
sw /= np.abs(sw).max()
# 2) romantic EP chords (Fmaj7 - Em7 - Dm7 - Cmaj7)
rom = np.zeros(N); b2 = 60 / 72
prog2 = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
for bar in range(int(T / (4 * b2)) + 1):
    for j, m in enumerate(prog2[bar % 4]):
        put(rom, bar * 4 * b2 + j * 0.12, ep(m, 4 * b2 + 0.5), 0.3)
        put(rom, (bar * 4 + 2) * b2 + j * 0.1, ep(m + 12, 1.5), 0.12)
rom /= np.abs(rom).max()
# 3) tension pizzicato (after the cooking line)
ten = np.zeros(N); b3 = 60 / 128; c3 = {}
for bar in range(int(T / (4 * b3)) + 1):
    for q, m in enumerate([45, 52, 45, 51, 45, 50, 45, 49]):
        if m not in c3: c3[m] = pluck(note(m), 0.3, 0.98)
        put(ten, (bar * 4 + q * 0.5) * b3, c3[m], 0.6 if q % 2 == 0 else 0.4)
ten /= np.abs(ten).max()
# 4) chase: fast comedic bass + hats
ch_ = np.zeros(N); b4 = 60 / 160
for bar in range(int(T / (4 * b4)) + 1):
    for q, m in enumerate([40, 47, 43, 47, 40, 47, 45, 44]):
        t2 = env_t(0.18); put(ch_, (bar * 4 + q * 0.5) * b4, np.sign(np.sin(2 * np.pi * note(m) * t2)) * np.exp(-t2 * 14), 0.3)
        t2 = env_t(0.04); put(ch_, (bar * 4 + q * 0.5 + 0.25) * b4, rng.standard_normal(len(t2)) * np.exp(-t2 * 90), 0.2)
ch_ /= np.abs(ch_).max()
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.2):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def tick(at_, g=0.08, f=2200):
    t2 = env_t(0.03); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 120), g)
def scratch(at_):
    tt2 = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt2))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt2)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt2 * 4), 0.4)
def thud(at_, g=0.6, f=70):
    t2 = env_t(0.35); P_(at_, np.sin(2 * np.pi * (f + 60 * np.exp(-t2 * 20)) * t2) * np.exp(-t2 * 12) + rng.standard_normal(len(t2)) * np.exp(-t2 * 40) * 0.3, g)
def steps(a, b, gap=0.2, g=0.16):
    for j in range(int((b - a) / gap)):
        t2 = env_t(0.08); P_(a + j * gap, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40) + rng.standard_normal(len(t2)) * np.exp(-t2 * 60) * 0.3, g)
def chime(at_, g=0.06):
    for j, m in enumerate((84, 88, 91)): ding(at_ + j * 0.06, g, note(m))
def shutter(at_, g=0.3):
    t2 = env_t(0.09); n_ = rng.standard_normal(len(t2))
    P_(at_, n_ * np.exp(-t2 * 80) * 0.7, g); P_(at_ + 0.05, n_[:len(t2)] * np.exp(-t2 * 90) * 0.5, g * 0.8)
RA = R.RAPID
mus = sw * fades(0.0, RA[0], 0.3) * 0.55 + ch_ * fades(RA[0], RA[1], 0.1) * 0.6 + ten * fades(S(13), S(18), 0.2) * 0.45 \
    + sw * fades(S(18), R.LOOK3[0], 0.2) * 0.5 + rom * fades(S(24), T, 0.4) * 0.35
mus[int(R.LOOK3[0] * SR):int(S(21) * SR)] *= 0.0
for j, c in enumerate(R.CLICKS):
    shutter(c, 0.32 if not (RA[0] <= c < RA[1]) else 0.22)
for (a, b) in (R.LOOK1, R.LOOK2): whoosh(a, 0.2, 0.3); pop(a + 0.05, 0.15); t2 = env_t(0.4); P_(a + 0.35, np.sign(np.sin(2 * np.pi * 150 * t2)) * np.exp(-t2 * 5), 0.06)
whoosh(R.CROUCH[0], 0.25, 0.3); thud(R.CROUCH[0] + 0.3, 0.2, 110); whoosh(E(8) + 0.05, 0.2, 0.25)
for j in range(3): tick(S(11) + j * 0.15, 0.07, 1500 + j * 300)
scratch(S(13) - 0.05)
for (a, b) in [(R.LOOK3[0], R.LOOK3[1])]:
    whoosh(a, 0.25, 0.3)
    t2 = env_t(1.3); P_(a + 0.5, np.sin(2 * np.pi * 55 * t2) * np.minimum(1, t2 * 3), 0.15)
    for j in range(3): tick(a + 0.6 + j * 0.35, 0.08, 1200)
thud(S(23), 0.35, 80)
whoosh(E(24) - 0.6, 0.3, 0.3); pop(E(24) - 0.4, 0.15)
t2 = env_t(1.2); P_(S(25), np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t2 * 1.2)) / SR) * np.exp(-t2 * 1.5), 0.08)   # deflating whistle
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.35 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
