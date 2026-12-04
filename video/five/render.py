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
# ---- variant: shirt colour / collar + buttons / messy hair -> quiff
_s = open(os.path.join(HERE, "..", "mia", "render.py")).read()
def _rep(a, b):
    global _s
    assert a in _s, a; _s = _s.replace(a, b)
_rep('TEE = "7d8494" if friend else "161616"', 'TEE = st.get("tee") or ("7d8494" if friend else "161616")')
_rep('    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n',
     '    if st.get("collar"):\n'
     '        for by in (-196, -150, -104, -58):\n'
     '            bp_ = rot(0, by); cv.drawCircle(bp_[0], bp_[1], 7, P(C("e8e8e8"))); cv.drawCircle(bp_[0], bp_[1], 7, P(INK, stroke=3))\n'
     '        a_, b_ = rot(0, -236), rot(0, -30); cv.drawLine(a_[0], a_[1], b_[0], b_[1], P(INK, stroke=4))\n'
     '        for k in (-1, 1):\n'
     '            cp = poly([rot(k * 4, -246), rot(k * 66, -250), rot(k * 30, -192)]); cv.drawPath(cp, P(C(TEE))); cv.drawPath(cp, P(C("5a5a66"), stroke=5))\n'
     '    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n')
_rep('for (x0, c1, x1, y1) in ((-22, -40, -60, -150), (0, 0, 8, -160), (20, 40, 48, -148)):',
     'for (x0, c1, x1, y1) in (() if st.get("hair") == "quiff" else (((-22, -40, -60, -150), (0, 0, 8, -160), (20, 40, 48, -148), (-44, -90, -120, -110), (40, 80, 116, -100), (-8, -40, -34, -178), (8, 50, 74, -168), (-30, 10, 40, -170)) if st.get("hair") == "messy" else ((-22, -40, -60, -150), (0, 0, 8, -160), (20, 40, 48, -148)))):')
_rep('    if st.get("sweat"):\n',
     '    if st.get("hair") == "quiff":\n'
     '        q_ = skia.Path(); q_.moveTo(-74, -64); q_.cubicTo(-64, -176, 64, -196, 116, -112); q_.cubicTo(64, -144, 12, -124, 42, -86); q_.cubicTo(0, -112, -40, -102, -74, -64); q_.close()\n'
     '        cv.drawPath(q_, P(C("2a1a14"))); cv.drawPath(q_, P(INK, stroke=5))\n'
     '        cv.drawLine(-30, -120, 30, -150, P(C("ffffff", 0.5), stroke=5))\n'
     '    if st.get("sweat"):\n')
MV = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_v", loader=None)); MV.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_s, "mia_v", "exec"), MV.__dict__)

WHITE = C("ffffff")
GSEAT, GMIR, GDOOR, HX = 560.0, 440.0, 640.0, 880.0
GETUP = (E(4) + 0.05, S(5))
MONT = E(6) + 0.05
BEAT = (S(7) - MONT) / 3
BEATS = [MONT + j * BEAT for j in range(3)]
SHIRTON = E(8) + 0.1
QUIFF = E(12) + 0.15
POSE = (QUIFF, S(13))
WALK = (E(13) + 0.05, S(14))
CONF = (E(17), S(18))
LOOKCAM = (E(19) + 0.05, S(20))
PICK = (E(20) + 0.05, S(21))
CROUCH = PICK[0] + 0.75
RUN = (E(21) - 0.15, E(21) + 0.3)
SLAM = E(21) + 0.35
THROW = (E(21) + 0.3, E(21) + 0.62)
BLACK = TOTAL - 0.45
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (2, 6, 8, 11, 19, 21)
PILLOW_REST = (790.0, 1290.0)
TEE_W, TEE_K, TEE_B = "f2f2f2", "1d1d24", "3a7bd5"

def guy_x(t):
    x = lerp(GSEAT, GMIR, ss(GETUP[0] + 0.35, GETUP[1], t))
    x = lerp(x, GDOOR, ss(WALK[0], WALK[1], t))
    x = lerp(x, 700, ss(S(21), RUN[0], t))
    return lerp(x, 1400, ss(RUN[0], RUN[1], t))
def guy_rise(t): return ss(GETUP[0], GETUP[0] + 0.4, t)
def girl_x(t): return HX
def moving(fn, t): return abs(fn(t + 0.03) - fn(t - 0.03)) > 2

def girl_bob(t):
    if t < PICK[0]: return 0.0
    return -190 * ss(PICK[0], CROUCH, t) * (1 - ss(CROUCH + 0.2, CROUCH + 0.85, t))
def girl_lean(t):
    if t < PICK[0]: return 0.0
    return -16 * ss(PICK[0], CROUCH, t) * (1 - ss(CROUCH + 0.2, CROUCH + 0.85, t))

