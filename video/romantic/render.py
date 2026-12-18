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
SX, GX, GX_N = 300.0, 600.0, 720.0
CX0, CX1 = 130, 770
FLOOR = 1590
STARE = (E(11) + 0.05, S(12))
STAND = (S(13), S(13) + 0.4)
NIGHT = (E(13) + 0.1, S(14) - 0.05)
NIGHT_T = (NIGHT[0] + NIGHT[1]) / 2
GIVE = (S(14) + 0.05, S(14) + 0.6)
WHAT_P = (E(18) + 0.05, S(19))
AWK = (E(21) + 0.05, S(22))
TURN = (E(22) + 0.05, S(23))
RUN = (E(23) + 0.1, E(23) + 0.55)
GRABP = (E(23) + 0.15, E(23) + 0.45)
WIND = (E(23) + 0.45, E(23) + 0.75)
FLY = (E(23) + 0.75, E(23) + 1.2)
BLACK = TOTAL - 0.3
ANGRY = (4, 18, 20)

def night(t): return t >= NIGHT_T
def dan_x(t):
    if not night(t): return GX
    return lerp(GX_N, 1450, ss(*RUN, t))
def dan_rise(t): return 1.0 if night(t) else ss(*STAND, t)
def moving(f, t): return abs(f(t + 0.03) - f(t - 0.03)) > 2

def hands_world(x, st, girl):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])

