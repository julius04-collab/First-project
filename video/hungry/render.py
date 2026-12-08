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
_s = open(os.path.join(HERE, "..", "mia", "render.py")).read()
def _rep(a, b):
    global _s
    assert a in _s, a; _s = _s.replace(a, b)
_rep('TEE = "7d8494" if friend else "161616"', 'TEE = "7d8494" if friend else ("f4f4f4" if st.get("waiter") else "161616")')
_rep('cv.drawPath(shorts, P(C("4f7fb0")))', 'cv.drawPath(shorts, P(C("26262c" if st.get("waiter") else "4f7fb0")))')
_rep('cv.drawPath(cuff, P(C("6f9fcc")))', 'cv.drawPath(cuff, P(C("3a3a42" if st.get("waiter") else "6f9fcc")))')
_rep('    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n',
     '    if st.get("waiter"):\n'
     '        bc = rot(0, -228)\n'
     '        for k in (-1, 1):\n'
     '            bt = poly([(bc[0], bc[1]), (bc[0] + k * 34, bc[1] - 18), (bc[0] + k * 34, bc[1] + 18)]); cv.drawPath(bt, P(C("141414")))\n'
     '        cv.drawCircle(bc[0], bc[1], 8, P(C("141414")))\n'
     '        for yy in (-170, -110, -50): p_ = rot(0, yy); cv.drawCircle(p_[0], p_[1], 6, P(C("141414")))\n'
     '    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n')
MW = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_w", loader=None)); MW.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_s, "mia_w", "exec"), MW.__dict__)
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

WHITE = C("ffffff")
GSEAT, HSEAT, WX, HNEW = 320.0, 760.0, 975.0, 940.0
W_LEAVE1 = (E(4) + 0.1, E(4) + 0.8)
W_FOOD = (E(5) - 0.3, E(5) + 0.4)
W_LEAVE2 = (E(5) + 0.55, E(5) + 1.2)
BITE1 = (E(5) + 1.0, E(5) + 1.7)
EYES = (E(5) + 0.8, S(6))
HUGE = (E(8) + 0.05, S(9))
PULL = (S(12), S(12) + 0.5)
GRAB = (E(13) + 0.05, S(14))
PUTBACK = (E(16) + 0.1, S(17) - 0.1)
W_BACK = (S(17) - 0.9, S(17) - 0.1)
DRAMA = (E(18), S(19))
W_LEAVE3 = (E(20) + 0.05, E(20) + 0.7)
MOVE = (E(22) + 0.05, S(23) + 0.4)
BLACK = TOTAL - 0.45
REST_L, REST_R = (-30, 175), (30, 175)
FOLD_L, FOLD_R = (60, 60), (-60, 60)
ANGRY = (9, 11, 12, 14, 16, 19, 21)
PLATE0, FRIES0, DRINK0 = (640.0, 1252.0), (575.0, 1250.0), (740.0, 1262.0)

def standk(t): return ss(MOVE[0], MOVE[0] + 0.3, t) * (1 - ss(MOVE[1] - 0.3, MOVE[1], t))
def guy_x(t): return GSEAT
def girl_x(t): return lerp(HSEAT, HNEW, ss(MOVE[0] + 0.25, MOVE[1] - 0.3, t))
def waiter_x(t):
    x = lerp(1350, WX, ss(0.0, 1.2, t))
    x = lerp(x, 1350, ss(*W_LEAVE1, t))
    if W_FOOD[0] - 0.4 <= t: x = lerp(1350, WX, ss(W_FOOD[0] - 0.4, W_FOOD[0] + 0.3, t)) if t < W_LEAVE2[0] else lerp(WX, 1350, ss(*W_LEAVE2, t))
    if W_BACK[0] <= t: x = lerp(1350, WX, ss(*W_BACK, t)) if t < W_LEAVE3[0] else lerp(WX, 1350, ss(*W_LEAVE3, t))
    return x
def moving(fn, t): return abs(fn(t + 0.03) - fn(t - 0.03)) > 2

def hands_world(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])

def huge_k(t): return math.sin(math.pi * ss(HUGE[0], HUGE[1] - 0.05, t))
def grab_k(t):
    if t < GRAB[0]: return 0.0
    if t < PUTBACK[0]: return math.sin(math.pi * 0.5 * ss(GRAB[0], GRAB[0] + 0.35, t)) * (1 - 0.6 * ss(GRAB[0] + 0.35, GRAB[1], t))
    return 0.4 + 0.6 * ss(PUTBACK[0], PUTBACK[0] + 1.0, t) if t < PUTBACK[1] - 0.05 else 0.0

