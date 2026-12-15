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
# ---- variant: apron
_s = open(os.path.join(HERE, "..", "mia", "render.py")).read()
def _rep(a, b):
    global _s
    assert a in _s, a; _s = _s.replace(a, b)
_rep('    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n',
     '    if st.get("apron"):\n'
     '        ap = poly([rot(-58, -206), rot(58, -206), rot(66, -120), rot(100, -100), rot(112, 60), rot(-112, 60), rot(-100, -100), rot(-66, -120)])\n'
     '        cv.drawPath(ap, P(C("ffffff"))); cv.save(); cv.clipPath(ap)\n'
     '        for gx_ in range(-120, 130, 36):\n'
     '            a_, b_ = rot(gx_, -220), rot(gx_, 70); cv.drawLine(a_[0], a_[1], b_[0], b_[1], P(C("e8434a", 0.55), stroke=16))\n'
     '        for gy_ in range(-206, 70, 36):\n'
     '            a_, b_ = rot(-130, gy_), rot(130, gy_); cv.drawLine(a_[0], a_[1], b_[0], b_[1], P(C("e8434a", 0.55), stroke=16))\n'
     '        cv.restore(); cv.drawPath(ap, P(INK, stroke=6))\n'
     '        pk = poly([rot(-44, -40), rot(44, -40), rot(40, 14), rot(-40, 14)]); cv.drawPath(pk, P(C("ffffff"))); cv.drawPath(pk, P(INK, stroke=4))\n'
     '        for k in (-1, 1):\n'
     '            a_, b_ = rot(k * 56, -204), rot(k * 34, -246); cv.drawLine(a_[0], a_[1], b_[0], b_[1], P(INK, stroke=6))\n'
     '    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n')
_rep('    if st.get("sweat"):\n',
     '    if st.get("soot"):\n'
     '        for (sx_, sy_, sr_) in ((-50, 20, 22), (40, -40, 16), (70, 30, 12)):\n'
     '            cv.drawCircle(sx_, sy_, sr_, P(C("3a3a3a", 0.55 * st["soot"])))\n'
     '    if st.get("sweat"):\n')
_rep('        elif eyes == "wide":\n',
     '        elif eyes == "squint":\n'
     '            cv.drawOval(skia.Rect(ecx - 12, ecy - 6, ecx + 12, ecy + 14), P(INK))\n'
     '            cv.drawLine(ecx - 18, ecy - 6, ecx + 18, ecy - 6, P(INK, stroke=7))\n'
     '        elif eyes == "wide":\n')
_rep('    lx, ly = st.get("look", (0, 0))\n',
     '    if st.get("headset"):\n'
     '        hb = skia.Path(); hb.addArc(skia.Rect(-HEAD_R - 14, -HEAD_R - 16, HEAD_R + 14, HEAD_R + 12), 180, 180)\n'
     '        cv.drawPath(hb, P(INK, stroke=22)); cv.drawPath(hb, P(C("e8434a"), stroke=12))\n'
     '        for k_ in (-1, 1):\n'
     '            er = skia.RRect.MakeRectXY(skia.Rect(k_ * (HEAD_R + 4) - 22, -34, k_ * (HEAD_R + 4) + 22, 34), 14, 14)\n'
     '            cv.drawRRect(er, P(C("2b2b38"))); cv.drawRRect(er, P(INK, stroke=5)); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(k_ * (HEAD_R + 4) - 10, -18, k_ * (HEAD_R + 4) + 10, 18), 6, 6), P(C("3af0ff")))\n'
     '        mp = skia.Path(); mp.moveTo(-(HEAD_R + 4), 20); mp.quadTo(-HEAD_R + 10, 70, -40, 62); cv.drawPath(mp, P(INK, stroke=6))\n'
     '        cv.drawCircle(-38, 62, 8, P(INK))\n'
     '    lx, ly = st.get("look", (0, 0))\n')
MV = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_v", loader=None)); MV.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_s, "mia_v", "exec"), MV.__dict__)
WHITE = C("ffffff")

# ---------------------------------------------------------------- beats
SX, DX, DST = 380.0, 700.0, 830.0
CX0, CX1 = 170, 910
ENTER = (0.0, 1.25)
BAG = (1.3, 1.62)
SIT = (1.65, 2.3)
TURN = (E(2) + 0.05, S(3))
INTER = (S(7) - 0.1, E(14) + 0.2)
FREEZE = (E(16) + 0.05, S(17))
PENP = (E(21) + 0.05, S(22))
CAMLOOK = (E(29) + 0.05, S(30))
BLACK = TOTAL - 0.35
ANGRY = (17, 21)
BAG_FLOOR = (1000, 1556)

