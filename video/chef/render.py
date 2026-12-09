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
MV = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_v", loader=None)); MV.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_s, "mia_v", "exec"), MV.__dict__)
WHITE = C("ffffff")

# ---------------------------------------------------------------- beats
GX, HX = 330.0, 770.0
ENTER = (0.1, 1.35)
SUS = (E(3) + 0.05, S(4))
FLIP = (E(5) + 0.05, S(6))
LAND = FLIP[1] - 0.12
PICK = (E(7) - 0.05, S(8))
ALARM = (E(9) + 0.2, E(12) + 0.1)
TOWEL = (E(11) + 0.05, E(12) + 0.1)
LOOK = (E(12) + 0.05, S(13) + 1.3)
TURN = (E(16) + 0.05, S(17))
LATER = (E(17) + 0.25, S(18) - 0.1)
DIN = LATER[1]
ALARM2 = E(23) + 0.35
BLACK = TOTAL - 0.35
ANGRY = (8, 10, 15, 17, 20, 24)
def dinner(t): return t >= DIN
def alarm_on(t): return (ALARM[0] <= t < ALARM[1]) or t >= ALARM2

def smoke(t):
    k = [(0, 0.15), (S(4), 0.35), (S(6), 0.45), (S(9), 0.6), (ALARM[0], 0.95), (TOWEL[1], 0.6), (S(14), 0.5), (DIN, 0.1), (ALARM2, 0.85)]
    v = k[0][1]
    for (a, b), (c, d) in zip(k, k[1:] + [(TOTAL + 9, k[-1][1])]):
        if a <= t: v = lerp(b, d, ss(c - 0.5, c, t)) if t >= c - 0.5 else b
    return v

def burn(t):  # chicken colour 0 raw-ish golden -> 1 charcoal
    return clamp(lerp(0.25, 0.55, ss(0, S(6), t)) + 0.45 * ss(S(9), ALARM[0] + 1.5, t))

def girl_x(t):
    return lerp(1300, HX, ss(ENTER[0], ENTER[1], t))

