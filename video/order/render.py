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
GX, HX = 420.0, 740.0
EXIT = (E(3) + 0.15, E(3) + 1.05)
BACK = (E(3) + 1.45, S(4) - 0.1)
HAND = (E(4) + 0.05, S(5))
DOWN = (E(12) + 0.15, E(12) + 1.0)
LOOKFOOD = (E(19), S(20))
FOLD = E(20)
THINK = (E(21), S(22))
STARE = (E(24), S(25))
DROP = (E(27) + 0.2, E(27) + 0.6)
BLACK = TOTAL - 0.5
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (11, 15, 17, 19, 23)

def guy_x(t):
    if t < EXIT[0]: return GX
    if t < BACK[0]: return lerp(GX, -260, ss(EXIT[0], EXIT[1], t))
    return lerp(-260, GX, ss(BACK[0], BACK[1], t))
def walking(t): return (EXIT[0] <= t < EXIT[1]) or (BACK[0] <= t < BACK[1])

def hands_world(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    sh = 84 if girl else 94
    return (x - sh + st["handL"][0], hip - 224 + st["handL"][1]), (x + sh + st["handR"][0], hip - 224 + st["handR"][1])

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=1.0)
    st["blink"] = (t % 3.7) < 0.12
    if S(1) <= t < E(1): st.update(handR=(120, -160), brows=(16, 16))                              # counting it off
    if S(2) <= t < E(2): st.update(mouth="smirk")
    if S(3) <= t < EXIT[0]: st.update(handR=(-40, -150), brows=(18, 18), tilt=-6, mouth="smirk")  # taps head
    if walking(t): st.update(walk=t * 9, look=(-1.0, 0.0) if t < BACK[0] else (1.0, 0.0), handR=REST_R, handL=(-60, 150))
    if BACK[1] <= t < S(5): st.update(handL=(-120, -170) if t < E(4) else (180, 40), handR=(120, -170) if t < E(4) else REST_R, eyes="happy", brows=(18, 18))
    for i in (6, 10, 12):
        if S(i) <= t < E(i): st.update(handR=(130, -100), mouth="smile", eyes="happy", brows=(16, 16))
    if S(8) <= t < E(8): st.update(handL=(-120, -40), handR=(130, -40), brows=(16, 16), mouth="smirk")
    if S(12) <= t < E(12) + 0.4: st.update(mouth="flat", brows=(16, 6))
    if S(14) <= t < E(14): st.update(handR=(120, -170), mouth="smile", brows=(18, 18))
    if S(15) <= t < E(15): st.update(eyes="wide", brows=(20, 20), mouth="o", lean=-6)
    if S(16) <= t < E(16): st.update(handL=(-130, -60), handR=(130, -60), mouth="smile")
    if S(17) <= t < E(17): st.update(eyes="wide", brows=(22, 22), mouth="flat", lean=-8)
    if S(18) <= t < E(18): st.update(handR=(120, -60), brows=(16, 16), mouth="smirk")
    if S(19) <= t < E(19): st.update(eyes="wide", brows=(20, 20), mouth="o", sweat=True)
    if LOOKFOOD[0] <= t < E(20): st.update(look=(0.7, 0.8), brows=(14, 14), mouth="smile", handR=(120, -100) if t >= S(20) else REST_R)
    if S(21) <= t < THINK[0]: st.update(eyes="wide", brows=(18, 18), mouth="flat", sweat=True)
    if THINK[0] <= t < S(22) + 0.4: st.update(handR=(-70, -150), look=(0.3, -0.9), brows=(18, 4), mouth="flat")   # hand on chin
    if S(22) <= t < E(22): st.update(handR=(120, -160), brows=(16, 16), mouth="smile")
    if S(23) <= t < E(23): st.update(eyes="happy", mouth="smile", brows=(16, 16))
    if S(24) <= t < E(24): st.update(handL=(-130, -60), handR=(130, -60), mouth="smile", eyes="happy", brows=(18, 18))
    if STARE[0] <= t < S(25): st.update(mouth="smile", eyes="n", brows=(10, 10))
    if S(26) <= t < E(26) + 0.6: st.update(handL=(-130, -170), handR=(130, -170), mouth="smile", eyes="happy", brows=(20, 20))
    if DROP[0] <= t: st.update(mouth="flat", eyes="wide", brows=(22, 22), handL=REST_L, handR=REST_R, grass_fall=True if False else None)
    if S(28) <= t: st.update(handL=(-140, -110), handR=(140, -110), mouth="smile", eyes="n", brows=(20, 20), sweat=True, lean=-6)
    if S(28) <= t and amp("G", t) < 0.02: st["mouth"] = "flat"
    st["amp"] = amp("G", t)
    return st

