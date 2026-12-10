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
GX, HS = 380.0, 700.0
CX0, CX1 = 170, 910
WHY = (E(5) + 0.05, S(6))
ZOOM = (S(8), E(12) + 0.3)
BREATH = (E(12) + 0.05, S(13))
PROC = (E(14) + 0.05, S(15))
DROP = (E(15) + 0.05, S(16))
PHONE_FLOOR = (560, 1590)
REVEAL = (E(18) + 0.05, S(19))
GRABP = (E(22) + 0.05, S(23))
BLACK = TOTAL - 0.35
ANGRY = (15, 16, 17, 20, 21, 24)

def hands_world(x, st, girl):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])

PL, PR = (60, 70), (-60, 70)
def nod(t, sp=7, a=5): return a * max(0, math.sin(t * sp))
def guy_state(t):
    st = dict(handL=PL, handR=PR, lphone=True, look=(0.3, 0.9), brows=(8, 8), mouth="flat", grass="mouth", tilt=0, rise=0.0, eyes="n", lean=4)
    st["blink"] = (t % 3.9) < 0.1
    if t < S(6):
        for i in (1, 3, 5):
            if S(i) - 0.1 <= t < E(i) + 0.3: st.update(bob=-nod(t, 9, 8), mouth="flat")                             # autopilot nods
        if S(5) <= t < E(5): st.update(brows=(14, 14))
        if WHY[0] <= t: st.update(mouth="smirk", eyes="happy")                                                       # winning the level
    if S(6) <= t < S(8):
        st.update(look=(0.3, 0.9))
        if S(7) <= t < E(7): st.update(look=(0.6, 0.6), mouth="smile", bob=-nod(t, 9, 6))
    if S(8) <= t < BREATH[0]:
        st.update(look=(0.8, -0.2), lphone=True, eyes="wide", brows=(18, 18), mouth="flat", sweat=t > S(9))
        if S(9) <= t < E(9): st.update(look=(0.2, -0.8), brows=(4, 20), mouth="flat")                               # searching memory
        if S(11) <= t < E(11): st.update(look=(0.2, -0.9), brows=(4, 22), mouth="smile", tilt=8)
        if S(12) <= t: st.update(look=(0.9, 0.0), eyes="wide", mouth="flat", brows=(20, 20))
    if BREATH[0] <= t < DROP[0]:
        st.update(look=(0.3, 0.9), eyes="n", brows=(8, 8), mouth="flat", lphone=True)
        if S(14) <= t < E(14) + 0.2: st.update(bob=-nod(t, 8, 8))
        if PROC[0] <= t < S(15): st.update(eyes="n", brows=(lerp(8, 30, ss(PROC[0], S(15), t)),) * 2, look=(0.3, lerp(0.9, 0.0, ss(PROC[0] + 0.6, S(15), t))))
        if S(15) <= t: st.update(eyes="wide", look=(0.9, 0.0), brows=(28, 28), mouth="o")
    if DROP[0] <= t < GRABP[0]:
        st.update(lphone=False, handL=(-130, -150), handR=(130, -150), eyes="wide", look=(0.9, 0.0), brows=(28, 28), mouth="o", lean=0, sweat=True)
        if S(17) <= t: st.update(handL=(-150, -60), handR=(150, -60))
        if S(18) <= t < E(18): st.update(handL=(150, -40), handR=(160, -80), brows=(24, 24))
        if REVEAL[0] <= t < S(19): st.update(handL=(60, 60), handR=(-60, 60), mouth="flat", brows=(20, 20))
        if S(19) <= t < S(20): st.update(mouth="flat", brows=(-4, 24), eyes="n", handL=(60, 60), handR=(-60, 60))
        if S(20) <= t < E(20): st.update(handL=(-150, -110), handR=(150, -40), eyes="n", brows=(-24, -24), mouth="o")
        if S(21) <= t < S(22): st.update(handL=(60, 60), handR=(-60, 60), eyes="n", brows=(16, 16), mouth="flat")
        if S(22) <= t: st.update(handL=(150, -40), handR=(160, -60), eyes="n", brows=(14, 14), mouth="smile", look=(1.0, 0.0), sweat=False)
    if GRABP[0] <= t:
        st.update(lphone=False, handL=(60, 60), handR=(-60, 60), eyes="n", look=(1.0, 0.0), brows=(10, 10), mouth="smile", lean=0)
        if S(24) <= t < E(24) + 0.2: st.update(eyes="wide", mouth="o", brows=(26, 26), handL=(-130, -150), handR=(130, -150))
        if E(24) + 0.2 <= t < E(25) + 0.2: st.update(eyes="n", mouth="flat", brows=(-10, -10))
        if E(25) + 0.2 <= t: st.update(look=(0.0, 0.0), eyes="n", mouth="flat", brows=(-6, 16), tilt=6)                 # to camera
        if S(26) <= t: st.update(handL=(-140, -90))
    st["amp"] = amp("G", t)
    return st

