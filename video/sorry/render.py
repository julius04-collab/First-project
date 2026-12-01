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
def _o(cv, pth, col, w=5): cv.drawPath(pth, P(C(col))); cv.drawPath(pth, P(INK, stroke=w))
def rr(x0, y0, x1, y1, r): p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)); return p
def oval(x0, y0, x1, y1): p = skia.Path(); p.addOval(skia.Rect(x0, y0, x1, y1)); return p
def food(cv, kind, x, y, s=1.0, rot=0):
    cv.save(); cv.translate(x, y); cv.scale(s, s); cv.rotate(rot)
    if kind == "burger":
        _o(cv, rr(-60, 10, 60, 40, 14), "e8a14a"); _o(cv, rr(-66, -6, 66, 14, 8), "6b3a1f"); _o(cv, poly([(-70, -10), (70, -10), (60, 2), (40, -6), (20, 4), (0, -6), (-20, 4), (-40, -6), (-60, 2)]), "5cc04a", 4)
        _o(cv, skia.Path().addArc(skia.Rect(-62, -70, 62, 40), 180, 180) if False else oval(-62, -62, 62, 2), "f2b45a")
        for (a, b) in ((-30, -40), (0, -48), (28, -38), (-12, -30), (18, -24)): cv.drawOval(skia.Rect(a - 5, b - 3, a + 5, b + 3), P(C("fff4d6")))
    elif kind == "fries":
        for j, dx in enumerate((-30, -15, 0, 15, 30)): _o(cv, rr(dx - 7, -70 - (j % 2) * 12, dx + 7, 0, 3), "ffd23f", 4)
        _o(cv, poly([(-45, -20), (45, -20), (35, 50), (-35, 50)]), "e8262a")
        cv.drawCircle(0, 15, 12, P(C("ffd23f")))
    elif kind in ("shake_s", "shake_c"):
        col = "ff8fb8" if kind == "shake_s" else "7a4a2a"
        cv.drawLine(10, -60, 30, -110, P(INK, stroke=14)); cv.drawLine(10, -60, 30, -110, P(C("ff4f7b" if kind == "shake_s" else "ffffff"), stroke=8))
        _o(cv, oval(-42, -70, 42, -30), col); _o(cv, poly([(-40, -45), (40, -45), (28, 60), (-28, 60)]), "ffffff")
        _o(cv, poly([(-36, -20), (36, -20), (31, 20), (-31, 20)]), col, 3)
    elif kind == "pizza":
        _o(cv, rr(-80, -80, 80, 80, 8), "c8935a"); _o(cv, oval(-66, -66, 66, 66), "f1b54a", 4); cv.drawCircle(0, 0, 54, P(C("f6d266")))
        for (a, b) in ((-25, -20), (20, -30), (5, 15), (-30, 25), (32, 20)): cv.drawCircle(a, b, 11, P(C("d6402a")))
    elif kind == "rings":
        for (a, b) in ((-22, -45), (18, -55), (0, -30)):
            cv.drawCircle(a, b, 24, P(INK, stroke=18)); cv.drawCircle(a, b, 24, P(C("d9983f"), stroke=11))
        _o(cv, poly([(-50, -25), (50, -25), (40, 50), (-40, 50)]), "e8262a")
        text(cv, "RINGS", 0, 22, 22, C("ffffff"), tf=TF_BLACK)
    elif kind == "salad":
        for (a, b, r_) in ((-30, -20, 30), (5, -32, 32), (35, -18, 28), (-10, -10, 26)): _o(cv, oval(a - r_, b - r_ * 0.7, a + r_, b + r_ * 0.7), "5cc04a", 4)
        cv.drawCircle(18, -26, 9, P(C("e8262a"))); cv.drawCircle(-22, -24, 8, P(C("e8262a")))
        _o(cv, skia.Path(), "ffffff")
        b_ = skia.Path(); b_.moveTo(-70, -10); b_.quadTo(0, 90, 70, -10); b_.close(); _o(cv, b_, "ffffff")
    elif kind == "bag":
        _o(cv, poly([(-60, -60), (60, -60), (70, 80), (-70, 80)]), "c99a5e"); cv.drawPath(poly([(-60, -60), (-40, -80), (40, -80), (60, -60)]), P(C("b3864c")))
        cv.drawPath(poly([(-60, -60), (-40, -80), (40, -80), (60, -60)]), P(INK, stroke=5)); text(cv, "FOOD", 0, 20, 30, C("6b3a1f"), tf=TF_BLACK)
    cv.restore()