def dan_x(t):
    x = lerp(1350, DST, ss(*ENTER, t))
    return lerp(x, DX, ss(SIT[0], SIT[1] - 0.3, t))
def dan_rise(t): return 1 - ss(SIT[1] - 0.35, SIT[1], t)
def moving(t): return abs(dan_x(t + 0.03) - dan_x(t - 0.03)) > 2

def hands_world(x, st, girl):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])

CHILL_L, CHILL_R = (40, -175), (-40, -175)          # hands behind head
SHRUG_L, SHRUG_R = (-120, -30), (120, -30)
UP_L, UP_R = (-130, -150), (130, -150)
def dan_state(t):
    st = dict(handL=(60, 150), handR=(-40, 150), look=(-1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=dan_rise(t), eyes="n")
    st["blink"] = (t % 3.7) < 0.1
    if moving(t): st["walk"] = t * 9
    if t < BAG[0]: st.update(handR=(20, 200), look=(-0.6, 0.0))                                                   # carrying the bag
    if BAG[0] <= t < SIT[1]: st.update(handR=lerp2((20, 200), (60, 120), ss(*BAG, t)), mouth="smile", eyes="happy")
    if S(0) - 0.3 <= t < S(7):
        st.update(handL=CHILL_L, handR=CHILL_R, eyes="happy", mouth="smile", brows=(12, 12), tilt=-4)            # totally relaxed
        if S(1) <= t < E(1): st.update(eyes="n")
        if S(4) <= t < E(4): st.update(eyes="happy", mouth="grin")
        if TURN[0] <= t < S(4): st.update(eyes="n", mouth="smile")
        if S(6) <= t: st.update(eyes="happy", mouth="grin", brows=(16, 16))
    if S(7) <= t < S(15):
        st.update(handL=(60, 150), handR=(-40, 150), eyes="n", mouth="flat", brows=(10, 10), sweat=t > S(11))
        for i in (8, 10):
            if S(i) <= t < E(i) + 0.2: st.update(handL=SHRUG_L, handR=SHRUG_R, brows=(4, 18), mouth="flat")
        if S(10) <= t < E(10): st.update(look=(-0.3, -0.7))
        if S(12) <= t < E(12): st.update(handL=SHRUG_L, handR=SHRUG_R, brows=(22, 22), mouth="o", eyes="wide")
        if S(13) <= t < S(14): st.update(brows=(-6, 16))
        if S(14) <= t: st.update(eyes="squint", mouth="smirk", brows=(-10, -10), tilt=6)
    if S(15) <= t < S(17):
        st.update(handL=CHILL_L, handR=CHILL_R, eyes="n", mouth="smile", brows=(12, 12), tilt=-4)
        if FREEZE[0] <= t: st.update(eyes="n", mouth="smile")
    if S(17) <= t < S(23):
        st.update(handL=(60, 150), handR=(-40, 150), eyes="n", mouth="flat", brows=(10, 10))
        if S(17) <= t < E(17): st.update(eyes="wide", brows=(24, 24), mouth="o", handL=UP_L, handR=UP_R)
        if S(18) <= t < E(18): st.update(handL=SHRUG_L, handR=SHRUG_R, brows=(-4, 20), mouth="smile")
        if S(20) <= t < E(20): st.update(handL=SHRUG_L, handR=(-40, 150), mouth="smile", eyes="happy")
        if S(21) <= t < S(22): st.update(eyes="wide", brows=(24, 24), mouth="flat")
        if S(22) <= t: st.update(handL=SHRUG_L, handR=SHRUG_R, eyes="squint", mouth="smirk", brows=(-6, 20))
    if S(23) <= t:
        st.update(handL=(60, 150), handR=(-40, 150), eyes="n", mouth="flat", brows=(12, 12))
        if S(24) <= t < E(24): st.update(handL=SHRUG_L, handR=SHRUG_R, brows=(20, 20), mouth="o")
        if S(25) <= t: st.update(eyes="wide", brows=(18, 18), sweat=True)
        if S(26) <= t < E(26): st.update(mouth="smile")
        if S(28) <= t: st.update(eyes="wide", mouth="o", brows=(26, 26))
        if CAMLOOK[0] <= t: st.update(look=(0.0, 0.0), eyes="n", mouth="flat", brows=(-8, 18), tilt=6, sweat=True)       # to camera
        if S(30) <= t: st.update(handR=(-60, -120))
    st["amp"] = amp("G", t)
    return st

FOLD_L, FOLD_R = (150, 60), (-150, 60)
CLASP_L, CLASP_R = (70, 20), (-70, 20)
PL, PR = (60, 70), (-60, 70)
def soph_state(t):
    st = dict(handL=PL, handR=PR, lphone=True, look=(0.3, 0.9), brows=(10, 10), mouth="smile", tilt=0, rise=0.0, eyes="n", lean=4)
    st["blink"] = (t % 4.1) < 0.12
    if t < S(1): st.update(look=(0.9, 0.2) if 0.4 < t < 2.4 else (0.3, 0.9))
    if S(1) <= t < E(1) + 0.2: st.update(look=(0.9, 0.0), mouth="smile", eyes="happy", lean=0)
    if TURN[0] <= t < S(7):
        k = ss(TURN[0], TURN[1], t)
        st.update(look=(lerp(0.3, 1.0, k), lerp(0.9, 0.0, k)), eyes="squint" if k > 0.6 else "n", brows=(lerp(10, -20, k),) * 2, mouth="flat", lean=lerp(4, 0, k))
        if S(3) <= t: st.update(lphone=False, handL=(60, 60), handR=(-60, 60), look=(1.0, 0.0), eyes="squint", brows=(-22, -22))
        if S(5) <= t < E(5): st.update(brows=(-24, 14), tilt=-8, eyes="n", mouth="o")
        if E(5) <= t: st.update(brows=(-26, -26), eyes="squint", tilt=-4)
    if S(7) <= t < S(15):
        st.update(lphone=False, handL=FOLD_L, handR=FOLD_R, look=(1.0, 0.0), eyes="squint", mouth="flat", brows=(-20, -20), tilt=-4, lean=0)
        for i in (7, 9, 11):
            if S(i) <= t < E(i): st.update(handR=(150, -60), handL=(60, 60), mouth="o", eyes="n", brows=(-24, -10))
        if S(13) <= t < E(13): st.update(eyes="happy", mouth="smile", brows=(16, 16), tilt=8, handL=CLASP_L, handR=CLASP_R)    # innocent
        if S(14) <= t: st.update(eyes="happy", mouth="smile", brows=(16, 16), tilt=8, handL=CLASP_L, handR=CLASP_R)
    if S(15) <= t < S(23):
        st.update(lphone=False, handL=(60, 60), handR=(-60, 60), look=(1.0, 0.0), eyes="squint", mouth="flat", brows=(-18, -18), lean=0)
        if S(15) <= t < E(15): st.update(eyes="n", mouth="smile", brows=(6, 12))
        if E(16) - 0.4 <= t < S(17): st.update(eyes="wide", mouth="flat", brows=(10, 10))                        # freezes
        if S(17) <= t < E(17) + 0.2: st.update(eyes="wide", mouth="o", brows=(-30, -30), handL=UP_L, handR=UP_R)
        if S(18) <= t: st.update(handL=FOLD_L, handR=FOLD_R)
        if S(19) <= t < E(19): st.update(handR=(150, -60), handL=(60, 60), eyes="squint", mouth="o")
        if S(21) <= t < S(22): st.update(eyes="wide", mouth="o", brows=(-30, -30), handL=(30, -150), handR=(-30, -150))   # hands on cheeks
        if S(22) <= t: st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", mouth="flat", brows=(-26, -26))
    if S(23) <= t:
        st.update(lphone=False, handL=FOLD_L, handR=FOLD_R, look=(1.0, 0.0), eyes="squint", mouth="flat", brows=(-14, -14), lean=0)
        if S(23) <= t < E(23): st.update(mouth="smile", eyes="n", brows=(-6, -6))
        if S(25) <= t: st.update(handL=CLASP_L, handR=CLASP_R, eyes="happy", mouth="grin", brows=(18, 18), tilt=10)   # suspiciously sweet
        if S(27) <= t < E(27): st.update(handR=(160, -50), handL=CLASP_L)
        if S(28) <= t: st.update(handL=PL, handR=PR, lphone=True, look=(0.3, 0.9), eyes="happy", mouth="grin", tilt=6, lean=4)
        if S(29) <= t: st.update(look=(1.0, 0.0))
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- props
def phone_screen(cv, t, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-40, -62, 40, 62), 10, 10), P(C("1c1c24"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-40, -62, 40, 62), 10, 10), P(INK, stroke=4))
    cv.drawRect(skia.Rect(-32, -52, 32, 52), P(C("f5f7ff")))
    off = (t * 30) % 34
    for j in range(5):
        y0 = -50 + j * 34 - off
        if -52 < y0 < 40:
            cv.drawRect(skia.Rect(-28, y0, 28, y0 + 26), P(C(["ffb3c7", "9ad8ff", "ffe08a"][j % 3])))
    cv.restore()