SHRUG_L, SHRUG_R = (-120, -30), (120, -30)
CHEST_R = (-90, 60)
def guy_state(t):
    st = dict(handL=(60, 150), handR=(-40, 150), look=(-1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=-3, rise=dan_rise(t), eyes="n", lean=4)
    st["blink"] = (t % 3.7) < 0.1
    if not night(t):
        st.update(look=(-0.7, 0.3), eyes="n", mouth="smile")
        if S(1) <= t < E(1): st.update(eyes="n", mouth="flat", brows=(4, 4), look=(-0.8, 0.5))
        if S(2) <= t: st.update(look=(-1.0, 0.0))
        if S(3) <= t < E(3): st.update(eyes="wide", mouth="o", brows=(24, 24), handR=(130, -30))
        if S(4) <= t < E(4): st.update(eyes="wide", mouth="flat", brows=(24, 24), lean=-4)
        if S(5) <= t < E(5) + 0.3: st.update(handL=SHRUG_L, handR=SHRUG_R, eyes="happy", mouth="grin", lean=0)
        if S(6) <= t < E(6): st.update(eyes="n", mouth="flat", brows=(16, 16))
        if S(7) <= t < E(7): st.update(eyes="happy", mouth="grin", handR=CHEST_R, tilt=-8, brows=(18, 18))
        if S(8) <= t < E(8): st.update(eyes="n", mouth="smile", brows=(14, 14))
        if S(9) <= t < E(9) + 0.2: st.update(eyes="happy", mouth="grin", handR=(130, -60), tilt=-6)
        if S(10) <= t < E(10): st.update(eyes="n", mouth="smile")
        if S(11) <= t < STARE[0] + 0.5:                                   # PROUD of the nugget
            st.update(eyes="happy", mouth="grin", look=(0.0, -0.6), tilt=-10, handR=CHEST_R, handL=(-50, 170), brows=(22, 22), lean=-4)
        if STARE[0] + 0.5 <= t < S(12): st.update(eyes="n", mouth="smile", look=(-1.0, 0.0), sweat=True, brows=(16, 16))
        if S(12) <= t < S(13): st.update(eyes="closed", mouth="flat", handR=CHEST_R, brows=(26, 26), tilt=-6, look=(0.0, -0.3))
        if S(13) <= t: st.update(eyes="n", mouth="grin", brows=(-16, -16), handR=(60, -210), handL=(60, 150), look=(-1.0, 0.2), lean=0, tilt=0)
    else:
        st.update(eyes="happy", mouth="grin", brows=(14, 14), lean=0, tilt=-4, look=(-1.0, 0.3))
        if t < GIVE[1]: st.update(handL=(-200, -20), tilt=-8)
        if S(15) <= t < E(15) + 0.2: st.update(handR=(170, -50), handL=(60, 150), tilt=-8, eyes="happy", mouth="grin", look=(-1.0, 0.3))
        if S(16) <= t < E(16): st.update(handR=CHEST_R)
        if S(17) <= t < E(17): st.update(handL=(-200, -50), eyes="happy", mouth="grin")
        if S(18) <= t < S(19): st.update(eyes="wide", mouth="flat", brows=(26, 26), handL=(60, 150), handR=(-40, 150))
        if S(19) <= t < E(19): st.update(handL=SHRUG_L, handR=SHRUG_R, eyes="n", mouth="smile", brows=(14, 18))
        if S(20) <= t < E(20): st.update(eyes="n", mouth="flat", brows=(4, 4))
        if S(21) <= t < E(21): st.update(handL=(-200, 20), eyes="squint", mouth="o", brows=(-22, -22), tilt=6)
        if AWK[0] <= t < S(22): st.update(eyes="wide", mouth="flat", brows=(24, 24), sweat=True, handL=(60, 150), look=(-1.0, 0.3), tilt=0)
        if S(22) <= t < E(22): st.update(handL=(-170, -40), eyes="n", mouth="smile", brows=(18, 18), sweat=True, tilt=0)
        if TURN[0] <= t < S(23): st.update(eyes="wide", mouth="flat", brows=(28, 28), sweat=True, bob=3 * math.sin(t * 60), handL=(60, 150))
        if S(23) <= t < RUN[0]: st.update(eyes="happy", mouth="grin", look=(1.0, 0.0), handR=(170, -40), handL=(60, 150), sweat=True, brows=(20, 20))
        if RUN[0] <= t:
            sw_ = math.sin(t * 22)
            st.update(walk=t * 22, look=(1.0, 0.0), eyes="wide", mouth="o", brows=(28, 28), lean=12, handL=(-90 * sw_, 60), handR=(90 * sw_, 60), sweat=True)
    st["amp"] = amp("G", t)
    return st

FOLD_L, FOLD_R = (150, 60), (-150, 60)
def soph_state(t):
    st = dict(handL=(60, 150), handR=(-60, 150), look=(1.0, 0.0), brows=(10, 10), mouth="smile", tilt=0, rise=0.0, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if not night(t):
        if t < S(4):
            st.update(rphone=True, handR=(110, -70), look=(0.5, 0.1), eyes="happy", mouth="smile", tilt=10, brows=(20, 20), dreamy=True)
            if S(1) <= t < S(2): st.update(handR=(200, -40), look=(1.0, 0.0), eyes="n", mouth="smile", tilt=4, dreamy=False)
            if S(2) <= t < E(2) + 0.2: st.update(look=(0.0, -0.5), tilt=12)
            if S(3) <= t: st.update(handR=(200, -40), look=(1.0, 0.0), eyes="n", mouth="flat", brows=(4, 4), dreamy=False, tilt=0)
        if S(4) <= t < S(6):
            st.update(rphone=True, handR=(30, 150), eyes="wide", mouth="o", brows=(-30, -30), tilt=0)
            if E(4) <= t: st.update(eyes="squint", mouth="flat", brows=(-20, -20))
        if S(6) <= t < S(13):
            st.update(eyes="n", mouth="flat", brows=(22, 8), look=(0.3, -0.2), handL=(110, 140), handR=(-110, 140))
            if S(7) <= t: st.update(look=(1.0, 0.0), eyes="squint", brows=(-6, 6))
            if S(8) <= t: st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", brows=(-10, 10), mouth="flat")
            if S(9) <= t < E(9): st.update(eyes="n", mouth="o", brows=(20, 20))
            if S(10) <= t: st.update(eyes="squint", mouth="flat", brows=(-10, 10))
            if STARE[0] <= t: st.update(eyes="n", mouth="flat", brows=(0, 0))        # deadpan stare
        if S(13) <= t: st.update(eyes="wide", mouth="o", brows=(22, 22), look=(0.8, -0.6))
    else:
        st.update(look=(1.0, -0.3), eyes="happy", mouth="smile", brows=(18, 18), tilt=6, flower=True, handR=(110, -110))
        if t < GIVE[1]: st.update(dreamy=True, flower=False, handR=lerp2((-60, 150), (190, -40), ss(*GIVE, t)))
        if GIVE[1] <= t < E(14) + 0.3: st.update(dreamy=True, handR=(60, -130), eyes="closed", tilt=10)
        if S(15) <= t < E(15): st.update(eyes="wide", mouth="smile", brows=(24, 24))
        if S(16) <= t < E(16): st.update(eyes="happy", mouth="grin", tilt=10, dreamy=True)
        if S(17) <= t: st.update(eyes="n", mouth="flat", brows=(10, 10), tilt=0)
        if S(18) <= t: st.update(eyes="wide", mouth="o", brows=(-30, -30), handR=(110, -150), tilt=0)
        if WHAT_P[0] <= t: st.update(eyes="squint", mouth="flat", brows=(-30, -30))
        if S(19) <= t < E(19): st.update(eyes="squint", brows=(-24, -24))
        if S(20) <= t < E(20): st.update(eyes="n", mouth="o", brows=(-30, -30), handR=(140, -170))
        if S(21) <= t: st.update(eyes="wide", mouth="flat", brows=(-24, -24))
        if AWK[0] <= t: st.update(eyes="n", mouth="flat", brows=(0, 0), look=(0.0, 0.0), handR=(-60, 150), flower=True)
        if TURN[0] <= t:
            k = ss(TURN[0] + 0.1, S(23) - 0.1, t)
            st.update(look=(k, 0.0), eyes="squint", brows=(lerp(0, -30, k), lerp(0, -30, k)), aura=k)
        if S(23) <= t: st.update(aura=1.0)
        if GRABP[0] <= t:
            st.update(flower=False, handL=lerp2((60, 150), (-40, 160), ss(*GRABP, t)), eyes="squint", mouth="flat", brows=(-30, -30), look=(1.0, 0.0))
            if WIND[0] <= t: st.update(handL=lerp2((-40, 160), (-90, -190), ss(*WIND, t)), tilt=-8)
            if FLY[0] <= t: st.update(handL=lerp2((-90, -190), (230, -110), ss(FLY[0], FLY[0] + 0.15, t)), tilt=6, mouth="o")
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- props
def heart(cv, x, y, s, col, a=1.0):
    p = skia.Path(); p.moveTo(x, y + 0.9 * s); p.cubicTo(x - 1.6 * s, y - 0.2 * s, x - 0.8 * s, y - 1.3 * s, x, y - 0.4 * s)
    p.cubicTo(x + 0.8 * s, y - 1.3 * s, x + 1.6 * s, y - 0.2 * s, x, y + 0.9 * s)
    cv.drawPath(p, P(C(col, a))); cv.drawPath(p, P(C("141414", a), stroke=max(2, s * 0.12)))

def phone_r(cv, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, -58, 34, 58), 10, 10), P(C("1c1c24"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, -58, 34, 58), 10, 10), P(INK, stroke=4))
    cv.drawRect(skia.Rect(-27, -48, 27, 48), P(C("ffd1e0")))
    heart(cv, 0, -4, 12, "e8262a")
    cv.restore()

