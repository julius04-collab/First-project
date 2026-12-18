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
GX, DOOR_X, DST = 380.0, 940.0, 640.0
CX0, CX1 = 130, 770
SX0, SX1, SX2 = 190.0, 330.0, 440.0
RING = (0.3, S(0) - 0.15)
ENTER = (E(1) - 1.0, S(2) + 0.1)
HIDE = (S(3), S(3) + 0.35)
KNOCK = (E(5) + 0.05, E(5) + 0.6)
RUN = (E(5) + 0.6, S(6) + 0.55)
GRAB = (E(7) + 0.05, S(8))
CROSS = (E(11) + 0.05, S(12))
DRAMA = (E(18) + 0.05, S(19))
STEP = (E(19) + 0.05, S(20))
BOXDROP = (S(20) + 0.15, S(20) + 0.45)
OPEN = (E(22) + 0.05, S(23))
STARE = (E(26) + 0.05, S(27))
CAMLOOK = (E(31) + 0.05, S(32))
BLACK = TOTAL - 0.35
ANGRY = (10, 18, 23, 25)
FLOOR = 1590

def dan_x(t):
    x = lerp(GX, DOOR_X, ss(RUN[0] + 0.2, RUN[1], t))
    return lerp(x, DST, ss(GRAB[0] + 0.6, GRAB[1] - 0.05, t))
def dan_rise(t): return ss(RUN[0], RUN[0] + 0.25, t)
def soph_x(t):
    x = lerp(-250, SX0, ss(*ENTER, t))
    x = lerp(x, SX1, ss(RUN[0] + 0.3, RUN[1] + 0.6, t))
    return lerp(x, SX2, ss(*STEP, t))
def moving(f, t): return abs(f(t + 0.03) - f(t - 0.03)) > 2

def hands_world(x, st, girl):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])

