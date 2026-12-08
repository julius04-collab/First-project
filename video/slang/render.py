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
GX, HST, HK, HS = 220.0, 860.0, 1000.0, 580.0
CX0, CX1 = 40, 760
ENTER = (S(0) + 0.9, S(1) - 0.05)
KITCH = (E(5) + 0.1, S(6) - 0.1)
FLOP = (E(10) + 0.25, S(11) - 0.05)
EVID = (S(15) - 0.3, E(17) + 0.4)
DROP = (E(20) + 0.05, E(20) + 0.75)
TURN = (E(23) + 0.05, S(24) - 0.05)
STARE = E(25) + 0.1
BLACK = TOTAL - 0.45
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (9, 13, 21, 24)
HEAD_L, HEAD_R_ = (44, -112), (-44, -112)          # hands behind head (his signature chill pose)

def girl_x(t):
    x = lerp(1350, HST, ss(*ENTER, t))
    x = lerp(x, HK, ss(*KITCH, t))
    return lerp(x, HS, ss(FLOP[0] + 0.25, FLOP[1] - 0.35, t))
def girl_rise(t): return 1 - ss(FLOP[1] - 0.4, FLOP[1] - 0.05, t)
def moving(fn, t): return abs(fn(t + 0.03) - fn(t - 0.03)) > 2

def hands_world(x, st, girl):
    hip = M.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])