def flower(cv, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    # roots + soil clump (it was "borrowed")
    cv.drawOval(skia.Rect(-20, 4, 20, 30), P(C("6b4423"))); cv.drawOval(skia.Rect(-20, 4, 20, 30), P(INK, stroke=3))
    for dx in (-12, 0, 10): cv.drawLine(dx, 26, dx * 1.6, 44, P(C("8a5a2b"), stroke=3))
    st = skia.Path(); st.moveTo(0, 6); st.quadTo(6, -60, 18, -118); cv.drawPath(st, P(INK, stroke=10)); cv.drawPath(st, P(C("3fa34d"), stroke=5))
    lf = skia.Path(); lf.moveTo(4, -40); lf.quadTo(40, -66, 46, -40); lf.quadTo(26, -32, 4, -40); cv.drawPath(lf, P(C("5cc26a"))); cv.drawPath(lf, P(INK, stroke=3))
    for k in range(7):
        a = math.radians(k * 360 / 7)
        cv.save(); cv.translate(18 + 22 * math.cos(a), -126 + 22 * math.sin(a)); cv.rotate(math.degrees(a))
        cv.drawOval(skia.Rect(-16, -9, 16, 9), P(C("ffffff"))); cv.drawOval(skia.Rect(-16, -9, 16, 9), P(INK, stroke=3)); cv.restore()
    cv.drawCircle(18, -126, 13, P(C("ffd23f"))); cv.drawCircle(18, -126, 13, P(INK, stroke=3))
    cv.restore()

def pillow(cv, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    p = skia.Path(); p.moveTo(-60, -50); p.quadTo(0, -36, 60, -50); p.quadTo(48, 0, 60, 50); p.quadTo(0, 36, -60, 50); p.quadTo(-48, 0, -60, -50)
    cv.drawPath(p, P(C("ff8fb1"))); cv.drawPath(p, P(INK, stroke=6))
    heart(cv, 0, 2, 16, "ffffff")
    cv.restore()

def pillow_pos(t, gs):
    if t < GRABP[1]: return (178, 1262, -12)
    a, b = hands_world(SX, gs, True)
    if t < FLY[0]: return (a[0], a[1] - 10, -20)
    q = ss(*FLY, t); x0, y0 = hands_world(SX, soph_state(FLY[0]), True)[0]
    return (lerp(x0, 1250, q), lerp(y0, 860, q) - 160 * math.sin(math.pi * q), 720 * q)

def tumbleweed(cv, t):
    if not (AWK[0] <= t < S(22) + 0.3): return
    q = (t - AWK[0]) / (S(22) + 0.3 - AWK[0]); x = lerp(1150, -150, q); y = FLOOR + 40 - 40 * abs(math.sin(q * 9))
    cv.save(); cv.translate(x, y); cv.rotate(-q * 900)
    for k in range(9):
        a = k * 0.7; cv.drawOval(skia.Rect(-60, -30 + 6 * math.sin(a), 60, 30 + 6 * math.sin(a)), P(C("a0783c"), stroke=4)); cv.rotate(20)
    cv.restore()

# ---------------------------------------------------------------- set
def draw_room(cv, t):
    nt = night(t)
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), P(C("2f3566" if nt else "ffe2cc")))
    for y in range(420, FLOOR, 90):
        for x in range((y // 90 % 2) * 45, W, 90): cv.drawCircle(x, y, 7, P(C("3a4178" if nt else "ffd0b0")))
    cv.drawRect(skia.Rect(0, 1380, W, 1400), P(C("d9d9e8" if nt else "ffffff"))); cv.drawRect(skia.Rect(0, 1380, W, 1400), P(INK, stroke=3))
    # window
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(190, 470, 470, 760), 16, 16), P(C("ffffff")))
    if nt:
        cv.drawRect(skia.Rect(206, 486, 454, 744), P(0, shader=lin(0, 486, 0, 744, [C("10163a"), C("2a3470")])))
        cv.drawCircle(390, 550, 34, P(C("fff6c8"))); cv.drawCircle(406, 540, 30, P(C("10163a")))
        for (sx_, sy_) in ((240, 520), (300, 600), (420, 680), (260, 700), (350, 510)): cv.drawCircle(sx_, sy_, 4 + 2 * math.sin(t * 5 + sx_), P(C("ffffff")))
    else:
        cv.drawRect(skia.Rect(206, 486, 454, 744), P(0, shader=lin(0, 486, 0, 744, [C("7cc8ff"), C("d9f2ff")])))
        cv.drawCircle(400, 540, 30, P(C("ffe066"))); cv.drawCircle(260, 660, 26, P(C("ffffff"))); cv.drawCircle(292, 650, 30, P(C("ffffff")))
    cv.drawLine(330, 486, 330, 744, P(C("ffffff"), stroke=10)); cv.drawLine(206, 615, 454, 615, P(C("ffffff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(190, 470, 470, 760), 16, 16), P(INK, stroke=6))
    # framed couple photo
    cv.drawRect(skia.Rect(560, 560, 720, 720), P(C("b9773f"))); cv.drawRect(skia.Rect(576, 576, 704, 704), P(C("fff3f8")))
    heart(cv, 640, 640, 26, "ff6b9d"); cv.drawRect(skia.Rect(560, 560, 720, 720), P(INK, stroke=5))
    if nt:
        cv.drawCircle(640, 900, 380, P(C("ffcf70", 0.12), blur=60))
    # kitchen doorway (right)
    dx0, dx1, dy0 = 860, 1070, 600
    cv.drawRect(skia.Rect(dx0 - 16, dy0 - 16, dx1 + 16, FLOOR), P(C("ffffff"))); cv.drawRect(skia.Rect(dx0 - 16, dy0 - 16, dx1 + 16, FLOOR), P(INK, stroke=5))
    cv.drawRect(skia.Rect(dx0, dy0, dx1, FLOOR), P(C("fff1c2" if nt else "e6f4ff")))
    for y in range(700, 1100, 50):
        for x in range(dx0, dx1, 50): cv.drawRect(skia.Rect(x + 2, y + 2, x + 48, y + 48), P(C("f5e2a8" if nt else "d2e9fb")))
    cv.drawRect(skia.Rect(dx0, 1100, dx1, 1140), P(C("8a5a2b"))); cv.drawRect(skia.Rect(dx0, 1140, dx1, FLOOR), P(C("c98b50")))
    cv.drawRect(skia.Rect(dx0, 1100, dx1, FLOOR), P(INK, stroke=4))
    cv.drawRect(skia.Rect(dx0 + 110, 760, dx1, 1100), P(C("f4f4f4"))); cv.drawRect(skia.Rect(dx0 + 110, 760, dx1, 1100), P(INK, stroke=4))
    cv.drawLine(dx0 + 125, 900, dx0 + 125, 960, P(INK, stroke=6))
    text(cv, "KITCHEN", (dx0 + dx1) / 2, dy0 - 40, 34, C("ffffff" if nt else "141414"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(0, FLOOR, W, H), P(C("7d5a3c" if nt else "c79a6b")))
    for i in range(6): cv.drawLine(0, FLOOR + 40 + i * 56, W, FLOOR + 40 + i * 56, P(C("6a4c33" if nt else "b48a5e"), stroke=4))
    cv.drawOval(skia.Rect(60, 1680, 800, 1880), P(C("8fd3c7"))); cv.drawOval(skia.Rect(60, 1680, 800, 1880), P(INK, stroke=6))

COUCH, COUCH_D, COUCH_F = "2bb3a3", "1f978a", "3fc8b8"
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
def card_in(cv, t, t0, t1, x, y, rot, s):
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s * k, s * k); cv.saveLayerAlpha(None, int(255 * a))

def insta(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 800, 1110, 4, 0.72)
    r = skia.RRect.MakeRectXY(skia.Rect(-250, -330, 250, 330), 40, 40)
    cv.drawRRect(r, P(C("000000", 0.35), blur=12)); cv.drawRRect(r, P(C("1c1c24"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-232, -312, 232, 312), 30, 30), P(C("ffffff")))
    cv.drawCircle(-190, -270, 24, P(C("ff6b9d"))); text(cv, "jessica.xo", -60, -260, 30, C("141414"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(-232, -230, 232, 130), P(0, shader=lin(0, -230, 0, 130, [C("3a1a40"), C("a0305a")])))
    for (cx, cy) in ((-120, -40), (120, -40)):                       # candles
        cv.drawRect(skia.Rect(cx - 10, cy, cx + 10, cy + 80), P(C("fff3d6"))); cv.drawOval(skia.Rect(cx - 8, cy - 30 - 4 * math.sin(t * 12), cx + 8, cy), P(C("ffcf40")))
        cv.drawCircle(cx, cy - 14, 40, P(C("ffcf40", 0.25), blur=14))
    for j, (bx, by) in enumerate(((-30, -150), (0, -170), (30, -150), (-15, -130), (15, -128))): cv.drawCircle(bx, by, 26, P(C("e8262a"))); cv.drawCircle(bx, by, 26, P(INK, stroke=3))
    for gx_ in (-8, 8): cv.drawLine(gx_, -110, gx_ * 3, -20, P(C("2e8b3a"), stroke=6))
    cv.drawRect(skia.Rect(-232, 50, 232, 130), P(C("ffffff", 0.15)))
    for ph in (-50, 50): cv.drawOval(skia.Rect(ph - 40, 60, ph + 40, 100), P(C("ffffff")))
    lk = int(12000 + min(1, (t - t0) / 3) * 847)
    heart(cv, -196, 172, 18, "e8262a"); text(cv, f"{lk:,} likes", -100, 184, 30, C("141414"), tf=TF_BLACK)
    text(cv, "he surprised me AGAIN!!", -10, 232, 28, C("141414"), tf=TF_B)
    text(cv, "best boyfriend ever <3", -30, 274, 28, C("888888"), tf=TF_B)
    cv.restore(); cv.restore()

def letter(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 790, 1120, -5, 0.75)
    r = skia.Rect(-230, -280, 230, 280)
    cv.drawRect(r, P(C("000000", 0.3), blur=12)); cv.drawRect(r, P(C("fff6e0"))); cv.drawRect(r, P(INK, stroke=6))
    text(cv, "My dearest Jessica,", -10, -200, 36, C("b0204a"), tf=TF_BLACK)
    for j in range(7):
        y = -140 + j * 52; p = skia.Path(); p.moveTo(-180, y)
        for xx in range(-180, 181, 20): p.lineTo(xx, y + 6 * math.sin(xx * 0.08 + j))
        cv.drawPath(p, P(C("7a5a7a"), stroke=4))
    text(cv, "...page 1 of 14", 60, 250, 28, C("888888"), tf=TF_B)
    heart(cv, 180, -250, 26, "e8262a")
    cv.restore(); cv.restore()

def receipt(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 830, 1130, 6, 0.8)
    p = skia.Path(); p.moveTo(-170, -260)
    for x in range(-170, 171, 34): p.lineTo(x + 17, -244); p.lineTo(x + 34, -260)
    p.lineTo(170, 260)
    for x in range(170, -171, -34): p.lineTo(x - 17, 244); p.lineTo(x - 34, 260)
    p.close()
    cv.drawPath(p, P(C("000000", 0.3), blur=10)); cv.drawPath(p, P(C("ffffff"))); cv.drawPath(p, P(INK, stroke=5))
    text(cv, "ROMANCE RECEIPT", 0, -190, 32, C("141414"), tf=TF_BLACK)
    rows = (("Flowers", "$85"), ("Fancy dinner", "$160"), ("Love letter", "3 hrs"), ("Candles", "$24"))
    for j, (a_, b_) in enumerate(rows):
        if t > t0 + 0.2 + j * 0.25:
            text(cv, a_, -60, -110 + j * 56, 28, C("333333"), tf=TF_B); text(cv, b_, 110, -110 + j * 56, 28, C("333333"), tf=TF_B)
    cv.drawLine(-140, 120, 140, 120, P(INK, stroke=3))
    if t > t0 + 1.3: text(cv, "TOTAL: TOO MUCH", 0, 180, 34, C("e8262a"), tf=TF_BLACK)
    cv.restore(); cv.restore()

def nugget_shrine(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 270, 1150, -4, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-210, -230, 210, 230), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.35), blur=12)); cv.drawRRect(r, P(C("2a1a4a"))); cv.drawRRect(r, P(INK, stroke=6))
    for k in range(12):
        a = math.radians(k * 30 + t * 40); cv.drawLine(0, -30, 200 * math.cos(a), -30 + 200 * math.sin(a), P(C("ffd23f", 0.25), stroke=14))
    cv.drawOval(skia.Rect(-60, -140, 60, -116), P(C("ffd23f"), stroke=6))                         # halo
    ng = skia.Path(); ng.moveTo(-70, -60); ng.quadTo(-40, -110, 20, -90); ng.quadTo(80, -80, 70, -20); ng.quadTo(60, 30, 0, 26); ng.quadTo(-80, 30, -70, -60)
    cv.drawPath(ng, P(C("e0a040"))); cv.drawPath(ng, P(INK, stroke=6))
    for (a, b) in ((-30, -50), (20, -40), (-10, -10), (40, -60)): cv.drawCircle(a, b, 6, P(C("b87a28")))
    cv.drawRect(skia.Rect(-110, 60, 110, 110), P(C("ffd23f"))); cv.drawRect(skia.Rect(-110, 60, 110, 110), P(INK, stroke=5))
    text(cv, "THE LAST NUGGET", 0, 160, 34, C("ffffff"), tf=TF_BLACK)
    text(cv, "given with love", 0, 200, 26, C("ffd23f"), tf=TF_B)
    cv.restore(); cv.restore()

def invoice(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 300, 1130, -5, 0.8)
    r = skia.Rect(-220, -220, 220, 220)
    cv.drawRect(r, P(C("000000", 0.3), blur=12)); cv.drawRect(r, P(C("ffffff"))); cv.drawRect(r, P(INK, stroke=6))
    cv.drawRect(skia.Rect(-220, -220, 220, -140), P(C("3a7bd5"))); text(cv, "INVOICE", 0, -164, 44, C("ffffff"), tf=TF_BLACK)
    text(cv, "1x Single flower ........ SENT", 0, -90, 24, C("333333"), tf=TF_B)
    text(cv, "1x Clean kitchen ........ DONE", 0, -40, 24, C("333333"), tf=TF_B)
    cv.drawLine(-180, 0, 180, 0, P(INK, stroke=3))
    text(cv, "YOU OWE:", 0, 60, 30, C("141414"), tf=TF_BLACK)
    text(cv, "1 ROMANTIC DINNER", 0, 110, 36, C("e8262a"), tf=TF_BLACK)
    text(cv, "due: TONIGHT", 0, 170, 28, C("888888"), tf=TF_B)
    cv.restore(); cv.restore()

def night_card(cv, t):
    if not (NIGHT[0] <= t < NIGHT[1]): return
    q = (t - NIGHT[0]) / (NIGHT[1] - NIGHT[0])
    x0 = lerp(-W, 0, ss(0, 0.3, q)) + lerp(0, W, ss(0.7, 1.0, q))
    cv.save(); cv.translate(x0, 0)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=lin(0, 0, 0, H, [C("10163a"), C("3a2a6a")])))
    for j in range(40): cv.drawCircle((j * 197) % W, (j * 331) % H, 3 + (j % 3), P(C("ffffff", 0.5 + 0.5 * math.sin(t * 6 + j))))
    text(cv, "THAT NIGHT…", W / 2, 920, 110, C("ffffff"), tf=TF_BLACK)
    text(cv, "romance mode: ACTIVATED", W / 2, 1020, 48, C("ff8fb1"), tf=TF_BLACK)
    heart(cv, W / 2, 760, 50, "ff6b9d")
    cv.restore()

