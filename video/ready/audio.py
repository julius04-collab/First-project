import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('rd', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
    if L > 0: buf[i:i + L] += (sig[:L] * g).astype(buf.dtype)
def fades(a, b, f=0.25):
    g = np.zeros(N); i, j = int(a * SR), int(b * SR); g[i:j] = 1; k = int(f * SR)
    g[i:i + k] *= np.linspace(0, 1, len(g[i:i + k])); g[max(i, j - k):j] *= np.linspace(1, 0, len(g[max(i, j - k):j])); return g
# 1) soft romantic: slow arpeggiated Rhodes-ish sines (Fmaj7 - Em7 - Dm7 - Cmaj7)
rom = np.zeros(N); beat = 60 / 76
prog = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
for b in range(int(T / (4 * beat)) + 1):
    ch = prog[b % 4]
    for q in range(8):
        m = ch[[0, 1, 2, 3, 2, 1, 2, 3][q]] + 12
        tt = env_t(1.2); s = (np.sin(2 * np.pi * note(m) * tt) + 0.3 * np.sin(4 * np.pi * note(m) * tt)) * np.exp(-tt * 3)
        put(rom, (b * 4 + q * 0.5) * beat, s, 0.3)
    tt = env_t(4 * beat); put(rom, b * 4 * beat, np.sin(2 * np.pi * note(ch[0] - 12) * tt) * np.exp(-tt * 0.8), 0.35)
rom /= np.abs(rom).max()
# 2) tension comedy: staccato pizzicato in minor, faster
ten = np.zeros(N); beat2 = 60 / 124; cache = {}
pat = [45, 52, 45, 51, 45, 50, 45, 49]
for b in range(int(T / (8 * 0.5 * beat2)) + 1):
    for q, m in enumerate(pat):
        if m not in cache: cache[m] = pluck(note(m), 0.3, 0.98)
        put(ten, (b * 8 + q) * 0.5 * beat2, cache[m], 0.6 if q % 2 == 0 else 0.4)
    for q in range(4):
        tt = env_t(0.06); n = rng.standard_normal(len(tt)); put(ten, (b * 4 + q) * beat2 + beat2 * 0.5, n * np.exp(-tt * 60), 0.12)
ten /= np.abs(ten).max()
# waiting music: lazy elevator jazz (original)
jz = np.zeros(N); b9 = 60 / 88; c6 = {}
chords = [[50, 53, 57, 60], [55, 59, 62, 65], [48, 52, 55, 59], [45, 48, 52, 55]]
for b in range(int(T / (4 * b9)) + 1):
    ch = chords[b % 4]
    tt = env_t(2 * b9); put(jz, b * 4 * b9, sum(np.sin(2 * np.pi * note(m + 12) * tt) for m in ch) * np.exp(-tt * 1.2), 0.08)
    tt = env_t(2 * b9); put(jz, (b * 4 + 2) * b9, sum(np.sin(2 * np.pi * note(m + 12) * tt) for m in ch) * np.exp(-tt * 1.2), 0.06)
    for q in range(4):
        m = ch[0] - 12 + [0, 7, 5, 7][q]
        if m not in c6: c6[m] = pluck(note(m), 0.6, 0.99)
        put(jz, (b * 4 + q) * b9, c6[m], 0.4)
        t2 = env_t(0.05); put(jz, (b * 4 + q + 0.5) * b9, rng.standard_normal(len(t2)) * np.exp(-t2 * 80), 0.08)
jz /= np.abs(jz).max()
lt = np.zeros(N); b7 = 60 / 100; c5 = {}
for b in range(int(T / (4 * b7)) + 1):
    for q, m in enumerate([55, 62, 59, 62, 57, 64, 60, 64]):
        if m not in c5: c5[m] = pluck(note(m), 0.5, 0.992)
        put(lt, (b * 4 + q * 0.5) * b7, c5[m], 0.5)
lt /= np.abs(lt).max()
mus = jz * fades(0.0, R.GRAB, 0.2) * 0.8 + ten * fades(R.GRAB, T, 0.05) * 0.9
mus *= 1 - 0.7 * (fades(R.CARD1[0], R.CARD1[1], 0.05) + fades(R.CARD2[0], R.CARD2[1], 0.05) + fades(R.CARD3[0], R.CARD3[1], 0.05))
# --- SFX
def P_(at_, sig, g): put(out, at_, sig, g)
# ticking clock at the start and over each "later" card (fast-forward ticks)
for j in range(int(S(0) / 0.5) + 3):
    t2 = env_t(0.02); P_(0.1 + j * 0.5, np.sin(2 * np.pi * (2400 if j % 2 else 1800) * t2) * np.exp(-t2 * 150), 0.1)
for (a, b) in (R.CARD1, R.CARD2, R.CARD3):
    for j in range(int((b - a) / 0.07)):
        t2 = env_t(0.02); P_(a + j * 0.07, np.sin(2 * np.pi * (2600 if j % 2 else 2000) * t2) * np.exp(-t2 * 150), 0.1)
    t2 = env_t(0.4); P_(a, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / 0.4) ** 2, 0.35)
