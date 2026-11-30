import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('od', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
# cheeky "thinking" clock ticks
tk = np.zeros(N)
for j in range(int((R.THINK[1] - R.THINK[0]) / 0.25) + 1):
    t2 = env_t(0.04); put(tk, R.THINK[0] + j * 0.25, np.sin(2 * np.pi * (2000 if j % 2 else 1500) * t2) * np.exp(-t2 * 120), 0.6)
mus = lt * fades(0.0, R.EXIT[0], 0.3) * 0.6 + lt * fades(R.EXIT[0], R.BACK[1], 0.1) * 0.9 + lt * fades(S(4), S(11), 0.2) * 0.55 \
    + ten * fades(E(12) + 0.1, R.THINK[0], 0.3) * 0.6 + lt * fades(S(22), R.DROP[0], 0.3) * 0.55 + ten * fades(S(28), T, 0.2) * 0.5
# --- SFX
def P_(at_, sig, g): put(out, at_, sig, g)
out += (tk * 0.25).astype(np.float32)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.25):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def buzz(at_, g=0.07):
    t2 = env_t(0.4); P_(at_, np.sign(np.sin(2 * np.pi * 110 * t2)) * np.exp(-t2 * 3), g)
def rustle(at_, d=0.6, g=0.12):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(3) / 3, 'same') * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t2)) * np.sin(np.pi * t2 / d), g)
# ticks on the order card as he repeats it
d1 = R.D["segs"][1]["end"] - S(1)
for f in (0.12, 0.42, 0.62): ding(S(1) + f * d1, 0.06, 1760)
# footsteps out + door, footsteps back
for (a, b) in (R.EXIT, R.BACK):
    for j in range(int((b - a) / 0.2)):
        t2 = env_t(0.08); P_(a + j * 0.2, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40), 0.2)
t2 = env_t(0.25); P_(R.EXIT[1], np.sin(2 * np.pi * 80 * t2) * np.exp(-t2 * 18), 0.4)
t2 = env_t(0.25); P_(R.BACK[0] - 0.1, np.sin(2 * np.pi * 80 * t2) * np.exp(-t2 * 18), 0.4)
for j, m in enumerate((72, 76, 79)): ding(S(4) + j * 0.1, 0.05, note(m) * 2)       # delivery chime
whoosh(R.HAND[0], 0.4, 0.25); rustle(S(5), 1.2); rustle(S(9), 0.9)
# each wrong item: pop + buzzer
for i in (6, 10, 12): pop(S(i) + 0.05); buzz(S(i) + 0.35)
# record scratch on STRAWBERRY MILKSHAKE?! and SO YOU REMEMBERED?!
for at_ in (S(11) - 0.05, S(23) - 0.05):
    tt = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt * 4), 0.4)
t2 = env_t(0.3); P_(R.DOWN[1] - 0.1, np.sin(2 * np.pi * 70 * t2) * np.exp(-t2 * 14), 0.3)   # sets it down
t2 = env_t(0.6); P_(S(13) + 0.1, np.sin(2 * np.pi * (60 + 60 * np.exp(-t2 * 10)) * t2) * np.exp(-t2 * 6), 0.5)  # 0/3 stamp thud
d22 = R.D["segs"][22]["end"] - S(22)
for f in (0.0, 0.3, 0.62): ding(S(22) + f * d22, 0.06, 1760)
pop(S(24) + 0.1, 0.2); pop(S(27) + 0.5, 0.25)
# smile drops: sad trombone + record stop
mus[int(R.DROP[0] * SR):int(S(28) * SR)] *= 0
for j, (m, d_) in enumerate([(58, 0.3), (57, 0.3), (56, 0.3), (55, 0.9)]):
    t2 = env_t(d_); s_ = np.sin(2 * np.pi * note(m) * t2) + 0.4 * np.sign(np.sin(2 * np.pi * note(m) * t2))
    P_(R.DROP[0] + j * 0.25, s_ * np.minimum(1, t2 * 30) * np.exp(-t2 * 2), 0.06)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