# ---------------------------------------------------------------- HUD
def keyed(K, t):
    v = K[0][1]
    for (c, d) in K[1:]:
        if t >= c - 0.35: v = lerp(v, d, ss(c - 0.35, c, t))
    return v
def jess(t): return keyed([(0, 0.6), (S(0) + 2.0, 0.92), (S(2), 1.0), (S(20), 1.0)], t)
def dan(t): return keyed([(0, 0.4), (S(3), 0.2), (S(5), 0.08), (S(7), 0.3), (S(11), 0.5), (STARE[0] + 0.6, 0.03), (S(13), 0.2), (GIVE[0], 0.65),
                          (S(15), 0.8), (S(17), 0.1), (S(19), 0.05), (S(21), 0.0)], t)
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK) or NIGHT[0] <= t < NIGHT[1]: return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    for (cx, label, lv) in ((345, "JESSICA'S BF: ROMANCE", jess(t)), (735, "DANIEL: ROMANCE", dan(t))):
        text(cv, label, cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        c2 = "ff6b9d" if lv > 0.6 else ("f39c12" if lv > 0.25 else "e8262a")
        if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, dan_x(t) + 20, 1000 - 200 * dan_rise(t))
def H_CU(t, z=1.85): return (z, SX - 10, 1000)
TWO = (1.12, 540, 1040)
def camera(t):
    if t < S(1): return H_CU(t, lerp(1.6, 1.9, ss(0, S(1), t)))
    if STARE[0] <= t < S(12): return H_CU(t, lerp(1.9, 2.5, ss(*STARE, t)))
    if STAND[0] <= t < E(13) + 0.1: return (1.2, 520, 980)
    if night(t) and t < S(15): return (1.25, 520, 980)
    if WHAT_P[0] <= t < S(19): return H_CU(t, lerp(2.0, 2.5, ss(*WHAT_P, t)))
    if AWK[0] <= t < S(22): return TWO
    if TURN[0] <= t < S(23): return H_CU(t, lerp(1.9, 2.6, ss(*TURN, t)))
    if RUN[0] <= t: return (1.05, 560, 980)
    shots = [(1, G_CU), (2, lambda t: H_CU(t, 2.0)), (3, G_CU), (4, lambda t: H_CU(t, 2.1)), (5, G_CU), (6, H_CU), (7, G_CU), (8, H_CU),
             (9, lambda t: G_CU(t, 2.1)), (10, H_CU), (11, lambda t: G_CU(t, 2.0)), (12, G_CU), (15, G_CU), (16, lambda t: H_CU(t, 2.0)),
             (17, G_CU), (18, lambda t: H_CU(t, 2.2)), (19, G_CU), (20, lambda t: H_CU(t, 2.1)), (21, lambda t: G_CU(t, 2.0)), (22, G_CU), (23, G_CU)]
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
    for a, amt in ((S(4), 8), (STAND[0], 6), (S(18), 14), (S(20), 8), (FLY[1], 14)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"JESSICA'S": "y", "FLOWERS": "y", "ROMANTIC": "b"}, 1: {"NICE.": "y"}, 2: {"LOVE": "b", "LETTER!": "b"}, 3: {"JOB?": "y"}, 4: {"DANIEL!": "b"},
      5: {"EXPENSIVE.": "y"}, 6: {"ROMANTIC.": "y"}, 7: {"EXTREMELY": "y", "ROMANTIC.": "y"}, 8: {"SURPRISED": "y"}, 9: {"YESTERDAY.": "y"},
      10: {"DO?": "y"}, 11: {"CHICKEN": "y", "NUGGET.": "y"}, 12: {"BIG": "y", "SACRIFICE.": "b"}, 13: {"ROMANCE.": "b"}, 14: {"SWEET.": "y"},
      15: {"KITCHEN.": "y"}, 16: {"REALLY?": "y"}, 17: {"OWE": "b", "DINNER.": "y"}, 18: {"WHAT?!": "b"}, 19: {"PARTNERSHIP.": "y"},
      20: {"DINNER!": "b"}, 21: {"DATE": "b", "BOYFRIEND!": "y"}, 22: {"FLOWER": "y", "BORROWED": "b", "NEIGHBOUR.": "y"}, 23: {"KITCHEN.": "y"}}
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
    draw_room(cv, t)
    draw_couch(cv)
    us = guy_state(t); gs = soph_state(t); dx = dan_x(t)
    if gs.get("aura", 0) > 0: cv.drawCircle(SX, 960, 260, P(C("e8262a", 0.35 * gs["aura"]), blur=50))
    MV.draw_person(cv, t, gs, SX, "girl")
    if us["rise"] < 0.5: MV.draw_person(cv, t, us, dx, "guy"); couch_front(cv)
    else: couch_front(cv)
    pp = pillow_pos(t, gs)
    if t < FLY[0]: pillow(cv, *pp[:2], pp[2])
    if us["rise"] >= 0.5: MV.draw_person(cv, t, us, dx, "guy")
    a, b = hands_world(SX, gs, True)
    if GRABP[0] <= t < FLY[0]: cv.drawCircle(a[0], a[1], 16, P(WHITE)); cv.drawCircle(a[0], a[1], 16, P(INK, stroke=5))
    if gs.get("rphone"):
        phone_r(cv, b[0] + 6, b[1] - 30, rot=8, s=0.9); cv.drawCircle(b[0], b[1], 16, P(WHITE)); cv.drawCircle(b[0], b[1], 16, P(INK, stroke=5))
    ga, gb = hands_world(dx, us, False)
    if night(t) and not gs.get("flower") and t < GIVE[1] - 0.05:
        flower(cv, ga[0] - 6, ga[1] + 10, rot=-14, s=0.9)
        cv.drawCircle(ga[0], ga[1], 16, P(WHITE)); cv.drawCircle(ga[0], ga[1], 16, P(INK, stroke=5))
    if gs.get("flower"):
        flower(cv, b[0] - 4, b[1] + 12, rot=-8, s=0.9); cv.drawCircle(b[0], b[1], 16, P(WHITE)); cv.drawCircle(b[0], b[1], 16, P(INK, stroke=5))
    elif night(t) and GRABP[0] <= t: flower(cv, 420, 1330, rot=80, s=0.8)
    if gs.get("dreamy"):
        for j in range(5):
            q = ((t * 0.6 + j / 5) % 1)
            heart(cv, SX - 120 + j * 60 + 16 * math.sin(t * 3 + j), 860 - 220 * q, 18 + 6 * (j % 2), "ff6b9d", a=1 - q)
    if S(11) <= t < STARE[0] + 0.5:
        for j in range(4):
            a_ = t * 2 + j * 1.57; cv.drawCircle(dx + 150 * math.cos(a_), 880 + 90 * math.sin(a_), 6 + 3 * math.sin(t * 9 + j), P(C("ffd23f")))
    tumbleweed(cv, t)
    if t >= FLY[0]: pillow(cv, *pp[:2], pp[2])
    if RUN[0] <= t < RUN[1] + 0.4:
        for j in range(5): cv.drawLine(dx - 140 - j * 30, 900 + j * 70, dx - 320 - j * 30, 900 + j * 70, P(C("141414", 0.5), stroke=6))
        cv.drawCircle(dx - 120, FLOOR - 20, 50 * ss(RUN[0], RUN[1], t), P(C("cccccc", 0.6)))
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("201a30", 0.25)], [0.6, 1])))
    if STARE[0] <= t < S(12) or TURN[0] <= t < S(23) or WHAT_P[0] <= t < S(19):
        cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 900, 800, [C("000000", 0), C("000000", 0.55)], [0.35, 1])))
    draw_top(cv, t)
    hud(cv, t)
    insta(cv, t, S(0) + 0.6, E(1) + 0.2)
    letter(cv, t, S(2) + 0.1, S(3) + 0.3)
    if S(3) + 0.5 <= t < E(3) + 0.3: stamp(cv, t, S(3) + 0.5, "VALID QUESTION", 760, 1200, col="3a7bd5", size=54, rot=8)
    receipt(cv, t, S(5) + 0.2, E(5) + 0.5)
    if S(7) + 0.4 <= t < E(7) + 0.3: stamp(cv, t, S(7) + 0.4, "SOURCE: TRUST ME", 760, 1200, col="f39c12", size=50, rot=-8)
    nugget_shrine(cv, t, S(11) + 0.3, S(12))
    if STARE[0] + 0.1 <= t < S(12): tag(cv, t, STARE[0] + 0.1, S(12), "*SILENT STARE*", 486, col="141414", fg="ffffff", size=50)
    if S(12) + 0.4 <= t < E(12) + 0.4: stamp(cv, t, S(12) + 0.4, "HERO OF THE YEAR", 540, 1200, col="8a3aff", size=54, rot=-6)
    tag(cv, t, S(13) + 0.3, E(13), "DANIEL: ROMANCE MODE", 486, col="ff6b9d", fg="ffffff", size=48)
    tag(cv, t, GIVE[0], E(14) + 0.3, "ONE (1) FLOWER", 486, col="ffffff", fg="141414", size=50)
    if S(15) + 0.3 <= t < E(15) + 0.3: stamp(cv, t, S(15) + 0.3, "KITCHEN: CLEAN", 780, 1200, col="23a455", size=52, rot=8)
    invoice(cv, t, S(17) + 0.4, WHAT_P[1])
    if S(19) + 0.4 <= t < E(19) + 0.3: stamp(cv, t, S(19) + 0.4, "50 / 50 ROMANCE", 760, 1200, col="3a7bd5", size=54, rot=-8)
    if AWK[0] <= t < S(22): tag(cv, t, AWK[0], S(22), "*AWKWARD SILENCE*", 486, col="141414", fg="ffffff", size=50)
    if S(22) + 1.6 <= t < E(22) + 0.4: stamp(cv, t, S(22) + 1.6, "BORROWED*", 760, 1200, col="e8262a", size=60, rot=8)
    if S(22) + 2.0 <= t < E(22) + 0.4: text(cv, "*without asking", 760, 1290, 34, C("ffffff"), tf=TF_BLACK)
    if TURN[0] <= t < S(23): tag(cv, t, TURN[0], S(23), "*SLOWLY TURNS*", 486, col="e8262a", fg="ffffff", size=50)
    if FLY[1] <= t < BLACK: text(cv, "BONK!", 930, 860, 100, C("e8262a"), tf=TF_BLACK)
    tag(cv, t, RUN[0] + 0.1, BLACK, "DANIEL'S ROMANCE: 0%", 486, col="141414", fg="ffd23f", size=48)
    night_card(cv, t)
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

TOP = ["When her friend's BF is \"more romantic\"…", "\"I'M EXTREMELY ROMANTIC\""]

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
