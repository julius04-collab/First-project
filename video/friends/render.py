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
PDOWN = (E(6) + 0.05, S(7))
CARD_J = (S(8) + 0.5, E(8) + 0.1)
CARD_E = (S(10) + 0.9, E(10) + 0.1)
CARD_R1 = (S(14) - 0.05, E(14) + 0.45)
CARD_R2 = (S(15) + 0.5, E(15) + 0.2)
FOLDP = (E(15) + 0.2, S(16))
TYPEP = (E(25) + 0.05, S(26))
DRAMA = (E(27) + 0.05, S(28))
BLACK = TOTAL - 0.35
ANGRY = (11, 18, 20, 22, 28)
PHONE_ARM = (CX0 + 5, 1140)

def hands_world(x, st, girl):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])
def in_card(t): return any(a <= t < b for a, b in (CARD_J, CARD_E, CARD_R1, CARD_R2))

PL, PR = (60, 70), (-60, 70)
UP_L, UP_R = (-130, -150), (130, -150)
SHRUG_L, SHRUG_R = (-120, -30), (120, -30)
FIN_R = (40, -190)
def guy_state(t):
    st = dict(handL=PL, handR=PR, lphone=True, look=(0.3, 0.9), brows=(10, 10), mouth="smile", grass="mouth", tilt=-4, rise=0.0, eyes="n", lean=4)
    st["blink"] = (t % 3.7) < 0.1
    if t < PDOWN[0]:
        if S(1) <= t < E(1) + 0.2: st.update(look=(0.7, 0.4))
        if S(3) <= t < E(3): st.update(look=(1.0, 0.0), brows=(16, 16), mouth="o")
        if S(5) <= t < PDOWN[0]: st.update(look=(1.0, 0.0), brows=(-6, 20), mouth="flat", lean=0)
    if PDOWN[0] <= t < S(7):
        k = ss(*PDOWN, t)
        st.update(lphone=False, handL=lerp2(PL, (-110, 80), k), handR=PR, look=(lerp(0.3, 1.0, k), 0.0), lean=0, mouth="smile")
    if S(7) <= t < S(16):
        st.update(lphone=False, handL=(60, 150), handR=(-40, 150), look=(1.0, 0.0), lean=0, tilt=0, eyes="happy", mouth="grin", brows=(14, 14))
        if S(7) <= t < E(7): st.update(handL=(80 + 6 * math.sin(t * 30), 30), handR=(-80 - 6 * math.sin(t * 30), 30), eyes="n", mouth="smirk")   # rubs hands
        if S(8) <= t < E(8) or S(10) <= t < E(10): st.update(handR=FIN_R, look=(0.6, -0.3))
        if S(9) <= t < E(9): st.update(eyes="n", mouth="smile", brows=(16, 16))
        if S(11) <= t < E(11) + 0.2: st.update(eyes="wide", mouth="o", brows=(24, 24))
        if S(12) <= t < E(12) + 0.2: st.update(handL=SHRUG_L, handR=SHRUG_R, eyes="n", mouth="grin")
        if S(13) <= t < S(14): st.update(eyes="n", mouth="smile", look=(0.6, -0.4))
        if S(14) <= t < S(15): st.update(eyes="happy", mouth="smile")
        if S(15) <= t < E(15): st.update(handL=(-150, -60), handR=(150, -60), eyes="happy", mouth="grin")              # "THIS much food"
        if FOLDP[0] <= t: st.update(eyes="n", mouth="smile", brows=(12, 12))
    if S(16) <= t < S(23):
        st.update(lphone=False, handL=(60, 150), handR=(-40, 150), look=(1.0, 0.0), lean=0, tilt=0, eyes="n", mouth="flat", brows=(14, 14))
        if S(17) <= t < E(17) + 0.2: st.update(handL=UP_L, handR=UP_R, eyes="wide", mouth="o", brows=(24, 24))
        if S(18) <= t < E(18): st.update(eyes="wide", brows=(20, 20), sweat=True)
        if S(19) <= t < E(19) + 0.3: st.update(handR=FIN_R, eyes="squint", mouth="smirk", brows=(-6, 20), tilt=6)
        if S(20) <= t < E(20): st.update(eyes="wide", mouth="flat", brows=(20, 20))
        if S(21) <= t < E(21): st.update(handL=SHRUG_L, handR=SHRUG_R, eyes="n", mouth="o", brows=(-6, 22))
        if S(22) <= t: st.update(eyes="wide", mouth="flat", brows=(24, 24), sweat=True)
    if S(23) <= t:
        st.update(lphone=False, handL=(60, 150), handR=(-40, 150), look=(1.0, 0.0), lean=0, tilt=0, eyes="wide", mouth="flat", brows=(22, 22), sweat=t > S(24))
        if S(24) <= t < E(24) + 0.2: st.update(handL=SHRUG_L, handR=SHRUG_R, mouth="o")
        if S(25) <= t: st.update(look=(0.9, 0.4))
        if S(26) <= t < E(26) + 0.2: st.update(handL=(70, 20), handR=(-70, 20), mouth="o", brows=(28, 28), look=(1.0, 0.0))   # pleading
        if DRAMA[0] <= t: st.update(eyes="wide", mouth="flat", brows=(30, 30), look=(1.0, 0.0), handL=(70, 20), handR=(-70, 20))
        if S(28) <= t: st.update(look=(0.0, 0.0), eyes="wide", mouth="o", brows=(30, 30), handL=(30, -170), handR=(-30, -170), tilt=0)   # terrified, to camera
    st["amp"] = amp("G", t)
    return st

