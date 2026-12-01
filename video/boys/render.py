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
def _variant(name, tee, cap, brim):
    src = open(os.path.join(HERE, "..", "mia", "render.py")).read().replace('"7d8494"', f'"{tee}"').replace('"e04444"', f'"{cap}"').replace('"c03030"', f'"{brim}"')
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader=None)); mod.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
    exec(compile(src, name, "exec"), mod.__dict__); return mod
F1M = M
F2M = _variant("f2", "f2c230", "3a7bd5", "2a5fb0")
F3M = _variant("f3", "4caf72", "8e5bd0", "6a3fae")

GSIT, GSTAND, GASIDE = 330.0, 150.0, 120.0
HIN, HSTAND, HASIDE = 760.0, 390.0, 340.0
FX = [625.0, 795.0, 965.0]
FSC = 0.78
RING = 0.35
HENTER = (S(1) - 0.9, S(1) + 0.3)
BELL = E(4) + 0.15
GUP = (S(5) + 0.1, S(5) + 0.6)
FENTER = (E(5) + 0.05, E(5) + 2.0)
HMOVE = (E(5) + 0.1, E(5) + 1.2)
GIVE = [(S(12), E(12) + 0.25), (S(13), E(13) + 0.25), (S(14), E(14) + 0.25)]
ASIDE = (E(18) + 0.05, E(18) + 1.0)
BACKMID = (E(22) + 0.1, E(22) + 0.9)
SMILE = (E(24), S(25))
FROWN = E(25) + 0.1
MOPGIVE = (E(27) + 0.05, E(27) + 0.7)
BLACK = TOTAL - 0.5
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (3, 17, 19, 29)
CLEAN = E(18) + 0.3          # friends start cleaning

def guy_x(t):
    x = lerp(GSIT, GSTAND, ss(GUP[0], GUP[1], t))
    x = lerp(x, GASIDE, ss(ASIDE[0], ASIDE[1], t))
    return lerp(x, GSTAND, ss(BACKMID[0], BACKMID[1], t))
def guy_rise(t): return ss(GUP[0], GUP[1], t)
def girl_x(t):
    x = lerp(1300, HIN, ss(HENTER[0], HENTER[1], t))
    x = lerp(x, HSTAND, ss(HMOVE[0], HMOVE[1], t))
    x = lerp(x, HASIDE, ss(ASIDE[0], ASIDE[1], t))
    return lerp(x, HSTAND, ss(BACKMID[0], BACKMID[1], t))
