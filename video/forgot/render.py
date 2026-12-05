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
GX, HX = 360.0, 720.0
TURN = (E(3) + 0.05, E(3) + 0.5)
TURNBACK = S(4) - 0.35
BLANK = (E(7), S(8))
PACE = (E(9) + 0.05, S(15) - 0.2)
FOLD = E(14) + 0.1
LONGP = (E(15), S(16))
LEAVE = (S(19) + 0.9, E(19) + 0.6)
RETURN = (E(20) + 0.2, S(21) - 0.15)
REAL = (E(22) + 0.05, S(23))
BITE = E(24) + 0.15
BLACK = TOTAL - 0.45
REST_L, REST_R = (-30, 175), (30, 175)
FOLD_L, FOLD_R = (60, 60), (-60, 60)
ANGRY = (0, 1, 2, 3, 4, 6, 8, 9, 16, 20, 23, 25)

def guy_x(t):
    if PACE[0] <= t < PACE[1] + 0.4:
        k = ss(PACE[0], PACE[0] + 0.4, t) * (1 - ss(PACE[1], PACE[1] + 0.4, t))
        return GX - 120 * math.sin((t - PACE[0]) * 1.5) * k
    return GX
def girl_x(t):
    x = lerp(HX, 1350, ss(LEAVE[0], LEAVE[1], t))
    return lerp(x, HX, ss(RETURN[0], RETURN[1], t)) if t >= RETURN[0] else x
def moving(fn, t): return abs(fn(t + 0.03) - fn(t - 0.03)) > 2