def bag(cv, x, y, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    r = skia.RRect.MakeRectXY(skia.Rect(-80, 0, 80, 110), 16, 16)
    cv.drawRRect(r, P(C("8b5a2b"))); cv.drawRRect(r, P(INK, stroke=6))
    fl = skia.RRect.MakeRectXY(skia.Rect(-80, 0, 80, 60), 16, 16); cv.drawRRect(fl, P(C("a36a35"))); cv.drawRRect(fl, P(INK, stroke=5))
    cv.drawRect(skia.Rect(-12, 44, 12, 70), P(C("e0b040"))); cv.drawRect(skia.Rect(-12, 44, 12, 70), P(INK, stroke=4))
    hp = skia.Path(); hp.moveTo(-50, 0); hp.quadTo(0, -60, 50, 0); cv.drawPath(hp, P(INK, stroke=8))
    cv.restore()

def bag_pos(t, st, x):
    if t < BAG[0]:
        a, b = hands_world(x, st, False); return (b[0], b[1] + 4, 0)
    if t < BAG[1]:
        q = ss(*BAG, t); a, b = hands_world(dan_x(BAG[0]), dan_state(BAG[0] - 0.01), False)
        return (lerp(b[0], BAG_FLOOR[0], q), lerp(b[1], BAG_FLOOR[1] - 110, q * q), 30 * q)
    return (BAG_FLOOR[0], BAG_FLOOR[1] - 110, 14)

def pen(cv, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    body = skia.RRect.MakeRectXY(skia.Rect(-150, -16, 110, 16), 10, 10)
    cv.drawRRect(body, P(C("3a7bd5"))); cv.drawRRect(body, P(INK, stroke=5))
    cv.drawPath(poly([(110, -14), (160, 0), (110, 14)]), P(C("f2e6cc"))); cv.drawPath(poly([(110, -14), (160, 0), (110, 14)]), P(INK, stroke=4))
    cv.drawCircle(158, 0, 4, P(INK))
    cv.drawRect(skia.Rect(-120, -26, -40, -18), P(C("c0c0c8"))); cv.drawRect(skia.Rect(-120, -26, -40, -18), P(INK, stroke=3))
    cv.restore()

def silhouette(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawCircle(0, -60, 44, P(C("4a4a5a")))
    hp = skia.Path(); hp.addCircle(0, -70, 50); cv.drawPath(hp, P(C("4a4a5a")))
    cv.drawPath(poly([(-30, -110), (30, -110), (70, -20), (-70, -20)]), P(C("4a4a5a")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -16, 60, 90), 30, 30), P(C("4a4a5a")))
    text(cv, "?", 0, -40, 60, C("ffffff"), tf=TF_BLACK)
    cv.restore()

# ---------------------------------------------------------------- set: rainy-night living room
def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1590), P(C("cfd8ea")))
    for y in range(470, 1590, 120): cv.drawLine(0, y, W, y, P(C("c3cde2"), stroke=3))
    # rainy window with city lights
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(120, 470, 640, 900), 10, 10), P(C("ffffff")))
    cv.save(); cv.clipRect(skia.Rect(136, 486, 624, 884))
    cv.drawRect(skia.Rect(136, 486, 624, 884), P(0, shader=lin(0, 486, 0, 884, [C("1b2340"), C("33416e")])))
    for (bx, bw, bh) in ((136, 70, 220), (210, 60, 300), (275, 90, 180), (370, 70, 260), (445, 80, 200), (530, 94, 280)):
        cv.drawRect(skia.Rect(bx, 884 - bh, bx + bw - 6, 884), P(C("141a33")))
        for wy in range(int(884 - bh + 14), 870, 28):
            for wx in range(bx + 10, bx + bw - 14, 20):
                if (wx * 7 + wy * 3) % 5 < 2: cv.drawRect(skia.Rect(wx, wy, wx + 8, wy + 12), P(C("ffd86b", 0.8)))
    for j in range(46):
        rx = 136 + (j * 97) % 490; ry = 486 + ((j * 173) + t * 700) % 420
        cv.drawLine(rx, ry, rx - 6, ry + 26, P(C("b8d4ff", 0.55), stroke=2))
    cv.restore()
    cv.drawLine(380, 486, 380, 884, P(C("ffffff"), stroke=10)); cv.drawLine(136, 685, 624, 685, P(C("ffffff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(120, 470, 640, 900), 10, 10), P(INK, stroke=7))
    # front door + coat hook (right)
    cv.drawRect(skia.Rect(760, 640, 1060, 1590), P(C("6b7fa8"))); cv.drawRect(skia.Rect(760, 640, 1060, 1590), P(INK, stroke=7))
    for (a, b) in ((790, 680), (790, 1120)): cv.drawRect(skia.Rect(a, b, 1030, b + 380), P(C("5c6f96"))); cv.drawRect(skia.Rect(a, b, 1030, b + 380), P(INK, stroke=4))
    cv.drawCircle(785, 1130, 12, P(C("e0b040"))); cv.drawCircle(785, 1130, 12, P(INK, stroke=4))
    # lamp glow on left
    cv.drawCircle(60, 820, 220, P(C("ffe6a6", 0.35), blur=50))
    cv.drawPath(poly([(10, 760), (110, 760), (90, 680), (30, 680)]), P(C("fff0c0"))); cv.drawPath(poly([(10, 760), (110, 760), (90, 680), (30, 680)]), P(INK, stroke=5))
    cv.drawLine(60, 760, 60, 1590, P(INK, stroke=8))
    cv.drawRect(skia.Rect(0, 1590, W, H), P(C("6e5a4c")))
    for i in range(6): cv.drawLine(0, 1630 + i * 56, W, 1630 + i * 56, P(C("5f4c40"), stroke=4))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(60, 1660, 1020, 1880), 30, 30), P(C("d8c3a5"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(60, 1660, 1020, 1880), 30, 30), P(INK, stroke=6))

COUCH, COUCH_D, COUCH_F = "8e9aaf", "76839a", "a0abc0"
def draw_couch(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.25), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 960, CX1, 1340), 70, 70)
    cv.drawRRect(r, P(C(COUCH))); cv.drawRRect(r, P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 990, (CX0 + CX1) / 2, 1320, P(C(COUCH_D), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C(COUCH_D))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(C(COUCH))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("3a2a1a")))
    cv.save(); cv.translate(CX0 + 50, 1180); cv.rotate(-10)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -60, 60, 60), 26, 26), P(C("f2b450"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -60, 60, 60), 26, 26), P(INK, stroke=6))
    cv.restore()

