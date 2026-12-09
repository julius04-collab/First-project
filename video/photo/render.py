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
GX, HX = 330.0, 760.0
LOOK1 = (E(2) + 0.05, E(3) + 0.1)
LOOK2 = (S(5), E(5) + 0.15)
CROUCH = (E(7) + 0.05, E(8) + 0.15)
TURN1 = (E(9) + 0.05, S(10))
RAPID = (E(12) + 0.05, S(13))
LOOK3 = (E(19) + 0.05, S(21))
LOWER = (E(24) + 0.05, S(25))
BLACK = TOTAL - 0.35
ANGRY = (10, 15, 17, 23)
CLICKS = [E(1) + 0.25, E(4) + 0.25, E(6) + 0.1, E(6) + 0.4, E(6) + 0.65, CROUCH[0] + 0.35, CROUCH[0] + 0.6, E(8) + 0.3, TURN1[0] + 0.35]
CLICKS += [RAPID[0] + 0.03 + j * (RAPID[1] - RAPID[0] - 0.12) / 38 for j in range(38)]          # -> 47
CLICKS += [E(18) + 0.3]                                                                           # 48: "the one"
def count(t):
    n = 0; ta = -9
    for c in CLICKS:
        if t >= c: n += 1; ta = c
    return n, ta
def flash(t):
    for c in CLICKS:
        if c <= t < c + 0.12: return 1 - (t - c) / 0.12
    return 0
def patience(t):
    n, _ = count(t)
    v = 1 - n / 48 * 0.9
    if t >= S(25): v = lerp(v, 0, ss(S(25), E(25), t))
    return max(0, v)

POSES = [dict(handL=(40, -170), handR=(-60, 150), eyes="happy", mouth="grin", tilt=10),                     # peace up
         dict(handL=(60, 150), handR=(-30, 160), eyes="n", mouth="smile", tilt=-8, look=(-0.4, 0)),        # hand on hip
         dict(handL=(60, -100), handR=(-60, -100), eyes="happy", mouth="smile", tilt=6),                   # frame face
         dict(handL=(130, -160), handR=(-130, -160), eyes="n", mouth="grin", tilt=0),                      # arms up
         dict(handL=(-30, -120), handR=(-60, 150), eyes="closed", mouth="smile", tilt=14),                 # hair touch
         dict(handL=(60, 150), handR=(-170, -60), eyes="n", mouth="smile", tilt=-6, look=(-1, 0)),         # pointing
         dict(handL=(20, -60), handR=(-20, -60), eyes="happy", mouth="o", tilt=-10),                       # kissy face
         dict(handL=(150, 0), handR=(-150, 0), eyes="happy", mouth="grin", tilt=4)]                        # ta-da