def shoulders(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    out = []
    for k in (-1, 1):
        px, py = k * s, -224
        out.append((x + px * math.cos(ln) - py * math.sin(ln), hip + px * math.sin(ln) + py * math.cos(ln)))
    return out
def hands_world(x, st, girl):
    shL, shR = shoulders(x, st, girl)
    return (shL[0] + st["handL"][0], shL[1] + st["handL"][1]), (shR[0] + st["handR"][0], shR[1] + st["handR"][1])
def neck_world(x, st):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    return x, hip - 250

def tee_col(t):
    if t < BEATS[0]: return TEE_W
    if t < S(7): return [TEE_K, TEE_B, TEE_K][min(2, int((t - BEATS[0]) / BEAT))]
    if t < SHIRTON: return TEE_K
    return TEE_K

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="smirk", grass="mouth", tilt=0, rise=guy_rise(t), hair="messy")
    st["blink"] = (t % 3.7) < 0.12
    st["tee"] = tee_col(t)
    if t < GETUP[0]:
        st.update(phone=True, handL=(115, 10), handR=(30, 150), look=(0.3, 0.7), mouth="smirk", brows=(6, 6), tilt=4)   # scrolling
        if S(1) <= t < E(1): st.update(handR=(120, -40), mouth="smirk")
        if S(2) <= t < S(3): st.update(look=(0.6, 0.5), brows=(14, 4))
        if S(3) <= t < E(3): st.update(look=(1.0, 0.0), handR=(130, -60), mouth="smile", eyes="happy", tilt=0)
        if S(4) <= t: st.update(look=(1.0, 0.0), brows=(20, 20), mouth="flat", tilt=0)
    if GETUP[0] <= t < S(5): st.update(look=(-1.0, 0.0), mouth="flat")
    if moving(guy_x, t) and t < RUN[0]: st["walk"] = t * 9
    if S(5) <= t < MONT:
        st.update(handL=(-130, -150), handR=(130, -150), look=(1.0, 0.0), brows=(16, 16), mouth="smile")
        if S(6) <= t: st.update(mouth="flat", brows=(18, 18), eyes="wide")
    if MONT <= t < S(7):
        st.update(handL=(60, -40), handR=(-60, -40), look=(-1.0, 0.0), brows=(2, 14), mouth="flat", tilt=-4 if int((t - MONT) / BEAT) % 2 else 4)
    if S(7) <= t < SHIRTON:
        st.update(handL=(60, -40), handR=(-60, -40), look=(0.0, 0.0), mouth="smirk")
        if S(7) + 1.0 <= t: st.update(brows=(-8, -8), eyes="n", tilt=-8)                              # mysterious smoulder
        if S(8) <= t: st.update(look=(1.0, 0.0), brows=(14, 14), mouth="flat", tilt=0)
    if SHIRTON <= t:
        st["collar"] = True
    if SHIRTON <= t < QUIFF:
        st.update(handR=(-30 + 26 * math.sin(t * 13), -255 + 10 * math.cos(t * 13)), look=(-1.0, 0.0), mouth="smirk", brows=(8, 8), comb=True)
        if S(9) <= t < E(9): st.update(eyes="n")
        if S(10) <= t < E(10): st.update(look=(1.0, 0.0), eyes="happy", mouth="smile")
        if S(11) <= t < E(11): st.update(eyes="closed", mouth="smirk")
        if S(12) <= t: st.update(look=(1.0, 0.0), handL=(-130, -60), brows=(20, 20), mouth="smile")
    if QUIFF <= t: st["hair"] = "quiff"
    if POSE[0] <= t < S(13):
        st.update(look=(-1.0, 0.0), eyes="happy", mouth="grin", handL=(-150, -110), handR=(-40, -60), tilt=-6)
    if S(13) <= t < WALK[0]: st.update(look=(1.0, 0.0), handR=(130, -160), eyes="happy", mouth="grin")
    if WALK[0] <= t: st.update(keys=True, look=(1.0, 0.0), mouth="smile")
    if S(14) <= t < E(14) + 0.2: st.update(handR=(130, -130 + 14 * math.sin(t * 30)), eyes="happy", mouth="grin", brows=(18, 18))
    if S(15) <= t < S(16): st.update(mouth="smile", brows=(12, 12))
    if S(16) <= t < E(16): st.update(handL=(-130, -60), brows=(20, 20), mouth="o")
    if S(17) <= t < E(17): st.update(mouth="flat", brows=(14, 14))
    if S(17) + 1.0 <= t < E(17): st.update(eyes="wide", brows=(22, 22))
    if CONF[0] <= t < S(18): st.update(look=(1.0, 0.0), eyes="n", brows=(22, -8), mouth="o", tilt=10)
    if S(18) <= t < E(18): st.update(handL=(-150, -40), handR=(150, -40), brows=(18, 18), mouth="flat", tilt=0)
    if S(19) <= t < E(19): st.update(eyes="wide", brows=(24, 24), mouth="o", lean=-8)
    if LOOKCAM[0] <= t < PICK[0]: st.update(look=(0.0, 0.0), eyes="n", brows=(4, 4), mouth="flat", lean=0)
    if S(20) <= t < PICK[0] and t > S(20) + 0.9: st.update(handR=(80, -230))
    if PICK[0] <= t < S(21): st.update(look=(1.0, 0.0), eyes="wide", brows=(26, 26), mouth="flat", sweat=True)
    if S(21) <= t: st.update(look=(1.0, 0.0), eyes="wide", brows=(26, 26), mouth="o", sweat=True, handL=(-120, -170), handR=(120, -170), lean=-6)
    if RUN[0] <= t: st.update(walk=t * 22, lean=12, handL=(-140, -60), handR=(140, 40))
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(60, 60), handR=(-60, 60), look=(-1.0, 0.0), brows=(-6, -6), mouth="flat", tilt=-4, rise=1.0)   # arms crossed by the door
    st["blink"] = (t % 4.1) < 0.12
    if t < E(0) + 0.3: st.update(handL=(-30, 175), handR=(30, 175), brows=(8, 8), mouth="smile", tilt=4)
    if S(0) <= t < E(0): st.update(handR=(-150, -60))
    if S(2) <= t < E(2): st.update(handR=(-160, -70), handL=(60, 60), brows=(-16, -16), mouth="o")
    if S(4) <= t < E(4): st.update(mouth="smirk", brows=(-10, 14), tilt=-8)
    if S(5) <= t < S(6): st.update(brows=(-12, -12))
    if S(6) <= t < E(6) + 0.3: st.update(handL=(-120, -170), handR=(120, -170), brows=(-22, -22), mouth="o", tilt=0)
    if MONT + 0.3 <= t < S(8): st.update(brows=(-16, -16), mouth="flat", look=(-1.0, 0.0))
    if S(8) <= t < E(8): st.update(handR=(-170, -80), handL=(60, 60), brows=(-24, -24), mouth="o", lean=-4)
    if S(9) <= t < E(9): st.update(handL=(-130, -60), handR=(130, -60), brows=(-18, 10), mouth="o")
    if E(9) <= t < S(11): st.update(brows=(-20, -20), mouth="flat")
    if S(11) <= t < E(11) + 0.2: st.update(handL=(-120, -190 + 12 * math.sin(t * 22)), handR=(120, -190 + 12 * math.cos(t * 22)), brows=(-28, -28), mouth="o", tilt=-8)
    if S(12) <= t < S(15): st.update(brows=(-22, -22), mouth="flat", eyes="n")
    if S(13) <= t < S(15): st.update(eyes="n", brows=(-6, -6), mouth="flat")
    if S(15) <= t < E(17): st.update(eyes="n", brows=(-10, -10), mouth="flat", tilt=-6)                     # calm. too calm.
    if S(17) <= t < E(17): st.update(mouth="smirk", brows=(-12, 8), handR=(-140, -40))
    if S(19) <= t < E(19) + 0.2: st.update(handL=(-130, -170), handR=(130, -170), brows=(-28, -28), mouth="o", lean=-6, tilt=0)
    if E(19) + 0.2 <= t < PICK[0]: st.update(brows=(-20, -20), mouth="flat", eyes="n")
    if PICK[0] <= t:
        st.update(bob=girl_bob(t), lean=girl_lean(t), eyes="n", brows=(-22, -22), mouth="smirk", tilt=-6, look=(-1.0, 0.2))
        shL, shR = shoulders(HX, st, True)
        if t < CROUCH:
            st.update(handL=(-20, 120), handR=(-80, 120))
        if CROUCH - 0.15 <= t:
            q = ss(CROUCH + 0.1, CROUCH + 0.85, t)
            tgt = (PILLOW_REST[0], PILLOW_REST[1]) if q <= 0 else (lerp(PILLOW_REST[0], HX + 10, q), lerp(PILLOW_REST[1], 900, q))
            st.update(handL=(tgt[0] - 70 - shL[0], tgt[1] - shL[1]), handR=(tgt[0] + 70 - shR[0], tgt[1] - shR[1]), pillow=True)
            if t > CROUCH + 0.85:
                st["handR"] = (st["handR"][0], st["handR"][1] + 8 * math.sin(t * 9)); st["handL"] = (st["handL"][0], st["handL"][1] + 8 * math.sin(t * 9))
    if S(21) <= t:
        st.update(handL=(40, -190), handR=(150, -210), pillow=True, lean=6, brows=(-26, -26), mouth="smirk")
    if THROW[0] <= t:
        st.update(handL=(-170, -120), handR=(-140, -150), pillow=False, lean=-10, mouth="o")
    if THROW[1] + 0.25 <= t:
        st.update(handL=(60, 60), handR=(-60, 60), lean=0, mouth="smile", eyes="happy", brows=(10, 10), tilt=8)
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- room
WARD = (20, 330)
MIRROR = skia.Rect(186, 610, 316, 1380)
DOOR = (895, 1065)
def door_k(t):
    return ss(S(21) + 0.5, RUN[0] + 0.05, t) * (1 - ss(SLAM - 0.08, SLAM, t))

