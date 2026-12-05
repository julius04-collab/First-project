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
WHITE = C("ffffff")
GX, HX0, HXT = 330.0, 740.0, 640.0
INS_A = (S(0) + 0.5, S(3) - 0.05)
STARE = (E(5), S(6))
FOOD = (S(9) + 0.4, S(9) + 2.1)
DATE = (S(9) + 2.1, S(10) + 0.3)
INS_C = (S(14) + 0.4, E(14) + 0.1)
FREEZE = (E(14) + 0.1, S(15))
TAKE = (E(19) + 0.1, E(19) + 0.9)
INS_D = (E(20) + 0.15, S(23) + 0.2)
LIKE0 = E(20) + 0.3
LOOK = (E(24) + 0.05, S(25))
BLACK = TOTAL - 0.45
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (8, 10, 18, 23)

def guy_x(t): return GX
def girl_x(t): return lerp(HX0, HXT, ss(TAKE[0] - 0.2, TAKE[0] + 0.3, t)) if t < TAKE[1] else lerp(HXT, 700, ss(TAKE[1], TAKE[1] + 0.5, t))
def likes(t):
    if t < LIKE0: return 0
    d = t - LIKE0; return int(2.5 * d + 2.2 * d ** 2.6)

def guy_state(t):
    st = dict(handL=(115, 60), handR=REST_R, look=(0.3, 0.6), brows=(6, 6), mouth="smirk", grass="mouth", tilt=-6, rise=0.0, lean=-6, phone=True)
    st["blink"] = (t % 3.7) < 0.12
    if S(0) <= t: st.update(look=(1.0, 0.0), tilt=0, lean=0)
    if S(1) <= t < E(1): st.update(brows=(14, 14), mouth="flat")
    if S(3) <= t < E(3): st.update(handR=(140, -60), mouth="smile", eyes="happy", brows=(14, 14))
    if S(4) <= t < S(5): st.update(brows=(12, 12), mouth="flat")
    if S(5) <= t < E(5): st.update(handR=(140, -80), mouth="smile", brows=(16, 16))
    if STARE[0] <= t < S(6): st.update(mouth="smile", eyes="happy", brows=(16, 16), handR=REST_R)
    if S(6) <= t < S(7): st.update(eyes="wide", brows=(20, 20), mouth="flat")
    if S(7) <= t < E(7): st.update(handR=(160, -40), brows=(18, 18), mouth="flat")
    if S(8) <= t < S(9): st.update(eyes="wide", brows=(22, 22), mouth="o", lean=-6)
    if S(9) <= t < E(9) + 0.4: st.update(handR=(140, -150), brows=(18, 18), mouth="smirk", eyes="n")
    if S(10) <= t < S(11): st.update(eyes="wide", brows=(24, 24), mouth="o", lean=-8)
    if S(11) <= t < E(11): st.update(handR=(150, -100 + 20 * math.sin(t * 9)), handL=(115, 60), brows=(18, 18), mouth="flat")
    if S(12) <= t < S(13): st.update(brows=(10, 10), mouth="smile")
    if S(13) <= t < E(13): st.update(handR=(140, -150), eyes="happy", mouth="grin", brows=(18, 18))
    if S(14) <= t < E(14): st.update(eyes="happy", mouth="grin", brows=(18, 18))
    if S(14) + 1.2 <= t < S(15): st.update(eyes="wide", brows=(26, 26), mouth="flat", sweat=True, lean=0)       # freeze
    if S(15) <= t < S(17): st.update(eyes="wide", brows=(24, 24), mouth="flat", sweat=True)
    if S(17) <= t < E(17): st.update(handR=(150, -80), brows=(20, 20), mouth="smile", sweat=True)
    if S(18) <= t < S(19): st.update(eyes="wide", brows=(26, 26), mouth="o", lean=-10, sweat=True)
    if S(19) <= t < E(19): st.update(look=(0.0, 0.0), eyes="n", brows=(-4, 10), mouth="smirk", tilt=6, handR=(140, -70))   # smooth
    if TAKE[0] <= t:
        q = ss(TAKE[0], TAKE[0] + 0.35, t)
        st.update(handL=(lerp(115, 230, q), lerp(60, -40, q)), look=(1.0, 0.0), eyes="wide", brows=(20, 20), mouth="o", tilt=0)
        if t >= TAKE[0] + 0.4: st.update(phone=False, handL=(lerp(230, -30, ss(TAKE[0] + 0.5, TAKE[1], t)), lerp(-40, 175, ss(TAKE[0] + 0.5, TAKE[1], t))))
    if S(20) <= t: st.update(mouth="flat", brows=(16, 16), eyes="n")
    if S(21) <= t < E(21): st.update(handL=(-130, -80), handR=(140, -80), brows=(22, 22), mouth="o", eyes="wide")
    if E(21) <= t: st.update(eyes="wide", brows=(24, 24), mouth="flat", sweat=True, look=(1.0, 0.3))
    if S(23) <= t < E(23): st.update(handL=(-140, -170), handR=(140, -170), brows=(28, 28), mouth="o", lean=-6)
    if S(24) <= t < E(24): st.update(eyes="wide", mouth="flat", brows=(24, 24), handL=REST_L, handR=REST_R)
    if LOOK[0] <= t: st.update(look=(0.0, 0.0), eyes="n", brows=(-14, -14), mouth="flat", tilt=-6, sweat=False, lean=6)   # defeated
    if t >= LOOK[0] + 0.3 + (S(25) - LOOK[0]): st.update(tilt=-10)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(30, 120), handR=(-110, 0), look=(0.3, 0.6), brows=(8, 8), mouth="flat", tilt=6, rise=0.0, phone=True)
    st["blink"] = (t % 4.1) < 0.12
    if S(0) - 0.4 <= t < S(3): st.update(handR=(-210, -70), look=(-1.0, 0.0), brows=(-10, 14), mouth="flat", tilt=-4)   # turns screen to him
    if S(0) <= t < E(0): st.update(brows=(-14, 10))
    if S(3) <= t: st.update(look=(-1.0, 0.0), tilt=-4)
    if S(4) <= t < E(4): st.update(brows=(-12, 8), mouth="o")
    if STARE[0] <= t < S(6): st.update(eyes="n", brows=(-6, -6), mouth="flat", tilt=-10)      # the stare
    if S(6) <= t < E(6): st.update(brows=(-14, 6), mouth="smirk")
    if S(8) <= t < E(8): st.update(handL=(-120, -120), handR=(-200, -60), brows=(-24, -24), mouth="o", tilt=0)
    if S(9) <= t < S(10): st.update(brows=(-16, -16), mouth="flat")
    if S(10) <= t < E(10) + 0.2: st.update(handL=(-130, -170), handR=(130, -170), phone=True, brows=(-28, -28), mouth="o", tilt=0)
    if S(11) <= t < S(12): st.update(handL=(60, 60), handR=(-60, 60), brows=(-18, -18), mouth="flat")
    if S(12) <= t < S(14): st.update(handL=(30, 120), handR=(-110, 0), brows=(10, 10), mouth="smile", eyes="happy", tilt=6)   # sweet trap
    if S(14) <= t < E(14): st.update(eyes="n", brows=(-10, -10), mouth="smirk", tilt=-6)
    if FREEZE[0] <= t < S(17): st.update(eyes="n", brows=(-12, -12), mouth="flat", tilt=-8)
    if S(16) <= t < E(16): st.update(mouth="smirk")
    if S(18) <= t < E(18) + 0.2: st.update(handL=(-130, -170), handR=(130, -170), brows=(-28, -28), mouth="o", tilt=0)
    if E(18) + 0.2 <= t < TAKE[0]: st.update(handL=(60, 60), handR=(-60, 60), brows=(-18, -18), mouth="flat", eyes="n", phone=False)
    if TAKE[0] <= t:
        q = ss(TAKE[0], TAKE[0] + 0.35, t)
        st.update(phone=t >= TAKE[0] + 0.4, handR=(lerp(-60, -200, q), lerp(60, -50, q)), handL=(30, 120), lean=-14 * q, eyes="n", brows=(-10, -10), mouth="smirk")
        if t >= TAKE[0] + 0.4:
            r = ss(TAKE[0] + 0.4, TAKE[1], t)
            st.update(handR=(lerp(-200, -110, r), lerp(-50, 0, r)), lean=-14 * (1 - r))
    if TAKE[1] <= t: st.update(handR=(-110, 0), look=(0.0, 0.6), eyes="n", brows=(-8, 10), mouth="smirk", tilt=6)
    if LIKE0 <= t < E(24): st.update(handL=(-10 + 14 * math.sin(t * 30), -10))                   # tap tap tap
    if S(20) <= t < E(20): st.update(look=(-1.0, 0.0))
    if S(22) <= t < E(22): st.update(look=(-1.0, 0.0), eyes="happy", mouth="smile", brows=(14, 14))
    if S(24) <= t < E(24): st.update(look=(-1.0, 0.0), eyes="happy", mouth="smile", brows=(16, 16), tilt=8)
    if E(24) <= t: st.update(look=(0.0, 0.6), mouth="smirk", eyes="n")
    st["amp"] = amp("H", t)
    return st