LAP_L, LAP_R = (60, 70), (-60, 70)
FOLD_L, FOLD_R = (150, 30), (-150, 30)
def girl_state(t):
    st = dict(handL=LAP_L, handR=LAP_R, look=(-1.0, 0.0), brows=(10, 10), mouth="smile", tilt=4, rise=0.0, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if S(0) <= t < E(0): st.update(handR=(-110, -140), eyes="happy", tilt=8)
    if S(2) <= t < E(2): st.update(handR=(-120, -160), brows=(-4, 12), mouth="flat")             # finger wag
    if S(3) <= t < E(3): st.update(mouth="smirk", brows=(14, 4))
    if BACK[1] <= t < S(5): st.update(eyes="happy", mouth="smile", handL=(-60, -150), handR=(-140, -40))
    if S(5) <= t < S(6): st.update(eyes="happy", mouth="smile", look=(-0.3, 0.8), handR=(-80, 60), tilt=-8)    # digs in bag
    if S(6) <= t < S(9): st.update(handR=(30, -170), look=(0.4, -0.6), brows=(-8, -8), mouth="flat")
    if S(9) <= t < S(10): st.update(look=(-0.3, 0.8), handR=(-80, 60), brows=(-6, -6), mouth="flat")
    if S(10) <= t < S(11): st.update(handR=(30, -170), look=(0.4, -0.6), brows=(-10, -10), mouth="flat")
    if S(11) <= t < S(12): st.update(handR=(-90, 60), eyes="wide", brows=(-14, -14), mouth="o", tilt=-8)
    if S(12) <= t < DOWN[0]: st.update(handR=(30, -170), look=(0.4, -0.6), brows=(-14, -14), mouth="flat", eyes="n")
    if DOWN[0] <= t < S(13): st.update(look=(-0.3, 0.6), eyes="closed", brows=(-10, -10), mouth="flat")
    for i in (13, 15, 17, 19):
        if S(i) <= t < E(i): st.update(brows=(-14, -14), mouth="flat")
    if S(13) <= t < E(13): st.update(handR=(-130, -40))
    if S(15) <= t < E(15): st.update(handL=(-120, -170), handR=(120, -170), mouth="o")
    if S(17) <= t < E(17): st.update(handR=(-150, -100), mouth="o")
    if S(19) <= t < E(19): st.update(handR=(80, -20), handL=(-120, -60), mouth="o")
    if S(14) <= t < E(14) or S(16) <= t < E(16) or S(18) <= t < E(18): st.update(eyes="n", brows=(-10, -10), mouth="flat", tilt=-6)
    if FOLD <= t: st.update(handL=FOLD_L, handR=FOLD_R, brows=(-8, 8), mouth="flat")
    if S(21) <= t < E(21): st.update(mouth="smirk")
    if S(23) <= t < E(23): st.update(eyes="wide", brows=(-16, -16), mouth="o", handL=(-120, -170), handR=(120, -170))
    if E(23) <= t < S(25): st.update(handL=FOLD_L, handR=FOLD_R)
    if STARE[0] <= t < S(25): st.update(eyes="n", brows=(-16, -16), mouth="flat", tilt=-4)
    if S(25) <= t: st.update(mouth="smirk", brows=(-6, 12), tilt=8)
    if S(27) <= t: st.update(eyes="happy")
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- food
def _o(cv, pth, col, w=5): cv.drawPath(pth, P(C(col))); cv.drawPath(pth, P(INK, stroke=w))
def rr(x0, y0, x1, y1, r): p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)); return p
def oval(x0, y0, x1, y1): p = skia.Path(); p.addOval(skia.Rect(x0, y0, x1, y1)); return p
def food(cv, kind, x, y, s=1.0, rot=0):
    cv.save(); cv.translate(x, y); cv.scale(s, s); cv.rotate(rot)
    if kind == "burger":
        _o(cv, rr(-60, 10, 60, 40, 14), "e8a14a"); _o(cv, rr(-66, -6, 66, 14, 8), "6b3a1f"); _o(cv, poly([(-70, -10), (70, -10), (60, 2), (40, -6), (20, 4), (0, -6), (-20, 4), (-40, -6), (-60, 2)]), "5cc04a", 4)
        _o(cv, skia.Path().addArc(skia.Rect(-62, -70, 62, 40), 180, 180) if False else oval(-62, -62, 62, 2), "f2b45a")
        for (a, b) in ((-30, -40), (0, -48), (28, -38), (-12, -30), (18, -24)): cv.drawOval(skia.Rect(a - 5, b - 3, a + 5, b + 3), P(C("fff4d6")))
    elif kind == "fries":
        for j, dx in enumerate((-30, -15, 0, 15, 30)): _o(cv, rr(dx - 7, -70 - (j % 2) * 12, dx + 7, 0, 3), "ffd23f", 4)
        _o(cv, poly([(-45, -20), (45, -20), (35, 50), (-35, 50)]), "e8262a")
        cv.drawCircle(0, 15, 12, P(C("ffd23f")))
    elif kind in ("shake_s", "shake_c"):
        col = "ff8fb8" if kind == "shake_s" else "7a4a2a"
        cv.drawLine(10, -60, 30, -110, P(INK, stroke=14)); cv.drawLine(10, -60, 30, -110, P(C("ff4f7b" if kind == "shake_s" else "ffffff"), stroke=8))
        _o(cv, oval(-42, -70, 42, -30), col); _o(cv, poly([(-40, -45), (40, -45), (28, 60), (-28, 60)]), "ffffff")
        _o(cv, poly([(-36, -20), (36, -20), (31, 20), (-31, 20)]), col, 3)
    elif kind == "pizza":
        _o(cv, rr(-80, -80, 80, 80, 8), "c8935a"); _o(cv, oval(-66, -66, 66, 66), "f1b54a", 4); cv.drawCircle(0, 0, 54, P(C("f6d266")))
        for (a, b) in ((-25, -20), (20, -30), (5, 15), (-30, 25), (32, 20)): cv.drawCircle(a, b, 11, P(C("d6402a")))
    elif kind == "rings":
        for (a, b) in ((-22, -45), (18, -55), (0, -30)):
            cv.drawCircle(a, b, 24, P(INK, stroke=18)); cv.drawCircle(a, b, 24, P(C("d9983f"), stroke=11))
        _o(cv, poly([(-50, -25), (50, -25), (40, 50), (-40, 50)]), "e8262a")
        text(cv, "RINGS", 0, 22, 22, C("ffffff"), tf=TF_BLACK)
    elif kind == "salad":
        for (a, b, r_) in ((-30, -20, 30), (5, -32, 32), (35, -18, 28), (-10, -10, 26)): _o(cv, oval(a - r_, b - r_ * 0.7, a + r_, b + r_ * 0.7), "5cc04a", 4)
        cv.drawCircle(18, -26, 9, P(C("e8262a"))); cv.drawCircle(-22, -24, 8, P(C("e8262a")))
        _o(cv, skia.Path(), "ffffff")
        b_ = skia.Path(); b_.moveTo(-70, -10); b_.quadTo(0, 90, 70, -10); b_.close(); _o(cv, b_, "ffffff")
    elif kind == "bag":
        _o(cv, poly([(-60, -60), (60, -60), (70, 80), (-70, 80)]), "c99a5e"); cv.drawPath(poly([(-60, -60), (-40, -80), (40, -80), (60, -60)]), P(C("b3864c")))
        cv.drawPath(poly([(-60, -60), (-40, -80), (40, -80), (60, -60)]), P(INK, stroke=5)); text(cv, "FOOD", 0, 20, 30, C("6b3a1f"), tf=TF_BLACK)
    cv.restore()