# ---------------------------------------------------------------- characters
PAN_REST = (40, 70)
def guy_state(t):
    st = dict(handL=(-60, 150), handR=PAN_REST, look=(0.8, 0.0), brows=(12, 12), mouth="smile", grass="mouth", tilt=0, rise=1.0, apron=True, pan=True)
    st["blink"] = (t % 3.7) < 0.12
    st["bob"] = 3 * math.sin(t * 2.0)
    if dinner(t):
        st.update(rise=0.0, pan=False, handL=(60, 50), handR=(-60, 50), bob=0, look=(1.0, 0.0), soot=0.4)
        if t < DIN + 0.8: st.update(handL=(-140, -40), handR=(130, -40), mouth="grin", eyes="happy")               # ta-da
        if S(19) <= t < E(19) + 0.2: st.update(eyes="happy", mouth="grin", brows=(16, 16), handR=(130, -60))
        if S(20) <= t < S(21): st.update(eyes="wide", brows=(22, 22), mouth="flat", sweat=True)
        if S(21) <= t < E(21): st.update(handR=(130, -90), brows=(10, 10), mouth="smirk", tilt=6)
        if S(22) <= t < E(22) + 0.2: st.update(brows=(14, 14), mouth="smile")
        if S(23) <= t: st.update(handL=(-150, -60), handR=(150, -60), eyes="happy", mouth="grin", brows=(18, 18), tilt=-6)   # proud
        if ALARM2 <= t < S(24): st.update(eyes="wide", look=(-0.6, -0.6), mouth="o", handL=(-60, 150), handR=(60, 150), sweat=True)
        if S(24) <= t: st.update(eyes="happy", mouth="grin", look=(0.6, 0.0), handL=(-150, -60), handR=(150, -60), tilt=-8, sweat=True)   # still proud
        st["amp"] = amp("G", t); return st
    if t < S(1): st.update(look=(0.5, 0.4), mouth="smile", eyes="happy" if t > 0.6 else "n", tilt=-4)       # humming
    if S(1) <= t < E(1): st.update(handL=(-150, -100), mouth="grin", eyes="happy" if amp("G", t) < 0.05 else "n", brows=(18, 18))
    if S(2) <= t < E(2): st.update(look=(1.0, 0.0))
    if S(3) <= t < E(3): st.update(handL=(-120, -60), brows=(16, 16), tilt=-6, mouth="smirk")
    if SUS[0] <= t < S(5): st.update(look=(0.9, 0.2), brows=(10, 10))
    if S(5) <= t < E(5): st.update(handL=(-150, -80), eyes="happy", mouth="smirk", tilt=6)
    if FLIP[0] <= t < FLIP[1]:
        q = (t - FLIP[0]) / (FLIP[1] - FLIP[0])
        st.update(handR=(40, lerp(70, -60, ss(0, 0.12, q))) if q < 0.5 else (40, 10), look=(0.6, -0.8) if q < 0.55 else (0.8, 0.8), mouth="smile" if q < 0.4 else "o",
                  eyes="n" if q < 0.5 else "wide", brows=(16, 16) if q < 0.5 else (24, 24), handL=(-130, -60))
    if S(6) <= t < S(7): st.update(eyes="wide", look=(0.8, 0.8), mouth="flat", brows=(22, 22))
    if S(7) <= t < E(7): st.update(handL=(-150, -120), eyes="n", brows=(18, 18), mouth="grin", look=(1.0, 0.0))
    if PICK[0] <= t < PICK[1]: st.update(rise=0.15, handL=(-40, 160), look=(0.5, 0.9))
    if S(8) <= t < S(9): st.update(eyes="n", brows=(10, 10), mouth="smile", look=(1.0, 0.0))
    if S(9) <= t < E(9): st.update(handL=(-120, -40), eyes="happy", mouth="smirk", brows=(14, 14), tilt=8)
    if ALARM[0] <= t < S(11): st.update(eyes="wide", look=(0.6, -0.9), brows=(24, 24), mouth="o", sweat=True)
    if S(11) <= t < E(11) + 0.1: st.update(handL=(-160, -100), eyes="n", brows=(18, 18), mouth="grin", sweat=True, look=(1.0, 0.0))
    if TOWEL[0] <= t < S(14): st.update(handR=(120, 0), eyes="n", mouth="flat", brows=(18, 18), sweat=True, look=(1.0, 0.0), soot=0.5)
    if S(14) <= t: st.update(soot=0.6)
    if S(14) <= t < E(14): st.update(eyes="happy", mouth="smirk", brows=(14, 14), handL=(-120, -60), sweat=False)
    if S(15) <= t < S(16): st.update(eyes="wide", brows=(20, 20), mouth="flat", sweat=True)
    if S(16) <= t < E(16): st.update(handL=(-150, -110), eyes="happy", mouth="smirk", tilt=8, brows=(16, 16))
    if TURN[0] <= t < LATER[0]: st.update(eyes="wide", mouth="flat", brows=(22, 22), sweat=True, look=(1.0, 0.0), tilt=0)
    if S(17) <= t: st.update(handL=(-30, 120))
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(60, 150), handR=(-60, 150), look=(-1.0, 0.0), brows=(10, 10), mouth="smile", tilt=4, rise=1.0)
    st["blink"] = (t % 4.1) < 0.12
    if dinner(t):
        st.update(rise=0.0, handL=(70, 60), handR=(-70, 60), look=(-1.0, 0.0))
        if t < S(18): st.update(eyes="n", brows=(14, 14), mouth="o")
        if S(18) <= t < E(18) + 0.2: st.update(look=(-0.6, 0.6), brows=(-6, 14), mouth="flat")
        if E(18) + 0.2 <= t < S(20): st.update(brows=(12, 12), mouth="flat")
        if S(20) <= t < E(20) + 0.2: st.update(eyes="wide", mouth="o", brows=(-22, -22), handL=(120, -190), handR=(-120, -190), tilt=0)
        if E(20) + 0.2 <= t: st.update(eyes="n", brows=(-16, 8), mouth="flat", tilt=-4, handL=(70, 60), handR=(-160, -40))
        if S(22) <= t < E(22): st.update(handR=(-170, -70), brows=(-14, 14))
        if S(23) <= t < ALARM2: st.update(eyes="closed", brows=(-10, -10), mouth="flat", handR=(-60, -150))                 # facepalm
        if ALARM2 <= t: st.update(eyes="wide", look=(-0.4, -0.7), mouth="o", brows=(20, 20), handL=(120, -190), handR=(-120, -190))
        if S(24) <= t: st.update(eyes="n", look=(-1.0, 0.0), brows=(-26, -26), mouth="o", handL=(70, -160), handR=(-70, -160), tilt=-6)    # hands on head
        st["amp"] = amp("H", t); return st
    if t < ENTER[1]: st.update(walk=t * 9, eyes="n", look=(-1.0, 0.0))
    if ENTER[1] <= t < S(1): st.update(eyes="n", brows=(-4, 12), mouth="flat")
    if S(1) <= t < S(2): st.update(eyes="wide", mouth="o", brows=(18, 18), handR=(-60, -20))
    if S(2) <= t < E(2): st.update(eyes="n", brows=(18, 18), mouth="smile", handR=(-120, 40), tilt=8)
    if E(2) <= t < S(4): st.update(eyes="n", brows=(6, 14), mouth="smile")
    if SUS[0] <= t < E(4): st.update(eyes="n", brows=(-10, 12), mouth="flat", look=(-0.8, 0.5) if (t - SUS[0]) % 1.0 < 0.5 else (-0.2, 0.0), tilt=-6)
    if S(4) <= t < E(4): st.update(handR=(-170, -40), look=(-0.9, 0.3))
    if E(4) <= t < FLIP[0]: st.update(eyes="n", brows=(-12, 10), mouth="flat", handL=(60, 60), handR=(-60, 60), tilt=-4)
    if FLIP[0] <= t < S(6):
        q = (t - FLIP[0]) / (FLIP[1] - FLIP[0])
        st.update(eyes="wide", look=(-0.6, -0.8) if q < 0.55 else (-0.6, 0.8), mouth="o", brows=(20, 20), handL=(60, -40), handR=(-60, -40))
    if S(6) <= t < E(6) + 0.2: st.update(eyes="wide", mouth="o", brows=(22, 22), handL=(120, -190), handR=(-120, -190), look=(-0.6, 0.8))
    if E(6) + 0.2 <= t < S(8): st.update(eyes="wide", mouth="flat", brows=(16, 16), look=(-0.8, 0.6))
    if S(8) <= t < E(8) + 0.2: st.update(eyes="wide", mouth="o", brows=(-24, -24), handR=(-180, -60), handL=(60, -40), tilt=-8)
    if E(8) + 0.2 <= t < ALARM[0]: st.update(eyes="n", brows=(-18, 10), mouth="flat", handL=(60, 60), handR=(-60, 60))
    if ALARM[0] <= t < TOWEL[0]: st.update(eyes="wide", look=(-0.3, -0.9), mouth="o", brows=(24, 24), handL=(110, -170), handR=(-110, -170), tilt=0)
    if S(10) <= t < E(10): st.update(look=(-1.0, 0.0), brows=(-24, -24))
    if TOWEL[0] <= t < TOWEL[1]:
        w = math.sin(t * 18)
        st.update(handL=(40 + 50 * w, -195), towel=True, eyes="n", brows=(-20, -20), mouth="o", look=(-0.2, -0.9), handR=(-60, 60), tilt=-4)
        if S(12) <= t: st.update(look=(-1.0, 0.0))
    if LOOK[0] <= t < S(14): st.update(eyes="wide", mouth="o", brows=(22, 22), look=(-0.8, 0.7), handR=(-60, -150), handL=(60, 60))
    if S(14) <= t < S(15): st.update(eyes="n", brows=(-20, 4), mouth="flat", handR=(-60, 60))
    if S(15) <= t < E(15) + 0.2: st.update(eyes="wide", mouth="o", brows=(-26, -26), handL=(120, -190), handR=(-120, -190), tilt=0)
    if E(15) + 0.2 <= t < TURN[0]: st.update(eyes="n", brows=(-20, -6), mouth="flat", look=(0.6, 0.0), tilt=6, handL=(60, 60), handR=(-60, 60))   # looking away, fuming
    if TURN[0] <= t < LATER[0]:
        k = ss(TURN[0], TURN[1], t)
        st.update(look=(lerp(0.6, -1.0, k), 0.0), tilt=lerp(6, -4, k), eyes="n", brows=(-30, -30), mouth="flat", handL=(60, 60), handR=(-60, 60))
        if S(17) <= t: st.update(handR=(-160, -20))
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- set
def draw_kitchen(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1520), P(C("bfe3d0")))                              # mint wall
    for i in range(12):
        cv.drawRect(skia.Rect(i * 100 + 40, 0, i * 100 + 48, 900), P(C("b0d8c3")))
    # upper cabinets
    for (x0, x1) in ((0, 170), (820, 1080)):
        cv.drawRect(skia.Rect(x0, 380, x1, 700), P(C("f6efe2"))); cv.drawRect(skia.Rect(x0, 380, x1, 700), P(INK, stroke=6))
        cv.drawLine((x0 + x1) / 2, 380, (x0 + x1) / 2, 700, P(INK, stroke=4))
        for hx in ((x0 + x1) / 2 - 18, (x0 + x1) / 2 + 18): cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(hx - 4, 600, hx + 4, 650), 4, 4), P(INK))
    # range hood
    cv.drawPath(poly([(180, 560), (480, 560), (420, 480), (240, 480)]), P(C("c9ccd6"))); cv.drawPath(poly([(180, 560), (480, 560), (420, 480), (240, 480)]), P(INK, stroke=6))
    cv.drawRect(skia.Rect(290, 300, 370, 480), P(C("b5b9c4"))); cv.drawRect(skia.Rect(290, 300, 370, 480), P(INK, stroke=6))
    # window over the sink
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(480, 520, 760, 820), 10, 10), P(C("fffaf0")))
    cv.drawRect(skia.Rect(496, 536, 744, 804), P(0, shader=lin(0, 536, 0, 804, [C("232a5c"), C("7a4f9a"), C("f08a6a")])))
    cv.drawCircle(700, 600, 26, P(C("fff2c0")))
    for (bx, bw, bh) in ((500, 50, 90), (560, 40, 130), (610, 60, 70), (680, 50, 110)):
        cv.drawRect(skia.Rect(bx, 804 - bh, bx + bw, 804), P(C("2a2346")))
    cv.drawLine(620, 536, 620, 804, P(C("fffaf0"), stroke=10)); cv.drawLine(496, 670, 744, 670, P(C("fffaf0"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(480, 520, 760, 820), 10, 10), P(INK, stroke=7))
    # tiles backsplash
    cv.drawRect(skia.Rect(0, 900, W, 1160), P(C("fdfdf8")))
    for y in range(900, 1160, 52): cv.drawLine(0, y, W, y, P(C("d7dde0"), stroke=3))
    for r, y in enumerate(range(900, 1160, 52)):
        for x in range(-50 if r % 2 else 0, W, 100): cv.drawLine(x, y, x, y + 52, P(C("d7dde0"), stroke=3))
    cv.drawLine(0, 900, W, 900, P(INK, stroke=5))
    # smoke alarm
    cv.drawOval(skia.Rect(650, 445, 750, 485), P(C("f4f4f4"))); cv.drawOval(skia.Rect(650, 445, 750, 485), P(INK, stroke=5))
    on = alarm_on(t) and (t * 6) % 1 < 0.5
    cv.drawCircle(700, 468, 8, P(C("ff2a2a") if on else C("7a2020")))
    if on: cv.drawCircle(700, 468, 40, P(C("ff2a2a", 0.4), blur=14))
    # counter
    cv.drawRect(skia.Rect(0, 1160, W, 1196), P(C("3a3f4a"))); cv.drawRect(skia.Rect(0, 1160, W, 1196), P(INK, stroke=6))
    cv.drawRect(skia.Rect(0, 1196, W, 1520), P(C("e7a35a"))); cv.drawLine(0, 1520, W, 1520, P(INK, stroke=6))
    for x in range(0, W + 1, 180):
        cv.drawLine(x, 1196, x, 1520, P(INK, stroke=5))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x + 70, 1230, x + 110, 1242), 6, 6), P(INK))
    # stove top + flame (behind Daniel)
    cv.drawRect(skia.Rect(190, 1150, 470, 1162), P(C("222222")))
    fl = 0.7 + 0.3 * math.sin(t * 20)
    for fx in (240, 420):
        for j in range(4):
            p = skia.Path(); bx = fx - 24 + j * 16; p.moveTo(bx - 8, 1150); p.quadTo(bx, 1150 - 40 * fl * (1 + 0.3 * math.sin(t * 13 + j)), bx + 8, 1150); p.close()
            cv.drawPath(p, P(C("3aa0ff"))); cv.drawPath(p, P(C("ff9a2a", 0.6), stroke=2))
    # sink tap
    cv.drawRect(skia.Rect(608, 1100, 620, 1160), P(C("9aa0ad"))); cv.drawLine(614, 1104, 650, 1104, P(C("9aa0ad"), stroke=12))
    # spice jars + utensils
    for j, col in enumerate(("e8434a", "f6c445", "6fbf4a")):
        x = 860 + j * 56; cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1090, x + 40, 1160), 8, 8), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1090, x + 40, 1160), 8, 8), P(INK, stroke=4))
        cv.drawRect(skia.Rect(x - 2, 1080, x + 42, 1094), P(C("ffffff"))); cv.drawRect(skia.Rect(x - 2, 1080, x + 42, 1094), P(INK, stroke=4))
    # floor tiles
    cv.drawRect(skia.Rect(0, 1520, W, H), P(C("f2f2ec")))
    for r in range(6):
        for c in range(12):
            if (r + c) % 2 == 0: cv.drawRect(skia.Rect(c * 100 - (r * 0), 1520 + r * 70, c * 100 + 100, 1590 + r * 70), P(C("3e4a5c")))