def couch_front(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C(COUCH_F))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C(COUCH_D), stroke=5))

# ---------------------------------------------------------------- inserts (screen space)
NOTES = [(S(8), "AGE: ???", -150, 10, -4), (S(10), "PRETTY: \"DIDN'T NOTICE\"", 120, -40, 3), (S(12) - 0.3, "LOOKS: CLASSIFIED", 110, 60, -3),
         (S(17) + 0.2, "DESK: BESIDE HIS!!", -120, 90, 4), (S(21) + 0.2, "STOLE: 1 PEN", 160, 120, -6)]
def case_file(cv, t, t0, t1, y=1090):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(540, y); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-400, -150, 400, 170), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.35), blur=12)); cv.drawRRect(r, P(C("c8965a"))); cv.drawRRect(r, P(INK, stroke=7))
    for j in range(60): cv.drawPoint(-390 + (j * 131) % 780, -140 + (j * 71) % 300, P(C("a8783f"), stroke=5))
    chip(cv, 0, -118, "CASE FILE: EMILY", a=1, col="141414", fg="ffd23f", size=34)
    cv.drawRect(skia.Rect(-60, -80, 60, 60), P(C("ffffff"))); cv.drawRect(skia.Rect(-60, -80, 60, 60), P(INK, stroke=4))
    silhouette(cv, 0, 10, 0.55)
    cv.drawCircle(0, -82, 9, P(C("e8262a"))); cv.drawCircle(0, -82, 9, P(INK, stroke=3))
    for (tt, lab, nx, ny, rot) in NOTES:
        if t >= tt:
            q = clamp((t - tt) / 0.25)
            px, py = nx * 2.1, ny * 1.0
            cv.drawLine(0, -10, px, py, P(C("e8262a"), stroke=4))
            cv.save(); cv.translate(px, py); cv.rotate(rot); cv.scale(0.6 + 0.4 * q, 0.6 + 0.4 * q)
            chip(cv, 0, 0, lab, a=q, col="fff3a0", fg="141414", size=26)
            cv.restore()
            cv.drawCircle(px, py - 22, 7, P(C("e8262a")))
    cv.restore(); cv.restore()

