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
GX, HS, HST = 380.0, 700.0, 790.0
CX0, CX1 = 170, 910
ENTER = (0.0, 1.2)
SIT = (E(2) + 0.05, E(2) + 0.75)
FB1 = (S(11) + 0.95, S(12) - 0.05)
STARE = (E(13) + 0.05, S(14))
FB2 = (S(17) + 0.75, S(18) - 0.05)
FOLD = (E(22) + 0.05, S(23))
HOPE = (E(27) + 0.05, S(28))
PICK = (E(28) + 0.05, S(29))
BLACK = TOTAL - 0.35
ANGRY = (10,)
PILLOW_HOME = (CX1 - 60, 1180)

def girl_x(t):
    x = lerp(1350, HST, ss(*ENTER, t))
    return lerp(x, HS, ss(SIT[0], SIT[1] - 0.3, t))
def girl_rise(t): return 1 - ss(SIT[1] - 0.35, SIT[1], t)
def moving(t): return abs(girl_x(t + 0.03) - girl_x(t - 0.03)) > 2
def in_fb(t): return FB1[0] <= t < FB1[1] or FB2[0] <= t < FB2[1]

def hands_world(x, st, girl):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])

SCR = (-20, -175)
def scratch_(t): return (SCR[0] + 10 * math.sin(t * 30), SCR[1] + 6 * math.cos(t * 30))
def guy_state(t):
    st = dict(handL=(60, 150), handR=(-40, 150), look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=0.0, eyes="n")
    st["blink"] = (t % 3.7) < 0.1
    if t < S(1): st.update(look=(1.0, 0.0) if t > 0.7 else (0.2, 0.0), mouth="smile", eyes="n")
    if S(1) <= t < E(1): st.update(brows=(-6, 20), mouth="flat", tilt=-6)
    if S(3) <= t < S(6):
        st.update(handL=(-130, -150), handR=(130, -150), eyes="happy", mouth="grin", brows=(18, 18))
        if S(4) <= t < E(4): st.update(handL=(60, 150), handR=(-40, 150), eyes="n")
        if S(5) <= t: st.update(handL=(-30, 40), handR=(30, 40), eyes="n", mouth="grin", brows=(-8, 20), tilt=-8, lean=-4)     # chest puff
    if S(6) <= t < S(12):
        st.update(mouth="smile", eyes="n", brows=(10, 10))
        if S(7) <= t < E(7): st.update(handR=(40, -190), mouth="grin", brows=(20, 20))                                       # finger up
        if E(7) <= t < E(9) + 0.2: st.update(handR=scratch_(t), look=(0.3, -0.8), mouth="flat", brows=(4, 20), tilt=8)        # scratching head
        if S(10) <= t < E(10) + 0.2: st.update(eyes="wide", brows=(26, 26), mouth="o", handL=(-110, -60), handR=(110, -60), sweat=True)
        if S(11) <= t: st.update(handR=(40, -190), eyes="wide", mouth="grin", brows=(26, 26), look=(1.0, -0.2))
    if S(12) <= t < S(15):
        st.update(look=(1.0, 0.0), mouth="flat", brows=(6, 6))
        if S(13) <= t < E(13): st.update(mouth="smile", brows=(14, 14))
        if STARE[0] <= t: st.update(mouth="flat", eyes="wide", brows=(20, 20), sweat=True, look=(0.6, 0.6))
        if S(14) <= t: st.update(mouth="grin", eyes="happy", sweat=True, handL=(-110, -60), handR=(110, -60))
    if S(15) <= t < S(19):
        st.update(mouth="smirk", brows=(14, 14), eyes="n")
        if S(16) <= t < E(16): st.update(handL=(60, 40), handR=(-30, 40), tilt=-6, eyes="happy")
        if S(17) <= t: st.update(mouth="flat", eyes="wide", brows=(20, 20))
        if S(18) <= t: st.update(handL=(-130, -150), handR=(130, -150), mouth="grin", eyes="n", brows=(18, 18), sweat=True)
    if S(19) <= t < S(23):
        st.update(mouth="smile", eyes="n", brows=(10, 10))
        if S(20) <= t < S(21): st.update(eyes="happy", mouth="grin", look=(0.3, -0.7))
        if S(21) <= t < E(21): st.update(mouth="flat", brows=(4, 18))
        if S(22) <= t: st.update(eyes="happy", mouth="grin", look=(0.3, -0.7), handR=(40, -190))
        if FOLD[0] <= t: st.update(eyes="n", look=(1.0, 0.0), mouth="smile", handR=(-40, 150))
    if S(23) <= t < S(26):
        st.update(eyes="wide", brows=(20, 20), mouth="flat", sweat=True)
        if S(24) <= t < E(24): st.update(handL=(-110, -60), handR=(110, -60), mouth="o", eyes="n", brows=(-10, -10))
    if S(26) <= t < S(28):
        st.update(handL=(150, -40), handR=(-30, 40), eyes="happy", mouth="smile", brows=(16, 16), tilt=-6)                       # hand on heart
        if S(27) <= t: st.update(eyes="n", mouth="smile")
        if HOPE[0] <= t: st.update(look=(0.3, -0.7), eyes="happy", mouth="grin", handL=(60, 150))
    if S(28) <= t:
        st.update(eyes="happy", mouth="grin", look=(1.0, 0.0), brows=(14, 14), handL=(60, 150), handR=(-40, 150))
        if S(28) <= t < E(28): st.update(look=(0.3, -0.7))
        if PICK[0] <= t < S(29): st.update(eyes="n", mouth="smile", look=(1.0, 0.0))
        if S(29) <= t: st.update(handL=(-150, -110), handR=(150, -110), mouth="grin", eyes="happy", tilt=-6)                      # proud
    st["amp"] = amp("G", t)
    return st