# big sigh as he sits
t2 = env_t(0.9); P_(R.SIT[0], np.convolve(rng.standard_normal(len(t2)), np.ones(40) / 40, 'same') * 3 * np.sin(np.pi * t2 / 0.9), 0.12)
# sparkle when she reappears
for t0 in (S(8) - 0.3, S(13) - 0.3, S(18) - 0.3):
    for j in range(5):
        t2 = env_t(0.4); P_(t0 + j * 0.06, np.sin(2 * np.pi * note(84 + [0, 4, 7, 12, 16][j]) * t2) * np.exp(-t2 * 9), 0.05)
# door creak, perfume spritz
t2 = env_t(0.6); P_(R.DOOR, np.sin(2 * np.pi * np.cumsum(400 + 300 * np.sin(2 * np.pi * 3 * t2)) / SR) * (np.sin(2 * np.pi * 35 * t2) > 0) * np.sin(np.pi * t2 / 0.6), 0.05)
for j in range(2):
    t2 = env_t(0.15); P_(S(18) - 0.6 + j * 0.2, np.convolve(rng.standard_normal(len(t2)), np.ones(2) / 2, 'same') * np.exp(-t2 * 15), 0.15)
# beard reveal: old-man "boing" + cricket
t2 = env_t(0.6); P_(R.BEARD[0] + 0.1, np.sin(2 * np.pi * np.cumsum(300 - 150 * t2) / SR) * np.exp(-t2 * 3), 0.12)
a_, b_ = R.BEARD[0] + 0.2, R.BEARD[1] - 0.6; tt = np.arange(int(max(0.1, b_ - a_) * SR)) / SR
P_(a_, np.sin(2 * np.pi * 4700 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0.3) * ((tt % 0.55) < 0.18), 0.03)
t2 = env_t(0.4); P_(S(18), np.convolve(rng.standard_normal(len(t2)), np.ones(20) / 20, 'same') * 4 * np.exp(-t2 * 6), 0.2)
# record scratch on "bathroom"
tt = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt))
P_(E(20) + 0.05, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt * 4), 0.4)
# pillow whoosh + running + door slam
t2 = env_t(0.3); P_(R.GRAB, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / 0.3) ** 2, 0.5)
for j in range(int((T - 0.6 - R.RUN0) / 0.08)):
    t2 = env_t(0.05); P_(R.RUN0 + j * 0.08, np.sin(2 * np.pi * (300 if j % 2 else 380) * t2) * np.exp(-t2 * 60), 0.25)
t2 = env_t(0.4); P_(T - 0.7, np.sin(2 * np.pi * (70 + 60 * np.exp(-t2 * 20)) * t2) * np.exp(-t2 * 9) * 0.7 + rng.standard_normal(len(t2)) * np.exp(-t2 * 25) * 0.25, 0.8)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