FOLD_L, FOLD_R = (150, 60), (-150, 60)
def girl_state(t):
    st = dict(handL=(-60, 60), handR=(-120, 40), look=(-1.0, 0.0), brows=(12, 12), mouth="smile", tilt=4, rise=0.0, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if t < S(6):
        st.update(eyes="n", brows=(10, 14))
        if S(0) <= t < E(0): st.update(handR=(-170, -60), handL=(60, 60))
        if S(2) <= t < E(2): st.update(handR=(-180, -90), handL=(120, -60), brows=(-14, -14), mouth="o", tilt=-6)
        if S(4) <= t < E(4): st.update(handL=(130, -140), handR=(-130, -140), brows=(-10, 16), mouth="o", tilt=8)
        if E(4) <= t: st.update(handL=(60, 60), handR=(-60, 60), brows=(-6, 10), mouth="flat", look=(-0.8, 0.5))
    if S(6) <= t < S(8):
        st.update(handL=(60, 60), handR=(-60, 60), eyes="squint", brows=(-14, -6), mouth="flat")
        if S(7) <= t: st.update(eyes="n", brows=(-6, 12))
    if S(8) <= t < BREATH[0]:
        st.update(handL=(60, 60), handR=(-60, 60), eyes="squint", brows=(-18, -10), mouth="flat", tilt=-4)
        if S(8) <= t < E(8): st.update(eyes="n", mouth="smile", brows=(4, 14))
        if S(10) <= t < E(10): st.update(brows=(-24, 10), tilt=-10)
        if S(12) - 0.4 <= t: st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", brows=(-24, -24), mouth="smirk", tilt=-8)       # folds arms
    if BREATH[0] <= t < S(15):
        k = math.sin(math.pi * ss(BREATH[0], BREATH[1], t))
        st.update(handL=FOLD_L, handR=FOLD_R, eyes="closed" if BREATH[0] + 0.2 < t < BREATH[1] - 0.1 else "n", bob=-14 * k, mouth="flat", brows=(10, 10), tilt=0)
        if S(13) <= t: st.update(eyes="n", mouth="smile", brows=(12, 12), look=(-1.0, 0.0), bob=0)                              # sweetly
        if PROC[0] <= t: st.update(eyes="squint", mouth="flat", brows=(-26, -26))                                              # the stare
    if S(15) <= t < REVEAL[0]:
        st.update(handL=(120, -100), handR=(-180, -80), eyes="wide", mouth="o", brows=(-30, -30), tilt=-6)
        if E(15) + 0.2 <= t: st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", mouth="flat", brows=(-26, -26))
        if S(17) <= t < E(17): st.update(handR=(-190, -70), handL=(60, 60), eyes="n", mouth="o", brows=(-30, -30))
    if REVEAL[0] <= t < S(23):
        st.update(handL=FOLD_L, handR=FOLD_R, eyes="happy", mouth="smirk", brows=(14, 14), tilt=8)                          # smug
        if S(19) <= t < E(19): st.update(eyes="n", mouth="smirk", brows=(-10, 14), tilt=-6)
        if S(21) <= t < E(21): st.update(handR=(-190, -60), handL=(60, 60), eyes="n", mouth="o", brows=(-24, -24), tilt=-6)
        if S(22) <= t: st.update(eyes="n", mouth="smile", brows=(10, 10), handL=(60, 60), handR=(-60, 60))
    if GRABP[0] <= t:
        k = ss(GRABP[0], GRABP[1], t)
        st.update(handL=lerp2((60, 60), (60, 70), k), handR=lerp2((-60, 60), (-60, 70), k), lphone=k > 0.5, look=(-0.3, 0.9), eyes="n", mouth="smile", brows=(10, 10), tilt=-4, lean=4)
        if S(23) <= t < E(23): st.update(eyes="happy", mouth="smile", look=(-0.6, 0.4))
        if S(24) <= t < S(25): st.update(look=(-0.3, 0.9), mouth="flat", bob=-nod(t, 9, 6))
        if S(25) <= t: st.update(look=(-0.2, 0.9), eyes="happy", mouth="smirk")
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- set (sunny afternoon living room)
def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1590), P(C("fbe9cf")))
    for y in range(0, 1590, 70): cv.drawLine(0, y, W, y, P(C("f6dfbf"), stroke=3))
    # big window: daytime sky, trees
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(300, 470, 780, 900), 12, 12), P(C("ffffff")))
    cv.drawRect(skia.Rect(318, 488, 762, 882), P(0, shader=lin(0, 488, 0, 882, [C("7cc8ff"), C("cdeeff")])))
    for (x, y, r) in ((400, 560, 26), (430, 548, 30), (460, 562, 24)): cv.drawCircle(x + 30 * math.sin(t * 0.2), y, r, P(C("ffffff")))
    cv.drawCircle(690, 560, 36, P(C("ffe066")))
    for (x, r) in ((360, 80), (520, 100), (700, 90)): cv.drawCircle(x, 880, r, P(C("5cbf6a"))); cv.drawCircle(x, 880, r, P(INK, stroke=5))
    cv.drawLine(540, 488, 540, 882, P(C("ffffff"), stroke=12)); cv.drawLine(318, 685, 762, 685, P(C("ffffff"), stroke=12))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(300, 470, 780, 900), 12, 12), P(INK, stroke=7))
    # sun patch on the wall
    cv.drawPath(poly([(780, 900), (1080, 1180), (1080, 1500), (780, 1300)]), P(C("fff3c4", 0.5)))
    # wall clock + bookshelf
    cv.drawCircle(150, 560, 56, P(C("ffffff"))); cv.drawCircle(150, 560, 56, P(INK, stroke=6))
    a = t * 0.8; cv.drawLine(150, 560, 150 + 36 * math.sin(a), 560 - 36 * math.cos(a), P(INK, stroke=5)); cv.drawLine(150, 560, 150 + 24 * math.sin(a / 12), 560 - 24 * math.cos(a / 12), P(INK, stroke=7))
    for y in (700, 820):
        cv.drawRect(skia.Rect(860, y, 1050, y + 12), P(C("b9773f"))); cv.drawRect(skia.Rect(860, y, 1050, y + 12), P(INK, stroke=4))
        for j, col in enumerate(("e8434a", "3a7bd5", "23a455", "ffcf3f", "8a3aff")):
            x = 870 + j * 34; cv.drawRect(skia.Rect(x, y - 70 + (j % 2) * 10, x + 26, y), P(C(col))); cv.drawRect(skia.Rect(x, y - 70 + (j % 2) * 10, x + 26, y), P(INK, stroke=3))
    # plant
    cv.drawPath(poly([(40, 1460), (130, 1460), (118, 1590), (52, 1590)]), P(C("e2725b"))); cv.drawPath(poly([(40, 1460), (130, 1460), (118, 1590), (52, 1590)]), P(INK, stroke=5))
    for an in (-50, -20, 10, 40):
        cv.save(); cv.translate(85, 1460); cv.rotate(an)
        cv.drawOval(skia.Rect(-20, -170, 20, 0), P(C("3fa65a"))); cv.drawOval(skia.Rect(-20, -170, 20, 0), P(INK, stroke=4)); cv.restore()
    cv.drawRect(skia.Rect(0, 1590, W, H), P(C("d8a46a")))
    for i in range(6): cv.drawLine(0, 1630 + i * 56, W, 1630 + i * 56, P(C("c48f56"), stroke=4))
    cv.drawOval(skia.Rect(80, 1660, 1000, 1890), P(C("7fb8a8"))); cv.drawOval(skia.Rect(80, 1660, 1000, 1890), P(INK, stroke=6))

