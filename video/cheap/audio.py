import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('cp', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
# restaurant jazz: walking bass + soft piano comps
jz = np.zeros(N); bj = 60 / 96; cj = {}
walk = [43, 47, 50, 52, 48, 52, 55, 53, 45, 48, 52, 50, 50, 54, 57, 55]
for b in range(int(T / bj) + 1):
    m = walk[b % len(walk)]
    if m not in cj: cj[m] = pluck(note(m), 0.6, 0.993)
    put(jz, b * bj, cj[m], 0.8)
    if b % 2 == 1:
        ch = [[55, 59, 62, 65], [60, 64, 67, 71], [57, 60, 64, 67], [62, 66, 69, 72]][(b // 4) % 4]
        tt = env_t(0.5)
        put(jz, b * bj + bj * 0.66, sum(np.sin(2 * np.pi * note(x) * tt) for x in ch) * np.exp(-tt * 6), 0.12)
    tt = env_t(0.05); put(jz, b * bj + bj * 0.66, rng.standard_normal(len(tt)) * np.exp(-tt * 80), 0.08)
jz /= np.abs(jz).max()
mus = jz * fades(0.0, R.FREEZE[0], 0.3) * 0.7 + ten * fades(S(27), T, 0.2) * 0.55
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
def clink(at_, g=0.06):
    for f_ in (2900, 4100): t2 = env_t(0.4); P_(at_, np.sin(2 * np.pi * f_ * t2) * np.exp(-t2 * 12), g)
def cash(at_, g=0.08):     # cash-register 'ka-ching'
    t2 = env_t(0.06); P_(at_, rng.standard_normal(len(t2)) * np.exp(-t2 * 60), g * 2)
    for f_ in (1760, 2640): t2 = env_t(0.6); P_(at_ + 0.07, np.sin(2 * np.pi * f_ * t2) * np.exp(-t2 * 6), g)
# restaurant murmur bed
mur = np.convolve(rng.standard_normal(N), np.ones(60) / 60, 'same') * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * np.arange(N) / SR))
out += (mur * fades(0.0, R.FREEZE[0], 0.5) * 0.05).astype(np.float32)
steps(*R.ENTER); t2 = env_t(0.25); P_(R.SITDOWN[1] - 0.1, np.sin(2 * np.pi * 80 * t2) * np.exp(-t2 * 16), 0.25)
whoosh(R.MENU[0], 0.3, 0.2)
cash(E(1) + 0.15); cash(E(1) + 0.4)
scratch(S(2) + 0.15)
steps(R.W_IN[0], R.W_IN[1], 0.22, 0.12)
clink(S(7) + 0.5)
steps(R.W_OUT[0], R.W_OUT[1], 0.22, 0.12)
steps(R.FOOD[0] - 0.6, R.FOOD[0] + 0.2, 0.22, 0.12); clink(R.FOOD[0] + 0.3, 0.05)
# sneaky bite: tiptoe pizzicato + gulp
for j, m in enumerate((67, 69, 71, 72, 74)):
    if 'c9' not in dir(): pass
    put(out, R.SNEAK[0] + j * 0.18, pluck(note(m), 0.2, 0.97) * 0.12, 1.0)
t2 = env_t(0.2); P_(R.SNEAK[0] + (R.SNEAK[1] - R.SNEAK[0]) * 0.55, np.sin(2 * np.pi * np.cumsum(300 - 600 * t2) / SR) * np.exp(-t2 * 12), 0.2)
scratch(S(16) - 0.05)
steps(R.BILL[0] - 0.6, R.BILL[0] + 0.2, 0.22, 0.12); cash(R.BILL[0] + 0.25, 0.1)
scratch(S(19) - 0.05)
for j in range(4):
    t2 = env_t(0.12); P_(R.STARE[0] + 0.1 + j * 0.2, np.sin(2 * np.pi * 4200 * t2) * (np.sin(2 * np.pi * 40 * t2) > 0) * np.sin(np.pi * t2 / 0.12), 0.03)
steps(*R.WALKOUT)
pop(R.PHONE[0], 0.2); ding(R.PHONE[0] + 0.1, 0.07, 1760)
# FREEZE: everything stops + icy shimmer
mus[int(R.FREEZE[0] * SR):int(S(27) * SR)] *= 0
for j, f_ in enumerate((2093, 2637, 3136, 4186)): ding(R.FREEZE[0] + j * 0.07, 0.04, f_)
t2 = env_t(0.4); P_(R.FREEZE[0], np.sin(2 * np.pi * 1200 * t2) * np.exp(-t2 * 4) * np.sin(2 * np.pi * 30 * t2), 0.03)
scratch(S(27) - 0.05)
# the drag: shoe squeaks + scrape
for j in range(8):
    t2 = env_t(0.12); P_(R.DRAG + 0.2 + j * 0.45, np.sin(2 * np.pi * np.cumsum(1800 + 900 * np.sin(np.pi * t2 / 0.12)) / SR) * np.sin(np.pi * t2 / 0.12), 0.05)
t2 = env_t(T - R.DRAG); P_(R.DRAG, np.convolve(rng.standard_normal(len(t2)), np.ones(12) / 12, 'same') * 0.6, 0.06)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