def draw_room(cv, t):
    cv.drawRect(skia.Rect(-200, -400, W + 200, 1420), P(C("f0c9a8")))
    for i in range(12):
        cv.drawRect(skia.Rect(i * 100 + 40, -400, i * 100 + 52, 1420), P(C("ecc19d")))
    cv.drawRect(skia.Rect(-200, 1400, W + 200, 1430), P(C("ffffff"))); cv.drawLine(-200, 1430, W + 200, 1430, P(INK, stroke=5))
    cv.drawRect(skia.Rect(-200, 1430, W + 200, H + 300), P(C("b98a5e")))
    for y in (1500, 1600, 1720, 1860):
        cv.drawLine(-200, y, W + 200, y, P(C("a67a50"), stroke=5))
    # window (daylight)
    wr = skia.Rect(470, 560, 740, 900)
    cv.drawRRect(skia.RRect.MakeRectXY(wr, 10, 10), P(C("ffffff")))
    cv.drawRect(skia.Rect(486, 576, 724, 884), P(0, shader=lin(0, 576, 0, 884, [C("7fc8f8"), C("cdeeff")], [0, 1])))
    cv.drawCircle(670, 650, 38, P(C("ffe066")))
    for (cx, cy, s) in ((540, 700, 1.0), (640, 790, 0.8)):
        for (dx, dy, r) in ((-30, 0, 24), (0, -14, 30), (32, 0, 24)):
            cv.drawCircle(cx + dx * s, cy + dy * s, r * s, P(C("ffffff")))
    cv.drawLine(605, 576, 605, 884, P(C("ffffff"), stroke=10)); cv.drawLine(486, 730, 724, 730, P(C("ffffff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(wr, 10, 10), P(INK, stroke=7))
    for k, x0 in ((-1, 470), (1, 740)):
        cp = poly([(x0 - 40 * k * -1 - (0 if k < 0 else 0), 540), (x0 + 30 * k, 540), (x0 + 50 * k, 940), (x0 - 20 * k, 940)])
        cv.drawPath(cp, P(C("e86f7c"))); cv.drawPath(cp, P(INK, stroke=5))
    cv.drawLine(420, 540, 790, 540, P(INK, stroke=8))
    # wardrobe
    x0, x1 = WARD
    cv.drawRect(skia.Rect(x0, 560, x1, 1440), P(C("a8703f"))); cv.drawRect(skia.Rect(x0, 560, x1, 1440), P(INK, stroke=7))
    cv.drawRect(skia.Rect(x0 - 10, 540, x1 + 10, 575), P(C("8a5a32"))); cv.drawRect(skia.Rect(x0 - 10, 540, x1 + 10, 575), P(INK, stroke=6))
    cv.drawRect(skia.Rect(34, 600, 172, 1400), P(C("b97e4a"))); cv.drawRect(skia.Rect(34, 600, 172, 1400), P(INK, stroke=5))
    cv.drawRect(skia.Rect(54, 640, 152, 960), P(INK, stroke=3)); cv.drawRect(skia.Rect(54, 1010, 152, 1360), P(INK, stroke=3))
    cv.drawCircle(158, 1000, 10, P(C("e8c34a"))); cv.drawCircle(158, 1000, 10, P(INK, stroke=3))
    for xx in (x0 + 20, x1 - 20):
        cv.drawRect(skia.Rect(xx - 10, 1440, xx + 10, 1470), P(C("6a4426")))
    # clock
    wall_clock(cv, t)
    # bed (back)
    hb = skia.RRect.MakeRectXY(skia.Rect(370, 1010, 830, 1360), 60, 60)
    cv.drawRRect(hb, P(C("3d5a8f"))); cv.drawRRect(hb, P(INK, stroke=7))
    for xx in (470, 600, 730):
        cv.drawCircle(xx, 1080, 9, P(C("2c4370")))
    for xx in (480, 720):
        pr = skia.RRect.MakeRectXY(skia.Rect(xx - 95, 1170, xx + 95, 1300), 46, 46)
        cv.drawRRect(pr, P(C("fbfbff"))); cv.drawRRect(pr, P(INK, stroke=6))
    cv.drawRect(skia.Rect(350, 1300, 850, 1350), P(C("fbfbff"))); cv.drawRect(skia.Rect(350, 1300, 850, 1350), P(INK, stroke=6))
    bl = poly([(350, 1340), (850, 1340), (858, 1470), (342, 1470)])
    cv.drawPath(bl, P(C("e8a33d"))); cv.drawPath(bl, P(INK, stroke=6))
    for k in range(5):
        cv.drawLine(380 + k * 110, 1360, 370 + k * 112, 1460, P(C("f2bb5e"), stroke=10))
    for xx in (362, 838):
        cv.drawRect(skia.Rect(xx - 12, 1470, xx + 12, 1520), P(C("6a4426"))); cv.drawRect(skia.Rect(xx - 12, 1470, xx + 12, 1520), P(INK, stroke=4))
    # door
    draw_door(cv, t)
    # rug
    cv.drawOval(skia.Rect(330, 1640, 860, 1760), P(C("6fae9a"))); cv.drawOval(skia.Rect(330, 1640, 860, 1760), P(INK, stroke=5))
    cv.drawOval(skia.Rect(370, 1660, 820, 1740), P(C("8cc7b3"), stroke=6))

def draw_door(cv, t):
    k = door_k(t)
    x0, x1, y0, y1 = DOOR[0], DOOR[1], 620, 1430
    cv.drawRect(skia.Rect(x0 - 16, y0 - 16, x1 + 16, y1), P(C("8a5a3a"))); cv.drawRect(skia.Rect(x0 - 16, y0 - 16, x1 + 16, y1), P(INK, stroke=7))
    cv.drawRect(skia.Rect(x0, y0, x1, y1), P(0, shader=lin(0, y0, 0, y1, [C("3a3550"), C("5a5070")], [0, 1])))
    w = (x1 - x0) * (1 - 0.85 * k)
    cv.drawRect(skia.Rect(x1 - w, y0, x1, y1), P(C("f4f1ea"))); cv.drawRect(skia.Rect(x1 - w, y0, x1, y1), P(INK, stroke=6))
    if w > 80:
        for (a, b) in ((y0 + 40, y0 + 340), (y0 + 400, y1 - 50)):
            cv.drawRect(skia.Rect(x1 - w + 24, a, x1 - 24, b), P(INK, stroke=4))
        cv.drawCircle(x1 - w + 28, 1050, 13, P(C("e8c34a"))); cv.drawCircle(x1 - w + 28, 1050, 13, P(INK, stroke=4))

def wall_clock(cv, t):
    cx, cy, r = 980, 500, 58
    mins = wait_min(t)
    cv.drawCircle(cx, cy, r, P(C("ffffff"))); cv.drawCircle(cx, cy, r, P(INK, stroke=7))
    for j in range(12):
        a = j * math.pi / 6; cv.drawLine(cx + 44 * math.sin(a), cy - 44 * math.cos(a), cx + 50 * math.sin(a), cy - 50 * math.cos(a), P(INK, stroke=4))
    ma = math.radians(mins * 6); ha = math.radians(7 * 30 + mins * 0.5)
    cv.drawLine(cx, cy, cx + 42 * math.sin(ma), cy - 42 * math.cos(ma), P(INK, stroke=5))
    cv.drawLine(cx, cy, cx + 28 * math.sin(ha), cy - 28 * math.cos(ha), P(C("e8262a"), stroke=7))
    cv.drawCircle(cx, cy, 6, P(INK))

def wait_min(t):
    pts = [(0, 19.5), (S(2), 20.0), (S(5), 22.0), (MONT, 26.0), (S(7), 30.0), (SHIRTON, 33.0), (S(11), 40.0), (S(13), 40.6), (S(14), 41.0), (TOTAL, 41.8)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t < b: return lerp(va, vb, (t - a) / (b - a))
    return pts[-1][1]

def mirror_bg(cv):
    cv.drawRect(MIRROR, P(0, shader=lin(MIRROR.left(), MIRROR.top(), MIRROR.right(), MIRROR.bottom(), [C("cfe6ee"), C("a9cbd8")], [0, 1])))

def mirror_fx(cv):
    for (a, b) in ((40, 120), (140, 200)):
        cv.drawLine(MIRROR.left() + 10, MIRROR.top() + a + 60, MIRROR.left() + 70, MIRROR.top() + a, P(C("ffffff", 0.5), stroke=10))
    cv.drawRect(MIRROR, P(C("8a5a32"), stroke=12)); cv.drawRect(MIRROR, P(INK, stroke=4))

def hanger(cv, x, y, col):
    cv.drawLine(x, y - 22, x, y, P(INK, stroke=5)); cv.drawArc(skia.Rect(x - 10, y - 40, x + 10, y - 18), 180, 200, False, P(INK, stroke=5))
    hp = skia.Path(); hp.moveTo(x - 60, y + 30); hp.lineTo(x, y); hp.lineTo(x + 60, y + 30); cv.drawPath(hp, P(INK, stroke=6))
    g = poly([(x - 56, y + 30), (x + 56, y + 30), (x + 82, y + 62), (x + 58, y + 74), (x + 54, y + 160), (x - 54, y + 160), (x - 58, y + 74), (x - 82, y + 62)])
    cv.drawPath(g, P(C(col))); cv.drawPath(g, P(INK, stroke=5))
    for k in (-1, 1):
        cp = poly([(x + k * 4, y + 28), (x + k * 40, y + 26), (x + k * 18, y + 62)]); cv.drawPath(cp, P(C(col))); cv.drawPath(cp, P(C("5a5a66"), stroke=4))
    for by in (60, 95, 130): cv.drawCircle(x, y + by, 5, P(C("e8e8e8")))

def comb(cv, x, y):
    cv.save(); cv.translate(x, y); cv.rotate(-20)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-46, -12, 46, 4), 4, 4), P(C("e8262a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-46, -12, 46, 4), 4, 4), P(INK, stroke=4))
    for k in range(10): cv.drawLine(-40 + k * 9, 4, -40 + k * 9, 20, P(INK, stroke=4))
    cv.restore()

def keys(cv, x, y, t):
    sw = 14 * math.sin(t * 18)
    cv.drawCircle(x, y - 26, 14, P(C("d9b84a"), stroke=6)); cv.drawCircle(x, y - 26, 14, P(INK, stroke=2))
    for k, (dx, col) in enumerate(((-14, "d9b84a"), (12, "c0c4cc"))):
        cv.save(); cv.translate(x + dx, y - 14); cv.rotate(sw * (1 if k else -1) + (20 if k else -20))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-7, 0, 7, 50), 4, 4), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-7, 0, 7, 50), 4, 4), P(INK, stroke=3))
        cv.drawCircle(0, 0, 11, P(C(col))); cv.drawCircle(0, 0, 11, P(INK, stroke=3))
        cv.restore()