EAR_R = (6, -143)
UP_L, UP_R = (-130, -150), (130, -150)
SHRUG_L, SHRUG_R = (-120, -30), (120, -30)
BEHIND_L, BEHIND_R = (50, 170), (-50, 170)
def guy_state(t):
    st = dict(handL=(60, 150), handR=(-40, 150), look=(0.3, 0.9), brows=(10, 10), mouth="smile", grass="mouth", tilt=-4, rise=dan_rise(t), eyes="happy", lean=6)
    st["blink"] = (t % 3.7) < 0.1
    if moving(dan_x, t): st["walk"] = t * 14
    if t < RING[0]: st.update(eyes="closed", mouth="smile")
    if RING[0] <= t < RING[1]:
        j = max(0, 1 - (t - RING[0]) / 0.35)
        st.update(bob=-60 * math.sin(math.pi * min(1, (t - RING[0]) / 0.35)), eyes="wide", mouth="o", brows=(26, 26), lean=0, handR=lerp2((-40, 150), EAR_R, ss(RING[0] + 0.4, RING[1], t)))
    if RING[1] <= t < HIDE[0]:
        st.update(handR=EAR_R, phone_ear=True, look=(-0.2, -0.3), eyes="happy", mouth="grin", lean=0, tilt=0)
        if S(2) <= t: st.update(eyes="wide", mouth="flat", brows=(24, 24), look=(-1.0, 0.0))
    if HIDE[0] <= t < RUN[0]:
        st.update(handR=(40, 150), look=(-1.0, 0.0), eyes="n", mouth="grin", brows=(16, 16), lean=0, tilt=6)
        if S(3) <= t < E(3): st.update(look=(-0.6, -0.4))
        if S(4) <= t < E(4): st.update(eyes="wide", mouth="flat", brows=(22, 22), sweat=True)
        if S(5) <= t: st.update(eyes="happy", mouth="grin", handL=SHRUG_L, handR=SHRUG_R)
        if KNOCK[0] <= t: st.update(eyes="wide", mouth="o", brows=(28, 28), look=(1.0, 0.0), handL=(60, 150), handR=(-40, 150))
    if RUN[0] <= t < GRAB[0]:
        sw_ = math.sin(t * 14)
        st.update(look=(1.0, 0.0), eyes="wide", mouth="grin", brows=(20, 20), lean=0, tilt=0, handL=(-80 * sw_, 60), handR=(80 * sw_, 60))   # running
        if S(6) - 0.0 <= t and not moving(dan_x, t): st.update(bob=-14 * abs(math.sin(t * 9)), look=(-1.0, 0.0))                       # jogging in place
        if S(7) <= t < E(7): st.update(eyes="happy", mouth="grin", look=(-1.0, 0.0), handL=(-130, -120), handR=(150, -40))
    if GRAB[0] <= t < S(8):
        k = (t - GRAB[0]) / (GRAB[1] - GRAB[0])
        st.update(look=(1.0, 0.4) if k < 0.45 else (-1.0, 0.0), eyes="wide", mouth="flat", brows=(20, 20), lean=0, tilt=0)
        if 0.25 < k < 0.45: st.update(bob=40, handL=(140, 150), handR=(160, 150))                                                       # bends for box
        if k >= 0.45: st.update(handL=BEHIND_L, handR=BEHIND_R, bob=-10 * abs(math.sin(t * 12)), tilt=8 * math.sin(t * 10), eyes="happy", mouth="grin")   # awkward shuffle
    if S(8) <= t < S(20):
        st.update(look=(-1.0, 0.0), handL=BEHIND_L, handR=BEHIND_R, lean=0, tilt=4 * math.sin(t * 3), eyes="happy", mouth="grin", brows=(16, 16))
        if S(9) <= t < E(9) + 0.2: st.update(eyes="happy", mouth="smile", tilt=10)
        if S(10) <= t < E(10): st.update(eyes="wide", mouth="flat", brows=(24, 24))
        if S(11) <= t: st.update(eyes="n", mouth="smile", brows=(4, 12))
        if S(12) <= t: st.update(eyes="n", mouth="flat", brows=(16, 16), sweat=True)
        if S(13) <= t < E(13) or S(15) <= t < E(15): st.update(eyes="happy", mouth="grin", tilt=-6)
        if S(17) <= t < E(17): st.update(eyes="n", mouth="smile", look=(-0.4, -0.6), brows=(4, 20))
        if S(18) <= t: st.update(eyes="wide", mouth="flat", brows=(28, 28), sweat=True, tilt=0)
        if S(19) <= t: st.update(eyes="n", mouth="flat", brows=(10, 10))                                                              # "Money."
        if STEP[0] <= t: st.update(eyes="wide", lean=-8, brows=(28, 28))
    if S(20) <= t < S(27):
        st.update(look=(-1.0, 0.0), handL=UP_L, handR=UP_R, lean=-6, eyes="wide", mouth="o", brows=(26, 26), sweat=True, tilt=0)
        if S(21) <= t: st.update(handL=SHRUG_L, handR=SHRUG_R, lean=0)
        if S(22) <= t < E(22): st.update(handL=(-140, -90), handR=(40, 150), eyes="happy", mouth="grin", brows=(18, 18))            # presenting the discount
        if OPEN[0] <= t: st.update(handL=(60, 150), handR=(-40, 150), eyes="wide", mouth="flat")
        if S(24) <= t < E(24): st.update(handL=SHRUG_L, handR=SHRUG_R, eyes="n", mouth="smile", brows=(4, 18))
        if S(25) <= t < S(26): st.update(eyes="wide", mouth="flat", brows=(22, 22))
        if S(26) <= t: st.update(handR=(40, -190), handL=(60, 150), eyes="happy", mouth="grin", brows=(16, 16), tilt=-6)
        if STARE[0] <= t: st.update(eyes="wide", mouth="flat", brows=(20, 20), handR=(-40, 150), tilt=0)
    if S(27) <= t:
        st.update(look=(-1.0, 0.0), handL=(60, 150), handR=(-40, 150), eyes="wide", mouth="flat", brows=(20, 20), lean=0, tilt=0)
        if S(28) <= t < E(28): st.update(mouth="o", brows=(26, 26))
        if S(30) <= t < E(30): st.update(handL=(-130, -60), handR=(-40, 150), mouth="o", eyes="n", brows=(-6, 20))
        if CAMLOOK[0] <= t: st.update(look=(0.0, 0.0), eyes="n", mouth="flat", brows=(22, -2), bob=24, tilt=8, handL=(40, 200), handR=(-40, 200), sweat=False)   # defeated
    st["amp"] = amp("G", t)
    return st