ITEMS = [("pizza", S(6), 0), ("rings", S(10), 1), ("shake_c", S(12), 2)]
SPOTS = [(890, 1280), (980 - 60, 1180), (860, 1140)]
def draw_items(cv, t, gx, gs):
    lh, rh = hands_world(gx, gs, True)
    lapx, lapy = gx, 1300
    # the bag: in his hand -> handed over -> on her lap -> beside her
    if BACK[0] <= t < HAND[0]:
        pass
    elif HAND[0] <= t < DOWN[1]:
        q = ss(HAND[0], HAND[1], t); food(cv, "bag", lerp(GX + 170, lapx, q), lerp(1180, lapy, q), 0.9)
    elif t >= DOWN[1]:
        food(cv, "bag", 610, 1290, 0.8)
    for k, (kind, t0, slot) in enumerate(ITEMS):
        if t < t0: continue
        nxt = ITEMS[k + 1][1] if k + 1 < len(ITEMS) else DOWN[0]
        if t < nxt and not (kind == "shake_c" and t >= DOWN[0]):
            q = ss(t0, t0 + 0.35, t); food(cv, kind, lerp(lapx, rh[0], q), lerp(lapy, rh[1] - 40, q), lerp(0.4, 1.0, q))
        else:
            sx, sy = SPOTS[slot]
            if kind == "shake_c" and t < DOWN[1]:
                q = ss(DOWN[0], DOWN[1], t); food(cv, kind, lerp(rh[0], sx, q), lerp(rh[1] - 40, sy, q), lerp(1.0, 0.8, q))
            else: food(cv, kind, sx, sy, 0.8)