# ---------------------------------------------------------------- characters
PH_L, PH_R = (134, 30), (-54, 30)
def guy_state(t):
    st = dict(handL=PH_L, handR=PH_R, look=(1.0, 0.0), brows=(12, 12), mouth="smile", grass="mouth", tilt=0, rise=1.0, phone2=True, dx=0)
    st["blink"] = (t % 3.7) < 0.12
    tired = clamp((count(t)[0] - 9) / 38)
    st["bob"] = 2 * math.sin(t * 2.0) + 10 * tired
    st["lean"] = 5 * tired
    if t < S(1): st.update(handL=(-40, 160), handR=(40, 160), phone2=False)
    if S(1) <= t < E(1) + 0.1:
        k = ss(S(1), E(1), t); st.update(handL=lerp2((-40, 160), PH_L, k), handR=lerp2((40, 160), PH_R, k), phone2=k > 0.5, mouth="smile")
    if S(4) <= t < E(4): st.update(eyes="n", mouth="smile", brows=(10, 10))
    if S(6) <= t < E(6): st.update(eyes="happy", mouth="smirk", tilt=-6)
    if CROUCH[0] <= t < CROUCH[1]:
        k = ss(CROUCH[0], CROUCH[0] + 0.3, t) * (1 - ss(E(8), E(8) + 0.15, t))
        st.update(rise=lerp(1.0, 0.25, k), handL=lerp2(PH_L, (134, -120), k), handR=lerp2(PH_R, (-54, -120), k), look=(0.8, -0.6) if k > 0.5 else (1.0, 0.0), sweat=k > 0.5)
    if TURN1[0] <= t < S(12):
        st["dx"] = -50 * ss(TURN1[0], TURN1[0] + 0.3, t) + 110 * ss(E(10), E(10) + 0.3, t)
        st["tilt"] = -6 if t < E(10) else 6
    if S(10) <= t < E(10) + 0.2: st.update(eyes="wide", brows=(20, 20), mouth="o")
    if S(11) <= t < E(11): st.update(handL=(-150, -110), phone2=False, handR=(-40, -40), eyes="wide", brows=(22, 4), mouth="o", phone1=True)
    if RAPID[0] <= t < RAPID[1]: st.update(eyes="closed" if (t * 9) % 1 < 0.5 else "n", brows=(4, 4), mouth="flat", sweat=True)
    if S(13) <= t: st.update(sweat=True, brows=(18, 18), mouth="flat")
    if S(13) <= t < E(13): st.update(handL=(-150, -110), handR=PH_R, phone2=False, phone_r=True, eyes="wide", mouth="o")
    if S(15) <= t < E(15): st.update(handL=(-160, -60), handR=PH_R, phone2=False, phone_r=True, eyes="n", brows=(24, 24))
    if S(16) <= t < S(17): st.update(eyes="n", brows=(-10, -10), mouth="flat")
    if S(17) <= t < E(17): st.update(handL=(-150, -120), handR=PH_R, phone2=False, phone_r=True, eyes="wide", brows=(-20, -20), tilt=-8)
    if S(18) <= t < S(20): st.update(eyes="n", brows=(4, 4), mouth="flat", sweat=True)
    if S(20) <= t < S(22): st.update(eyes="n", brows=(16, 16), mouth="flat")
    if S(21) <= t < E(21): st.update(eyes="wide", mouth="o", tilt=8)
    if S(22) <= t < S(24): st.update(eyes="wide", brows=(22, 22), mouth="flat")
    if S(23) <= t < E(23): st.update(handL=(-160, -130), handR=PH_R, phone2=False, phone_r=True, eyes="wide", brows=(-26, -26), mouth="o", tilt=-6)
    if S(24) <= t: st.update(eyes="n", brows=(10, 10), mouth="flat")
    if LOWER[0] <= t:
        k = ss(LOWER[0], S(25) + 0.8, t)
        st.update(handL=lerp2(PH_L, (-30, 190), k), handR=lerp2(PH_R, (30, 190), k), phone2=k < 0.5, phone_r=k >= 0.5, eyes="closed" if t >= S(25) else "n",
                  brows=(-4, -4), mouth="flat", lean=8 * k + 5, bob=10 + 30 * k, tilt=-10 * k)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(60, 150), handR=(-60, 150), look=(-1.0, 0.0), brows=(10, 10), mouth="smile", tilt=4, rise=1.0)
    st["blink"] = (t % 4.1) < 0.12
    n, ta = count(t)
    def pose(i, closed=False):
        p = dict(POSES[i % len(POSES)]); p.setdefault("look", (-0.2, 0.0))
        if closed: p["eyes"] = "closed"
        st.update(p)
    if t < S(0): st.update(eyes="happy", mouth="grin")
    if S(0) <= t < E(0): st.update(handR=(-170, -40), eyes="n", brows=(14, 14))
    if E(0) <= t < S(2): pose(0, closed=(E(1) + 0.15 <= t < E(1) + 0.4))                       # blinks on the photo
    if S(2) <= t < E(3) + 0.1: st.update(handR=(-170, -20), eyes="n", look=(-1.0, 0.2), brows=(14, 14), mouth="flat" if t > S(3) else "smile")
    if E(3) + 0.1 <= t < S(5): pose(2)
    if S(5) <= t < E(5) + 0.15: st.update(handR=(-170, -60), brows=(-14, 10), mouth="flat", eyes="n", look=(-1.0, 0.0))
    if E(5) + 0.15 <= t < S(7): pose(n)
    if S(7) <= t < E(7): st.update(handR=(-150, 120), eyes="n", look=(-1.0, 0.4), brows=(14, 14))
    if E(7) <= t < S(8): pose(3)
    if S(8) <= t < E(8): st.update(handR=(-170, -110), eyes="n", brows=(-10, 14), mouth="o", look=(-1.0, 0.4))
    if E(8) <= t < S(9): pose(5)
    if S(9) <= t < E(9): st.update(handR=(-150, -20), handL=(60, 150), eyes="n", brows=(14, 14), mouth="smile")
    if E(9) <= t < S(10): pose(1)
    if S(10) <= t < E(10) + 0.2: st.update(handR=(-180, -80), eyes="n", brows=(-24, -24), mouth="o", tilt=-8, look=(-1.0, 0))
    if E(10) + 0.2 <= t < S(12): st.update(handL=(60, 150), handR=(-30, 160), eyes="n", brows=(-10, 10), mouth="flat", look=(-1.0, 0))
    if S(12) <= t < RAPID[0]: pose(6)
    if RAPID[0] <= t < S(13): pose(n)
    if S(13) <= t < S(18):
        st.update(eyes="n", brows=(10, 10), mouth="smile", look=(-1.0, 0.0))
        if S(14) <= t < E(14): st.update(handL=(120, -80), handR=(-120, -80), brows=(-12, 14), mouth="o")
        if S(15) <= t < S(16): st.update(brows=(-6, 14), mouth="flat")
        if S(16) <= t < E(16): st.update(handR=(-170, -50), brows=(-20, -20), mouth="o", tilt=-6)
        if S(17) <= t: st.update(brows=(-14, 10), mouth="flat")
    if S(18) <= t < S(19): pose(7) if t > E(18) - 0.3 else st.update(eyes="happy", mouth="grin", handL=(120, -80), handR=(-120, -80))
    if S(19) <= t < S(20): st.update(eyes="happy", mouth="grin", handR=(-170, -20), brows=(16, 16))
    if LOOK3[0] - 0.3 <= t < S(22): st.update(eyes="n", look=(-0.6, 0.5), brows=(4, 18), mouth="flat", handR=(-60, -60), handL=(60, 150))
    if S(22) <= t < S(24): st.update(eyes="wide", look=(-1.0, 0), brows=(-16, 14), mouth="o", handR=(-180, -60))
    if S(24) <= t: st.update(eyes="happy", mouth="grin", brows=(14, 14), handR=(-170, -50), tilt=8)
    if E(24) - 0.6 <= t: st.update(handL=(40, -190), handR=(-60, 150), stick=True, eyes="happy", mouth="grin", look=(-0.3, -0.3))   # selfie stick
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- set (golden hour, outside a restaurant)
def draw_street(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1500), P(0, shader=lin(0, 0, 0, 1500, [C("ffb36b"), C("ffd9a0")])))
    # brick facade
    cv.drawRect(skia.Rect(0, 360, W, 1500), P(C("b5523b")))
    for r, y in enumerate(range(360, 1500, 40)):
        cv.drawLine(0, y, W, y, P(C("9a4230"), stroke=3))
        for x in range(-40 if r % 2 else 0, W, 80): cv.drawLine(x, y, x, y + 40, P(C("9a4230"), stroke=3))
    # awning
    for j in range(10):
        x0 = j * 108
        cv.drawPath(poly([(x0, 560), (x0 + 108, 560), (x0 + 108, 660), (x0, 660)]), P(C("1f5e3b" if j % 2 == 0 else "f4efe2")))
    for j in range(10):
        p = skia.Path(); p.moveTo(j * 108, 660); p.quadTo(j * 108 + 54, 710, j * 108 + 108, 660); p.close()
        cv.drawPath(p, P(C("1f5e3b" if j % 2 == 0 else "f4efe2"))); cv.drawPath(p, P(INK, stroke=4))
    cv.drawLine(0, 560, W, 560, P(INK, stroke=6)); cv.drawLine(0, 660, W, 660, P(INK, stroke=4))
    # sign
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(330, 430, 750, 530), 14, 14), P(C("1a1a1a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(330, 430, 750, 530), 14, 14), P(C("e8c66a"), stroke=6))
    text(cv, "LA BELLA LUNA", 540, 500, 54, C("f6d77a"), tf=TF_BLACK)
    # warm windows + door
    for (x0, x1) in ((40, 300), (780, 1040)):
        cv.drawRect(skia.Rect(x0, 760, x1, 1220), P(0, shader=lin(0, 760, 0, 1220, [C("ffe6a8"), C("ffb860")])))
        cv.drawRect(skia.Rect(x0, 760, x1, 1220), P(INK, stroke=8))
        cv.drawLine((x0 + x1) / 2, 760, (x0 + x1) / 2, 1220, P(INK, stroke=5))
        for k in range(3): cv.drawCircle(x0 + 60 + k * 70, 1000, 14, P(C("fff4cc", 0.9), blur=4))
    cv.drawRect(skia.Rect(420, 760, 660, 1340), P(C("3a2418"))); cv.drawRect(skia.Rect(420, 760, 660, 1340), P(INK, stroke=8))
    cv.drawRect(skia.Rect(450, 800, 630, 1050), P(C("ffcf80"))); cv.drawRect(skia.Rect(450, 800, 630, 1050), P(INK, stroke=5))
    cv.drawCircle(625, 1110, 10, P(C("e8c66a")))
    # string lights
    p = skia.Path(); p.moveTo(0, 380); p.quadTo(540, 470, W, 380); cv.drawPath(p, P(INK, stroke=3))
    for j in range(13):
        x = j * 90 + 10; q = x / W; y = 380 + 4 * 45 * q * (1 - q) * 1.0 + 2
        cv.drawCircle(x, y + 12, 9, P(C("fff2b0"))); cv.drawCircle(x, y + 12, 22, P(C("ffe28a", 0.3 + 0.1 * math.sin(t * 3 + j)), blur=8))
    # topiaries
    for x in (360, 720):
        cv.drawPath(poly([(x - 50, 1340), (x + 50, 1340), (x + 40, 1440), (x - 40, 1440)]), P(C("e9e2d4"))); cv.drawPath(poly([(x - 50, 1340), (x + 50, 1340), (x + 40, 1440), (x - 40, 1440)]), P(INK, stroke=5))
        cv.drawRect(skia.Rect(x - 5, 1200, x + 5, 1340), P(C("6a4a2a")))
        cv.drawCircle(x, 1170, 70, P(C("3f8f4f"))); cv.drawCircle(x, 1170, 70, P(INK, stroke=5))
    # sidewalk
    cv.drawRect(skia.Rect(0, 1440, W, H), P(C("c8c2b8"))); cv.drawLine(0, 1440, W, 1440, P(INK, stroke=6))
    for x in range(0, W, 180): cv.drawLine(x, 1440, x - 120, H, P(C("aaa49a"), stroke=4))
    cv.drawLine(0, 1700, W, 1700, P(C("aaa49a"), stroke=4))
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(900, 300, 1100, [C("fff0c0", 0.25), C("fff0c0", 0)], [0, 1])))