def draw_couch(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.25), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 960, CX1, 1340), 70, 70)
    cv.drawRRect(r, P(C("e8a33a"))); cv.drawRRect(r, P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 990, (CX0 + CX1) / 2, 1320, P(C("cf8c28"), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C("cf8c28"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(C("e8a33a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("6a4a2a")))
    cv.save(); cv.translate(CX1 - 60, 1180); cv.rotate(10)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -60, 60, 60), 26, 26), P(C("3a7bd5"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -60, 60, 60), 26, 26), P(INK, stroke=6))
    cv.restore()

def couch_front(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C("f2b450"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C("cf8c28"), stroke=5))

def phone_screen(cv, t, x, y, rot=0, s=1.0, cracked=False):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, -34, 62, 34), 10, 10), P(C("1c1c24"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, -34, 62, 34), 10, 10), P(INK, stroke=4))
    cv.drawRect(skia.Rect(-52, -26, 52, 26), P(C("3a1a6a")))
    for j in range(12):
        gx_, gy_ = -46 + (j % 6) * 18, -18 + (j // 6) * 20
        cv.drawRect(skia.Rect(gx_, gy_ + 4 * math.sin(t * 6 + j), gx_ + 14, gy_ + 14 + 4 * math.sin(t * 6 + j)), P(C(["ff4f7b", "ffd23f", "3af0ff", "6cff8a"][j % 4])))
    if cracked:
        for (a, b) in (((-10, -26), (4, 0)), ((4, 0), (-20, 26)), ((4, 0), (40, 10)), ((4, 0), (30, -26))): cv.drawLine(a[0], a[1], b[0], b[1], P(C("ffffff"), stroke=3))
    cv.restore()

def drop_pos(t):
    hl = (GX - 94 + PL[0], MV.SEAT - 18 - 224 + PL[1]); hr = (GX + 94 + PR[0], hl[1])
    sx_, sy_ = (hl[0] + hr[0]) / 2, hl[1] - 4
    q = clamp((t - DROP[0]) / (DROP[1] + 0.25 - DROP[0]))
    x = lerp(sx_, PHONE_FLOOR[0], q); y = sy_ - 380 * 4 * q * (1 - q) + (PHONE_FLOOR[1] - sy_) * q ** 2
    return x, y, 900 * q

def processing(cv, t):
    a0, a1 = PROC
    if not (a0 <= t < a1 + 0.15): return
    k = clamp((t - a0) / (a1 - a0))
    cv.save(); cv.translate(330, 600)
    r = skia.RRect.MakeRectXY(skia.Rect(-180, -50, 180, 50), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=8)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=5))
    text(cv, "PROCESSING \"DIVORCE\"...", 0, -14, 24, C("141414"), tf=TF_BLACK)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-150, 6, 150, 34), 8, 8), P(C("e0e0e0")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-150, 6, -150 + 300 * k, 34), 8, 8), P(C("e8262a" if k > 0.9 else "3a7bd5")))
    cv.restore()