def shoulders(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    return [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]

# ---------------------------------------------------------------- room (night, lavender walls, teal couch)
def draw_room(cv, t):
    cv.drawRect(skia.Rect(-200, -400, W + 200, 1420), P(C("b8a6d9")))
    for i in range(12):
        cv.drawRect(skia.Rect(i * 100 + 30, -400, i * 100 + 40, 1420), P(C("ae9bd1")))
    # framed pictures (fitting!)
    for (x0, y0, x1, y1, col) in ((120, 520, 330, 720, "ffd36e"), (380, 560, 520, 700, "7ec8a0"), (600, 500, 780, 680, "ff8fa8")):
        cv.drawRect(skia.Rect(x0, y0, x1, y1), P(C("ffffff"))); cv.drawRect(skia.Rect(x0, y0, x1, y1), P(INK, stroke=6))
        cv.drawRect(skia.Rect(x0 + 14, y0 + 14, x1 - 14, y1 - 14), P(C(col)))
        heart_(cv, (x0 + x1) / 2, (y0 + y1) / 2, 0.9, "ffffff")
    # string lights
    pth = skia.Path(); pth.moveTo(-20, 400); pth.quadTo(270, 470, 540, 410); pth.quadTo(810, 470, 1100, 400)
    cv.drawPath(pth, P(C("3a3040"), stroke=4))
    for j in range(13):
        x = -20 + j * 93; y = 400 + 40 * math.sin(math.pi * ((x + 20) % 560) / 560) + 6
        col = ["ffd36e", "ff8fa8", "8fd3ff"][j % 3]; on = 0.6 + 0.4 * math.sin(t * 3 + j)
        cv.drawCircle(x, y + 12, 26, P(C(col, 0.3 * on), blur=12)); cv.drawCircle(x, y + 12, 11, P(C(col)))
    # floor lamp right
    cv.drawRect(skia.Rect(1000, 640, 1012, 1420), P(C("3a3040")))
    cv.drawPath(poly([(940, 640), (1070, 640), (1040, 540), (970, 540)]), P(C("ffe2a0"))); cv.drawPath(poly([(940, 640), (1070, 640), (1040, 540), (970, 540)]), P(INK, stroke=6))
    cv.drawCircle(1005, 660, 240, P(C("ffe2a0", 0.25), blur=60))
    cv.drawRect(skia.Rect(-200, 1400, W + 200, 1430), P(C("ffffff"))); cv.drawLine(-200, 1430, W + 200, 1430, P(INK, stroke=5))
    cv.drawRect(skia.Rect(-200, 1430, W + 200, H + 300), P(C("6d5a4a")))
    for i in range(8):
        cv.drawLine(-200, 1470 + i * 64, W + 200, 1470 + i * 64, P(C("5e4c3e"), stroke=4))
    cv.drawOval(skia.Rect(80, 1660, 1000, 1900), P(C("e8a33d"))); cv.drawOval(skia.Rect(80, 1660, 1000, 1900), P(INK, stroke=6))

def couch_back(cv):
    r = skia.RRect.MakeRectXY(skia.Rect(90, 1000, 990, 1330), 60, 60)
    cv.drawRRect(r, P(C("2f8f88"))); cv.drawRRect(r, P(INK, stroke=7))
    for x in (390, 690): cv.drawLine(x, 1030, x, 1300, P(C("27766f"), stroke=6))
    for (x, col) in ((180, "ffd36e"),):
        cv.save(); cv.translate(x, 1180); cv.rotate(-8)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 28, 28), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 28, 28), P(INK, stroke=6))
        cv.restore()

