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
def sizzle(a, b, g):
    n = int((b - a) * SR); x = np.convolve(rng.standard_normal(n), [1, -0.95], 'same')
    cr = (rng.random(n) < 0.002) * rng.standard_normal(n) * 4
    P_(a, (x * 0.4 + cr) * fades(0, b - a, 0.3)[:n] if False else (x * 0.4 + cr), g)
def alarm(a, b, g=0.13):
    tt = env_t(b - a); on = ((tt * 3) % 1 < 0.5).astype(float)
    P_(a, np.sign(np.sin(2 * np.pi * 3100 * tt)) * on * 0.6 + np.sin(2 * np.pi * 3100 * tt) * on * 0.4, g)
ALm = (R.ALARM[0], R.ALARM[1]); A2 = R.ALARM2
mus = sw * fades(0.0, R.SUS[0], 0.3) * 0.55 + sw * fades(S(4), R.FLIP[0], 0.3) * 0.45 \
    + rom * fades(R.FLIP[0], R.LAND, 0.2) * 0.7 + ten * fades(S(7), ALm[0], 0.2) * 0.45 \
    + ch_ * fades(ALm[0], R.TOWEL[1], 0.2) * 0.4 + ten * fades(S(14), R.TURN[0], 0.2) * 0.4 \
    + rom * fades(R.DIN, A2, 0.4) * 0.55 + ch_ * fades(A2, T, 0.1) * 0.5
# sizzle bed in the kitchen
sizzle(0.0, R.LATER[0], 0.02)
for j in range(3): pop(0.2 + j * 0.25, 0.05)                         # footsteps in
chime(S(1) + 0.2, 0.06)
# suspicious look: two ticks
tick(R.SUS[0] + 0.05, 0.08, 1500); tick(R.SUS[0] + 0.3, 0.08, 1200)
# flip: whoosh (slowed), heavenly choir-ish pad, splat
whoosh(R.FLIP[0], 0.6, 0.45)
t2 = env_t(R.LAND - R.FLIP[0]); P_(R.FLIP[0], sum(np.sin(2 * np.pi * note(m) * t2) for m in (64, 68, 71, 76)) * np.minimum(1, t2 * 2), 0.03)
thud(R.LAND, 0.55, 90); t2 = env_t(0.25); P_(R.LAND, rng.standard_normal(len(t2)) * np.exp(-t2 * 18), 0.3)
# countdown ticks + grab whoosh
for j in range(5): tick(S(7) + j * (R.PICK[1] - S(7)) / 5, 0.1, 1800)
whoosh(R.PICK[0] + 0.4, 0.25, 0.35)
# alarms
alarm(ALm[0], ALm[1], 0.12); alarm(A2, T - 0.35, 0.12)
whoosh(R.TOWEL[0] + 0.1, 0.2, 0.25); whoosh(R.TOWEL[0] + 0.45, 0.2, 0.25); whoosh(R.TOWEL[0] + 0.8, 0.2, 0.25)
# pan insert: sizzle sting + crackle
sizzle(R.LOOK[0], R.LOOK[1], 0.05); thud(R.LOOK[0] + 0.3, 0.3, 60)
thud(S(15) + 0.2, 0.4, 70)
ding(S(16) + 0.4, 0.06, 1760)
# slow turn: low drone
t2 = env_t(R.LATER[0] - R.TURN[0]); P_(R.TURN[0], np.sin(2 * np.pi * 55 * t2) * np.minimum(1, t2 * 2), 0.18)
mus[int(R.TURN[0] * SR):int(R.LATER[0] * SR)] *= 0.0
# later card: whoosh + chime
whoosh(R.LATER[0], 0.35, 0.5); chime(R.LATER[0] + 0.3, 0.06)
pop(R.DIN + 0.05, 0.15); pop(R.DIN + 0.15, 0.15)
pop(S(19) + 0.3, 0.16); ding(S(19) + 0.35, 0.07, 2093)                # delivered
scratch(S(20) - 0.05)
for j, m in enumerate((72, 76, 79, 84)): ding(S(23) + 0.3 + j * 0.08, 0.06, note(m))
thud(S(24), 0.4, 80)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.35 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
