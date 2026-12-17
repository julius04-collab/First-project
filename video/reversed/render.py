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
GX, HX = 380.0, 720.0
ISL_Y = 1110
ENTER = (0.0, 1.5)
BAGD = (1.55, 1.85)
STOP = (E(2) + 0.05, S(3))
CREATE = (S(5) + 0.3, E(10) + 0.3)
RELIEF = (S(15), E(15) + 0.3)
SLOPE = (S(19) + 0.3, E(19) + 0.4)
REVEAL = (S(23) + 1.35, S(24) - 0.05)
BLACK = TOTAL - 0.35
ANGRY = (17, 19)
BAG_SPOT = (870, ISL_Y - 2)

def soph_x(t): return lerp(1350, HX, ss(*ENTER, t))
def moving(t): return abs(soph_x(t + 0.03) - soph_x(t - 0.03)) > 2

def hands_world(x, st, girl):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])

REST_L, REST_R = (60, 185), (-60, 185)
BOWL_H, MOUTH_H = (-70, 185), (-95, -85)
UP_L, UP_R = (-130, -150), (130, -150)
SHRUG_L, SHRUG_R = (-120, -30), (120, -30)
FOLD_GL, FOLD_GR = (160, 60), (-160, 60)
def eating(t):
    return t < STOP[0] or (S(24) + 0.6 <= t < S(25))
def spoon_hand(t):
    ph = (t % 1.6) / 1.6
    k = math.sin(math.pi * min(1, ph / 0.7)) if ph < 0.7 else 0
    return lerp2(BOWL_H, MOUTH_H, ss(0, 1, k))
def guy_state(t):
    st = dict(handL=REST_L, handR=spoon_hand(t), look=(0.2, 0.9), brows=(10, 10), mouth="flat", grass="mouth", tilt=0, rise=1.0, eyes="n", spoon=True)
    st["blink"] = (t % 3.7) < 0.1
    if eating(t):
        st["mouth"] = "o" if (t * 5) % 1 < 0.5 else "flat"
        if t > 0.8: st["look"] = (1.0, 0.0)
        if S(1) <= t < E(1): st.update(eyes="happy")
    if STOP[0] <= t < S(5):
        k = ss(*STOP, t)
        st.update(handR=(-80, 40), look=(1.0, 0.0), eyes="wide" if k > 0.5 else "n", brows=(lerp(10, 26, k),) * 2, mouth="flat")       # stops chewing
        if S(3) <= t: st.update(eyes="squint", brows=(-20, -20), mouth="flat")
        if S(4) <= t: st.update(eyes="squint", brows=(-26, -26))
    if S(5) <= t < S(13):
        st.update(spoon=False, handL=REST_L, handR=(-60, 185), look=(1.0, 0.0), eyes="squint", mouth="flat", brows=(-18, -18))
        for i in (5, 7, 9):
            if S(i) <= t < E(i) + 0.15: st.update(handR=(150, -60), eyes="n", mouth="o", brows=(-22, -6))
        if S(10) <= t < E(10): st.update(eyes="wide", brows=(20, 20))
        if S(11) <= t < E(11) + 0.2: st.update(eyes="happy", mouth="smile", brows=(16, 16), tilt=8, handL=(70, 20), handR=(-70, 20))    # innocent
        if S(12) <= t: st.update(eyes="wide", mouth="flat", brows=(22, 22), sweat=True)
    if S(13) <= t < S(20):
        st.update(spoon=False, handL=REST_L, handR=(-60, 185), look=(1.0, 0.0), eyes="squint", mouth="flat", brows=(-14, -14))
        if S(15) <= t < S(16): st.update(eyes="happy", mouth="smile", brows=(16, 16), handR=(-20, -170), tilt=-6)                      # wipes brow
        if S(16) <= t < S(17): st.update(eyes="n", mouth="smile", brows=(12, 12))
        if S(16) + 1.0 <= t < S(17): st.update(eyes="wide", mouth="flat", brows=(24, 24))
        if S(17) <= t < E(17) + 0.3: st.update(eyes="wide", mouth="o", brows=(30, 30), handL=UP_L, handR=UP_R)
        if S(18) <= t < S(19): st.update(eyes="wide", mouth="flat", brows=(24, 24))
        if S(19) <= t: st.update(handL=UP_L, handR=(150, -60), eyes="wide", mouth="o", brows=(28, 28), sweat=True)
    if S(20) <= t < REVEAL[0]:
        st.update(spoon=False, handL=FOLD_GL, handR=FOLD_GR, look=(1.0, 0.0), eyes="squint", mouth="smirk", brows=(-16, -16))
        if S(22) <= t < E(22) + 0.3: st.update(handL=REST_L, handR=(160, 40), eyes="squint", mouth="smirk")                           # hand out for her phone
        if S(23) <= t: st.update(handL=REST_L, handR=(160, 40), eyes="n", mouth="smirk", brows=(4, 10))
        if S(23) + 1.0 <= t: st.update(eyes="wide", mouth="flat", brows=(24, 24))
    if REVEAL[0] <= t:
        st.update(spoon=False, handL=REST_L, handR=(-60, 185), look=(1.0, 0.0), eyes="wide", mouth="flat", brows=(26, 26), sweat=True)
        if S(24) <= t: st.update(eyes="happy", mouth="smile", brows=(18, 18), tilt=-8, handR=(-20, -170))                             # sheepish
        if eating(t): st.update(spoon=True, handR=spoon_hand(t), look=(0.2, 0.9), eyes="n", mouth="o" if (t * 5) % 1 < 0.5 else "flat", tilt=0)
        if S(25) <= t: st.update(spoon=True, handR=(-80, 40), look=(0.2, 0.9), eyes="n", mouth="flat", tilt=0, brows=(18, 18))
    st["amp"] = amp("G", t)
    return st