def shoulders(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    return [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
def hands_world(x, st, girl):
    shL, shR = shoulders(x, st, girl)
    return (shL[0] + st["handL"][0], shL[1] + st["handL"][1]), (shR[0] + st["handR"][0], shR[1] + st["handR"][1])

def guy_state(t):
    st = dict(handL=(-130, -60), handR=(150, -120), look=(1.0, 0.0), brows=(-22, -22), mouth="o", grass="mouth", tilt=0, rise=1.0, lean=6)   # aggressive
    st["blink"] = (t % 3.7) < 0.12
    if t < S(1): st.update(handL=FOLD_L, handR=FOLD_R, mouth="flat", brows=(-18, -18), lean=0)
    if S(1) <= t < E(1): st.update(handR=(150, -100 + 15 * math.sin(t * 12)))
    if S(2) <= t < S(3): st.update(handL=FOLD_L, handR=FOLD_R, mouth="flat", brows=(-20, -20), lean=0)
    if S(3) <= t < E(3): st.update(handL=(-140, -150), handR=(150, -160), brows=(-24, -24), mouth="o")
    if TURN[0] <= t < TURNBACK:
        st.update(look=(-1.0, -0.1), handL=FOLD_L, handR=FOLD_R, brows=(-24, -24), mouth="flat", tilt=-10, lean=0)   # turns away, huff
        if TURN[0] + 1.0 <= t: st.update(look=(-0.3, 0.0), brows=(-14, -14), tilt=-4)                        # sneaks a look back
    if TURNBACK <= t < S(7):
        st.update(handR=(150, -200), handL=(-60, 60), brows=(-24, -24), mouth="o", lean=8)                  # finger up: "and another thing!"
        if S(5) <= t < S(6): st.update(mouth="flat")
        if S(6) <= t: st.update(handR=(160, -100 + 15 * math.sin(t * 12)))
    if S(7) <= t < E(7): st.update(handL=FOLD_L, handR=FOLD_R, mouth="flat", brows=(-18, -18), lean=0)
    if BLANK[0] <= t < S(8): st.update(handL=FOLD_L, handR=FOLD_R, eyes="n", brows=(4, 4), mouth="flat", look=(0.0, 0.0), lean=0)   # blank
    if S(8) <= t < E(8): st.update(handR=(150, -120), brows=(-22, -22), mouth="o")
    if S(9) <= t < PACE[0]: st.update(handL=FOLD_L, handR=FOLD_R, mouth="flat", brows=(-16, -6), lean=0)
    if PACE[0] <= t < PACE[1] + 0.4:
        v = guy_x(t + 0.03) - guy_x(t - 0.03)
        st.update(look=(1.0 if v > 0 else -1.0, 0.0) if abs(v) > 1 else (1.0, 0.0), handR=(30, -230), handL=(-30, 175), brows=(10, -10), mouth="flat", lean=0, tilt=6)   # hand on chin/head
        if S(10) <= t < E(10): st.update(handR=(130, -120 + 30 * math.sin(t * 6)), handL=(-120, -90 + 30 * math.cos(t * 6)), look=(0.4, -0.4), brows=(14, 4))
        if S(11) <= t < S(12): st.update(look=(1.0, 0.0), brows=(16, 16))
        if S(12) <= t < E(12): st.update(handR=(150, -120), handL=(-60, 60), brows=(-18, -18), mouth="o", look=(1.0, 0.0))
        if S(13) <= t < S(14): st.update(look=(1.0, 0.0), brows=(14, 14), mouth="flat")
        if S(14) <= t: st.update(handR=(150, -100 + 40 * math.sin(t * 14)), handL=(-140, -90 + 40 * math.cos(t * 14)), brows=(20, 4), mouth="o", look=(1.0, 0.0))
    if S(15) - 0.2 <= t < E(15): st.update(look=(1.0, 0.0), handL=REST_L, handR=REST_R, brows=(16, 16), mouth="flat")
    if LONGP[0] <= t < S(16):
        st.update(eyes="wide", brows=(26, 26), mouth="flat", sweat=True, look=((1.0 if int((t - LONGP[0]) * 3) % 2 else -1.0), 0.0))     # eyes darting
    if S(16) <= t < E(16) + 0.2: st.update(handL=(-140, -150), handR=(140, -150), brows=(-24, -24), mouth="o", sweat=True, lean=4)
    if S(17) <= t < S(18): st.update(eyes="wide", brows=(24, 24), mouth="flat", sweat=True)
    if S(18) <= t < S(19): st.update(handR=(130, -150), handL=(-30, 175), brows=(16, 16), mouth="flat", sweat=True, look=(0.3, -0.5))     # one finger: a minute
    if S(19) <= t < S(20): st.update(look=(1.0, 0.0), brows=(10, 10), mouth="flat")
    if S(20) <= t < E(20) + 0.3: st.update(look=(1.0, 0.0), handR=(160, -150), handL=(-60, 60), brows=(-22, -22), mouth="o", lean=10)   # shouting after her
    if E(20) + 0.3 <= t < S(21): st.update(handL=FOLD_L, handR=FOLD_R, look=(1.0, 0.0), brows=(-14, -14), mouth="flat")
    if S(21) <= t < REAL[0]: st.update(look=(1.0, 0.3), handL=REST_L, handR=REST_R, brows=(18, 18), mouth="flat", eyes="n")
    if REAL[0] <= t < S(23): st.update(eyes="wide", brows=(30, 30), mouth="o", handL=(-150, -170), handR=(150, -170), look=(0.0, 0.0))
    if S(23) <= t < E(23) + 0.2: st.update(eyes="wide", brows=(-10, 30), mouth="o", handR=(170, -110), handL=(-140, -170), lean=10, look=(1.0, 0.0))  # pointing at the slice
    if S(24) <= t < S(25): st.update(look=(1.0, 0.0), eyes="wide", brows=(20, 20), mouth="flat")
    if S(25) <= t: st.update(handL=(-150, -190 + 14 * math.sin(t * 20)), handR=(150, -190 + 14 * math.cos(t * 20)), brows=(-26, -26), mouth="o", eyes="happy", lean=0, look=(0.0, 0.0))
    if E(25) <= t: st.update(eyes="happy", mouth="grin")
    if moving(guy_x, t) and PACE[0] <= t: st["walk"] = t * 8
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(-120, -60), handR=(-180, -80), look=(-1.0, 0.0), brows=(-22, -22), mouth="o", tilt=0, rise=1.0)
    st["blink"] = (t % 4.1) < 0.12
    if S(0) <= t < E(0): st.update(handR=(-180, -80 + 15 * math.sin(t * 12)), handL=(-120, -60))
    if S(1) <= t < S(2): st.update(handL=(-30, 175), handR=(30, 175), brows=(-18, 10), mouth="o")
    if S(2) <= t < E(2): st.update(handL=(-130, -160), handR=(130, -160))
    if S(3) <= t < TURN[0]: st.update(handL=FOLD_L, handR=FOLD_R, mouth="flat", brows=(-20, -20))
    if TURN[0] <= t < S(5) - 0.2:
        st.update(look=(1.0, -0.1), handL=FOLD_L, handR=FOLD_R, brows=(-24, -24), mouth="flat", tilt=10)
        if TURN[0] + 1.0 <= t: st.update(look=(0.3, 0.0), tilt=4)
    if S(5) - 0.2 <= t: st.update(look=(-1.0, 0.0), handL=(-30, 175), handR=(30, 175), brows=(-12, -12), mouth="flat", tilt=0)
    if S(5) <= t < E(5): st.update(handL=(-130, -60), handR=(130, -60), brows=(-14, 10), mouth="o")
    if S(7) <= t < E(7): st.update(handR=(-160, -40), brows=(-10, 10), mouth="flat")
    if BLANK[0] <= t < S(8): st.update(brows=(-6, 14), mouth="smirk", handL=FOLD_L, handR=FOLD_R)
    if S(9) <= t < E(9) + 0.2: st.update(handL=(-130, -160), handR=(130, -160), brows=(-26, -26), mouth="o")
    if E(9) + 0.2 <= t < FOLD: st.update(handL=(-30, 175), handR=(30, 175), brows=(-8, 8), mouth="flat")
    if S(11) <= t < E(11): st.update(brows=(14, 14), mouth="o", handR=(-120, -60))
    if S(13) <= t < E(13): st.update(brows=(-8, 14), mouth="o", handL=(-130, -60), handR=(130, -60))
    if FOLD <= t: st.update(handL=FOLD_L, handR=FOLD_R, brows=(-10, 10), mouth="smirk", tilt=-6)
    if S(15) <= t < E(15): st.update(mouth="smirk", brows=(-12, 12))
    if LONGP[0] <= t < S(16): st.update(eyes="n", brows=(-6, 16), mouth="smirk", tilt=-10)
    if S(17) <= t < E(17): st.update(handR=(-150, -40), handL=FOLD_L, brows=(-10, 10))
    if S(19) <= t < LEAVE[0]: st.update(eyes="closed", brows=(0, 0), mouth="flat", handL=(-30, 175), handR=(30, 175))   # sigh
    if LEAVE[0] <= t < RETURN[0]: st.update(look=(1.0, 0.0), handL=(-30, 175), handR=(30, 175), mouth="flat", brows=(-8, -8), walk=t * 9, tilt=4)
    if RETURN[0] <= t:
        st.update(plate=True, handL=(60, -10), handR=(-60, -10), look=(-1.0, 0.2), mouth="smile", brows=(10, 10), eyes="happy", tilt=6)
        if t < RETURN[1]: st["walk"] = t * 9
    if S(21) <= t < S(22): st.update(eyes="n", mouth="smirk")
    if S(22) <= t < REAL[0]: st.update(eyes="n", mouth="smirk", brows=(-6, 10))
    if REAL[0] <= t < S(24): st.update(eyes="n", mouth="smirk", brows=(-4, 12), look=(-1.0, 0.0))
    if S(24) <= t: st.update(eyes="happy", mouth="smile", brows=(14, 14))
    if BITE - 0.35 <= t:
        q = ss(BITE - 0.35, BITE - 0.05, t)
        st.update(handR=(lerp(-60, -40, q), lerp(-10, -150, q)), slice_hand=True)
    if BITE <= t:
        ch = int((t - BITE) * 6) % 2
        st.update(mouth="o" if ch else "flat", eyes="happy", look=(0.0, 0.0), brows=(16, 16), tilt=6)
    if BITE + 0.4 <= t: st.update(handR=(-40, lerp(-150, -60, ss(BITE + 0.4, BITE + 0.8, t))))
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- room (daytime, blue-grey walls, kitchen arch on the right)
ARCH = (870, 1090)
def draw_room(cv, t):
    cv.drawRect(skia.Rect(-200, -400, W + 200, 1430), P(C("bcd3e0")))
    cv.drawRect(skia.Rect(-200, 1180, W + 200, 1430), P(C("e9eef2"))); cv.drawLine(-200, 1180, W + 200, 1180, P(INK, stroke=5))
    for x in range(-160, W + 200, 120): cv.drawLine(x, 1200, x, 1410, P(C("cdd6de"), stroke=5))
    # kitchen arch
    x0, x1 = ARCH
    ap = skia.Path(); ap.moveTo(x0, 1430); ap.lineTo(x0, 760); ap.arcTo(skia.Rect(x0, 640, x1, 880), 180, 180, False); ap.lineTo(x1, 1430); ap.close()
    cv.save(); cv.clipPath(ap)
    cv.drawRect(skia.Rect(x0, 600, x1, 1430), P(C("fff1c4")))
    for yy in range(860, 1100, 40):
        for xx in range(x0, x1, 40): cv.drawRect(skia.Rect(xx + 2, yy + 2, xx + 38, yy + 38), P(C("ffe08a")))
    cv.drawRect(skia.Rect(x0, 1100, x1, 1430), P(C("8a5a3a"))); cv.drawRect(skia.Rect(x0, 1090, x1, 1110), P(C("eeeeee")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(980, 760, 1100, 1300), 16, 16), P(C("f4f6f8"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(980, 760, 1100, 1300), 16, 16), P(INK, stroke=5))
    cv.drawLine(980, 960, 1100, 960, P(INK, stroke=4)); cv.drawRect(skia.Rect(992, 880, 1002, 940), P(INK))
    cv.restore()
    cv.drawPath(ap, P(C("ffffff"), stroke=22)); cv.drawPath(ap, P(INK, stroke=5))
    # TV console + TV
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(470, 600, 620, 720), 12, 12), P(C("1d1d26"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(470, 600, 620, 720), 12, 12), P(INK, stroke=6))
    cv.drawRect(skia.Rect(482, 612, 608, 708), P(0, shader=lin(482, 612, 608, 708, [C("2c3e66"), C("3d5a8f")], [0, 1])))
    cv.drawLine(494, 640, 540, 624, P(C("ffffff", 0.25), stroke=6))
    cv.drawRect(skia.Rect(360, 1110, 740, 1180), P(C("8a5a3a"))); cv.drawRect(skia.Rect(360, 1110, 740, 1180), P(INK, stroke=5))
    # frame + plant
    cv.drawRect(skia.Rect(120, 560, 290, 760), P(C("ffffff"))); cv.drawRect(skia.Rect(120, 560, 290, 760), P(INK, stroke=6))
    cv.drawRect(skia.Rect(134, 574, 276, 746), P(C("f2b880"))); cv.drawCircle(205, 640, 30, P(C("fff2b0")))
    cv.drawPath(poly([(134, 746), (190, 680), (240, 720), (276, 690), (276, 746)]), P(C("6fae9a")))
    cv.drawPath(poly([(40, 1310), (150, 1310), (134, 1430), (56, 1430)]), P(C("e2725b"))); cv.drawPath(poly([(40, 1310), (150, 1310), (134, 1430), (56, 1430)]), P(INK, stroke=5))
    for a in (-50, -20, 10, 40):
        cv.save(); cv.translate(95, 1310); cv.rotate(a)
        cv.drawOval(skia.Rect(-22, -170, 22, 0), P(C("3fa65a"))); cv.drawOval(skia.Rect(-22, -170, 22, 0), P(INK, stroke=4))
        cv.restore()
    cv.drawRect(skia.Rect(-200, 1430, W + 200, H + 300), P(C("a87a52")))
    for i in range(8): cv.drawLine(-200, 1470 + i * 64, W + 200, 1470 + i * 64, P(C("966a44"), stroke=4))
    cv.drawOval(skia.Rect(120, 1650, 960, 1880), P(C("d9c2a0"))); cv.drawOval(skia.Rect(120, 1650, 960, 1880), P(INK, stroke=6))
    cv.drawOval(skia.Rect(200, 1690, 880, 1840), P(C("c9ae88"), stroke=6))

def pizza_slice(cv, x, y, s=1.0, rot=0, bites=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    sl = poly([(0, -90), (62, 70), (-62, 70)])
    cv.save()
    if bites:
        cl = skia.Path(); cl.addRect(skia.Rect(-100, -120, 100, 120))
        bp = skia.Path()
        for j in range(bites): bp.addCircle(-6 + j * 14, -96 + j * 6, 30)
        cl = skia.Op(cl, bp, skia.PathOp.kDifference_PathOp); cv.clipPath(cl)
    cv.drawPath(sl, P(C("f2c94c"))); cv.drawPath(sl, P(INK, stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, 60, 70, 86), 13, 13), P(C("e8a33d"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, 60, 70, 86), 13, 13), P(INK, stroke=5))
    for (dx, dy) in ((0, -30), (-22, 26), (24, 34)): cv.drawCircle(dx, dy, 13, P(C("d6402f"))); cv.drawCircle(dx, dy, 13, P(INK, stroke=3))
    cv.restore(); cv.restore()

def plate_props(cv, t, x, st):
    if not st.get("plate"): return
    lh, rh = hands_world(x, st, True)
    if st.get("slice_hand"):
        px, py = lh[0] + 50, lh[1] + 10
    else:
        px, py = (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 + 6
    cv.drawOval(skia.Rect(px - 90, py - 18, px + 90, py + 18), P(C("ffffff"))); cv.drawOval(skia.Rect(px - 90, py - 18, px + 90, py + 18), P(INK, stroke=5))
    if st.get("slice_hand"):
        bites = 0 if t < BITE else (1 if t < BITE + 2.0 else 2)
        pizza_slice(cv, rh[0], rh[1] - 40, 0.8, -150 if t < BITE + 0.4 else -160, bites)
    else:
        pizza_slice(cv, px, py - 26, 0.7, 80)
    for hd in (lh, rh):
        cv.drawCircle(hd[0], hd[1], 16, P(WHITE)); cv.drawCircle(hd[0], hd[1], 16, P(INK, stroke=5))

def huff(cv, t, x, y, d):
    if not (TURN[0] <= t < TURN[0] + 1.0): return
    q = (t - TURN[0]) / 1.0
    for j in range(3):
        cv.drawCircle(x + d * (30 + 90 * q + j * 26), y - 20 * j - 40 * q, 22 * (1 - q) + 6, P(C("ffffff", 0.9 * (1 - q)))); 

def spinner(cv, t, x, y, label="LOADING"):
    for j in range(8):
        a = j * math.pi / 4 + t * 6; al = (j + 1) / 8
        cv.drawCircle(x + 34 * math.cos(a), y + 34 * math.sin(a), 9, P(C("ffffff", al))); cv.drawCircle(x + 34 * math.cos(a), y + 34 * math.sin(a), 9, P(C("141414", al), stroke=3))
    text(cv, label + "." * (int(t * 3) % 4), x, y + 82, 34, C("ffffff"), tf=TF_BLACK, stroke=8, stroke_col=C("141414"))

def thought(cv, t, x, y, t0, t1):
    if not (t0 <= t < t1): return
    k = ease_out_back(min(1, (t - t0) * 4)); a = min(1, (t1 - t) / 0.2)
    cv.save(); cv.translate(x, y); cv.scale(0.95 * k, 0.95 * k); cv.saveLayerAlpha(None, int(255 * a))
    for (dx, dy, r) in ((-120, 40, 70), (-40, 0, 90), (60, 10, 85), (130, 50, 60), (-60, 80, 70), (50, 90, 70)):
        cv.drawCircle(dx, dy, r, P(C("ffffff")))
    for (dx, dy, r) in ((-120, 40, 70), (-40, 0, 90), (60, 10, 85), (130, 50, 60), (-60, 80, 70), (50, 90, 70)):
        cv.drawCircle(dx, dy, r, P(INK, stroke=5))
    for (dx, dy, r) in ((-120, 40, 64), (-40, 0, 84), (60, 10, 79), (130, 50, 54), (-60, 80, 64), (50, 90, 64)):
        cv.drawCircle(dx, dy, r, P(C("ffffff")))
    cv.drawCircle(-30, 190, 22, P(C("ffffff"))); cv.drawCircle(-30, 190, 22, P(INK, stroke=5)); cv.drawCircle(-50, 240, 12, P(C("ffffff"))); cv.drawCircle(-50, 240, 12, P(INK, stroke=4))
    # scribbly memory: two stick blobs and a giant ?
    for (cx, col) in ((-80, "ffcf3f"), (70, "161616")):
        cv.drawCircle(cx, 20, 26, P(C("ffffff"))); cv.drawCircle(cx, 20, 26, P(INK, stroke=4)); cv.drawRect(skia.Rect(cx - 22, 48, cx + 22, 110), P(C(col))); cv.drawRect(skia.Rect(cx - 22, 48, cx + 22, 110), P(INK, stroke=4))
    for j in range(3):
        pth = skia.Path(); pth.moveTo(-40, -20 + j * 30)
        for kk in range(8): pth.lineTo(-40 + kk * 10, -20 + j * 30 + (8 if kk % 2 else -8))
        cv.drawPath(pth, P(C("888888"), stroke=4))
    text(cv, "?", 0, 60, 120, C("e8262a"), tf=TF_BLACK, stroke=8, stroke_col=C("141414"))
    cv.restore(); cv.restore()

def rewind_fx(cv, t):
    if not (S(10) <= t < E(10)): return
    for y in range(0, H, 8): cv.drawRect(skia.Rect(0, y, W, y + 2), P(C("000000", 0.10)))
    off = (t * 40) % 1
    for y in (int(600 + 900 * off),): cv.drawRect(skia.Rect(0, y, W, y + 26), P(C("ffffff", 0.18)))
    if (t * 2) % 1 < 0.7:
        for j in range(2):
            x0 = 120 + j * 50
            cv.drawPath(poly([(x0 + 50, 470), (x0, 500), (x0 + 50, 530)]), P(C("ffffff")))
        text(cv, "REWIND", 250, 518, 52, C("ffffff"), tf=TF_BLACK, align="l", stroke=8, stroke_col=C("141414"))

def bulb(cv, t, x, y):
    if not (REAL[0] <= t < E(23)): return
    k = ease_out_back(min(1, (t - REAL[0]) * 5))
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    cv.drawCircle(0, 0, 110, P(C("fff2a0", 0.5), blur=30))
    cv.drawCircle(0, 0, 52, P(C("ffe24a"))); cv.drawCircle(0, 0, 52, P(INK, stroke=6))
    cv.drawRect(skia.Rect(-24, 46, 24, 80), P(C("9aa0aa"))); cv.drawRect(skia.Rect(-24, 46, 24, 80), P(INK, stroke=5))
    for j in range(8):
        a = j * math.pi / 4; cv.drawLine(76 * math.cos(a), 76 * math.sin(a), 100 * math.cos(a), 100 * math.sin(a), P(C("ffe24a"), stroke=8))
    cv.restore()

def flashback(cv, t):
    t0, t1 = S(23) + 0.15, E(23) + 0.3
    if not (t0 <= t < t1): return
    q = ease_out_back(min(1, (t - t0) * 4)); a = min(1, (t1 - t) / 0.2)
    cv.save(); cv.translate(540, 1110); cv.rotate(-4); cv.scale(q, q); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-360, -190, 360, 190), 20, 20)
    cv.drawRRect(r, P(C("000000", 0.35), blur=12)); cv.drawRRect(r, P(C("f4efe6"))); cv.drawRRect(r, P(INK, stroke=7))
    text(cv, "EARLIER TODAY…", -330, -140, 34, C("666666"), tf=TF_BLACK, align="l")
    cv.drawRect(skia.Rect(-200, -90, 200, 130), P(C("c9b18a"))); cv.drawRect(skia.Rect(-200, -90, 200, 130), P(INK, stroke=5))
    cv.drawCircle(0, 20, 95, P(C("e8d6b8"))); cv.drawCircle(0, 20, 95, P(INK, stroke=4))
    pizza_slice(cv, 0, 20, 0.75, 180 + 6 * math.sin(t * 20))
    for d in (-1, 1):
        x = d * (130 - 10 * math.sin(t * 20 + (0 if d < 0 else 1.5)))
        cv.drawLine(d * 380, 20, x, 20, P(INK, stroke=30)); cv.drawLine(d * 380, 20, x, 20, P(C("ffffff"), stroke=20))
        cv.drawCircle(x, 20, 22, P(C("ffffff"))); cv.drawCircle(x, 20, 22, P(INK, stroke=5))
    chip(cv, -230, 160, "HIS", col="161616", fg="ffffff", size=30); chip(cv, 230, 160, "HERS", col="ffcf3f", fg="141414", size=30)
    cv.restore(); cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000", 0.0)))