def guy_bag(cv, t, ux, us):
    if BACK[0] <= t < HAND[0]:
        lh, rh = hands_world(ux, us, False)
        if t < E(4): food(cv, "bag", ux, 1090 if t >= BACK[1] else lh[1] + 60, 0.9) if t >= BACK[1] else food(cv, "bag", lh[0], lh[1] + 60, 0.9)
        else: food(cv, "bag", ux + 170, 1180, 0.9)

def cloud(cv, x, y, w, h, a=1.0):
    pth = skia.Path(); pth.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), h / 2, h / 2))
    for j in range(5):
        c = skia.Path(); c.addCircle(x - w / 2 + 40 + j * (w - 80) / 4, y - h / 2 + 10, h * 0.32); pth = skia.Op(pth, c, skia.PathOp.kUnion_PathOp)
    cv.drawPath(pth, P(C("ffffff", a))); cv.drawPath(pth, P(C("141414", a), stroke=6))
    for k_, (dx, dy, r_) in enumerate(((-w * 0.32, h * 0.75, 16), (-w * 0.42, h * 1.05, 10))):
        cv.drawCircle(x + dx, y + dy, r_, P(C("ffffff", a))); cv.drawCircle(x + dx, y + dy, r_, P(C("141414", a), stroke=5))

def think_fx(cv, t, ux):
    if THINK[0] <= t < S(22) + 0.2:
        for j in range(3):
            q = ((t - THINK[0]) * 1.4 + j / 3) % 1
            text(cv, "?", ux + 60 + j * 50, 700 - 60 * q, 70, C("3a7bd5", 1 - q), tf=TF_BLACK)
    if False:
        a = 0; x, y = 0, 0
        cloud(cv, x, y, 440, 170, a)
        segs = D["segs"][22]; dur = segs["end"] - segs["start"]
        for j, (kind, f) in enumerate((("burger", 0.0), ("fries", 0.3), ("shake_s", 0.62))):
            if t >= S(22) + f * dur: food(cv, kind, x - 130 + j * 130, y + 20, 0.85 * ease_out_back(min(1, (t - S(22) - f * dur) * 4)))