def choc(cv, x, y, s=1.0, rot=0, bitten=True):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    pth = skia.Path(); pth.addRRect(skia.RRect.MakeRectXY(skia.Rect(-110, -50, 110, 50), 10, 10))
    if bitten:
        for (bx, by) in ((110, -30), (110, 10), (95, 45)):
            c = skia.Path(); c.addCircle(bx, by, 26); pth = skia.Op(pth, c, skia.PathOp.kDifference_PathOp)
    cv.drawPath(pth, P(C("6b3a1f"))); cv.drawPath(pth, P(INK, stroke=6))
    for gx in (-70, -20, 30):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(gx - 20, -36, gx + 20, -4), 5, 5), P(C("845030")))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(gx - 20, 4, gx + 20, 36), 5, 5), P(C("845030")))
    w = poly([(-130, -58), (-40, -58), (-40, 58), (-130, 58)]); cv.drawPath(w, P(C("e8262a"))); cv.drawPath(w, P(INK, stroke=6))
    text(cv, "CHOC", -85, 10, 26, C("ffffff"), tf=TF_BLACK)
    cv.restore()

GX0, HX0, GX1, HX1 = 250.0, 830.0, 420.0, 660.0
LOOKAWAY = (E(5), S(6))
CLOSER = (E(23) + 0.1, S(24) - 0.05)
HUG = (E(25) + 0.05, E(27) + 0.1)
PULL = (E(27) + 0.1, E(27) + 0.45)
GRAB = (E(32) + 0.05, E(32) + 0.6)
SWING = E(33) + 0.05
BLACK = SWING + 0.55
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (11, 13, 14, 15, 16, 18, 21, 29, 32, 33)
LAP_L, LAP_R = (60, 70), (-60, 70)

def hugk(t): return ss(HUG[0], HUG[0] + 0.35, t) * (1 - ss(PULL[0], PULL[1], t))
def guy_x(t): return lerp(GX0, GX1, ss(CLOSER[0], CLOSER[1], t)) + 40 * hugk(t)
def girl_x(t): return lerp(HX0, HX1, ss(CLOSER[0], CLOSER[1], t)) - 40 * hugk(t)