FOLD_L, FOLD_R = (150, 60), (-150, 60)
CLASP_L, CLASP_R = (70, 20), (-70, 20)
POINT_L = (-190, -70)
def girl_state(t):
    st = dict(handL=CLASP_L, handR=CLASP_R, look=(-1.0, 0.0), brows=(14, 14), mouth="smile", tilt=4, rise=0.0, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if t < S(7):
        if S(4) <= t < E(4) + 0.3 or S(6) <= t < S(7): st.update(eyes="happy", mouth="grin", brows=(20, 20), tilt=10)   # sweet promise
    if S(7) <= t < FOLDP[0]:
        st.update(handL=(60, 60), handR=(-60, 60), eyes="n", mouth="smile", brows=(10, 10), tilt=0)
        if S(8) <= t: st.update(mouth="flat", brows=(4, 10))
        if S(9) <= t < E(9) + 0.2: st.update(mouth="o", brows=(-24, -10), tilt=-6)
        if E(9) + 0.2 <= t: st.update(eyes="squint", mouth="flat", brows=(-16, -16))
        if S(11) <= t < E(11) + 0.2: st.update(eyes="n", mouth="o", brows=(-30, -30), handL=(-120, -120), handR=(130, -150))
        if S(13) <= t < E(13): st.update(eyes="squint", mouth="flat", brows=(-14, -4))
        if S(14) <= t < E(14) + 0.5: st.update(eyes="happy", mouth="grin", brows=(16, 16), tilt=8)                     # smiles
        if S(15) <= t: st.update(eyes="n", mouth="flat", brows=(lerp(10, -26, ss(S(15) + 0.6, E(15), t)),) * 2, tilt=0)
    if FOLDP[0] <= t < S(23):
        k = ss(*FOLDP, t)
        st.update(handL=lerp2((60, 60), FOLD_L, k), handR=lerp2((-60, 60), FOLD_R, k), eyes="squint", mouth="flat", brows=(-26, -26), tilt=-4)
        if S(16) <= t: st.update(handL=FOLD_L, handR=FOLD_R)
        for i in (18, 20):
            if S(i) <= t < E(i): st.update(handL=POINT_L, handR=(-60, 60), eyes="n", mouth="o", brows=(-30, -30))
        if S(22) <= t < E(22): st.update(handL=(-130, -150), handR=(130, -150), eyes="n", mouth="o", brows=(-30, -30), tilt=-6)
        if E(22) <= t: st.update(handL=FOLD_L, handR=FOLD_R)
    if S(23) <= t:
        k = ss(S(23), S(23) + 0.6, t)
        st.update(handL=PL, handR=PR, lphone=k > 0.4, look=(-1.0, 0.0), eyes="squint", mouth="smirk", brows=(-14, 10), tilt=-6, lean=0)
        if S(25) <= t: st.update(look=(-0.3, 0.9), eyes="happy", mouth="smirk", lean=4, tilt=0)
        if S(27) <= t: st.update(look=(-1.0, 0.0), eyes="squint", mouth="smirk", brows=(-16, 12), tilt=-8, lean=0)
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
        if -52 < y0 < 40: cv.drawRect(skia.Rect(-28, y0, 28, y0 + 26), P(C(["ffb3c7", "9ad8ff", "ffe08a"][j % 3])))
    cv.restore()

FR = {"J": ("JESSICA", "e8553a", "ff8a65", "long"), "E": ("EMILY", "3a7bd5", "b39ddb", "bob"), "R": ("RACHEL", "5a3a22", "7fd18b", "puffs")}
def friend(cv, x, y, s, key, mouth="smile", cheeks=False, eyes="n"):
    _, hair, dress, style = FR[key]
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    if style == "long":
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-112, -100, 112, 150), 60, 60), P(C(hair))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-112, -100, 112, 150), 60, 60), P(INK, stroke=6))
    cv.drawPath(poly([(-70, 110), (70, 110), (110, 300), (-110, 300)]), P(C(dress))); cv.drawPath(poly([(-70, 110), (70, 110), (110, 300), (-110, 300)]), P(INK, stroke=6))
    cv.drawRect(skia.Rect(-10, 80, 10, 112), P(C("ffffff"))); cv.drawRect(skia.Rect(-10, 80, 10, 112), P(INK, stroke=4))
    if style == "puffs":
        for k in (-1, 1): cv.drawCircle(k * 96, -84, 46, P(C(hair))); cv.drawCircle(k * 96, -84, 46, P(INK, stroke=6))
    r = 98 * (1.1 if cheeks else 1.0)
    cv.drawOval(skia.Rect(-r, -98, r, 98), P(C("ffffff"))); cv.drawOval(skia.Rect(-r, -98, r, 98), P(INK, stroke=7))
    hp = skia.Path(); hp.addArc(skia.Rect(-102, -104, 102, 90), 180, 180); hp.close()
    if style == "bob":
        cv.drawPath(poly([(-108, 40), (-108, -40), (-60, -100), (60, -100), (108, -40), (108, 40), (80, 40), (70, -30), (-70, -30), (-80, 40)]), P(C(hair)))
        cv.drawPath(poly([(-108, 40), (-108, -40), (-60, -100), (60, -100), (108, -40), (108, 40), (80, 40), (70, -30), (-70, -30), (-80, 40)]), P(INK, stroke=6))
    else:
        cv.save(); cv.clipPath(hp); cv.drawRect(skia.Rect(-110, -110, 110, -36), P(C(hair))); cv.restore()
        cv.drawLine(-96, -36, 96, -36, P(INK, stroke=5))
    for k in (-1, 1):
        if eyes == "happy":
            ap = skia.Path(); ap.addArc(skia.Rect(k * 38 - 16, -6, k * 38 + 16, 20), 200, 140); cv.drawPath(ap, P(INK, stroke=7))
        else: cv.drawOval(skia.Rect(k * 38 - 11, -10, k * 38 + 11, 18), P(INK))
        cv.drawOval(skia.Rect(k * 62 - 16, 26, k * 62 + 16, 40), P(C("ff9eb5", 0.8)))
    if mouth == "open": cv.drawOval(skia.Rect(-26, 36, 26, 74), P(C("6b1a1a"))); cv.drawOval(skia.Rect(-26, 36, 26, 74), P(INK, stroke=5))
    elif mouth == "full": cv.drawLine(-30, 52, 30, 52, P(INK, stroke=6))
    else:
        mp = skia.Path(); mp.addArc(skia.Rect(-30, 20, 30, 64), 20, 140); cv.drawPath(mp, P(INK, stroke=6))
    cv.restore()

