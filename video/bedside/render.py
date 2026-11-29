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
GX, HX, MID = 330.0, 760.0, 545.0
ENTER = (0.1, 1.6)
JUMP = (1.5, 2.2)
FOLD = E(5) + 0.05
PUSH = (E(15) + 0.1, S(20))
SNATCH = E(19) + 0.1
LEAVE = (E(24) + 0.05, E(24) + 0.9)
SPREAD = (E(25) + 0.05, E(25) + 0.6)
RETURN = (E(26) + 0.05, E(26) + 1.4)
FALL = S(29) + 0.6
BLACK = TOTAL - 0.4
ANGRY = (14, 16, 20, 29)

def guy_x(t):
    if t < JUMP[0]: return lerp(1300, GX + 40, ss(ENTER[0], JUMP[0], t))
    if t < SPREAD[0]: return GX - 60 * ss(PUSH[0], PUSH[0] + 0.5, t) * (1 - ss(S(21), S(22), t))
    if t < S(27): return lerp(GX, MID, ss(SPREAD[0], SPREAD[1], t))
    x = lerp(MID, 300, ss(S(27), E(27), t)); x = lerp(x, 150, ss(S(28), E(28), t)); x = lerp(x, 40, ss(S(29), FALL, t))
    return x
def guy_rise(t):
    if t < JUMP[0]: return 1.0
    return 1 - ss(JUMP[0] + 0.3, JUMP[1], t)
def girl_x(t):
    x = lerp(1300, HX, ss(ENTER[0] + 0.3, JUMP[1], t))
    x = lerp(x, 600, ss(PUSH[0], PUSH[0] + 0.4, t)) if t < S(21) else lerp(600, HX, ss(S(21), S(21) + 0.5, t))
    if t >= LEAVE[0]: x = lerp(HX, 1350, ss(LEAVE[0], LEAVE[1], t))
    if t >= RETURN[0]: x = lerp(1350, HX - 60, ss(RETURN[0], RETURN[1] - 0.4, t))
    if t >= S(27): x = lerp(HX - 60, 520, ss(S(27), E(28), t)); x = lerp(x, 330, ss(S(29), FALL, t))
    return x
def girl_rise(t):
    return 1 - ss(RETURN[1] - 0.4, RETURN[1], t)

REST_L, REST_R = (-30, 175), (30, 175)
UP_L, UP_R = (-120, -190), (120, -190)
CLASP_L, CLASP_R = (60, 60), (-60, 60)
HIPS_L, HIPS_R = (-18, 168), (18, 168)