def couch_front(cv):
    cv.drawOval(skia.Rect(70, 1590, 1010, 1660), P(C("000000", 0.25), blur=14))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(110, 1330, 970, 1440), 30, 30), P(C("38a69e"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(110, 1330, 970, 1440), 30, 30), P(INK, stroke=7))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(90, 1430, 990, 1560), 24, 24), P(C("27766f"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(90, 1430, 990, 1560), 24, 24), P(INK, stroke=7))
    for x in (40, 960):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1180, x + 90, 1560), 40, 40), P(C("2f8f88"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1180, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (130, 950): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("3a2a20")))

def heart_(cv, x, y, s, col="ff3b5c", ink=True):
    p = skia.Path(); p.moveTo(x, y + 18 * s); p.cubicTo(x - 40 * s, y - 8 * s, x - 24 * s, y - 40 * s, x, y - 20 * s); p.cubicTo(x + 24 * s, y - 40 * s, x + 40 * s, y - 8 * s, x, y + 18 * s)
    cv.drawPath(p, P(C(col)))
    if ink: cv.drawPath(p, P(INK, stroke=max(2, 4 * s)))

def lap_phone(cv, t, x):
    if t < TAKE[0] + 0.4: return
    px, py = x + 70, 1318
    glow = LIKE0 <= t < E(24) + 0.5
    cv.save(); cv.translate(px, py); cv.rotate(-12)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-44, -18, 44, 18), 8, 8), P(C("2b2b38")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-38, -13, 38, 13), 5, 5), P(C("8fd3ff" if glow else "3a4a6a")))
    cv.restore()
    if glow:
        if int(t * 12) % 2: cv.drawCircle(px, py, 60, P(C("8fd3ff", 0.35), blur=16))
        rate = 3 + 9 * min(1, (t - LIKE0) / 4)
        for j in range(14):
            ph = (t * rate / 6 + j / 14) % 1
            hx = px + 120 * math.sin(j * 2.3 + ph * 3) * ph; hy = py - 20 - 520 * ph
            heart_(cv, hx, hy, 0.6 + 0.5 * ph, "ff3b5c")