def pillow_shape(cv, x, y, rot, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect(-82, -58, 82, 58), 30, 30)
    cv.drawRRect(r, P(C("e86f7c"))); cv.drawRRect(r, P(INK, stroke=6))
    for k in (-1, 1): cv.drawCircle(k * 82, 0, 10, P(C("ffd23f"))); cv.drawCircle(k * 82, 0, 10, P(INK, stroke=3))
    cv.restore()

def crossbag(cv, x, st):
    shL, shR = shoulders(x, st, True)
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    bx, by = x + 104, hip - 30
    cv.drawLine(shL[0] + 20, shL[1] + 4, bx, by - 30, P(C("8a2c4a"), stroke=8))
    r = skia.RRect.MakeRectXY(skia.Rect(bx - 38, by - 34, bx + 38, by + 26), 12, 12)
    cv.drawRRect(r, P(C("c2185b"))); cv.drawRRect(r, P(INK, stroke=5)); cv.drawCircle(bx, by - 8, 6, P(C("ffd23f")))

def clothes_pile(cv, t):
    if t >= S(7) + 0.4:
        g = poly([(250, 1560), (360, 1550), (390, 1600), (330, 1625), (230, 1615)]); cv.drawPath(g, P(C(TEE_B))); cv.drawPath(g, P(INK, stroke=5))
        cv.drawLine(270, 1580, 340, 1590, P(C("2c62b0"), stroke=6))
    if t >= SHIRTON + 0.2:
        g = poly([(300, 1590), (420, 1575), (450, 1620), (380, 1645), (290, 1630)]); cv.drawPath(g, P(C(TEE_W))); cv.drawPath(g, P(INK, stroke=5))