def memory(cv, t):
    a0, a1 = S(9), E(11) + 0.3
    if not (a0 <= t < a1): return
    a, k = pop(t, a0, 0.4); a = min(a, (a1 - t) / 0.15)
    cv.save(); cv.translate(330, 640); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    pth = skia.Path()
    for (cx, cy, r) in ((-130, 0, 80), (-50, -60, 90), (60, -50, 90), (130, 10, 75), (50, 70, 85), (-60, 70, 80)): pth.addCircle(cx, cy, r)
    pth = skia.Op(pth, skia.Path(), skia.PathOp.kUnion_PathOp) or pth
    cv.drawPath(pth, P(C("000000", 0.3), blur=10)); cv.drawPath(pth, P(C("ffffff"))); cv.drawPath(pth, P(INK, stroke=6))
    text(cv, "MEMORY.MP3", 0, -60, 28, C("8a8a99"), tf=TF_BLACK)
    words = ["blah", "COLLEAGUE?", "blah", "work...", "???"]
    for j, w in enumerate(words):
        if t > a0 + 0.25 * j:
            text(cv, w, -120 + (j % 3) * 120, -6 + (j // 3) * 60, 30 if w.isupper() else 26, C("e8262a" if w[0] in "C?" else "141414"), tf=TF_BLACK)
    for j in range(40):
        cv.drawPoint(-150 + (j * 37) % 300, -80 + (j * 53 + int(t * 200)) % 160, P(C("000000", 0.3), stroke=4))
    cv.restore(); cv.restore()

def hears(cv, t):
    for i in (0, 2, 4):
        a0, a1 = S(i) + 0.3, E(i) + 0.2
        if a0 <= t < a1:
            a, k = pop(t, a0, 0.3); a = min(a, (a1 - t) / 0.15)
            cv.save(); cv.translate(320, 620); cv.rotate(-5); cv.scale(k, k)
            chip(cv, 0, 0, "blah blah blah...", a=a, col="dddddd", fg="666666", size=40)
            cv.restore()
            chip(cv, 320, 545, "WHAT DANIEL HEARS:", a=a, col="141414", fg="ffffff", size=24)

# ---------------------------------------------------------------- HUD
def listening(t):
    if t < S(15): return 0.0
    if t < E(16): return ss(S(15), S(15) + 0.4, t)
    return 1.0 if t < GRABP[0] else lerp(1.0, 0.9, ss(GRABP[0], S(26), t))
def suspicion(t):
    K = [(0, 0.1), (S(5), 0.25), (S(6), 0.45), (S(8), 0.6), (S(10), 0.8), (S(12), 0.95), (S(15), 1.0), (REVEAL[0], 0.4), (S(22), 0.15), (S(23), 0.05)]
    v = K[0][1]
    for (a, b), (c, d) in zip(K, K[1:] + [(TOTAL + 9, K[-1][1])]):
        if a <= t: v = lerp(b, d, ss(c - 0.4, c, t)) if t >= c - 0.4 else b
    return v
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    for (cx, label, lv, good_hi) in ((345, "DANIEL ACTUALLY LISTENING", listening(t), True), (735, "SOPHIA'S SUSPICION", suspicion(t), False)):
        text(cv, label, cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        hi = lv if good_hi else 1 - lv
        c2 = "23a455" if hi > 0.6 else ("f39c12" if hi > 0.3 else "e8262a")
        if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, GX + 40, 1000)
def H_CU(t, z=1.85): return (z, HS - 30, 1000)
TWO = (1.15, 540, 1060)
def camera(t):
    if t < S(0) + 0.6:
        k = ss(0, S(0) + 0.6, t); return (lerp(3.4, 1.15, k), lerp(GX, 540, k), lerp(1170, 1060, k))      # open on his phone
    if S(8) <= t < BREATH[0]:
        if S(9) <= t < E(9) or S(11) <= t < E(11): return G_CU(t, 2.0)
        return H_CU(t, lerp(1.7, 2.6, ss(S(8), E(12), t)))                                                 # slow suspicious zoom
    if BREATH[0] <= t < S(14): return H_CU(t, 2.0)
    if PROC[0] <= t < S(15): return G_CU(t, lerp(1.9, 2.3, ss(PROC[0], S(15), t)))
    if DROP[0] <= t < S(16): return (1.15, 520, 1120)
    if S(16) <= t < E(16) + 0.1: return G_CU(t, lerp(2.4, 3.0, ss(S(16), S(16) + 0.2, t)))
    if REVEAL[0] <= t < S(19): return H_CU(t, 2.1)
    if GRABP[0] <= t < S(23): return TWO
    if E(25) <= t: return G_CU(t, lerp(2.0, 2.6, ss(E(25), TOTAL, t)))
    shots = [(0, lambda t: TWO), (1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (5, G_CU), (6, lambda t: H_CU(t, 1.9)), (7, G_CU),
             (13, lambda t: H_CU(t, 2.1)), (14, G_CU), (15, lambda t: H_CU(t, 2.4)),
             (17, lambda t: H_CU(t, 2.2)), (18, G_CU), (19, H_CU), (20, G_CU), (21, lambda t: H_CU(t, 2.1)), (22, G_CU), (23, H_CU), (24, lambda t: G_CU(t, 2.2)), (25, H_CU)]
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
    for a, amt in ((S(15), 18), (DROP[1] + 0.2, 10), (S(16), 18), (S(17), 10), (S(20), 10), (S(24), 16)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"WORK": "y", "TODAY.": "y"}, 1: {"HMM.": "y"}, 2: {"BLAMED": "b", "DIDN'T": "y"}, 3: {"CRAZY.": "y"}, 4: {"MANAGER": "y", "BELIEVED": "b"}, 5: {"UNBELIEVABLE.": "y"},
      6: {"LISTENING?": "b"}, 7: {"EVERY": "y", "WORD.": "y"}, 8: {"JUST": "y", "SAY?": "y"}, 9: {"SOMETHING": "y", "COLLEAGUE.": "y"}, 10: {"HER?": "y"},
      11: {"SOMETHING?": "y"}, 12: {"INTERESTING.": "b"}, 13: {"DIVORCE.": "b"}, 14: {"UNFORTUNATE.": "y"}, 15: {"DIVORCE?!": "b"}, 16: {"WHAT?!": "b"},
      17: {"NOW": "b", "LISTENING?!": "y"}, 18: {"HAPPENED?!": "y"}, 19: {"TESTING": "y", "YOU.": "y"}, 20: {"JOKE": "y", "DIVORCE": "b"}, 21: {"PRETEND": "b", "LISTEN": "y"},
      22: {"SORRY.": "y", "WORK.": "y"}, 23: {"FORGOT.": "b"}, 24: {"FORGOT?!": "b"}, 25: {"DISTRACTED.": "y"}, 26: {"PROFESSIONAL.": "y"}}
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
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t); draw_couch(cv)
    us = guy_state(t); gs = girl_state(t)
    MV.draw_person(cv, t, us, GX, "guy")
    MV.draw_person(cv, t, gs, HS, "girl")
    couch_front(cv)
    for st, x, girl in ((us, GX, False), (gs, HS, True)):
        if st.get("lphone"):
            a, b = hands_world(x, st, girl); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 4
            phone_screen(cv, t, mx, my, cracked=girl)
            for h in (a, b): cv.drawCircle(h[0], h[1], 16, P(WHITE)); cv.drawCircle(h[0], h[1], 16, P(INK, stroke=5))
    if DROP[0] <= t < GRABP[1] - 0.3:
        x, y, r = drop_pos(t)
        phone_screen(cv, t, x, y, rot=r if t < DROP[1] + 0.25 else 8, cracked=t >= DROP[1] + 0.25)
        if DROP[1] + 0.25 <= t < DROP[1] + 0.7: MV.grass_blade if False else None
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("2a1808", 0.25)], [0.6, 1])))
    if S(15) <= t < S(15) + 0.12 or S(16) <= t < S(16) + 0.1: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ff2020", 0.3)))
    if DROP[0] <= t < DROP[1] + 0.25:
        cv.drawRect(skia.Rect(0, 0, W, 110), P(C("000000"))); cv.drawRect(skia.Rect(0, H - 110, W, H), P(C("000000")))
    draw_top(cv, t)
    hud(cv, t)
    hears(cv, t)
    tag(cv, t, S(1), E(5) + 0.3, "AUTOPILOT: ON", 486, col="3a7bd5", fg="ffffff", size=48)
    tag(cv, t, S(7) + 0.3, E(7) + 0.4, "WORDS ACTUALLY HEARD: 0", 486, col="e8262a", fg="ffffff", size=46)
    memory(cv, t)
    if S(11) + 0.6 <= t < BREATH[1]: stamp(cv, t, S(11) + 0.6, "404: STORY NOT FOUND", 540, 1200, col="141414", size=56, rot=-6)
    tag(cv, t, S(12) + 0.1, BREATH[1], "TRAP: LOADING...", 486, col="8a3aff", fg="ffffff", size=50)
    if BREATH[0] + 0.1 <= t < S(13): bubble(cv, t, BREATH[0] + 0.1, S(13), "*DEEP BREATH*", 760, 640, col="ffffff", size=46, rot=6)
    processing(cv, t)
    if DROP[0] <= t < S(17): text(cv, "SLOW MOTION", 540, 78, 40, C("ffffff"), tf=TF_BLACK)
    if DROP[1] + 0.25 <= t < S(17): stamp(cv, t, DROP[1] + 0.25, "CRACK!", 660, 1250, col="141414", size=72, rot=8)
    if S(17) + 0.3 <= t < E(18): stamp(cv, t, S(17) + 0.3, "LISTENING: 100%", 540, 1200, col="23a455", size=60, rot=-6)
    if REVEAL[0] + 0.2 <= t < S(19): bubble(cv, t, REVEAL[0] + 0.2, S(19) + 0.2, "*SMUG*", 760, 640, col="ffd23f", size=56, rot=6)
    tag(cv, t, S(19) + 0.3, E(20) + 0.2, "IT WAS A TEST", 486, col="ffd23f", size=52)
    tag(cv, t, S(21) + 0.2, E(21) + 0.3, "TEST RESULT: FAILED", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, S(23) + 0.2, E(25) + 0.2, "SOPHIA: ALSO NOT LISTENING", 486, col="ff6b9d", fg="ffffff", size=44)
    tag(cv, t, E(26) + 0.05, BLACK, "SOPHIA 1 – 0 DANIEL", 486, col="141414", fg="ffffff", size=50)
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

TOP = ["When he says he's listening…", "\"EVERY WORD, BABE.\""]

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