def guy_state(t):
    st = dict(handL=(60, -110), handR=(-40, 120), look=(0.2, 0.5), brows=(10, 10), mouth="flat", grass="mouth", tilt=0, rise=0.0, phone=True)
    st["blink"] = (t % 3.7) < 0.12
    if 0.8 <= t < S(0): st.update(eyes="closed", bob=-10 * math.sin(math.pi * ss(0.8, S(0), t)))          # deep breath
    if S(0) <= t < LOOKAWAY[0]: st.update(look=(1.0, 0.0), brows=(16, 16))
    if S(2) <= t < E(2): st.update(handR=(120, -60), mouth="smile")
    if S(4) <= t < E(4): st.update(look=(0.2, 0.5), mouth="flat", brows=(8, 8))
    if S(5) <= t < E(5): st.update(look=(1.0, 0.0), brows=(-10, -10), mouth="flat")
    if LOOKAWAY[0] <= t < S(6): st.update(look=(-1.0, 0.0), brows=(-8, -8), tilt=-8)
    if S(6) <= t: st.update(phone=False, handL=REST_L, handR=REST_R, look=(1.0, 0.0))
    if S(6) <= t < E(6): st.update(handR=(120, -80), brows=(16, 16))
    if S(8) <= t < E(8): st.update(handR=(130, -60), handL=(-40, -140), brows=(18, 18), mouth="flat")   # rubs neck
    if S(10) <= t < E(10): st.update(handL=(-130, -60), handR=(130, -60), mouth="smile", brows=(18, 18))
    if S(11) <= t < E(11): st.update(eyes="wide", brows=(22, 22), mouth="o")
    if S(12) <= t < E(12): st.update(handR=(150, -60), mouth="flat")
    if S(14) <= t < E(14): st.update(handR=(-40, -140), brows=(-12, -12), mouth="o", lean=6)
    if S(16) <= t < E(16): st.update(handL=(-130, -150), handR=(130, -150), brows=(-10, -10), mouth="o", lean=6)
    if S(17) <= t < S(18): st.update(brows=(16, 16), mouth="smile")
    if S(18) <= t < E(18) + 0.2: st.update(eyes="wide", brows=(26, 26), mouth="o", handL=(-130, -160), handR=(130, -160), lean=8)
    if S(19) <= t < E(19): st.update(eyes="wide", brows=(20, 20), mouth="flat", sweat=True)
    if S(20) <= t < E(20): st.update(handR=(120, -80), mouth="smile", brows=(18, 18), sweat=True)
    if S(21) <= t < E(21): st.update(eyes="wide", brows=(24, 24), mouth="o", lean=-8, sweat=True)
    if E(21) <= t < S(22): st.update(eyes="n", brows=(10, 10), mouth="flat")
    if S(22) <= t < E(22): st.update(handL=(-130, -60), handR=(130, -60), brows=(18, 18), mouth="flat")
    if CLOSER[0] <= t < CLOSER[1]: st.update(mouth="smile", brows=(16, 16))
    if S(24) <= t < HUG[0]: st.update(handR=(140, -40), mouth="smile", brows=(16, 16))                      # offers hand
    k = hugk(t)
    if k > 0: st.update(handR=(lerp(30, 160, k), lerp(175, -10, k)), handL=(lerp(-30, 60, k), lerp(175, 80, k)), eyes="happy", mouth="smile", lean=8 * k, tilt=10 * k)
    if PULL[0] <= t: st.update(mouth="smirk", brows=(-6, 14), handR=(120, -120) if S(28) <= t < E(28) else REST_R)
    if S(30) <= t < E(30): st.update(eyes="closed", mouth="flat", brows=(14, 14), handR=REST_R)
    if S(31) <= t < E(31): st.update(eyes="wide", brows=(20, 20), mouth="flat", handR=REST_R)
    if S(32) <= t < E(32) + 0.1: st.update(eyes="wide", brows=(26, 26), mouth="o", handL=(-130, -160), handR=(130, -160))
    if GRAB[0] <= t: st.update(eyes="wide", brows=(26, 26), mouth="o", sweat=True, lean=-10, handL=(-130, -120), handR=(130, -120))
    if SWING <= t: st.update(eyes="closed", lean=-18, tilt=-14)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=LAP_L, handR=(-50, -110), look=(-0.2, 0.5), brows=(-6, -6), mouth="flat", tilt=0, rise=0.0, eyes="n", phone=True)
    st["blink"] = (t % 4.1) < 0.12
    if S(1) <= t < E(1): st.update(look=(-1.0, 0.0), brows=(-10, 10))
    if S(3) <= t < E(4): st.update(look=(-1.0, 0.0), brows=(14, 14), mouth="flat")
    if S(5) <= t < E(5): st.update(look=(-0.2, 0.5), brows=(-10, -10), mouth="smirk")
    if LOOKAWAY[0] <= t < S(6): st.update(look=(1.0, 0.0), brows=(-10, -10), tilt=8)
    if S(6) <= t: st.update(phone=False, handL=LAP_L, handR=LAP_R, look=(-1.0, 0.0), brows=(-6, 10))
    if S(7) <= t < E(9): st.update(handL=(150, 30), handR=(-150, 30), mouth="flat", brows=(-8, 12))
    if S(11) <= t < E(11): st.update(handL=(-130, -150), handR=(130, -150), mouth="o", brows=(-18, -18))
    if S(13) <= t < E(13): st.update(handR=(-140, -100), mouth="o", brows=(-16, -16), lean=-6)
    if S(15) <= t < E(15): st.update(handR=(-200, -60), mouth="o", brows=(-18, -18), lean=-6)
    if S(17) <= t < E(17): st.update(handL=(60, -40), handR=(-60, -40), eyes="closed", mouth="flat", brows=(14, 14))
    if S(18) <= t < E(18): st.update(eyes="wide", brows=(18, 18), mouth="flat", sweat=True)
    if S(19) <= t < E(19): st.update(handR=(-140, -60), brows=(14, 14), mouth="smile")
    if S(20) <= t < E(20): st.update(eyes="wide", brows=(18, 18), mouth="flat")
    if S(21) <= t < E(21): st.update(eyes="wide", brows=(-24, -24), mouth="o", handL=(-130, -160), handR=(130, -160), lean=-8)
    if E(21) <= t < S(22): st.update(eyes="n", brows=(-10, -10), mouth="flat")
    if S(23) <= t < E(23): st.update(eyes="closed", brows=(14, 14), mouth="flat")
    if CLOSER[0] <= t < HUG[0]: st.update(mouth="smile", brows=(14, 14), handL=LAP_L, handR=LAP_R)
    if S(25) <= t < HUG[0]: st.update(handR=(-140, -40))
    k = hugk(t)
    if k > 0: st.update(handL=(lerp(60, -160, k), lerp(70, -10, k)), handR=(lerp(-60, -60, k), lerp(70, 80, k)), eyes="happy", mouth="smile", lean=-8 * k, tilt=-10 * k)
    if PULL[0] <= t: st.update(handL=LAP_L, handR=LAP_R, eyes="n", brows=(-6, 10), mouth="flat")
    if S(29) <= t < E(29): st.update(handR=(-160, -80), mouth="o", brows=(-14, -14))
    if S(31) <= t < E(31): st.update(mouth="smirk", brows=(-6, 14), handL=(150, 30), handR=(-150, 30))
    if S(32) <= t < GRAB[0]: st.update(brows=(-18, -18), mouth="flat")
    if GRAB[0] <= t: st.update(handL=(lerp(60, -40, ss(GRAB[0], GRAB[1], t)), lerp(70, -260, ss(GRAB[0], GRAB[1], t))), handR=(lerp(60, 80, ss(GRAB[0], GRAB[1], t)), lerp(-40, -260, ss(GRAB[0], GRAB[1], t))),
                               brows=(-24, -24), mouth="smirk", eyes="n", look=(-1.0, 0.0))
    if SWING <= t: st.update(handL=(-260, -60), handR=(-160, -60), lean=-14)
    st["amp"] = amp("H", t)
    return st