def draw_guy(cv, t, st, x):
    MV.draw_person(cv, t, st, x, "guy")
    lh, rh = hands_world(x, st, False)
    if S(5) <= t < MONT:
        hanger(cv, lh[0], lh[1] - 4, TEE_K); hanger(cv, rh[0], rh[1] - 4, TEE_B)
    if MONT <= t < SHIRTON:
        nx, ny = neck_world(x, st)
        cv.drawArc(skia.Rect(nx - 12, ny - 30, nx + 12, ny - 6), 180, 200, False, P(INK, stroke=6))
        hp = skia.Path(); hp.moveTo(nx - 70, ny + 26); hp.lineTo(nx, ny - 6); hp.lineTo(nx + 70, ny + 26); cv.drawPath(hp, P(INK, stroke=6))
    if S(7) + 0.1 <= t < S(7) + 0.4:
        q = (t - S(7) - 0.1) / 0.3; hanger(cv, rh[0] + 60 * q, rh[1] + 300 * q * q, TEE_B)
    if st.get("comb"): comb(cv, rh[0], rh[1] - 10)
    if st.get("keys"): keys(cv, rh[0], rh[1], t)

def reflect(cv, t, st, x):
    if st["rise"] < 0.5 or x > 620 or t >= WALK[1]: return
    cv.save(); cv.clipRect(MIRROR)
    cx = MIRROR.centerX() - (x - GMIR) * 0.4
    cv.translate(cx, 1380); cv.scale(-0.72, 0.72); cv.translate(0, -1600)
    draw_guy(cv, t, st, 0)
    cv.restore()

