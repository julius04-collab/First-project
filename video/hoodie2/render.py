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

def bubble(cv, t, t0, t1, label, x, y, col="ffffff", fg="141414", size=70, rot=-6):
    if t0 <= t < t1:
        a, k = pop(t, t0, 0.3); a = min(a, (t1 - t) / 0.15)
        cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
        chip(cv, 0, 0, label, a=a, col=col, fg=fg, size=size)
        cv.restore()

WHITE = C("ffffff")
GX, HX = 420.0, 740.0
ENTER = (0.1, 1.7)
POSE = (S(11), E(11) + 0.9)
RING = (E(15) + 0.3, S(19))
FROZE = (E(18), S(19))
SIGH = (E(23), S(24))
GETUP = (E(25) + 0.05, E(25) + 0.4)
WALK = (E(25) + 0.35, E(25) + 1.1)
REACH = (E(26), S(27))
KISS = (E(31) + 0.05, E(31) + 0.6)
EXIT = (E(31) + 0.6, E(31) + 1.3)
SLAM = E(31) + 1.4
BLACK = TOTAL - 0.45
HSTOP = 900.0
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (8, 10, 20, 30)
CLASP_L, CLASP_R = (60, 60), (-60, 60)

def guy_x(t):
    x = lerp(-250, GX, ss(ENTER[0], ENTER[1], t))
    return lerp(x, 600, ss(REACH[0], REACH[1] - 0.1, t)) if t < S(28) else lerp(600, 560, ss(S(28), E(28), t))
def girl_x(t):
    x = lerp(HX, HSTOP, ss(WALK[0], WALK[1], t))
    return lerp(x, 1350, ss(EXIT[0], EXIT[1], t))