def sandwich(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    for (yy, col, h) in ((30, "e8b86a", 30), (16, "4cc35a", 14), (2, "e8434a", 14), (-12, "ffcf3f", 14), (-40, "e8b86a", 30)):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-80, yy, 80, yy + h), 10, 10), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-80, yy, 80, yy + h), 10, 10), P(INK, stroke=4))
    cv.restore()

def card(cv, t, rng_, key, phase=0):
    a0, a1 = rng_
    k = ss(a0, a0 + 0.18, t)
    name, hair, dress, _ = FR[key]
    bgc = {"J": ("ffd9cf", "ffb3a1"), "E": ("dbe6ff", "b9ccff"), "R": ("dff5e2", "bfe9c6") if phase == 0 else ("e3f2ff", "c5e2ff")}[key]
    cv.save(); cv.translate((1 - k) * W, 0)
    cv.drawRect(skia.Rect(0, 0, W, H), P(C(bgc[0])))
    for j in range(14):
        a_ = j / 14 * 2 * math.pi + t * 0.3
        cv.drawPath(poly([(540, 980), (540 + 1600 * math.cos(a_), 980 + 1600 * math.sin(a_)), (540 + 1600 * math.cos(a_ + 0.2), 980 + 1600 * math.sin(a_ + 0.2))]), P(C(bgc[1])))
    q = t - a0
    if key == "J":
        friend(cv, 540, 930, 1.6, "J", mouth="open" if (t * 7) % 1 < 0.5 else "smile")
        for j, w in enumerate(("blah", "and THEN", "so like", "literally", "blah blah", "omg", "anyway")):
            if q > 0.2 + 0.22 * j:
                px, py = (150, 300 + 0)[0] if False else (170 + (j % 2) * 740, 560 + j * 70)
                chip(cv, px, py, w, a=1, col="ffffff", fg="141414", size=34)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(270, 570, 810, 670), 20, 20), P(C("141414")))
        text(cv, f"WORD METER: ${q * 37.4:,.2f}", 540, 638, 44, C("6cff8a"), tf=TF_BLACK)
        if q > 1.2: stamp(cv, t, a0 + 1.2, "PAID PER WORD", 540, 1660, col="e8262a", size=64, rot=-6)
    elif key == "E":
        friend(cv, 540, 930, 1.6, "E", mouth="open" if (t * 6) % 1 < 0.5 else "smile")
        for j in range(8):
            ph = (t * 0.7 + j / 8) % 1
            nx = 540 + 380 * math.cos(j * 0.8 + t); ny = 900 - 300 * ph
            text(cv, ["♪", "♫", "la la", "hm hm"][j % 4], nx, ny, 60, C("3a7bd5", 1 - ph), tf=TF_BLACK)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(250, 570, 830, 670), 20, 20), P(C("141414")))
        text(cv, "SILENCE DETECTED: 0.0s", 540, 638, 44, C("ff6b6b"), tf=TF_BLACK)
        if q > 1.0: stamp(cv, t, a0 + 1.0, "ALLERGIC TO SILENCE", 540, 1660, col="3a7bd5", size=58, rot=6)
    elif key == "R" and phase == 0:
        friend(cv, 540, 930, 1.6, "R", mouth="smile", eyes="happy")
        hp = skia.Path(); hp.addOval(skia.Rect(400, 620, 680, 680)); cv.drawPath(hp, P(C("ffd23f"), stroke=12))
        for j in range(5):
            hx = 540 + 330 * math.cos(j * 1.3 + t * 0.8); hy = 900 + 260 * math.sin(j * 1.7 + t)
            hq = skia.Path(); hq.moveTo(hx, hy + 22); hq.cubicTo(hx - 44, hy - 10, hx - 22, hy - 42, hx, hy - 18); hq.cubicTo(hx + 22, hy - 42, hx + 44, hy - 10, hx, hy + 22)
            cv.drawPath(hq, P(C("ff4f7b")))
        if q > 0.4: stamp(cv, t, a0 + 0.4, "NICE: VERIFIED", 540, 1660, col="23a455", size=64, rot=-5)
    else:
        friend(cv, 540, 930, 1.6, "R", mouth="full", cheeks=True, eyes="happy")
        sandwich(cv, 540 + 150, 1030 + 8 * math.sin(t * 10), 1.4)
        for (fx, fy) in ((230, 1250), (850, 1260), (300, 640), (820, 620)):
            cv.drawCircle(fx, fy + 6 * math.sin(t * 4 + fx), 40, P(C("e8a54c"))); cv.drawCircle(fx, fy + 6 * math.sin(t * 4 + fx), 40, P(INK, stroke=5))
        for j in range(26):
            sx = (j * 173 + 40) % W; sy = (j * 97 + t * 160) % H
            cv.drawCircle(sx, sy, 6, P(C("ffffff", 0.9)))
        if q > 0.6: stamp(cv, t, a0 + 0.6, "WINTER PREP MODE", 540, 1660, col="1e6fd9", size=54, rot=5)
    chip(cv, 540, 486, f"FRIEND #{'JER'.index(key) + 1}: {name}", a=1, col="141414", fg="ffd23f", size=52)
    cv.restore()