def sparkles(cv, t, x, y, t0, dur=0.9, col="ffe24a", s0=1.0):
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur
    for j in range(8):
        an = j * 0.785 + q * 2; r = (60 + 120 * q) * s0
        px, py = x + r * math.cos(an), y + r * math.sin(an); s = (20 * (1 - q) + 5) * s0
        pts = [(px + s * math.cos(k * math.pi / 4) * (1 if k % 2 == 0 else 0.35), py + s * math.sin(k * math.pi / 4) * (1 if k % 2 == 0 else 0.35)) for k in range(8)]
        cv.drawPath(poly(pts), P(C(col, 1 - q)))

def qmarks(cv, t, x, y, t0, t1):
    if not (t0 <= t < t1): return
    for j, (dx, dy, s) in enumerate(((-70, 0, 70), (10, -40, 90), (90, 0, 66))):
        k = ease_out_back(min(1, max(0, (t - t0 - j * 0.12) * 5)))
        if k <= 0: continue
        text(cv, "?", x + dx, y + dy + 6 * math.sin(t * 6 + j), s * k, C("ffd23f"), tf=TF_BLACK, stroke=10, stroke_col=C("141414"))

# ---------------------------------------------------------------- HUD + cards
def patience(t):
    pts = [(0, 0.8), (S(2), 0.65), (S(4), 0.6), (S(6), 0.45), (S(8), 0.3), (S(9), 0.25), (S(11), 0.1), (S(13), 0.08), (S(19), 0.03), (PICK[0], 0.0), (TOTAL, 0.0)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t < b: return lerp(va, vb, ss(a, min(b, a + 0.4), t))
    return 0.0

def hud(cv, t):
    if not (S(0) + 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) - 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "DANIEL'S \"5 MINUTES\"", 330, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    m = wait_min(t); mm = int(m); sec = int((m - mm) * 60)
    flash = S(14) <= t < E(14) + 0.5 and (t * 5) % 1 < 0.5
    sw_x = 214
    cv.drawCircle(sw_x, y0 + 64, 20, P(C("ffffff", al))); cv.drawCircle(sw_x, y0 + 64, 20, P(C("141414", al), stroke=4)); cv.drawRect(skia.Rect(sw_x - 5, y0 + 36, sw_x + 5, y0 + 44), P(C("141414", al)))
    a_ = math.radians(t * 360 * 0.8); cv.drawLine(sw_x, y0 + 64, sw_x + 13 * math.sin(a_), y0 + 64 - 13 * math.cos(a_), P(C("e8262a", al), stroke=4))
    text(cv, f"{mm:02d}:{sec:02d}", 350, y0 + 84, 50, C("e8262a" if (flash or m >= 39.9) else "141414", al), tf=TF_BLACK)
    cv.drawLine(520, y0 + 14, 520, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "SOPHIA'S PATIENCE", 725, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lv = patience(t); bx0, bx1, by0, by1 = 560, 890, y0 + 46, y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
    col = "23a455" if lv > 0.5 else ("f39c12" if lv > 0.2 else "e8262a")
    if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(col, al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
    if lv < 0.02 and (t * 4) % 1 < 0.5: text(cv, "EMPTY", (bx0 + bx1) / 2, by1 - 8, 26, C("e8262a", al), tf=TF_BLACK)

def battery(cv, t, x, y):
    t0 = S(4) + 0.5
    if not (t0 <= t < E(4) + 0.9): return
    k = ease_out_back(min(1, (t - t0) * 4)); a = min(1, (E(4) + 0.9 - t) / 0.2)
    cv.save(); cv.translate(x, y); cv.rotate(-8); cv.scale(k, k)
    cv.saveLayerAlpha(None, int(255 * a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-90, -44, 90, 44), 14, 14), P(C("000000", 0.3), blur=8))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-90, -44, 90, 44), 14, 14), P(C("ffffff"))); cv.drawRect(skia.Rect(90, -16, 106, 16), P(INK))
    if (t * 4) % 1 < 0.6: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-80, -34, -64, 34), 5, 5), P(C("e8262a")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-90, -44, 90, 44), 14, 14), P(INK, stroke=7))
    text(cv, "1%", 14, 18, 52, C("e8262a"), tf=TF_BLACK)
    cv.restore(); cv.restore()

