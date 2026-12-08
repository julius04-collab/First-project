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
spec = importlib.util.spec_from_file_location('mt', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
mus = lt * fades(0.0, R.EYES[0], 0.3) * 0.55 + dr * fades(R.EYES[0], S(6), 0.3) * 0.5 + lt * fades(S(6), R.HUGE[0], 0.3) * 0.5 \
    + fb * fades(S(9), R.GRAB[0], 0.2) * 0.55 + ten * fades(R.GRAB[0], S(17), 0.2) * 0.5 + lt * fades(S(17), R.DRAMA[0], 0.2) * 0.5 \
    + fb * fades(S(19), R.MOVE[0], 0.15) * 0.6 + ten * fades(R.MOVE[0], S(24), 0.2) * 0.5 + rom * fades(S(24), T, 0.2) * 0.6
def chomp(at_, g=0.35):
    t2 = env_t(0.18); n = np.convolve(rng.standard_normal(len(t2)), np.ones(3) / 3, 'same')
    P_(at_, (n * 0.7 + np.sin(2 * np.pi * 140 * t2)) * np.exp(-t2 * 22), g)
def chew(a, b, g=0.06):
    for j in range(int((b - a) / 0.25)):
        t2 = env_t(0.1); P_(a + j * 0.25, np.convolve(rng.standard_normal(len(t2)), np.ones(6) / 6, 'same') * np.exp(-t2 * 30), g)
def clink(at_, g=0.1):
    for f in (2400, 3700): ding(at_, g * 0.6, f)
# diner ambience: soft chatter-ish noise bed
amb = np.convolve(rng.standard_normal(N), np.ones(60) / 60, 'same') * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * np.arange(N) / SR))
out += (amb / np.abs(amb).max() * 0.02).astype(np.float32)
steps(0.0, 1.2, 0.22, 0.12)
steps(*R.W_LEAVE1, 0.2, 0.12)
steps(R.W_FOOD[0] - 0.4, R.W_FOOD[0] + 0.3, 0.2, 0.12); clink(R.W_FOOD[1] - 0.1, 0.14); thud(R.W_FOOD[1] - 0.05, 0.15, 160)
steps(*R.W_LEAVE2, 0.2, 0.12)
whoosh(R.BITE1[0] + 0.25, 0.2, 0.2); chomp(R.BITE1[0] + 0.45, 0.25); chew(R.BITE1[1], S(6) - 0.1)
for j in range(6): tick(R.EYES[0] + j * 0.5, 0.05, 1800)
t2 = env_t(1.4); P_(R.EYES[0] + 0.3, np.sin(2 * np.pi * (180 + 200 * t2) * t2) * np.minimum(1, t2 * 2) * np.exp(-t2), 0.05)   # "mmm" rising tone
whoosh(R.HUGE[0], 0.35, 0.45); chomp(R.HUGE[0] + 0.45, 0.6); thud(R.HUGE[0] + 0.45, 0.3, 90); chew(R.HUGE[0] + 0.6, S(9) + 1.0, 0.08)
scratch(S(9) - 0.05)
whoosh(R.PULL[0], 0.3, 0.35); t2 = env_t(0.3); P_(R.PULL[0] + 0.05, np.convolve(rng.standard_normal(len(t2)), np.ones(20) / 20, 'same') * np.sin(np.pi * t2 / 0.3), 0.2)   # plate scrape
whoosh(R.GRAB[0], 0.25, 0.35); pop(R.GRAB[0] + 0.3, 0.2)
t2 = env_t(0.4); P_(S(14) + 0.1, np.sign(np.sin(2 * np.pi * 150 * t2)) * np.exp(-t2 * 5), 0.06)      # buzzer
for j in range(5): tick(R.PUTBACK[0] + j * 0.22, 0.06, 1400 - j * 120)                                 # sloooow put back
pop(R.PUTBACK[1] - 0.1, 0.15)
steps(R.W_BACK[0], R.W_BACK[1], 0.2, 0.12)
for j, f_ in enumerate(R.ORDER): t_ = S(18) + (E(18) - S(18)) * f_[1]; tick(t_, 0.07, 2600); tick(t_ + 0.08, 0.05, 2200)   # pen scribbles
thud(E(18) + 0.05, 0.45, 80)                                                                            # stamp
scratch(E(18) + 0.05)
mus[int(R.DRAMA[0] * SR):int(S(19) * SR)] *= 0.0
for j in range(3): tick(R.DRAMA[0] + 0.4 + j * 0.35, 0.07, 1500)
t2 = env_t(0.4); P_(S(19), np.sin(2 * np.pi * note(40) * t2) * np.exp(-t2 * 4), 0.3)
steps(*R.W_LEAVE3, 0.2, 0.12)
whoosh(R.MOVE[0] + 0.1, 0.3, 0.35); steps(R.MOVE[0] + 0.3, R.MOVE[1] - 0.3, 0.2, 0.15); clink(R.MOVE[1] - 0.2, 0.08)
pop(S(24) + 0.05, 0.2); ding(S(24) + 0.2, 0.08, 1568); ding(S(24) + 0.35, 0.07, 2093)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
