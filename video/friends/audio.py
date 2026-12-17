import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(11)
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
    if L > 0 and i >= 0: buf[i:i + L] += (sig[:L] * g).astype(buf.dtype)
def fades(a, b, f=0.25):
    g = np.zeros(N); i, j = int(a * SR), min(N, int(b * SR)); g[i:j] = 1; k = int(f * SR)
    g[i:i + k] *= np.linspace(0, 1, len(g[i:i + k])); g[max(i, j - k):j] *= np.linspace(1, 0, len(g[max(i, j - k):j])); return g
def ep(m, d):  # electric-piano-ish tone
    t = env_t(d); f = note(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.15 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 9)) * np.exp(-t * 2.2) * np.minimum(1, t * 200)
# 1) sweet/curious: light plucked ukulele-ish bounce (C - Am - F - G)
sw = np.zeros(N); b1 = 60 / 104; cache = {}
prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
for bar in range(int(T / (4 * b1)) + 1):
    ch = prog[bar % 4]
    for q, idx in enumerate([0, 1, 2, 1, 0, 2, 1, 2]):
        m = ch[idx] + 12
        if m not in cache: cache[m] = pluck(note(m), 0.45, 0.993)
        put(sw, (bar * 4 + q * 0.5) * b1, cache[m], 0.55)
    t2 = env_t(0.4); put(sw, bar * 4 * b1, np.sin(2 * np.pi * note(ch[0] - 24) * t2) * np.exp(-t2 * 5), 0.6)
sw /= np.abs(sw).max()
# 2) romantic EP chords (Fmaj7 - Em7 - Dm7 - Cmaj7)
rom = np.zeros(N); b2 = 60 / 72
prog2 = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
for bar in range(int(T / (4 * b2)) + 1):
    for j, m in enumerate(prog2[bar % 4]):
        put(rom, bar * 4 * b2 + j * 0.12, ep(m, 4 * b2 + 0.5), 0.3)
        put(rom, (bar * 4 + 2) * b2 + j * 0.1, ep(m + 12, 1.5), 0.12)
rom /= np.abs(rom).max()
# 3) tension pizzicato (after the cooking line)
ten = np.zeros(N); b3 = 60 / 128; c3 = {}
for bar in range(int(T / (4 * b3)) + 1):
    for q, m in enumerate([45, 52, 45, 51, 45, 50, 45, 49]):
        if m not in c3: c3[m] = pluck(note(m), 0.3, 0.98)
        put(ten, (bar * 4 + q * 0.5) * b3, c3[m], 0.6 if q % 2 == 0 else 0.4)
ten /= np.abs(ten).max()
# 4) chase: fast comedic bass + hats
ch_ = np.zeros(N); b4 = 60 / 160
for bar in range(int(T / (4 * b4)) + 1):
    for q, m in enumerate([40, 47, 43, 47, 40, 47, 45, 44]):
        t2 = env_t(0.18); put(ch_, (bar * 4 + q * 0.5) * b4, np.sign(np.sin(2 * np.pi * note(m) * t2)) * np.exp(-t2 * 14), 0.3)
        t2 = env_t(0.04); put(ch_, (bar * 4 + q * 0.5 + 0.25) * b4, rng.standard_normal(len(t2)) * np.exp(-t2 * 90), 0.2)
ch_ /= np.abs(ch_).max()
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.2):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def tick(at_, g=0.08, f=2200):
    t2 = env_t(0.03); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 120), g)
def scratch(at_):
    tt2 = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt2))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt2)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt2 * 4), 0.4)
def thud(at_, g=0.6, f=70):
    t2 = env_t(0.35); P_(at_, np.sin(2 * np.pi * (f + 60 * np.exp(-t2 * 20)) * t2) * np.exp(-t2 * 12) + rng.standard_normal(len(t2)) * np.exp(-t2 * 40) * 0.3, g)
def steps(a, b, gap=0.2, g=0.16):
    for j in range(int((b - a) / gap)):
        t2 = env_t(0.08); P_(a + j * gap, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40) + rng.standard_normal(len(t2)) * np.exp(-t2 * 60) * 0.3, g)