FOLD_L, FOLD_R = (150, 60), (-150, 60)
CLASP_L, CLASP_R = (70, 20), (-70, 20)
SREST_L, SREST_R = (60, 185), (-60, 185)
def soph_state(t):
    st = dict(handL=SREST_L, handR=SREST_R, look=(-1.0, 0.0), brows=(14, 14), mouth="smile", tilt=4, rise=1.0, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if moving(t): st["walk"] = t * 9
    if t < BAGD[1]: st.update(handR=lerp2((10, 200), (40, 185), ss(*BAGD, t)), handL=(-10, 200), eyes="happy", mouth="grin")
    if S(0) <= t < STOP[0]:
        st.update(eyes="happy", mouth="grin", brows=(18, 18))
        if S(2) <= t: st.update(eyes="n", mouth="smile", brows=(12, 12))
    if STOP[0] <= t < S(5):
        st.update(eyes="n", mouth="smile", brows=(14, 14))
        if S(3) <= t < E(3) + 0.2: st.update(brows=(4, 20), mouth="flat")
        if S(4) <= t: st.update(eyes="happy", mouth="grin", tilt=8)                                                    # very helpful
    if S(5) <= t < S(13):
        st.update(eyes="n", mouth="flat", brows=(10, 10), tilt=0)
        if S(6) <= t < E(6): st.update(handL=SHRUG_L, handR=SHRUG_R, brows=(4, 18))
        if S(8) <= t < E(8): st.update(brows=(-14, -14), mouth="o")
        if S(10) <= t < E(10): st.update(handL=UP_L, handR=UP_R, brows=(-24, 10), mouth="o", tilt=-6)
        if S(11) <= t: st.update(eyes="squint", brows=(-20, -20), mouth="flat")
        if S(12) <= t: st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", mouth="smirk", brows=(-26, -6), tilt=-8)
    if S(13) <= t < S(20):
        st.update(eyes="n", mouth="smile", brows=(12, 12), tilt=0)
        if S(16) <= t < E(16): st.update(eyes="happy", mouth="grin", tilt=6)
        if S(17) <= t < S(18): st.update(eyes="n", mouth="flat", brows=(4, 18))
        if S(18) <= t: st.update(eyes="squint", mouth="flat", brows=(-10, -10), handL=FOLD_L, handR=FOLD_R)
    if S(20) <= t:
        st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", mouth="flat", brows=(-12, 6), tilt=-4)
        if S(23) <= t: st.update(handL=SREST_L, handR=SREST_R, eyes="happy", mouth="smirk", brows=(16, 16), tilt=8)
        if S(24) <= t: st.update(handL=FOLD_L, handR=FOLD_R, eyes="happy", mouth="smirk")
        if E(24) <= t: st.update(look=(0.0, 0.0), eyes="squint", mouth="smirk", brows=(-10, 16), tilt=-6)              # to camera
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- props
def bowl(cv, x, y):
    cv.drawPath(poly([(x - 70, y - 50), (x + 70, y - 50), (x + 50, y), (x - 50, y)]), P(C("e8f0ff"))); cv.drawPath(poly([(x - 70, y - 50), (x + 70, y - 50), (x + 50, y), (x - 50, y)]), P(INK, stroke=5))
    for j in range(7): cv.drawCircle(x - 48 + j * 16, y - 54, 9, P(C("e0a050")))
def spoon(cv, hx, hy, t, drip=False):
    cv.drawLine(hx, hy, hx + 34, hy - 40, P(C("c0c0c8"), stroke=8)); cv.drawLine(hx, hy, hx + 34, hy - 40, P(INK, stroke=2))
    cv.drawOval(skia.Rect(hx + 26, hy - 60, hx + 52, hy - 36), P(C("c0c0c8"))); cv.drawOval(skia.Rect(hx + 26, hy - 60, hx + 52, hy - 36), P(INK, stroke=3))
    if drip:
        dy = (t * 160) % 120
        cv.drawCircle(hx + 39, hy - 34 + dy, 6, P(C("ffffff"))); cv.drawCircle(hx + 39, hy - 34 + dy, 6, P(INK, stroke=2))
def purse(cv, x, y, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    hp = skia.Path(); hp.moveTo(-40, -70); hp.quadTo(0, -130, 40, -70); cv.drawPath(hp, P(INK, stroke=8))
    pth = poly([(-70, -70), (70, -70), (80, 0), (-80, 0)]); cv.drawPath(pth, P(C("ff6b9d"))); cv.drawPath(pth, P(INK, stroke=6))
    cv.drawCircle(0, -44, 10, P(C("ffd23f"))); cv.drawCircle(0, -44, 10, P(INK, stroke=3))
    cv.restore()
def purse_pos(t, st):
    if t < BAGD[0]:
        a, b = hands_world(soph_x(t), st, True); return (b[0], b[1] + 75, 0)
    q = ss(*BAGD, t); a, b = hands_world(soph_x(BAGD[0]), soph_state(BAGD[0] - 0.01), True)
    return (lerp(b[0], BAG_SPOT[0], q), lerp(b[1] + 75, BAG_SPOT[1], q), 0)

def ryan_buff(cv, x, y, s, h=1.0, m=1.0, beard=False):
    cv.save(); cv.translate(x, y); cv.scale(s, s * h)
    col = C("5a4a8a")
    w = 70 + 70 * m
    cv.drawPath(poly([(-w, -120), (w, -120), (w * 0.6, 120), (-w * 0.6, 120)]), P(col))
    for k in (-1, 1):
        cv.drawCircle(k * (w + 10), -90, 30 + 30 * m, P(col))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(k * (w + 10) - 18 - 14 * m, -90, k * (w + 10) + 18 + 14 * m, 110), 24, 24), P(col))
    cv.drawRect(skia.Rect(-50, 120, -12, 300), P(col)); cv.drawRect(skia.Rect(12, 120, 50, 300), P(col))
    cv.restore()
    cv.save(); cv.translate(x, y - 120 * s * h - 70 * s); cv.scale(s, s)
    cv.drawCircle(0, 0, 70, P(col))
    if beard: cv.drawPath(poly([(-62, 10), (62, 10), (40, 90), (0, 110), (-40, 90)]), P(C("2b1b12")))
    text(cv, "?", 0, 24, 70, C("ffffff"), tf=TF_BLACK)
    cv.restore()

