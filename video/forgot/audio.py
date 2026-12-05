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
mus = ten * fades(0.0, E(3) + 0.2, 0.2) * 0.5 + lt * fades(R.TURNBACK, S(7), 0.2) * 0.0 + ten * fades(R.TURNBACK, E(9), 0.2) * 0.45 \
    + lt * fades(R.PACE[0], S(15), 0.2) * 0.4 + ten * fades(S(16), E(20) + 0.2, 0.2) * 0.4 + lt * fades(R.RETURN[0], S(21), 0.2) * 0.5 \
    + fb * fades(S(23), T, 0.15) * 0.6
# silent treatment: clock ticks + huff
for j in range(int((R.TURNBACK - R.TURN[0]) / 0.5)): tick(R.TURN[0] + 0.2 + j * 0.5, 0.07, 2000 if j % 2 else 1600)
for d in (0, 0.1):
    t2 = env_t(0.4); P_(R.TURN[0] + d, np.convolve(rng.standard_normal(len(t2)), np.ones(30) / 30, 'same') * np.exp(-t2 * 6), 0.4)
whoosh(R.TURN[0] - 0.05, 0.3, 0.3); whoosh(R.TURNBACK - 0.1, 0.25, 0.35)
# blank: crickets + loading blips
for j in range(int((S(8) - R.BLANK[0]) / 0.35)):
    t2 = env_t(0.12); P_(R.BLANK[0] + 0.1 + j * 0.35, np.sin(2 * np.pi * 4200 * t2) * (np.sin(2 * np.pi * 40 * t2) > 0) * np.exp(-t2 * 10), 0.03)
# thinking sound while pacing: soft wobbling hum + rewind squeal
t2 = env_t(R.PACE[1] - R.PACE[0]); P_(R.PACE[0], np.sin(2 * np.pi * (520 + 40 * np.sin(2 * np.pi * 1.5 * t2)) * t2) * 0.5 * np.minimum(1, t2 * 2) * np.minimum(1, (len(t2) / SR - t2) * 2), 0.03)
t2 = env_t(0.6); P_(S(10) - 0.15, np.sin(2 * np.pi * np.cumsum(1800 - 1400 * t2 / 0.6) / SR) * np.exp(-t2 * 3), 0.07)
steps(R.PACE[0], R.PACE[1], 0.42, 0.12)
pop(S(12) + 0.6); pop(S(14) + 0.2)
# long pause
mus[int(E(15) * SR):int(S(16) * SR)] *= 0.0
for j in range(int((S(16) - R.LONGP[0]) / 0.5)): tick(R.LONGP[0] + 0.1 + j * 0.5, 0.09, 2000 if j % 2 else 1600)
for j in range(int((S(16) - R.LONGP[0]) / 0.33)): tick(R.LONGP[0] + 0.25 + j * 0.33, 0.02, 4500)   # darting eyes
t2 = env_t(0.4); P_(S(16) + 0.2, np.sign(np.sin(2 * np.pi * 110 * t2)) * np.exp(-t2 * 6), 0.05)
for j in range(10): tick(S(18) + 0.4 + j * 0.15, 0.03, 2600)   # buffering
steps(R.LEAVE[0], R.LEAVE[1], 0.25, 0.14); steps(R.RETURN[0], R.RETURN[1], 0.25, 0.14)
# last slice reveal: sparkle sting
for j, m in enumerate((84, 88, 91, 96)): ding(S(21) + 0.1 + j * 0.06, 0.06, note(m))
t2 = env_t(0.5); P_(S(21) + 0.05, np.sin(2 * np.pi * 220 * t2) * np.exp(-t2 * 4), 0.15)
# realisation: lightbulb ding + whoosh flash
ding(R.REAL[0] + 0.02, 0.12, 1760); ding(R.REAL[0] + 0.1, 0.09, 2349)
whoosh(S(23) - 0.05, 0.3, 0.45); pop(S(23) + 0.15, 0.25)
# chomp
t2 = env_t(0.15); P_(R.BITE, np.convolve(rng.standard_normal(len(t2)), np.ones(3) / 3, 'same') * np.exp(-t2 * 25), 0.5)
for j in range(6):
    t2 = env_t(0.08); P_(R.BITE + 0.35 + j * 0.17, np.convolve(rng.standard_normal(len(t2)), np.ones(6) / 6, 'same') * np.exp(-t2 * 40), 0.18)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
