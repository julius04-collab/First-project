import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('hd', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
    for q in range(8):
        m = ch[[0, 1, 2, 3, 2, 1, 2, 3][q]] + 12
        tt = env_t(1.2); s = (np.sin(2 * np.pi * note(m) * tt) + 0.3 * np.sin(4 * np.pi * note(m) * tt)) * np.exp(-tt * 3)
        put(rom, (b * 4 + q * 0.5) * beat, s, 0.3)
    tt = env_t(4 * beat); put(rom, b * 4 * beat, np.sin(2 * np.pi * note(ch[0] - 12) * tt) * np.exp(-tt * 0.8), 0.35)
rom /= np.abs(rom).max()
# 2) tension comedy: staccato pizzicato in minor, faster
ten = np.zeros(N); beat2 = 60 / 124; cache = {}
pat = [45, 52, 45, 51, 45, 50, 45, 49]
# light bouncy pluck loop
lt = np.zeros(N); b7 = 60 / 104; c5 = {}
for b in range(int(T / (4 * b7)) + 1):
    for q, m in enumerate([60, 67, 64, 67, 62, 69, 65, 69]):
        if m not in c5: c5[m] = pluck(note(m), 0.5, 0.992)
        put(lt, (b * 4 + q * 0.5) * b7, c5[m], 0.5)
lt /= np.abs(lt).max()
# lullaby music box for the ending
lul = np.zeros(N); b9 = 60 / 66
mel = [76, 79, 84, 79, 76, 72, 74, 76, 74, 71, 67, 71, 72]
for j in range(60):
    m = mel[j % len(mel)]; tt = env_t(1.4)
    put(lul, R.ASLEEP - 0.3 + j * b9 * 0.5, (np.sin(2 * np.pi * note(m) * tt) + 0.25 * np.sin(2 * np.pi * note(m) * 3 * tt)) * np.exp(-tt * 4), 0.4)
lul /= np.abs(lul).max()
mus = lt * fades(0.0, S(15), 0.3) * 0.6 + rom * fades(S(15), S(18), 0.3) * 0.8 + lt * fades(S(18), S(21), 0.2) * 0.55 \
    + lt * fades(E(21) + 0.3, R.SWAP[0], 0.3) * 0.55 + rom * fades(R.SWAP[0], R.ASLEEP - 0.3, 0.3) * 0.7 + lul * fades(R.ASLEEP - 0.3, T, 0.4) * 0.8
# --- SFX
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def sparkle(at_, g=0.07):
    for j, m in enumerate((84, 88, 91, 96)):
        t2 = env_t(0.4); P_(at_ + j * 0.06, np.sin(2 * np.pi * note(m) * t2) * np.exp(-t2 * 9), g)
def pop(at_, g=0.25):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
# footsteps in, sits (cushion thump)
for j in range(int((R.ENTER[1] - R.ENTER[0]) / 0.22)):
    t2 = env_t(0.08); P_(R.ENTER[0] + j * 0.22, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40), 0.18)
t2 = env_t(0.3); P_(R.SIT[1] - 0.15, np.sin(2 * np.pi * 70 * t2) * np.exp(-t2 * 14), 0.4)
# offer pops + rejection buzzer
for i in (8, 10, 12): pop(S(i) + 0.05)
t2 = env_t(0.45); P_(S(13), np.sign(np.sin(2 * np.pi * 110 * t2)) * np.exp(-t2 * 3), 0.07)
sparkle(S(15)); pop(S(20) + 0.6, 0.2)
# record scratch at TWO HOURS?!
tt = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt))
P_(S(21) - 0.05, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt * 4), 0.4)
# swap: poof, whoosh, poof, ding
whoosh(R.OFF - 0.05, 0.25, 0.3); whoosh(R.OFF + 0.1, 0.8, 0.35); whoosh(R.ON - 0.1, 0.25, 0.3)
t2 = env_t(0.5); P_(R.ON + 0.1, np.sin(2 * np.pi * 1320 * t2) * np.exp(-t2 * 7), 0.09)
# she snuggles in
whoosh(R.SNUG[0], 0.35, 0.18)
# wiggle rustles
for j in range(4):
    t2 = env_t(0.12); P_(R.WIGGLE[0] + j * 0.15, np.convolve(rng.standard_normal(len(t2)), np.ones(6) / 6, 'same') * np.exp(-t2 * 10), 0.12)
# comedic button: sad trombone-ish slide at the last word
for j, (m, d_) in enumerate([(58, 0.3), (57, 0.3), (56, 0.3), (55, 0.9)]):
    t2 = env_t(d_); s_ = np.sin(2 * np.pi * note(m) * t2) + 0.4 * np.sign(np.sin(2 * np.pi * note(m) * t2))
    P_(E(30) + 0.15 + j * 0.3, s_ * np.minimum(1, t2 * 30) * np.exp(-t2 * 2), 0.06)
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