FOLD_L, FOLD_R = (150, 60), (-150, 60)
CLASP_L, CLASP_R = (70, 20), (-70, 20)
PH_L, PH_R = CLASP_L, (-185, -60)
def girl_state(t):
    st = dict(handL=CLASP_L, handR=CLASP_R, look=(-1.0, 0.0), brows=(16, 16), mouth="grin", tilt=6, rise=girl_rise(t), eyes="happy")
    st["blink"] = (t % 4.1) < 0.12
    if moving(t): st["walk"] = t * 9
    if t < S(6):
        if S(0) <= t < E(0): st.update(handL=(-130, -150), handR=(130, -150), eyes="n", mouth="o")
        if S(2) <= t < E(2): st.update(handL=(-140, -130), handR=(140, -130), eyes="happy", mouth="grin")
        if S(4) <= t < E(4): st.update(eyes="n", mouth="o", brows=(20, 20))
    if S(6) <= t < S(12):
        st.update(handL=PH_L, handR=PH_R, photo=True, eyes="n", mouth="smile", brows=(10, 10), tilt=0)
        if S(8) <= t < E(8): st.update(brows=(-6, 14), mouth="flat")
        if S(9) <= t: st.update(eyes="squint", mouth="flat", brows=(-14, -8))
        if S(10) <= t < E(10) + 0.2: st.update(eyes="n", mouth="o", brows=(-30, -30), tilt=-6)
        if S(11) <= t: st.update(eyes="n", mouth="smile", brows=(10, 14))
    if S(12) <= t < S(15):
        st.update(handL=(60, 60), handR=(-60, 60), eyes="n", mouth="smile", brows=(10, 10), tilt=0)
        if STARE[0] <= t: st.update(eyes="squint", mouth="flat", brows=(-24, -24))
        if S(14) <= t: st.update(eyes="squint", mouth="flat", brows=(-14, -6))
    if S(15) <= t < FOLD[0]:
        st.update(handL=(60, 60), handR=(-60, 60), eyes="n", mouth="smile", brows=(10, 10), tilt=0)
        if S(16) <= t < E(16): st.update(eyes="happy", mouth="grin", handL=CLASP_L, handR=CLASP_R, tilt=6)
        if S(17) <= t < E(17): st.update(handR=(-190, -70), eyes="n", mouth="o", brows=(-14, 6))
        if S(18) <= t < E(18): st.update(eyes="squint", mouth="flat", brows=(-10, -4))
        if S(20) <= t < S(21): st.update(eyes="wide", mouth="flat", brows=(4, 20))
        if S(21) <= t < E(21): st.update(handL=(-130, -150), handR=(130, -150), mouth="o", brows=(-20, -20))
        if S(22) <= t: st.update(eyes="squint", mouth="flat", brows=(-20, -20))
    if FOLD[0] <= t < S(26):
        st.update(handL=FOLD_L, handR=FOLD_R, eyes="squint", mouth="flat", brows=(-22, -22), tilt=-6)
        if S(23) <= t < E(23): st.update(mouth="o")
        if S(25) <= t: st.update(eyes="squint", mouth="smirk", brows=(-26, -10), tilt=-10)
    if S(26) <= t < E(28):
        st.update(handL=CLASP_L, handR=CLASP_R, eyes="happy", mouth="grin", brows=(18, 18), tilt=8)
        if S(27) <= t < E(27): st.update(eyes="n", mouth="o")
        if S(28) <= t: st.update(eyes="n", mouth="smile", brows=(lerp(18, -10, ss(S(28), E(28), t)),) * 2, tilt=lerp(8, 0, ss(S(28), E(28), t)))
    if E(28) <= t:
        k = ss(PICK[0] + 0.2, PICK[1] - 0.05, t)
        st.update(eyes="squint", mouth="flat", brows=(-26, -26), tilt=0, look=(-1.0, 0.0),
                  handL=lerp2((60, 60), (140, 10), k), handR=lerp2((-60, 60), (40, 10), k), pillow=k > 0.3)
        if S(29) <= t:
            q = ss(S(29), S(29) + 0.4, t)
            st.update(handL=lerp2((140, 10), (40, -190), q), handR=lerp2((40, 10), (-60, -190), q))
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- props
def burger(cv, x, y, s=1.0, rot=0, bite=False):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    k = P(INK, stroke=5)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-80, 30, 80, 60), 14, 14), P(C("e0a050"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-80, 30, 80, 60), 14, 14), k)
    for yy, col in ((14, "6b3b1e"), (-4, "6b3b1e")):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-86, yy, 86, yy + 20), 10, 10), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-86, yy, 86, yy + 20), 10, 10), k)
    cv.drawPath(poly([(-84, 10), (84, 10), (60, 30), (30, 12), (0, 30), (-30, 12), (-60, 30)]), P(C("ffcf3f")))
    cv.drawPath(poly([(-90, 32), (-60, 22), (-30, 34), (0, 22), (30, 34), (60, 22), (90, 32), (80, 26), (-80, 26)]), P(C("4cc35a")))
    top = skia.Path(); top.addArc(skia.Rect(-84, -70, 84, 10), 180, 180); top.close()
    cv.drawPath(top, P(C("e8a54c"))); cv.drawPath(top, k)
    for (sx, sy) in ((-40, -40), (0, -52), (36, -36), (-12, -28), (20, -20)): cv.drawOval(skia.Rect(sx - 5, sy - 3, sx + 5, sy + 3), P(C("fff2c4")))
    if bite: cv.drawCircle(84, -10, 30, P(C("ffffff", 0)))
    cv.restore()