def review(cv, t, t0, t1, rejected=False):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(540, 1060); cv.rotate(-3); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-330, -250, 330, 260), 20, 20), P(C("000000", 0.35), blur=12))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-330, -250, 330, 260), 20, 20), P(C("b9773f"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-330, -250, 330, 260), 20, 20), P(INK, stroke=6))
    cv.drawRect(skia.Rect(-300, -210, 300, 240), P(C("ffffff"))); cv.drawRect(skia.Rect(-300, -210, 300, 240), P(INK, stroke=4))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-90, -270, 90, -220), 10, 10), P(C("a0a0a8"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-90, -270, 90, -220), 10, 10), P(INK, stroke=4))
    text(cv, "FRIEND PERFORMANCE REVIEW", 0, -160, 34, C("141414"), tf=TF_BLACK)
    text(cv, "Reviewer: Daniel (unpaid)", 0, -118, 24, C("777777"), tf=TF_B)
    for j, (nm, st_, note) in enumerate((("JESSICA", 2, "too many words"), ("EMILY", 2, "fears silence"), ("RACHEL", 4, "nice. hungry."))):
        y = -50 + j * 90
        if t > t0 + 0.3 + 0.25 * j:
            text(cv, nm, -200, y, 32, C("141414"), tf=TF_BLACK)
            for s_ in range(5): text(cv, "★", -40 + s_ * 40, y + 2, 40, C("f2b400" if s_ < st_ else "dddddd"), tf=TF_BLACK)
            text(cv, note, 160, y + 36, 22, C("555555"), tf=TF_B)
    cv.restore(); cv.restore()
    if rejected and t > t0 + 0.8: stamp(cv, t, t0 + 0.8, "NOBODY ASKED", 560, 1080, col="e8262a", size=72, rot=-12)