def chime(at_, g=0.06):
    for j, m in enumerate((84, 88, 91)): ding(at_ + j * 0.06, g, note(m))
def blip(at_, f, d=0.1, g=0.06):
    t2 = env_t(d); P_(at_, np.sign(np.sin(2 * np.pi * f * t2)) * np.exp(-t2 * 8), g)
def heartbeat(at_, g=0.45):
    for k_, dl in ((0, 0), (1, 0.16)):
        t2 = env_t(0.18); P_(at_ + dl, np.sin(2 * np.pi * (55 - 10 * k_) * t2) * np.exp(-t2 * 22), g * (1 - 0.35 * k_))
def chatter(a, b, g=0.03):
    tt_ = a
    while tt_ < b:
        blip(tt_, rng.uniform(500, 900), 0.05, g); tt_ += 0.07 + 0.05 * rng.random()
def munch(a, b, g=0.1):
    for j in range(int((b - a) / 0.18)):
        t2 = env_t(0.08); P_(a + j * 0.18, rng.standard_normal(len(t2)) * np.exp(-t2 * 40), g)
CJ, CE, CR1, CR2, FP, TP, DR, PD = R.CARD_J, R.CARD_E, R.CARD_R1, R.CARD_R2, R.FOLDP, R.TYPEP, R.DRAMA, R.PDOWN
mus = sw * fades(0, S(8), 0.3) * 0.55 + ten * fades(S(8), S(16), 0.2) * 0.45 + ch_ * fades(S(16), S(23), 0.2) * 0.4 \
    + ten * fades(S(23), DR[0], 0.3) * 0.45
for j in range(4): chime(S(4) + 0.2 + j * 0.15, 0.04)
t2 = env_t(0.12); P_(PD[1] - 0.05, rng.standard_normal(len(t2)) * np.exp(-t2 * 30), 0.1); thud(PD[1], 0.2, 120)
for j in range(5): tick(S(7) + j * 0.07, 0.03, 900)                                                   # hand rub
for c_ in (CJ, CE, CR1, CR2): whoosh(c_[0], 0.25, 0.4)
chatter(CJ[0] + 0.2, CJ[1], 0.025)
for j in range(int((CJ[1] - CJ[0]) / 0.25)): tick(CJ[0] + 0.2 + j * 0.25, 0.04, 3000)               # cash register ticks
ding(CJ[0] + 1.2, 0.08, 1760); thud(CJ[0] + 1.2, 0.3, 80)
for j, m in enumerate((72, 76, 79, 76, 72, 74, 77, 74)): P_(CE[0] + 0.1 + j * 0.2, pluck(note(m), 0.25), 0.06)
thud(CE[0] + 1.0, 0.3, 80)
for j in range(4): chime(CR1[0] + 0.1 + j * 0.2, 0.05)
munch(CR2[0] + 0.1, CR2[1], 0.08); thud(CR2[0] + 0.6, 0.3, 80)
scratch(S(9) - 0.05); thud(S(11), 0.4, 70); pop(S(12), 0.1)
scratch(S(15) + 1.0); whoosh(FP[0], 0.3, 0.25); pop(FP[1] - 0.1, 0.1)
pop(S(19) + 0.2, 0.12); for_ = [pop(S(19) + 0.5 + j * 0.25, 0.06) for j in range(3)]
thud(S(22), 0.35, 60); pop(S(22) + 0.6, 0.12); thud(S(22) + 1.4, 0.45, 70)
whoosh(S(23) + 0.4, 0.25, 0.3); blip(S(23) + 0.4, 330, 0.3, 0.05)
for j in range(16): tick(S(25) + 0.3 + j * 0.09, 0.035, 2600)                                       # typing
for j in range(3): ding(S(25) + 0.4 + j * 0.9, 0.05, 1320 + j * 220)
for j in range(10): tick(TP[0] + j * 0.08, 0.03, 2600)
for j in range(3): heartbeat(DR[0] + 0.05 + j * 0.5, 0.45)
thud(S(28), 0.6, 50); scratch(S(28) + 0.05); chime(E(28) + 0.1, 0.05)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.35 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