def ryan_real(cv, x, y, s, t):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawPath(poly([(-90, 80), (90, 80), (120, 340), (-120, 340)]), P(C("a0522d"))); cv.drawPath(poly([(-90, 80), (90, 80), (120, 340), (-120, 340)]), P(INK, stroke=6))
    for yy in (130, 190, 250): cv.drawCircle(0, yy, 8, P(C("f2e6cc")))
    cv.drawRect(skia.Rect(-10, 60, 10, 82), P(C("ffffff"))); cv.drawRect(skia.Rect(-10, 60, 10, 82), P(INK, stroke=4))
    cv.drawOval(skia.Rect(-96, -96, 96, 96), P(C("ffffff"))); cv.drawOval(skia.Rect(-96, -96, 96, 96), P(INK, stroke=7))
    for k in (-1, 1):
        cv.drawCircle(k * 84, -30, 34, P(C("e6e6e6"))); cv.drawCircle(k * 84, -30, 34, P(INK, stroke=4))
        cv.drawCircle(k * 36, -6, 24, P(C("ffffff"))); cv.drawCircle(k * 36, -6, 24, P(INK, stroke=5))
        ap = skia.Path(); ap.addArc(skia.Rect(k * 36 - 12, -12, k * 36 + 12, 6), 200, 140); cv.drawPath(ap, P(INK, stroke=5))
        cv.drawLine(k * 50, -46, k * 18, -40, P(C("bbbbbb"), stroke=7))
    cv.drawLine(-12, -6, 12, -6, P(INK, stroke=4))
    mp = skia.Path(); mp.addArc(skia.Rect(-34, 14, 34, 60), 20, 140); cv.drawPath(mp, P(INK, stroke=6))
    cv.drawOval(skia.Rect(-60, 24, -34, 38), P(C("ff9eb5", 0.7))); cv.drawOval(skia.Rect(34, 24, 60, 38), P(C("ff9eb5", 0.7)))
    # mug
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(70, 150, 170, 260), 14, 14), P(C("ffffff"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(70, 150, 170, 260), 14, 14), P(INK, stroke=5))
    hp = skia.Path(); hp.addArc(skia.Rect(150, 170, 200, 230), -90, 180); cv.drawPath(hp, P(INK, stroke=6))
    text(cv, "#1", 120, 196, 30, C("e8262a"), tf=TF_BLACK); text(cv, "GRANDPA", 120, 232, 18, C("e8262a"), tf=TF_BLACK)
    for j in range(3): cv.drawLine(100 + j * 20, 140 - 10 * math.sin(t * 4 + j), 105 + j * 20, 110 - 10 * math.sin(t * 4 + j), P(C("bbbbbb"), stroke=4))
    cv.restore()
    for j in range(9):
        kx = x - 200 + (j % 5) * 100 + (50 if j >= 5 else 0); ky = y + 400 + (j // 5) * 80 + 8 * math.sin(t * 6 + j)
        cv.drawCircle(kx, ky, 34, P(C("ffffff"))); cv.drawCircle(kx, ky, 34, P(INK, stroke=4))
        cv.drawCircle(kx - 11, ky - 2, 5, P(INK)); cv.drawCircle(kx + 11, ky - 2, 5, P(INK))
        mp = skia.Path(); mp.addArc(skia.Rect(kx - 12, ky + 2, kx + 12, ky + 18), 20, 140); cv.drawPath(mp, P(INK, stroke=3))
        cv.drawRect(skia.Rect(kx - 30, ky - 36, kx + 30, ky - 22), P(C(["e8553a", "3a7bd5", "ffcf3f", "23a455", "8a3aff"][j % 5])))

# ---------------------------------------------------------------- set: kitchen at night
def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1590), P(C("e8eef0")))
    for row, y in enumerate(range(820, 1590, 40)):
        off = 0 if row % 2 else 40
        for x in range(-80 + off, W, 80): cv.drawRect(skia.Rect(x + 3, y + 3, x + 77, y + 37), P(C("7fc8c0")))
    # upper cabinets
    for x in (0, 230):
        cv.drawRect(skia.Rect(x + 10, 470, x + 220, 760), P(C("2f4f6f"))); cv.drawRect(skia.Rect(x + 10, 470, x + 220, 760), P(INK, stroke=6))
        cv.drawLine(x + 190, 600, x + 190, 640, P(C("e0b040"), stroke=8))
    # window, night
    cv.drawRect(skia.Rect(500, 480, 800, 760), P(C("ffffff"))); cv.drawRect(skia.Rect(514, 494, 786, 746), P(0, shader=lin(0, 494, 0, 746, [C("12163a"), C("2c3a72")])))
    cv.drawCircle(720, 560, 28, P(C("fff6d0"))); cv.drawCircle(734, 550, 26, P(C("1a2050")))
    for (sx, sy) in ((560, 540), (620, 600), (680, 520), (590, 680), (760, 690)): cv.drawCircle(sx, sy, 3, P(C("ffffff")))
    cv.drawLine(650, 494, 650, 746, P(C("ffffff"), stroke=8)); cv.drawRect(skia.Rect(500, 480, 800, 760), P(INK, stroke=6))
    # fridge
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(860, 430, 1080, 1590), 20, 20), P(C("d4d8dc"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(860, 430, 1080, 1590), 20, 20), P(INK, stroke=6))
    cv.drawLine(860, 900, 1080, 900, P(INK, stroke=5)); cv.drawLine(890, 600, 890, 780, P(C("8a8a90"), stroke=10)); cv.drawLine(890, 960, 890, 1140, P(C("8a8a90"), stroke=10))
    for (mx, my, col) in ((960, 640, "ff6b9d"), (1010, 700, "ffd23f"), (950, 760, "3a7bd5")): cv.drawRect(skia.Rect(mx, my, mx + 40, my + 40), P(C(col))); cv.drawRect(skia.Rect(mx, my, mx + 40, my + 40), P(INK, stroke=3))
    # pendant lights
    for px in (300, 760):
        cv.drawLine(px, 0, px, 380, P(INK, stroke=4))
        cv.drawCircle(px, 470, 200, P(C("ffe6a6", 0.25), blur=60))
        cv.drawPath(poly([(px - 50, 430), (px + 50, 430), (px + 24, 380), (px - 24, 380)]), P(C("ffcf3f"))); cv.drawPath(poly([(px - 50, 430), (px + 50, 430), (px + 24, 380), (px - 24, 380)]), P(INK, stroke=5))
    cv.drawRect(skia.Rect(0, 1590, W, H), P(C("3a3a44")))
    for i in range(0, W, 120):
        for j in range(1590, H, 120):
            if (i // 120 + j // 120) % 2: cv.drawRect(skia.Rect(i, j, i + 120, j + 120), P(C("44444f")))

def island(cv):
    cv.drawRect(skia.Rect(90, ISL_Y + 30, 990, 1600), P(C("8b5a2b"))); cv.drawRect(skia.Rect(90, ISL_Y + 30, 990, 1600), P(INK, stroke=7))
    for x in range(150, 990, 140): cv.drawLine(x, ISL_Y + 50, x, 1580, P(C("74481f"), stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(70, ISL_Y, 1010, ISL_Y + 40), 10, 10), P(C("f4f4f6"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(70, ISL_Y, 1010, ISL_Y + 40), 10, 10), P(INK, stroke=6))
    for x in (220, 520, 830): cv.drawLine(x, ISL_Y + 8, x + 60, ISL_Y + 32, P(C("c8c8d0"), stroke=3))

# ---------------------------------------------------------------- inserts
def creator(cv, t):
    a0, a1 = CREATE
    if not (a0 <= t < a1): return
    a, k = pop(t, a0, 0.4); a = clamp(min(a, (a1 - t) / 0.15))
    cv.save(); cv.translate(540, 1060); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-420, -300, 420, 300), 22, 22)
    cv.drawRRect(r, P(C("000000", 0.4), blur=12)); cv.drawRRect(r, P(C("1b1f3a"))); cv.drawRRect(r, P(C("6cdcff"), stroke=6))
    text(cv, "CREATE CHARACTER: RYAN", 0, -246, 40, C("6cdcff"), tf=TF_BLACK)
    text(cv, "by Daniel's imagination", 0, -206, 24, C("9aa4d0"), tf=TF_B)
    hq = ss(S(5), S(5) + 0.6, t); mq = ss(S(7), S(7) + 0.6, t); bq = t > S(9) + 0.3
    ryan_buff(cv, -220, 90, 0.55, h=1.0 + 0.4 * hq, m=0.3 + 1.0 * mq, beard=bq)
    rows = (("HEIGHT", hq, "TOWER" if hq > 0.9 else ""), ("GYM", mq, "DAILY" if mq > 0.9 else ""), ("BEARD", 1.0 if bq else 0.0, "LEGENDARY" if bq else "OFF"))
    for j, (lab, v, note_) in enumerate(rows):
        y = -110 + j * 120
        text(cv, lab, 40, y, 32, C("ffffff"), tf=TF_BLACK, align="l") if False else text(cv, lab, 150, y, 32, C("ffffff"), tf=TF_BLACK)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(20, y + 20, 340, y + 44), 12, 12), P(C("3a4070")))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(20, y + 20, 20 + 320 * max(0.05, v), y + 44), 12, 12), P(C("ff4f7b" if v > 0.9 else "6cdcff")))
        cv.drawCircle(20 + 320 * max(0.05, v), y + 32, 18, P(C("ffffff"))); cv.drawCircle(20 + 320 * max(0.05, v), y + 32, 18, P(INK, stroke=4))
        if note_: text(cv, note_, 300, y, 22, C("ff4f7b"), tf=TF_BLACK)
    if t > S(10): chip(cv, 180, 250, "SAVE CHARACTER?", a=1, col="ff4f7b", fg="ffffff", size=30)
    cv.restore(); cv.restore()