CHAT = [(0.3, "S", "Be honest. What do you guys think of Daniel?"), (1.3, "M", "how much time do you have"), (2.1, "T", "lol where do I even start")]
def group_chat(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(800, 1180); cv.rotate(3); cv.scale(0.7 * k, 0.7 * k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-250, -280, 250, 280), 36, 36)
    cv.drawRRect(r, P(C("000000", 0.35), blur=12)); cv.drawRRect(r, P(C("1c1c24"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-232, -262, 232, 262), 26, 26), P(C("f5f7ff")))
    cv.drawRect(skia.Rect(-232, -262, 232, -180), P(C("ff6b9d")))
    text(cv, "HONEST OPINIONS: DANIEL", 0, -222, 28, C("ffffff"), tf=TF_BLACK)
    text(cv, "Sophia, Mike, Tom, Jessica", 0, -192, 20, C("ffffff"), tf=TF_B)
    y = -150
    for (dt, who, msg) in CHAT:
        if t < t0 + dt: break
        me = who == "S"
        words, lines, cur = msg.split(" "), [], ""
        for w in words:
            if len(cur) + len(w) > 20: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        lines.append(cur); h = 34 * len(lines) + 20
        x0, x1 = (-60, 220) if me else (-220, 80)
        if me: x0 = -120
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y, x1, y + h), 18, 18), P(C("ff6b9d" if me else "e3e6ee")))
        if not me: text(cv, {"M": "Mike", "T": "Tom"}[who], x0 + 40, y - 6, 18, C("666666"), tf=TF_B)
        for j, ln in enumerate(lines): text(cv, ln, (x0 + x1) / 2, y + 36 + j * 34, 26, C("ffffff" if me else "141414"), tf=TF_B)
        y += h + 26
    if t >= S(27) + 1.2:
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-220, y, 60, y + 60), 18, 18), P(C("ffe3e3")))
        text(cv, "Jessica", -180, y - 6, 18, C("e8262a"), tf=TF_B)
        for j in range(3): cv.drawCircle(-160 + j * 30, y + 30 - 6 * max(0, math.sin(t * 8 - j)), 9, P(C("e8262a")))
        text(cv, "is typing...", -10, y + 40, 22, C("e8262a"), tf=TF_B)
    cv.restore(); cv.restore()

def sparkles(cv, t, t0, t1, x, y):
    if not (t0 <= t < t1): return
    for j in range(7):
        ph = ((t - t0) * 0.8 + j / 7) % 1
        sx = x + 150 * math.cos(j * 2.4 + t); sy = y + 120 * math.sin(j * 1.7 + t * 1.3)
        s = 14 * math.sin(math.pi * ph)
        cv.drawPath(poly([(sx, sy - 2 * s), (sx + s * 0.5, sy - s * 0.5), (sx + 2 * s, sy), (sx + s * 0.5, sy + s * 0.5), (sx, sy + 2 * s), (sx - s * 0.5, sy + s * 0.5), (sx - 2 * s, sy), (sx - s * 0.5, sy - s * 0.5)]), P(C("ffd23f")))