def guy_state(t):
    st = dict(handL=(60, 100), handR=(-60, 100), look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=0.0)
    st["blink"] = (t % 3.7) < 0.12
    if S(1) <= t < E(1): st.update(handR=(140, -40), eyes="closed", mouth="smirk", brows=(14, 14), tilt=-6)       # confident refusal
    if S(3) <= t < E(3): st.update(handR=(140, -120), handL=(-120, -60), eyes="happy", mouth="smile", brows=(16, 16))
    if S(5) <= t < E(5): st.update(handR=(130, -40), eyes="happy", mouth="smile")
    if W_FOOD[1] <= t < S(6):
        st.update(look=(0.8, 0.6), eyes="wide", brows=(18, 18), mouth="flat")
        if BITE1[0] <= t < BITE1[1] + 0.2: st.update(look=(1.0, -0.2 - 0.5 * math.sin(math.pi * ss(BITE1[0], BITE1[1], t))), mouth="o")   # eyes follow the burger
    if S(6) <= t < S(9): st.update(look=(0.8, 0.5), brows=(16, 16), mouth="smile", eyes="n")
    if S(8) <= t < E(8): st.update(handR=(140, -40), mouth="smile")
    if HUGE[0] <= t < S(9):
        k = huge_k(t); mid = ss(HUGE[0] + 0.35, HUGE[0] + 0.5, t) * (1 - ss(HUGE[1] - 0.35, HUGE[1] - 0.2, t))
        st.update(lean=24 * k, handR=(lerp(-60, 300, k) if mid < 0.5 else lerp(-60, 60, mid), lerp(100, 20, k) if mid < 0.5 else lerp(100, -200, mid)), look=(1.0, 0.3), eyes="n", brows=(-6, 20), mouth="o", burger=mid >= 0.5)
    if S(9) <= t < S(10): st.update(mouth="o" if (t * 7) % 1 < 0.5 else "flat", eyes="happy", brows=(14, 14), look=(1.0, 0.0))   # chewing
    if S(10) <= t < E(10): st.update(handR=(140, -100), eyes="n", mouth="smile", brows=(18, 18), tilt=6)
    if S(11) <= t < S(12): st.update(eyes="happy", mouth="grin", brows=(16, 16))
    if S(12) <= t < S(13): st.update(eyes="wide", brows=(20, 20), mouth="flat")
    if S(13) <= t < E(13): st.update(handR=(140, -60), handL=(-120, -60), brows=(14, 14), mouth="smile")
    if GRAB[0] <= t < PUTBACK[1]:
        k = grab_k(t)
        st.update(lean=20 * k, handR=(lerp(-60, 330, k), lerp(100, 30, k)), look=(1.0, 0.2), eyes="n", brows=(-6, 20), mouth="smirk", fries=True)
    if S(14) <= t < S(15): st.update(eyes="wide", brows=(24, 24), mouth="o")
    if S(15) <= t < E(15): st.update(eyes="happy", mouth="smile", brows=(18, 18), tilt=6)
    if S(16) <= t < E(16): st.update(eyes="wide", brows=(22, 22), mouth="flat")
    if PUTBACK[0] <= t < PUTBACK[1]: st.update(eyes="n", brows=(14, 14), mouth="flat", look=(1.0, 0.4))
    if S(17) <= t < S(18): st.update(look=(1.0, -0.3), brows=(14, 14), mouth="smile")
    if S(18) <= t < E(18): st.update(look=(1.0, -0.4), handR=(140, -150), eyes="happy", mouth="grin", brows=(18, 18))
    if DRAMA[0] <= t < S(19): st.update(look=(1.0, -0.3), eyes="happy", mouth="smile", brows=(16, 16))
    if S(19) <= t < S(20): st.update(look=(1.0, 0.0), eyes="n", brows=(16, 16), mouth="flat")
    if S(20) <= t < E(20): st.update(handR=(140, -60), eyes="happy", mouth="smile", brows=(14, 14))
    if S(21) <= t < S(22): st.update(eyes="n", brows=(14, 14), mouth="flat")
    if S(22) <= t < E(22): st.update(handR=(140, -130), handL=(-30, 175), eyes="n", mouth="smile", brows=(18, 18), tilt=6)
    if MOVE[0] <= t: st.update(look=(1.0, 0.0), eyes="wide", brows=(20, 20), mouth="flat", tilt=0)
    if S(23) <= t: st.update(handL=(-150, -60), handR=(150, -60), brows=(24, 8), mouth="o", tilt=8)
    if E(23) <= t: st.update(mouth="flat", brows=(26, -4), eyes="n", tilt=10)            # confused
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(60, 100), handR=(-60, 100), look=(-1.0, 0.0), brows=(14, 14), mouth="smile", tilt=4, rise=standk(t), eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if t < S(0): st.update(look=(1.0, -0.3))
    if S(0) <= t < E(0): st.update(handR=(-140, -60), eyes="happy")
    if S(2) <= t < E(2): st.update(brows=(14, -4), mouth="flat")
    if S(4) <= t < E(4): st.update(look=(1.0, -0.3), handR=(120, -120), eyes="happy")
    if W_FOOD[1] <= t < S(6): st.update(look=(-0.3, 0.6), eyes="happy")
    if BITE1[0] <= t < BITE1[1]:
        k = math.sin(math.pi * ss(BITE1[0], BITE1[1], t))
        st.update(handR=(lerp(-60, -110, k), lerp(60, -150, k)), burger=True, eyes="happy", mouth="o" if k > 0.8 else "smile")
    if BITE1[1] <= t < S(6): st.update(mouth="o" if (t * 7) % 1 < 0.5 else "flat", eyes="happy")
    if S(7) <= t < E(7): st.update(eyes="happy", mouth="smile", brows=(16, 16))
    if HUGE[0] <= t < S(9): st.update(eyes="wide", brows=(-20, 26), mouth="o", handL=(-120, -150), handR=(-60, 60), lean=-6)    # shocked
    if S(9) <= t < E(9): st.update(handR=(-160, -60), brows=(-16, 10), mouth="o")
    if S(10) <= t < S(11): st.update(brows=(-14, -14), mouth="flat")
    if S(11) <= t < E(11): st.update(handL=(-130, -170), handR=(130, -170), brows=(-26, -26), mouth="o", tilt=0)
    if PULL[0] <= t < MOVE[0]: st.update(handL=(-30, 80), handR=(-150, 80), lean=-6)                                     # guarding the plate
    if S(12) <= t < E(12): st.update(brows=(-24, -24), mouth="o")
    if S(13) <= t < GRAB[0]: st.update(brows=(-14, 10), mouth="flat")
    if GRAB[0] <= t < S(14): st.update(eyes="wide", brows=(-20, 20), mouth="o")
    if S(14) <= t < E(14): st.update(handR=(-170, -80), brows=(-28, -28), mouth="o")
    if S(15) <= t < S(16): st.update(eyes="n", brows=(-18, -18), mouth="flat")
    if S(16) <= t < E(16): st.update(handR=(-170, -60), brows=(-24, -24), mouth="o")
    if PUTBACK[0] <= t < S(17): st.update(eyes="n", brows=(-14, -14), mouth="smirk")
    if S(17) <= t < S(18): st.update(look=(1.0, -0.3), eyes="happy", mouth="smile")
    if S(18) <= t < E(18): st.update(look=(-1.0, 0.0), eyes="wide", brows=(-10, 20), mouth="flat")
    if DRAMA[0] <= t < S(19): st.update(look=(-1.0, 0.0), eyes="n", brows=(-24, -24), mouth="flat", tilt=-8)                 # the stare
    if S(19) <= t < E(19): st.update(handR=(-170, -80), brows=(-28, -28), mouth="o", tilt=0, eyes="wide")
    if S(20) <= t < S(21): st.update(brows=(-14, 10), mouth="flat")
    if S(21) <= t < E(21): st.update(handR=(-160, -60), brows=(-22, -22), mouth="o")
    if S(22) <= t < MOVE[0]: st.update(eyes="n", brows=(-18, -18), mouth="flat")
    if MOVE[0] <= t:
        st.update(handL=(60, 70), handR=(-60, 70), look=(1.0, 0.0), brows=(-14, -14), mouth="flat", carry=True)
        if moving(girl_x, t): st["walk"] = t * 9
    if S(23) <= t: st.update(look=(-1.0, 0.0))
    if S(24) <= t: st.update(handL=(60, 60), handR=(-60, 60), eyes="n", brows=(-10, 10), mouth="smirk", tilt=-8, look=(-1.0, 0.0))
    if E(24) <= t: st.update(eyes="happy", mouth="smile", look=(0.0, 0.5), tilt=8)
    st["amp"] = amp("H", t)
    return st