def girl_rise(t): return ss(GETUP[0], GETUP[1], t)

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(14, 14), mouth="flat", grass="mouth", tilt=0, rise=1.0)
    st["blink"] = (t % 3.7) < 0.12
    if t < ENTER[1]: st.update(walk=t * 9, handL=(60, 60), handR=(-60, 60), brows=(16, 16), mouth="o")     # shivering in
    if S(0) <= t < E(0): st.update(handR=(150, -60), eyes="wide", brows=(22, 22), mouth="o")
    if S(2) <= t < E(2): st.update(brows=(20, -6), tilt=-8)
    if S(4) <= t < E(4): st.update(handL=(-130, -60), handR=(130, -60), brows=(18, 18))
    if S(5) <= t < S(6): st.update(eyes="wide", brows=(22, 22))
    if S(6) <= t < E(6): st.update(handL=(60, 60), handR=(-60, 60), brows=(18, 18), mouth="o", tilt=4 * math.sin(t * 30))   # shivers
    if S(8) <= t < E(8): st.update(handR=(150, -60), brows=(-10, -10), mouth="o")
    if S(10) <= t < E(10): st.update(handL=(-130, -150), handR=(130, -150), brows=(-12, -12), mouth="o")
    if POSE[0] <= t < S(12): st.update(eyes="n", brows=(4, 4), mouth="flat")
    if S(12) <= t < E(12): st.update(handL=(-130, -60), handR=(130, -60), eyes="closed", brows=(16, 16))
    if S(14) <= t < E(14): st.update(handR=(120, -120))
    if RING[0] <= t < S(19): st.update(look=(1.0, 0.5), brows=(-4, 18), mouth="flat")
    if S(18) <= t < E(18): st.update(handR=(170, -40))
    if S(20) <= t < E(20): st.update(handL=(-130, -150), handR=(130, -150), eyes="wide", brows=(22, 22), mouth="o")
    if S(21) <= t < E(21): st.update(eyes="n", brows=(4, 4), mouth="flat")
    if S(22) <= t < E(22): st.update(handL=(60, 60), handR=(-60, 60), brows=(20, 20), mouth="smile")         # begging
    if S(23) <= t < E(23): st.update(eyes="wide", brows=(20, 20), mouth="flat")
    if SIGH[0] <= t < S(24): st.update(eyes="closed", brows=(16, 16), bob=-12 * math.sin(math.pi * ss(SIGH[0], S(24), t)))
    if S(24) <= t < E(24): st.update(eyes="closed", brows=(16, 16), mouth="flat", tilt=-6)
    if S(25) <= t < E(25): st.update(eyes="n", brows=(4, 4), mouth="flat")
    if S(26) <= t < S(27): st.update(handL=(-130, -150), handR=(130, -150), eyes="happy", mouth="smile", brows=(20, 20))
    if REACH[0] <= t < S(28): st.update(handR=(220, -20), walk=t * 9 if t < REACH[1] - 0.1 else None, eyes="happy", mouth="smile")
    if S(27) <= t < E(27): st.update(eyes="wide", brows=(22, 22), mouth="flat")
    if S(28) <= t < E(28): st.update(handR=(170, -40), mouth="smile", brows=(18, 18))
    if S(29) <= t < E(29): st.update(eyes="n", brows=(14, 14), mouth="flat")
    if S(30) <= t < E(30) + 0.3: st.update(eyes="wide", brows=(28, 28), mouth="o", handL=(-130, -170), handR=(130, -170), lean=-6)
    if S(31) <= t < SLAM: st.update(eyes="wide", brows=(22, 22), mouth="flat", look=(1.0, 0.0))
    if KISS[1] - 0.1 <= t < KISS[1] + 0.4: st.update(eyes="wide", brows=(26, 26), mouth="o", lean=-10)       # kiss lands
    if SLAM <= t: st.update(look=(0.0, 0.0), eyes="n", brows=(4, 4), mouth="flat", tilt=0, handL=REST_L, handR=REST_R)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=CLASP_L, handR=CLASP_R, look=(-1.0, 0.0), brows=(12, 12), mouth="smirk", tilt=6, rise=girl_rise(t), eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if t < S(0): st.update(look=(0.2, 0.3), eyes="happy", mouth="smile", tilt=10)
    if S(1) <= t < E(1): st.update(mouth="smirk", brows=(-4, 12), eyes="happy")
    if S(3) <= t < E(3): st.update(handR=(-120, -140), eyes="happy", mouth="smile")
    if S(5) <= t < E(5): st.update(handR=(-120, -160), brows=(-6, 14))
    if S(7) <= t < E(7): st.update(eyes="n", brows=(-6, 14), tilt=-6)
    if S(9) <= t < E(9): st.update(handL=(-120, -160), handR=(120, -160), eyes="happy", mouth="smile", tilt=10)   # hugs herself / shows off
    if POSE[0] <= t < POSE[1]: st.update(handL=(-130, -170), handR=(120, -60), eyes="happy", mouth="smile", tilt=14, look=(0.0, 0.0))  # model pose
    if S(13) <= t < E(13): st.update(brows=(14, -4), mouth="flat")
    if S(15) <= t < E(15): st.update(eyes="n", brows=(-6, 14), mouth="smirk", look=(0.6, 0.0))
    if RING[0] <= t < FROZE[0]: st.update(look=(0.8, 0.0), eyes="n", mouth="smile", brows=(14, 14), sweat=t > S(16))
    if S(17) <= t < E(17): st.update(mouth="smile", eyes="happy", brows=(16, 16))
    if FROZE[0] <= t < S(19): st.update(eyes="wide", brows=(24, 24), mouth="flat", tilt=0, look=(0.0, 0.0), sweat=True)
    if S(19) <= t < E(21): st.update(handR=(-100, -130), eyes="happy", mouth="smile", brows=(16, 16))      # holds the phone up 'safely'
    if S(21) <= t < E(21): st.update(eyes="n", brows=(-6, 14), mouth="smirk")
    if S(23) <= t < E(23): st.update(handL=(150, 30), handR=(-150, 30), brows=(-6, 14), mouth="smirk", tilt=-4)
    if S(24) <= t < E(24): st.update(handL=(150, 30), handR=(-150, 30), eyes="happy", mouth="smile")
    if S(25) <= t < E(25): st.update(handR=(-160, -140), eyes="happy", mouth="smile", tilt=10)                  # pat pat
    if WALK[0] <= t < WALK[1] or EXIT[0] <= t < EXIT[1]: st.update(walk=t * 9, look=(1.0, 0.0), handL=CLASP_L, handR=CLASP_R)
    if WALK[1] <= t < S(27): st.update(look=(1.0, 0.0))
    if S(27) <= t: st.update(look=(-1.0, 0.0), eyes="n", brows=(-6, 14), mouth="smirk")
    if S(29) <= t < E(29): st.update(handL=(-120, -150), handR=(120, -150), eyes="happy", mouth="smile")
    if S(31) <= t < KISS[0]: st.update(eyes="happy", mouth="smile", handR=(-120, -150))
    if KISS[0] <= t < EXIT[0]: st.update(eyes="happy", mouth="smirk", handR=(lerp(-60, -180, ss(KISS[0], KISS[1], t)), lerp(-210, -120, ss(KISS[0], KISS[1], t))))
    if EXIT[0] <= t: st.update(look=(1.0, 0.0))
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- props
def ringing(cv, t, gx, gs):
    arms, hip = shoulders_hands(gx, gs, True)
    if RING[0] <= t < S(19):
        jx = 5 * math.sin(t * 90)
        px, py = gx + jx, hip - 72
        cv.drawCircle(px, py, 60, P(C("8fd3ff", 0.35 + 0.2 * math.sin(t * 20)), blur=18))
        for j in range(3):
            q = ((t * 2.5) + j / 3) % 1; r_ = 60 + 80 * q
            for side in (-1, 1):
                pth = skia.Path(); pth.addArc(skia.Rect(px - r_, py - r_, px + r_, py + r_), (-30 if side > 0 else 150), 60)
                cv.drawPath(pth, P(C("3a7bd5", 1 - q), stroke=8))
    if S(19) <= t < E(21) + 0.2:
        hx, hy = arms[1][1]
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(hx - 26, hy - 84, hx + 26, hy + 8), 9, 9), P(C("2b2b38")))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(hx - 20, hy - 78, hx + 20, hy), 5, 5), P(C("8fd3ff")))