def fries(cv, x, y, s=1.0, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    for j, dx in enumerate((-44, -26, -8, 10, 28, 46, -34, 0, 36)):
        h = 70 + (j * 17) % 30
        cv.save(); cv.rotate(-8 + (j * 7) % 16)
        cv.drawRect(skia.Rect(dx - 8, -h - 10, dx + 8, 10), P(C("ffd23f"))); cv.drawRect(skia.Rect(dx - 8, -h - 10, dx + 8, 10), P(INK, stroke=3)); cv.restore()
    pth = poly([(-62, -20), (62, -20), (48, 80), (-48, 80)])
    cv.drawPath(pth, P(C("e8262a"))); cv.drawPath(pth, P(INK, stroke=5))
    cv.drawCircle(0, 36, 16, P(C("ffd23f"))); cv.drawCircle(0, 36, 16, P(INK, stroke=3))
    cv.restore()

def sundae(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    g = poly([(-70, -10), (70, -10), (20, 50), (10, 90), (40, 100), (-40, 100), (-10, 90), (-20, 50)])
    cv.drawPath(g, P(C("dff4ff"))); cv.drawPath(g, P(INK, stroke=5))
    for (cx, cy, col) in ((-34, -30, "ffb6c1"), (34, -30, "fff3d6"), (0, -64, "8b5a2b")):
        cv.drawCircle(cx, cy, 40, P(C(col))); cv.drawCircle(cx, cy, 40, P(INK, stroke=5))
    cv.drawCircle(0, -112, 16, P(C("e8262a"))); cv.drawCircle(0, -112, 16, P(INK, stroke=4)); cv.drawLine(0, -126, 12, -150, P(INK, stroke=4))
    cv.restore()

def pillow(cv, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect(-80, -62, 80, 62), 30, 30)
    cv.drawRRect(r, P(C("ff6b9d"))); cv.drawRRect(r, P(INK, stroke=6))
    hp = skia.Path(); hp.moveTo(0, 22); hp.cubicTo(-46, -8, -24, -42, 0, -18); hp.cubicTo(24, -42, 46, -8, 0, 22)
    cv.drawPath(hp, P(C("ffffff", 0.8)))
    cv.restore()

def polaroid(cv, t, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.drawRect(skia.Rect(-80, -90, 80, 90), P(C("000000", 0.3), blur=6))
    cv.drawRect(skia.Rect(-80, -90, 80, 90), P(C("fffdf6"))); cv.drawRect(skia.Rect(-80, -90, 80, 90), P(INK, stroke=4))
    cv.drawRect(skia.Rect(-66, -76, 66, 44), P(C("c79a62")))
    for (hx, col) in ((-30, "141414"), (30, "ffcf3f")):
        cv.drawCircle(hx, -30, 18, P(C("ffffff"))); cv.drawCircle(hx, -30, 18, P(INK, stroke=3))
        cv.drawRect(skia.Rect(hx - 18, -10, hx + 18, 40), P(C(col)))
    hp = skia.Path(); hp.moveTo(0, -40); hp.cubicTo(-14, -52, -8, -64, 0, -56); hp.cubicTo(8, -64, 14, -52, 0, -40)
    cv.drawPath(hp, P(C("e8262a")))
    text(cv, "first date <3", 0, 74, 22, C("3a3a3a"), tf=TF_B)
    cv.restore()

def thought(cv, t, t0, t1, item, x=360, y=660):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = min(a, (t1 - t) / 0.15)
    cv.save(); cv.saveLayerAlpha(None, int(255 * clamp(a)))
    for (dx, dy, r) in ((150, 200, 14), (110, 160, 22)):
        cv.drawCircle(x + dx, y + dy, r * k, P(C("ffffff"))); cv.drawCircle(x + dx, y + dy, r * k, P(INK, stroke=4))
    cv.translate(x, y); cv.scale(k, k)
    pth = skia.Path()
    for (cx, cy, r) in ((-100, 0, 70), (-40, -50, 80), (50, -46, 80), (110, 6, 66), (40, 60, 74), (-50, 56, 70)): pth.addCircle(cx, cy, r)
    cv.drawPath(pth, P(C("000000", 0.25), blur=10)); cv.drawPath(pth, P(C("ffffff"))); cv.drawPath(pth, P(INK, stroke=6))
    cv.drawPath(pth, P(C("ffffff")))
    bob = 6 * math.sin(t * 5)
    if item == "burger": burger(cv, 0, 10 + bob, 0.95)
    elif item == "fries": fries(cv, 0, -4 + bob, 1.0, rot=-6)
    elif item == "sundae": sundae(cv, 0, 20 + bob, 0.8)
    elif item == "both": burger(cv, -60, 20 + bob, 0.6); fries(cv, 70, 0 - bob, 0.7, rot=8)
    elif item == "clothes":
        sh = poly([(-50, -50), (-20, -60), (0, -48), (20, -60), (50, -50), (70, -20), (44, -8), (40, 60), (-40, 60), (-44, -8), (-70, -20)])
        cv.drawPath(sh, P(C("ffcf3f"))); cv.drawPath(sh, P(INK, stroke=5)); text(cv, "?", 0, 30, 60, C("141414"), tf=TF_BLACK)
    cv.restore(); cv.restore()

def hearts(cv, t, t0, t1, x, y):
    if not (t0 <= t < t1): return
    for j in range(6):
        ph = ((t - t0) * 0.6 + j / 6) % 1
        hx = x + 70 * math.sin(j * 2.1 + t * 2); hy = y - 220 * ph; s = 0.6 + 0.5 * ph
        cv.save(); cv.translate(hx, hy); cv.scale(s, s)
        hp = skia.Path(); hp.moveTo(0, 18); hp.cubicTo(-36, -8, -18, -34, 0, -14); hp.cubicTo(18, -34, 36, -8, 0, 18)
        cv.drawPath(hp, P(C("ff4f7b", 1 - ph))); cv.restore()

# ---------------------------------------------------------------- set: cosy evening living room
def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1590), P(C("e9d3e6")))
    for x in range(0, W, 90): cv.drawLine(x, 0, x, 1590, P(C("e2c8de"), stroke=4))
    # dusk window
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(60, 470, 400, 860), 10, 10), P(C("ffffff")))
    cv.drawRect(skia.Rect(76, 486, 384, 844), P(0, shader=lin(0, 486, 0, 844, [C("4b2c7a"), C("c4588a"), C("ff9a5a")])))
    for (sx, sy) in ((110, 520), (200, 540), (300, 510), (350, 600), (150, 600)): cv.drawCircle(sx, sy, 3 + 1.5 * math.sin(t * 3 + sx), P(C("ffffff", 0.9)))
    cv.drawCircle(300, 580, 30, P(C("fff6d0"))); cv.drawCircle(314, 570, 28, P(C("6a3a85")))
    cv.drawPath(poly([(76, 844), (76, 760), (130, 760), (130, 720), (190, 720), (190, 780), (250, 780), (250, 700), (300, 700), (300, 770), (384, 770), (384, 844)]), P(C("2a1a40")))
    cv.drawLine(230, 486, 230, 844, P(C("ffffff"), stroke=10)); cv.drawLine(76, 665, 384, 665, P(C("ffffff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(60, 470, 400, 860), 10, 10), P(INK, stroke=7))
    # string lights
    pth = skia.Path(); pth.moveTo(0, 420); pth.quadTo(540, 520, W, 420); cv.drawPath(pth, P(INK, stroke=3))
    for j in range(13):
        u = j / 12; x = W * u; y = (1 - u) ** 2 * 420 + 2 * u * (1 - u) * 520 + u * u * 420
        on = 0.6 + 0.4 * math.sin(t * 4 + j * 1.7)
        cv.drawCircle(x, y + 16, 22, P(C(["ffd23f", "ff6b9d", "6cdcff"][j % 3], 0.35 * on), blur=10))
        cv.drawCircle(x, y + 14, 10, P(C(["ffd23f", "ff6b9d", "6cdcff"][j % 3]))); cv.drawCircle(x, y + 14, 10, P(INK, stroke=3))
    # framed photo of the couple
    cv.drawRect(skia.Rect(600, 560, 800, 720), P(C("b9773f"))); cv.drawRect(skia.Rect(616, 576, 784, 704), P(C("fff3e0")))
    for (hx, col) in ((670, "141414"), (730, "ffcf3f")):
        cv.drawCircle(hx, 620, 20, P(C("ffffff"))); cv.drawCircle(hx, 620, 20, P(INK, stroke=3)); cv.drawRect(skia.Rect(hx - 20, 642, hx + 20, 704), P(C(col)))
    hp = skia.Path(); hp.moveTo(700, 610); hp.cubicTo(684, 596, 690, 584, 700, 594); hp.cubicTo(710, 584, 716, 596, 700, 610); cv.drawPath(hp, P(C("e8262a")))
    cv.drawRect(skia.Rect(600, 560, 800, 720), P(INK, stroke=6))
    # floor lamp with glow
    cv.drawCircle(990, 760, 260, P(C("ffd98a", 0.35), blur=60))
    cv.drawLine(990, 800, 990, 1590, P(INK, stroke=10))
    lp = poly([(920, 800), (1060, 800), (1030, 690), (950, 690)])
    cv.drawPath(lp, P(C("fff0c0"))); cv.drawPath(lp, P(INK, stroke=6))
    cv.drawOval(skia.Rect(940, 1570, 1040, 1600), P(INK))
    # floor
    cv.drawRect(skia.Rect(0, 1590, W, H), P(C("8a5a3c")))
    for i in range(6): cv.drawLine(0, 1630 + i * 56, W, 1630 + i * 56, P(C("7a4c30"), stroke=4))
    cv.drawOval(skia.Rect(80, 1660, 1000, 1890), P(C("f2c94c"))); cv.drawOval(skia.Rect(80, 1660, 1000, 1890), P(INK, stroke=6))
    cv.drawOval(skia.Rect(200, 1700, 880, 1850), P(C("e8a33a"), stroke=6))

COUCH, COUCH_D = "3a9d9a", "2c7e7b"
def draw_couch(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.25), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 960, CX1, 1340), 70, 70)
    cv.drawRRect(r, P(C(COUCH))); cv.drawRRect(r, P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 990, (CX0 + CX1) / 2, 1320, P(C(COUCH_D), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C(COUCH_D))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(C(COUCH))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("4a2a1a")))