def waiter_state(t):
    st = dict(handL=(60, 60), handR=(-60, 60), look=(-1.0, 0.0), brows=(12, 12), mouth="smile", tilt=0, rise=1.0, eyes="n", waiter=True, grass=None)
    st["blink"] = (t % 3.3) < 0.12
    if 1000 < waiter_x(t) < 1340: st["walk"] = t * 9
    if t < W_LEAVE1[0] or W_BACK[1] <= t < W_LEAVE3[0]: st.update(handR=(40, -150), handL=(-20, -110), pad_=True)               # notepad
    if W_FOOD[0] - 0.4 <= t < W_LEAVE2[0]: st.update(handR=(-120, -40), handL=(-30, 175))
    if S(18) <= t < S(19): st.update(handL=(-20 + 8 * math.sin(t * 25), -110))
    if DRAMA[0] <= t < S(19): st.update(eyes="n", brows=(20, 4), mouth="flat", look=(-1.0, 0.0))
    if S(21) <= t < W_LEAVE3[0] + 0.1: st.update(look=(-1.0, 0.0))
    st["amp"] = amp("W", t)
    return st

# ---------------------------------------------------------------- diner set
def draw_diner(cv, t):
    cv.drawRect(skia.Rect(-200, -400, W + 200, 1430), P(C("f7ecd6")))
    cv.drawRect(skia.Rect(-200, 1040, W + 200, 1430), P(C("d64545"))); cv.drawRect(skia.Rect(-200, 1030, W + 200, 1056), P(C("ffffff"))); cv.drawLine(-200, 1030, W + 200, 1030, P(INK, stroke=4))
    for x in range(-160, W + 200, 90): cv.drawLine(x, 1070, x, 1420, P(C("c03a3a"), stroke=6))
    # neon sign
    gl = 0.75 + 0.25 * (math.sin(t * 9) > -0.8)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(330, 540, 750, 680), 30, 30), P(C("2a1a2e"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(330, 540, 750, 680), 30, 30), P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(330, 540, 750, 680), 30, 30), P(C("ff4f9a", 0.35 * gl), blur=30))
    text(cv, "BURGERS", 540, 636, 76, C("ff7ab8", gl), tf=TF_BLACK, stroke=4, stroke_col=C("ffffff", 0.7 * gl))
    # window (daytime street)
    wr = skia.Rect(40, 520, 280, 900)
    cv.drawRRect(skia.RRect.MakeRectXY(wr, 14, 14), P(C("c0c6cc")))
    cv.drawRect(skia.Rect(56, 536, 264, 884), P(0, shader=lin(0, 536, 0, 884, [C("7fc8f8"), C("d6f0ff")], [0, 1])))
    cv.drawRect(skia.Rect(56, 760, 264, 884), P(C("9aa3ad")))
    cv.drawRect(skia.Rect(80, 660, 150, 760), P(C("e8a33d"))); cv.drawRect(skia.Rect(170, 620, 250, 760), P(C("6fae9a")))
    cv.drawLine(160, 536, 160, 884, P(C("c0c6cc"), stroke=8))
    cv.drawRRect(skia.RRect.MakeRectXY(wr, 14, 14), P(INK, stroke=6))
    # menu board
    mb = skia.Rect(800, 500, 1050, 860)
    cv.drawRRect(skia.RRect.MakeRectXY(mb, 12, 12), P(C("1d2b24"))); cv.drawRRect(skia.RRect.MakeRectXY(mb, 12, 12), P(C("8a5a3a"), stroke=12)); cv.drawRRect(skia.RRect.MakeRectXY(mb, 12, 12), P(INK, stroke=4))
    text(cv, "MENU", 925, 560, 40, C("ffd23f"), tf=TF_BLACK)
    for j, (it, pr) in enumerate((("BURGER", "₦4.5k"), ("FRIES", "₦2k"), ("SHAKE", "₦3k"), ("COMBO", "₦8k"))):
        text(cv, it, 820, 620 + j * 56, 26, C("ffffff"), tf=TF_BLACK, align="l"); text(cv, pr, 1032, 620 + j * 56, 26, C("8fe3a0"), tf=TF_BLACK, align="r")
    # pendant lamps
    for x in (540,):
        cv.drawLine(x, -400, x, 760, P(INK, stroke=5))
        cv.drawCircle(x, 860, 340, P(C("fff0b0", 0.14), blur=80))
        lp = skia.Path(); lp.moveTo(x - 70, 820); lp.quadTo(x, 730, x + 70, 820); lp.close(); cv.drawPath(lp, P(C("d64545"))); cv.drawPath(lp, P(INK, stroke=5))
        cv.drawOval(skia.Rect(x - 30, 810, x + 30, 830), P(C("fff0b0")))
    # checkered floor
    cv.drawRect(skia.Rect(-200, 1430, W + 200, H + 300), P(C("f4f4f4")))
    for r_ in range(8):
        for c_ in range(-2, 12):
            if (r_ + c_) % 2 == 0: cv.drawRect(skia.Rect(c_ * 100, 1430 + r_ * 70, c_ * 100 + 100, 1500 + r_ * 70), P(C("2a2a30")))