def hands_world(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    sh = 84 if girl else 94
    return (x - sh + st["handL"][0], hip - 224 + st["handL"][1]), (x + sh + st["handR"][0], hip - 224 + st["handR"][1])

def cushion(cv, t, gx, gs):
    """the green cushion: on the couch, then in her hands"""
    if t < GRAB[0] + 0.15: return
    cv.drawRect(skia.Rect(788, 1080, 978, 1290), P(C("e46f4a")))
    lh, rh = hands_world(gx, gs, True)
    x, y = (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 - 40
    cv.save(); cv.translate(x, y); cv.rotate(-20 if t < SWING else -60)
    r = skia.RRect.MakeRectXY(skia.Rect(-80, -80, 80, 80), 30, 30)
    cv.drawRRect(r, P(C("7ec8a0"))); cv.drawRRect(r, P(INK, stroke=6)); cv.restore()

def hearts(cv, t, x, y):
    if not (HUG[0] + 0.2 <= t < PULL[0]): return
    for j in range(5):
        q = ((t - HUG[0]) * 0.7 + j / 5) % 1
        M.heart(cv, x - 80 + j * 40 + 20 * math.sin(t * 3 + j), y - 200 * q, 0.6 * (1 - q) + 0.3)

# ---------------------------------------------------------------- graphics
def scores(t):
    d = 1 if S(6) + 0.3 <= t < S(11) else 0
    if S(20) + 0.3 <= t: d = 1
    h = 1 if S(17) + 0.5 <= t else 0
    if S(33) <= t: d = 0
    return d, h
def scoreboard(cv, t):
    if not (S(6) <= t < BLACK): return
    d, h = scores(t); al = min(1, (t - S(6)) * 4)
    w, y = 560, 312
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, y, 540 + w / 2, y + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("1d1d24", al))); cv.drawRRect(r, P(C("ffd23f", al), stroke=5))
    text(cv, "APOLOGY SCORE", 540, y + 30, 26, C("ffd23f", al), tf=TF_BLACK)
    text(cv, "DANIEL", 540 - 170, y + 76, 34, C("ffffff", al), tf=TF_BLACK); text(cv, "SOPHIA", 540 + 170, y + 76, 34, C("ffffff", al), tf=TF_BLACK)
    text(cv, f"{d}  –  {h}", 540, y + 80, 48, C("ffffff", al), tf=TF_BLACK)