# ---------------------------------------------------------------- phone inserts
def phone_frame(cv, t, t0, t1, draw, cx=540, cy=1010, s=1.0, rot=-3):
    if not (t0 <= t < t1): return
    k = ease_out_back(min(1, (t - t0) / 0.3)); a = min(1, (t1 - t) / 0.15)
    cv.save(); cv.saveLayerAlpha(None, int(255 * a))
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000", 0.35)))
    cv.translate(cx, cy); cv.rotate(rot); cv.scale(s * k, s * k)
    body = skia.RRect.MakeRectXY(skia.Rect(-250, -470, 250, 470), 56, 56)
    cv.drawRRect(body, P(C("000000", 0.4), blur=20)); cv.drawRRect(body, P(C("1d1d26"))); cv.drawRRect(body, P(INK, stroke=8))
    scr = skia.Rect(-226, -440, 226, 440)
    cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(scr, 36, 36))
    cv.drawRect(scr, P(C("ffffff")))
    draw(cv, t - t0)
    cv.restore()
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -432, 60, -406), 13, 13), P(C("1d1d26")))
    cv.restore(); cv.restore()

def app_bar(cv, title="InstaSnap"):
    cv.drawRect(skia.Rect(-226, -440, 226, -350), P(C("ffffff"))); cv.drawLine(-226, -350, 226, -350, P(C("dddddd"), stroke=3))
    text(cv, title, -200, -372, 36, C("141414"), tf=TF_BLACK, align="l")
    heart_(cv, 150, -385, 0.6, "ffffff"); cv.drawCircle(195, -385, 14, P(INK, stroke=4))

def post(cv, lt, user, avatar, photo, liked_by, caption, liked=True, like_t=0.5, sub=None):
    app_bar(cv)
    cv.drawCircle(-180, -305, 28, P(C(avatar))); cv.drawCircle(-180, -305, 28, P(INK, stroke=4))
    text(cv, user, -138, -294, 28, C("141414"), tf=TF_BLACK, align="l")
    if sub: text(cv, sub, -138, -266, 20, C("888888"), tf=TF_B, align="l")
    cv.save(); cv.clipRect(skia.Rect(-226, -260, 226, 192)); photo(cv, lt); cv.restore()
    on = liked and lt >= like_t
    k = 1 + 0.5 * math.sin(math.pi * min(1, max(0, (lt - like_t) / 0.3))) if on else 1
    heart_(cv, -186, 236, 0.85 * k, "ff3b5c" if on else "ffffff")
    cv.drawCircle(-110, 236, 18, P(INK, stroke=5)); cv.drawPath(poly([(-50, 222), (-14, 236), (-50, 250)]), P(INK, stroke=5))
    if on and lt < like_t + 0.6:
        q = (lt - like_t) / 0.6; heart_(cv, 0, -40, 2.4 * ease_out_back(min(1, q * 3)), "ffffff", ink=False) if q < 0.8 else None
    text(cv, liked_by, -200, 300, 24, C("141414"), tf=TF_BLACK, align="l")
    text(cv, caption, -200, 340, 24, C("444444"), tf=TF_B, align="l")