def draw_chair(cv, x):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 120, 980, x + 120, 1350), 40, 40), P(C("c42f3a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 120, 980, x + 120, 1350), 40, 40), P(INK, stroke=6))
    for dx in (-60, 0, 60): cv.drawLine(x + dx, 1010, x + dx, 1320, P(C("a8222e"), stroke=6))
    cv.drawRect(skia.Rect(x - 10, 1350, x + 10, 1600), P(C("c0c6cc"))); cv.drawRect(skia.Rect(x - 10, 1350, x + 10, 1600), P(INK, stroke=4))
    cv.drawOval(skia.Rect(x - 70, 1590, x + 70, 1614), P(C("c0c6cc"))); cv.drawOval(skia.Rect(x - 70, 1590, x + 70, 1614), P(INK, stroke=4))

def draw_table(cv):
    cv.drawOval(skia.Rect(330, 1590, 750, 1640), P(C("000000", 0.3), blur=12))
    cv.drawRect(skia.Rect(520, 1290, 560, 1600), P(C("c0c6cc"))); cv.drawRect(skia.Rect(520, 1290, 560, 1600), P(INK, stroke=5))
    cv.drawOval(skia.Rect(400, 1580, 680, 1620), P(C("c0c6cc"))); cv.drawOval(skia.Rect(400, 1580, 680, 1620), P(INK, stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(300, 1262, 780, 1300), 18, 18), P(C("c0c6cc"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(300, 1262, 780, 1300), 18, 18), P(INK, stroke=5))
    cv.drawOval(skia.Rect(300, 1222, 780, 1288), P(C("ff6b6b"))); cv.drawOval(skia.Rect(300, 1222, 780, 1288), P(INK, stroke=6))
    cv.drawOval(skia.Rect(340, 1232, 470, 1256), P(C("ffffff", 0.3)))
    # ketchup + mustard
    for (x, col) in ((360, "e8262a"), (395, "ffd23f")):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 14, 1170, x + 14, 1256), 8, 8), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 14, 1170, x + 14, 1256), 8, 8), P(INK, stroke=4))
        cv.drawPath(poly([(x - 6, 1170), (x + 6, 1170), (x, 1146)]), P(C(col))); cv.drawPath(poly([(x - 6, 1170), (x + 6, 1170), (x, 1146)]), P(INK, stroke=3))

