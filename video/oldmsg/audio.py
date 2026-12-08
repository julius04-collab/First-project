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
mus = lt * fades(0.0, S(0) + 0.5, 0.3) * 0.5 + ten * fades(S(0) + 0.5, E(17), 0.2) * 0.42 + dr * fades(R.STARE[0], S(18), 0.1) * 0.8 \
    + lt * fades(S(18), S(19), 0.2) * 0.4 + ten * fades(S(20), S(23) + 0.6, 0.2) * 0.42 + ten * fades(S(24), R.LOOK[0], 0.2) * 0.45
for j in range(int(S(0) / 0.6)): tick(0.2 + j * 0.6, 0.03, 3200)          # scroll taps
# punch zooms on names
for i in (1, 3, 9, 15):
    whoosh(S(i) - 0.12, 0.18, 0.35); t2 = env_t(0.15); P_(S(i), np.sin(2 * np.pi * (180 - 80 * t2 / 0.15) * t2) * np.exp(-t2 * 20), 0.35)
for a in (R.INS_A[0], R.INS_B[0], R.INS_C[0], R.INS_D[0]): whoosh(a - 0.1, 0.3, 0.35)
for k_, (a, offs) in enumerate(((R.INS_A[0], (0.2, 0.5, 0.8, 1.3)), (R.INS_B[0], (0.2, 0.5, 0.8, 1.2)), (R.INS_C[0], (0.2, 0.5, 0.8, 1.1)), (R.INS_D[0], (0.3,)))):
    for o in offs: pop(a + o, 0.12)
for (a, f_) in ((R.INS_A[0] + 1.0, 120), (S(11) + 0.3, 120), (R.INS_C[0] + 0.8, 120), (R.INS_D[0] + 1.2, 110)):
    t2 = env_t(0.35); P_(a, np.sign(np.sin(2 * np.pi * f_ * t2)) * np.exp(-t2 * 6), 0.05)
pop(S(7) + 0.4); pop(S(13) + 0.2)
# deadly stare: sting
for j, m in enumerate((40, 39, 38)):
    t2 = env_t(0.5); P_(R.STARE[0] + j * 0.3, np.sin(2 * np.pi * note(m) * t2) * np.exp(-t2 * 4), 0.25)
# dramatic pause
mus[int(R.DRAMA[0] * SR):int(S(20) * SR)] *= 0.0
for j in range(int((S(20) - R.DRAMA[0]) / 0.5)): tick(R.DRAMA[0] + 0.15 + j * 0.5, 0.08, 2000 if j % 2 else 1600)
t2 = env_t(1.2); P_(R.DRAMA[0], np.sin(2 * np.pi * (70 + 15 * t2) * t2) * np.minimum(1, t2 * 2), 0.14)
# silence after "6 months"
mus[int(R.SILENT[0] * SR):int(S(24) * SR)] *= 0.0
for j in range(int((S(24) - R.SILENT[0]) / 0.35)):
    t2 = env_t(0.12); P_(R.SILENT[0] + 0.1 + j * 0.35, np.sin(2 * np.pi * 4200 * t2) * (np.sin(2 * np.pi * 40 * t2) > 0) * np.exp(-t2 * 10), 0.03)
t2 = env_t(0.8); P_(R.SILENT[0] + 0.3, np.sin(2 * np.pi * np.cumsum(600 - 300 * t2) / SR) * np.exp(-t2 * 2), 0.04)   # wilt slide
# defeated ending + delete dialog
for j, (m, d_) in enumerate([(58, 0.3), (57, 0.3), (56, 0.3), (55, 1.0)]):
    t2 = env_t(d_); s_ = np.sin(2 * np.pi * note(m) * t2) + 0.4 * np.sign(np.sin(2 * np.pi * note(m) * t2))
    P_(E(26) + 0.05 + j * 0.25, s_ * np.minimum(1, t2 * 30) * np.exp(-t2 * 2), 0.05)
pop(R.DELETE, 0.2); tick(R.DELETE + 0.7, 0.12, 1500)
for j in range(12): tick(R.DELETE + 0.9 + j * 0.12, 0.025, 2600)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