def haze(cv, t):
    a = smoke(t)
    if a > 0.4: cv.drawRect(skia.Rect(0, 0, W, 1520), P(C("8a8a8a", (a - 0.4) * 0.45)))

def pan_pos(st, gx):
    hip = MV.SEAT - 18 - st.get("bob", 0) - 200 * st["rise"]
    return gx + 94 + st["handR"][0], hip - 224 + st["handR"][1]

def drumstick(cv, x, y, s, b, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    col = C("%02x%02x%02x" % (int(lerp(0xe0, 0x22, b)), int(lerp(0x9a, 0x1c, b)), int(lerp(0x40, 0x18, b))))
    cv.drawLine(20, 0, 62, 0, P(INK, stroke=22)); cv.drawLine(20, 0, 62, 0, P(C("fff2dc"), stroke=14))
    for dy in (-9, 9): cv.drawCircle(66, dy, 11, P(C("fff2dc"))); cv.drawCircle(66, dy, 11, P(INK, stroke=4))
    cv.drawOval(skia.Rect(-46, -32, 34, 32), P(col)); cv.drawOval(skia.Rect(-46, -32, 34, 32), P(INK, stroke=5))
    if b > 0.6:
        for (cx, cy) in ((-24, -10), (0, 12), (10, -14)): cv.drawCircle(cx, cy, 5, P(C("ff6a2a", (b - 0.6) * 2.5 * (0.5 + 0.5 * math.sin(cx + 30 * b)))))
    cv.restore()

def puffs(cv, t, x, y, amt, spread=60, n=7):
    for j in range(n):
        ph = (t * 0.55 + j / n) % 1
        px = x + spread * math.sin(j * 2.3 + t * 0.7) * (0.3 + ph)
        py = y - 420 * ph
        r = 26 + 60 * ph
        cv.drawCircle(px, py, r, P(C("6e6e6e", amt * (1 - ph) * 0.8), blur=6))

def pan(cv, t, st, gx, food=True):
    hx, hy = pan_pos(st, gx)
    px = hx + 130
    cv.drawLine(hx, hy, px - 70, hy, P(INK, stroke=22)); cv.drawLine(hx, hy, px - 70, hy, P(C("2b2b2b"), stroke=14))
    cv.drawOval(skia.Rect(px - 80, hy - 26, px + 80, hy + 26), P(C("2b2b2b"))); cv.drawOval(skia.Rect(px - 80, hy - 26, px + 80, hy + 26), P(INK, stroke=6))
    cv.drawOval(skia.Rect(px - 66, hy - 18, px + 66, hy + 12), P(C("4a4a4a")))
    if food: drumstick(cv, px, hy - 8, 0.8, burn(t), -10)
    cv.drawCircle(hx, hy, 16, P(WHITE)); cv.drawCircle(hx, hy, 16, P(INK, stroke=5))
    return px, hy

def towel(cv, t, st, gx):
    hip = MV.SEAT - 18 - 200 * st["rise"]
    hx, hy = gx - 84 + st["handL"][0], hip - 224 + st["handL"][1]
    w = math.sin(t * 18)
    p = skia.Path(); p.moveTo(hx - 14, hy); p.cubicTo(hx - 30 + 40 * w, hy - 70, hx + 10 - 40 * w, hy - 120, hx - 10 + 60 * w, hy - 170)
    p.lineTo(hx + 40 + 60 * w, hy - 160); p.cubicTo(hx + 40 - 40 * w, hy - 110, hx + 30 + 40 * w, hy - 60, hx + 14, hy); p.close()
    cv.drawPath(p, P(C("6fb6ff"))); cv.drawPath(p, P(INK, stroke=5))
    cv.drawCircle(hx, hy, 16, P(WHITE)); cv.drawCircle(hx, hy, 16, P(INK, stroke=5))

# dining
def chair(cv, cx, side):
    wood, dk = C("b9773f"), C("8a5426")
    bx = cx - side * 110
    cv.drawRect(skia.Rect(bx - 12, 1050, bx + 12, 1420), P(wood)); cv.drawRect(skia.Rect(bx - 12, 1050, bx + 12, 1420), P(INK, stroke=5))
    cv.drawRect(skia.Rect(cx - 120, 1360, cx + 120, 1395), P(dk)); cv.drawRect(skia.Rect(cx - 120, 1360, cx + 120, 1395), P(INK, stroke=5))
    for x in (cx - 105, cx + 95): cv.drawRect(skia.Rect(x, 1395, x + 14, 1600), P(wood)); cv.drawRect(skia.Rect(x, 1395, x + 14, 1600), P(INK, stroke=4))

def table(cv):
    cv.drawRect(skia.Rect(400, 1240, 720, 1268), P(C("a0683f"))); cv.drawRect(skia.Rect(400, 1240, 720, 1268), P(INK, stroke=6))
    cv.drawRect(skia.Rect(390, 1222, 730, 1245), P(C("ffffff"))); cv.drawRect(skia.Rect(390, 1222, 730, 1245), P(INK, stroke=4))
    for x in (420, 684): cv.drawRect(skia.Rect(x, 1268, x + 16, 1600), P(C("8a5426"))); cv.drawRect(skia.Rect(x, 1268, x + 16, 1600), P(INK, stroke=4))

def nice_plate(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawOval(skia.Rect(-70, -14, 70, 14), P(C("ffffff"))); cv.drawOval(skia.Rect(-70, -14, 70, 14), P(INK, stroke=4))
    pasta = skia.Path(); pasta.moveTo(-46, -4); pasta.cubicTo(-46, -40, 40, -44, 44, -4); pasta.close()
    cv.drawPath(pasta, P(C("f6c445"))); cv.drawPath(pasta, P(INK, stroke=4))
    for (cx, cy) in ((-18, -18), (10, -24), (24, -12)): cv.drawCircle(cx, cy, 8, P(C("d8432f"))); cv.drawCircle(cx, cy, 8, P(INK, stroke=3))
    cv.drawCircle(-4, -30, 5, P(C("4caf50")))
    cv.restore()

def candle(cv, t, x, y):
    cv.drawRect(skia.Rect(x - 8, y - 70, x + 8, y), P(C("fff6e0"))); cv.drawRect(skia.Rect(x - 8, y - 70, x + 8, y), P(INK, stroke=4))
    f = 1 + 0.15 * math.sin(t * 17 + x)
    p = skia.Path(); p.moveTo(x, y - 106 * f); p.quadTo(x + 12, y - 80, x, y - 72); p.quadTo(x - 12, y - 80, x, y - 106 * f)
    cv.drawCircle(x, y - 86, 34, P(C("ffcf6a", 0.35), blur=12)); cv.drawPath(p, P(C("ffb02a"))); cv.drawPath(p, P(INK, stroke=3))

def delivery_bag(cv, x, y):
    cv.drawPath(poly([(x - 70, y), (x + 70, y), (x + 60, y - 150), (x - 60, y - 150)]), P(C("d8a464"))); cv.drawPath(poly([(x - 70, y), (x + 70, y), (x + 60, y - 150), (x - 60, y - 150)]), P(INK, stroke=5))
    cv.drawCircle(x, y - 80, 34, P(C("e8434a"))); cv.drawCircle(x, y - 80, 34, P(INK, stroke=4))
    text(cv, "QE", x, y - 68, 30, C("ffffff"), tf=TF_BLACK)
    text(cv, "QUICK EATS", x, y - 20, 18, C("141414"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(x + 20, y - 190, x + 60, y - 140), P(C("ffffff"))); cv.drawRect(skia.Rect(x + 20, y - 190, x + 60, y - 140), P(INK, stroke=3))
    for j in range(3): cv.drawLine(x + 26, y - 180 + j * 12, x + 54, y - 180 + j * 12, P(C("999999"), stroke=3))

# ---------------------------------------------------------------- flip (slow motion)
def flip_pos(t, st, gx):
    hx, hy = pan_pos(dict(st, handR=PAN_REST), gx); sx_, sy_ = hx + 130, hy - 8
    q = (t - FLIP[0]) / (LAND - FLIP[0])
    q = clamp(q)
    x = lerp(sx_, 600, q); y = sy_ - 560 * 4 * q * (1 - q) + (1600 - 40 - sy_) * q ** 2.2
    return x, y, 720 * q

def pickup_hand(cv, t):    # insert: floor close-up, hand grabs the chicken
    a0, a1 = PICK
    if not (a0 <= t < a1 + 0.1): return
    k = ss(a0, a0 + 0.12, t) * (1 - ss(a1 - 0.05, a1 + 0.1, t))
    cv.saveLayerAlpha(None, int(255 * k))
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("f2f2ec")))
    for r in range(8):
        for c in range(6):
            if (r + c) % 2 == 0: cv.drawRect(skia.Rect(c * 200, r * 260, c * 200 + 200, r * 260 + 260), P(C("3e4a5c")))
    q = ss(a0 + 0.1, a0 + 0.45, t); up = ss(a0 + 0.5, a1 - 0.05, t)
    cy = 1120 - 600 * up
    drumstick(cv, 540, cy, 3.2, burn(t), -20)
    for (dx, dy) in ((-160, 160), (150, 120), (40, 220)):  # dust specks
        cv.drawCircle(540 + dx, 1120 + dy, 10, P(C("8a7a5a", 1 - up)))
    hx, hy = 620, lerp(-100, 1060, q) - 600 * up
    cv.drawLine(hx + 30, -60, hx, hy - 60, P(INK, stroke=96)); cv.drawLine(hx + 30, -60, hx, hy - 60, P(WHITE, stroke=76))
    cv.drawCircle(hx, hy, 70, P(WHITE)); cv.drawCircle(hx, hy, 70, P(INK, stroke=12))
    cv.restore()

def pan_insert(cv, t):
    a0, a1 = LOOK
    if not (a0 <= t < a1): return
    a = min(1, (t - a0) / 0.15, (a1 - t) / 0.15)
    cv.saveLayerAlpha(None, int(255 * a))
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("1a1a1a")))
    cv.drawCircle(540, 1000, 470, P(C("ff8a2a", 0.15), blur=40))
    cv.drawOval(skia.Rect(60, 700, 1020, 1300), P(C("2b2b2b"))); cv.drawOval(skia.Rect(60, 700, 1020, 1300), P(INK, stroke=14))
    cv.drawOval(skia.Rect(130, 760, 950, 1230), P(C("3c3c3c")))
    drumstick(cv, 520, 990, 5.0, 1.0, -14)
    puffs(cv, t, 540, 900, 0.9, spread=200, n=9)
    cv.restore()