# ---------------------------------------------------------------- set: brick loft, sunny afternoon
def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1590), P(C("d9d0c4")))
    for row, y in enumerate(range(0, 1590, 46)):
        off = 0 if row % 2 else 60
        for x in range(-120 + off, W, 120):
            v = ((x * 7 + y * 13) % 5) / 40
            cv.drawRect(skia.Rect(x + 4, y + 4, x + 116, y + 42), P(C(["b5573d", "c0624a", "a94f37"][(x // 120 + row) % 3])))
    # arched window
    win = skia.Path(); win.moveTo(560, 900); win.lineTo(560, 620); win.arcTo(skia.Rect(560, 470, 900, 790), 180, 180, False); win.lineTo(900, 900); win.close()
    cv.drawPath(win, P(C("ffffff")))
    cv.save(); cv.translate(0, 0); inner = skia.Path(); inner.moveTo(576, 884); inner.lineTo(576, 630); inner.arcTo(skia.Rect(576, 486, 884, 774), 180, 180, False); inner.lineTo(884, 884); inner.close()
    cv.clipPath(inner); cv.drawRect(skia.Rect(560, 470, 900, 900), P(0, shader=lin(0, 486, 0, 884, [C("8fd3ff"), C("e6f6ff")])))
    for (x, y, r) in ((640, 600, 24), (668, 590, 30), (700, 602, 22)): cv.drawCircle(x + 20 * math.sin(t * 0.3), y, r, P(C("ffffff")))
    cv.drawCircle(820, 580, 34, P(C("ffe066")))
    cv.drawRect(skia.Rect(576, 800, 884, 884), P(C("7ab5d8")))
    cv.restore()
    cv.drawLine(730, 486, 730, 884, P(C("ffffff"), stroke=10)); cv.drawLine(576, 700, 884, 700, P(C("ffffff"), stroke=10))
    cv.drawPath(win, P(INK, stroke=7))
    cv.drawPath(poly([(900, 900), (1080, 1090), (1080, 1500), (900, 1300)]), P(C("fff3c4", 0.35)))
    # framed photo: sophia + 3 friends
    cv.drawRect(skia.Rect(130, 540, 450, 760), P(C("2b2b38"))); cv.drawRect(skia.Rect(148, 558, 432, 742), P(C("fff3e0")))
    for j, (col, dcol) in enumerate((("2b1b12", "ffcf3f"), ("e8553a", "ff8a65"), ("3a7bd5", "b39ddb"), ("5a3a22", "7fd18b"))):
        hx = 190 + j * 66
        cv.drawCircle(hx, 630, 24, P(C("ffffff"))); cv.drawCircle(hx, 630, 24, P(INK, stroke=3))
        cv.drawRect(skia.Rect(hx - 24, 604, hx + 24, 616), P(C(col)))
        cv.drawRect(skia.Rect(hx - 22, 656, hx + 22, 742), P(C(dcol)))
    text(cv, "GIRLS' TRIP", 290, 590, 24, C("e8262a"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(130, 540, 450, 760), P(INK, stroke=6))
    # hanging plant
    cv.drawLine(1000, 0, 1000, 560, P(INK, stroke=4))
    cv.drawPath(poly([(950, 560), (1050, 560), (1035, 640), (965, 640)]), P(C("f0f0f0"))); cv.drawPath(poly([(950, 560), (1050, 560), (1035, 640), (965, 640)]), P(INK, stroke=5))
    for j in range(6):
        vx = 960 + j * 16; L_ = 120 + 50 * (j % 3)
        cv.drawLine(vx, 640, vx + 10 * math.sin(t + j), 640 + L_, P(C("3fa65a"), stroke=6))
        cv.drawCircle(vx + 10 * math.sin(t + j), 640 + L_, 12, P(C("3fa65a")))
    cv.drawRect(skia.Rect(0, 1590, W, H), P(C("c8a27a")))
    for i in range(6): cv.drawLine(0, 1630 + i * 56, W, 1630 + i * 56, P(C("b58f68"), stroke=4))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(60, 1660, 1020, 1880), 90, 90), P(C("2b2b38"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(60, 1660, 1020, 1880), 90, 90), P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(110, 1690, 970, 1850), 70, 70), P(C("e8e0d0"), stroke=6))

COUCH, COUCH_D, COUCH_F = "2f8f5b", "257349", "3aa56b"
def draw_couch(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.25), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 960, CX1, 1340), 70, 70)
    cv.drawRRect(r, P(C(COUCH))); cv.drawRRect(r, P(INK, stroke=7))
    for x in (CX0 + 185, CX0 + 370, CX0 + 555): cv.drawLine(x, 990, x, 1320, P(C(COUCH_D), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C(COUCH_D))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(C(COUCH))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("3a2a1a")))
    cv.save(); cv.translate(CX1 - 60, 1180); cv.rotate(10)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -60, 60, 60), 26, 26), P(C("ffb3c7"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -60, 60, 60), 26, 26), P(INK, stroke=6))
    cv.restore()

def couch_front(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C(COUCH_F))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C(COUCH_D), stroke=5))