def salad_fx(cv, t, gx):
    if S(27) + 0.5 <= t < BLACK:
        a = min(1, (t - S(27) - 0.5) * 5); x, y = 840, 640
        cloud(cv, x, y, 300, 170, a)
        food(cv, "salad", x, y + 10, 1.2 * ease_out_back(min(1, (t - S(27) - 0.5) * 4)))

def sweat_drop(cv, t, ux):
    pass

# ---------------------------------------------------------------- order card
ROWS = [("burger", "CHICKEN BURGER", "PIZZA"), ("fries", "FRIES", "ONION RINGS"), ("shake_s", "STRAWBERRY SHAKE", "CHOCOLATE")]
def tick(cv, x, y, a=1.0):
    pth = skia.Path(); pth.moveTo(x - 18, y); pth.lineTo(x - 4, y + 14); pth.lineTo(x + 20, y - 16)
    cv.drawPath(pth, P(C("ffffff", a), stroke=16)); cv.drawPath(pth, P(C("23a455", a), stroke=9))
def order_card(cv, t):
    phases = [(S(1), EXIT[1], "tick1"), (S(5), S(14), "wrong"), (S(22), STARE[1], "tick2")]
    ph = None
    for a_, b_, n in phases:
        if a_ <= t < b_: ph = (a_, b_, n)
    if not ph: return
    a_, b_, n = ph
    al = min(1, (t - a_) * 5, (b_ - t) * 5)
    x0, x1, y0 = 230, 850, 318
    cv.save(); cv.translate(540, y0); cv.scale(lerp(0.85, 1, al), lerp(0.85, 1, al)); cv.translate(-540, -y0)
    r = skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y0 + 236), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "SOPHIA'S ORDER", 540, y0 + 40, 32, C("e8262a", al), tf=TF_BLACK)
    dur = D["segs"][1 if n == "tick1" else 22]["end"] - D["segs"][1 if n == "tick1" else 22]["start"]
    fr = (0.12, 0.42, 0.62) if n == "tick1" else (0.0, 0.3, 0.62)
    for j, (icon, lab, got) in enumerate(ROWS):
        y = y0 + 86 + j * 56
        food(cv, icon, x0 + 50, y + 4, 0.34)
        f = skia.Font(TF_BLACK, 34); f.setSize(34)
        if n == "wrong":
            tj = (S(6), S(10), S(12))[j]
            text(cv, lab, x0 + 86 + f.measureText(lab) / 2 * (0.75 if t >= tj else 1), y + 12, 34 * (0.75 if t >= tj else 1), C("141414", al * (0.45 if t >= tj else 1)), tf=TF_BLACK)
            if t >= tj:
                q = min(1, (t - tj) * 5); w_ = f.measureText(lab) * 0.75
                cv.drawLine(x0 + 86, y, x0 + 86 + w_ * q, y, P(C("e8262a", al), stroke=6))
                text(cv, "→ " + got, x1 - 20 - skia.Font(TF_BLACK, 30).measureText("→ " + got) / 2, y + 12, 30, C("e8262a", al), tf=TF_BLACK)
        else:
            text(cv, lab, x0 + 86 + f.measureText(lab) / 2, y + 12, 34, C("141414", al), tf=TF_BLACK)
            s0 = (S(1) if n == "tick1" else S(22)) + fr[j] * dur
            if t >= s0: tick(cv, x1 - 50, y, al * min(1, (t - s0) * 6))
    cv.restore()
    if n == "wrong" and t >= S(13):
        q = ease_out_back(min(1, (t - S(13)) * 4)); cv.save(); cv.translate(820, y0 + 250); cv.rotate(-12); cv.scale(q, q)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-90, -40, 90, 40), 10, 10), P(C("e8262a"), stroke=8)); text(cv, "0 / 3", 0, 18, 52, C("e8262a"), tf=TF_BLACK); cv.restore()

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190)
def H_CU(t, z=1.85): return (z, HX - 20, 1040)
WIDE = (1.0, 560, 1130)
TWO = (1.3, 580, 1050)