TOPICS = [(0, "VERY IMPORTANT"), (S(4), "\"ANOTHER THING\""), (S(7), "UNKNOWN"), (S(10), "LOADING…"), (S(15), "???"), (S(23), "THE LAST SLICE!"), (BITE, "THE LAST SLICE (EATEN)")]
def confidence(t):
    pts = [(0, 1.0), (S(7), 1.0), (S(8), 0.6), (S(10), 0.5), (S(12), 0.38), (S(15), 0.25), (S(16), 0.08), (S(18), 0.03), (S(23), 0.03), (S(23) + 0.3, 1.0), (TOTAL, 1.0)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t < b: return lerp(va, vb, ss(a, min(b, a + 0.4), t))
    return 1.0

def hud(cv, t):
    if not (S(0) + 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) - 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "ARGUMENT TOPIC", 340, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lab = [l for (a, l) in TOPICS if t >= a][-1]; ta = [a for (a, l) in TOPICS if t >= a][-1]
    k = ease_out_back(min(1, (t - ta) * 5))
    col = "e8262a" if t >= S(23) else ("141414" if t < S(7) else "8a8a99")
    vis = not (lab == "???" and (t * 3) % 1 > 0.7)
    sz = 38 if len(lab) < 16 else 28
    if vis:
        cv.save(); cv.translate(340, y0 + 76); cv.scale(k, k); text(cv, lab, 0, 0, sz, C(col, al), tf=TF_BLACK); cv.restore()
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "DANIEL'S CONFIDENCE", 735, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lv = confidence(t); bx0, bx1, by0, by1 = 575, 895, y0 + 46, y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
    c2 = "23a455" if lv > 0.5 else ("f39c12" if lv > 0.2 else "e8262a")
    if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
    text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)