def photo_beach(cv, lt):
    cv.drawRect(skia.Rect(-226, -260, 226, 192), P(0, shader=lin(0, -260, 0, 60, [C("ff9a6b"), C("ffd56b")], [0, 1])))
    cv.drawCircle(80, 0, 70, P(C("fff2b0")))
    cv.drawRect(skia.Rect(-226, 40, 226, 192), P(C("3aa0c9"))); cv.drawRect(skia.Rect(-226, 130, 226, 192), P(C("f2d49b")))
    for y in (70, 100): cv.drawLine(-200, y, 200, y + 6, P(C("ffffff", 0.6), stroke=4))
    # generic figure with a sunhat, back turned
    cv.drawPath(poly([(-90, 40), (-30, 40), (-14, 150), (-106, 150)]), P(C("ffffff"))); cv.drawPath(poly([(-90, 40), (-30, 40), (-14, 150), (-106, 150)]), P(INK, stroke=4))
    cv.drawCircle(-60, 0, 34, P(C("3a2a20"))); cv.drawCircle(-60, 0, 34, P(INK, stroke=4))
    cv.drawOval(skia.Rect(-120, -40, 0, -12), P(C("e8c070"))); cv.drawOval(skia.Rect(-120, -40, 0, -12), P(INK, stroke=4))
    cv.drawOval(skia.Rect(-88, -70, -32, -24), P(C("e8c070"))); cv.drawOval(skia.Rect(-88, -70, -32, -24), P(INK, stroke=4))

def photo_pizza(cv, lt):
    cv.drawRect(skia.Rect(-226, -260, 226, 192), P(C("f4e2c4")))
    for i in range(6): cv.drawLine(-226 + i * 90, -260, -226 + i * 90, 192, P(C("e8d0a8"), stroke=20))
    cv.drawCircle(0, -30, 170, P(C("ffffff"))); cv.drawCircle(0, -30, 170, P(INK, stroke=5))
    cv.drawCircle(0, -30, 140, P(C("e8a33d"))); cv.drawCircle(0, -30, 120, P(C("f2c94c"))); cv.drawCircle(0, -30, 140, P(INK, stroke=5))
    for (dx, dy) in ((-50, -70), (40, -90), (60, 10), (-30, 30), (-70, -10), (10, -30)):
        cv.drawCircle(dx, dy - 30, 18, P(C("d6402f"))); cv.drawCircle(dx, dy - 30, 18, P(INK, stroke=3))
    for a in range(0, 360, 60):
        r = math.radians(a); cv.drawLine(0, -30, 140 * math.cos(r), -30 + 140 * math.sin(r), P(C("c98a2a"), stroke=3))

def photo_selfie(cv, lt):
    cv.drawRect(skia.Rect(-226, -260, 226, 192), P(0, shader=lin(0, -260, 0, 192, [C("ffb3c6"), C("ffd9e3")], [0, 1])))
    st = dict(handL=(-30, 175), handR=(-20, -230), look=(0.0, 0.0), brows=(14, 14), mouth="smile", eyes="happy", tilt=8, rise=1.0)
    cv.save(); cv.translate(0, -20); cv.scale(0.62, 0.62); cv.translate(0, -720)
    M.draw_person(cv, 0, st, 0, "girl")
    cv.restore()
    for (x, y) in ((-160, -200), (170, -150), (150, 100)): heart_(cv, x, y, 0.8, "ffffff")

def ins_a(cv, lt):
    post(cv, lt, "sunset.sasha", "ff9a6b", photo_beach, "Liked by daniel_grass and 3,201 others", "golden hour hits different", True, 9.0 if False else (S(2) + 0.7 - INS_A[0]))
    if lt > S(2) + 0.9 - INS_A[0]:
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-212, 276, 18, 308), 8, 8), P(C("ff3b5c", 0.25)))
        cv.drawOval(skia.Rect(-206, 274, -48, 310), P(C("e8262a"), stroke=5))