def guy_state(t):
    st = dict(handL=(60, 60), handR=(-60, 60), look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=0.0, eyes="n", lean=-4)
    st["blink"] = (t % 3.7) < 0.12
    if t < S(0):                                                   # gaming, thumbs mashing
        j = 8 * math.sin(t * 30)
        st.update(handL=(64, 6 + j), handR=(-64, 6 - j), lphone=True, look=(0.3, 0.8), brows=(-10, -10), mouth="flat", lean=4)
    if S(0) <= t < S(1):
        pump = abs(math.sin((t - S(0)) * 7))
        st.update(handL=(60, 40), phone=True, handR=(60, lerp(-120, -230, pump)), eyes="happy", mouth="grin", brows=(16, 16), look=(0.3, -0.2), lean=-6)
    if S(1) <= t < S(2): st.update(handL=(60, 40), phone=True, look=(0.3, 0.8), brows=(0, 0), mouth="smile", eyes="n")
    if S(2) <= t < S(3): st.update(handL=(60, 40), phone=True, look=(1.0, -0.3), brows=(20, 20), mouth="o", eyes="wide", tilt=6)
    if S(3) <= t < S(4): st.update(handL=(60, 40), phone=True, look=(1.0, -0.3), brows=(14, 4), mouth="flat", tilt=4)
    if S(4) <= t < E(4): st.update(handL=(60, 40), phone=True, handR=(150, -80), look=(1.0, -0.3), brows=(-14, 16), mouth="o")
    if E(4) <= t < S(6): st.update(handL=(60, 40), phone=True, look=(1.0, -0.3), brows=(-14, 10), mouth="flat")
    if KITCH[0] <= t < S(6): st.update(look=(1.0, -0.2), brows=(-6, 18), mouth="flat")
    if S(6) <= t < S(7): st.update(handL=(60, 40), phone=True, look=(1.0, -0.4), brows=(8, 8), mouth="smile")
    if S(7) <= t < E(7) + 0.2: st.update(handL=(-150, -50), handR=(150, -50), phone=False, look=(1.0, -0.3), brows=(14, 14), mouth="smile", eyes="n", tilt=6)   # shrug
    if E(7) + 0.2 <= t < S(9): st.update(look=(1.0, -0.3), brows=(14, 14), mouth="flat")
    if S(8) <= t < S(9): st.update(brows=(-4, 18), mouth="flat")
    if S(9) <= t < E(9) + 0.1: st.update(handL=(-150, -110), handR=(150, -110), look=(1.0, -0.3), brows=(-26, -26), mouth="o", lean=8)
    if E(9) + 0.1 <= t < S(11):
        tw = 6 * math.sin(t * 60) if S(10) <= t < E(10) + 0.4 else 0
        st.update(look=(1.0, -0.3), brows=(-16 + tw, -4), mouth="flat")
        if E(10) <= t: st.update(eyes="n", brows=(-18, -18), look=(1.0 if girl_x(t) > GX + 100 else 0.3, -0.2 if girl_rise(t) > 0.5 else 0.0))   # suspicious
    if S(11) <= t < S(12): st.update(handL=(60, 20), phone=True, look=(0.3, 0.6), brows=(6, 6), mouth="smile")
    if S(12) <= t < S(13): st.update(handL=(60, 40), phone=True, look=(1.0, 0.0), brows=(-10, 10), mouth="flat", sweat=True, eyes="n")
    if S(13) <= t < E(13) + 0.1: st.update(handL=(60, 40), phone=True, handR=(160, -90), look=(1.0, 0.0), brows=(-24, -24), mouth="o", lean=6)
    if E(13) + 0.1 <= t < EVID[0]: st.update(handL=(60, 40), phone=True, look=(1.0, 0.0), brows=(-14, -14), mouth="flat")
    if S(14) <= t < EVID[0]: st.update(brows=(14, 14), mouth="o", eyes="wide")
    if EVID[0] <= t < S(18):
        st.update(handL=(60, 40), phone=True, look=(1.0, -0.1), eyes="wide", brows=(26, 26), mouth="flat", sweat=True)
        if S(17) <= t: st.update(handR=(-40, -150), eyes="closed", brows=(20, 20))          # facepalm
    if S(18) <= t < E(18): st.update(handL=(-110, -80), handR=(150, -80), phone=True, look=(1.0, 0.0), brows=(18, 4), mouth="o", sweat=True)
    if E(18) <= t < S(20): st.update(handL=(60, 40), phone=True, look=(1.0, 0.0), brows=(10, 10), mouth="flat")
    if S(20) <= t < DROP[0]: st.update(handL=(-140, -90 + 30 * math.sin(t * 12)), handR=(150, -90 + 30 * math.cos(t * 12)), phone=True, look=(1.0, 0.0), brows=(-10, 22), mouth="o")
    if DROP[0] <= t < S(21): st.update(handL=(-140, -40), handR=(150, -60), look=(0.3, 0.9), eyes="wide", brows=(26, 26), mouth="o")
    if S(21) <= t < E(23): st.update(handL=(50, -150), handR=(-50, -150), look=(0.3, 0.9), eyes="n", brows=(-16, 20), mouth="flat", lean=6)   # hands on head, staring at phone
    if S(21) <= t < E(21): st.update(mouth="o", brows=(-22, 22), eyes="wide")
    if TURN[0] <= t < S(24):
        k = ss(TURN[0], TURN[1], t)
        st.update(look=(lerp(0.3, 1.0, k), lerp(0.9, 0.0, k)), eyes="wide" if k > 0.6 else "n", brows=(lerp(-16, -26, k), lerp(20, 30, k)), handL=(60, 60), handR=(-60, 60), lean=0, tilt=lerp(0, 8, k))
    if S(24) <= t < E(24) + 0.2: st.update(look=(1.0, 0.0), handL=(-150, -140), handR=(150, -140), eyes="wide", brows=(-24, 30), mouth="o", lean=6)
    if E(24) + 0.2 <= t < STARE: st.update(look=(1.0, 0.0), handL=(60, 60), handR=(-60, 60), eyes="wide", brows=(28, 28), mouth="flat")
    if STARE <= t: st.update(look=(0.0, 0.0), handL=(60, 60), handR=(-60, 60), eyes="n", brows=(4, 4), mouth="flat", tilt=0, lean=0)      # dead stare at camera
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=HEAD_L, handR=HEAD_R_, look=(-1.0, 0.0), brows=(-4, 12), mouth="smirk", tilt=-4, rise=girl_rise(t), eyes="n", lean=8)
    st["blink"] = (t % 4.1) < 0.12
    if moving(girl_x, t):
        st["walk"] = t * 8; st["bob"] = 14 * abs(math.sin(t * 8))                     # swagger
        st.update(handL=(-20, 150 + 20 * math.sin(t * 8)), handR=(40, 140 - 20 * math.sin(t * 8)), lean=10, tilt=-8 + 6 * math.sin(t * 4))
        if KITCH[0] <= t < KITCH[1]: st["look"] = (1.0, 0.0)
    if S(1) <= t < E(1): st.update(handL=(-130, -100), handR=HEAD_R_, tilt=-10 + 8 * math.sin(t * 9))                      # chin nod "what's good"
    if S(3) <= t < E(3): st.update(handL=(-150, -50), handR=(150, -50), tilt=-12 + 10 * math.sin(t * 9), lean=10)
    if S(4) <= t < S(5): st.update(eyes="n", brows=(-4, 14))
    if S(5) <= t < E(5): st.update(handL=(-150, -60), handR=(150, -60), brows=(12, 12), mouth="smirk", tilt=-8)
    if S(6) <= t < FLOP[0]: st.update(handR=(70, 60), handL=(-60, 100), lean=-8, look=(-1.0, 0.0), tilt=-6)                     # leaning on the counter
    if S(6) <= t < E(6): st.update(handL=(-100, -40), mouth="smile", eyes="happy")
    if S(8) <= t < E(8) + 0.2: st.update(handL=(-150, -50), handR=(150, -50), lean=0, eyes="closed", mouth="smirk", brows=(14, 14), tilt=-6)   # the copied shrug
    if S(10) <= t < E(10): st.update(handL=(-140, -120), mouth="smirk", brows=(-2, 14), tilt=-8 + 8 * math.sin(t * 8))
    if FLOP[1] - 0.05 <= t: st.update(handL=HEAD_L, handR=HEAD_R_, lean=-8, look=(-1.0, 0.0), tilt=-6, mouth="smirk")
    if S(11) <= t < S(12): st.update(look=(-1.0, 0.0), eyes="n")
    if S(12) <= t < E(12): st.update(handL=(-170, -80), handR=HEAD_R_, eyes="happy", mouth="grin", tilt=-10)
    if S(14) <= t < E(14): st.update(handL=(-170, -110), handR=(140, -60), lean=0, brows=(18, 18), mouth="o", eyes="wide", tilt=0)
    if EVID[0] <= t < S(18): st.update(handL=(-40, 60), handR=(-150, -160), phone=True, lean=0, eyes="n", brows=(-2, 16), mouth="smirk", tilt=-4)   # playing the evidence
    if S(18) <= t < S(20): st.update(handL=FOLD_L if False else (60, 60), handR=(-60, 60), lean=0, brows=(-10, 14), mouth="smirk")
    if S(19) <= t < E(19): st.update(handL=(-150, -50), handR=(150, -50), brows=(16, 16), mouth="o")
    if S(20) <= t < DROP[1]: st.update(handL=(60, 60), handR=(-60, 60), lean=0, brows=(-6, 10), mouth="flat")
    if DROP[1] <= t: st.update(handL=HEAD_L, handR=HEAD_R_, lean=-10, eyes="n", brows=(-8, 12), mouth="smirk", tilt=-8)              # ultimate chill
    if S(22) <= t < E(23): st.update(look=(-1.0, 0.2))
    if S(23) <= t < E(23) + 0.3: st.update(tilt=-14, mouth="smirk")
    if S(24) <= t < S(25): st.update(look=(-1.0, 0.0), eyes="n", brows=(-6, 12))
    if S(25) <= t < E(25) + 0.3:
        pump = abs(math.sin((t - S(25)) * 7))
        st.update(handL=(-60, lerp(-120, -230, pump)), handR=(60, lerp(-120, -230, 1 - pump)), lean=0, eyes="happy", mouth="grin", brows=(16, 16), tilt=0)   # his "let's go"
    if E(25) + 0.3 <= t: st.update(handL=HEAD_L, handR=HEAD_R_, lean=-10, eyes="happy", mouth="smile", tilt=-8)
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- room (afternoon, peach walls, denim couch, kitchen on the right)
def draw_room(cv, t):
    cv.drawRect(skia.Rect(-200, -400, 880, 1430), P(C("f4c7a1")))
    cv.drawRect(skia.Rect(-200, -400, 880, 1430), P(0, shader=lin(0, 300, 0, 1430, [C("ffffff", 0.12), C("000000", 0.0)], [0, 1])))
    # sun patch from window
    cv.drawPath(poly([(60, 520), (300, 520), (420, 1200), (180, 1200)]), P(C("fff3d6", 0.35)))
    # framed controller poster
    fr = skia.Rect(130, 540, 470, 800)
    cv.drawRect(fr, P(C("1d1d26"))); cv.drawRect(fr, P(INK, stroke=6)); cv.drawRect(skia.Rect(146, 556, 454, 784), P(C("6c4bd8")))
    cp = skia.RRect.MakeRectXY(skia.Rect(200, 620, 400, 720), 50, 50); cv.drawRRect(cp, P(C("2b2b38"))); cv.drawRRect(cp, P(INK, stroke=5))
    cv.drawRect(skia.Rect(236, 660, 276, 674), P(C("ffffff"))); cv.drawRect(skia.Rect(249, 647, 263, 687), P(C("ffffff")))
    for (x, y, c) in ((350, 650, "ff5a5a"), (372, 672, "5ab0ff"), (328, 672, "ffd23f"), (350, 694, "3fbf6a")): cv.drawCircle(x, y, 10, P(C(c)))
    text(cv, "GAME ON", 300, 770, 34, C("ffd23f"), tf=TF_BLACK)
    # jersey frame
    jr = skia.Rect(530, 580, 700, 790)
    cv.drawRect(jr, P(C("ffffff"))); cv.drawRect(jr, P(INK, stroke=6))
    js = poly([(570, 610), (600, 600), (630, 615), (660, 600), (690, 610), (676, 650), (664, 645), (664, 770), (566, 770), (566, 645), (554, 650)])
    cv.drawPath(js, P(C("e8262a"))); cv.drawPath(js, P(INK, stroke=4)); text(cv, "23", 615, 720, 46, C("ffffff"), tf=TF_BLACK)
    # wall LED strip
    cv.drawRect(skia.Rect(-200, 470, 880, 480), P(C("b86bff", 0.9))); cv.drawRect(skia.Rect(-200, 460, 880, 490), P(C("b86bff", 0.3), blur=12))
    # kitchen
    cv.drawRect(skia.Rect(880, -400, W + 200, 1430), P(C("f7f7f2")))
    for yy in range(500, 1180, 36):
        off = 0 if (yy // 36) % 2 else 36
        for xx in range(880 - off, W + 200, 72): cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xx + 3, yy + 3, xx + 69, yy + 33), 4, 4), P(C("e3ecef")))
    cv.drawRect(skia.Rect(880, 380, W + 200, 600), P(C("7cc4a8"))); cv.drawRect(skia.Rect(880, 380, W + 200, 600), P(INK, stroke=5))
    for xx in (990,): cv.drawLine(xx, 380, xx, 600, P(INK, stroke=4))
    cv.drawLine(880, -400, 880, 1430, P(INK, stroke=6))
    cv.drawRect(skia.Rect(880, 1180, W + 200, 1430), P(C("7cc4a8"))); cv.drawRect(skia.Rect(880, 1180, W + 200, 1430), P(INK, stroke=5))
    cv.drawRect(skia.Rect(870, 1160, W + 200, 1192), P(C("e9dccb"))); cv.drawRect(skia.Rect(870, 1160, W + 200, 1192), P(INK, stroke=5))
    for xx in (940, 1040): cv.drawRect(skia.Rect(xx - 30, 1260, xx + 30, 1270), P(INK))
    # fruit bowl + kettle on counter
    cv.drawPath(poly([(910, 1160), (990, 1160), (975, 1130), (925, 1130)]), P(C("ffffff"))); cv.drawPath(poly([(910, 1160), (990, 1160), (975, 1130), (925, 1130)]), P(INK, stroke=4))
    for (x, c) in ((935, "ffd23f"), (955, "e8262a"), (972, "3fbf6a")): cv.drawCircle(x, 1122, 16, P(C(c))); cv.drawCircle(x, 1122, 16, P(INK, stroke=3))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(1010, 1080, 1070, 1160), 14, 14), P(C("e8262a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(1010, 1080, 1070, 1160), 14, 14), P(INK, stroke=4))
    # floor + rug
    cv.drawRect(skia.Rect(-200, 1400, W + 200, 1430), P(C("ffffff"))); cv.drawLine(-200, 1430, W + 200, 1430, P(INK, stroke=5))
    cv.drawRect(skia.Rect(-200, 1430, W + 200, H + 300), P(C("b98a5e")))
    for i in range(8): cv.drawLine(-200, 1470 + i * 64, W + 200, 1470 + i * 64, P(C("a77a50"), stroke=4))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(40, 1640, 760, 1880), 30, 30), P(C("3d3d5c"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(40, 1640, 760, 1880), 30, 30), P(INK, stroke=6))
    for i in range(5): cv.drawLine(80 + i * 160, 1660, 80 + i * 160, 1860, P(C("4f4f75"), stroke=10))

def draw_couch(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.25), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 900, CX1, 1340), 70, 70)
    cv.drawRRect(r, P(C("4a6fa5"))); cv.drawRRect(r, P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 930, (CX0 + CX1) / 2, 1320, P(C("3c5c8c"), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C("3c5c8c"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1130, x + 90, 1560), 40, 40), P(C("4a6fa5"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1130, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("3a2a20")))
    cv.save(); cv.translate(CX0 + 50, 1150); cv.rotate(-10)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -60, 60, 60), 26, 26), P(C("ffd23f"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -60, 60, 60), 26, 26), P(INK, stroke=6))
    cv.restore()