def burger_bit(cv, x, y, s=1.0, bites=0):
    """burger with bite marks: bites 0..2 (2 = half gone)"""
    cv.save()
    if bites:
        cl = skia.Path(); cl.addRect(skia.Rect(x - 200, y - 200, x + 200, y + 200))
        bp = skia.Path()
        if bites >= 1: bp.addCircle(x + 62 * s, y - 30 * s, 28 * s)
        if bites >= 2:
            for j in range(4): bp.addCircle(x + (40 - j * 8) * s, y + (-50 + j * 30) * s, 46 * s)
        cl = skia.Op(cl, bp, skia.PathOp.kDifference_PathOp); cv.clipPath(cl)
    food(cv, "burger", x, y, s)
    cv.restore()

def plate(cv, x, y):
    cv.drawOval(skia.Rect(x - 92, y - 18, x + 92, y + 18), P(C("ffffff"))); cv.drawOval(skia.Rect(x - 92, y - 18, x + 92, y + 18), P(INK, stroke=5))

def fries_box(cv, x, y, n, s=0.75):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    for j in range(min(n, 9)):
        dx = -32 + (j % 5) * 16; hh = 50 + (j * 13) % 26
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(dx - 7, -hh - 20, dx + 7, 0), 3, 3), P(C("ffd23f"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(dx - 7, -hh - 20, dx + 7, 0), 3, 3), P(INK, stroke=4))
    _o(cv, poly([(-45, -20), (45, -20), (35, 50), (-35, 50)]), "e8262a"); cv.drawCircle(0, 15, 12, P(C("ffd23f")))
    cv.restore()

def handful(cv, x, y):
    for j, a in enumerate((-30, -10, 10, 30, -20, 20)):
        cv.save(); cv.translate(x, y - 10); cv.rotate(a)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-6, -60, 6, 0), 3, 3), P(C("ffd23f"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-6, -60, 6, 0), 3, 3), P(INK, stroke=3))
        cv.restore()
    cv.drawCircle(x, y, 16, P(WHITE)); cv.drawCircle(x, y, 16, P(INK, stroke=5))