def fr_x(k, t): return lerp(1300 + 180 * k, FX[k], ss(FENTER[0] + 0.25 * k, FENTER[1], t))
def moving(a, b, t): return a <= t < b

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=guy_rise(t))
    st["blink"] = (t % 3.7) < 0.12
    if t < RING: st.update(pad=True, handL=(40, 120), handR=(-40, 120), look=(0.0, 0.2), eyes="n")             # gaming
    elif t < E(0) + 0.2: st.update(phone=True, handL=(60, -120), look=(-0.3, 0.0), eyes="happy", brows=(18, 18))
    elif t < GUP[0]: st.update(pad=True, handL=(40, 120), handR=(-40, 120), look=(0.0, 0.2))
    if S(1) <= t < E(1): st.update(look=(1.0, 0.0), pad=False, handL=REST_L, handR=REST_R)
    if S(2) <= t < E(2): st.update(look=(1.0, 0.0), pad=True, mouth="smile", brows=(16, 16))
    if S(3) <= t < E(3): st.update(look=(1.0, 0.0), eyes="wide", brows=(20, 20), mouth="flat", pad=True)
    if S(4) <= t < E(4): st.update(look=(1.0, 0.0), pad=False, handR=(120, -60), handL=REST_L, mouth="smile")
    if BELL <= t < S(5): st.update(look=(-1.0, 0.0), eyes="happy", pad=False)
    if S(5) <= t: st.update(pad=False)
    if S(5) <= t < E(5) + 0.4: st.update(handL=(-120, -160), handR=(120, -160), eyes="happy", brows=(20, 20))
    if S(6) <= t < E(6): st.update(handL=(-140, -80), handR=(140, -80), eyes="happy", mouth="smile", brows=(20, 20))
    if S(7) <= t < S(8): st.update(eyes="wide", brows=(24, 24), mouth="o", look=(1.0, 0.0))           # surprised she's nice
    if S(9) <= t < E(9): st.update(brows=(18, 18), mouth="flat")
    if S(10) <= t < E(10): st.update(handR=(120, -90), brows=(18, 18), mouth="flat")
    for k, (a, b) in enumerate(GIVE):
        if a <= t < b: st.update(eyes="wide", brows=(24, 24), mouth="o", sweat=k == 2)
    if S(15) <= t < E(15): st.update(sweat=True, mouth="flat", brows=(18, 18))
    if S(16) <= t < E(16): st.update(handL=(-130, -60), handR=(130, -60), mouth="flat", brows=(22, 22), sweat=True)
    if S(17) <= t < E(17): st.update(look=(1.0, 0.0), sweat=True, mouth="flat")
    if ASIDE[0] <= t < BACKMID[0]: st.update(look=(1.0, 0.0), mouth="flat", brows=(16, 16))
    if S(19) <= t < E(19): st.update(handL=(-120, -100), handR=(120, -100), mouth="o", brows=(-8, -8))
    if S(21) <= t < E(21): st.update(handR=(140, -120), brows=(20, 20), mouth="o")
    if S(22) <= t < E(22): st.update(eyes="wide", brows=(24, 24), mouth="flat")
    if E(22) <= t < S(23): st.update(look=(1.0, 0.2), brows=(16, 16), mouth="flat")
    if S(23) <= t < E(23): st.update(handR=(150, -100), mouth="flat", brows=(16, 16))
    if SMILE[0] <= t < FROWN: st.update(eyes="happy", mouth="smile", brows=(20, 20))
    if FROWN <= t < S(27): st.update(eyes="n", mouth="flat", brows=(16, 16))
    if S(27) <= t < E(27): st.update(mouth="flat", brows=(10, 10), look=(1.0, 0.0), handR=(120, -80))
    if MOPGIVE[0] <= t: st.update(handR=(-20, 20), mouth="flat", brows=(16, 16), look=(1.0, 0.0))
    if S(28) <= t < E(28): st.update(eyes="wide", brows=(22, 22), mouth="o")
    if S(29) <= t < E(29) + 0.2: st.update(eyes="wide", brows=(26, 26), mouth="o", handL=(-140, -170), lean=-6)
    if S(30) <= t: st.update(eyes="closed", brows=(16, 16), mouth="flat", sweat=True)
    if moving(GUP[1], GUP[1] + 0.01, t) or moving(ASIDE[0], ASIDE[1], t) or moving(BACKMID[0], BACKMID[1], t): st["walk"] = t * 9
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(-1.0, 0.0), brows=(10, 10), mouth="smile", tilt=0, rise=1.0, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if moving(HENTER[0], HENTER[1], t) or moving(HMOVE[0], HMOVE[1], t) or moving(ASIDE[0], ASIDE[1], t) or moving(BACKMID[0], BACKMID[1], t): st["walk"] = t * 9
    if S(1) <= t < E(1): st.update(brows=(14, -4), mouth="flat")
    if S(3) <= t < E(3): st.update(handL=(150, 30), handR=(-150, 30), brows=(-18, -18), mouth="o")
    if E(3) <= t < S(7): st.update(handL=(150, 30), handR=(-150, 30), brows=(-16, -16), mouth="flat")
    if HMOVE[0] <= t < S(7): st.update(look=(1.0, 0.0))
    if S(7) <= t < E(7): st.update(look=(1.0, 0.0), eyes="happy", mouth="smile", handR=(120, -150), brows=(16, 16), tilt=6)
    if S(8) <= t < E(8): st.update(look=(1.0, 0.0), eyes="happy", mouth="smile")
    if S(9) <= t < E(9): st.update(look=(1.0, 0.0), mouth="smirk", brows=(-6, 12), handR=(80, -120))
    if S(10) <= t < E(10): st.update(look=(-1.0, 0.0), mouth="smirk", brows=(-6, 12))
    if S(11) <= t < E(11): st.update(look=(1.0, 0.0), eyes="happy", mouth="smile", handL=(-120, -60), handR=(120, -60))
    for k, (a, b) in enumerate(GIVE):
        if a <= t < b: st.update(look=(1.0, 0.0), eyes="happy", mouth="smile", handR=(160, -60) if t < b - 0.25 else (200, -40))
    if E(14) <= t < S(18): st.update(look=(1.0, 0.0), mouth="smirk", brows=(-6, 12))
    if S(18) <= t < E(18): st.update(look=(1.0, 0.0), eyes="happy", mouth="smile", handL=(-120, -160), handR=(120, -160))
    if ASIDE[0] <= t < BACKMID[0]: st.update(look=(-1.0, 0.0))
    if S(19) <= t < E(19): st.update(brows=(-6, 12), mouth="smirk")
    if S(20) <= t < E(20): st.update(handL=(150, 30), handR=(-150, 30), brows=(-14, -14), mouth="flat")
    if S(21) <= t < E(21): st.update(handL=(150, 30), handR=(-150, 30), brows=(-10, 10), mouth="flat")
    if S(22) <= t < E(22): st.update(eyes="happy", mouth="smile", handL=(-120, -60), handR=(120, -60), tilt=6)
    if BACKMID[0] <= t < S(24): st.update(look=(1.0, 0.0), mouth="smirk")
    if S(24) <= t < SMILE[1]: st.update(look=(1.0, 0.0), eyes="happy", mouth="smile", handR=(120, -160), brows=(16, 16))
    if S(25) <= t < S(28): st.update(look=(1.0, 0.0), eyes="happy", mouth="smirk", brows=(-6, 12))
    if S(27) <= t < MOPGIVE[1]: st.update(look=(-1.0, 0.0), handR=(-20, -60) if t < MOPGIVE[0] else (-160, -40))
    if S(28) <= t: st.update(look=(-1.0, 0.0), mouth="smirk", brows=(-6, 12))
    if S(30) <= t: st.update(handR=(-140, -150), eyes="happy", mouth="smile")
    st["amp"] = amp("H", t)
    return st