def moving(fn, t): return abs(fn(t + 0.03) - fn(t - 0.03)) > 2

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="smirk", grass="mouth", tilt=0, rise=guy_rise(t), lean=-10)
    st["blink"] = (t % 3.7) < 0.12
    if t < JUMP[0]: st.update(lean=0, look=(-1.0, 0.0), mouth="smile")
    if JUMP[0] <= t < JUMP[1]: st.update(bob=90 * math.sin(math.pi * (t - JUMP[0]) / (JUMP[1] - JUMP[0])), handL=UP_L, handR=UP_R, eyes="happy", mouth="smile", lean=0)
    if S(1) <= t < PUSH[0]:
        st.update(mouth="smirk", brows=(12, 4), handL=(60, 60), handR=(-60, 60))                                  # smug, arms crossed
        for i in (1, 3, 7, 9, 11, 13):
            if S(i) <= t < E(i): st.update(handR=(130, -80), handL=(60, 60))
        if S(5) <= t < E(5): st.update(eyes="happy", mouth="smile", handL=(-130, -130), handR=(130, -130))
        if S(14) <= t < S(15): st.update(eyes="wide", brows=(20, 20), mouth="o", handL=(60, 60), handR=(-60, 60))
        if S(15) <= t: st.update(eyes="happy", mouth="smile", handR=(-60, -40))
    if PUSH[0] <= t < SNATCH:
        st.update(handL=(80, -40), handR=(-10, -40), pillow=True, lean=-18, brows=(-10, -10), mouth="flat", tilt=-8, look=(1.0, 0.0))   # clings to pillow
        if S(17) <= t < E(17): st.update(mouth="o")
        if S(19) <= t < E(19): st.update(mouth="smirk", brows=(10, 4))
    if SNATCH <= t < SPREAD[0]:
        st.update(eyes="wide", mouth="o", brows=(22, 22), handL=(-60, -120), handR=(140, -100), lean=-6)
        if S(21) <= t: st.update(mouth="flat", eyes="n", brows=(12, 12), handL=REST_L, handR=REST_R)
        if S(23) <= t < E(23): st.update(eyes="happy", mouth="smile", brows=(16, 16))
        if S(24) <= t: st.update(eyes="wide", mouth="o", brows=(20, 20))
        if S(25) <= t: st.update(handR=(140, -150), mouth="o", look=(1.0, 0.0))
    if SPREAD[0] <= t < S(27):
        st.update(handL=(-170, -70), handR=(170, -70), mouth="smile", eyes="happy", brows=(16, 16), lean=-6)       # spreads out in the middle
        if RETURN[0] <= t: st.update(look=(1.0, 0.0), eyes="n")
    if S(27) <= t:
        st.update(handL=(-150, -140), handR=(150, -100), eyes="wide", mouth="o", brows=(22, 22), sweat=True, lean=-14, look=(1.0, 0.0))
        if FALL <= t:
            q = min(1, (t - FALL) / 0.4)
            st.update(bob=-260 * q * q, lean=-14 - 50 * q, tilt=-30 * q, handL=UP_L, handR=UP_R)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=HIPS_L, handR=HIPS_R, look=(-1.0, 0.0), brows=(-12, -12), mouth="flat", tilt=-4, rise=girl_rise(t))
    st["blink"] = (t % 4.1) < 0.12
    if t < JUMP[1]: st.update(look=(-1.0, 0.0), brows=(10, 10), mouth="smile")
    if S(0) <= t < E(0) + 0.2: st.update(handR=(-170, -60), brows=(-18, 10), mouth="o")
    if FOLD <= t < PUSH[0]: st.update(handL=CLASP_L, handR=CLASP_R, brows=(-16, 8))                              # folds arms
    for i in (6, 8, 10, 12):
        if S(i) <= t < E(i): st.update(handR=(-150, -60), handL=CLASP_L)
    if S(12) <= t < E(12): st.update(handR=(170, -40), look=(1.0, 0.0))                                           # points to the other side
    if S(14) <= t < E(14) + 0.2: st.update(handL=(-120, -195 + 12 * math.sin(t * 22)), handR=(120, -195 + 12 * math.cos(t * 22)), brows=(-26, -26), mouth="o", tilt=-10)
    if PUSH[0] <= t < SNATCH:
        st.update(handR=(-170, -20 + 15 * math.sin(t * 14)), handL=(-120, 20 + 15 * math.cos(t * 14)), lean=10, brows=(-24, -24), mouth="o")   # pushing
    if SNATCH <= t < LEAVE[0]:
        st.update(pillow=True, handR=(-60, 70), handL=(-20, 70), brows=(-20, 10), mouth="smirk")
        if S(22) <= t: st.update(brows=(-10, -10), mouth="flat")
    if LEAVE[0] <= t < RETURN[0]: st.update(pillow=True, handR=(-60, 70), handL=(-20, 70), look=(1.0, 0.0), walk=t * 9, tilt=10)
    if RETURN[0] <= t < S(27): st.update(pillow=t < RETURN[1] - 0.4, handR=(-60, 70) if t < RETURN[1] - 0.4 else CLASP_R, handL=(-20, 70) if t < RETURN[1] - 0.4 else CLASP_L, look=(-1.0, 0.0), brows=(-8, 12), mouth="smirk")
    if RETURN[0] <= t < RETURN[1] - 0.4: st["walk"] = t * 9
    if S(27) <= t: st.update(handR=(-180, -40 + 12 * math.sin(t * 12)), handL=(-140, 10), lean=12, brows=(-18, -18), mouth="smirk", rise=0.0)   # shoves him
    if FALL + 0.3 <= t: st.update(handR=CLASP_R, handL=CLASP_L, lean=0, mouth="smile", eyes="happy", brows=(14, 14), tilt=8)   # satisfied
    if t < ENTER[1] + 0.5 and moving(girl_x, t): st["walk"] = t * 9
    st["amp"] = amp("H", t)
    return st
def draw_bedroom(cv, t):
    cv.drawRect(skia.Rect(-200, -400, W + 200, 1420), P(C("3a3f6a")))
    for i in range(10):
        cv.drawRect(skia.Rect(i * 120 + 50, -400, i * 120 + 62, 1420), P(C("353a62")))
    # window with moon + stars
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(640, 300, 980, 700), 10, 10), P(C("c9cbe0")))
    cv.drawRect(skia.Rect(656, 316, 964, 684), P(C("141a3a")))
    cv.drawCircle(880, 400, 46, P(C("fff6c8"))); cv.drawCircle(860, 390, 46, P(C("141a3a")))
    for (x, y) in ((700, 360), (760, 450), (700, 600), (930, 620), (820, 540)):
        cv.drawCircle(x, y, 4, P(C("ffffff")))
    cv.drawLine(810, 316, 810, 684, P(C("c9cbe0"), stroke=10)); cv.drawLine(656, 500, 964, 500, P(C("c9cbe0"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(640, 300, 980, 700), 10, 10), P(INK, stroke=7))
    # clock
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(180, 420, 440, 540), 18, 18), P(C("141414"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(180, 420, 440, 540), 18, 18), P(INK, stroke=6))
    text(cv, "12:00", 310, 505, 72, C("ff4a4a"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(-200, 1420, W + 200, H + 200), P(C("4a3a50")))
    # headboard + pillows
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(90, 900, 990, 1360), 50, 50), P(C("7a4a3a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(90, 900, 990, 1360), 50, 50), P(INK, stroke=7))
    for x in (GX, HX):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 170, 1020, x + 170, 1200), 60, 60), P(C("e8ecf6"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 170, 1020, x + 170, 1200), 60, 60), P(INK, stroke=6))