def soda(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    g = poly([(-24, -90), (24, -90), (18, 0), (-18, 0)]); cv.drawPath(g, P(C("8a3a2a"))); cv.drawPath(g, P(INK, stroke=4))
    cv.drawRect(skia.Rect(-22, -88, 22, -76), P(C("ffffff", 0.5))); cv.drawLine(6, -90, 16, -130, P(C("e8262a"), stroke=7))
    cv.restore()

def burger_bites(t):
    if t < BITE1[0] + 0.45: return 0
    if t < HUGE[0] + 0.45: return 1
    return 2

def table_props(cv, t, us, gs):
    ux, gx = GSEAT, girl_x(t)
    pull = ss(*PULL, t)
    px = lerp(PLATE0[0], 690, pull); fx = lerp(FRIES0[0], 620, pull)
    food_on = t >= W_FOOD[1]
    carry = gs.get("carry")
    if food_on and not carry:
        plate(cv, px, PLATE0[1])
        if not gs.get("burger") and not us.get("burger"): burger_bit(cv, px, PLATE0[1] - 40, 0.9, burger_bites(t))
        n = 9 if not (GRAB[0] + 0.3 <= t < PUTBACK[1] - 0.1) else 3
        fries_box(cv, fx, PLATE0[1] - 4, n)
        soda(cv, DRINK0[0] if pull <= 0 else lerp(DRINK0[0], 760, pull), DRINK0[1])
    lh, rh = hands_world(gx, gs, True)
    if gs.get("burger"): burger_bit(cv, rh[0], rh[1] - 30, 0.8, burger_bites(t))
    ul, ur = hands_world(ux, us, False)
    if us.get("burger"): burger_bit(cv, ur[0], ur[1] - 30, 0.8, burger_bites(t))
    if us.get("fries") and GRAB[0] + 0.3 <= t < PUTBACK[1] - 0.1: handful(cv, ur[0], ur[1])
    if carry:
        mx, my = (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2
        plate(cv, mx, my + 10); burger_bit(cv, mx - 20, my - 26, 0.8, 2); fries_box(cv, mx + 50, my + 4, 9, 0.6); soda(cv, mx - 70, my + 20, 0.8)
        for hd in (lh, rh): cv.drawCircle(hd[0], hd[1], 16, P(WHITE)); cv.drawCircle(hd[0], hd[1], 16, P(INK, stroke=5))

def waiter_props(cv, t, st, x):
    lh, rh = hands_world(x, st, False)
    if W_FOOD[0] - 0.4 <= t < W_FOOD[1]:
        cv.drawOval(skia.Rect(rh[0] - 110, rh[1] - 14, rh[0] + 110, rh[1] + 14), P(C("c0c6cc"))); cv.drawOval(skia.Rect(rh[0] - 110, rh[1] - 14, rh[0] + 110, rh[1] + 14), P(INK, stroke=5))
        burger_bit(cv, rh[0] - 30, rh[1] - 40, 0.8); fries_box(cv, rh[0] + 60, rh[1] - 10, 9, 0.6)
    if st.get("pad_"):
        cv.drawRect(skia.Rect(rh[0] - 30, rh[1] - 70, rh[0] + 30, rh[1] + 10), P(C("ffffff"))); cv.drawRect(skia.Rect(rh[0] - 30, rh[1] - 70, rh[0] + 30, rh[1] + 10), P(INK, stroke=4))
        for j in range(3): cv.drawLine(rh[0] - 18, rh[1] - 50 + j * 16, rh[0] + 18, rh[1] - 50 + j * 16, P(C("9aa0aa"), stroke=3))
        cv.drawLine(lh[0], lh[1], lh[0] + 10, lh[1] - 40, P(C("ffd23f"), stroke=7))
        cv.drawCircle(rh[0], rh[1], 16, P(WHITE)); cv.drawCircle(rh[0], rh[1], 16, P(INK, stroke=5))

# ---------------------------------------------------------------- HUD + inserts
def burger_pct(t):
    if t < W_FOOD[1]: return None
    return {0: 100, 1: 88, 2: 45}[burger_bites(t)]
def fries_n(t):
    if t < W_FOOD[1]: return None
    return 9 if not (GRAB[0] + 0.3 <= t < PUTBACK[1] - 0.1) else 3
def bites_d(t): return (1 if t >= HUGE[0] + 0.45 else 0) + (1 if GRAB[0] + 0.3 <= t else 0)

def hud(cv, t):
    if not (S(0) + 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) - 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 100), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "SOPHIA'S FOOD", 340, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    bp = burger_pct(t); fn = fries_n(t)
    if bp is None:
        text(cv, "(ORDERING…)", 340, y0 + 76, 30, C("8a8a99", al), tf=TF_BLACK)
    else:
        burger_bit(cv, 222, y0 + 72, 0.32, burger_bites(t)); text(cv, f"{bp}%", 300, y0 + 82, 34, C("e8262a" if bp < 50 else "141414", al), tf=TF_BLACK)
        fries_box(cv, 392, y0 + 74, fn, 0.32); text(cv, f"x{fn * 3}", 460, y0 + 82, 34, C("e8262a" if fn < 9 else "141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 86, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "DANIEL: \"NOT HUNGRY\"", 735, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    hung = "0%" if t < S(18) else "???%"
    text(cv, f"HUNGER: {hung}", 735, y0 + 64, 26, C("23a455" if t < S(18) else "e8262a", al), tf=TF_BLACK)
    text(cv, f"STOLEN BITES: {bites_d(t)}", 735, y0 + 90, 22, C("e8262a" if bites_d(t) else "8a8a99", al), tf=TF_BLACK)

ORDER = [("2x BURGER", 0.25), ("1x LARGE FRIES", 0.55), ("1x MILKSHAKE", 0.85)]
def order_card(cv, t):
    t0, t1 = S(18) + 0.4, E(18) + 0.75
    if not (t0 <= t < t1): return
    q = ease_out_back(min(1, (t - t0) * 4)); a = min(1, (t1 - t) / 0.2)
    cv.save(); cv.translate(770, 1010); cv.rotate(4); cv.scale(0.78 * q, 0.78 * q); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-280, -200, 280, 200), 10, 10)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("fffbe8"))); cv.drawRRect(r, P(INK, stroke=6))
    for y in range(-120, 200, 50): cv.drawLine(-260, y, 260, y, P(C("bcd7f0"), stroke=2))
    text(cv, "ORDER: TABLE 4", 0, -150, 36, C("e8262a"), tf=TF_BLACK)
    d = S(18) + (E(18) - S(18))
    for j, (it, f) in enumerate(ORDER):
        if t >= S(18) + (E(18) - S(18)) * f:
            text(cv, it, -230, -76 + j * 60, 40, C("1d3a7a"), tf=TF_BLACK, align="l")
    if t >= E(18):
        k = ease_out_back(min(1, (t - E(18)) * 4))
        cv.save(); cv.translate(110, 140); cv.rotate(-10); cv.scale(k, k)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-150, -34, 150, 34), 10, 10), P(C("e8262a"), stroke=7))
        text(cv, "\"NOT HUNGRY\"", 0, 14, 38, C("e8262a"), tf=TF_BLACK); cv.restore()
    cv.restore(); cv.restore()