FOLD_L, FOLD_R = (150, 60), (-150, 60)
PL, PR = (60, 70), (-60, 70)
POINT_R = (190, -70)
def soph_state(t):
    st = dict(handL=(60, 150), handR=(-60, 150), look=(1.0, 0.0), brows=(10, 10), mouth="flat", tilt=0, rise=1.0, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if moving(soph_x, t): st["walk"] = t * 9
    if t < S(6):
        st.update(eyes="squint", brows=(-10, 4))
        if S(2) <= t < E(2): st.update(eyes="n", mouth="o", brows=(4, 18))
        if S(4) <= t < E(4): st.update(handR=POINT_R, eyes="squint", mouth="o", brows=(-20, -20))
        if KNOCK[0] <= t: st.update(eyes="wide", look=(1.0, 0.0), brows=(20, 20), mouth="flat")
    if S(6) <= t < S(12):
        st.update(eyes="squint", mouth="flat", brows=(-14, -6))
        if S(6) <= t < E(6): st.update(handL=SHRUG_L, handR=SHRUG_R, eyes="n", mouth="o")
        if S(8) <= t < E(8): st.update(handR=POINT_R, mouth="o")
        if S(9) <= t < E(9) + 0.2: st.update(eyes="n", brows=(-24, 14))
        if S(10) <= t < E(10): st.update(handR=POINT_R, eyes="n", mouth="o", brows=(-30, -30))
        if CROSS[0] <= t: st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", brows=(-22, -22))
    if S(12) <= t < OPEN[0]:
        st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", mouth="flat", brows=(-20, -20), tilt=-4)
        if S(16) <= t < E(16): st.update(eyes="happy", mouth="grin", brows=(18, 18), tilt=8, handL=(70, 20), handR=(-70, 20))
        if S(17) <= t: st.update(eyes="squint", mouth="flat", brows=(-24, -24))
        if S(18) <= t: st.update(eyes="wide", mouth="flat", brows=(-30, -30), tilt=0)
        if DRAMA[0] <= t: st.update(eyes="squint", brows=(-30, -30))
        if S(19) <= t: st.update(eyes="squint", brows=(-30, -10), mouth="flat")
        if S(21) <= t < E(21): st.update(mouth="o")
    if OPEN[0] <= t < S(27):
        k = ss(*OPEN, t)
        st.update(handL=(60, 150), handR=lerp2((-60, 150), (190, -60), k), eyes="n", mouth="flat", brows=(10, 10), tilt=0, look=(0.6, 0.6) if k < 0.7 else (1.0, 0.0))
        if S(23) <= t: st.update(eyes="wide", mouth="o", brows=(-30, -30), handR=(190, -60))                                           # discovery
        if S(24) <= t: st.update(eyes="squint", mouth="flat", brows=(-24, -24))
        if S(25) <= t < E(25): st.update(eyes="n", mouth="o", brows=(-30, -30))
        if STARE[0] <= t: st.update(eyes="squint", mouth="flat", brows=(-30, -30), handR=(-60, 150), handL=FOLD_L)
    if S(27) <= t:
        st.update(handL=PL, handR=PR, lphone=True, look=(0.3, 0.9), eyes="squint", mouth="smirk", brows=(-10, 10), tilt=0)
        if S(28) <= t: st.update(eyes="happy", mouth="smirk")
        if S(29) <= t < E(29): st.update(look=(1.0, 0.0), eyes="happy", mouth="grin", tilt=8)
        if S(31) <= t: st.update(look=(1.0, 0.0), eyes="happy", mouth="smirk", tilt=8, brows=(16, 16))
        if CAMLOOK[0] <= t: st.update(look=(0.3, 0.9))
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- props
def phone_small(cv, x, y, rot=0, s=1.0, ring=False, t=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    if ring:
        for k in (1, 2):
            a_ = 0.6 * (1 - ((t * 3 + k * 0.5) % 1))
            p = skia.Path(); p.addArc(skia.Rect(-40 - 22 * k, -70 - 22 * k, 40 + 22 * k, 70 + 22 * k), -40, 80); cv.drawPath(p, P(C("23a455", a_), stroke=6))
            p = skia.Path(); p.addArc(skia.Rect(-40 - 22 * k, -70 - 22 * k, 40 + 22 * k, 70 + 22 * k), 140, 80); cv.drawPath(p, P(C("23a455", a_), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-30, -50, 30, 50), 10, 10), P(C("1c1c24"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-30, -50, 30, 50), 10, 10), P(INK, stroke=4))
    cv.drawRect(skia.Rect(-23, -40, 23, 40), P(C("23a455" if ring else "9ad8ff")))
    cv.restore()

def phone_screen(cv, t, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-40, -62, 40, 62), 10, 10), P(C("1c1c24"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-40, -62, 40, 62), 10, 10), P(INK, stroke=4))
    cv.drawRect(skia.Rect(-32, -52, 32, 52), P(C("fff0f6")))
    for j in range(3): cv.drawRect(skia.Rect(-26, -44 + j * 32, 26, -20 + j * 32), P(C(["ff6b9d", "ffd23f", "ffb3c7"][j])))
    cv.restore()