def crime_cards(cv, t):
    cards = [(S(17) + 1.2, 300, "pizza", "SHE ATE HIS PIZZA"), (S(21) + 0.4, 780, "choc", "HE ATE HER CHOCOLATE")]
    for t0, x, kind, lab in cards:
        if not (t0 <= t < E(23)): continue
        q = ease_out_back(min(1, (t - t0) * 4)); al = min(1, (E(23) - t) * 5)
        cv.save(); cv.translate(x, 1160); cv.rotate(-5 if x < 540 else 5); cv.scale(0.75 * q, 0.75 * q)
        r = skia.RRect.MakeRectXY(skia.Rect(-210, -110, 210, 120), 20, 20)
        cv.drawRRect(r, P(C("000000", 0.3 * al), blur=12)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=6))
        text(cv, "GUILTY!", 0, -66, 40, C("e8262a", al), tf=TF_BLACK)
        if kind == "pizza": food(cv, "pizza", 0, 14, 0.75)
        else: choc(cv, 0, 14, 0.75)
        text(cv, lab, 0, 100, 28, C("141414", al), tf=TF_BLACK)
        cv.restore()

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990)
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 1040)
WIDE = (1.0, 560, 1130)
TWO = (1.35, 540, 1040)

def camera(t):
    if t < S(0): return WIDE
    if LOOKAWAY[0] <= t < S(6): return WIDE
    if E(21) <= t < S(22): return (1.15, 540, 1080)
    if CLOSER[0] <= t < S(28): return TWO if t < HUG[0] else (1.6, 540, 1010)
    if GRAB[0] <= t: return (1.45, 540, 1000)
    shots = [(0, G_CU), (1, H_CU), (2, G_CU), (3, H_CU), (4, G_CU), (5, H_CU), (6, G_CU), (7, H_CU), (8, G_CU), (9, H_CU), (10, G_CU), (11, lambda t: H_CU(t, 2.0)),
             (12, G_CU), (13, H_CU), (14, G_CU), (15, H_CU), (16, G_CU), (17, H_CU), (18, lambda t: G_CU(t, 2.2)), (19, H_CU), (20, G_CU), (21, lambda t: H_CU(t, 2.2)),
             (22, G_CU), (23, H_CU), (28, G_CU), (29, H_CU), (30, G_CU), (31, H_CU), (32, lambda t: G_CU(t, 2.2))]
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
    for a, amt in ((S(11), 8), (S(18), 14), (S(21), 14), (S(32), 12), (SWING + 0.15, 18)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"BABE…": "y"}, 1: {"WHAT?": "y"}, 2: {"SAY…": "y"}, 3: {"YES?": "y"}, 4: {"NEVER": "b", "MIND.": "b"}, 5: {"WASN'T": "b", "LISTENING": "b"}, 6: {"SORRY.": "y"},
      7: {"WHAT?": "y"}, 8: {"HAPPENED.": "y"}, 9: {"SPECIFICS.": "y"}, 10: {"WHATEVER": "b", "UPSET.": "y"}, 11: {"NOT": "b", "APOLOGY!": "b"}, 12: {"FIRST.": "y"},
      13: {"ABOUT": "y"}, 14: {"STARTED!": "b"}, 15: {"STOPPED!": "b"}, 16: {"COURAGE!": "y"}, 17: {"PIZZA.": "b", "SORRY": "y"}, 18: {"ATE": "b", "PIZZA?!": "b"},
      19: {"CHOCOLATE!": "b"}, 20: {"GOING": "y"}, 21: {"CHOCOLATE": "b", "TOO?!": "b"}, 22: {"TERRIBLE": "b", "PEOPLE?": "b"}, 23: {"APPARENTLY.": "y"}, 24: {"TRUCE?": "y"},
      25: {"TRUCE.": "y"}, 26: {"FORGIVE": "y"}, 27: {"FORGIVE": "y"}, 28: {"PIZZA.": "y", "OWE": "b"}, 29: {"OWE": "b", "CHOCOLATE!": "b"}, 30: {"BOTH.": "y"},
      31: {"DELIVERY.": "b", "PAYING": "b"}, 32: {"EVERYTHING?!": "b", "PAYING": "b"}, 33: {"TAKE": "b", "BACK": "b", "APOLOGY!": "b"}}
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