def couch_front(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C("5b82bb"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C("3c5c8c"), stroke=5))

def lphone(cv, x, y, rot=0, lit=True):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, -32, 62, 32), 10, 10), P(C("2b2b38")))
    if lit: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-52, -24, 52, 24), 5, 5), P(0, shader=lin(-52, 0, 52, 0, [C("ff6b9a"), C("6c4bd8")], [0, 1])))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, -32, 62, 32), 10, 10), P(INK, stroke=4))
    cv.restore()

PH_START = None
def props(cv, t, us):
    global PH_START
    lh, rh = hands_world(GX, us, False)
    if us.get("lphone"):
        lphone(cv, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 - 10)
        for hd in (lh, rh): cv.drawCircle(hd[0], hd[1], 16, P(WHITE)); cv.drawCircle(hd[0], hd[1], 16, P(INK, stroke=5))
    if t >= DROP[0]:
        if PH_START is None:
            l0, _ = hands_world(GX, guy_state(DROP[0] - 0.02), False); PH_START = (l0[0], l0[1] - 33)
        x0, y0 = PH_START; xf, yf = GX + 150, 1650
        q = ss(DROP[0], DROP[0] + 0.55, t)
        if q < 1:
            x = lerp(x0, xf, q); y = y0 + (yf - y0) * q * q - 160 * math.sin(math.pi * q) * 0.6
            cv.save(); cv.translate(x, y); cv.rotate(560 * q)
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-24, -43, 24, 43), 9, 9), P(C("2b2b38"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-18, -37, 18, 35), 5, 5), P(C("8fd3ff")))
            cv.restore()
        else:
            b = 14 * abs(math.sin((t - DROP[0] - 0.55) * 14)) * max(0, 1 - (t - DROP[0] - 0.55) * 3)
            cv.drawOval(skia.Rect(xf - 50, yf + 6, xf + 50, yf + 18), P(C("000000", 0.3)))
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xf - 44, yf - 12 - b, xf + 44, yf + 8 - b), 6, 6), P(C("2b2b38"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xf - 44, yf - 12 - b, xf + 44, yf + 8 - b), 6, 6), P(INK, stroke=4))