def couch_front(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C("46b3b0"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C(COUCH_D), stroke=5))

# ---------------------------------------------------------------- flashback: the diner
FXG, FXH = 300.0, 780.0
def draw_diner(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1590), P(C("f7e3c0")))
    cv.drawRect(skia.Rect(0, 1000, W, 1100), P(C("e8262a")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(250, 470, 830, 600), 20, 20), P(C("2a1a40")))
    text(cv, "THE CORNER DINER", 540, 556, 60, C("ff6b9d"), tf=TF_BLACK)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(250, 470, 830, 600), 20, 20), P(INK, stroke=6))
    for x in (40, 760):
        cv.drawRect(skia.Rect(x, 650, x + 280, 900), P(C("ffffff"))); cv.drawRect(skia.Rect(x + 12, 662, x + 268, 888), P(C("9ad8ff"))); cv.drawRect(skia.Rect(x, 650, x + 280, 900), P(INK, stroke=6))
    for x0, x1 in ((40, 470), (610, 1040)):
        b = skia.RRect.MakeRectXY(skia.Rect(x0, 900, x1, 1360), 40, 40)
        cv.drawRRect(b, P(C("c0392b"))); cv.drawRRect(b, P(INK, stroke=7))
        for k in range(1, 4): cv.drawLine(x0 + (x1 - x0) * k / 4, 930, x0 + (x1 - x0) * k / 4, 1330, P(C("a93226"), stroke=5))
    for i in range(0, W, 80):
        for j in range(1590, H, 80):
            if (i // 80 + j // 80) % 2: cv.drawRect(skia.Rect(i, j, i + 80, j + 80), P(C("141414")))
            else: cv.drawRect(skia.Rect(i, j, i + 80, j + 80), P(C("ffffff")))

def diner_table(cv, t, mode):
    cv.drawRect(skia.Rect(520, 1290, 560, 1590), P(C("8a8a8a"))); cv.drawRect(skia.Rect(520, 1290, 560, 1590), P(INK, stroke=5))
    top = skia.Rect(170, 1230, 910, 1300)
    cv.drawRect(top, P(C("ffffff")))
    for i in range(170, 910, 40):
        if (i // 40) % 2: cv.drawRect(skia.Rect(i, 1230, i + 40, 1300), P(C("e8262a", 0.8)))
    cv.drawRect(top, P(INK, stroke=6))
    if mode == 1:
        fries(cv, 640, 1210, 0.7, rot=6)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(720, 1130, 780, 1230), 10, 10), P(C("ff6b9d"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(720, 1130, 780, 1230), 10, 10), P(INK, stroke=4))
        cv.drawLine(760, 1130, 780, 1080, P(INK, stroke=5))
    else:
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(720, 1130, 780, 1230), 10, 10), P(C("ff6b9d"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(720, 1130, 780, 1230), 10, 10), P(INK, stroke=4))
        cv.drawLine(760, 1130, 780, 1080, P(INK, stroke=5))