def fr_state(k, t):
    who = "FKJ"[k]
    x = fr_x(k, t)
    st = dict(handL=REST_L, handR=REST_R, look=(-1.0, 0.0), brows=(12, 12), mouth="smile", tilt=0, rise=1.0, eyes="n")
    st["blink"] = ((t + k) % 3.9) < 0.12
    if FENTER[0] <= t < FENTER[1] + 0.25 * k and x > FX[k] + 2: st["walk"] = t * 9 + k
    if S(6) <= t < E(7): st.update(eyes="happy", mouth="smile")
    if k == 0 and S(8) <= t < E(8): st.update(handR=(120, -170), eyes="happy")                    # waves
    if S(9) <= t < S(12): st.update(brows=(16, 16), mouth="flat")
    for j, (a, b) in enumerate(GIVE):
        if j == k and a <= t: st.update(handL=(-150, -40), eyes="wide", brows=(22, 22), mouth="o" if t < b + 1.0 else "flat")
    if k == 2 and GIVE[2][0] + 0.2 <= t: st.update(handL=(-90, 40), handR=(-10, 40))               # holds basket
    if S(15) <= t < E(17): st.update(brows=(20, 20), mouth="flat", eyes="n")
    if k == 0 and S(15) <= t < E(15): st.update(handR=(130, -90), mouth="o")
    if k == 1 and S(17) <= t < E(17): st.update(handR=(130, -130), mouth="o", brows=(-6, 14))
    if CLEAN <= t:
        ph = math.sin((t - CLEAN) * (6 + k)) * 40
        if k == 0: st.update(handL=(-120 + ph, 120), handR=(-60 + ph, 60), look=(-0.3, 0.8))      # sweeping
        if k == 1: st.update(handL=(-140 + ph, 100), handR=(-70 + ph, 40), look=(-0.4, 0.8))      # mopping
        if k == 2: st.update(handL=(-90, 40 + ph * 0.2), handR=(-10, 40 + ph * 0.2), look=(0.4, 0.4))
        st.update(mouth="flat", brows=(14, 14), eyes="n")
    if S(23) <= t < E(23): st.update(look=(-1.0, 0.0), eyes="happy", mouth="smile")
    if SMILE[0] - 0.4 <= t < FROWN: st.update(look=(-1.0, 0.0), eyes="happy", mouth="smile", brows=(20, 20))
    if FROWN <= t < S(26) + 0.2: st.update(look=(-1.0, 0.0), eyes="n", mouth="flat", brows=(14, 14), sweat=True)
    if k == 2 and S(26) <= t < E(26): st.update(look=(-1.0, 0.0), mouth="flat", brows=(10, 16))
    if S(29) <= t: st.update(look=(-1.0, 0.0), eyes="happy", mouth="smile")                        # they laugh at him
    st["amp"] = amp(who, t)
    return st