# ---------------------------------------------------------------- HUD + inserts
BRO_T = []
def _bros():
    pass
def bro_count(t): return sum(1 for a in BRO_T if t >= a)
def sanity(t):
    n = bro_count(t); v = max(0.06, 1 - 0.115 * n)
    if t >= S(23) + 0.3: v = 0.02
    if t >= S(26): v = 0.0
    return v

def hud(cv, t):
    if not (S(0) + 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) - 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "\"BRO\" COUNTER", 340, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    n = bro_count(t); ta = max([a for a in BRO_T if t >= a], default=-9)
    k = 1 + 0.5 * max(0, 1 - (t - ta) * 4)
    cv.save(); cv.translate(340, y0 + 80); cv.scale(k, k); text(cv, str(n), 0, 0, 46, C("e8262a" if n >= 5 else "141414", al), tf=TF_BLACK); cv.restore()
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "DANIEL'S SANITY", 735, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lv = sanity(t); bx0, bx1, by0, by1 = 575, 895, y0 + 46, y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
    c2 = "23a455" if lv > 0.5 else ("f39c12" if lv > 0.2 else "e8262a")
    if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
    text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)

EXH = [(15, "EXHIBIT A", "\"WHAT'S GOOD, BRO?\"", "DANIEL · MONDAY"), (16, "EXHIBIT B", "\"THAT'S CRAZY, BRO.\"", "DANIEL · TUESDAY"), (17, "EXHIBIT C", "\"MY BAD, BRO.\"", "DANIEL · LITERALLY TODAY")]
def evidence(cv, t):
    if not (EVID[0] <= t < EVID[1]): return
    q = ease_out_back(min(1, (t - EVID[0]) * 4)); a = min(1, (EVID[1] - t) / 0.2)
    cv.save(); cv.translate(540, 650); cv.scale(1.15 * q, 1.15 * q); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-400, -150, 400, 150), 22, 22)
    cv.drawRRect(r, P(C("000000", 0.35), blur=14)); cv.drawRRect(r, P(C("1d1d26"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "VOICE MEMOS: DANIEL", -380, -112, 26, C("ff6b6b"), tf=TF_BLACK, align="l")
    cv.drawCircle(360, -122, 9, P(C("ff3b3b", 0.5 + 0.5 * ((t * 2) % 1 < 0.5))))
    for j, (i, ex, quote, who) in enumerate(EXH):
        if t < S(i) - 0.05: continue
        y = -60 + j * 72
        kk = ease_out_back(min(1, (t - S(i) + 0.05) * 6))
        cv.save(); cv.translate(0, y); cv.scale(1, kk)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-380, -28, 380, 32), 12, 12), P(C("2e2e3c")))
        on = S(i) <= t < E(i)
        cv.drawCircle(-350, 2, 20, P(C("ff6b6b" if on else "555566")))
        cv.drawPath(poly([(-357, -8), (-357, 12), (-340, 2)]), P(C("ffffff")))
        text(cv, ex, -318, -4, 18, C("9aa0b4"), tf=TF_BLACK, align="l"); text(cv, who, -318, 22, 16, C("6f748a"), tf=TF_B, align="l")
        text(cv, quote, 60, 12, 30, C("ffffff"), tf=TF_BLACK)
        if on:
            for b in range(16):
                hh = 6 + 22 * abs(math.sin(t * 20 + b * 1.3)) * amp("G", t)
                cv.drawRect(skia.Rect(260 + b * 7, 2 - hh, 264 + b * 7, 2 + hh), P(C("ff6b6b")))
        cv.restore()
    cv.restore(); cv.restore()