def sparkle(cv, x, y, s, a=1.0):
    pth = skia.Path(); pth.moveTo(x, y - s); pth.quadTo(x, y, x + s, y); pth.quadTo(x, y, x, y + s); pth.quadTo(x, y, x - s, y); pth.quadTo(x, y, x, y - s)
    cv.drawPath(pth, P(C("ffe066", a))); cv.drawPath(pth, P(C("141414", a), stroke=3))
def pose_fx(cv, t, gx):
    if not (POSE[0] <= t < POSE[1]): return
    for j in range(6):
        q = ((t - POSE[0]) * 1.5 + j / 6) % 1; ang = j * 1.05 + t
        sparkle(cv, gx + 190 * math.cos(ang), 900 + 160 * math.sin(ang), 26 * math.sin(math.pi * q), 1.0)

def kiss_heart(cv, t, gx, ux):
    if not (KISS[0] + 0.15 <= t < KISS[1] + 0.25): return
    q = ss(KISS[0] + 0.15, KISS[1] + 0.15, t)
    x = lerp(gx - 60, ux + 30, q); y = lerp(820, 780, q) - 80 * math.sin(math.pi * q)
    M.heart(cv, x, y, 0.9 + 0.3 * math.sin(t * 20))

# ---------------------------------------------------------------- overlays
def contract(cv, t):
    a0, a1 = S(3) + 0.5, E(5) + 0.3
    if not (a0 <= t < a1): return
    q = ease_out_back(min(1, (t - a0) * 4)); al = min(1, (a1 - t) * 5)
    cv.save(); cv.translate(540, 1080); cv.rotate(-4); cv.scale(1.05 * q, 1.05 * q)
    r = skia.Rect(-260, -170, 260, 170)
    cv.drawRect(r, P(C("000000", 0.3 * al), blur=12)); cv.drawRect(r, P(C("fffaf0", al))); cv.drawRect(r, P(C("141414", al), stroke=6))
    text(cv, "RELATIONSHIP AGREEMENT", 0, -110, 34, C("141414", al), tf=TF_BLACK)
    cv.drawLine(-220, -88, 220, -88, P(C("141414", al), stroke=3))
    text(cv, "Clause 1: What's yours", 0, -30, 36, C("141414", al), tf=TF_B)
    text(cv, "is mine.", 0, 16, 36, C("141414", al), tf=TF_B)
    text(cv, "Signed: Sophia", 60, 110, 32, C("3a3a8a", al), tf=TF_B)
    text(cv, "Daniel: ________", -110, 150, 26, C("888888", al), tf=TF_B)
    if t >= S(5):
        k = ease_out_back(min(1, (t - S(5)) * 5)); cv.save(); cv.translate(140, -10); cv.rotate(-14); cv.scale(k, k)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-140, -46, 140, 46), 10, 10), P(C("e8262a", al), stroke=8))
        text(cv, "IN EFFECT", 0, 18, 52, C("e8262a", al), tf=TF_BLACK); cv.restore()
    cv.restore()

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 800)
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 1040 - 190 * girl_rise(t))
WIDE = (1.0, 560, 1130)
TWO = (1.3, 590, 1040)