def hands_world(x, st, kind):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    sh = 84 if kind == "girl" else 94
    return (x - sh + st["handL"][0], hip - 224 + st["handL"][1]), (x + sh + st["handR"][0], hip - 224 + st["handR"][1])

# ---------------------------------------------------------------- props
def broom(cv, hx, hy, foot, mop=False):
    bx = hx - 30
    cv.drawLine(hx + 20, hy - 120, bx, foot - 40, P(INK, stroke=16)); cv.drawLine(hx + 20, hy - 120, bx, foot - 40, P(C("c9874a"), stroke=9))
    if mop:
        for j in range(7):
            cv.drawLine(bx, foot - 40, bx - 60 + j * 20, foot + 10, P(INK, stroke=14)); cv.drawLine(bx, foot - 40, bx - 60 + j * 20, foot + 10, P(C("e8e4da"), stroke=8))
    else:
        b = poly([(bx - 22, foot - 50), (bx + 22, foot - 50), (bx + 60, foot + 10), (bx - 60, foot + 10)])
        cv.drawPath(b, P(C("f0c34a"))); cv.drawPath(b, P(INK, stroke=5))
        for j in range(5): cv.drawLine(bx - 40 + j * 20, foot - 20, bx - 48 + j * 24, foot + 8, P(C("c99a2a"), stroke=3))
