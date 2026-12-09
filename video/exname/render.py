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
MV = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_v", loader=None)); MV.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_s, "mia_v", "exec"), MV.__dict__)
WHITE = C("ffffff")

# ---------------------------------------------------------------- beats
GX, HX = 320.0, 760.0
ENTER = (0.0, 1.6)
SILENCE = (E(1) + 0.05, S(2))
WIDEN = (E(14) + 0.05, S(15))
GRAB = (E(24) + 0.05, S(25))
LIFT = GRAB[0] + 0.7
BLACK = TOTAL - 0.35
ANGRY = (6, 15, 17, 19)
PILLOW_HOME = (900, 1080)
def guy_x(t): return lerp(-220, GX, ss(ENTER[0], ENTER[1], t))

HOLE = [(E(1), 1), (S(5) + 0.5, 3), (S(10) + 0.4, 6), (S(12) + 0.6, 10), (S(14) + 1.6, 25), (S(16) + 0.8, 50), (S(18) + 0.4, 80), (S(22) + 2.0, 120), (S(24) + 1.2, 999)]
def hole(t):
    v, ta = 0, -9
    for a, m in HOLE:
        if t >= a: v, ta = m, a
    return v, ta
TRUST = [(0, 1.0), (SILENCE[0] + 0.5, 0.7), (S(6), 0.55), (S(9), 0.45), (S(11), 0.35), (S(13), 0.25), (S(15), 0.08), (S(17), 0.04), (S(20), 0.12), (S(22), 0.3), (S(22) + 2.2, 0.15), (S(24) + 1.2, 0.0)]
def trust(t):
    v = TRUST[0][1]
    for (a, b), (c, d) in zip(TRUST, TRUST[1:] + [(TOTAL + 9, TRUST[-1][1])]):
        if a <= t: v = lerp(b, d, ss(c - 0.4, c, t)) if t >= c - 0.4 else b
    return v