def draw_blanket(cv, t):
    bl = poly([(110, 1300), (970, 1300), (990, 1560), (90, 1560)])
    cv.drawPath(bl, P(C("5a7fc4"))); cv.drawPath(bl, P(INK, stroke=7))
    for k in range(6):
        cv.drawLine(170 + k * 150, 1320, 150 + k * 150, 1540, P(C("6f93d6"), stroke=10))
    cv.drawRect(skia.Rect(90, 1550, 990, 1610), P(C("7a4a3a"))); cv.drawRect(skia.Rect(90, 1550, 990, 1610), P(INK, stroke=6))

def pillow_shape(cv, x, y, rot):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    r = skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 26, 26)
    cv.drawRRect(r, P(C("7ec8a0"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.restore()

def hand_at(x, st, side, girl=False):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    sh = (84 if girl else 94) * (1 if side == "R" else -1)
    rel = st["handR" if side == "R" else "handL"]
    return x + sh + rel[0], hip - 224 + rel[1]

def nightstands(cv, t):
    glow = S(13) <= t < S(16)
    for x in (-20, 1000):
        cv.drawRect(skia.Rect(x, 1220, x + 100, 1420), P(C("6a4a3a"))); cv.drawRect(skia.Rect(x, 1220, x + 100, 1420), P(INK, stroke=6))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x + 30, 1180, x + 70, 1220), 6, 6), P(C("2b2b38")))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x + 35, 1185, x + 65, 1215), 4, 4), P(C("8fd3ff" if glow else "3a4a6a")))
        p = skia.Path(); p.moveTo(x + 50, 1220); p.cubicTo(x + 50, 1300, x + 90, 1320, x + 80, 1420)
        cv.drawPath(p, P(C("ffffff"), stroke=5))
        if glow: cv.drawCircle(x + 50, 1200, 70, P(C("8fd3ff", 0.35), blur=20))

def territory(cv, t):
    if not (JUMP[1] <= t < FOLD + 0.5 or S(27) <= t):
        return
    a = 0.85
    cv.save()
    for y in range(1310, 1560, 40):
        cv.drawLine(MID, y, MID, y + 22, P(C("e8262a", a), stroke=8))
    cv.restore()

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 10, 1040 - 235 * girl_rise(t))
WIDE = (1.0, 560, 1130)
TWO = (1.2, 540, 1040)

def camera(t):
    if t < S(0): return WIDE
    if PUSH[0] <= t < S(20): return (1.25, 470, 1020)
    if SNATCH <= t < S(21): return G_CU(t, 2.0)
    if LEAVE[0] <= t < S(25): return WIDE
    if SPREAD[0] <= t < S(27): return WIDE if t > RETURN[0] else (1.2, 560, 1060)
    if S(27) <= t: return WIDE if t > S(29) else TWO
    shots = [(0, H_CU), (1, G_CU), (2, H_CU), (3, G_CU), (4, lambda t: H_CU(t, 2.0)), (5, G_CU), (6, H_CU), (7, G_CU), (8, H_CU), (9, G_CU), (10, H_CU),
             (11, lambda t: G_CU(t, 2.0)), (12, TWO), (13, G_CU), (14, lambda t: H_CU(t, 2.2)), (15, G_CU), (21, H_CU), (22, H_CU), (23, G_CU), (24, H_CU), (25, G_CU)]
    cur = None
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    c = c(t) if callable(c) else c
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return c if c is WIDE else (c[0] * (1 + 0.05 * q), c[1], c[2])