def bubble(cv, t, t0, t1, label, x, y, col="ffffff", fg="141414", size=70, rot=-6):
    if t0 <= t < t1:
        a, k = pop(t, t0, 0.3); a = min(a, (t1 - t) / 0.15)
        cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
        chip(cv, 0, 0, label, a=a, col=col, fg=fg, size=size)
        cv.restore()


TOP = ["When you both try to apologise first…", "PRIDE VS PIZZA"]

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
    CO.draw_room(cv, t); CO.draw_couch_back(cv)
    if t >= GRAB[0] + 0.15: cv.drawRect(skia.Rect(788, 1080, 978, 1290), P(C("e46f4a")))
    CO.draw_couch_front(cv)
    us = guy_state(t); ux = guy_x(t); gs = girl_state(t); gx = girl_x(t)
    if hugk(t) > 0:
        M.draw_person(cv, t, gs, gx, "girl"); M.draw_person(cv, t, us, ux, "guy")
    else:
        M.draw_person(cv, t, us, ux, "guy"); M.draw_person(cv, t, gs, gx, "girl")
    cushion(cv, t, gx, gs)
    hearts(cv, t, (ux + gx) / 2, 760)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    scoreboard(cv, t)
    tag(cv, t, S(11) + 0.2, E(11) + 0.6, "APOLOGY REJECTED", 470, col="e8262a", fg="ffffff", size=54)
    tag(cv, t, E(21) + 0.1, S(23), "BOTH GUILTY", 470, col="e8262a", fg="ffffff", size=54)
    tag(cv, t, S(24), PULL[0], "TRUCE", 470, col="23a455", fg="ffffff", size=60)
    tag(cv, t, S(32), BLACK, "TRUCE: CANCELLED", 470, col="e8262a", fg="ffffff", size=56)
    crime_cards(cv, t)
    if SWING + 0.1 <= t < BLACK: bubble(cv, t, SWING + 0.1, BLACK, "BONK!", 380, 820, col="ffd23f", fg="141414", size=110, rot=-10)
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
