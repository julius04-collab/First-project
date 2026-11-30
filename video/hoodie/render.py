import importlib.util, json, math, os, subprocess, sys
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "video"))
from render import C, clamp, ss, ease_out_back, P, lin, rad, poly, text, chip, pop, TF_BLACK, TF_B

def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
M = _load("mia_render", os.path.join(HERE, "..", "mia", "render.py"))
CO = _load("couch_render", os.path.join(HERE, "..", "couch", "render.py"))

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.path.join(HERE, "vo.json")))
SEGS, TOTAL = D["segs"], D["total"]
INK = C("141414")

def lerp(a, b, t):
    return a + (b - a) * t

def lerp2(p, q, t):
    return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))

def S(i):
    return SEGS[i]["start"]

def E(i):
    return SEGS[i]["end"]

def amp(who, t):
    for s in SEGS:
        if s["who"] == who and s["start"] <= t < s["end"]:
            j = int((t - s["start"]) * FPS)
            if j < len(s["env"]):
                return s["env"][j]
    return 0.0
_src = open(os.path.join(HERE, "..", "mia", "render.py")).read().replace('C("ffcf3f")', 'C("1d1d24")').replace('C("ffffff", 0.85)', 'C("2c2c36")')
MH = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_h", loader=None)); MH.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_src, "mia_h", "exec"), MH.__dict__)

GX, GSTAND, HX, HSNUG = 330.0, 430.0, 740.0, 540.0
ENTER = (0.1, 1.6)
SIT = (E(7) + 0.4, E(7) + 1.1)
REACHT = (E(17), S(18))
SIGH = (E(24), S(25))
SWAP = (E(25) + 0.1, E(25) + 2.0)
OFF = SWAP[0] + 0.5        # hoodie comes off her
ON = SWAP[0] + 1.4         # hoodie goes on him
SNUG = (E(26) + 0.05, E(26) + 0.5)
ASLEEP = E(27) + 0.4
WIGGLE = (E(28), S(29))
BLACK = TOTAL - 0.4
ANGRY = (6, 21, 23)

def guy_x(t):
    if t < ENTER[1]: return lerp(-250, GSTAND, ss(ENTER[0], ENTER[1], t))
    return lerp(GSTAND, GX, ss(SIT[0], SIT[1] - 0.3, t))
def guy_rise(t): return 1 - ss(SIT[1] - 0.4, SIT[1], t)
def girl_x(t): return lerp(HX, HSNUG, ss(SNUG[0], SNUG[1], t))
def she_wears(t): return t < OFF
def he_wears(t): return t >= ON