def office(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(540, 1080); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    pth = skia.Path()
    for (cx, cy, r) in ((-230, 0, 110), (-110, -80, 120), (40, -90, 120), (200, -60, 110), (260, 50, 100), (120, 100, 110), (-60, 110, 110), (-220, 80, 100)): pth.addCircle(cx, cy, r)
    cv.drawPath(pth, P(C("000000", 0.3), blur=10)); cv.drawPath(pth, P(C("ffffff"))); cv.drawPath(pth, P(INK, stroke=6)); cv.drawPath(pth, P(C("ffffff")))
    text(cv, "THE OFFICE", 0, -110, 30, C("8a8a99"), tf=TF_BLACK)
    for dx in (-110, 110):
        cv.drawRect(skia.Rect(dx - 100, 40, dx + 100, 60), P(C("b9773f"))); cv.drawRect(skia.Rect(dx - 100, 40, dx + 100, 60), P(INK, stroke=4))
        cv.drawRect(skia.Rect(dx - 40, -30, dx + 40, 30), P(C("2b2b38"))); cv.drawRect(skia.Rect(dx - 40, -30, dx + 40, 30), P(INK, stroke=4))
        cv.drawRect(skia.Rect(dx - 32, -22, dx + 32, 22), P(C("9ad8ff")))
    # tiny daniel (left desk) and the mystery coworker (right desk)
    cv.drawCircle(-170, -40, 26, P(C("ffffff"))); cv.drawCircle(-170, -40, 26, P(INK, stroke=4))
    cv.drawRect(skia.Rect(-192, -14, -148, 40), P(C("141414")))
    cv.drawLine(-158, -46, -132, -60, P(C("4cc35a"), stroke=4))
    silhouette(cv, 175, 8, 0.4)
    cv.drawLine(-140, 10, 140, 10, P(C("e8262a"), stroke=4))
    text(cv, "0.5 METRES?!", 0, 0, 30, C("e8262a"), tf=TF_BLACK)
    cv.restore(); cv.restore()

def evidence(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.35); a = clamp(min(a, (t1 - t) / 0.12))
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000", 0.55 * a)))
    cv.save(); cv.translate(540, 1080); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    cv.drawPath(poly([(-60, -600), (60, -600), (300, 120), (-300, 120)]), P(C("fff6c8", 0.25)))
    cv.drawOval(skia.Rect(-300, 60, 300, 180), P(C("fff6c8", 0.35)))
    pen(cv, 0, 40, rot=-8 + 2 * math.sin(t * 3), s=1.3)
    chip(cv, 0, -140, "EXHIBIT B: THE PEN", a=1, col="ffd23f", fg="141414", size=46)
    cv.restore(); cv.restore()

def welcome_msg(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(600, 1080); cv.rotate(4); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-210, -150, 210, 150), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.35), blur=10)); cv.drawRRect(r, P(C("1c1c24"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-196, -136, 196, 136), 22, 22), P(C("f5f7ff")))
    text(cv, "To: Emily (work)", 0, -98, 28, C("141414"), tf=TF_BLACK)
    full = "Hi Emily!! Welcome to the team :) Love, Sophia (HIS GIRLFRIEND)"
    n = int(len(full) * clamp((t - t0 - 0.2) / 1.4))
    words, lines, cur = full[:n].split(" "), [], ""
    for w in words:
        if len(cur) + len(w) > 20: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-170, -70, 180, -70 + 40 * len(lines) + 14), 16, 16), P(C("ff6b9d")))
    for j, ln in enumerate(lines): text(cv, ln, 6, -38 + j * 40, 28, C("ffffff"), tf=TF_B)
    cv.restore(); cv.restore()