FOLD_L, FOLD_R = (150, 60), (-150, 60)
def guy_state(t):
    st = dict(handL=(30, 150), handR=(-30, 150), look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=1.0)
    st["blink"] = (t % 3.7) < 0.12
    sweat_lvl = 0
    if t < ENTER[1]: st.update(walk=t * 9, eyes="happy", mouth="smirk", tilt=-4)                                   # strolling in, relaxed
    if ENTER[1] <= t < S(1): st.update(eyes="happy", mouth="smile", tilt=-6, handL=(20, 160), handR=(-20, 160))
    if S(1) <= t < E(1): st.update(handR=(150, -60), eyes="happy", mouth="smile", tilt=-6, brows=(14, 14))
    if SILENCE[0] <= t < S(2):
        q = (t - SILENCE[0]) / (S(2) - SILENCE[0])
        st.update(mouth="smile" if q < 0.45 else "flat", eyes="happy" if q < 0.3 else ("n" if q < 0.7 else "wide"), brows=(14, 14) if q < 0.6 else (22, 22), handR=(150, -60) if q < 0.5 else (60, 60), tilt=-6 if q < 0.5 else 0)
    if S(2) <= t < S(7):
        st.update(eyes="wide", brows=(20, 20), mouth="flat"); sweat_lvl = 1
        if S(3) <= t < E(3): st.update(mouth="o", tilt=6)
        if S(5) <= t < E(5): st.update(handL=(-140, -80), handR=(140, -80), mouth="smile", eyes="n", brows=(18, 18))
        if S(6) <= t: st.update(eyes="wide", mouth="o", brows=(24, 24), handL=(-130, -150), handR=(130, -150))
    if S(7) <= t < S(14):
        st.update(eyes="n", brows=(18, 18), mouth="flat"); sweat_lvl = 1
        if S(8) <= t < E(8): st.update(handL=(-150, -60), handR=(150, -60), mouth="o", eyes="wide")
        if S(10) <= t < E(10): st.update(handR=(150, -100), mouth="smile", tilt=-6)
        if S(12) <= t < E(12): st.update(handL=(-100, -170), eyes="wide", mouth="o", tilt=10)                       # points at head
        if S(13) <= t: st.update(eyes="wide", brows=(24, 24), mouth="flat")
    if S(14) <= t < S(20):
        st.update(eyes="n", brows=(16, 16), mouth="smile"); sweat_lvl = 2
        if S(14) <= t < E(14): st.update(handL=(-150, -60), handR=(150, -60), tilt=-4)
        if WIDEN[0] <= t < S(15) + 0.4: st.update(eyes="wide", brows=(24, 24), mouth="flat")
        if S(15) + 0.4 <= t < S(16): st.update(eyes="wide", mouth="o", handL=(-130, -150), handR=(130, -150))
        if S(16) <= t < E(16): st.update(handL=(-160, -100), handR=(160, -100), eyes="wide", mouth="smile", brows=(24, 24)); sweat_lvl = 3
        if S(17) <= t < S(18): st.update(eyes="wide", mouth="o", brows=(26, 26)); sweat_lvl = 3
        if S(18) <= t < E(18): st.update(eyes="n", look=(0.0, 0.0), mouth="flat", brows=(4, 22), tilt=8); sweat_lvl = 3   # to camera
        if S(19) <= t: st.update(eyes="wide", mouth="flat", brows=(24, 24)); sweat_lvl = 3
    if S(20) <= t < GRAB[0]:
        st.update(eyes="n", brows=(14, 14), mouth="smile"); sweat_lvl = 2
        if S(20) <= t < E(20): st.update(handL=(-150, -110), handR=(140, -40), eyes="happy", mouth="grin")
        if S(22) <= t < E(22):
            k = (t - S(22)) / (E(22) - S(22))
            st.update(handL=(-140, -120) if k < 0.7 else (-60, -140), handR=(150, -80), eyes="happy" if k < 0.6 else "n", mouth="smile" if k < 0.6 else "flat", look=(1.0, 0.0) if k < 0.7 else (0.6, -0.8))
        if E(22) <= t < S(24): st.update(look=(0.6, -0.8), handL=(-60, -140), mouth="flat", brows=(6, 20)); sweat_lvl = 3      # um...
        if S(24) <= t: st.update(look=(0.0, 0.0), eyes="n", brows=(-4, -4), mouth="flat", handL=(30, 150), handR=(-30, 150), tilt=-6); sweat_lvl = 2
    if GRAB[0] <= t:
        st.update(look=(1.0, -0.3), eyes="wide", brows=(24, 24), mouth="flat", handL=(30, 150), handR=(-30, 150)); sweat_lvl = 3
        if t >= LIFT: st.update(handL=(-130, -150), handR=(130, -150), mouth="o")
        if S(25) <= t: st.update(look=(0.0, 0.0), eyes="n", mouth="smirk", brows=(18, 4), handL=(-140, -60), handR=(130, -100), tilt=8)   # to camera
        if E(25) <= t: st.update(mouth="flat", brows=(-6, -6), eyes="n", tilt=4, handL=(30, 150), handR=(-30, 150))                       # regret
    st["sweat"] = sweat_lvl > 0; st["sweat_lvl"] = sweat_lvl
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(60, -110), handR=(-40, -150), look=(1.0, 0.0), brows=(12, 12), mouth="smile", tilt=6, rise=1.0, eyes="n")     # fixing hair at the mirror
    st["blink"] = (t % 4.1) < 0.12
    if S(0) <= t < E(0) + 0.3: st.update(handL=(150, 0), handR=(-60, 150), eyes="happy", mouth="grin", tilt=10, look=(1.0, 0.0))
    if E(0) + 0.3 <= t < SILENCE[0]: st.update(handL=(80, 40), handR=(-60, 150), eyes="happy", mouth="grin", tilt=8)
    if SILENCE[0] <= t < S(2):
        k = ss(SILENCE[0] + 0.3, S(2) - 0.15, t)
        st.update(look=(lerp(1.0, -1.0, k), 0.0), tilt=lerp(8, -2, k), eyes="n", mouth="smile" if k < 0.3 else "flat", brows=(lerp(12, -18, k), lerp(12, -18, k)), handL=(60, 150), handR=(-60, 150), blink=False)
    if S(2) <= t < S(7):
        st.update(look=(-1.0, 0.0), eyes="squint", brows=(-20, -20), mouth="flat", tilt=-4, handL=(60, 150), handR=(-60, 150))
        if S(4) <= t < E(4): st.update(handR=(-170, -50))
        if S(6) <= t < E(6) + 0.3: st.update(eyes="wide", mouth="o", brows=(-28, -28), handR=(-180, -70), handL=(120, -100), tilt=-8)
    if S(7) <= t < S(14):
        st.update(look=(-1.0, 0.0), eyes="squint", brows=(-22, -14), mouth="flat", handL=FOLD_L, handR=FOLD_R, tilt=-6)                   # arms folded, investigating
        if S(9) <= t < E(9): st.update(brows=(-24, 10), tilt=-10)
        if S(11) <= t < E(11): st.update(handR=(-170, -40), handL=(60, 150), brows=(-22, 12))
        if S(13) <= t < E(13): st.update(handR=(-170, -60), handL=(120, -110), eyes="n", brows=(-26, -26), mouth="o")
    if S(14) <= t < S(20):
        st.update(look=(-1.0, 0.0), eyes="squint", brows=(-20, -20), mouth="flat", handL=FOLD_L, handR=FOLD_R)
        if WIDEN[0] <= t < S(16): st.update(eyes="wide", brows=(26, 26), mouth="flat", tilt=0, blink=False)
        if S(15) <= t < S(16): st.update(mouth="o", brows=(-26, -26), handL=(120, -190), handR=(-120, -190))
        if S(16) <= t < E(16): st.update(eyes="squint", brows=(-26, -10), tilt=-10)
        if S(17) <= t < E(17) + 0.3: st.update(eyes="wide", mouth="o", brows=(-28, -28), handR=(-190, -80), handL=(60, 150), tilt=-8)
        if S(19) <= t < E(19) + 0.3: st.update(eyes="n", mouth="o", brows=(-30, -30), handL=(120, -100), handR=(-120, -100))
    if S(20) <= t < GRAB[0]:
        st.update(look=(-1.0, 0.0), eyes="squint", brows=(-20, -14), mouth="flat", handL=FOLD_L, handR=FOLD_R, tilt=-4)
        if S(21) <= t < E(21): st.update(brows=(-10, 14), tilt=-10)
        if S(22) <= t < E(22):
            k = (t - S(22)) / (E(22) - S(22))
            st.update(eyes="n" if k < 0.65 else "squint", brows=(6, 6) if k < 0.65 else (-20, -6), mouth="smile" if k < 0.65 else "flat", tilt=4 if k < 0.65 else -6)
        if S(23) <= t < E(23): st.update(brows=(-24, 16), tilt=-12)
        if S(24) <= t: st.update(eyes="n", brows=(-30, -30), mouth="flat", tilt=0)
    if GRAB[0] <= t:
        st.update(look=(-1.0, 0.0), eyes="n", brows=(-30, -30), mouth="flat", tilt=0, handL=FOLD_L, handR=FOLD_R)
        k = ss(GRAB[0] + 0.5, LIFT, t); k2 = ss(LIFT, LIFT + 0.35, t)
        if k > 0: st.update(look=(1.0, 0.2) if k < 1 else (-1.0, 0.0), handL=lerp2(FOLD_L, (150, -10), k), handR=lerp2(FOLD_R, (80, -10), k))
        if k2 > 0: st.update(handL=lerp2((150, -10), (40, -200), k2), handR=lerp2((80, -10), (-60, -200), k2), eyes="squint", mouth="smirk", brows=(-30, -30))
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- set (bedroom, night)
def draw_bedroom(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1460), P(C("b9a6d8")))                                  # lavender wall
    for i in range(0, W, 90): cv.drawLine(i + 45, 0, i + 45, 1460, P(C("ad99cf"), stroke=6))
    # window with night + moon (left)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(40, 470, 300, 820), 10, 10), P(C("fdf7ff")))
    cv.drawRect(skia.Rect(56, 486, 284, 804), P(0, shader=lin(0, 486, 0, 804, [C("101a3a"), C("2c3a72")])))
    cv.drawCircle(220, 560, 34, P(C("fff4c0"))); cv.drawCircle(234, 552, 30, P(C("1a2650")))
    for (sx_, sy_) in ((90, 520), (140, 640), (250, 700), (110, 760)): cv.drawCircle(sx_, sy_, 3, P(C("ffffff")))
    cv.drawLine(170, 486, 170, 804, P(C("fdf7ff"), stroke=10)); cv.drawLine(56, 645, 284, 645, P(C("fdf7ff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(40, 470, 300, 820), 10, 10), P(INK, stroke=7))
    # framed couple photo (ironic)
    cv.drawRect(skia.Rect(470, 520, 640, 660), P(C("ffffff"))); cv.drawRect(skia.Rect(470, 520, 640, 660), P(INK, stroke=6))
    cv.drawRect(skia.Rect(484, 534, 626, 646), P(C("ffd9a0")))
    for (cx, col) in ((525, "161616"), (585, "ffcf3f")):
        cv.drawCircle(cx, 575, 18, P(C("ffffff"))); cv.drawCircle(cx, 575, 18, P(INK, stroke=3)); cv.drawRect(skia.Rect(cx - 16, 595, cx + 16, 646), P(C(col)))
    MV.heart(cv, 555, 552, 0.35)
    # bed (headboard + duvet), centre-right
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(400, 820, 1060, 1120), 40, 40), P(C("6a4a8a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(400, 820, 1060, 1120), 40, 40), P(INK, stroke=7))
    for x in range(460, 1060, 100): cv.drawCircle(x, 900, 8, P(C("4f3570")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(420, 1080, 1080, 1300), 30, 30), P(C("f4efe2"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(420, 1080, 1080, 1300), 30, 30), P(INK, stroke=6))
    cv.drawRect(skia.Rect(420, 1170, 1080, 1300), P(C("ff9eb5"))); cv.drawLine(420, 1170, 1080, 1170, P(INK, stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(470, 1030, 650, 1110), 30, 30), P(C("ffffff"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(470, 1030, 650, 1110), 30, 30), P(INK, stroke=5))
    # nightstand + lamp (left)
    cv.drawRect(skia.Rect(150, 1100, 330, 1300), P(C("e7c79a"))); cv.drawRect(skia.Rect(150, 1100, 330, 1300), P(INK, stroke=6))
    cv.drawLine(150, 1200, 330, 1200, P(INK, stroke=4)); cv.drawCircle(240, 1150, 7, P(INK)); cv.drawCircle(240, 1250, 7, P(INK))
    cv.drawRect(skia.Rect(232, 1000, 248, 1100), P(C("6a6a6a")))
    cv.drawPath(poly([(180, 1000), (300, 1000), (275, 920), (205, 920)]), P(C("ffe2a0"))); cv.drawPath(poly([(180, 1000), (300, 1000), (275, 920), (205, 920)]), P(INK, stroke=5))
    cv.drawCircle(240, 980, 200, P(C("ffe2a0", 0.25), blur=60))
    # vanity mirror (far right)
    cv.drawRect(skia.Rect(960, 1180, 1080, 1460), P(C("f4efe2"))); cv.drawRect(skia.Rect(960, 1180, 1080, 1460), P(INK, stroke=6))
    cv.drawOval(skia.Rect(950, 760, 1130, 1150), P(C("e8c66a"))); cv.drawOval(skia.Rect(950, 760, 1130, 1150), P(INK, stroke=6))
    cv.drawOval(skia.Rect(966, 778, 1114, 1132), P(0, shader=lin(966, 778, 1114, 1132, [C("dff4ff"), C("a8c8e8")])))
    cv.drawLine(990, 840, 1020, 800, P(C("ffffff", 0.8), stroke=8)); cv.drawLine(990, 880, 1040, 820, P(C("ffffff", 0.6), stroke=5))
    # floor + rug
    cv.drawRect(skia.Rect(0, 1460, W, H), P(C("8a5a3a")))
    for i in range(7): cv.drawLine(0, 1500 + i * 64, W, 1500 + i * 64, P(C("74482c"), stroke=4))
    cv.drawOval(skia.Rect(120, 1640, 960, 1880), P(C("e8e0f0"))); cv.drawOval(skia.Rect(120, 1640, 960, 1880), P(INK, stroke=6))

def pillow(cv, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect(-95, -45, 95, 45), 34, 34)
    cv.drawRRect(r, P(C("ff6b9d"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawLine(-60, -10, 60, 10, P(C("ffffff", 0.4), stroke=6))
    cv.restore()

def girl_hands(st):
    hip = MV.SEAT - 18 - st.get("bob", 0) - 200 * st["rise"]
    return (HX - 84 + st["handL"][0], hip - 224 + st["handL"][1]), (HX + 84 + st["handR"][0], hip - 224 + st["handR"][1])

def pillow_pos(t, gs):
    if t < GRAB[0] + 0.5: return None
    a, b = girl_hands(gs); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    k = ss(GRAB[0] + 0.5, LIFT, t)
    if k < 1: return lerp2(PILLOW_HOME, (mx, my), ss(0.6, 1.0, k)) if k > 0.6 else PILLOW_HOME
    return (mx, my - 20)

def sweat_spray(cv, t, x, y, lvl):
    if lvl < 2: return
    n = 4 if lvl == 2 else 8
    for j in range(n):
        ph = (t * 1.6 + j / n) % 1
        a = math.radians(-150 + 120 * ((j * 0.37) % 1))
        d = 110 + 120 * ph
        px, py = x + d * math.cos(a), y + d * math.sin(a) + 160 * ph * ph
        p = skia.Path(); p.moveTo(px, py - 14); p.quadTo(px + 9, py, px, py + 6); p.quadTo(px - 9, py, px, py - 14)
        cv.drawPath(p, P(C("8fd8ff", 1 - ph))); cv.drawPath(p, P(C("141414", 1 - ph), stroke=3))

def wanted(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = min(a, (t1 - t) / 0.15)
    cv.save(); cv.translate(560, 720); cv.rotate(5); cv.scale(k * 0.8, k * 0.8)
    cv.saveLayerAlpha(None, int(255 * a))
    cv.drawRect(skia.Rect(-150, -190, 150, 190), P(C("000000", 0.3), blur=10)); cv.drawRect(skia.Rect(-150, -190, 150, 190), P(C("f1dfb4"))); cv.drawRect(skia.Rect(-150, -190, 150, 190), P(C("6a4a2a"), stroke=6))
    text(cv, "WANTED", 0, -130, 52, C("6a2a1a"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(-100, -105, 100, 90), P(C("d8c49a")))
    cv.drawCircle(0, -30, 45, P(C("3a2a20"))); cv.drawRect(skia.Rect(-60, 20, 60, 90), P(C("3a2a20")))
    text(cv, "?", 0, -10, 70, C("f1dfb4"), tf=TF_BLACK)
    text(cv, "JESSICA", 0, 140, 46, C("6a2a1a"), tf=TF_BLACK)
    cv.restore(); cv.restore()

def checklist(cv, t):
    t0 = S(22); t1 = GRAB[0]
    if not (t0 <= t < t1): return
    items = [("BEAUTIFUL", 0.08), ("INTELLIGENT", 0.32), ("FUNNY", 0.55), ("UM...", 0.8)]
    dur = E(22) - S(22)
    for j, (lab, f) in enumerate(items):
        ta = t0 + dur * f
        if t < ta: continue
        a, k = pop(t, ta, 0.35); a = min(a, (t1 - t) / 0.15)
        ok = j < 3
        chip(cv, 860, 540 + j * 92, (lab + "  ✓") if ok else "???", a=a, scale=k, col="23a455" if ok else "e8262a", fg="ffffff", size=40)

# ---------------------------------------------------------------- HUD
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "HOLE HE'S DIGGING", 345, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    v, ta = hole(t); k = 1 + 0.45 * max(0, 1 - (t - ta) * 5)
    cv.save(); cv.translate(345, y0 + 80); cv.scale(k, k)
    text(cv, "∞ m" if v >= 999 else f"{v} m", 0, 0, 42, C("e8262a" if v >= 25 else "141414", al), tf=TF_BLACK); cv.restore()
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "TRUST LEVEL", 735, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lv = trust(t); bx0, bx1, by0, by1 = 575, 895, y0 + 46, y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
    c2 = "23a455" if lv > 0.6 else ("f39c12" if lv > 0.3 else "e8262a")
    if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
    text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, GX + 60, 830)
def H_CU(t, z=1.85): return (z, HX - 30, 820)
TWO = (1.15, 560, 1040)

def camera(t):
    if t < S(1): return (lerp(1.25, 1.15, ss(0, S(1), t)), 560, 1040)
    if SILENCE[0] <= t < S(2): return H_CU(t, lerp(1.3, 2.3, ss(SILENCE[0], S(2), t)))                 # slow zoom on her
    if WIDEN[0] <= t < S(15): return (lerp(2.4, 3.6, ss(WIDEN[0], WIDEN[0] + 0.25, t)), HX - 30, 760)   # eyes widen
    if GRAB[0] <= t < LIFT + 0.5: return (lerp(1.15, 1.3, ss(GRAB[0], LIFT, t)), 620, 1000)
    if S(25) <= t: return G_CU(t, lerp(2.0, 2.6, ss(S(25), TOTAL, t)))
    shots = [(1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (5, G_CU), (6, lambda t: H_CU(t, 2.3)), (7, lambda t: TWO), (8, G_CU), (9, H_CU), (10, G_CU), (11, H_CU),
             (12, lambda t: G_CU(t, 2.1)), (13, lambda t: H_CU(t, 2.0)), (14, G_CU), (15, lambda t: H_CU(t, 2.4)), (16, G_CU), (17, lambda t: H_CU(t, 2.2)),
             (18, lambda t: G_CU(t, 2.3)), (19, lambda t: H_CU(t, 2.3)), (20, lambda t: TWO), (21, H_CU), (22, G_CU), (23, lambda t: H_CU(t, 2.2)), (24, lambda t: G_CU(t, 2.2))]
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
    for a, amt in ((S(6), 14), (S(15), 20), (S(17), 14), (S(19), 14), (LIFT, 10)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"LOOK?": "y"}, 1: {"BEAUTIFUL,": "y", "JESSICA.": "b"}, 2: {"JESSICA?": "b"}, 3: {"WHAT?": "y"}, 4: {"JESSICA.": "b"}, 5: {"FANTASTIC!": "y"},
      6: {"HEARD!": "b"}, 7: {"JESSICA?": "y"}, 8: {"NOBODY!": "y"}, 9: {"KNOW": "y", "NAME?": "y"}, 10: {"COMMON": "y", "NAME!": "y"}, 11: {"RANDOMLY": "y", "COMMON": "y"},
      12: {"BRAIN": "y", "MALFUNCTIONED.": "y"}, 13: {"ANOTHER": "y", "WOMAN'S": "y", "FORGOT": "b", "MINE?": "b"}, 14: {"JESSICA": "y", "YEARS!": "b"}, 15: {"YEARS?!": "b"},
      16: {"NAME": "y", "YEARS!": "y"}, 17: {"IS": "b", "JESSICA!": "b"}, 18: {"WORSE,": "y"}, 19: {"MUCH": "b", "WORSE!": "b"}, 20: {"EYES": "y", "YOU.": "y"},
      21: {"AHEAD.": "y"}, 22: {"BEAUTIFUL,": "y", "INTELLIGENT,": "y", "FUNNY,": "y", "UM…": "b"}, 23: {"AND?": "y"}, 24: {"COUCH": "b", "TONIGHT.": "y"},
      25: {"PREDICTED": "y", "FUTURE!": "y"}}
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
    draw_bedroom(cv, t)
    us = guy_state(t); gs = girl_state(t)
    pp = pillow_pos(t, gs)
    if pp is None or pp == PILLOW_HOME: pillow(cv, *PILLOW_HOME, rot=-6)
    gx = guy_x(t)
    MV.draw_person(cv, t, us, gx, "guy")
    hip = MV.SEAT - 18 - 200; sweat_spray(cv, t, gx, hip - 366, us["sweat_lvl"])
    MV.draw_person(cv, t, gs, HX, "girl")
    if pp is not None and pp != PILLOW_HOME:
        pillow(cv, pp[0], pp[1], rot=-8 + 6 * math.sin(t * 5) * (t > LIFT + 0.35), s=1.05)
        for h in girl_hands(gs): cv.drawCircle(h[0], h[1], 16, P(WHITE)); cv.drawCircle(h[0], h[1], 16, P(INK, stroke=5))
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("100820", 0.32)], [0.6, 1])))
    if SILENCE[0] <= t < S(2):
        cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 900, 950, [C("000000", 0), C("000000", 0.6 * ss(SILENCE[0], SILENCE[0] + 0.5, t))], [0.4, 1])))
    if S(7) <= t < S(14):                                                                                       # interrogation light
        cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(GX * 1.0 + 0, 880, 900, [C("fff6c0", 0.18), C("000000", 0), C("0a0820", 0.45)], [0, 0.4, 1])))
    if S(15) <= t < S(15) + 0.12 or S(17) <= t < S(17) + 0.08: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ff2020", 0.35)))
    if GRAB[0] <= t < LIFT: cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1100, [C("000000", 0), C("000000", 0.45)], [0.4, 1])))
    draw_top(cv, t)
    hud(cv, t)
    if SILENCE[0] + 0.3 <= t < S(2):
        text(cv, "*SILENCE*", 540, 1250, 60, C("ffffff", min(1, (t - SILENCE[0] - 0.3) * 4)), tf=TF_BLACK, stroke=12, stroke_col=C("000000"))
    wanted(cv, t, S(7) + 0.1, S(9) + 0.3)
    tag(cv, t, S(7) + 0.2, S(14), "INTERROGATION MODE", 486, col="141414", fg="ffffff", size=50)
    if S(12) + 0.4 <= t < E(12) + 0.5: bubble(cv, t, S(12) + 0.4, E(12) + 0.5, "BRAIN.EXE HAS STOPPED", 330, 640, col="3a7bd5", fg="ffffff", size=44, rot=-6)
    if S(15) + 0.1 <= t < E(15) + 0.4: stamp(cv, t, S(15) + 0.1, "YEARS?!", 540, 1180, size=96, rot=-8)
    if S(17) + 0.3 <= t < E(18): stamp(cv, t, S(17) + 0.3, "JESSICA: CONFIRMED", 540, 1180, size=62, rot=6)
    tag(cv, t, S(18) + 0.3, E(19) + 0.3, "DANIEL KNOWS.", 486, col="e8262a", fg="ffffff", size=50)
    checklist(cv, t)
    if E(22) <= t < E(23) + 0.4: bubble(cv, t, E(22), E(23) + 0.4, "*BRAIN LOADING...*", 330, 640, col="ffffff", size=44, rot=-6)
    if GRAB[0] + 0.2 <= t < LIFT: text(cv, "...", 540, 1250, 90, C("ffffff"), tf=TF_BLACK, stroke=14, stroke_col=C("000000"))
    if LIFT <= t < S(25) + 0.6: bubble(cv, t, LIFT, S(25) + 0.6, "PILLOW: LOADED", 760, 640, col="ff6b9d", fg="ffffff", size=52, rot=7)
    tag(cv, t, E(24) - 0.2, GRAB[0] + 0.6, "COUCH: CONFIRMED", 486, col="6a4a8a", fg="ffffff", size=50)
    tag(cv, t, E(25) + 0.05, BLACK, "DANIEL: SLEEPING ON THE COUCH", 486, col="141414", fg="ffffff", size=44)
    draw_caption(cv, t)
    if t >= BLACK: cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000")))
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

TOP = ["When he calls you by his ex's name…", "\"WHO IS JESSICA?!\""]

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