def hair_bar(cv, t):
    t0, t1 = S(9) + 0.3, QUIFF + 0.8
    if not (t0 <= t < t1): return
    a = min(1, (t - t0) * 5, (t1 - t) / 0.2)
    p = min(0.99, 0.99 * ss(t0, S(12) + 0.8, t) ** 0.6) if t < QUIFF else 1.0
    cv.save(); cv.translate(540, 486)
    cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-250, -50, 250, 50), 20, 20)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("141414")))
    lab = "HAIR: DONE!" if p >= 1 else "HAIR LOADING…"
    text(cv, lab, -230, -12, 30, C("ffffff"), tf=TF_BLACK, align="l")
    text(cv, f"{int(p * 100)}%", 230, -12, 30, C("ffd23f" if p < 1 else "4ade80"), tf=TF_BLACK, align="r")
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, 6, 230, 34), 10, 10), P(C("3a3a44")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, 6, -230 + 460 * p, 34), 10, 10), P(C("4ade80" if p >= 1 else "ffd23f")))
    cv.restore(); cv.restore()

def card(cv, t, t0, t1, y, draw):
    if not (t0 <= t < t1): return
    q = ease_out_back(min(1, (t - t0) * 4)); a = min(1, (t1 - t) / 0.2)
    cv.save(); cv.translate(540, y); cv.rotate(-3); cv.scale(q, q)
    cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-400, -120, 400, 120), 24, 24)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=7))
    draw(cv, t - t0)
    cv.restore(); cv.restore()

def timeline_card(cv, lt):
    text(cv, "WHO WAS ACTUALLY READY?", 0, -66, 36, C("141414"), tf=TF_BLACK)
    cv.drawLine(-300, 10, 300, 10, P(C("cccccc"), stroke=12))
    p = min(1, lt / 0.8)
    cv.drawLine(-300, 10, lerp(-300, 300, p), 10, P(C("e8262a"), stroke=12))
    for x, lab, col in ((-300, "SOPHIA", "ff7aa8"), (300, "DANIEL", "3a7bd5")):
        cv.drawCircle(x, 10, 22, P(C(col))); cv.drawCircle(x, 10, 22, P(INK, stroke=5))
        text(cv, lab, x, 82, 32, C(col), tf=TF_BLACK, stroke=6, stroke_col=C("141414"))
    if p > 0.5: chip(cv, 0, -4, "35 MIN", col="e8262a", fg="ffffff", size=34)

def math_card(cv, lt):
    text(cv, "35  +  5  =", -110, 30, 76, C("141414"), tf=TF_BLACK)
    if lt > 0.5:
        k = ease_out_back(min(1, (lt - 0.5) * 4))
        cv.save(); cv.translate(250, 6); cv.scale(k, k); text(cv, "40", 0, 24, 96, C("e8262a"), tf=TF_BLACK); cv.restore()
    text(cv, "MINUTES WASTED (TOGETHER)", 0, 96, 30, C("666666"), tf=TF_B)
    text(cv, "THE MATHS:", 0, -64, 30, C("3a7bd5"), tf=TF_BLACK)

def G_CU(t, z=1.85): return (z, guy_x(t) + 20, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 850 + 190 * ss(PICK[0], CROUCH, t) * (1 - ss(CROUCH + 0.2, CROUCH + 0.85, t)))
WIDE = (1.0, 540, 1130)
MIR = (1.55, 360, 990)

def camera(t):
    if t < S(0): return WIDE
    if GETUP[0] <= t < S(5): return (1.15, 560, 1080)
    if MONT <= t < S(7):
        j = min(2, int((t - MONT) / BEAT)); return (1.55 + 0.12 * j, 360, 990 - 10 * j)
    if SHIRTON <= t < S(9): return MIR
    if S(10) <= t < S(11): return MIR
    if POSE[0] <= t < S(13): return (1.75, 350, 960)
    if WALK[0] <= t < S(14): return (1.15, 620, 1080)
    if CONF[0] <= t < S(18): c = G_CU(t, lerp(2.0, 2.4, ss(CONF[0], S(18), t))); return (c[0], c[1], c[2] + 60)
    if LOOKCAM[0] <= t < PICK[0]: c = G_CU(t, lerp(2.0, 2.3, ss(LOOKCAM[0], PICK[0], t))); return (c[0], c[1], c[2] + 60)
    if PICK[0] <= t < S(21): return H_CU(t, lerp(1.7, 2.2, ss(PICK[0], S(21), t)))
    if S(21) <= t: return (1.2, 780, 1080)
    shots = [(0, lambda t: (1.15, 700, 1080)), (1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (5, lambda t: G_CU(t, 1.5)), (6, H_CU), (7, lambda t: G_CU(t, lerp(1.9, 2.3, ss(S(7), E(7), t)))),
             (8, lambda t: H_CU(t, 2.0)), (9, H_CU), (11, lambda t: H_CU(t, 2.0)), (12, G_CU), (13, G_CU), (14, lambda t: (1.3, 760, 1020)), (15, H_CU), (16, G_CU), (17, H_CU),
             (18, G_CU), (19, lambda t: H_CU(t, 2.1))]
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
    for a, amt in ((S(6), 8), (S(8), 8), (S(11), 14), (S(19), 16), (SLAM, 12), (THROW[1], 16)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"READY?": "y"}, 1: {"FIVE": "y", "MINUTES.": "y"}, 2: {"20": "b", "MINUTES": "b", "AGO!": "y"}, 3: {"WORD.": "y"}, 4: {"NEW": "y", "BATTERY.": "y"},
      5: {"BLACK": "y", "BLUE": "y"}, 6: {"WEAR": "b", "SOMETHING!": "b"}, 7: {"BLACK": "y", "MYSTERIOUS.": "y"}, 8: {"NOT": "b", "MYSTERIOUS.": "y", "DELAYING": "b", "LIVES!": "b"},
      9: {"HAIR": "y", "NOW?": "y"}, 10: {"APPEARANCE": "y", "MATTERS,": "y"}, 11: {"40": "b", "MINUTES!": "b"}, 12: {"LOOKING": "y", "THIS?": "y"}, 13: {"READY!": "y"},
      14: {"5": "y", "MINUTES.": "y"}, 15: {"DANIEL…": "y"}, 16: {"WHAT?": "y"}, 17: {"READY": "y", "35": "b", "MINUTES.": "b"}, 18: {"LEAVE?": "y"},
      19: {"WAITING": "b", "YOU!": "b"}, 20: {"BOTH": "y", "WASTED": "b", "40": "b", "MINUTES.": "b"}, 21: {"OUTSIDE!": "b"}}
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