SEPIA = [0.5, 0.42, 0.12, 0, 0.06,  0.38, 0.46, 0.1, 0, 0.03,  0.27, 0.32, 0.22, 0, 0,  0, 0, 0, 1, 0]
def flashback(cv, t):
    mode = 1 if FB1[0] <= t < FB1[1] else 2
    t0 = FB1[0] if mode == 1 else FB2[0]
    cv.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(SEPIA)))
    zz = 1.1 + 0.05 * (t - t0)
    cv.save(); cv.translate(540, 1000); cv.scale(zz, zz); cv.translate(-540, -1060)
    draw_diner(cv, t)
    if mode == 1:
        chomp = math.sin(t * 16)
        g = dict(handL=(110, -90 + 8 * chomp), handR=(-110, -90 + 8 * chomp), look=(1.0, 0.0), eyes="happy", mouth="o", brows=(16, 16), grass="mouth", rise=0, tilt=4 * chomp)
        h = dict(handL=CLASP_L, handR=CLASP_R, look=(-1.0, 0.0), eyes="happy", mouth="smile", brows=(18, 18), rise=0, tilt=8)
        MV.draw_person(cv, t, g, FXG, "guy"); MV.draw_person(cv, t, h, FXH, "girl")
        diner_table(cv, t, 1)
        burger(cv, FXG + 10, MV.SEAT - 18 - 330 + 6 * chomp, 0.9 + 0.04 * chomp)
        for hh in hands_world(FXG, g, False): cv.drawCircle(hh[0], hh[1], 16, P(WHITE)); cv.drawCircle(hh[0], hh[1], 16, P(INK, stroke=5))
        if (t * 3) % 1 < 0.6: text(cv, "NOM NOM", FXG - 40, 780, 56, C("141414"), tf=TF_BLACK)
        hearts(cv, t, t0, t0 + 9, FXH, 760)
    else:
        h = dict(handL=(60, 60), handR=(-60, 60), look=(-1.0, -0.3), eyes="n", mouth="smile", brows=(12, 12), rise=0, tilt=-4)
        MV.draw_person(cv, t, h, FXH, "girl")
        diner_table(cv, t, 2)
        sx_ = lerp(220, 430, ss(t0, t0 + 0.5, t))
        g = dict(handL=(100, 80), handR=(-100, 80), look=(1.0, 0.0), eyes="n", mouth="smile", brows=(14, 14), grass="mouth", rise=1.0, walk=t * 9 if t < t0 + 0.5 else None, tilt=4)
        MV.draw_person(cv, t, g, sx_, "guy")
        a, b = hands_world(sx_, g, False); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(mx - 130, my - 6, mx + 130, my + 14), 6, 6), P(C("6b4a2a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(mx - 130, my - 6, mx + 130, my + 14), 6, 6), P(INK, stroke=4))
        burger(cv, mx - 50, my - 50, 0.6); fries(cv, mx + 60, my - 30, 0.55)
        for hh in (a, b): cv.drawCircle(hh[0], hh[1], 16, P(WHITE)); cv.drawCircle(hh[0], hh[1], 16, P(INK, stroke=5))
        if t > t0 + 0.4: bubble(cv, t, t0 + 0.4, FB2[1], "IS THIS SEAT TAKEN?", 770, 700, col="ffffff", size=38, rot=4)
    cv.restore()
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1150, [C("000000", 0), C("3a2208", 0.65)], [0.5, 1])))
    for j in range(30):
        x = (j * 397 + int(t * 997)) % W; y = (j * 211 + int(t * 613)) % H
        cv.drawPoint(x, y, P(C("ffffff", 0.35), stroke=3))
    if int(t * 24) % 5 == 0: cv.drawLine((t * 777) % W, 0, (t * 777) % W, H, P(C("ffffff", 0.15), stroke=2))
    chip(cv, 540, 486, "FLASHBACK: FIRST DATE" if mode == 1 else "WHAT ACTUALLY HAPPENED", a=1, col="141414", fg="ffd23f", size=48)