# split screen: "the original" (him, earlier) vs "the copy" (her, now)
SPLITS = [((S(8), E(8) + 0.3), S(7) + 0.8, "HIM, 2 SECONDS AGO", "HER, NOW"),
          ((S(25), E(25) + 0.3), S(0) + 1.0, "HIM, EARLIER", "HER, NOW")]
def stamp(cv, t, t0, label, x, y, col="e8262a", size=60, rot=-10):
    if t < t0: return
    k = 1 + 1.2 * max(0, 1 - (t - t0) * 5)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
    f = skia.Font(TF_BLACK, size); w = f.measureText(label) + 50
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -size * 0.85, w / 2, size * 0.45), 14, 14)
    cv.drawRRect(r, P(C("ffffff", 0.9))); cv.drawRRect(r, P(C(col), stroke=8))
    text(cv, label, 0, 0, size, C(col), tf=TF_BLACK)
    cv.restore()

def G_CU(t, z=1.85): return (z, GX + 20, 990)
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 990 - 200 * girl_rise(t))
WIDE = (1.0, 540, 1130)
TWO = (1.2, 420, 1000)

def camera(t):
    if t < S(0): return (lerp(1.3, 1.5, t / S(0)), GX + 60, 1020)
    if ENTER[0] <= t < S(1): return (1.0, 540, 1130)
    if KITCH[0] <= t < S(6): return (1.05, 600, 1100)
    if FLOP[0] <= t < S(11): return (1.05, 520, 1100)
    if EVID[0] <= t < S(18): return TWO
    if DROP[0] <= t < S(21): return (1.15, 400, 1180)
    if E(21) <= t < S(22): return H_CU(t, lerp(1.7, 2.1, ss(E(21), S(22), t)))
    if S(22) <= t < E(23) + 0.05: return H_CU(t, lerp(2.1, 2.5, ss(S(22), E(23), t)))
    if TURN[0] <= t < S(24): return G_CU(t, lerp(1.8, 2.3, ss(TURN[0], TURN[1], t)))
    if STARE <= t: return (lerp(2.0, 2.8, ss(STARE, TOTAL - 0.5, t)), GX + 10, 960)
    shots = [(0, lambda t: G_CU(t, 1.6)), (1, H_CU), (2, G_CU), (3, H_CU), (4, G_CU), (5, H_CU), (6, H_CU), (7, G_CU), (9, lambda t: G_CU(t, 2.1)), (10, H_CU),
             (11, G_CU), (12, H_CU), (13, lambda t: G_CU(t, 2.0)), (14, lambda t: H_CU(t, 2.0)), (18, G_CU), (19, H_CU), (20, G_CU), (21, G_CU),
             (24, lambda t: G_CU(t, 2.2))]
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
    for a, amt in ((S(9), 14), (S(13), 10), (DROP[0] + 0.55, 8), (S(21), 10), (S(24), 18)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"GO!": "y", "TALKING": "y"}, 1: {"GOOD,": "y", "BRO?": "b"}, 2: {"WHAT?": "y"}, 3: {"GOOD,": "y", "BRO?": "b"}, 4: {"TALKING": "y", "ME?": "y"},
      5: {"MEAN,": "y", "BRO?": "b"}, 6: {"HUNGRY.": "y", "FOOD.": "y"}, 7: {"WANT?": "y"}, 8: {"BRO.": "b", "PICKY.": "y"}, 9: {"STOP": "b", "BRO!": "b"},
      10: {"BAD,": "y", "BRO.": "b"}, 11: {"GUYS": "y", "LATER.": "y"}, 12: {"CRAZY,": "y", "BRO.": "b", "FUN!": "y"}, 13: {"SERIOUSLY!": "b"}, 14: {"ALL": "y", "TIME!": "y"},
      15: {"BRO?": "y"}, 16: {"BRO.": "y"}, 17: {"BRO.": "y"}, 18: {"DIFFERENT": "y", "YOU": "b"}, 19: {"HOW?": "y"}, 20: {"KNOW!": "y", "DOES!": "y"},
      21: {"COME": "y", "ON!": "y"}, 22: {"TOUGH,": "y", "BRO.": "b"}, 23: {"SKILL": "b", "ISSUE.": "b"}, 24: {"SKILL": "y", "ISSUE?!": "y"}, 25: {"GOOD,": "y", "BRO.": "b"},
      26: {"MONSTER.": "b"}}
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