def slope(cv, t):
    a0, a1 = SLOPE
    if not (a0 <= t < a1): return
    a, k = pop(t, a0, 0.4); a = clamp(min(a, (a1 - t) / 0.15))
    cv.save(); cv.translate(540, 1080); cv.rotate(-3); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-400, -220, 400, 220), 20, 20)
    cv.drawRRect(r, P(C("000000", 0.35), blur=10)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "DANIEL'S SLIPPERY SLOPE", 0, -160, 36, C("141414"), tf=TF_BLACK)
    steps_ = [("COFFEE", -270, -60), ("CROISSANTS", -40, 0), ("LUNCH?!", 170, 60), ("???", 300, 140)]
    for j, (lab, x, y) in enumerate(steps_):
        if t > a0 + 0.35 * j:
            chip(cv, x, y, lab, a=1, col=["8b5a2b", "e0a050", "e8262a", "141414"][j], fg="ffffff", size=34)
            if j: px, py = steps_[j - 1][1], steps_[j - 1][2]; cv.drawLine(px + 70, py + 20, x - 70, y - 10, P(C("e8262a"), stroke=6))
    cv.restore(); cv.restore()

def reveal(cv, t):
    a0, a1 = REVEAL
    k = ss(a0, a0 + 0.2, t)
    cv.save(); cv.translate(0, (1 - k) * H)
    cv.drawRect(skia.Rect(0, 0, W / 2, H), P(C("1b1f3a"))); cv.drawRect(skia.Rect(W / 2, 0, W, H), P(C("fff3d6")))
    cv.drawLine(W / 2, 400, W / 2, H, P(INK, stroke=10))
    chip(cv, 270, 486, "EXPECTATION", a=1, col="6cdcff", fg="141414", size=44)
    chip(cv, 810, 486, "REALITY", a=1, col="ff6b9d", fg="ffffff", size=44)
    ryan_buff(cv, 270, 1000, 0.8, h=1.3, m=1.3, beard=True)
    text(cv, "RYAN (imagined)", 270, 1620, 40, C("6cdcff"), tf=TF_BLACK)
    ryan_real(cv, 810, 760, 0.9, t)
    text(cv, "RYAN, 62", 810, 1400 - 230, 40, C("a0522d"), tf=TF_BLACK) if False else None
    if t > a0 + 0.5: stamp(cv, t, a0 + 0.5, "62 YEARS OLD", 810, 620, col="a0522d", size=48, rot=-6)
    if t > a0 + 1.1: stamp(cv, t, a0 + 1.1, "9 GRANDKIDS", 810, 1640, col="23a455", size=56, rot=5)
    cv.restore()