# ---------------------------------------------------------------- HUD
def keyed(K, t):
    v = K[0][1]
    for (c, d) in K[1:]:
        if t >= c - 0.35: v = lerp(v, d, ss(c - 0.35, c, t))
    return v
def romance(t):
    return keyed([(0, 0.0), (S(5) + 0.4, 1.0), (S(9), 0.6), (S(10), 0.4), (STARE[0] + 0.3, 0.25), (S(17), 0.12), (S(20), 0.05), (S(22) + 0.6, 0.0),
                  (S(26) + 0.5, 0.6), (HOPE[0] + 0.4, 0.85), (S(28) + 1.6, 0.0)], t)
def food(t):
    return keyed([(0, 0.0), (S(7), 0.35), (S(9), 0.7), (S(11) + 0.6, 1.0)], t)
def hud(cv, t):
    if not (S(0) <= t < BLACK) or in_fb(t): return
    al = min(1, (t - S(0)) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    for (cx, label, lv, col) in ((345, "ROMANCE REMEMBERED", romance(t), None), (735, "FOOD REMEMBERED", food(t), "f39c12")):
        text(cv, label, cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        c2 = col or ("ff4f7b" if lv > 0.6 else ("f39c12" if lv > 0.3 else "e8262a"))
        if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, GX + 40, 1000)
def H_CU(t, z=1.85): return (z, girl_x(t) - 30, 1000 - 200 * girl_rise(t))
TWO = (1.15, 540, 1060)
def camera(t):
    if t < SIT[1]:
        if S(1) <= t < E(1): return G_CU(t, 1.9)
        return (1.15, lerp(560, 600, ss(0, SIT[0], t)), 1030)
    if STARE[0] <= t < S(14): return H_CU(t, lerp(1.9, 2.5, ss(STARE[0], S(14), t)))
    if HOPE[0] <= t < S(28): return G_CU(t, lerp(1.8, 2.3, ss(HOPE[0], S(28), t)))
    if PICK[0] <= t < S(29): return H_CU(t, lerp(1.8, 2.2, ss(PICK[0], S(29), t)))
    if S(29) <= t: return (lerp(1.5, 1.25, ss(S(29), S(29) + 0.5, t)), 540, 1000)
    shots = [(3, G_CU), (4, H_CU), (5, lambda t: G_CU(t, 2.1)), (6, lambda t: H_CU(t, 1.8)), (7, G_CU), (8, H_CU), (9, lambda t: G_CU(t, 2.1)),
             (10, lambda t: H_CU(t, 2.3)), (11, G_CU), (12, H_CU), (13, G_CU), (14, lambda t: G_CU(t, 2.0)), (15, H_CU), (16, G_CU), (17, H_CU),
             (18, G_CU), (19, H_CU), (20, lambda t: G_CU(t, 2.2)), (21, H_CU), (22, G_CU), (23, lambda t: TWO), (24, G_CU), (25, lambda t: H_CU(t, 2.1)),
             (26, G_CU), (27, H_CU), (28, lambda t: G_CU(t, 2.0))]
    cur = (3, G_CU)
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    if FOLD[0] <= t < S(23): return TWO
    c = c(t)
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return (c[0] * (1 + 0.05 * q), c[1], c[2])

def shake(t):
    for a, amt in ((S(10), 16), (S(24), 8), (S(29) + 0.4, 6)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"IDEA!": "y"}, 1: {"WORRIED?": "y"}, 2: {"RECREATE": "y", "FIRST": "y", "DATE!": "y"}, 3: {"AMAZING!": "y"}, 4: {"REALLY?": "y"},
      5: {"EVERYTHING!": "y"}, 6: {"WHERE": "y"}, 7: {"RESTAURANT!": "y"}, 8: {"WHICH": "y"}, 9: {"FOOD!": "y"}, 10: {"DANIEL!": "b"},
      11: {"DOUBLE": "y", "CHEESEBURGER.": "y"}, 12: {"WEAR?": "y"}, 13: {"CLOTHES.": "b"}, 14: {"BEAUTIFUL": "y", "OBVIOUSLY.": "y"},
      15: {"FIRST": "y", "THING": "y"}, 16: {"BEAUTIFUL.": "y"}, 17: {"NO.": "b", "TAKEN.": "y"}, 18: {"ROMANTIC": "y"}, 19: {"TALK": "y"},
      20: {"FOOD.": "b"}, 21: {"DREAMS": "y", "FUTURE!": "y"}, 22: {"DESSERT.": "y"}, 23: {"NOTHING": "b", "ROMANTIC?": "y"}, 24: {"NOT": "y", "TRUE!": "y"},
      25: {"PROVE": "b", "IT.": "b"}, 26: {"FELL": "y", "LOVE": "y"}, 27: {"WHEN?": "y"}, 28: {"FRIES.": "b"}, 29: {"ONE!": "y"}}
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