def safe_zone(cv, t, x, y):
    if not (S(24) <= t < BLACK): return
    k = ease_out_back(min(1, (t - S(24)) * 3))
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    pth = skia.Path(); pth.addOval(skia.Rect(-150, -190, 150, 190))
    cv.drawPath(pth, P(C("8fd3ff", 0.18))); cv.drawPath(pth, P(C("3a9bd5", 0.8), stroke=6))
    cv.restore()

def G_CU(t, z=1.85): return (z, GSEAT + 30, 990)
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 990 - 190 * standk(t))
def W_CU(t, z=1.85): return (z, waiter_x(t) - 40, 820)
WIDE = (1.0, 560, 1130)
TWO = (1.25, 560, 1060)

def camera(t):
    if t < S(0): return WIDE
    if W_FOOD[0] - 0.4 <= t < EYES[0]: return TWO
    if EYES[0] <= t < S(6): return (lerp(1.9, 3.0, ss(EYES[0], S(6), t)), GSEAT + 40, 960)          # slow zoom into his eyes
    if HUGE[0] <= t < S(9): return (1.4, 520, 1050)
    if PULL[0] <= t < PULL[1]: return (1.4, 600, 1050)
    if GRAB[0] <= t < S(14): return (1.4, 520, 1050)
    if PUTBACK[0] <= t < W_BACK[1]: return (lerp(1.6, 2.0, ss(PUTBACK[0], W_BACK[1], t)), 480, 1060)
    if S(18) <= t < E(18) + 0.7: return (1.5, GSEAT + 200, 1000)
    if DRAMA[0] <= t < S(19): return H_CU(t, lerp(1.9, 2.5, ss(DRAMA[0], S(19), t)))
    if MOVE[0] <= t < S(23): return (1.0, 560, 1130)
    if S(23) <= t < S(24): return G_CU(t, 2.0)
    if S(24) <= t: return (lerp(1.25, 1.0, ss(S(24), S(24) + 0.6, t)), 560, 1080)
    shots = [(0, lambda t: (1.15, 640, 1080)), (1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (5, G_CU), (6, G_CU), (7, H_CU), (8, G_CU), (9, lambda t: H_CU(t, 2.0)),
             (10, G_CU), (11, lambda t: H_CU(t, 2.1)), (12, H_CU), (13, G_CU), (14, lambda t: H_CU(t, 2.1)), (15, G_CU), (16, H_CU), (17, W_CU),
             (18, G_CU), (19, lambda t: H_CU(t, 2.1)), (20, G_CU), (21, H_CU), (22, G_CU)]
    cur = shots[0]
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    c = c(t)
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return (c[0] * (1 + 0.05 * q), c[1], c[2])

def shake(t):
    for a, amt in ((HUGE[0] + 0.45, 12), (S(11), 14), (S(12), 8), (S(14), 14), (S(19), 16), (S(21), 8)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"ORDER,": "y"}, 1: {"NOTHING.": "y", "HUNGRY.": "y"}, 2: {"SURE?": "y"}, 3: {"ABSOLUTELY.": "y", "ATE": "y"}, 4: {"BURGER": "y", "FRIES.": "y"},
      5: {"GOOD.": "y"}, 6: {"GOOD?": "y"}, 7: {"GOOD.": "y"}, 8: {"TASTE": "y"}, 9: {"WEREN'T": "b", "HUNGRY?": "b"}, 10: {"CHECKING": "y", "QUALITY.": "y"},
      11: {"HALF": "b", "BURGER!": "b"}, 12: {"OWN": "y", "FOOD!": "b"}, 13: {"FEW": "y", "FRIES.": "y"}, 14: {"MY": "b", "FRIES!": "b"}, 15: {"SHARING.": "y"},
      16: {"MONEY": "y", "ANOTHER": "b"}, 17: {"ANYTHING": "y", "ELSE?": "y"}, 18: {"2": "b", "BURGERS,": "b", "LARGE": "y", "MILKSHAKE?": "y"},
      19: {"WEREN'T": "b", "HUNGRY!": "b"}, 20: {"LATER.": "y"}, 21: {"LATER?": "b", "NOW!": "y"}, 22: {"HUNGRY": "y", "LATER.": "y"},
      23: {"GOING?": "y"}, 24: {"SAFE.": "y"}}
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
            if who in ("G", "H", "W"):
                chip(cv, 540, CAP_Y - 128, {"H": "SOPHIA", "G": "DANIEL", "W": "WAITER"}[who], a=0.95, col="ffd23f" if who == "H" else ("3a7bd5" if who == "W" else "ffffff"), fg="ffffff" if who == "W" else "1a1a1a", size=30)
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