def sparkles(cv, t, t0, t1, x, y):
    if not (t0 <= t < t1): return
    for j in range(7):
        ph = ((t - t0) * 0.8 + j / 7) % 1
        sx = x + 150 * math.cos(j * 2.4 + t); sy = y + 120 * math.sin(j * 1.7 + t * 1.3)
        s = 14 * math.sin(math.pi * ph)
        cv.drawPath(poly([(sx, sy - 2 * s), (sx + s * 0.5, sy - s * 0.5), (sx + 2 * s, sy), (sx + s * 0.5, sy + s * 0.5), (sx, sy + 2 * s), (sx - s * 0.5, sy + s * 0.5), (sx - 2 * s, sy), (sx - s * 0.5, sy - s * 0.5)]), P(C("ffd23f")))

# ---------------------------------------------------------------- HUD
def keyed(K, t):
    v = K[0][1]
    for (c, d) in K[1:]:
        if t >= c - 0.35: v = lerp(v, d, ss(c - 0.35, c, t))
    return v
def jealous(t):
    return keyed([(0, 0.0), (S(3), 0.3), (S(5), 0.45), (E(6), 0.55), (S(9), 0.65), (S(11), 0.72), (S(13), 0.6), (S(17), 0.95), (S(21), 1.0), (S(25), 0.4), (S(27), 0.2)], t)
