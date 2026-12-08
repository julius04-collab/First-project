import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('mt', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
# runway / fashion beat for the montage + pose
fb = np.zeros(N); bb = 60 / 124
for b in range(int(T / (4 * bb)) + 1):
    for q in range(4):
        t2 = env_t(0.18); put(fb, (b * 4 + q) * bb, np.sin(2 * np.pi * (50 + 80 * np.exp(-t2 * 25)) * t2) * np.exp(-t2 * 10), 0.9)
        t2 = env_t(0.05); put(fb, (b * 4 + q + 0.5) * bb, rng.standard_normal(len(t2)) * np.exp(-t2 * 70), 0.25)
    for q, m in enumerate([57, 57, 60, 55]):
        t2 = env_t(0.22); put(fb, (b * 4 + q + 0.75) * bb, np.sign(np.sin(2 * np.pi * note(m) * t2)) * np.exp(-t2 * 9), 0.12)
fb /= np.abs(fb).max()
dr = np.zeros(N); tt = np.arange(N) / SR
dr += (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt + 0.3 * np.sin(2 * np.pi * 0.5 * tt))) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.2 * tt))
dr /= np.abs(dr).max()
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.2):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def tick(at_, g=0.06, f=2000):
    t2 = env_t(0.03); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 120), g)
def scratch(at_):
    tt2 = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt2))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt2)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt2 * 4), 0.4)
def thud(at_, g=0.6, f=70):
    t2 = env_t(0.35); P_(at_, np.sin(2 * np.pi * (f + 60 * np.exp(-t2 * 20)) * t2) * np.exp(-t2 * 12) + rng.standard_normal(len(t2)) * np.exp(-t2 * 40) * 0.3, g)
def steps(a, b, gap=0.2, g=0.16):
    for j in range(int((b - a) / gap)):
        t2 = env_t(0.08); P_(a + j * gap, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40), g)
mus = rom * fades(0.0, S(3), 0.3) * 0.6 + ten * fades(S(3), S(12), 0.2) * 0.45 + fb * fades(S(12), R.STAND[0], 0.2) * 0.55 \
    + lt * fades(R.SITBACK[1], S(25), 0.3) * 0.5 + fb * fades(R.UPT, T, 0.15) * 0.6
def chime(at_, g=0.06):
    for j, m in enumerate((84, 88, 91)): ding(at_ + j * 0.06, g, note(m))
# dreamy sighs: crush hearts
for a in (0.4, 1.4, S(14) + 0.3, S(25) + 0.3): chime(a, 0.05)
whoosh(R.INS_A[0], 0.25, 0.35); pop(R.INS_A[0] + 0.1, 0.15)
for j in range(4): ding(S(4) + 0.4 + j * 0.3, 0.06, 2637)                                       # smile sparkle
ding(S(5) + 0.35, 0.07, 700); ding(S(5) + 0.5, 0.06, 620)                                         # his sparkle fizzles (off-key)
t2 = env_t(0.4); P_(R.INS_A[1], np.sign(np.sin(2 * np.pi * 150 * t2)) * np.exp(-t2 * 5), 0.06)   # buzzer
for (a, m, d) in R.SCORE: pop(a, 0.14)
whoosh(S(11) + 0.1, 0.25, 0.3); pop(S(11) + 0.2, 0.15)
scratch(S(12) - 0.05)
# fake-cry: melodramatic violin with heavy vibrato
mel = [(76, 0.5), (74, 0.5), (72, 0.6), (71, 0.9), (69, 1.2)]
a_ = R.CRY[0] - 0.1
for m, d in mel:
    t2 = env_t(d); f = note(m) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t2))
    sig = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in (1, 2, 3, 4)) * np.minimum(1, t2 * 8) * np.exp(-t2 * 0.8)
    P_(a_, sig, 0.05); a_ += d
steps(R.STAND[0], R.STAND[1], 0.15, 0.12)
mus[int(R.ZOOM * R.SR if hasattr(R, 'SR') else R.ZOOM * SR):int(R.SITBACK[0] * SR)] *= 0.0
scratch(R.ZOOM - 0.05); thud(R.ZOOM + 0.05, 0.5, 70)
for j in range(3): tick(R.ZOOM + 0.25 + j * 0.25, 0.06, 1500)
thud(R.SITBACK[1] - 0.05, 0.25, 100)
t2 = env_t(0.6); P_(S(24) + 0.1, sum(np.sin(2 * np.pi * note(m) * t2) for m in (72, 76, 79)) * np.exp(-t2 * 4), 0.04)   # proud chord
whoosh(R.INS_B[0], 0.25, 0.35); pop(R.INS_B[0] + 0.1, 0.15)
whoosh(R.SNATCH[0] + 0.05, 0.25, 0.5); pop(R.SNATCH[0] + 0.2, 0.25); thud(R.SNATCH[0] + 0.22, 0.25, 140)
for j, m in enumerate((72, 76, 79, 84)): ding(R.UPT + 0.2 + j * 0.08, 0.08, note(m))              # victory fanfare
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