def hand_pos(st, gx, side, girl=False):
    hip = MV.SEAT - 18 - st.get("bob", 0) - 200 * st["rise"]
    off = 84 if girl else 94
    h = st["handL"] if side < 0 else st["handR"]
    lean = math.radians(st.get("lean", 0))
    sx, sy = side * off, -224
    rx, ry = sx * math.cos(lean) - sy * math.sin(lean), hip + sx * math.sin(lean) + sy * math.cos(lean)
    return gx + rx + h[0], ry + h[1]

def phone_prop(cv, t, x, y, flash_a=0):
    r = skia.RRect.MakeRectXY(skia.Rect(x - 34, y - 60, x + 34, y + 60), 12, 12)
    cv.drawRRect(r, P(C("2b2b38"))); cv.drawRRect(r, P(INK, stroke=5))
    cv.drawCircle(x + 14, y - 38, 9, P(C("101018"))); cv.drawCircle(x + 14, y - 38, 9, P(C("8a8fa0"), stroke=3))
    cv.drawCircle(x - 12, y - 40, 5, P(C("ffffff") if flash_a > 0 else C("cfcfcf")))
    if flash_a > 0: cv.drawCircle(x - 12, y - 40, 120 * flash_a + 20, P(C("ffffff", 0.8 * flash_a), blur=20))