def later_card(cv, t):
    a0, a1 = LATER
    if not (a0 <= t < a1): return
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("2a1f4a")))
    for j in range(16):
        ang = j * math.pi / 8 + t * 0.6
        cv.drawPath(poly([(540, 960), (540 + 1400 * math.cos(ang), 960 + 1400 * math.sin(ang)), (540 + 1400 * math.cos(ang + 0.2), 960 + 1400 * math.sin(ang + 0.2))]), P(C("3a2d66")))
    k = ease_out_back(min(1, (t - a0) / 0.3), 2)
    cv.save(); cv.translate(540, 960); cv.rotate(-4); cv.scale(k, k)
    text(cv, "LATER THAT NIGHT…", 0, 0, 92, C("ffd23f"), tf=TF_BLACK, stroke=18, stroke_col=C("000000"))
    text(cv, "(kitchen: still smoking)", 0, 80, 44, C("ffffff"), tf=TF_B, stroke=10, stroke_col=C("000000"))
    cv.restore()

# ---------------------------------------------------------------- HUD
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK) or LATER[0] <= t < LATER[1]: return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    for (cx, label, lv, cols) in ((345, "SMOKE LEVEL", smoke(t), None), (735, "DANIEL'S CONFIDENCE", 1.0, "3a7bd5")):
        text(cv, label, cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        c2 = cols or ("e8262a" if lv > 0.7 else ("f39c12" if lv > 0.35 else "23a455"))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414" if cols is None else "ffffff", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, GX + 60, 830 if not dinner(t) else 1020)
def H_CU(t, z=1.85): return (z, girl_x(t) - 30, 820 if not dinner(t) else 1020)
TWO = (1.15, 560, 1040)
DTWO = (1.2, 560, 1090)

def camera(t):
    if t < S(0) + 0.2: return (lerp(1.25, 1.15, ss(0, S(0), t)), 560, 1040)
    if SUS[0] <= t < S(4) + 0.6: return (2.0, GX + 220, 820)                      # pan smoke
    if FLIP[0] <= t < FLIP[1] + 0.3:
        us = guy_state(t); x, y, _ = flip_pos(t, us, GX)
        q = ss(FLIP[0], FLIP[0] + 0.3, t)
        return (lerp(1.15, 1.6, q), lerp(560, x, 0.5 * q), lerp(1040, y, 0.6 * q))
    if ALARM[0] <= t < S(10): return (lerp(1.15, 1.35, ss(ALARM[0], S(10), t)), 640, 900)
    if TOWEL[0] <= t < TOWEL[1]: return (1.45, 660, 820)
    if TURN[0] <= t < S(17): return H_CU(t, lerp(1.8, 2.5, ss(TURN[0], S(17), t)))
    if S(17) <= t < DIN: return H_CU(t, 2.5)
    if DIN <= t < S(18): return DTWO
    if S(19) <= t < E(19) + 0.25: return (1.6, 200, 1000)                         # reveal: bag beside his chair
    if ALARM2 <= t < S(24): return (lerp(1.2, 1.0, ss(ALARM2, ALARM2 + 0.4, t)), 560, 1000)
    if S(24) <= t: return (lerp(1.25, 1.45, ss(S(24), TOTAL, t)), 560, 1060)
    shots = [(0, lambda t: TWO), (1, G_CU), (2, H_CU), (3, G_CU), (5, G_CU), (6, H_CU), (7, G_CU), (8, lambda t: H_CU(t, 2.2)), (9, G_CU), (10, lambda t: H_CU(t, 2.0)),
             (11, G_CU), (12, H_CU), (13, H_CU), (14, G_CU), (15, lambda t: H_CU(t, 2.3)), (16, G_CU),
             (18, H_CU), (20, lambda t: H_CU(t, 2.2)), (21, G_CU), (22, H_CU), (23, G_CU)]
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
    for a, amt in ((LAND, 14), (S(8), 10), (ALARM[0], 10), (S(10), 12), (S(15), 16), (S(20), 14), (ALARM2, 10), (S(24), 18)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    if alarm_on(t): return (2 * math.sin(t * 70), 2 * math.cos(t * 63))
    return (0, 0)

# ---------------------------------------------------------------- captions
HL = {0: {"DOING?": "y"}, 1: {"SURPRISE!": "y", "DINNER": "y"}, 2: {"COOK?": "y"}, 3: {"HARD": "y"}, 4: {"SMOKE": "b"}, 5: {"FLAVOUR": "y", "DEVELOPING.": "y"},
      6: {"DANIEL!": "b", "FOOD!": "y"}, 7: {"FIVE-SECOND": "y", "RULE!": "y"}, 8: {"NOT": "b", "SERVING": "b", "THAT!": "b"}, 9: {"TRUST": "y", "PROCESS.": "y"},
      10: {"BURNING?!": "b"}, 11: {"NOTHING!": "y", "EXTRA": "y", "SEASONING!": "y"}, 12: {"MOVE!": "b"}, 13: {"COMPLETELY": "b", "BLACK!": "b"},
      14: {"GRILLED.": "y"}, 15: {"CHARCOAL!": "b"}, 16: {"PAY": "y", "EXTRA": "y", "SMOKY": "y"}, 17: {"CLEANING": "b", "ENTIRE": "y", "KITCHEN.": "y"},
      18: {"WHERE": "y"}, 19: {"ORDERED": "y"}, 20: {"ORDERED": "b", "FOOD?!": "b"}, 21: {"NEVER": "y", "EVERYTHING.": "y"}, 22: {"KITCHEN?": "y"},
      23: {"ATMOSPHERE.": "y"}, 24: {"DANIEL!": "b"}}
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


TOP = ["When your boyfriend tries to cook for you…", "\"TRUST THE PROCESS.\""]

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

def beep(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    ph = int((t - t0) * 3)
    if (t * 3) % 1 > 0.7: return
    x, y, r = [(300, 560, -12), (780, 600, 10), (540, 520, -4)][ph % 3]
    cv.save(); cv.translate(x, y); cv.rotate(r)
    text(cv, "BEEP! BEEP!", 0, 0, 78, C("ff2a2a"), tf=TF_BLACK, stroke=16, stroke_col=C("ffffff"))
    cv.restore()

def countdown(cv, t):
    a0, a1 = S(7), PICK[1]
    if not (a0 <= t < a1): return
    n = 5 - int((t - a0) / ((a1 - a0) / 5))
    k = ease_out_back(min(1, ((t - a0) % ((a1 - a0) / 5)) / 0.15), 2.4)
    cv.save(); cv.translate(880, 640); cv.scale(k, k)
    cv.drawCircle(0, 0, 90, P(C("000000", 0.3), blur=10)); cv.drawCircle(0, 0, 86, P(C("ffd23f"))); cv.drawCircle(0, 0, 86, P(INK, stroke=8))
    text(cv, str(max(1, n)), 0, 40, 120, C("141414"), tf=TF_BLACK)
    cv.restore()

def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_kitchen(cv, t)
    us = guy_state(t); gs = girl_state(t); gx = girl_x(t)
    if dinner(t):
        puffs(cv, t, 330, 1150, smoke(t), spread=80)
        delivery_bag(cv, 110, 1162)
        chair(cv, GX, 1); chair(cv, HX, -1)
        MV.draw_person(cv, t, us, GX, "guy")
        MV.draw_person(cv, t, gs, HX, "girl")
        table(cv)
        pk = ease_out_back(min(1, max(0, (t - DIN) / 0.35)), 2)
        if pk > 0:
            nice_plate(cv, 480, 1222, pk); nice_plate(cv, 640, 1222, pk)
        candle(cv, t, 560, 1222)
    else:
        MV.draw_person(cv, t, us, GX, "guy")
        flying = FLIP[0] + 0.05 <= t < PICK[1]
        px, py = pan(cv, t, us, GX, food=not flying)
        puffs(cv, t, px, py - 20, smoke(t))
        if flying:
            x, y, r = flip_pos(t, us, GX)
            if t < LAND:
                for j in range(3): cv.drawLine(x - 30 + j * 30, y + 60, x - 30 + j * 30, y + 120, P(C("141414", 0.4), stroke=5))
            drumstick(cv, x, y, 0.8, burn(t), r if t < LAND else 160)
            if t >= LAND:
                for j in range(6):
                    a = j * math.pi / 3; d = 40 + 200 * min(1, (t - LAND) * 4)
                    cv.drawCircle(x + d * math.cos(a), y + 10 + 0.3 * d * math.sin(a), 6, P(C("8a5a2a", max(0, 1 - (t - LAND) * 2))))
        MV.draw_person(cv, t, gs, gx, "girl")
        if gs.get("towel"): towel(cv, t, gs, gx)
        haze(cv, t)
    cv.restore()
    # grade
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.3)], [0.6, 1])))
    if TURN[0] <= t < LATER[0]: cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 820, 900, [C("000000", 0), C("200000", 0.7)], [0.35, 1])))
    if alarm_on(t) and (t * 3) % 1 < 0.5: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ff2020", 0.16)))
    if FLIP[0] <= t < LAND + 0.15:                                                     # slow-mo look
        cv.drawRect(skia.Rect(0, 0, W, H), P(C("1a2a4a", 0.18)))
        cv.drawRect(skia.Rect(0, 0, W, 120), P(C("000000"))); cv.drawRect(skia.Rect(0, H - 120, W, H), P(C("000000")))
    pickup_hand(cv, t)
    pan_insert(cv, t)
    later_card(cv, t)
    if LATER[0] <= t < LATER[1]:
        if t >= BLACK: cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000")))
        return
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, S(1) + 0.3, S(2) + 0.3, "MASTERCHEF DANIEL", 486, col="ffffff", size=50)
    tag(cv, t, S(5) + 0.3, FLIP[0], "FLAVOUR STATUS: \"DEVELOPING\"", 486, col="8a8a8a", fg="ffffff", size=46)
    if FLIP[0] <= t < LAND + 0.15:
        text(cv, "SLOW MOTION  0.25x", 540, 80, 44, C("ffffff"), tf=TF_BLACK)
        if (t * 2) % 1 < 0.6: cv.drawCircle(150, 66, 14, P(C("ff2a2a")))
    if LAND <= t < S(7): stamp(cv, t, LAND, "SPLAT!", 760, 1180, col="8a5a2a", size=80, rot=-8)
    tag(cv, t, S(7), PICK[1], "5-SECOND RULE", 486, col="ffd23f", size=52)
    countdown(cv, t)
    beep(cv, t, ALARM[0], TOWEL[0])
    tag(cv, t, S(11) + 0.3, E(11) + 0.3, "\"EXTRA SEASONING\"", 486, col="141414", fg="ffffff", size=50)
    if TOWEL[0] <= t < TOWEL[1]: beep(cv, t, TOWEL[0], TOWEL[0] + 0.9)
    if LOOK[0] + 0.3 <= t < LOOK[1]: stamp(cv, t, LOOK[0] + 0.3, "CHARCOAL-ISH", 540, 600, col="141414", size=70, rot=-6)
    if S(15) + 0.2 <= t < E(15) + 0.4: stamp(cv, t, S(15) + 0.2, "100% CHARCOAL", 540, 640, size=72, rot=6)
    tag(cv, t, S(16) + 0.4, E(16) + 0.2, "PREMIUM SMOKY FLAVOUR™", 486, col="6c4bd8", fg="ffffff", size=46)
    tag(cv, t, E(17) - 0.4, LATER[0], "CLEANING DUTY: ASSIGNED", 486, col="e8262a", fg="ffffff", size=50)
    if S(19) + 0.3 <= t < S(20) + 0.2: stamp(cv, t, S(19) + 0.3, "DELIVERED", 180, 860, col="23a455", size=44, rot=-10)
    tag(cv, t, S(21) + 0.2, E(21) + 0.3, "COOKED: 0%   ORDERED: 100%", 486, col="23a455", fg="ffffff", size=44)
    tag(cv, t, S(23) + 0.2, ALARM2, "ATMOSPHERE: CREATED ✓", 486, col="ffd23f", size=50)
    beep(cv, t, ALARM2, BLACK)
    tag(cv, t, E(24) + 0.1, BLACK, "CHEF DANIEL: RETIRED", 486, col="141414", fg="ffffff", size=50)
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