def box(cv, x, y, s=1.0, rot=0, opened=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    w, h = 170, 115
    if opened > 0:
        for k in (-1, 1):
            fl = poly([(k * w, -h), (0, -h), (0, -h - 90 * opened), (k * w * 1.05, -h - 70 * opened)])
            cv.drawPath(fl, P(C("b07e48"))); cv.drawPath(fl, P(INK, stroke=5))
    cv.drawRect(skia.Rect(-w, -h, w, h), P(C("c8965a"))); cv.drawRect(skia.Rect(-w, -h, w, h), P(INK, stroke=6))
    if opened <= 0: cv.drawRect(skia.Rect(-26, -h, 26, h), P(C("e0c08a"))); cv.drawRect(skia.Rect(-26, -h, 26, h), P(INK, stroke=3))
    else: cv.drawRect(skia.Rect(-w + 10, -h, w - 10, -h + 24), P(C("3a2a1a")))
    cv.drawRect(skia.Rect(40, 10, 150, 80), P(C("ffffff"))); cv.drawRect(skia.Rect(40, 10, 150, 80), P(INK, stroke=3))
    for j in range(4): cv.drawLine(52, 24 + j * 14, 138 - (j % 2) * 30, 24 + j * 14, P(INK, stroke=3))
    text(cv, "FRAGILE", -96, 40, 26, C("e8262a"), tf=TF_BLACK)
    cv.restore()

def headset(cv, t, x, y, s=1.0, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    hue = ["ff3df2", "3af0ff", "6cff8a", "ffd23f"][int(t * 6) % 4]
    cv.drawCircle(0, 10, 120, P(C(hue, 0.25), blur=30))
    hb = skia.Path(); hb.addArc(skia.Rect(-95, -100, 95, 90), 180, 180)
    cv.drawPath(hb, P(INK, stroke=26)); cv.drawPath(hb, P(C("2b2b38"), stroke=16)); cv.drawPath(hb, P(C(hue), stroke=4))
    for k in (-1, 1):
        er = skia.RRect.MakeRectXY(skia.Rect(k * 95 - 34, -20, k * 95 + 34, 66), 20, 20)
        cv.drawRRect(er, P(C("1c1c24"))); cv.drawRRect(er, P(INK, stroke=5))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(k * 95 - 18, -4, k * 95 + 18, 50), 10, 10), P(C(hue)))
    mp = skia.Path(); mp.moveTo(-95, 40); mp.quadTo(-80, 110, -20, 100); cv.drawPath(mp, P(INK, stroke=7)); cv.drawCircle(-18, 100, 10, P(INK))
    cv.restore()

def box_state(t, ds):
    """returns (x, y, rot, opened, layer) layer: 'back' behind Daniel, 'front' in front"""
    if t < GRAB[0] + 0.3: return None
    k = (t - GRAB[0]) / (GRAB[1] - GRAB[0])
    if k < 0.45 and t < GRAB[1]: return (DOOR_X + 20, FLOOR - 115, 0, 0, "front")
    if t < BOXDROP[0]:
        x = dan_x(t); hip = MV.SEAT - 18 - 200 - ds.get("bob", 0)
        return (x - 10, hip - 90, 4 * math.sin(t * 5), 0, "back")
    if t < BOXDROP[1]:
        q = ss(*BOXDROP, t); x0 = dan_x(BOXDROP[0]) - 10; hip = MV.SEAT - 218
        return (lerp(x0, 540, q), lerp(hip - 90, FLOOR - 115, q * q), 20 * math.sin(q * 3), 0, "front")
    op = ss(OPEN[0] + 0.1, OPEN[0] + 0.5, t)
    return (540, FLOOR - 115, 0, op, "front")

def headset_pos(t, gs):
    if t < OPEN[0] + 0.3: return None
    a, b = hands_world(soph_x(t), gs, True)
    k = ss(OPEN[0] + 0.3, OPEN[1], t)
    if t < S(27):
        return (lerp(540, b[0] + 10, k), lerp(FLOOR - 230, b[1] - 20, k), 0.95)
    return None