BRO_T[:] = [a for (a, b, words, who, i) in CAPS if who == "H" and any(w.upper().strip(",.?!") == "BRO" for w in words)]
TOP = ["When she starts using your slang…", "\"WHAT'S GOOD, BRO?\""]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def world(cv, t, cam, cy=960, sh=(0, 0), clamp=True):
    z, wx, wy = cam
    if clamp: wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    cv.save(); cv.translate(W / 2 + sh[0], cy + sh[1]); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t); draw_couch(cv)
    us = guy_state(t); gs = girl_state(t); gx = girl_x(t)
    M.draw_person(cv, t, us, GX, "guy")
    if gx < 1300 and gs["rise"] < 0.5: M.draw_person(cv, t, gs, gx, "girl")
    couch_front(cv)
    if gx < 1300 and gs["rise"] >= 0.5: M.draw_person(cv, t, gs, gx, "girl")
    props(cv, t, us)
    cv.restore()

def render_frame(cv, t):
    sp = [s for s in SPLITS if s[0][0] <= t < s[0][1]]
    if sp:
        (a, b), tpast, la, lb = sp[0]
        cv.save(); cv.clipRect(skia.Rect(0, 0, W, H / 2)); world(cv, tpast, (1.6, GX + 20, 1010), cy=720, clamp=False); cv.restore()
        cv.save(); cv.clipRect(skia.Rect(0, H / 2, W, H)); world(cv, t, (1.6, girl_x(t) - 20, 1040 - 200 * girl_rise(t)), cy=1380, clamp=False); cv.restore()
        cv.drawRect(skia.Rect(0, H / 2 - 6, W, H / 2 + 6), P(INK))
        chip(cv, 210, 915, la, col="ffffff", fg="141414", size=30)
        chip(cv, 160, 1010, lb, col="ffd23f", fg="141414", size=30)
        stamp(cv, t, a + 0.35, "COPY DETECTED", 760, 965, size=46, rot=-6)
    else:
        world(cv, t, camera(t), sh=shake(t))
    dark = STARE <= t or (E(21) <= t < S(24))
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.6 if dark else 0.3)], [0.55, 1])))
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, S(4) + 0.3, E(5) + 0.2, "VOCABULARY: STOLEN", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, KITCH[0], S(6) + 0.3, "SWAGGER MODE: ON", 486, col="6c4bd8", fg="ffffff", size=52)
    tag(cv, t, FLOP[0], S(11) + 0.3, "DANIEL: SUSPICIOUS", 486, col="141414", fg="ffffff", size=50)
    tag(cv, t, S(12) + 0.4, E(12) + 0.4, "HIS LINE. HER MOUTH.", 486, col="ffd23f", fg="141414", size=50)
    evidence(cv, t)
    if DROP[0] + 0.55 <= t < S(21) + 0.3: bubble(cv, t, DROP[0] + 0.55, S(21) + 0.3, "CLATTER!", 840, 1240, col="ffffff", size=64, rot=8)
    if S(23) + 0.1 <= t < E(23) + 0.45: stamp(cv, t, S(23) + 0.15, "SKILL ISSUE", 540, 640, size=96, rot=-8)
    tag(cv, t, TURN[0] + 0.45, S(24), "…", 486, col="ffffff", fg="141414", size=60)
    tag(cv, t, E(26) + 0.1, BLACK, "SANITY: 0%  ·  MONSTER: CREATED", 486, col="e8262a", fg="ffffff", size=44)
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