def sparkles(cv, t, x, y, t0, dur=0.9, col="ffe24a", s0=1.0):
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur
    for j in range(8):
        an = j * 0.785 + q * 2; r = (60 + 120 * q) * s0
        px, py = x + r * math.cos(an), y + r * math.sin(an); s = (20 * (1 - q) + 5) * s0
        pts = [(px + s * math.cos(k * math.pi / 4) * (1 if k % 2 == 0 else 0.35), py + s * math.sin(k * math.pi / 4) * (1 if k % 2 == 0 else 0.35)) for k in range(8)]
        cv.drawPath(poly(pts), P(C(col, 1 - q)))

def G_CU(t, z=1.85): return (z, guy_x(t) + 20, 810)
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 820)
WIDE = (1.0, 540, 1130)
TWO = (1.2, 540, 1000)

def camera(t):
    if t < S(0): return WIDE
    if TURN[0] <= t < TURNBACK: return (1.15, 540, 1010)
    if BLANK[0] <= t < S(8): return G_CU(t, lerp(2.0, 2.4, ss(BLANK[0], S(8), t)))
    if PACE[0] <= t < S(10): return (1.2, 470, 1000)
    if S(10) <= t < E(10): return (1.35, 420, 960)
    if LONGP[0] <= t < S(16): return G_CU(t, lerp(1.9, 2.6, ss(LONGP[0], S(16), t)))
    if LEAVE[0] <= t < S(20): return (1.15, 640, 1010)
    if E(20) + 0.3 <= t < S(21): return (1.15, 600, 1010)
    if S(21) <= t < S(22): return (lerp(1.6, 2.4, ss(S(21), S(21) + 0.4, t)), 700, 920)
    if REAL[0] <= t < S(23): return G_CU(t, 2.2)
    if BITE <= t < S(25): return H_CU(t, 2.0)
    if S(25) <= t: return (1.2, 540, 1000)
    shots = [(0, lambda t: TWO), (1, G_CU), (2, H_CU), (3, G_CU), (4, G_CU), (5, H_CU), (6, G_CU), (7, H_CU), (8, G_CU), (9, lambda t: H_CU(t, 2.0)),
             (11, H_CU), (12, G_CU), (13, H_CU), (14, G_CU), (15, H_CU), (16, lambda t: G_CU(t, 2.2)), (17, H_CU), (18, G_CU), (19, H_CU), (20, G_CU),
             (22, H_CU), (23, lambda t: G_CU(t, 1.6)), (24, H_CU)]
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
    for a, amt in ((S(0), 6), (S(3), 10), (S(4), 10), (S(9), 10), (S(16), 14), (REAL[0], 10), (S(23), 18), (S(25), 16)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"WHATEVER": "y", "OKAY": "y"}, 1: {"YOU": "y", "TOO!": "y"}, 2: {"POINT!": "b"}, 3: {"EXACTLY!": "y", "SAYING!": "y"}, 4: {"ANOTHER": "y", "THING!": "y"},
      5: {"WHAT?": "y"}, 6: {"EXACTLY": "y", "DID!": "b"}, 7: {"TELL": "y", "DID.": "y"}, 8: {"CHANGE": "b", "SUBJECT!": "b"}, 9: {"EXPLAIN": "y", "SUBJECT!": "b"},
      10: {"SOMETHING,": "y", "SOMETHING…": "y"}, 11: {"YES?": "y"}, 12: {"THING": "y", "ALWAYS": "y"}, 13: {"THING?": "y"}, 14: {"THING!": "b", "KNOW!": "y"},
      15: {"FORGOTTEN": "b", "ARGUING": "y"}, 16: {"NO!": "b"}, 17: {"WHAT": "y"}, 18: {"MINUTE.": "y"}, 19: {"EAT.": "y"}, 20: {"FOOD": "y", "DISTRACT": "b"},
      21: {"LAST": "y", "SLICE?": "y"}, 22: {"YES.": "y"}, 23: {"WAIT!": "b", "STARTED": "y", "ARGUMENT!": "b"}, 24: {"EXACTLY!": "y"}, 25: {"KNEW": "y", "RIGHT!": "b"}}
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