def shake(t):
    for a, amt in ((S(14), 14), (S(16), 8), (S(20), 10), (FALL + 0.4, 22)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"MY": "b", "SIDE!": "b"}, 1: {"SIDE?": "y"}, 2: {"DATING!": "y"}, 3: {"TONIGHT": "y"}, 4: {"MOVE,": "b"}, 5: {"FINDERS": "b", "KEEPERS!": "b"},
      6: {"BATHROOM.": "y"}, 7: {"DOOR.": "y"}, 8: {"DOOR?": "y"}, 9: {"EMERGENCY.": "b"}, 10: {"EMERGENCY?": "y"}, 11: {"NEVER": "y", "KNOW!": "y"},
      12: {"THERE.": "y"}, 13: {"CHARGER.": "b"}, 14: {"CHARGER": "b", "BOTH": "b", "SIDES!": "b"}, 15: {"PREPARED": "y"}, 16: {"MOVE!": "b"},
      17: {"NOT": "b"}, 18: {"CHILD!": "y"}, 19: {"CHILD": "b", "BED!": "y"}, 20: {"MY": "b", "PILLOW!": "b"}, 21: {"EVERYTHING": "y", "YOURS": "y"},
      22: {"WHOLE": "y", "SIDE.": "y"}, 23: {"REALLY?": "y"}, 24: {"COUCH.": "b"}, 25: {"COME": "y", "BACK!": "y"}, 26: {"ENOUGH": "y", "SPACE": "y", "BOTH": "y"},
      27: {"BIG": "b", "HEAD!": "b"}, 28: {"COMPROMISE!": "b"}, 29: {"NOT": "b", "MEANT!": "b"}}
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





TOP = ["When you both want the same side of the bed…", "BED WARS"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 42)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 42, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def space_bar(cv, t):
    if t < S(27): return
    gx = guy_x(t); his = max(0.0, min(0.5, (gx - 60) / 970))
    cv.save(); cv.translate(540, 470)
    w = 600
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w / 2 - 6, -36, w / 2 + 6, 36), 16, 16), P(INK))
    cv.drawRect(skia.Rect(-w / 2, -30, -w / 2 + w * his, 30), P(C("3a7bd5")))
    cv.drawRect(skia.Rect(-w / 2 + w * his, -30, w / 2, 30), P(C("ff7aa8")))
    text(cv, f"HIS SPACE: {int(his * 200)}%", 0, 14, 34, C("ffffff"), tf=TF_BLACK, stroke=6, stroke_col=INK)
    cv.restore()

def render_frame(cv, t):
    z, wx, wy = camera(t)
    sx, sy = shake(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_bedroom(cv, t)
    nightstands(cv, t)
    gs = girl_state(t); gx = girl_x(t)
    us = guy_state(t); ux = guy_x(t)
    falling = t >= FALL
    if not falling: M.draw_person(cv, t, us, ux, "guy")
    if gx < 1340 and gs["rise"] < 0.5: M.draw_person(cv, t, gs, gx, "girl")
    draw_blanket(cv, t)
    territory(cv, t)
    if gx < 1340 and gs["rise"] >= 0.5: M.draw_person(cv, t, gs, gx, "girl")
    if falling: M.draw_person(cv, t, us, ux, "guy")
    for (st, x, girl) in ((us, ux, False), (gs, gx, True)):
        if st.get("pillow"):
            lx, ly = hand_at(x, st, "L", girl); rx, ry = hand_at(x, st, "R", girl)
            cv.save(); cv.translate((lx + rx) / 2, (ly + ry) / 2 - 20); r = skia.RRect.MakeRectXY(skia.Rect(-80, -50, 80, 50), 30, 30)
            cv.drawRRect(r, P(C("e8ecf6"))); cv.drawRRect(r, P(INK, stroke=6)); cv.restore()
    if FALL + 0.35 <= t < FALL + 0.9:
        q = (t - FALL - 0.35) / 0.55
        pts = [(80 + (130 if k % 2 == 0 else 60) * (1 + q) * math.cos(k * math.pi / 8), 1500 + (130 if k % 2 == 0 else 60) * (1 + q) * math.sin(k * math.pi / 8)) for k in range(16)]
        cv.drawPath(poly(pts), P(C("ffd21f", 1 - q))); cv.drawPath(poly(pts), P(INK, stroke=6))
        text(cv, "THUD!", 80, 1522, 64, C("e8262a", 1 - q), tf=TF_BLACK)
    cv.drawRect(skia.Rect(-300, -600, W + 300, H + 300), P(C("0a0f2a", 0.12)))
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("05060f", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    tag(cv, t, JUMP[1], S(1) + 0.4, "LEFT SIDE: CLAIMED", 470, col="3a7bd5", fg="ffffff", size=56)
    tag(cv, t, S(14), S(16), "CHARGERS: 2   SIDES: 2", 470, col="ffd23f", size=54)
    tag(cv, t, PUSH[0], SNATCH + 0.4, "BED WARS", 470, col="e8262a", fg="ffffff", size=64)
    space_bar(cv, t)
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