def basket(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    b = poly([(-90, -30), (90, -30), (70, 60), (-70, 60)]); cv.drawPath(b, P(C("6aa1c9"))); cv.drawPath(b, P(INK, stroke=6))
    for j in range(4): cv.drawLine(-70 + j * 46, -20, -56 + j * 38, 52, P(C("4c86b0"), stroke=4))
    for (dx, col) in ((-40, "ff7aa8"), (10, "ffd23f"), (50, "ffffff")):
        cl = skia.Path(); cl.addOval(skia.Rect(dx - 34, -60, dx + 34, -20)); cv.drawPath(cl, P(C(col))); cv.drawPath(cl, P(INK, stroke=4))
    cv.restore()
def prop_in_hand(cv, kind, hx, hy, foot):
    if kind == 0: broom(cv, hx, hy, foot)
    elif kind == 1: broom(cv, hx, hy, foot, mop=True)
    else: basket(cv, hx, hy + 10, 0.9)

def label_chip(cv, x, y, txt, col, a=1.0, size=34):
    chip(cv, x, y, txt, a=a, col=col, fg="ffffff", size=size)

def draw_friend(cv, t, k):
    x = fr_x(k, t)
    if x > 1250: return
    st = fr_state(k, t); mod = (F1M, F2M, F3M)[k]
    cv.save(); cv.translate(x, 1600); cv.scale(FSC, FSC); cv.translate(-x, -1600 - 70)
    mod.draw_person(cv, t, st, x, "friend")
    lh, rh = hands_world(x, st, "friend")
    a, b = GIVE[k]
    if t >= b - 0.25:
        prop_in_hand(cv, k, lh[0] if k < 2 else (lh[0] + rh[0]) / 2, lh[1] if k < 2 else lh[1], 1600)
    cv.restore()

def flying_props(cv, t, gx, gs):
    lh, rh = hands_world(gx, gs, "girl")
    for k, (a, b) in enumerate(GIVE):
        if a <= t < b - 0.25:
            q = ss(a + 0.35, b - 0.25, t); tx = fr_x(k, t) - 94 * FSC; x = lerp(rh[0], tx, q); y = lerp(rh[1], 1020, q) - 80 * math.sin(math.pi * q)
            sc = ease_out_back(min(1, (t - a) * 4))
            cv.save(); cv.translate(x, y); cv.scale(sc, sc); cv.translate(-x, -y)
            prop_in_hand(cv, k, x, y, y + 420); cv.restore()
    if MOPGIVE[0] - 1.0 <= t < MOPGIVE[1]:
        q = ss(MOPGIVE[0], MOPGIVE[1], t); sc = ease_out_back(min(1, (t - MOPGIVE[0] + 1.0) * 4))
        x = lerp(rh[0], guy_x(t) + 74, q); y = lerp(rh[1], 1060, q)
        cv.save(); cv.translate(x, y); cv.scale(sc, sc); cv.translate(-x, -y); broom(cv, x, y, y + 470, mop=True); cv.restore()

def guy_mop(cv, t, ux, us):
    if t >= MOPGIVE[1]:
        lh, rh = hands_world(ux, us, "guy"); broom(cv, rh[0], rh[1], 1600, mop=True)

def job_tags(cv, t):
    for k, (lab, col) in enumerate((("SWEEPING", "f39c12"), ("KITCHEN", "3a7bd5"), ("LAUNDRY", "8e5bd0"))):
        a, b = GIVE[k]
        if b <= t < S(23):
            al = min(1, (t - b) * 5, (S(23) - t) * 5)
            label_chip(cv, fr_x(k, t), 735, lab, col, al, 26)

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 850)
def F_CU(k, z=2.1): return lambda t: (z, fr_x(k, t), 960)
WIDE = (1.0, 560, 1130)
ASIDE_SHOT = (1.55, 250, 960)

def camera(t):
    if t < S(1): return (1.2, 450, 1050)
    if HENTER[0] <= t < S(1) + 0.3: return WIDE
    if BELL - 0.1 <= t < S(6): return WIDE
    if S(7) <= t < S(8): return (1.15, 400, 1040)
    for a, b in GIVE:
        if a <= t < b: return (1.1, 640, 1060)
    if ASIDE[0] <= t < ASIDE[1]: return WIDE
    if ASIDE[1] <= t < BACKMID[0]:
        shots = [(ASIDE[1], ASIDE_SHOT), (S(20), H_CU(t, 1.9)), (S(21), G_CU(t, 1.9)), (S(22), H_CU(t, 1.9))]
        c = [s for a, s in shots if t >= a][-1]; return c
    if E(22) <= t < S(23): return (1.15, 700, 1060)
    if S(23) <= t < S(24): return (1.1, 560, 1060)
    if SMILE[0] <= t < S(26): return (1.1, 640, 1060) if t >= S(25) and t < E(25) else (1.15, 760, 1060)
    if MOPGIVE[0] <= t < S(28): return (1.4, 330, 1000)
    shots = [(1, H_CU), (2, G_CU), (3, H_CU), (4, G_CU), (5, G_CU), (6, lambda t: (1.1, 560, 1060)), (8, F_CU(0)), (9, H_CU), (10, G_CU), (11, H_CU),
             (14, H_CU), (15, F_CU(0)), (16, lambda t: G_CU(t, 2.0)), (17, F_CU(1)), (18, lambda t: (1.1, 600, 1060)),
             (24, H_CU), (25, H_CU), (26, F_CU(2, 2.1)), (27, lambda t: G_CU(t, 2.0)), (28, H_CU), (29, lambda t: G_CU(t, 2.2)), (30, H_CU)]
    cur = None
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    c = c(t)
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return (c[0] * (1 + 0.04 * q), c[1], c[2])

