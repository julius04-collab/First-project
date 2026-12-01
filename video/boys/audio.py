import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('bn', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
# upbeat "game night" groove
gm = np.zeros(N); b9 = 60 / 120
for b in range(int(T / (4 * b9)) + 1):
    for q in range(8):
        t2 = env_t(0.12); put(gm, (b * 4 + q * 0.5) * b9, np.sin(2 * np.pi * (60 + 70 * np.exp(-t2 * 30)) * t2) * np.exp(-t2 * 14), 0.7 if q % 4 == 0 else 0.25)
    for q, m in enumerate([48, 48, 55, 53]):
        t2 = env_t(0.4); put(gm, (b * 4 + q) * b9, np.sign(np.sin(2 * np.pi * note(m) * t2)) * np.exp(-t2 * 6), 0.12)
gm /= np.abs(gm).max()
mus = gm * fades(0.0, S(1), 0.2) * 0.5 + lt * fades(S(1), R.BELL, 0.3) * 0.45 + gm * fades(R.FENTER[0], S(9), 0.2) * 0.5 \
    + lt * fades(S(9), E(14) + 0.1, 0.3) * 0.55 + ten * fades(E(14) + 0.1, R.SMILE[0], 0.3) * 0.5 + lt * fades(R.SMILE[0], R.FROWN, 0.1) * 0.6 \
    + ten * fades(R.FROWN + 0.6, T, 0.3) * 0.5
# --- SFX
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.25):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def steps(a, b, gap=0.2, g=0.2):
    for j in range(int((b - a) / gap)):
        t2 = env_t(0.08); P_(a + j * gap, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40), g)
def scratch(at_):
    tt = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt * 4), 0.4)
# game blips at the start
for j in range(10): t2 = env_t(0.06); P_(0.05 + j * 0.03 * (j % 3 + 1), np.sign(np.sin(2 * np.pi * (600 + 200 * (j % 4)) * t2)) * np.exp(-t2 * 30), 0.03)
# phone ring
for j in range(2):
    t2 = env_t(0.35); P_(R.RING - 0.3 + j * 0.45 - 0.4 if False else 0.0 + j * 0.42, (np.sin(2 * np.pi * 1400 * t2) + np.sin(2 * np.pi * 1800 * t2)) * (np.sin(2 * np.pi * 20 * t2) > 0) * 0.5, 0.06)
steps(*R.HENTER)
scratch(S(3) - 0.05)
# doorbell ding-dong
t2 = env_t(0.6); P_(R.BELL, np.sin(2 * np.pi * 784 * t2) * np.exp(-t2 * 4), 0.15)
t2 = env_t(0.9); P_(R.BELL + 0.35, np.sin(2 * np.pi * 622 * t2) * np.exp(-t2 * 3), 0.15)
steps(R.FENTER[0], R.FENTER[1] + 0.5, 0.13, 0.15)
# each chore handed over: whoosh + pop
for a, b in R.GIVE: whoosh(a + 0.3, 0.35, 0.25); pop(b - 0.25, 0.22)
ding(E(14) + 0.15, 0.07, 660); ding(E(14) + 0.3, 0.07, 520)   # 'cleaning night' downer
scratch(S(17) - 0.05)
steps(*R.ASIDE)
# cleaning sounds loop (sweep swish / mop squeak) from CLEAN on, quieter during dialogue
cl = np.zeros(N)
for j in range(int((T - R.CLEAN) / 0.5)):
    t2 = env_t(0.25); put(cl, R.CLEAN + j * 0.5, np.convolve(rng.standard_normal(len(t2)), np.ones(5) / 5, 'same') * np.sin(np.pi * t2 / 0.25), 0.5)
    if j % 3 == 0:
        t2 = env_t(0.12); put(cl, R.CLEAN + j * 0.5 + 0.25, np.sin(2 * np.pi * np.cumsum(1500 + 800 * t2 / 0.12) / SR) * np.sin(np.pi * t2 / 0.12), 0.25)
out += (cl * 0.05).astype(np.float32)
# dinner: happy sparkle, then the smiles disappear (record stop)
for j, m in enumerate((84, 88, 91, 96)): ding(R.SMILE[0] + j * 0.06, 0.06, note(m))
scratch(R.FROWN - 0.05)
whoosh(R.MOPGIVE[0], 0.4, 0.3); pop(R.MOPGIVE[1], 0.25)
scratch(S(29) - 0.05)
for j, (m, d_) in enumerate([(58, 0.3), (57, 0.3), (56, 0.3), (55, 0.9)]):
    t2 = env_t(d_); s_ = np.sin(2 * np.pi * note(m) * t2) + 0.4 * np.sign(np.sin(2 * np.pi * note(m) * t2))
    P_(E(30) + 0.1 + j * 0.25, s_ * np.minimum(1, t2 * 30) * np.exp(-t2 * 2), 0.06)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