def ins_food(cv, lt):
    post(cv, lt, "pizza.daily", "e8a33d", photo_pizza, "Liked by daniel_grass and 98,400 others", "cheese pull of the century", True, 0.5)

def ins_c(cv, lt):
    post(cv, lt, "sophia.xo", "ff8fa8", photo_selfie, "Liked by Emily, Mum and 412 others", "new hair, who dis?", False, sub="Posted 3 weeks ago")
    if lt > 0.9:
        cv.save(); cv.translate(40, 150); cv.rotate(-8)
        k = ease_out_back(min(1, (lt - 0.9) * 4)); cv.scale(k, k)
        chip(cv, 0, 0, "DANIEL: NO LIKE", col="e8262a", fg="ffffff", size=36)
        cv.restore()

def ins_d(cv, lt):
    app_bar(cv, "sophia.xo")
    cv.drawCircle(-160, -270, 48, P(C("ff8fa8"))); cv.drawCircle(-160, -270, 48, P(INK, stroke=4))
    n = likes(INS_D[0] + lt)
    text(cv, f"{n}", 30, -270, 40, C("e8262a"), tf=TF_BLACK); text(cv, "LIKES SENT", 30, -236, 20, C("666666"), tf=TF_B)
    text(cv, "214", 150, -270, 40, C("141414"), tf=TF_BLACK); text(cv, "posts", 150, -236, 20, C("666666"), tf=TF_B)
    cols = ["ffb3c6", "ffd56b", "8fd3ff", "b8e3a6", "d9c2ff", "ffc2a6"]
    scroll = 160 * max(0, lt - 1.0) ** 1.3
    for idx in range(60):
        r_, c_ = divmod(idx, 3)
        x0 = -222 + c_ * 149; y0 = -190 + r_ * 149 - scroll
        if y0 > 440 or y0 + 146 < -200: continue
        cv.drawRect(skia.Rect(x0, y0, x0 + 146, y0 + 146), P(C(cols[(idx * 5) % 6])))
        cv.drawCircle(x0 + 73, y0 + 60, 26, P(C("ffffff"))); cv.drawRect(skia.Rect(x0 + 40, y0 + 90, x0 + 106, y0 + 146), P(C("ffffff")))
        if idx < n:
            heart_(cv, x0 + 116, y0 + 30, 0.6, "ff3b5c")
    cv.drawRect(skia.Rect(-226, -440, 226, -200), P(C("ffffff")))
    app_bar(cv, "sophia.xo")
    cv.drawCircle(-160, -270, 48, P(C("ff8fa8"))); cv.drawCircle(-160, -270, 48, P(INK, stroke=4))
    text(cv, f"{n}", 30, -270, 40, C("e8262a"), tf=TF_BLACK); text(cv, "LIKES SENT", 30, -236, 20, C("666666"), tf=TF_B)
    text(cv, "214", 150, -270, 40, C("141414"), tf=TF_BLACK); text(cv, "posts", 150, -236, 20, C("666666"), tf=TF_B)
    cv.drawLine(-226, -202, 226, -202, P(C("dddddd"), stroke=3))

def notifs(cv, t):
    """notification banners stacking down from the top after the insert"""
    t0 = INS_D[1] - 0.2
    if not (t0 <= t < LOOK[0] + 0.3): return
    a = min(1, (LOOK[0] + 0.3 - t) / 0.2)
    rate = 2.5; n = int((t - t0) * rate * (1 + (t - t0)))
    for j in range(min(n, 5)):
        k = n - 1 - j
        y = 520 + j * 92
        cv.save(); cv.saveLayerAlpha(None, int(255 * a * (1 - j * 0.12)))
        r = skia.RRect.MakeRectXY(skia.Rect(140, y - 38, 940, y + 38), 22, 22)
        cv.drawRRect(r, P(C("000000", 0.3), blur=8)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=4))
        cv.drawCircle(184, y, 22, P(C("ff8fa8"))); heart_(cv, 184, y + 2, 0.5, "ffffff", ink=False)
        text(cv, f"daniel_grass liked your photo ({likes(t) - k * 3})", 220, y + 11, 32, C("141414"), tf=TF_B, align="l")
        cv.restore()