REST_L, REST_R = (-30, 175), (30, 175)
UP_L, UP_R = (-120, -190), (120, -190)
CLASP_L, CLASP_R = (60, 60), (-60, 60)

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="flat", grass="mouth", tilt=0, rise=guy_rise(t))
    st["blink"] = (t % 3.7) < 0.12
    if t < S(0): st.update(look=(-1.0 if (t % 1.2) < 0.6 else 1.0, 0.0), brows=(14, 14), walk=t * 9 if t < ENTER[1] else None)   # looking for something
    if S(0) <= t < SIT[0]:
        st.update(handR=(150, -60), brows=(14, 6))
        if S(2) <= t < E(2): st.update(handR=(-60, -40), brows=(-6, -6))
        if S(4) <= t < E(4): st.update(handR=(160, -40), brows=(-10, -10))
        if S(6) <= t < E(6): st.update(handL=(60, 60), handR=(-60, 60), brows=(16, 16), mouth="o", tilt=-6)                     # shivering
        if E(7) <= t: st.update(eyes="n", brows=(-14, -14), handR=REST_R)                                                     # stares
    if SIT[0] <= t < SIT[1]: st["walk"] = t * 9
    if SIT[1] <= t < SWAP[0]:
        st.update(brows=(12, 12), mouth="smile")
        for i in (8, 10, 12):
            if S(i) <= t < E(i): st.update(handR=(140, -100), brows=(16, 16), mouth="smile")
        if S(12) <= t < E(12): st.update(handR=(150, -150))
        if S(15) <= t < S(16): st.update(eyes="happy", mouth="smile", brows=(16, 16), tilt=6)                                 # aww
        if S(16) <= t < E(16): st.update(handR=(140, -60), mouth="smile")
        if REACHT[0] <= t < S(18) + 0.3: st.update(handR=(200, -40), mouth="smile", eyes="happy")
        if S(19) <= t < E(19): st.update(eyes="closed", mouth="flat", brows=(14, 14), tilt=-6)
        if S(21) <= t < E(21) + 0.2: st.update(eyes="wide", brows=(24, 24), mouth="o", handL=(-130, -150), handR=(130, -150))
        if S(23) <= t < E(23): st.update(handL=(-140, -60), handR=(140, -60), brows=(-10, -10))
        if SIGH[0] <= t: st.update(eyes="closed", brows=(14, 14), mouth="flat", look=(0.0, -0.3))
    if SWAP[0] <= t:
        st.update(eyes="wide" if t < ON else "happy", mouth="smile", brows=(16, 16))
        if ON - 0.4 <= t < ON + 0.4: st.update(handL=UP_L, handR=UP_R)
        if S(26) <= t < E(26): st.update(handL=UP_L, handR=UP_R, eyes="happy", tilt=6)
        if SNUG[0] <= t: st.update(handR=(170, -50), handL=REST_L, eyes="n", look=(0.6, 0.6), mouth="smile")
        if ASLEEP <= t: st.update(look=(0.5, 0.8), brows=(16, 6), mouth="flat")                                                # looks down at her
        if WIGGLE[0] <= t < S(29) + 0.3: st.update(lean=-8 + 6 * math.sin((t - WIGGLE[0]) * 20), eyes="wide", mouth="o")
        if S(30) <= t: st.update(look=(0.0, 0.0), eyes="n", brows=(14, 14), mouth="flat", tilt=6, lean=0)                     # to camera
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=CLASP_L, handR=CLASP_R, look=(-1.0, 0.0), brows=(10, 10), mouth="smile", tilt=6, rise=0.0, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if t < S(1): st.update(look=(0.0, 0.2), eyes="happy", tilt=8)                                                             # cosy
    if S(1) <= t < E(1): st.update(mouth="smirk", brows=(-4, 12))
    if S(3) <= t < E(3): st.update(handL=(-120, -150), handR=(120, -150), eyes="happy", tilt=10)                              # shows it off
    if S(5) <= t < E(5): st.update(brows=(14, 2), tilt=-6)
    if S(7) <= t < E(7): st.update(mouth="smirk", brows=(-6, 12), look=(-1.0, 0.0))
    for i in (9, 11, 13):
        if S(i) <= t < E(i): st.update(brows=(-10, 10), mouth="flat", tilt=-6, handR=(-130, -40))
    if S(15) <= t < S(16): st.update(eyes="happy", mouth="smile", tilt=10, handL=CLASP_L, handR=CLASP_R)
    if S(17) <= t < S(18): st.update(mouth="smile", eyes="n")
    if S(18) <= t < E(18): st.update(handR=(-120, -170), mouth="smirk", brows=(-6, 12))                                       # one finger up
    if S(20) <= t < SWAP[0]: st.update(mouth="smirk", brows=(-6, 12), eyes="happy" if amp("H", t) < 0.03 else "n")
    if S(24) <= t < E(24): st.update(handR=(-140, -60), mouth="smirk")
    if SWAP[0] <= t < SNUG[0]:
        st.update(handL=(-120, -190), handR=(120, -190) if t < OFF else (-170, -40), eyes="closed" if t < OFF else "happy", mouth="smile")   # hoodie off, tossed over
    if SNUG[0] <= t: st.update(tilt=-24, look=(-1.0, 0.2), handR=(-200, -40), handL=CLASP_L, eyes="happy", mouth="smile")      # snuggles
    if ASLEEP <= t: st.update(eyes="closed", mouth="flat")
    if WIGGLE[0] <= t < S(29) + 0.3: st.update(handR=(-210, -30), handL=(-120, -60))                                         # holds him tight
    st["amp"] = amp("H", t)
    return st