# ---------------------------------------------------------------- HUD
def keyed(K, t):
    v = K[0][1]
    for (c, d) in K[1:]:
        if t >= c - 0.35: v = lerp(v, d, ss(c - 0.35, c, t))
    return v
def smile(t):
    return keyed([(0, 1.0), (S(8) + 1.2, 0.75), (S(9), 0.6), (S(11), 0.35), (S(14) + 0.3, 0.7), (S(15) + 1.2, 0.1), (FOLDP[1], 0.0), (S(23) + 0.4, 0.0), (S(25), 0.8), (S(27) + 0.5, 1.0)], t)
def honesty(t):
    return keyed([(0, 0.0), (S(7), 0.4), (S(8) + 0.8, 0.7), (S(10) + 0.8, 0.9), (S(15) + 0.8, 1.0)], t)
def panic(t):
    return keyed([(0, 0.0), (S(24), 0.4), (S(26), 0.7), (S(27) + 1.0, 1.0)], t)
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK) or in_card(t): return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    late = t >= S(23) + 0.4
    rows = ((345, "SOPHIA'S SMILE" if not late else "SOPHIA'S SMUGNESS", smile(t), "ff6b9d" if late else None),
            (735, "DANIEL'S HONESTY" if not late else "DANIEL'S PANIC", panic(t) if late else honesty(t), "e8262a" if late else "3a7bd5"))
    for (cx, label, lv, col) in rows:
        text(cv, label, cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        c2 = col or ("23a455" if lv > 0.6 else ("f39c12" if lv > 0.3 else "e8262a"))
        if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        lab = "TOO MUCH" if (not late and cx == 735 and lv > 0.99) else f"{int(round(lv * 100))}%"
        text(cv, lab, (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, GX + 40, 1000)
def H_CU(t, z=1.85): return (z, HS - 30, 1000)
TWO = (1.15, 540, 1060)
def camera(t):
    if t < S(1): return (lerp(1.12, 1.2, ss(0, S(1), t)), 540, 1060)
    if PDOWN[0] <= t < S(7): return G_CU(t, 1.9)
    if FOLDP[0] <= t < S(16): return H_CU(t, lerp(1.9, 2.4, ss(*FOLDP, t)))
    if DRAMA[0] <= t < S(28): return G_CU(t, lerp(1.9, 2.6, ss(*DRAMA, t)))
    if S(28) <= t: return G_CU(t, lerp(2.7, 3.0, ss(S(28), TOTAL, t)))
    shots = [(1, G_CU), (2, H_CU), (3, G_CU), (4, lambda t: H_CU(t, 2.1)), (5, G_CU), (6, lambda t: H_CU(t, 2.1)), (7, G_CU), (8, G_CU),
             (9, lambda t: H_CU(t, 2.2)), (10, G_CU), (11, lambda t: H_CU(t, 2.3)), (12, G_CU), (13, H_CU), (14, H_CU), (15, G_CU),
             (16, H_CU), (17, G_CU), (18, lambda t: H_CU(t, 2.1)), (19, G_CU), (20, lambda t: H_CU(t, 2.2)), (21, G_CU), (22, lambda t: TWO),
             (23, H_CU), (24, G_CU), (25, lambda t: H_CU(t, 2.0)), (26, G_CU), (27, lambda t: H_CU(t, 2.1))]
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
    for a, amt in ((S(11), 14), (S(18), 8), (S(20), 8), (S(22), 14), (S(28), 20)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"ASK": "y"}, 1: {"SURE.": "y"}, 2: {"HONESTLY": "y", "FRIENDS?": "y"}, 3: {"ALL": "y"}, 4: {"HONEST.": "y", "WON'T": "y", "UPSET.": "y"}, 5: {"SURE?": "y"},
      6: {"COURSE!": "y"}, 7: {"JESSICA.": "y"}, 8: {"TALKS": "y", "PAID": "b", "WORD.": "y"}, 9: {"EXCUSE": "b"}, 10: {"EMILY…": "y", "SILENCE.": "b"},
      11: {"DANIEL!": "b"}, 12: {"ASKED!": "y"}, 13: {"RACHEL?": "y"}, 14: {"NICE.": "y"}, 15: {"EATS": "y", "WINTER.": "b"}, 16: {"DON'T": "b", "FRIENDS?": "y"},
      17: {"DIDN'T": "y"}, 18: {"INSULTED": "b", "THREE": "y"}, 19: {"CONSTRUCTIVE": "y", "FEEDBACK.": "y"}, 20: {"NOBODY": "b", "CONSTRUCT": "y"},
      21: {"HONESTY!": "y"}, 22: {"YOUR": "b", "PERFORMANCE": "y", "REVIEW!": "y"}, 23: {"YOUR": "y", "FRIENDS": "y"}, 24: {"INVOLVED?": "y"},
      25: {"HONESTY,": "y"}, 26: {"GROUP": "y", "PROJECT.": "y"}, 27: {"JESSICA": "b", "TYPING.": "y"}, 28: {"JESSICA?!": "b"}}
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
    for rr, key, ph in ((CARD_J, "J", 0), (CARD_E, "E", 0), (CARD_R1, "R", 0), (CARD_R2, "R", 1)):
        if rr[0] + 0.18 <= t < rr[1]:
            card(cv, t, rr, key, ph); draw_top(cv, t); draw_caption(cv, t); return
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t); draw_couch(cv)
    us = guy_state(t); gs = girl_state(t)
    if t >= PDOWN[1]: phone_screen(cv, t, PHONE_ARM[0], PHONE_ARM[1], rot=-80, s=0.9)
    MV.draw_person(cv, t, us, GX, "guy")
    MV.draw_person(cv, t, gs, HS, "girl")
    couch_front(cv)
    for st, x, girl in ((us, GX, False), (gs, HS, True)):
        if st.get("lphone"):
            a, b = hands_world(x, st, girl); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 30
            phone_screen(cv, t, mx, my, rot=6 if girl else -6)
            for h in (a, b): cv.drawCircle(h[0], h[1], 16, P(WHITE)); cv.drawCircle(h[0], h[1], 16, P(INK, stroke=5))
    if PDOWN[0] <= t < PDOWN[1]:
        a, b = hands_world(GX, us, False); k = ss(*PDOWN, t)
        phone_screen(cv, t, lerp(a[0] + 60, PHONE_ARM[0], k), lerp(a[1] - 30, PHONE_ARM[1], k), rot=-80 * k, s=0.9)
    sparkles(cv, t, S(4), S(7), HS, 900)
    cv.restore()
    for rr in (CARD_J, CARD_E, CARD_R1, CARD_R2):
        if rr[0] <= t < rr[0] + 0.18: card(cv, t, rr, "JERR"[[CARD_J, CARD_E, CARD_R1, CARD_R2].index(rr)], 1 if rr is CARD_R2 else 0)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("3a1808", 0.25)], [0.6, 1])))
    if DRAMA[0] <= t < S(28) + 0.3: cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 900, 800, [C("000000", 0), C("000000", 0.55)], [0.4, 1])))
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, S(1), E(3) + 0.2, "DANIEL: UNSUSPECTING", 486, col="23a455", fg="ffffff", size=48)
    tag(cv, t, S(4) + 0.2, E(6) + 0.4, "*SWEET SMILE*", 486, col="ff6b9d", fg="ffffff", size=50)
    if PDOWN[0] + 0.1 <= t < S(7) + 0.4: bubble(cv, t, PDOWN[0] + 0.1, S(7) + 0.4, "*PUTS PHONE DOWN*", 540, 640, col="ffffff", size=44, rot=-5)
    tag(cv, t, S(7) + 0.2, CARD_J[0], "HONESTY MODE: ON", 486, col="3a7bd5", fg="ffffff", size=48)
    if FOLDP[0] + 0.1 <= t < S(16) + 0.2: bubble(cv, t, FOLDP[0] + 0.1, S(16) + 0.2, "*FOLDS ARMS*", 760, 640, col="ffffff", size=46, rot=6)
    tag(cv, t, S(16) + 0.1, E(17) + 0.2, "THE REGRET BEGINS", 486, col="141414", fg="ffd23f", size=50)
    review(cv, t, S(19) + 0.2, E(19) + 0.5)
    review(cv, t, S(22) + 0.6, E(22) + 0.5, rejected=True)
    tag(cv, t, S(23) + 0.4, E(23) + 0.3, "PLOT TWIST", 486, col="8a3aff", fg="ffffff", size=52)
    tag(cv, t, S(24), E(24) + 0.2, "DANIEL: NERVOUS", 486, col="f39c12", fg="ffffff", size=50)
    group_chat(cv, t, S(25) + 0.1, S(28))
    tag(cv, t, S(26) + 0.1, E(26) + 0.3, "GROUP PROJECT: STARTED", 486, col="e8262a", fg="ffffff", size=46)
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

TOP = ["When she asks about her friends…", "\"BE HONEST. I WON'T GET UPSET.\""]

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