TOP = ["When your boyfriend says \"5 minutes\"…", "40 MINUTES LATER…"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

MONT_LABELS = ["BLACK?", "BLUE?", "BLACK…?"]

def pillow_pos(t, gs):
    if t < CROUCH - 0.1: return PILLOW_REST + (0,)
    if gs.get("pillow"):
        lh, rh = hands_world(HX, gs, True)
        return ((lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2, 0)
    if t < THROW[1]:
        q = (t - THROW[0]) / (THROW[1] - THROW[0])
        return (lerp(860, 1010, q), lerp(820, 980, q) - 120 * math.sin(math.pi * q), 540 * q)
    q = min(1, (t - THROW[1]) / 0.4)
    return (1010 + 20 * q, lerp(980, 1560, q * q), 540 + 60 * q)

def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t)
    us = guy_state(t); ux = guy_x(t)
    gs = girl_state(t)
    mirror_bg(cv); reflect(cv, t, us, ux)
    sparkles(cv, t, MIRROR.centerX(), 760, QUIFF, 1.0, s0=0.6)
    mirror_fx(cv)
    clothes_pile(cv, t)
    px, py, pr = pillow_pos(t, gs)
    if t < CROUCH - 0.1: pillow_shape(cv, px, py, -8)
    if ux < 1300: draw_guy(cv, t, us, ux)
    MV.draw_person(cv, t, gs, HX, "girl"); crossbag(cv, HX, gs)
    if t >= CROUCH - 0.1: pillow_shape(cv, px, py, pr - 8 * (gs.get("pillow") is True))
    if RUN[0] <= t < RUN[1] + 0.2:
        for j in range(4):
            yy = 980 + j * 90; cv.drawLine(ux - 200 - 40 * j, yy, ux - 380 - 40 * j, yy, P(C("ffffff", 0.8), stroke=10))
    cv.restore()
    vig = "2a0a3a" if (S(7) + 1.0 <= t < S(8)) else ("200000" if PICK[0] <= t < S(21) else "1a1010")
    va = 0.75 if vig != "1a1010" else 0.35
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C(vig, va)], [0.5, 1])))
    for b in BEATS + [SHIRTON]:
        if b - 0.05 <= t < b + 0.1:
            cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.85 * (1 - abs(t - b) / 0.1))))
    for j, b in enumerate(BEATS):
        bubble(cv, t, b, b + BEAT, MONT_LABELS[j], 540, 1150, col="ffd23f" if j != 1 else "3a7bd5", fg="141414" if j != 1 else "ffffff", size=72, rot=-5 + 10 * (j % 2))
    draw_top(cv, t)
    hud(cv, t)
    battery(cv, t, 760, 640) if False else None
    tag(cv, t, S(4) + 0.4, E(4) + 0.9, "WORD: LOW BATTERY", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, S(7) + 1.0, S(8) + 0.3, "MYSTERIOUS MODE: ON", 486, col="5b2a86", fg="ffffff", size=50)
    tag(cv, t, S(8) + 0.3, E(8) + 0.3, "MYSTERIOUS MODE: DENIED", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, SHIRTON + 0.05, S(9) + 0.3, "SHIRT: ON", 486, col="23a455", fg="ffffff", size=54)
    hair_bar(cv, t)
    tag(cv, t, S(13), WALK[1], "READY!", 486, col="23a455", fg="ffffff", size=60)
    tag(cv, t, S(14) + 0.4, E(14) + 0.6, "TIME TAKEN: 41 MINUTES", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, PICK[0] + 0.3, S(21), "FINAL WARNING", 486, col="e8262a", fg="ffffff", size=56)
    tag(cv, t, THROW[1] + 0.5, BLACK, "DISCUSSION: MOVED OUTSIDE", 486, col="141414", fg="ffffff", size=50)
    if S(4) + 0.4 <= t < E(4) + 0.9 and z < 1.5: pass
    card(cv, t, S(17) + 1.2, S(18), 1120, timeline_card)
    card(cv, t, S(20) + 1.1, PICK[0] + 0.1, 1120, math_card)
    # in screen space: question marks over Daniel during confused hold
    if CONF[0] <= t < S(18):
        hx = (guy_x(t) - wx) * z + W / 2; hy = (720 - wy) * z + H / 2
        qmarks(cv, t, hx, max(560, hy), CONF[0], S(18))
    if THROW[1] <= t < THROW[1] + 0.8:
        bubble(cv, t, THROW[1], THROW[1] + 0.8, "THUD!", (1010 - wx) * z + W / 2 - 60, (900 - wy) * z + H / 2, col="ffd23f", fg="141414", size=80, rot=8)
    if SLAM - 0.05 <= t < SLAM + 0.6 and t < THROW[1]:
        pass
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