def danger(t):
    return keyed([(0, 0.0), (S(24), 0.1), (S(26), 0.3), (S(28), 0.6), (CAMLOOK[0] + 0.5, 1.0)], t)
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    for (cx, label, lv, sweet) in ((345, "SOPHIA'S JEALOUSY", jealous(t), t >= S(25)), (735, "DANIEL'S DANGER SENSE", danger(t), False)):
        text(cv, label + (" (HIDDEN)" if sweet else ""), cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        c2 = "ff6b9d" if sweet else ("e8262a" if lv > 0.6 else ("f39c12" if lv > 0.3 else "23a455"))
        if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def D_CU(t, z=1.85): return (z, dan_x(t) + 30, 1000 - 200 * dan_rise(t))
def S_CU(t, z=1.85): return (z, SX - 30, 1000)
TWO = (1.15, 540, 1060)
def camera(t):
    if t < SIT[1] + 0.2: return (1.12, lerp(600, 560, ss(0, SIT[1], t)), 1040)
    if TURN[0] <= t < S(4): return S_CU(t, lerp(1.8, 2.5, ss(TURN[0], E(3), t)))                     # slow turn, slow zoom
    if S(16) <= t < S(17): return S_CU(t, lerp(1.9, 3.1, ss(E(16) - 0.5, FREEZE[1], t))) if t >= E(16) - 0.5 else D_CU(t, 1.9)   # dramatic zoom
    if PENP[0] <= t < S(22): return S_CU(t, 2.6)
    if CAMLOOK[0] <= t: return D_CU(t, lerp(1.9, 2.7, ss(CAMLOOK[0], TOTAL, t)))
    shots = [(0, lambda t: D_CU(t, 1.7)), (1, S_CU), (2, D_CU), (4, D_CU), (5, lambda t: S_CU(t, 2.2)), (6, D_CU),
             (7, lambda t: TWO), (12, D_CU), (13, lambda t: S_CU(t, 2.0)), (14, D_CU), (15, S_CU),
             (17, lambda t: S_CU(t, 2.4)), (18, D_CU), (19, S_CU), (20, D_CU), (21, lambda t: S_CU(t, 2.5)), (22, D_CU),
             (23, S_CU), (24, D_CU), (25, lambda t: S_CU(t, 2.0)), (26, D_CU), (27, S_CU), (28, D_CU), (29, lambda t: S_CU(t, 2.2))]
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
    for a, amt in ((BAG[1], 8), (S(17), 18), (S(21), 16)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"NEW": "y", "PERSON": "y"}, 1: {"WHO?": "y"}, 2: {"EMILY.": "y"}, 3: {"HER?": "b"}, 4: {"FRIENDLY.": "y"}, 5: {"FRIENDLY?": "b"}, 6: {"VERY": "y", "FRIENDLY.": "y"},
      7: {"OLD": "y"}, 8: {"KNOW.": "y"}, 9: {"PRETTY?": "b"}, 10: {"NOTICE.": "y"}, 11: {"LOOK": "y", "LIKE?": "y"}, 12: {"INTERVIEWING": "y"}, 13: {"INTERESTED": "y"},
      14: {"WHEN?": "y"}, 15: {"NEAR": "y"}, 16: {"BESIDE": "b", "MINE.": "y"}, 17: {"BESIDE": "b", "YOURS?!": "b"}, 18: {"OFFICE,": "y"}, 19: {"BORROW": "y"},
      20: {"PEN.": "y"}, 21: {"PEN?!": "b"}, 22: {"SECURITY?": "y"}, 23: {"HELLO.": "y"}, 24: {"THAT?": "y"}, 25: {"FRIENDLY": "y", "COWORKER.": "y"}, 26: {"OKAY…": "y"},
      27: {"NUMBER.": "b", "WELCOME": "y"}, 28: {"WHY?": "y"}, 29: {"NETWORKING,": "y"}, 30: {"TRANSFER.": "y"}}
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