# ---------------------------------------------------------------- HUD
def keyed(K, t):
    v = K[0][1]
    for (c, d) in K[1:]:
        if t >= c - 0.35: v = lerp(v, d, ss(c - 0.35, c, t))
    return v
def jealous(t):
    return keyed([(0, 0.0), (S(3), 0.35), (E(4), 0.5), (S(7), 0.65), (S(9), 0.8), (S(15), 0.3), (S(17), 0.95), (S(19), 1.0), (REVEAL[0] + 0.4, 0.0)], t)
def patience(t):
    return keyed([(0, 1.0), (S(5), 0.85), (S(8), 0.6), (S(10), 0.35), (S(12), 0.25), (S(18), 0.1), (S(23), 0.6), (S(25), 1.0)], t)
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK) or REVEAL[0] + 0.2 <= t < REVEAL[1]: return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    for (cx, label, lv, hi_bad) in ((345, "DANIEL'S JEALOUSY", jealous(t), True), (735, "SOPHIA'S PATIENCE", patience(t), False)):
        text(cv, label, cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        good = (1 - lv) if hi_bad else lv
        c2 = "23a455" if good > 0.6 else ("f39c12" if good > 0.3 else "e8262a")
        if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, GX + 30, 840)
def H_CU(t, z=1.85): return (z, soph_x(t) - 30, 840)
TWO = (1.15, 540, 980)
def camera(t):
    if t < S(0) + 0.3: return (1.12, 560, 1000)
    if STOP[0] <= t < S(3): return G_CU(t, lerp(1.8, 2.7, ss(*STOP, t)))
    if S(24) <= t < E(24) + 0.1: return G_CU(t, 2.0)
    if E(24) + 0.1 <= t: return H_CU(t, lerp(2.0, 2.6, ss(E(24), TOTAL, t)))
    shots = [(0, lambda t: TWO), (1, G_CU), (2, H_CU), (3, lambda t: G_CU(t, 2.6)), (4, lambda t: H_CU(t, 2.0)), (5, lambda t: TWO),
             (11, lambda t: G_CU(t, 2.0)), (12, lambda t: H_CU(t, 2.3)), (13, G_CU), (14, H_CU), (15, lambda t: G_CU(t, 2.0)), (16, H_CU),
             (17, lambda t: G_CU(t, 2.4)), (18, H_CU), (19, lambda t: TWO), (20, G_CU), (21, lambda t: H_CU(t, 2.1)), (22, G_CU), (23, H_CU)]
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
    for a, amt in ((BAGD[1], 6), (S(17), 18), (S(19), 10), (REVEAL[0] + 0.5, 8)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"NEW": "y", "GUY": "y"}, 1: {"NAME?": "y"}, 2: {"RYAN.": "y", "HELPFUL.": "y"}, 3: {"HELPFUL?": "b"}, 4: {"VERY": "y", "HELPFUL.": "y"},
      5: {"TALL": "y"}, 6: {"NORMAL": "y"}, 7: {"GYM?": "y"}, 8: {"DIDN'T": "y"}, 9: {"BEARD?": "y"}, 10: {"BUILDING": "y", "CHARACTER?": "y"},
      11: {"INTERESTED": "y", "WORKPLACE.": "y"}, 12: {"MY": "b", "LINE.": "y"}, 13: {"SIT?": "y"}, 14: {"ACROSS": "y"}, 15: {"GOOD.": "y"},
      16: {"COFFEE": "y", "EVERY": "b", "MORNING.": "y"}, 17: {"EVERY": "b", "MORNING?!": "b"}, 18: {"ONE": "y"}, 19: {"COFFEE,": "y", "CROISSANTS!": "b"},
      20: {"HI.": "y"}, 21: {"OKAY…": "y"}, 22: {"NUMBER.": "b", "WELCOME": "y"}, 23: {"SIXTY-TWO.": "b", "NINE": "y", "GRANDCHILDREN.": "y"},
      24: {"GRANDKIDS.": "y"}, 25: {"NETWORKING,": "y"}}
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
    if REVEAL[0] + 0.2 <= t < REVEAL[1]:
        reveal(cv, t); draw_top(cv, t); draw_caption(cv, t); return
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t)
    us = guy_state(t); gs = soph_state(t); hx = soph_x(t)
    MV.draw_person(cv, t, us, GX, "guy")
    MV.draw_person(cv, t, gs, hx, "girl")
    island(cv)
    bowl(cv, GX + 20, ISL_Y)
    if t >= BAGD[0]: purse(cv, *purse_pos(t, gs)[:2])
    else: purse(cv, *purse_pos(t, gs)[:2])
    for st, x, girl in ((us, GX, False), (gs, hx, True)):
        a, b = hands_world(x, st, girl)
        for h in (a, b):
            if h[1] > ISL_Y - 30: cv.drawCircle(h[0], h[1] - 10, 16, P(WHITE)); cv.drawCircle(h[0], h[1] - 10, 16, P(INK, stroke=5))
    if us.get("spoon"):
        a, b = hands_world(GX, us, False); spoon(cv, b[0], b[1], t, drip=STOP[0] <= t < S(5))
        cv.drawCircle(b[0], b[1], 16, P(WHITE)); cv.drawCircle(b[0], b[1], 16, P(INK, stroke=5))
    cv.restore()
    if t < REVEAL[0] + 0.2 and t >= REVEAL[0]: reveal(cv, t)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("0c1430", 0.3)], [0.6, 1])))
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, S(0) + 0.2, E(1) + 0.3, "PART 2: ROLES REVERSED", 486, col="8a3aff", fg="ffffff", size=48)
    if STOP[0] + 0.1 <= t < S(3) + 0.3: tag(cv, t, STOP[0] + 0.1, S(3) + 0.3, "DANIEL HAS STOPPED CHEWING", 486, col="141414", fg="ffd23f", size=44)
    tag(cv, t, S(4) + 0.2, E(4) + 0.4, "SOUND FAMILIAR?", 486, col="ff6b9d", fg="ffffff", size=50)
    creator(cv, t)
    if S(12) + 0.2 <= t < E(12) + 0.4: stamp(cv, t, S(12) + 0.2, "COPYRIGHT: SOPHIA", 540, 1200, col="8a3aff", size=54, rot=-6)
    tag(cv, t, RELIEF[0] + 0.2, RELIEF[1], "RELIEF: 100%", 486, col="23a455", fg="ffffff", size=50)
    if S(17) <= t < E(17) + 0.4: stamp(cv, t, S(17) + 0.05, "EVERY. MORNING.", 540, 1200, col="e8262a", size=62, rot=-8)
    slope(cv, t)
    tag(cv, t, S(22) + 0.3, E(22) + 0.3, "SOUND FAMILIAR? (AGAIN)", 486, col="ff6b9d", fg="ffffff", size=46)
    if S(24) + 0.3 <= t < E(24) + 0.3: bubble(cv, t, S(24) + 0.3, E(24) + 0.3, "*JEALOUSY: DELETED*", 540, 640, col="ffffff", size=44, rot=-5)
    tag(cv, t, E(25) + 0.05, BLACK, "SOPHIA 2 – 0 DANIEL", 486, col="141414", fg="ffd23f", size=52)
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

TOP = ["When SHE gets a new male coworker…", "\"VERY HELPFUL.\""]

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