def selfie_stick(cv, t, st, gx):
    hx, hy = hand_pos(st, gx, -1, True)
    ex, ey = hx - 170, hy - 230
    cv.drawLine(hx, hy, ex, ey, P(INK, stroke=12)); cv.drawLine(hx, hy, ex, ey, P(C("9aa0ad"), stroke=6))
    phone_prop(cv, t, ex, ey - 30)
    cv.drawCircle(hx, hy, 16, P(WHITE)); cv.drawCircle(hx, hy, 16, P(INK, stroke=5))

def draw_guy(cv, t, us):
    gx = GX + us.get("dx", 0)
    MV.draw_person(cv, t, us, gx, "guy")
    if us.get("phone2"):
        a = hand_pos(us, gx, -1); b = hand_pos(us, gx, 1)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 10
        phone_prop(cv, t, mx, my, flash(t))
        for h in (a, b): cv.drawCircle(h[0] + (8 if h is a else -8), h[1], 16, P(WHITE)); cv.drawCircle(h[0] + (8 if h is a else -8), h[1], 16, P(INK, stroke=5))
    elif us.get("phone_r"):
        b = hand_pos(us, gx, 1); phone_prop(cv, t, b[0], b[1] - 40)
        cv.drawCircle(b[0], b[1], 16, P(WHITE)); cv.drawCircle(b[0], b[1], 16, P(INK, stroke=5))
    elif us.get("phone1"):
        b = hand_pos(us, gx, 1); phone_prop(cv, t, b[0], b[1] - 40)
        cv.drawCircle(b[0], b[1], 16, P(WHITE)); cv.drawCircle(b[0], b[1], 16, P(INK, stroke=5))

