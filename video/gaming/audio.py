import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(11)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('rr', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
def pew(at_, g=0.05):
    t2 = env_t(0.12); P_(at_, np.sign(np.sin(2 * np.pi * np.cumsum(1800 * np.exp(-t2 * 25) + 300) / SR)) * np.exp(-t2 * 20), g)
def boom(at_, g=0.12):
    t2 = env_t(0.4); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(30) / 30, 'same') * np.exp(-t2 * 9) * 3, g)
def blip(at_, f, d=0.1, g=0.06):
    t2 = env_t(d); P_(at_, np.sign(np.sin(2 * np.pi * f * t2)) * np.exp(-t2 * 8), g)
def clicks(a, b, rate=14, g=0.05):
    for j in range(int((b - a) * rate)):
        t2 = env_t(0.015); P_(a + j / rate + rng.uniform(0, 0.02), rng.standard_normal(len(t2)) * np.exp(-t2 * 300), g)
# chiptune game loop
chip_ = np.zeros(N); bc = 60 / 150
for bar in range(int(T / (4 * bc)) + 1):
    for q, m in enumerate([69, 72, 76, 72, 67, 71, 74, 71]):
        t2 = env_t(0.14); put(chip_, (bar * 4 + q * 0.5) * bc, np.sign(np.sin(2 * np.pi * note(m) * t2)) * np.exp(-t2 * 10), 0.4)
    for q in range(4):
        t2 = env_t(0.15); put(chip_, (bar * 4 + q) * bc, np.sin(2 * np.pi * (60 + 70 * np.exp(-t2 * 30)) * t2) * np.exp(-t2 * 12), 0.8)
chip_ /= np.abs(chip_).max()
PA, VI, TK = R.PAUSE, R.VICT, R.TAKE
mus = chip_ * fades(0, PA, 0.1) * 0.55 + rom * fades(PA + 0.6, VI, 0.4) * 0.55 + chip_ * fades(VI + 1.6, S(26) - 0.6, 0.2) * 0.5 + chip_ * fades(TK[1], T, 0.2) * 0.6
mus[int(R.SHOCK[0] * SR):int((S(4) + 0.6) * SR)] *= 0.2
# gameplay sfx
tt_ = 0.2
while tt_ < PA:
    pew(tt_, 0.035); tt_ += 0.18 + 0.1 * rng.random()
for j in range(int(PA / 2.1)): boom(1.0 + j * 2.1, 0.06)
clicks(0.0, PA, 10, 0.03)
for j in range(3): pop(R.ENTER[0] + j * 0.4, 0.04)
whoosh(R.SCREEN[0], 0.2, 0.3); pop(R.SCREEN[0] + 0.05, 0.15); thud(R.SCREEN[0] + 0.5, 0.25, 90)
whoosh(R.SHOCK[0], 0.3, 0.5); thud(S(4), 0.5, 60)
pop(R.CHART[0], 0.15); whoosh(R.FLASH[0], 0.25, 0.3); chime(R.FLASH[0] + 0.1, 0.04)
whoosh(R.VS[0], 0.3, 0.5); thud(R.VS[0] + 0.3, 0.5, 55); boom(R.VS[0] + 0.3, 0.15)
for j in range(3): tick(R.LOOKTV[0] + j * 0.2, 0.07, 1300)
thud(S(18), 0.35, 80); clicks(S(19), PA, 22, 0.05)
for j in range(2): pop(S(20) + 0.4 + j * 0.3, 0.05)                                                 # her steps
blip(PA, 880, 0.08, 0.08); blip(PA + 0.09, 660, 0.12, 0.08)                                        # pause blip
for j in range(5): pop(R.SIT[0] + 0.1 + j * 0.12, 0.04)
chime(R.SIT[1], 0.06)
for j, m in enumerate((72, 76, 79, 84, 88)): blip(VI + j * 0.11, note(m), 0.14 if j < 4 else 0.5, 0.08)   # victory fanfare
boom(VI, 0.12)
clicks(VI + 0.2, S(26), 30, 0.07); clicks(S(27), TK[0], 30, 0.07)
t2 = env_t(1.0); P_(S(26) - 0.6, np.sin(2 * np.pi * 50 * t2) * np.minimum(1, t2 * 3), 0.15)
whoosh(TK[0] + 0.1, 0.25, 0.4); pop(TK[0] + 0.3, 0.15)
tt_ = TK[1]
while tt_ < T - 0.5:
    boom(tt_, 0.08); tt_ += 0.5 + 0.3 * rng.random()
for j in range(5): blip(TK[1] + j * 0.9, note(76 - j * 3), 0.3, 0.06)                              # rank down tones
clicks(TK[1], T - 0.4, 18, 0.05)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.35 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