# ---------------------------------------------------------------- set: afternoon living room with front door
def draw_room(cv, t, door_open=0.0, knock=0.0):
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), P(C("dff0e6")))
    for x in range(0, W, 60): cv.drawLine(x, 400, x, FLOOR, P(C("d2e8dc"), stroke=18))
    cv.drawRect(skia.Rect(0, 1380, W, 1400), P(C("ffffff"))); cv.drawRect(skia.Rect(0, 1380, W, 1400), P(INK, stroke=3))
    # round window
    cv.drawCircle(330, 640, 150, P(C("ffffff"))); cv.drawCircle(330, 640, 134, P(0, shader=lin(0, 506, 0, 774, [C("7cc8ff"), C("d9f2ff")])))
    cv.drawCircle(380, 590, 30, P(C("ffe066"))); cv.drawCircle(270, 660, 26, P(C("ffffff"))); cv.drawCircle(300, 652, 30, P(C("ffffff")))
    cv.drawLine(196, 640, 464, 640, P(C("ffffff"), stroke=10)); cv.drawLine(330, 506, 330, 774, P(C("ffffff"), stroke=10))
    cv.drawCircle(330, 640, 150, P(INK, stroke=7))
    # shelf with old headset trophy
    cv.drawRect(skia.Rect(520, 760, 760, 776), P(C("b9773f"))); cv.drawRect(skia.Rect(520, 760, 760, 776), P(INK, stroke=4))
    cv.save(); cv.translate(640, 712); cv.scale(0.4, 0.4)
    hb = skia.Path(); hb.addArc(skia.Rect(-95, -100, 95, 90), 180, 180); cv.drawPath(hb, P(INK, stroke=26)); cv.drawPath(hb, P(C("e8434a"), stroke=16))
    for k in (-1, 1): cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(k * 95 - 34, -20, k * 95 + 34, 66), 20, 20), P(C("2b2b38")))
    cv.restore()
    # front door (right)
    dx0, dx1, dy0 = 830, 1060, 620
    cv.drawRect(skia.Rect(dx0 - 16, dy0 - 16, dx1 + 16, FLOOR), P(C("ffffff"))); cv.drawRect(skia.Rect(dx0 - 16, dy0 - 16, dx1 + 16, FLOOR), P(INK, stroke=5))
    if door_open > 0:
        cv.drawRect(skia.Rect(dx0, dy0, dx1, FLOOR), P(0, shader=lin(0, dy0, 0, FLOOR, [C("9ad8ff"), C("c9f0c4")])))
        cv.drawRect(skia.Rect(dx0, 1400, dx1, FLOOR), P(C("8fc97a")))
        cv.drawRect(skia.Rect(dx0 + 20, FLOOR - 30, dx1 - 20, FLOOR), P(C("a0522d")))
        w_ = (dx1 - dx0) * (1 - 0.8 * door_open)
        cv.drawPath(poly([(dx0, dy0), (dx0 + w_, dy0 + 30 * door_open), (dx0 + w_, FLOOR - 10 * door_open), (dx0, FLOOR)]), P(C("e8553a")))
        cv.drawPath(poly([(dx0, dy0), (dx0 + w_, dy0 + 30 * door_open), (dx0 + w_, FLOOR - 10 * door_open), (dx0, FLOOR)]), P(INK, stroke=6))
    else:
        jx = 6 * math.sin(t * 80) * knock
        cv.drawRect(skia.Rect(dx0 + jx, dy0, dx1 + jx, FLOOR), P(C("e8553a"))); cv.drawRect(skia.Rect(dx0 + jx, dy0, dx1 + jx, FLOOR), P(INK, stroke=6))
        for (a, b) in ((660, 1040), (1080, 1540)): cv.drawRect(skia.Rect(dx0 + 30 + jx, a, dx1 - 30 + jx, b), P(C("cf4429"))); cv.drawRect(skia.Rect(dx0 + 30 + jx, a, dx1 - 30 + jx, b), P(INK, stroke=4))
        cv.drawCircle(dx0 + 30 + jx, 1100, 14, P(C("ffd23f"))); cv.drawCircle(dx0 + 30 + jx, 1100, 14, P(INK, stroke=4))
    cv.drawRect(skia.Rect(0, FLOOR, W, H), P(C("b98a5e")))
    for i in range(6): cv.drawLine(0, FLOOR + 40 + i * 56, W, FLOOR + 40 + i * 56, P(C("a87a50"), stroke=4))
    cv.drawOval(skia.Rect(60, 1680, 780, 1880), P(C("f2a8c0"))); cv.drawOval(skia.Rect(60, 1680, 780, 1880), P(INK, stroke=6))

COUCH, COUCH_D, COUCH_F = "5b6bd6", "4a58b8", "6f7fe6"
def draw_couch(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.25), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 960, CX1, 1340), 70, 70)
    cv.drawRRect(r, P(C(COUCH))); cv.drawRRect(r, P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 990, (CX0 + CX1) / 2, 1320, P(C(COUCH_D), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C(COUCH_D))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(C(COUCH))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("3a2a1a")))

def couch_front(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C(COUCH_F))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C(COUCH_D), stroke=5))