def pizza_date(cv, t):
    if not (DATE[0] <= t < DATE[1]): return
    lt = t - DATE[0]; q = ease_out_back(min(1, lt * 4)); a = min(1, (DATE[1] - t) / 0.2)
    cv.save(); cv.translate(540, 1080); cv.rotate(4); cv.scale(q, q); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-340, -220, 340, 220), 26, 26)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("fff4f7"))); cv.drawRRect(r, P(INK, stroke=7))
    text(cv, "DANIEL ❤ PIZZA", 0, -150, 44, C("e8262a"), tf=TF_BLACK) if False else text(cv, "DANIEL  +  PIZZA", 0, -150, 44, C("e8262a"), tf=TF_BLACK)
    st = dict(handL=(-30, 175), handR=(120, -20), look=(1.0, 0.0), brows=(16, 16), mouth="smile", eyes="happy", tilt=8, rise=1.0, grass="mouth")
    cv.save(); cv.translate(-120, 0); cv.scale(0.32, 0.32); cv.translate(0, -1000); M.draw_person(cv, t, st, 0, "guy"); cv.restore()
    cv.save(); cv.translate(120, 30); cv.rotate(10 * math.sin(t * 4))
    sl = poly([(0, -110), (80, 90), (-80, 90)]); cv.drawPath(sl, P(C("f2c94c"))); cv.drawPath(sl, P(INK, stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-88, 80, 88, 110), 14, 14), P(C("e8a33d"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-88, 80, 88, 110), 14, 14), P(INK, stroke=5))
    for (dx, dy) in ((0, -40), (-25, 30), (30, 40)): cv.drawCircle(dx, dy, 14, P(C("d6402f"))); cv.drawCircle(dx, dy, 14, P(INK, stroke=3))
    for ex in (-1, 1): cv.drawCircle(ex * 20, 0, 6, P(INK))
    cv.restore()
    heart_(cv, 0, -20 + 6 * math.sin(t * 8), 1.4 + 0.1 * math.sin(t * 8), "ff3b5c")
    text(cv, "it's complicated", 0, 190, 30, C("888888"), tf=TF_B)
    cv.restore(); cv.restore()

def card(cv, t, t0, t1, y, draw, rot=-3):
    if not (t0 <= t < t1): return
    q = ease_out_back(min(1, (t - t0) * 4)); a = min(1, (t1 - t) / 0.2)
    cv.save(); cv.translate(540, y); cv.rotate(rot); cv.scale(q, q)
    cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-380, -110, 380, 110), 24, 24)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=7))
    draw(cv, t - t0)
    cv.restore(); cv.restore()

def weeks_card(cv, lt):
    text(cv, "SOPHIA'S LAST POST", 0, -50, 32, C("666666"), tf=TF_BLACK)
    text(cv, "POSTED: 21 DAYS AGO", 0, 10, 50, C("141414"), tf=TF_BLACK)
    n = int(lt * 2.5) % 4
    text(cv, "DANIEL'S LIKE: LOADING" + "." * n, 0, 70, 34, C("e8262a"), tf=TF_BLACK)

def qmarks(cv, t, x, y, t0, t1):
    if not (t0 <= t < t1): return
    for j, (dx, dy, s) in enumerate(((-70, 0, 70), (10, -40, 90), (90, 0, 66))):
        k = ease_out_back(min(1, max(0, (t - t0 - j * 0.12) * 5)))
        if k <= 0: continue
        text(cv, "!", x + dx, y + dy + 6 * math.sin(t * 6 + j), s * k, C("e8262a"), tf=TF_BLACK, stroke=10, stroke_col=C("141414"))

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990)
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 990)
WIDE = (1.0, 540, 1130)
TWO = (1.25, 540, 1060)

