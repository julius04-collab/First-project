import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('sr', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
# awkward silence: sparse low plucks
aw = np.zeros(N); c9 = {}
for j in range(int(T / 1.2)):
    m = [45, 48, 43, 47][j % 4]
    if m not in c9: c9[m] = pluck(note(m), 0.9, 0.995)
    put(aw, j * 1.2, c9[m], 0.5)
aw /= np.abs(aw).max()
mus = aw * fades(0.0, S(6), 0.3) * 0.6 + lt * fades(S(6), S(11), 0.2) * 0.5 + ten * fades(S(11), S(17), 0.2) * 0.55 \
    + ten * fades(S(18) + 0.4, E(21), 0.2) * 0.6 + rom * fades(R.CLOSER[0], R.PULL[0], 0.3) * 0.8 + lt * fades(R.PULL[1], S(32), 0.3) * 0.5 \
    + ten * fades(S(32) + 0.4, R.SWING, 0.1) * 0.6
# --- SFX
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.25):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def buzz(at_, g=0.07):
    t2 = env_t(0.4); P_(at_, np.sign(np.sin(2 * np.pi * 110 * t2)) * np.exp(-t2 * 3), g)
def scratch(at_):
    tt = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt * 4), 0.4)
def thud(at_, g=0.5):
    t2 = env_t(0.6); P_(at_, np.sin(2 * np.pi * (60 + 60 * np.exp(-t2 * 10)) * t2) * np.exp(-t2 * 6), g)
# phone taps
for j in range(14):
    t2 = env_t(0.03); P_(0.3 + j * 0.37 + (j % 3) * 0.05, np.sin(2 * np.pi * 2400 * t2) * np.exp(-t2 * 150), 0.03)
t2 = env_t(1.2); P_(0.8, np.convolve(rng.standard_normal(len(t2)), np.ones(30) / 30, 'same') * np.sin(np.pi * t2 / 1.2) ** 2, 0.22)   # deep breath
# cricket chirps in the awkward pause
for j in range(4):
    t2 = env_t(0.12); P_(R.LOOKAWAY[0] + 0.1 + j * 0.2, np.sin(2 * np.pi * 4200 * t2) * (np.sin(2 * np.pi * 40 * t2) > 0) * np.sin(np.pi * t2 / 0.12), 0.03)
ding(S(6) + 0.3, 0.07, 1760); buzz(S(11) + 0.1)
for i in (13, 14, 15, 16): pop(S(i), 0.12)            # rapid-fire argument
ding(S(17) + 0.5, 0.07, 1760)
scratch(S(18) - 0.05); thud(S(17) + 1.2, 0.4)
scratch(S(21) - 0.05); thud(S(21) + 0.4, 0.4)
for j in range(3):
    t2 = env_t(0.12); P_(E(21) + 0.15 + j * 0.25, np.sin(2 * np.pi * 4200 * t2) * (np.sin(2 * np.pi * 40 * t2) > 0) * np.sin(np.pi * t2 / 0.12), 0.03)
for j, m in enumerate((84, 88, 91, 96)): ding(R.HUG[0] + 0.1 + j * 0.06, 0.06, note(m))
t2 = env_t(0.3); P_(R.PULL[0], np.convolve(rng.standard_normal(len(t2)), np.ones(6) / 6, 'same') * np.exp(-t2 * 10), 0.15)
mus[int(R.PULL[0] * SR):int((R.PULL[0] + 0.3) * SR)] *= 0.2
scratch(S(32) - 0.05)
whoosh(R.GRAB[0], 0.4, 0.3)
whoosh(R.SWING, 0.25, 0.5)
t2 = env_t(0.4); P_(R.SWING + 0.15, (np.convolve(rng.standard_normal(len(t2)), np.ones(20) / 20, 'same') * 4 + np.sin(2 * np.pi * 90 * t2)) * np.exp(-t2 * 12), 0.6)   # pillow BONK
mus[int((R.SWING + 0.1) * SR):] *= 0
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