# ---------------------------------------------------------------- inserts (screen space)
def sale_tag(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(560, 1060); cv.rotate(-8 + 3 * math.sin(t * 4)); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    tg = poly([(-300, -170), (260, -170), (360, 0), (260, 170), (-300, 170)])
    cv.drawPath(tg, P(C("000000", 0.35), blur=12)); cv.drawPath(tg, P(C("ffd23f"))); cv.drawPath(tg, P(INK, stroke=8))
    cv.drawCircle(250, 0, 24, P(C("ffffff"))); cv.drawCircle(250, 0, 24, P(INK, stroke=5))
    text(cv, "SALE!", -40, -70, 70, C("e8262a"), tf=TF_BLACK)
    text(cv, "10% OFF!!!", -40, 30, 92, C("141414"), tf=TF_BLACK)
    text(cv, "was $389  now $349.99", -40, 110, 30, C("555555"), tf=TF_B)
    cv.drawLine(-210, 98, -60, 98, P(C("e8262a"), stroke=5))
    # daniel's thumb over the price
    if t > t0 + 0.7:
        cv.drawCircle(60, 100, 60, P(WHITE)); cv.drawCircle(60, 100, 60, P(INK, stroke=6))
        text(cv, "*thumb*", 60, 110, 24, C("888888"), tf=TF_B)
    cv.restore(); cv.restore()

def calendar(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(540, 640); cv.rotate(4); cv.scale(0.8 * k, 0.8 * k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-300, -200, 300, 200), 20, 20)
    cv.drawRRect(r, P(C("000000", 0.35), blur=10)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-300, -200, 300, -110), 20, 20), P(C("e8262a")))
    text(cv, "OLD HEADSET", 0, -138, 44, C("ffffff"), tf=TF_BLACK)
    text(cv, "Bought: LAST MONTH", 0, -50, 38, C("141414"), tf=TF_BLACK)
    text(cv, "Age: 31 days", 0, 10, 38, C("141414"), tf=TF_BLACK)
    if t > t0 + 0.8: text(cv, "Condition: \"ANCIENT\"", 0, 90, 40, C("e8262a"), tf=TF_BLACK)
    cv.restore(); cv.restore()

def cart(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(790, 1110); cv.rotate(3); cv.scale(0.8 * k, 0.8 * k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-250, -300, 250, 300), 36, 36)
    cv.drawRRect(r, P(C("000000", 0.35), blur=12)); cv.drawRRect(r, P(C("1c1c24"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-232, -282, 232, 282), 26, 26), P(C("fff7fb")))
    text(cv, "MY CART", 0, -228, 40, C("141414"), tf=TF_BLACK)
    # handbag
    cv.save(); cv.translate(0, -90)
    hp = skia.Path(); hp.moveTo(-60, -40); hp.quadTo(0, -130, 60, -40); cv.drawPath(hp, P(INK, stroke=10))
    bg_ = poly([(-110, -40), (110, -40), (130, 80), (-130, 80)]); cv.drawPath(bg_, P(C("8a3aff"))); cv.drawPath(bg_, P(INK, stroke=6))
    cv.drawRect(skia.Rect(-20, -10, 20, 20), P(C("ffd23f"))); cv.drawRect(skia.Rect(-20, -10, 20, 20), P(INK, stroke=3))
    cv.restore()
    text(cv, "Designer Handbag", 0, 40, 32, C("141414"), tf=TF_BLACK)
    text(cv, "was $899", -80, 90, 28, C("888888"), tf=TF_B); cv.drawLine(-140, 80, -20, 80, P(C("e8262a"), stroke=4))
    text(cv, "$849 ON SALE!", 60, 130, 34, C("e8262a"), tf=TF_BLACK)
    done = t >= S(31) + 0.6
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-180, 170, 180, 250), 20, 20), P(C("23a455" if done else "ff6b9d")))
    text(cv, "ORDER PLACED ✓" if done else "BUY NOW", 0, 224, 38, C("ffffff"), tf=TF_BLACK)
    cv.restore(); cv.restore()

# ---------------------------------------------------------------- HUD
def keyed(K, t):
    v = K[0][1]
    for (c, d) in K[1:]:
        if t >= c - 0.35: v = lerp(v, d, ss(c - 0.35, c, t))
    return v
def secret(t): return keyed([(0, 1.0), (S(2), 0.8), (S(4), 0.6), (S(8), 0.35), (S(10), 0.15), (S(14), 0.1), (OPEN[0] + 0.5, 0.0)], t)
def suspicion(t): return keyed([(0, 0.0), (S(2), 0.4), (S(4), 0.6), (S(6), 0.7), (S(10), 0.85), (S(18), 1.0)], t)
def wallet(t): return keyed([(0, 0.35), (S(29), 0.2), (S(31) + 0.6, 0.0)], t)
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    late = t >= S(27)
    rows = ((345, "DANIEL'S WALLET" if late else "SECRET: HIDDEN", wallet(t) if late else secret(t), True),
            (735, "SOPHIA'S SUSPICION", suspicion(t), False))
    for (cx, label, lv, good_hi) in rows:
        text(cv, label, cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        g_ = lv if good_hi else 1 - lv
        c2 = "23a455" if g_ > 0.6 else ("f39c12" if g_ > 0.3 else "e8262a")
        if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, dan_x(t) + 30, 1000 - 200 * dan_rise(t))