def shoulders_hands(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    sh = 84 if girl else 94
    return [((x - sh, hip - 224), (x - sh + st["handL"][0], hip - 224 + st["handL"][1])),
            ((x + sh, hip - 224), (x + sh + st["handR"][0], hip - 224 + st["handR"][1]))], hip

def hoodie_extras(cv, x, st, girl):
    arms, hip = shoulders_hands(x, st, girl)
    dark = C("1d1d24")
    for (s, h) in arms:      # long baggy sleeves + sweater paws
        cv.drawLine(s[0], s[1], h[0], h[1], P(INK, stroke=44)); cv.drawLine(s[0], s[1], h[0], h[1], P(dark, stroke=34))
        cv.drawCircle(h[0], h[1], 22, P(dark)); cv.drawCircle(h[0], h[1], 22, P(INK, stroke=4))
    hood = skia.Path(); hood.moveTo(x - 80, hip - 236); hood.quadTo(x, hip - 300, x + 80, hip - 236); hood.quadTo(x, hip - 260, x - 80, hip - 236); hood.close()
    cv.drawPath(hood, P(C("2c2c36"))); cv.drawPath(hood, P(INK, stroke=5))
    for dx in (-18, 18): cv.drawLine(x + dx, hip - 240, x + dx * 1.2, hip - 170, P(C("ffffff"), stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 60, hip - 100, x + 60, hip - 40), 14, 14), P(C("2c2c36"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 60, hip - 100, x + 60, hip - 40), 14, 14), P(INK, stroke=4))

def flying_hoodie(cv, t):
    if not (OFF <= t < ON): return
    q = (t - OFF) / (ON - OFF)
    x, y = lerp(girl_x(t), GX, q), lerp(1000, 1000, q) - 180 * math.sin(math.pi * q)
    cv.save(); cv.translate(x, y); cv.rotate(-300 * q)
    hp = poly([(-80, -60), (-30, -75), (30, -75), (80, -60), (110, 10), (70, 20), (60, 80), (-60, 80), (-70, 20), (-110, 10)])
    cv.drawPath(hp, P(C("1d1d24"))); cv.drawPath(hp, P(INK, stroke=5))
    cv.restore()

def poof(cv, t, x, y, t0):
    if not (t0 <= t < t0 + 0.4): return
    q = (t - t0) / 0.4
    for j in range(8): cv.drawCircle(x + 90 * q * math.cos(j * 0.785), y + 70 * q * math.sin(j * 0.785), 40 * (1 - q) + 8, P(C("e8e8f0", 1 - q)))

def zzz(cv, t, x, y):
    for j in range(3):
        q = ((t * 0.7) + j / 3) % 1; f = skia.Font(TF_BLACK, 40 + 30 * q); al = min(1, q * 4) * (1 - q)
        cv.save(); cv.translate(x + 50 * q, y - 160 * q); cv.rotate(-12)
        cv.drawString("Z", 0, 0, f, P(C("ffffff", al), stroke=8)); cv.drawString("Z", 0, 0, f, P(C("3b6fd8", al))); cv.restore()

def hearts(cv, t, x, y, t0, t1):
    if not (t0 <= t < t1): return
    for j in range(5):
        q = ((t - t0) * 0.6 + j / 5) % 1
        M.heart(cv, x - 80 + j * 40 + 20 * math.sin(t * 3 + j), y - 200 * q, 0.6 * (1 - q) + 0.3)

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 1040)
WIDE = (1.0, 560, 1130)
TWO = (1.3, 520, 1050)

def camera(t):
    if t < S(1): return WIDE
    if S(7) <= t < SIT[1] + 0.2: return (1.1, 560, 1090)
    if S(15) <= t < S(16): return H_CU(t, 2.0)
    if SWAP[0] <= t < S(26) + 0.2: return TWO
    if SNUG[0] <= t < S(30): return (1.4, 450, 1040) if t < ASLEEP else (1.6, 450, 1030)
    if S(30) <= t: k = ss(S(30), TOTAL, t); return (lerp(1.7, 2.0, k), lerp(450, 400, k), lerp(1020, 1000, k))
    shots = [(1, H_CU), (2, G_CU), (3, H_CU), (4, G_CU), (5, H_CU), (6, lambda t: G_CU(t, 2.0)), (7, H_CU), (8, G_CU), (9, H_CU), (10, G_CU),
             (11, H_CU), (12, G_CU), (13, H_CU), (14, G_CU), (16, G_CU), (17, H_CU), (18, H_CU), (19, G_CU), (20, H_CU), (21, lambda t: G_CU(t, 2.2)),
             (22, H_CU), (23, G_CU), (24, H_CU), (25, G_CU)]
    cur = None
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    c = c(t) if callable(c) else c
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return c if c is WIDE else (c[0] * (1 + 0.05 * q), c[1], c[2])