def pillow_pos(t, gs):
    if not gs.get("pillow"): return None
    a, b = hands_world(HS, gs, True)
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 20 - 50 * ss(S(29), S(29) + 0.4, t))

def render_frame(cv, t):
    if in_fb(t):
        flashback(cv, t); draw_top(cv, t); draw_caption(cv, t); return
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t); draw_couch(cv)
    us = guy_state(t); gs = girl_state(t); gx = girl_x(t)
    pp = pillow_pos(t, gs)
    if pp is None: pillow(cv, *PILLOW_HOME, rot=10)
    MV.draw_person(cv, t, us, GX, "guy")
    MV.draw_person(cv, t, gs, gx, "girl")
    couch_front(cv)
    if gs.get("photo"):
        a, b = hands_world(gx, gs, True); polaroid(cv, t, b[0], b[1] - 60, rot=-8 + 3 * math.sin(t * 3), s=0.85)
        for h in (a, b): cv.drawCircle(h[0], h[1], 16, P(WHITE)); cv.drawCircle(h[0], h[1], 16, P(INK, stroke=5))
    if pp is not None:
        pillow(cv, pp[0], pp[1], rot=-8 + 5 * math.sin(t * 6) * (t > S(29) + 0.4), s=1.05)
        for h in hands_world(gx, gs, True): cv.drawCircle(h[0], h[1], 16, P(WHITE)); cv.drawCircle(h[0], h[1], 16, P(INK, stroke=5))
    hearts(cv, t, S(2), E(2) + 0.6, gx, 700)
    hearts(cv, t, HOPE[0] - 0.4, S(28) + 0.3, HS, 760)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("2a1030", 0.3)], [0.6, 1])))
    if HOPE[0] <= t < S(28): cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 900, [C("ff6b9d", 0), C("ff6b9d", 0.25)], [0.5, 1])))
    draw_top(cv, t)
    hud(cv, t)
    thought(cv, t, E(7) + 0.1, E(9) + 0.3, "both")
    thought(cv, t, S(13), E(13) + 0.6, "clothes")
    thought(cv, t, S(20), S(21), "burger")
    thought(cv, t, S(22) + 0.7, FOLD[1], "sundae")
    thought(cv, t, S(28) + 0.9, PICK[0] + 0.5, "fries")
    tag(cv, t, S(5) + 0.4, E(5) + 0.5, "CONFIDENCE: 1000%", 486, col="23a455", fg="ffffff", size=50)
    tag(cv, t, S(6) + 0.1, E(6) + 0.3, "THE MEMORY TEST: ROUND 1", 486, col="141414", fg="ffd23f", size=46)
    tag(cv, t, E(7) + 0.1, E(9) + 0.3, "SEARCHING MEMORY...", 486, col="3a7bd5", fg="ffffff", size=48)
    if S(13) + 0.3 <= t < S(14): stamp(cv, t, S(13) + 0.3, "TECHNICALLY CORRECT", 540, 1200, col="3a7bd5", size=54, rot=-6)
    tag(cv, t, S(15) + 0.1, E(15) + 0.3, "ROUND 2", 486, col="141414", fg="ffd23f", size=52)
    if S(17) <= t < E(17): stamp(cv, t, S(17), "WRONG!", 540, 1200, col="e8262a", size=72, rot=-8)
    tag(cv, t, S(18) + 0.2, E(18) + 0.3, "SMOOTH RECOVERY?", 486, col="ffd23f", size=50)
    if S(20) + 0.2 <= t < S(21): stamp(cv, t, S(20) + 0.2, "FOOD.", 760, 1180, col="f39c12", size=72, rot=8)
    tag(cv, t, S(22) + 0.7, FOLD[1], "ROMANCE LEVEL: 0", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, S(23) + 0.1, E(25) + 0.3, "FINAL QUESTION", 486, col="8a3aff", fg="ffffff", size=50)
    tag(cv, t, HOPE[0], S(28), "AWW... HERE IT COMES", 486, col="ff6b9d", fg="ffffff", size=48)
    if E(28) - 0.6 <= t < PICK[0] + 0.8: stamp(cv, t, E(28) - 0.6, "FRIES?!", 760, 1200, col="e8262a", size=72, rot=8)
    tag(cv, t, PICK[0] + 0.3, S(29) + 0.2, "*SLOWLY GRABS PILLOW*", 486, col="141414", fg="ffffff", size=46)
    tag(cv, t, E(29) + 0.1, BLACK, "TRUE LOVE: THE FRIES", 486, col="ffd23f", size=54)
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

TOP = ["Recreating our first date…", "\"I REMEMBER EVERYTHING!\""]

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