def H_CU(t, z=1.85): return (z, soph_x(t) - 20, 800)
TWO = (1.12, 540, 1040)
def camera(t):
    if t < S(2) + 0.2:
        if t < RING[1]: return (lerp(1.25, 1.6, ss(0, RING[1], t)), GX + 60, 1060)
        return G_CU(t, 1.8) if t < ENTER[0] else TWO
    if KNOCK[0] <= t < S(8): return (1.12, 600, 1040)
    if CROSS[0] <= t < S(12): return H_CU(t, 2.0)
    if DRAMA[0] <= t < S(19): return H_CU(t, lerp(1.9, 2.6, ss(*DRAMA, t)))
    if STEP[0] <= t < S(20): return TWO
    if BOXDROP[0] <= t < BOXDROP[1] + 0.3: return TWO
    if OPEN[0] <= t < S(23) + 0.3: return (1.4, 520, 1150)
    if STARE[0] <= t < S(27): return H_CU(t, 2.2)
    if CAMLOOK[0] <= t: return G_CU(t, lerp(1.9, 2.6, ss(CAMLOOK[0], TOTAL, t)))
    shots = [(2, lambda t: TWO), (3, G_CU), (4, H_CU), (5, G_CU), (8, H_CU), (9, G_CU), (10, lambda t: H_CU(t, 2.1)), (11, G_CU),
             (12, H_CU), (13, G_CU), (14, H_CU), (15, G_CU), (16, lambda t: H_CU(t, 2.0)), (17, G_CU), (18, lambda t: H_CU(t, 2.2)),
             (19, lambda t: G_CU(t, 2.1)), (20, G_CU), (21, H_CU), (22, G_CU), (23, H_CU), (24, G_CU), (25, lambda t: H_CU(t, 2.1)), (26, G_CU),
             (27, H_CU), (28, G_CU), (29, lambda t: H_CU(t, 2.0)), (30, G_CU), (31, lambda t: H_CU(t, 2.1))]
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
    for a, amt in ((RING[0], 8), (KNOCK[0], 6), (S(10), 8), (S(18), 12), (BOXDROP[1], 10), (S(23), 16), (S(25), 8)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"PACKAGE.": "y"}, 1: {"DOOR.": "y"}, 2: {"PACKAGE?": "b"}, 3: {"PACKAGE?": "y"}, 4: {"HEARD": "y"}, 5: {"NEIGHBOUR'S": "y"},
      6: {"RUNNING?": "y"}, 7: {"EXERCISE!": "y"}, 8: {"BEHIND": "y"}, 9: {"HANDS.": "y"}, 10: {"BOX!": "b"}, 11: {"NOTICED.": "y"},
      12: {"BUY?": "y"}, 13: {"NOTHING": "y"}, 14: {"SHOW": "y"}, 15: {"SURPRISE.": "y"}, 16: {"ME?": "y"}, 17: {"NO.": "b"},
      18: {"HOW": "b", "MUCH": "b", "COST?": "y"}, 19: {"MONEY.": "y"}, 20: {"SALE!": "y"}, 21: {"MUCH?": "b"}, 22: {"DISCOUNT,": "y", "PRICE.": "b"},
      23: {"ANOTHER": "b", "HEADSET?!": "y"}, 24: {"OLD.": "y"}, 25: {"LAST": "y", "MONTH!": "b"}, 26: {"ONE": "y", "MONTH": "y", "OLD!": "y"},
      27: {"ORDERING": "y"}, 28: {"WHAT?": "y"}, 29: {"HANDBAG.": "b"}, 30: {"ALREADY": "y"}, 31: {"SALE.": "y"}, 32: {"BOX": "y", "OUTSIDE.": "y"}}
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
            if who in ("G", "H", "D"):
                chip(cv, 540, CAP_Y - 128, {"H": "SOPHIA", "G": "DANIEL", "D": "DELIVERY DRIVER (PHONE)"}[who], a=0.95, col="ffd23f" if who == "H" else "ffffff", fg="1a1a1a", size=30)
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
    dopen = ss(GRAB[0], GRAB[0] + 0.3, t) * (1 - ss(GRAB[1] - 0.3, GRAB[1], t))
    knock = 1.0 if KNOCK[0] <= t < KNOCK[1] and int((t - KNOCK[0]) * 6) % 2 == 0 else 0.0
    draw_room(cv, t, dopen, knock)
    draw_couch(cv)
    us = guy_state(t); gs = soph_state(t); dx = dan_x(t); sx_ = soph_x(t)
    bs = box_state(t, us)
    if t < RING[0] + 0.5: phone_small(cv, GX - 150, 1300, rot=-70, s=0.9, ring=t >= RING[0] - 0.1, t=t)
    if bs and bs[4] == "back": box(cv, bs[0], bs[1], 1.0, bs[2])
    if us["rise"] < 0.5: MV.draw_person(cv, t, us, dx, "guy"); couch_front(cv)
    else: couch_front(cv); MV.draw_person(cv, t, us, dx, "guy")
    if sx_ > -200: MV.draw_person(cv, t, gs, sx_, "girl")
    if us.get("phone_ear"):
        a, b = hands_world(dx, us, False); phone_small(cv, b[0] - 4, b[1] + 6, rot=10, s=0.7)
        cv.drawCircle(b[0], b[1] + 30, 16, P(WHITE)); cv.drawCircle(b[0], b[1] + 30, 16, P(INK, stroke=5))
    if bs and bs[4] == "front":
        if bs[3] > 0 and t >= OPEN[0] + 0.3 and t < OPEN[0] + 0.3: pass
        box(cv, bs[0], bs[1], 1.0, bs[2], opened=bs[3])
    hp = headset_pos(t, gs)
    if hp:
        headset(cv, t, hp[0], hp[1], hp[2], rot=-10)
        a, b = hands_world(sx_, gs, True); cv.drawCircle(b[0], b[1], 16, P(WHITE)); cv.drawCircle(b[0], b[1], 16, P(INK, stroke=5))
    if gs.get("lphone"):
        a, b = hands_world(sx_, gs, True); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 30
        phone_screen(cv, t, mx, my, rot=6)
        for h in (a, b): cv.drawCircle(h[0], h[1], 16, P(WHITE)); cv.drawCircle(h[0], h[1], 16, P(INK, stroke=5))
    if KNOCK[0] <= t < KNOCK[1] + 0.3:
        for j in range(2):
            if t > KNOCK[0] + 0.18 * j: text(cv, "KNOCK", 830 + 30 * j, 880 + 90 * j, 56, C("141414"), tf=TF_BLACK)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("203020", 0.25)], [0.6, 1])))
    if DRAMA[0] <= t < S(19): cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 900, 800, [C("000000", 0), C("000000", 0.6)], [0.35, 1])))
    draw_top(cv, t)
    hud(cv, t)
    if RING[0] <= t < RING[0] + 0.9: bubble(cv, t, RING[0], RING[0] + 0.9, "*BZZZ BZZZ*", 330, 800, col="ffffff", size=50, rot=-6)
    tag(cv, t, S(1) + 0.2, E(1) + 0.3, "SECRET MISSION: ACTIVE", 486, col="141414", fg="6cff8a", size=46)
    if HIDE[0] <= t < E(3) + 0.3: bubble(cv, t, HIDE[0], E(3) + 0.3, "*LOCKS PHONE*", 700, 640, col="ffffff", size=44, rot=6)
    tag(cv, t, RUN[0], E(6) + 0.3, "DANIEL'S FASTEST RUN EVER", 486, col="e8262a", fg="ffffff", size=46)
    if GRAB[0] + 0.5 <= t < S(8) + 0.4: bubble(cv, t, GRAB[0] + 0.5, S(8) + 0.4, "*VERY NATURAL WALK*", 540, 640, col="ffffff", size=44, rot=-5)
    if S(9) + 0.3 <= t < E(9) + 0.4: stamp(cv, t, S(9) + 0.3, "100% HANDS", 760, 1200, col="3a7bd5", size=60, rot=8)
    tag(cv, t, S(12) + 0.1, E(13) + 0.2, "THE INTERROGATION", 486, col="141414", fg="ffd23f", size=50)
    if S(17) + 0.4 <= t < E(17) + 0.4: stamp(cv, t, S(17) + 0.4, "TECHNICALLY", 540, 1200, col="f39c12", size=60, rot=-6)
    if DRAMA[0] <= t < S(19): tag(cv, t, DRAMA[0], S(19), "*DRAMATIC PAUSE*", 486, col="141414", fg="ffffff", size=50)
    if STEP[0] <= t < S(20) + 0.2: bubble(cv, t, STEP[0], S(20) + 0.2, "*STEPS CLOSER*", 300, 640, col="ffffff", size=46, rot=-6)
    if BOXDROP[1] <= t < BOXDROP[1] + 0.8: text(cv, "THUD!", 540, 1280, 90, C("e8262a"), tf=TF_BLACK)
    sale_tag(cv, t, S(22) + 0.2, E(22) + 0.4)
    if S(23) + 0.2 <= t < E(23) + 0.4: stamp(cv, t, S(23) + 0.2, "HEADSET #2", 760, 1200, col="8a3aff", size=62, rot=8)
    calendar(cv, t, S(25) + 0.2, STARE[0] + 0.2)
    tag(cv, t, S(27) + 0.3, E(28) + 0.2, "SOPHIA'S REVENGE: LOADING", 486, col="ff6b9d", fg="ffffff", size=44)
    cart(cv, t, S(29) + 0.1, BLACK)
    tag(cv, t, E(32) + 0.05, BLACK, "HEADSET $349 vs HANDBAG $849", 486, col="141414", fg="ffd23f", size=44)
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

TOP = ["When he buys something without telling you…", "\"WHAT PACKAGE?\""]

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
