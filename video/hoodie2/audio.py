import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('h2', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
lt = np.zeros(N); b7 = 60 / 108; c5 = {}
for b in range(int(T / (4 * b7)) + 1):
    for q, m in enumerate([60, 67, 64, 67, 62, 69, 65, 69]):
        if m not in c5: c5[m] = pluck(note(m), 0.5, 0.992)
        put(lt, (b * 4 + q * 0.5) * b7, c5[m], 0.5)
lt /= np.abs(lt).max()
mus = lt * fades(0.0, S(10), 0.3) * 0.55 + ten * fades(S(10), R.RING[0], 0.2) * 0.5 + ten * fades(S(19), S(24), 0.2) * 0.5 \
    + lt * fades(S(24), S(29), 0.3) * 0.5 + ten * fades(S(29) + 0.3, R.SLAM, 0.2) * 0.55
# --- SFX
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.25):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def scratch(at_):
    tt = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt * 4), 0.4)
def steps(a, b, gap=0.2, g=0.18):
    for j in range(int((b - a) / gap)):
        t2 = env_t(0.08); P_(a + j * gap, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40), g)
def thud(at_, g=0.5):
    t2 = env_t(0.6); P_(at_, np.sin(2 * np.pi * (60 + 60 * np.exp(-t2 * 10)) * t2) * np.exp(-t2 * 6), g)
# wind gust + teeth chatter as he walks in cold
t2 = env_t(1.6); P_(0.0, np.convolve(rng.standard_normal(len(t2)), np.ones(40) / 40, 'same') * np.sin(np.pi * t2 / 1.6) * 4, 0.12)
steps(*R.ENTER)
for j in range(10): t2 = env_t(0.03); P_(S(6) + j * 0.09, rng.standard_normal(len(t2)) * np.exp(-t2 * 80), 0.07)
pop(S(3) + 0.5, 0.2); thud(S(5) + 0.05, 0.4)          # contract + IN EFFECT stamp
for j, m in enumerate((84, 88, 91, 96, 100)): ding(R.POSE[0] + 0.1 + j * 0.08, 0.05, note(m))
pop(S(15), 0.15)
# phone ringtone muffled inside the hoodie
mel = [76, 79, 84, 79, 76, 79, 84, 88]
for j in range(int((R.RING[1] - R.RING[0]) / 0.18)):
    m = mel[j % len(mel)]; t2 = env_t(0.16)
    P_(R.RING[0] + j * 0.18, np.sign(np.sin(2 * np.pi * note(m) * t2)) * np.exp(-t2 * 6), 0.035)
for j in range(int((R.RING[1] - R.RING[0]) / 0.6)):     # buzz
    t2 = env_t(0.35); P_(R.RING[0] + j * 0.6, np.sin(2 * np.pi * 150 * t2) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 25 * t2))), 0.05)
mus[int(R.FROZE[0] * SR):int(S(19) * SR)] *= 0
scratch(R.FROZE[0])
scratch(S(20) - 0.05)
t2 = env_t(1.0); P_(R.SIGH[0], np.convolve(rng.standard_normal(len(t2)), np.ones(30) / 30, 'same') * np.sin(np.pi * t2 / 1.0) ** 2, 0.25)
for j in range(2): t2 = env_t(0.05); P_(S(25) + 0.4 + j * 0.2, np.sin(2 * np.pi * 300 * t2) * np.exp(-t2 * 60), 0.2)   # head pats
whoosh(R.GETUP[0], 0.3, 0.2); steps(*R.WALK)
for j, m in enumerate((72, 76, 79)): ding(S(26) + j * 0.07, 0.05, note(m) * 2)
scratch(S(30) - 0.05)
t2 = env_t(0.2); P_(R.KISS[0] + 0.1, np.sin(2 * np.pi * np.cumsum(900 + 1500 * t2 / 0.2) / SR) * np.exp(-t2 * 10), 0.12)   # mwah
pop(R.KISS[1], 0.2)
steps(*R.EXIT)
t2 = env_t(0.7); P_(R.SLAM, (np.sin(2 * np.pi * (55 + 60 * np.exp(-t2 * 12)) * t2) + rng.standard_normal(len(t2)) * np.exp(-t2 * 25) * 0.7) * np.exp(-t2 * 6), 0.8)
mus[int(R.SLAM * SR):] *= 0
for j in range(6):
    t2 = env_t(0.12); P_(R.SLAM + 0.6 + j * 0.2, np.sin(2 * np.pi * 4200 * t2) * (np.sin(2 * np.pi * 40 * t2) > 0) * np.sin(np.pi * t2 / 0.12), 0.025)
for j, (m, d_) in enumerate([(58, 0.3), (57, 0.3), (56, 0.3), (55, 0.9)]):
    t2 = env_t(d_); s_ = np.sin(2 * np.pi * note(m) * t2) + 0.4 * np.sign(np.sin(2 * np.pi * note(m) * t2))
    P_(E(32) + 0.1 + j * 0.25, s_ * np.minimum(1, t2 * 30) * np.exp(-t2 * 2), 0.06)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