TOP = ["When he says he's not hungry…", "\"I'M JUST CHECKING THE QUALITY\""]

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
    draw_diner(cv, t)
    draw_chair(cv, GSEAT); draw_chair(cv, HNEW); draw_chair(cv, HSEAT)
    us = guy_state(t); gs = girl_state(t); gx = girl_x(t)
    M.draw_person(cv, t, us, GSEAT, "guy")
    if not gs.get("carry"): M.draw_person(cv, t, gs, gx, "girl")
    draw_table(cv)
    if gs.get("carry"): M.draw_person(cv, t, gs, gx, "girl")
    table_props(cv, t, us, gs)
    safe_zone(cv, t, gx, 1080)
    wxx = waiter_x(t)
    if wxx < 1300:
        ws = waiter_state(t); MW.draw_person(cv, t, ws, wxx, "guy"); waiter_props(cv, t, ws, wxx)
    cv.restore()
    dark = DRAMA[0] <= t < S(19) or EYES[0] <= t < S(6)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.6 if dark else 0.35)], [0.55, 1])))
    if HUGE[0] + 0.45 <= t < HUGE[0] + 0.55: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.7)))
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, S(1) + 0.4, E(3) + 0.2, "DANIEL: NOT HUNGRY", 486, col="23a455", fg="ffffff", size=50)
    if HUGE[0] + 0.45 <= t < S(9) + 0.3: bubble(cv, t, HUGE[0] + 0.45, S(9) + 0.3, "CHOMP!", 540, 640, col="ffd23f", size=84, rot=-8)
    tag(cv, t, S(10) + 0.4, E(11) + 0.3, "QUALITY CHECK: 55% OF BURGER", 486, col="e8262a", fg="ffffff", size=44)
    tag(cv, t, S(15) + 0.3, E(15) + 0.3, "SHARING: ONE-WAY ONLY", 486, col="3a7bd5", fg="ffffff", size=48)
    tag(cv, t, PUTBACK[0] + 0.1, PUTBACK[1], "FRIES: RETURNED", 486, col="23a455", fg="ffffff", size=50)
    order_card(cv, t)
    tag(cv, t, DRAMA[0] + 0.1, S(19), "…", 486, col="ffffff", fg="141414", size=60)
    tag(cv, t, S(20) + 0.3, E(20) + 0.6, "\"FOR LATER\" (IN 10 MINUTES)", 486, col="ffd23f", fg="141414", size=46)
    tag(cv, t, MOVE[0] + 0.2, S(24), "FOOD: EVACUATED", 486, col="e8262a", fg="ffffff", size=52)
    tag(cv, t, S(24) + 0.6, BLACK, "FOOD STATUS: SAFE", 486, col="23a455", fg="ffffff", size=54)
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