# ---------------------------------------------------------------- phone screen insert
def phone_insert(cv, t, t0, t1, kind):
    if not (t0 <= t < t1): return
    a = min(1, (t - t0) / 0.15, (t1 - t) / 0.15); k = ease_out_back(min(1, (t - t0) / 0.3), 1.8)
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000", 0.45 * a)))
    cv.save(); cv.translate(540, 1000); cv.rotate(-3); cv.scale(k, k)
    cv.saveLayerAlpha(None, int(255 * a))
    body = skia.RRect.MakeRectXY(skia.Rect(-280, -520, 280, 520), 56, 56)
    cv.drawRRect(body, P(C("000000", 0.4), blur=20)); cv.drawRRect(body, P(C("1c1c24"))); cv.drawRRect(body, P(INK, stroke=8))
    scr = skia.Rect(-250, -470, 250, 470)
    cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(scr, 34, 34))
    cv.drawRect(scr, P(0, shader=lin(0, -470, 0, 470, [C("ffb36b"), C("b5523b")])))
    for r, y in enumerate(range(-470, 470, 40)): cv.drawLine(-250, y, 250, y, P(C("9a4230"), stroke=3))
    zoom = 1.0
    if kind == "alone":
        zoom = lerp(1.0, 1.35, ss(t0 + 0.5, t0 + 1.4, t))
    cv.save(); cv.scale(zoom, zoom)
    cv.save(); cv.scale(0.85, 0.85); cv.translate(-HX, -1130)
    st = dict(handL=(60, 150), handR=(-60, 150), look=(0.0, 0.0), brows=(10, 10), mouth="smile", tilt=4, rise=1.0, amp=0)
    x = HX
    if kind == "closed": st.update(POSES[0]); st["eyes"] = "closed"; st["look"] = (0, 0)
    if kind == "weird": st.update(POSES[2]); st.update(mouth="grin", eyes="wide", brows=(-20, 26), tilt=-14)
    if kind == "alone": st.update(POSES[7]); st["look"] = (0, 0); x = HX + 80
    cv.translate(x - HX, 0)
    MV.draw_person(cv, t, st, HX, "girl")
    cv.restore()
    if kind == "alone" and t > t0 + 1.0:
        qa = min(1, (t - t0 - 1.0) * 3)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, -330, -20, 300), 20, 20), P(C("ffffff", 0.25 * qa)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, -330, -20, 300), 20, 20), P(C("ffffff", 0.9 * qa), stroke=6))
        text(cv, "?", -125, 40 + 10 * math.sin(t * 6), 200, C("ffffff", qa), tf=TF_BLACK, stroke=14, stroke_col=C("141414", qa))
    cv.restore()
    cv.restore()
    # camera UI
    cv.drawCircle(0, 430, 44, P(C("ffffff"))); cv.drawCircle(0, 430, 54, P(C("ffffff"), stroke=6))
    text(cv, f"PHOTO {count(t)[0]}/{count(t)[0]}", 0, -420, 30, C("ffffff"), tf=TF_BLACK, stroke=6, stroke_col=C("000000"))
    cv.restore(); cv.restore()
    label, col = {"closed": ("EYES: CLOSED", "e8262a"), "weird": ("SMILE: WEIRD", "e8262a"), "alone": ("DANIEL: NOT FOUND", "141414")}[kind]
    if t > t0 + (0.35 if kind != "alone" else 1.2): stamp(cv, t, t0 + (0.35 if kind != "alone" else 1.2), label, 540, 620 if kind != "alone" else 560, col=col, size=64, rot=-8)