def camera(t):
    if t < S(1) or (EXIT[0] <= t < S(5)): return WIDE
    if S(5) <= t < S(13) and not (S(8) <= t < E(8)) and not (S(11) <= t < S(12)): return TWO
    if DOWN[0] <= t < S(13): return TWO
    if THINK[0] <= t < E(23): return (1.25, 560, 1000)
    if DROP[0] <= t < S(28): return G_CU(t, 2.1)
    if S(28) <= t: k = ss(S(28), TOTAL, t); return G_CU(t, lerp(1.9, 2.3, k))
    shots = [(1, G_CU), (2, H_CU), (3, G_CU), (8, G_CU), (11, lambda t: H_CU(t, 2.1)), (13, H_CU), (14, G_CU), (15, H_CU), (16, G_CU), (17, H_CU),
             (18, G_CU), (19, lambda t: H_CU(t, 2.0)), (20, G_CU), (21, H_CU), (24, G_CU), (25, H_CU), (26, G_CU), (27, H_CU)]
    cur = None
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    c = c(t)
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return (c[0] * (1 + 0.05 * q), c[1], c[2])

def shake(t):
    for a, amt in ((S(11), 14), (S(15), 8), (S(23), 14)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"CHICKEN": "y", "BURGER,": "y", "FRIES": "y", "STRAWBERRY": "y", "MILKSHAKE.": "y"}, 1: {"GOT": "y", "IT!": "y"}, 2: {"DON'T": "b", "FORGET": "b"},
      3: {"EXCELLENT": "y", "MEMORY!": "y"}, 4: {"DELIVERY": "y"}, 5: {"BURGER?": "y"}, 6: {"PIZZA!": "b"}, 7: {"BURGER.": "y"}, 8: {"FLAT": "y", "BURGER.": "y"},
      9: {"FRIES?": "y"}, 10: {"ONION": "b", "RINGS.": "b"}, 11: {"STRAWBERRY": "b", "MILKSHAKE?!": "b"}, 12: {"CHOCOLATE.": "b"}, 13: {"ENTIRE": "b", "ORDER?": "b"},
      14: {"FOOD.": "y", "ENTIRELY!": "y"}, 15: {"BASIC": "b", "HUMAN": "b", "NEED!": "b"}, 16: {"IMPROVISED.": "y"}, 17: {"IMPROVISE!": "b"}, 18: {"EFFORT.": "y"},
      19: {"EVERYTHING": "b", "EXCEPT": "b"}, 20: {"OPTIONS.": "y"}, 21: {"WHAT": "y", "BUY?": "y"}, 22: {"CHICKEN": "y", "BURGER,": "y", "FRIES": "y", "STRAWBERRY": "y", "MILKSHAKE.": "y"},
      23: {"REMEMBERED?!": "b"}, 24: {"DIFFERENT.": "y"}, 25: {"TOMORROW,": "y", "YOUR": "y", "FOOD.": "y"}, 26: {"GREAT!": "y"}, 27: {"SALAD.": "b"},
      28: {"WAIT…": "b", "ANGRY.": "b"}}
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





TOP = ["When your boyfriend forgets your food order…", "HE HAD ONE JOB"]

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
    CO.draw_room(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    gs = girl_state(t)
    M.draw_person(cv, t, gs, HX, "girl")
    draw_items(cv, t, HX, gs)
    us = guy_state(t); ux = guy_x(t)
    M.draw_person(cv, t, us, ux, "guy")
    guy_bag(cv, t, ux, us)
    think_fx(cv, t, ux)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    order_card(cv, t)
    salad_fx(cv, t, HX)
    tag(cv, t, S(14), E(14) + 0.3, "\"I REMEMBERED FOOD\"", 470, col="3a7bd5", fg="ffffff", size=50)
    tag(cv, t, S(24), E(24) + 0.3, "HE REMEMBERED THE WHOLE TIME", 470, col="ffd23f", fg="141414", size=48)
    tag(cv, t, S(27) + 0.3, BLACK, "TOMORROW'S MENU: SALAD", 470, col="23a455", fg="ffffff", size=52)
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