TOP = ["When he forgets what you're arguing about…", "\"YOU KNOW WHAT YOU DID!\""]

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
    draw_room(cv, t)
    us = guy_state(t); ux = guy_x(t)
    M.draw_person(cv, t, us, ux, "guy")
    gs = girl_state(t); gx = girl_x(t)
    if gx < 1300:
        M.draw_person(cv, t, gs, gx, "girl"); plate_props(cv, t, gx, gs)
    huff(cv, t, ux - 60, 700, -1); huff(cv, t, gx + 60, 720, 1)
    if S(21) <= t < S(22) + 0.4 and gs.get("plate"):
        lh, rh = hands_world(gx, gs, True); sparkles(cv, t, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 - 30, S(21) + 0.1, 1.0, s0=0.7)
    cv.restore()
    def scr(x, y): return ((x - wx) * z + W / 2, (y - wy) * z + H / 2)
    dark = LONGP[0] <= t < S(16) or BLANK[0] <= t < S(8)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.6 if dark else 0.35)], [0.55, 1])))
    rewind_fx(cv, t)
    if REAL[0] <= t < REAL[0] + 0.12 or S(23) <= t < S(23) + 0.1: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.85)))
    draw_top(cv, t)
    hud(cv, t)
    hx, hy = scr(ux, 560)
    if BLANK[0] + 0.2 <= t < S(8): spinner(cv, t, hx, max(520, hy), "LOADING")
    if S(18) + 0.4 <= t < S(19) + 0.3: spinner(cv, t, hx, max(520, hy), "BUFFERING")
    if S(10) <= t < E(10): thought(cv, t, 620, 520, S(10), E(10))
    tag(cv, t, TURN[0] + 0.1, TURNBACK, "SILENT TREATMENT: ACTIVATED", 470, col="3a7bd5", fg="ffffff", size=46)
    bubble(cv, t, S(12) + 0.6, S(13) + 0.3, "\"THAT THING\"", 760, 640, col="ffd23f", size=56, rot=6)
    bubble(cv, t, S(14) + 0.2, E(14) + 0.4, "WHAT THING?!", 780, 640, col="ffffff", size=56, rot=-6)
    if LONGP[0] <= t < S(16): bubble(cv, t, LONGP[0] + 0.5, S(16), "…", hx + 150, max(560, hy + 40), col="ffffff", size=80, rot=0)
    tag(cv, t, S(16), E(16) + 0.4, "(HE HAS FORGOTTEN)", 470, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, S(21) + 0.3, S(22) + 0.5, "THE LAST SLICE", 470, col="ffd23f", fg="141414", size=56)
    bulb(cv, t, hx, max(520, hy - 20))
    flashback(cv, t)
    if BITE <= t < BITE + 0.7: bubble(cv, t, BITE, BITE + 0.7, "CHOMP!", 640, 620, col="ffd23f", size=76, rot=-8)
    tag(cv, t, S(25) + 0.3, BLACK, "HE WAS RIGHT. SHE GOT THE PIZZA.", 470, col="141414", fg="ffffff", size=44)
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