def camera(t):
    if t < S(0): return WIDE
    if S(3) + 0.5 <= t < E(5): return TWO
    if POSE[0] + 0.3 <= t < S(12): return H_CU(t, 2.0)
    if RING[0] <= t < S(16): return (1.6, HX, 1040)
    if FROZE[0] <= t < S(19): return H_CU(t, 2.3)
    if SIGH[0] <= t < S(24): return G_CU(t, 2.0)
    if GETUP[0] <= t < S(27): return (1.05, 620, 1080)
    if S(31) <= t < SLAM + 0.2: return (1.05, 640, 1080)
    if SLAM + 0.2 <= t: k = ss(SLAM, TOTAL, t); return G_CU(t, lerp(1.9, 2.3, k))
    shots = [(0, G_CU), (1, H_CU), (2, G_CU), (3, H_CU), (6, G_CU), (7, H_CU), (8, G_CU), (9, H_CU), (10, G_CU), (11, H_CU), (12, G_CU), (13, H_CU),
             (14, G_CU), (15, H_CU), (16, G_CU), (17, H_CU), (18, G_CU), (19, H_CU), (20, lambda t: G_CU(t, 2.1)), (21, H_CU), (22, G_CU), (23, H_CU),
             (24, G_CU), (25, H_CU), (27, H_CU), (28, G_CU), (29, H_CU), (30, lambda t: G_CU(t, 2.2))]
    cur = None
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    c = c(t)
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return (c[0] * (1 + 0.05 * q), c[1], c[2])

def shake(t):
    for a, amt in ((S(10), 8), (S(20), 12), (S(30), 16), (SLAM, 14)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"MY": "b", "HOODIE?": "b"}, 1: {"OUR": "y"}, 2: {"OUR": "b"}, 3: {"YOURS": "y", "MINE,": "y"}, 4: {"SIGNING": "b", "AGREEMENT.": "b"}, 5: {"EFFECT.": "y"},
      6: {"COLD": "b"}, 7: {"ELSE.": "y"}, 8: {"MY": "b", "FAVOURITE": "b"}, 9: {"MY": "y", "NOW.": "y"}, 10: {"BOUGHT": "b"}, 11: {"BETTER.": "y"},
      12: {"TOMORROW.": "y"}, 13: {"TOMORROW?": "y"}, 14: {"YES.": "y"}, 15: {"SEE.": "b"}, 16: {"PHONE": "b", "POCKET?": "b"}, 17: {"NO.": "y"},
      18: {"RINGING": "b", "HOODIE?": "b"}, 19: {"SAFE.": "y"}, 20: {"STOLE": "b", "PHONE?": "b"}, 21: {"BORROWED.": "y", "DIFFERENCE.": "y"},
      22: {"HOODIE": "y", "BACK?": "y"}, 23: {"APOLOGISE": "b", "YOURS.": "b"}, 24: {"SORRY": "y"}, 25: {"GOOD": "y", "BOY.": "y"}, 26: {"FINALLY!": "y"},
      27: {"GOING?": "y"}, 28: {"HOODIE!": "y"}, 29: {"SLEEPING": "b", "TONIGHT.": "b"}, 30: {"WHAT?!": "b"}, 31: {"GOODNIGHT,": "y", "BABY!": "y"}, 32: {"LAWYER.": "b"}}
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





TOP = ["When your girlfriend steals your hoodie…", "\"IT'S OUR HOODIE!\""]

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
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    CO.draw_room(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    gs = girl_state(t); gx = girl_x(t)
    if gx < 1300:
        MH.draw_person(cv, t, gs, gx, "girl"); hoodie_extras(cv, gx, gs, True); ringing(cv, t, gx, gs)
    pose_fx(cv, t, gx)
    us = guy_state(t); ux = guy_x(t)
    M.draw_person(cv, t, us, ux, "guy")
    kiss_heart(cv, t, gx, ux)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    contract(cv, t)
    tag(cv, t, POSE[0] + 0.3, S(12), "MODEL MODE: ON", 340, col="ff7aa8", fg="141414", size=54)
    tag(cv, t, S(15), E(15) + 0.6, "RETURN DATE: NEVER", 340, col="1d1d24", fg="ffffff", size=52)
    if RING[0] <= t < S(19): bubble(cv, t, RING[0], S(19), "RING RING!", 760, 620, col="ffd23f", fg="141414", size=70, rot=8)
    tag(cv, t, S(21), E(21) + 0.5, "BORROWED (WITHOUT ASKING)", 340, col="3a7bd5", fg="ffffff", size=48)
    tag(cv, t, S(25), E(25) + 0.6, "APOLOGY ACCEPTED", 340, col="23a455", fg="ffffff", size=54)
    tag(cv, t, S(29) + 0.4, SLAM, "HOODIE STATUS: GONE", 340, col="e8262a", fg="ffffff", size=54)
    if SLAM <= t < SLAM + 0.8: bubble(cv, t, SLAM, SLAM + 0.8, "SLAM!", 880, 760, col="ffffff", fg="141414", size=96, rot=10)
    tag(cv, t, S(32), BLACK, "CASE: DANIEL vs. SOPHIA", 340, col="1d1d24", fg="ffd23f", size=52)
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