def shake(t):
    for a, amt in ((S(21), 14), (S(23), 8)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"MY": "b", "HOODIE?": "b"}, 1: {"OUR": "b"}, 2: {"BOUGHT": "y"}, 3: {"BETTER": "y"}, 4: {"BACK.": "y"}, 5: {"WHAT?": "y"}, 6: {"COLD!": "b"},
      7: {"JACKET.": "b"}, 8: {"DEAL.": "y", "BUY": "y"}, 9: {"THIS": "y", "ONE.": "y"}, 10: {"TWO!": "b"}, 11: {"NO.": "b"}, 12: {"THREE?": "b"},
      13: {"THIS": "b"}, 14: {"SPECIAL": "y"}, 15: {"SMELLS": "y", "YOU.": "y"}, 16: {"SWEET…": "y", "STILL": "b"}, 17: {"BACK.": "y"},
      18: {"CONDITION.": "b"}, 19: {"HERE": "y"}, 20: {"CUDDLE": "y", "TWO": "b", "HOURS.": "b"}, 21: {"TWO": "b", "HOURS?!": "b"}, 22: {"STAYS": "y"},
      23: {"NEGOTIATION.": "y", "BLACKMAIL!": "b"}, 24: {"TAKE": "y", "LEAVE": "y"}, 25: {"DEAL.": "y"}, 26: {"FINALLY!": "y", "HOODIE!": "y"},
      27: {"WARM.": "y"}, 28: {"TWO": "b", "HOURS?": "b"}, 29: {"DON'T": "b", "MOVE.": "b"}, 30: {"HOODIE…": "y", "FREEDOM.": "b"}}
def chunks():
    out = []
    for s in SEGS:
        words = s["text"].replace('"', "").split()
        cs, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= 3 or w[-1] in ",.?!…:—":
                cs.append(cur); cur = []
        if cur:
            cs.append(cur)
        wt = [sum(len(w) + 2 for w in c) for c in cs]; tot = sum(wt); acc = 0
        for c, x in zip(cs, wt):
            out.append((s["start"] + (s["end"] - s["start"]) * acc / tot, s["start"] + (s["end"] - s["start"]) * (acc + x) / tot, c, s["who"], s["i"]))
            acc += x
    return out
CAPS = chunks()
CAP_Y = 1460

def draw_caption(cv, t):
    for n, (a, b, words, who, i) in enumerate(CAPS):
        nxt = CAPS[n + 1][0] if n + 1 < len(CAPS) else b + 0.4
        if a <= t < min(b + 0.35, nxt):
            k = ease_out_back(min(1, (t - a) / 0.16), 2.2)
            ws = [w.upper() for w in words]
            size = 96
            f = skia.Font(TF_BLACK, size); gap = 26
            wid = lambda: sum(f.measureText(w) for w in ws) + gap * (len(ws) - 1)
            if wid() > 960:
                size *= 960 / wid(); f = skia.Font(TF_BLACK, size); gap *= size / 96
            tw = wid()
            jx = 6 * math.sin(t * 50) if i in ANGRY else 0
            cv.save(); cv.translate(540 + jx, CAP_Y); cv.scale(k, k)
            x = -tw / 2
            for w in ws:
                st = HL.get(i, {}).get(w)
                ww = f.measureText(w)
                if st == "b":
                    r = skia.RRect.MakeRectXY(skia.Rect(x - 12, -size * 0.78, x + ww + 12, size * 0.2), 14, 14)
                    cv.drawRRect(r, P(C("000000"), stroke=12)); cv.drawRRect(r, P(C("e8262a")))
                    cv.drawString(w, x, 0, f, P(C("ffffff")))
                else:
                    cv.drawString(w, x, 0, f, P(C("000000"), stroke=18))
                    cv.drawString(w, x, 0, f, P(C("ffd21f") if st == "y" else C("ffffff")))
                x += ww + gap
            cv.restore()
            if who in ("G", "H"):
                chip(cv, 540, CAP_Y - 128, {"H": "SOPHIA", "G": "DANIEL"}[who], a=0.95, col="ffd23f" if who == "H" else "ffffff", fg="1a1a1a", size=30)
            return