TOP = ["When she wants ONE more picture…", "\"OKAY, ONE MORE!\""]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def stamp(cv, t, t0, label, x, y, col="e8262a", size=60, rot=-10):
    if t < t0: return
    k = 1 + 1.2 * max(0, 1 - (t - t0) * 5)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
    f = skia.Font(TF_BLACK, size); w = f.measureText(label) + 50
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -size * 0.85, w / 2, size * 0.45), 14, 14)
    cv.drawRRect(r, P(C("ffffff", 0.92))); cv.drawRRect(r, P(C(col), stroke=8))
    text(cv, label, 0, 0, size, C(col), tf=TF_BLACK)
    cv.restore()


def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    frz = FREEZE[0] <= t < FREEZE[1] or PENP[0] <= t < PENP[1]
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t); draw_couch(cv)
    ds = dan_state(t); ss_ = soph_state(t); dx = dan_x(t)
    if t >= BAG[0]: bag(cv, *bag_pos(t, ds, dx)[:2], rot=bag_pos(t, ds, dx)[2])
    MV.draw_person(cv, t, ss_, SX, "girl")
    MV.draw_person(cv, t, ds, dx, "guy")
    couch_front(cv)
    if t < BAG[0]:
        bx, by, br = bag_pos(t, ds, dx); bag(cv, bx, by, br)
        a, b = hands_world(dx, ds, False); cv.drawCircle(b[0], b[1], 16, P(WHITE)); cv.drawCircle(b[0], b[1], 16, P(INK, stroke=5))
    if ss_.get("lphone"):
        a, b = hands_world(SX, ss_, True); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 30
        phone_screen(cv, t, mx, my, rot=-6)
        for h in (a, b): cv.drawCircle(h[0], h[1], 16, P(WHITE)); cv.drawCircle(h[0], h[1], 16, P(INK, stroke=5))
    sparkles(cv, t, S(25), E(29) + 0.4, SX, 900)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("10183a", 0.3)], [0.6, 1])))
    if INTER[0] <= t < INTER[1]:
        ia = clamp(min((t - INTER[0]) / 0.3, (INTER[1] - t) / 0.3))
        cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(700, 1000, 700, [C("000000", 0), C("000000", 0.5 * ia)], [0.4, 1])))
    if frz:
        for j in range(5):
            yy = (j * 397 + int(t * 900)) % H; cv.drawRect(skia.Rect(0, yy, W, yy + 6), P(C("ffffff", 0.18)))
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, S(0) + 0.2, E(2) + 0.3, "DANIEL: TOTALLY RELAXED", 486, col="23a455", fg="ffffff", size=46)
    tag(cv, t, TURN[0] + 0.1, E(3) + 0.4, "SOPHIA HAS ENTERED THE CHAT", 486, col="8a3aff", fg="ffffff", size=44)
    if E(6) + 0.1 <= t < S(7) + 0.2: bubble(cv, t, E(6) + 0.1, S(7) + 0.2, "*TAKES NOTES*", 360, 640, col="ffffff", size=44, rot=-6)
    tag(cv, t, INTER[0], INTER[0] + 1.6, "INTERROGATION MODE: ON", 486, col="e8262a", fg="ffffff", size=46)
    case_file(cv, t, S(8), E(14) + 0.3)
    office(cv, t, S(16) + 0.6, E(16) + 0.4)
    if FREEZE[0] <= t < S(17): tag(cv, t, FREEZE[0], S(17), "SOPHIA.EXE HAS STOPPED", 486, col="141414", fg="ffffff", size=46)
    case_file(cv, t, S(17) + 0.1, E(17) + 0.4, y=1090)
    evidence(cv, t, PENP[0], S(22) + 0.1)
    if S(22) + 0.4 <= t < E(22) + 0.3: stamp(cv, t, S(22) + 0.4, "SECURITY: SOPHIA", 540, 1200, col="e8262a", size=58, rot=-6)
    tag(cv, t, S(25) + 0.3, E(27) + 0.2, "*SUSPICIOUSLY SWEET*", 486, col="ff6b9d", fg="ffffff", size=48)
    welcome_msg(cv, t, S(28) + 0.2, CAMLOOK[0] + 0.2)
    tag(cv, t, E(30) + 0.05, BLACK, "DANIEL: REQUESTING TRANSFER", 486, col="141414", fg="ffd23f", size=44)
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

TOP = ["When he mentions his new coworker…", "\"WHO IS EMILY?!\""]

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