def shake(t):
    for a, amt in ((S(3), 10), (S(17), 8), (S(29), 16)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"BOYS'": "y", "NIGHT!": "y"}, 1: {"BOYS'": "b", "NIGHT?": "b"}, 2: {"INVITED": "y"}, 3: {"OUR": "b", "HOUSE": "b", "ASKING": "b"}, 4: {"RELAX,": "y", "FEW": "y"},
      5: {"PERFECT": "y", "TIMING!": "y"}, 6: {"WELCOME,": "y", "GENTLEMEN!": "y"}, 7: {"WELCOME,": "y"}, 8: {"SOPHIA!": "y"}, 9: {"FAVOUR.": "y"}, 10: {"FAVOUR?": "b"},
      11: {"HOUSE.": "y", "SERIOUS.": "y"}, 12: {"SWEEP": "y"}, 13: {"KITCHEN.": "y"}, 14: {"LAUNDRY.": "y"}, 15: {"HAPPENING?": "b"}, 16: {"DON'T": "b", "KNOW.": "b"},
      17: {"BOYS'": "b", "NIGHT!": "b"}, 18: {"WORKING": "y", "TOGETHER!": "y"}, 19: {"GUESTS!": "b"}, 20: {"OUR": "y", "HOUSE.": "y", "ASKED": "b"}, 21: {"CLEAN": "b"},
      22: {"HOME!": "y"}, 23: {"GO.": "y"}, 24: {"DINNER!": "y"}, 25: {"AFTER": "b", "CLEANING,": "b"}, 26: {"NEXT": "y", "MY": "y", "HOUSE.": "y"}, 27: {"AGREED.": "y"},
      28: {"HOST,": "y", "BATHROOM.": "b"}, 29: {"LIVE": "b", "HERE!": "b"}, 30: {"EXACTLY.": "y", "EVERYTHING": "y"}}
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
            if who in ("G", "H", "F", "K", "J"):
                chip(cv, 540, CAP_Y - 128, {"H": "SOPHIA", "G": "DANIEL", "F": "FRIEND 1", "K": "FRIEND 2", "J": "FRIEND 3"}[who], a=0.95, col="ffd23f" if who == "H" else "ffffff", fg="1a1a1a", size=30)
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





def bubble(cv, t, t0, t1, label, x, y, col="ffffff", fg="141414", size=70, rot=-6):
    if t0 <= t < t1:
        a, k = pop(t, t0, 0.3); a = min(a, (t1 - t) / 0.15)
        cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
        chip(cv, 0, 0, label, a=a, col=col, fg=fg, size=size)
        cv.restore()


TOP = ["When your boyfriend invites his friends over…", "WITHOUT ASKING HER"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def draw_tv_glow(cv, t):
    if t < GUP[0]:
        cv.drawCircle(GSIT, 900, 260, P(C("6ab0ff", 0.12 + 0.04 * math.sin(t * 13)), blur=60))

def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    CO.draw_room(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    draw_tv_glow(cv, t)
    for k in (2, 1, 0): draw_friend(cv, t, k)
    gs = girl_state(t); gx = girl_x(t)
    if gx < 1250: M.draw_person(cv, t, gs, gx, "girl")
    us = guy_state(t); ux = guy_x(t)
    M.draw_person(cv, t, us, ux, "guy")
    guy_mop(cv, t, ux, us)
    flying_props(cv, t, gx, gs)
    job_tags(cv, t)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    tag(cv, t, S(0), E(2), "BOYS' NIGHT", 340, col="3a7bd5", fg="ffffff", size=50)
    if BELL <= t < BELL + 1.0: bubble(cv, t, BELL, BELL + 1.0, "DING DONG!", 860, 560, col="ffd23f", fg="141414", size=72, rot=8)
    tag(cv, t, E(14) + 0.1, S(18), "BOYS' NIGHT → CLEANING NIGHT", 340, col="e8262a", fg="ffffff", size=46)
    tag(cv, t, S(25) + 0.4, S(26), "DINNER: AFTER CLEANING", 340, col="23a455", fg="ffffff", size=50)
    tag(cv, t, S(28) + 0.4, BLACK, "HOST DUTY: CLEAN THE BATHROOM", 340, col="e8262a", fg="ffffff", size=46)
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