# ---------------------------------------------------------------- pop-up graphics
def xmark(cv, x, y, s, a=1.0):
    for d in (1, -1):
        cv.drawLine(x - s, y - s * d, x + s, y + s * d, P(C("ffffff", a), stroke=s * 0.62))
        cv.drawLine(x - s, y - s * d, x + s, y + s * d, P(C("e8262a", a), stroke=s * 0.42))

def tag(cv, t, t0, t1, label, y, col="ffd23f", fg="141414", size=56):
    if t0 <= t < t1:
        a, k = pop(t, t0, 0.35)
        a = min(a, (t1 - t) / 0.15)
        chip(cv, 540, y, label, a=a, scale=k, col=col, fg=fg, size=size)





TOP = ["When your girlfriend steals your hoodie…", "GOOD LUCK GETTING IT BACK"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    cv.save(); cv.translate(W / 2, H / 2); cv.scale(z, z); cv.translate(-wx, -wy)
    CO.draw_room(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    us = guy_state(t); ux = guy_x(t)
    M.draw_person(cv, t, us, ux, "guy")
    if he_wears(t): hoodie_extras(cv, ux, us, False)
    gs = girl_state(t); gx = girl_x(t)
    (MH if she_wears(t) else M).draw_person(cv, t, gs, gx, "girl")
    if she_wears(t): hoodie_extras(cv, gx, gs, True)
    flying_hoodie(cv, t)
    poof(cv, t, gx, 1000, OFF); poof(cv, t, ux, 1000, ON)
    hearts(cv, t, gx, 760, S(15), S(16) + 0.6)
    if ASLEEP <= t: zzz(cv, t, gx + 70, 830)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    for i, lab in ((8, "OFFER: 1 NEW HOODIE"), (10, "OFFER: 2 HOODIES"), (12, "OFFER: 3 HOODIES")):
        tag(cv, t, S(i), S(i + 1) + 0.4, lab, 470, col="3a7bd5", fg="ffffff", size=56)
    tag(cv, t, S(13), S(14), "OFFER REJECTED", 470, col="e8262a", fg="ffffff", size=58)
    tag(cv, t, S(20) + 0.6, S(23), "CONDITION: 2 HOURS OF CUDDLES", 470, col="ff7aa8", fg="141414", size=48)
    if ASLEEP <= t:
        secs = int((t - ASLEEP) * 1.0) + 1
        chip(cv, 540, 470, f"CUDDLE TIMER: 0:00:{secs:02d} / 2:00:00", a=1, col="ff7aa8", fg="141414", size=46)
    draw_caption(cv, t)
    if t >= BLACK: cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000")))

def worker(args):
    k, f0, f1, out = args
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    surf = skia.Surface(W, H)
    for fi in range(f0, f1):
        cv = surf.getCanvas(); cv.clear(C("000000"))
        render_frame(cv, fi / FPS)
        ff.stdin.write(surf.makeImageSnapshot().toarray().tobytes())
    ff.stdin.close(); ff.wait()
    return out

if __name__ == "__main__":
    if sys.argv[1] == "still":
        surf = skia.Surface(W, H)
        for ts in sys.argv[2:]:
            cv = surf.getCanvas(); cv.clear(C("000000"))
            render_frame(cv, float(ts))
            surf.makeImageSnapshot().save(os.path.join(HERE, f"still_{ts}.png"), skia.kPNG)
        print("total", TOTAL)
    else:
        from multiprocessing import Pool
        N = int(TOTAL * FPS); nw = 4; step = N // nw
        jobs = [(k, k * step, N if k == nw - 1 else (k + 1) * step, os.path.join(HERE, f"part{k}.mp4")) for k in range(nw)]
        with Pool(nw) as p:
            outs = p.map(worker, jobs)
        with open(os.path.join(HERE, "parts.txt"), "w") as f:
            for o in outs:
                f.write(f"file '{o}'\n")
        print("frames", N)