def polaroids(cv, t):          # each photo flies off as a little polaroid
    for j, c in enumerate(CLICKS):
        lt = t - c
        if not (0 <= lt < 0.8): continue
        q = lt / 0.8
        x = lerp(330, 960 + 40 * math.sin(j), q); y = lerp(820, 1150 - 80 * (j % 3), q)
        cv.save(); cv.translate(x, y); cv.rotate(-10 + 20 * math.sin(j * 1.7) + 30 * q); s = lerp(0.4, 1.0, min(1, q * 3)); cv.scale(s, s)
        al = 1 - max(0, q - 0.7) / 0.3
        cv.drawRect(skia.Rect(-60, -70, 60, 70), P(C("ffffff", al))); cv.drawRect(skia.Rect(-60, -70, 60, 70), P(C("141414", al), stroke=4))
        cv.drawRect(skia.Rect(-50, -60, 50, 30), P(C("ffb36b", al)))
        cv.drawCircle(0, -20, 18, P(C("ffffff", al))); cv.drawCircle(0, -20, 18, P(C("141414", al), stroke=3))
        cv.drawRect(skia.Rect(-14, 0, 14, 30), P(C("ffcf3f", al)))
        cv.restore()

# ---------------------------------------------------------------- HUD
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "PHOTOS TAKEN", 345, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    n, ta = count(t); k = 1 + 0.45 * max(0, 1 - (t - ta) * 6)
    cv.save(); cv.translate(345, y0 + 82); cv.scale(k, k)
    text(cv, str(n), 0, 0, 50, C("e8262a" if n >= 20 else "141414", al), tf=TF_BLACK); cv.restore()
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "DANIEL'S PATIENCE", 735, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lv = patience(t); bx0, bx1, by0, by1 = 575, 895, y0 + 46, y0 + 80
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
    if t < S(0): return (lerp(1.3, 1.15, ss(0, S(0), t)), 560, 1040)
    if CROUCH[0] <= t < E(8): return (1.3, 560, 1080)
    if TURN1[0] <= t < S(13): return TWO if t < E(11) + 0.2 else H_CU(t, 1.4)
    if RAPID[0] <= t < S(13): return TWO
    if LOOK3[0] <= t < S(21): return H_CU(t, 2.0)
    if LOWER[0] <= t: return (lerp(1.85, 2.3, ss(LOWER[0], TOTAL, t)), GX + 60, 860)
    shots = [(0, lambda t: H_CU(t, 1.6)), (1, G_CU), (2, H_CU), (4, G_CU), (5, H_CU), (6, G_CU), (7, lambda t: TWO), (8, lambda t: TWO), (9, lambda t: TWO),
             (12, lambda t: H_CU(t, 1.6)), (13, lambda t: G_CU(t, 2.0)), (14, H_CU), (15, G_CU), (16, lambda t: H_CU(t, 2.1)), (17, lambda t: G_CU(t, 2.2)),
             (18, lambda t: TWO), (19, H_CU), (21, G_CU), (22, lambda t: H_CU(t, 2.1)), (23, lambda t: G_CU(t, 2.3)), (24, lambda t: TWO)]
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
    for a, amt in ((S(10), 10), (S(13), 12), (S(15), 10), (S(17), 12), (S(23), 18)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"PICTURE": "y"}, 1: {"SURE.": "y"}, 2: {"SEE.": "y"}, 3: {"CLOSED.": "b", "ANOTHER.": "y"}, 4: {"OKAY.": "y"}, 5: {"WEIRD.": "b", "AGAIN!": "y"},
      6: {"GOT": "y", "THIS.": "y"}, 7: {"DOWN": "y", "HERE.": "y"}, 8: {"LOW.": "b", "STAND": "y", "UP!": "y"}, 9: {"LEFT.": "y"}, 10: {"YOUR": "b", "LEFT!": "b"},
      11: {"ONE": "y", "LEFT!": "y"}, 12: {"ONE": "y", "MORE!": "y"}, 13: {"47": "b", "PICTURES!": "y"}, 14: {"PERFECT!": "y"}, 15: {"PASSPORT!": "b"},
      16: {"FOCUS?": "y"}, 17: {"BREAKFAST!": "b"}, 18: {"ONE.": "y", "TAKE": "y", "IT!": "y"}, 19: {"PERFECT!": "y"}, 20: {"WHERE": "y", "YOU?": "y"},
      21: {"WHAT?": "y"}, 22: {"NOT": "b", "PICTURE!": "y"}, 23: {"PHOTOGRAPHER!": "b"}, 24: {"COUPLE": "y", "PICTURE.": "y"}, 25: {"VACATION": "y"}}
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
    draw_street(cv, t)
    us = guy_state(t); gs = girl_state(t)
    draw_guy(cv, t, us)
    MV.draw_person(cv, t, gs, HX, "girl")
    if gs.get("stick"): selfie_stick(cv, t, gs, HX)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("2a1008", 0.3)], [0.6, 1])))
    if RAPID[0] <= t < RAPID[1]:
        for j in range(10):
            y = (j * 211 + t * 3000) % H; cv.drawLine(0, y, W, y, P(C("ffffff", 0.18), stroke=3))
    fa = flash(t)
    if fa > 0: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.75 * fa)))
    if LOWER[0] <= t: cv.drawRect(skia.Rect(0, 0, W, H), P(C("101830", 0.25 * ss(LOWER[0], TOTAL, t))))
    polaroids(cv, t)
    draw_top(cv, t)
    hud(cv, t)
    phone_insert(cv, t, LOOK1[0], LOOK1[1], "closed")
    phone_insert(cv, t, LOOK2[0], LOOK2[1], "weird")
    tag(cv, t, E(6) + 0.05, S(7), "POSE MODE: ACTIVATED", 486, col="ff6b9d", fg="ffffff", size=50)
    tag(cv, t, CROUCH[0] + 0.2, E(7) + 1.0, "LOW ANGLE", 486, col="ffffff", size=50)
    tag(cv, t, S(8), E(8) + 0.2, "TOO LOW ❌".replace(" ❌", ""), 486, col="e8262a", fg="ffffff", size=50)
    if S(10) <= t < S(12):
        bubble(cv, t, S(10) + 0.1, S(12), "WHICH LEFT?!", 300, 600, col="ffd23f", size=60, rot=-8)
    tag(cv, t, S(12) + 0.3, S(13), "RAPID FIRE MODE", 486, col="e8262a", fg="ffffff", size=52)
    if S(13) + 0.4 <= t < S(14) + 0.3: stamp(cv, t, S(13) + 0.4, "47 PHOTOS", 540, 640, size=80, rot=-6)
    tag(cv, t, S(15) + 0.3, E(15) + 0.3, "NOT A PASSPORT OFFICE", 486, col="3a7bd5", fg="ffffff", size=48)
    tag(cv, t, S(17) + 0.3, E(17) + 0.4, "FOCUSED SINCE: 8:00 AM", 486, col="141414", fg="ffffff", size=48)
    if E(18) + 0.3 <= t < S(19) + 0.4: bubble(cv, t, E(18) + 0.3, S(19) + 0.4, "THE ONE ✨".replace(" ✨", "!"), 760, 600, col="ffd23f", size=64, rot=6)
    phone_insert(cv, t, LOOK3[0], LOOK3[1], "alone")
    tag(cv, t, E(24) - 0.4, LOWER[1] + 0.3, "COUPLE PICTURE: REQUIRED", 486, col="ff6b9d", fg="ffffff", size=48)
    tag(cv, t, S(25) + 0.2, BLACK, "VACATION: REQUESTED", 486, col="141414", fg="ffffff", size=50)
    draw_caption(cv, t)
    if t >= BLACK: cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000")))
def stamp(cv, t, t0, label, x, y, col="e8262a", size=60, rot=-10):
    if t < t0: return
    k = 1 + 1.2 * max(0, 1 - (t - t0) * 5)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
    f = skia.Font(TF_BLACK, size); w = f.measureText(label) + 50
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -size * 0.85, w / 2, size * 0.45), 14, 14)
    cv.drawRRect(r, P(C("ffffff", 0.92))); cv.drawRRect(r, P(C(col), stroke=8))
    text(cv, label, 0, 0, size, C(col), tf=TF_BLACK)
    cv.restore()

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


TOP = ["When he's jealous of your celebrity crush…", "\"I CAN BE FAMOUS TOO!\""]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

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

TOP = ["When she wants ONE more picture…", "\"OKAY, ONE MORE!\""]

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
