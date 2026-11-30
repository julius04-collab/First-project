import os, json, numpy as np, soundfile as sf, importlib.util
D = os.path.dirname(os.path.abspath(__file__)); SR = 24000
T = json.load(open(D + "/vo.json"))["total"]; N = int(T * SR)
rng = np.random.default_rng(9)
vo, _ = sf.read(D + "/vo.wav", dtype="float32"); vo = vo / np.abs(vo).max() * 0.9
out = np.zeros(N, np.float32); out[:len(vo)] += vo[:N]
spec = importlib.util.spec_from_file_location('an', D + '/render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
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
tk = np.zeros(N)
mus = lt * fades(0.0, R.SQUEEZE[0], 0.3) * 0.5 + ten * fades(R.SQUEEZE[0], S(26), 0.3) * 0.55 + lt * fades(S(27), T, 0.3) * 0.55
# --- SFX
def P_(at_, sig, g): put(out, at_, sig, g)
def whoosh(at_, d=0.3, g=0.4):
    t2 = env_t(d); P_(at_, np.convolve(rng.standard_normal(len(t2)), np.ones(10) / 10, 'same') * np.sin(np.pi * t2 / d) ** 2, g)
def pop(at_, g=0.25):
    t2 = env_t(0.08); P_(at_, np.sin(2 * np.pi * (500 + 1500 * t2 / 0.08) * t2) * np.exp(-t2 * 40), g)
def ding(at_, g=0.09, f=1320):
    t2 = env_t(0.5); P_(at_, np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7), g)
def thud(at_, g=0.35):
    t2 = env_t(0.3); P_(at_, np.sin(2 * np.pi * 70 * t2) * np.exp(-t2 * 14), g)
def steps(a, b, gap=0.2):
    for j in range(int((b - a) / gap)):
        t2 = env_t(0.08); P_(a + j * gap, np.sin(2 * np.pi * 120 * t2) * np.exp(-t2 * 40), 0.2)
def scratch(at_):
    tt = env_t(0.45); f = 300 + 1600 * np.abs(np.sin(2 * np.pi * 3.3 * tt))
    P_(at_, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.convolve(rng.standard_normal(len(tt)), np.ones(4) / 4, 'same') * 0.6) * np.exp(-tt * 4), 0.4)
def growl(at_, d=1.0, g=0.12):   # low "rage" rumble
    t2 = env_t(d); P_(at_, np.sign(np.sin(2 * np.pi * (55 + 8 * np.sin(2 * np.pi * 7 * t2)) * t2)) * np.sin(np.pi * t2 / d), g)
steps(*R.ENTER); thud(R.SIT1[1] - 0.2)
# pillow squeezes: squeaky squishes
for j in range(int((R.SQUEEZE[1] - R.SQUEEZE[0]) / (2 * np.pi / 14)) + 1):
    t2 = env_t(0.15); at_ = R.SQUEEZE[0] + j * (2 * np.pi / 14)
    P_(at_, np.sin(2 * np.pi * np.cumsum(700 + 500 * np.sin(np.pi * t2 / 0.15)) / SR) * np.sin(np.pi * t2 / 0.15), 0.06)
growl(R.SQUEEZE[0], R.SQUEEZE[1] - R.SQUEEZE[0], 0.07)
scratch(S(10) - 0.05); growl(S(10) + 0.2, 0.9, 0.08)
whoosh(R.UP[0], 0.3, 0.25)
for j in range(4):
    t2 = env_t(0.12); P_(R.FIX[0] + 0.1 + j * 0.3, np.convolve(rng.standard_normal(len(t2)), np.ones(8) / 8, 'same') * np.exp(-t2 * 12), 0.15)
ding(S(13) + 0.1, 0.06, 1760); whoosh(R.SITH[0], 0.3, 0.2); thud(R.SITH[1] - 0.1, 0.3)
steps(R.AWAY[0] + 0.3, R.AWAY[1]); scratch(S(18) - 0.05)
# 404 error beeps
for j in range(3): t2 = env_t(0.1); P_(S(21) + 0.2 + j * 0.16, np.sign(np.sin(2 * np.pi * 880 * t2)) * np.exp(-t2 * 8), 0.04)
steps(R.COMEBACK[0], R.COMEBACK[1] - 0.4, 0.35); thud(R.COMEBACK[1] - 0.3, 0.3)
t2 = env_t(1.2); P_(R.BREATH[0] - 0.3, np.convolve(rng.standard_normal(len(t2)), np.ones(30) / 30, 'same') * np.sin(np.pi * t2 / 1.2) ** 2, 0.25)   # deep breath
# reveal: stinger + crime card stamp
mus[int(R.HPAUSE[0] * SR):int((S(26) + 0.9) * SR)] *= 0.3
t2 = env_t(0.6); P_(S(26) + 0.9, np.sin(2 * np.pi * (60 + 60 * np.exp(-t2 * 10)) * t2) * np.exp(-t2 * 6), 0.5)
scratch(S(27) - 0.05); scratch(S(30) - 0.05)
steps(*R.LEAVE)
for j, m in enumerate((72, 76, 79, 84)): ding(S(33) + 0.9 + j * 0.09, 0.05, note(m) * 2)   # 'unlocked' chime
duck = 1 - 0.45 * np.clip(np.convolve(np.abs(out), np.ones(2400) / 2400, 'same') / 0.05, 0, 1)
out += (mus * 0.12 * duck).astype(np.float32)
f = int(0.3 * SR); out[-f:] *= np.linspace(1, 0, f)
out /= max(1.0, np.abs(out).max() / 0.97)
sf.write(D + "/mix.wav", out, SR); print("ok")