def camera(t):
    if t < S(0): return WIDE
    if STARE[0] <= t < S(6): return H_CU(t, lerp(1.9, 2.4, ss(STARE[0], S(6), t)))
    if FREEZE[0] <= t < S(15): return G_CU(t, lerp(2.0, 2.6, ss(FREEZE[0], FREEZE[0] + 0.25, t)))
    if TAKE[0] - 0.3 <= t < S(20): return (1.4, 500, 1030)
    if LOOK[0] <= t: return G_CU(t, lerp(2.0, 2.4, ss(LOOK[0], TOTAL, t)))
    shots = [(0, lambda t: TWO), (1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (5, G_CU), (6, H_CU), (7, G_CU), (8, lambda t: H_CU(t, 2.0)), (9, G_CU),
             (10, lambda t: H_CU(t, 2.1)), (11, G_CU), (12, H_CU), (13, G_CU), (14, H_CU), (15, G_CU), (16, H_CU), (17, G_CU), (18, lambda t: H_CU(t, 2.1)), (19, lambda t: G_CU(t, 2.1)),
             (20, H_CU), (21, G_CU), (22, H_CU), (23, lambda t: TWO), (24, H_CU), (25, G_CU)]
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
    for a, amt in ((S(8), 8), (S(10), 14), (FREEZE[0], 10), (S(18), 16), (S(23), 12)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"GIRL?": "y"}, 1: {"WHICH": "y", "GIRL?": "y"}, 2: {"LIKED.": "b"}, 3: {"FOLLOW.": "y"}, 4: {"WHY": "y", "LIKE": "y"}, 5: {"LIKED": "y", "PICTURE.": "y"},
      6: {"PRETTY?": "b"}, 7: {"DIDN'T": "y"}, 8: {"LIKED": "b", "PICTURE!": "b"}, 9: {"FOOD.": "y", "DATING": "y", "PIZZA?": "b"}, 10: {"FOOD!": "b"},
      11: {"LIKES": "y", "WORK!": "y"}, 12: {"LIKE": "y"}, 13: {"COURSE!": "y"}, 14: {"LAST": "b", "PICTURE.": "b"}, 15: {"LAST": "y", "PICTURE?": "y"},
      16: {"EXACTLY.": "y"}, 17: {"GOING": "y"}, 18: {"3": "b", "WEEKS": "b"}, 19: {"SUSPENSE.": "y"}, 20: {"CATCH": "y", "UP.": "y"}, 21: {"DOING?": "y"},
      22: {"SUSPENSE.": "b"}, 23: {"EVERYTHING!": "b"}, 24: {"LIKED": "y", "PICTURES!": "y"}, 25: {"OFFLINE.": "y"}}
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


TOP = ["When she asks why you liked her pic…", "\"I JUST LIKED THE PICTURE!\""]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t); couch_back(cv); couch_front(cv)
    gs = girl_state(t); hx = girl_x(t)
    M.draw_person(cv, t, gs, hx, "girl")
    us = guy_state(t)
    M.draw_person(cv, t, us, GX, "guy")
    lap_phone(cv, t, hx)
    cv.restore()
    cool = FREEZE[0] <= t < S(15) or STARE[0] <= t < S(6)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.6 if cool else 0.35)], [0.55, 1])))
    if FREEZE[0] <= t < FREEZE[0] + 0.12: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.8)))
    draw_top(cv, t)
    phone_frame(cv, t, INS_A[0], INS_A[1], ins_a, rot=4)
    phone_frame(cv, t, FOOD[0], FOOD[1], ins_food, rot=-4)
    pizza_date(cv, t)
    phone_frame(cv, t, INS_C[0], INS_C[1], ins_c, rot=3)
    phone_frame(cv, t, INS_D[0], INS_D[1], ins_d, rot=-2, s=0.95)
    notifs(cv, t)
    tag(cv, t, STARE[0] + 0.1, S(6), "THAT'S NOT AN ANSWER", 470, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, S(11) + 0.3, E(11) + 0.4, "PROFESSOR DANIEL: LIKES 101", 470, col="3a7bd5", fg="ffffff", size=46)
    tag(cv, t, FREEZE[0], S(15), "UH OH.", 470, col="e8262a", fg="ffffff", size=60)
    card(cv, t, S(18) + 0.4, E(19) + 0.1, 1140, weeks_card)
    tag(cv, t, S(19) + 0.3, E(19) + 0.1, "SUSPENSE LEVEL: 21 DAYS", 470, col="ffd23f", fg="141414", size=48)
    tag(cv, t, TAKE[0] + 0.4, S(20) + 1.2, "PHONE: CONFISCATED", 470, col="e8262a", fg="ffffff", size=52)
    tag(cv, t, S(25) + 0.2, BLACK, "DANIEL HAS GONE OFFLINE", 470, col="5a5a66", fg="ffffff", size=50)
    if FREEZE[0] <= t < S(15):
        qmarks(cv, t, (GX - wx) * z + W / 2, 600, FREEZE[0], S(15))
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
