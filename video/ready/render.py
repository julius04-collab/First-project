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
GDOOR, GSEAT, HX, OFFR = 360.0, 560.0, 830.0, 1350.0
SIT = (E(2) + 0.3, E(2) + 1.2)
IN1 = (E(3) + 0.2, S(4) - 0.1)
OUT1 = (E(7) + 0.05, E(7) + 0.6)
CARD1 = (E(7) + 0.6, E(7) + 1.9)
IN2 = (CARD1[1], S(8) - 0.05)
LOOKUP = (E(12) + 0.1, E(12) + 1.1)
OUT2 = (E(12) + 0.4, E(12) + 1.0)
CARD2 = (E(12) + 1.1, E(12) + 2.3)
IN3 = (CARD2[1], S(13) - 0.05)
TODOOR = (S(14), E(15))
DOOR = E(15) + 0.15
OUT3 = (E(16) + 0.05, E(16) + 0.7)
CARD3 = (E(17) + 0.3, E(17) + 1.6)
BEARD = (CARD3[1], S(18))
IN4 = (S(18) - 0.7, S(18) - 0.05)
STOP = (E(18), S(19))
GRAB = E(22) + 0.05
RUN0 = S(23) + 0.3
BLACK = TOTAL - 0.3
ANGRY = (6, 11, 21, 23)
WAIT = [(S(2), "30 MIN"), (CARD1[0], "50 MIN"), (CARD2[0], "1 HR 05 MIN"), (CARD3[0], "2 HRS 05 MIN")]

def walk_seg(t, segs, start):
    x = start
    for (a, b), (x0, x1) in segs:
        if t >= a: x = lerp(x0, x1, ss(a, b, t))
    return x

def girl_x(t):
    return walk_seg(t, [(IN1, (OFFR, HX)), (OUT1, (HX, OFFR)), (IN2, (OFFR, HX)), (OUT2, (HX, OFFR)), (IN3, (OFFR, HX)),
                        (OUT3, (HX, OFFR)), (IN4, (OFFR, HX))], OFFR)
def guy_x(t):
    x = walk_seg(t, [(SIT, (GDOOR, GSEAT)), (TODOOR, (GSEAT, GDOOR))], GDOOR)
    if t >= RUN0: x = GDOOR + 1100 * (t - RUN0)
    return x
def guy_rise(t):
    if SIT[0] + 0.6 <= t < TODOOR[0]: return 1 - ss(SIT[0] + 0.6, SIT[1], t) + ss(S(14) - 0.4, S(14), t)
    return 1.0

def moving(fn, t): return abs(fn(t + 0.03) - fn(t - 0.03)) > 2

REST_L, REST_R = (-30, 175), (30, 175)
UP_L, UP_R = (-120, -190), (120, -190)
CLASP_L, CLASP_R = (60, 60), (-60, 60)
HIPS_L, HIPS_R = (-18, 168), (18, 168)
WATCH = (60, -90)

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="flat", grass="mouth", tilt=0, rise=guy_rise(t))
    st["blink"] = (t % 3.7) < 0.12
    if t < S(0): st.update(handL=WATCH, look=(-0.2, 0.7), brows=(14, 14))                                       # checks his watch
    if S(0) <= t < E(0): st.update(handR=(150, -130), look=(1.0, -0.2), mouth="o")
    if S(2) <= t < E(2): st.update(handL=WATCH, handR=(140, -100), brows=(-6, -6))
    if E(2) <= t < SIT[1]: st.update(look=(0.0, -0.3), eyes="closed", brows=(14, 14), mouth="flat")             # sighs
    if S(4) <= t < E(4): st.update(handL=UP_L, handR=UP_R, eyes="happy", mouth="smile", brows=(16, 16))
    if S(6) <= t < E(6) + 0.2: st.update(eyes="wide", brows=(24, 24), mouth="o", handL=(-130, -150), handR=(130, -150))
    if S(9) <= t < E(9): st.update(eyes="happy", mouth="smile", handR=(-60, -40), brows=(16, 16))
    if S(11) <= t < E(11) + 0.2: st.update(eyes="wide", brows=(24, 24), mouth="o", handL=(-130, -150), handR=(130, -150))
    if LOOKUP[0] <= t < CARD2[0]: st.update(look=(0.0, -1.0), brows=(16, 16), mouth="flat", tilt=-10)            # looks at the ceiling
    if S(14) <= t < E(14): st.update(brows=(-6, 16), tilt=-8)
    if DOOR - 0.2 <= t < S(16): st.update(handL=(-160, -10), look=(-1.0, 0.0), mouth="smile")                   # opens the door
    if S(16) <= t < S(18): st.update(eyes="wide", brows=(20, 20), mouth="o")
    if S(17) <= t: st.update(look=(0.0, 0.0), eyes="n", brows=(12, 12), mouth="flat", handL=REST_L, tilt=-4)
    if BEARD[0] <= t < S(18): st.update(eyes="closed", brows=(16, 16), tilt=-10, look=(0.0, 0.3), lean=-6)       # grew old
    if S(18) <= t: st.update(eyes="wide", look=(1.0, 0.0), brows=(18, 18), mouth="smile", tilt=0, lean=0)
    if STOP[0] <= t: st.update(mouth="flat", brows=(16, 16), handL=(40, 120), handR=(-40, 120), sweat=True)      # uh oh
    if S(20) <= t < E(20): st.update(mouth="smile", eyes="n", brows=(18, 18), tilt=8)
    if S(21) <= t: st.update(eyes="wide", brows=(22, 22), mouth="o")
    if S(22) <= t < E(22): st.update(handR=(130, -110), mouth="smile", eyes="n")
    if GRAB <= t: st.update(handL=UP_L, handR=UP_R, eyes="wide", mouth="o", brows=(24, 24), look=(1.0, 0.0))
    if moving(guy_x, t): st["walk"] = t * (18 if t >= RUN0 else 9); st["look"] = (1.0 if guy_x(t + 0.03) > guy_x(t - 0.03) else -1.0, 0.0)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=HIPS_L, handR=HIPS_R, look=(-1.0, 0.0), brows=(10, 10), mouth="smile", tilt=6, rise=1.0)
    st["blink"] = (t % 4.1) < 0.12
    if S(4) <= t < S(5): st.update(eyes="happy", brows=(14, 14))                                               # walks out looking beautiful
    for i in (5, 10, 16):
        if S(i) <= t < E(i): st.update(handR=(-150, -170), brows=(16, 16), mouth="o")
    if S(7) <= t < E(7): st.update(handR=(-150, -80), mouth="smile", eyes="happy")
    if S(8) <= t < E(8): st.update(handL=(-120, -150), handR=(120, -150), eyes="happy")
    if S(12) <= t < E(12): st.update(handR=(-150, 60), look=(-0.3, 0.8), brows=(-6, 12), mouth="flat")          # looks at shoes
    if S(13) <= t: st.update(bag=True)
    if S(15) <= t < E(15): st.update(eyes="happy", handR=(-120, -120))
    if S(18) <= t: st.update(eyes="happy", handL=(-120, -150), handR=(120, -150), brows=(14, 14))
    if S(19) <= t: st.update(eyes="n", handL=HIPS_L, handR=HIPS_R, brows=(-10, 14), mouth="flat")
    if S(21) <= t < E(21) + 0.2: st.update(handL=(-120, -195 + 12 * math.sin(t * 22)), handR=(120, -195 + 12 * math.cos(t * 22)), brows=(-28, -28), mouth="o", tilt=-10)
    if E(21) + 0.2 <= t < GRAB: st.update(brows=(-24, -24), mouth="flat", eyes="n")
    if GRAB <= t: st.update(handR=(30, -230), handL=(-120, -60), pillow=True, brows=(-28, -28), mouth="o", look=(1.0 if t > RUN0 + 0.25 else -1.0, 0.0))
    if moving(girl_x, t): st["walk"] = t * 10; st["look"] = (1.0 if girl_x(t + 0.03) > girl_x(t - 0.03) else -1.0, 0.0)
    st["amp"] = amp("H", t)
    return st
def draw_door(cv, t):
    k = ss(DOOR, DOOR + 0.35, t) * (1 - ss(S(18) - 0.4, S(18), t))
    x0, x1, y0, y1 = DOORX[0], DOORX[1], 620, 1420
    cv.drawRect(skia.Rect(x0 - 16, y0 - 16, x1 + 16, y1), P(C("8a5a3a"))); cv.drawRect(skia.Rect(x0 - 16, y0 - 16, x1 + 16, y1), P(INK, stroke=7))
    cv.drawRect(skia.Rect(x0, y0, x1, y1), P(0, shader=lin(0, y0, 0, y1, [C("3b2a6b"), C("e0708a"), C("6aa36a")], [0, 0.6, 0.62])))
    w = (x1 - x0) * (1 - 0.82 * k)
    cv.drawRect(skia.Rect(x0, y0, x0 + w, y1), P(C("b9774a"))); cv.drawRect(skia.Rect(x0, y0, x0 + w, y1), P(INK, stroke=6))
    if w > 80:
        cv.drawRect(skia.Rect(x0 + 24, y0 + 30, x0 + w - 24, y0 + 330), P(C("a8683f"))); cv.drawRect(skia.Rect(x0 + 24, y0 + 30, x0 + w - 24, y0 + 330), P(INK, stroke=4))
        cv.drawRect(skia.Rect(x0 + 24, y0 + 380, x0 + w - 24, y1 - 40), P(C("a8683f"))); cv.drawRect(skia.Rect(x0 + 24, y0 + 380, x0 + w - 24, y1 - 40), P(INK, stroke=4))
        cv.drawCircle(x0 + w - 30, 1040, 13, P(C("e8c34a"))); cv.drawCircle(x0 + w - 30, 1040, 13, P(INK, stroke=4))
    # doormat
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(20, 1600, 280, 1640), 10, 10), P(C("7a4b3a")))

def pillow_shape(cv, x, y, rot):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    r = skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 26, 26)
    cv.drawRRect(r, P(C("7ec8a0"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.restore()

DOORX = (30, 250)
def wall_clock(cv, t):
    mins = 30
    for t0, lab in WAIT:
        if t >= t0: mins = {"30 MIN": 30, "50 MIN": 50, "1 HR 05 MIN": 65, "2 HRS 05 MIN": 125}[lab]
    for (a, b), (m0, m1) in ((CARD1, (30, 50)), (CARD2, (50, 65)), (CARD3, (65, 125))):
        if a <= t < b: mins = lerp(m0, m1, (t - a) / (b - a))
    cx, cy = 750, 470
    cv.drawCircle(cx, cy, 96, P(C("ffffff"))); cv.drawCircle(cx, cy, 96, P(INK, stroke=8))
    for k in range(12):
        an = k * math.pi / 6; cv.drawLine(cx + 78 * math.cos(an), cy + 78 * math.sin(an), cx + 88 * math.cos(an), cy + 88 * math.sin(an), P(INK, stroke=5))
    ma = -math.pi / 2 + (mins / 60) * 2 * math.pi
    ha = -math.pi / 2 + ((7 + mins / 60) / 12) * 2 * math.pi
    cv.drawLine(cx, cy, cx + 70 * math.cos(ma), cy + 70 * math.sin(ma), P(INK, stroke=7))
    cv.drawLine(cx, cy, cx + 45 * math.cos(ha), cy + 45 * math.sin(ha), P(C("e8262a"), stroke=9))
    cv.drawCircle(cx, cy, 8, P(INK))

def handbag(cv, gx, st):
    hip = M.SEAT - 18 - 200 * st["rise"]
    hx, hy = gx - 84 + st["handL"][0], hip - 224 + st["handL"][1]
    cv.drawArc(skia.Rect(hx - 30, hy - 10, hx + 30, hy + 40), 180, 180, False, P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(hx - 45, hy + 14, hx + 45, hy + 80), 12, 12), P(C("e84a8a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(hx - 45, hy + 14, hx + 45, hy + 80), 12, 12), P(INK, stroke=5))

def beard(cv, gx, a):
    if a <= 0: return
    hip = M.SEAT - 18 - 200
    hy = hip - 366
    bp = skia.Path(); bp.moveTo(gx - 70, hy + 30); bp.cubicTo(gx - 80, hy + 200, gx - 20, hy + 330, gx + 10, hy + 360)
    bp.cubicTo(gx + 40, hy + 300, gx + 90, hy + 200, gx + 70, hy + 30); bp.cubicTo(gx + 20, hy + 70, gx - 20, hy + 70, gx - 70, hy + 30); bp.close()
    cv.drawPath(bp, P(C("f2f2f2", a))); cv.drawPath(bp, P(C("141414", a), stroke=5))
    for k in range(5): cv.drawLine(gx - 40 + k * 20, hy + 90, gx - 30 + k * 15, hy + 260, P(C("cfcfcf", a), stroke=3))
    # cobweb from his head to the wall
    for k in range(4):
        cv.drawLine(gx - 100, hy - 100, gx - 100 - 60 * k, hy - 220, P(C("ffffff", 0.8 * a), stroke=3))
    for r in (40, 80, 120):
        cv.drawArc(skia.Rect(gx - 100 - r * 1.5, hy - 100 - r * 1.2, gx - 100 + r * 0.3, hy - 100 + r * 0.2), 200, 70, False, P(C("ffffff", 0.8 * a), stroke=3))

def sparkles(cv, t, x, y, t0, dur=0.9, col="ffe24a"):
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur
    for j in range(8):
        an = j * 0.785 + q * 2; r = 80 + 120 * q
        px, py = x + r * math.cos(an), y + r * math.sin(an); s = 20 * (1 - q) + 5
        pts = [(px + s * math.cos(k * math.pi / 4) * (1 if k % 2 == 0 else 0.35), py + s * math.sin(k * math.pi / 4) * (1 if k % 2 == 0 else 0.35)) for k in range(8)]
        cv.drawPath(poly(pts), P(C(col, 1 - q)))

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 10, 805)
WIDE = (1.0, 560, 1130)
TWO = (1.15, 600, 1060)

def camera(t):
    if t < S(1): return (1.5, GDOOR + 30, 900)
    if S(1) <= t < S(2): return (1.2, 700, 1000)
    if IN1[0] <= t < S(5): return WIDE
    if LOOKUP[0] <= t < OUT2[1]: return G_CU(t, 2.0)
    if BEARD[0] <= t < S(18) - 0.7: k = (t - BEARD[0]) / max(0.1, S(18) - 0.7 - BEARD[0]); return G_CU(t, lerp(1.6, 2.0, k))
    if IN4[0] <= t < S(19): return WIDE
    if STOP[0] <= t < S(19): return G_CU(t, 2.0)
    if GRAB <= t: return WIDE
    if TODOOR[0] <= t < S(16) + 0.2: return WIDE
    if OUT3[0] <= t < S(17): return WIDE
    shots = [(2, G_CU), (3, (1.2, 700, 1000)), (5, H_CU), (6, lambda t: G_CU(t, 2.1)), (7, H_CU), (8, TWO), (9, G_CU), (10, H_CU),
             (11, lambda t: G_CU(t, 2.1)), (12, H_CU), (13, TWO), (14, G_CU), (17, lambda t: G_CU(t, 2.0)), (19, H_CU), (20, lambda t: G_CU(t, 2.0)),
             (21, lambda t: H_CU(t, 2.3)), (22, G_CU)]
    cur = None
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    if cur is None: return WIDE
    i, c = cur
    c = c(t) if callable(c) else c
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return c if c is WIDE else (c[0] * (1 + 0.05 * q), c[1], c[2])

def shake(t):
    for a, amt in ((S(6), 12), (S(11), 12), (S(21), 18)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"READY?": "y"}, 1: {"ALMOST": "y", "DONE!": "b"}, 2: {"30": "b", "MINUTES!": "b"}, 3: {"FINISHING": "y"}, 4: {"FINALLY!": "y", "GO!": "y"},
      5: {"HAIR.": "b"}, 6: {"HAIR?!": "b"}, 7: {"FIVE": "b", "MINUTES.": "b"}, 8: {"READY!": "y"}, 9: {"GOODNESS!": "y"}, 10: {"SHOES.": "b"},
      11: {"WHY?!": "b"}, 12: {"MATCH": "y", "OUTFIT.": "y"}, 13: {"GO!": "y"}, 14: {"SURE?": "b"}, 15: {"YES!": "y"}, 16: {"PERFUME!": "b"},
      17: {"GROW": "y", "OLD": "b"}, 18: {"DONE!": "y"}, 19: {"NOW?": "y"}, 20: {"BATHROOM.": "b"}, 21: {"WHAT?!": "b"}, 22: {"NATURE": "y", "CLOCK!": "b"},
      23: {"COMING!": "b"}}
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





TOP = ["When she says \"I'm almost ready\"…", "2 HOURS LATER…"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def wipe_card(cv, t, rng, label):
    if not (rng[0] <= t < rng[1]): return
    q = (t - rng[0]) / (rng[1] - rng[0])
    x = lerp(-W, 0, ss(0, 0.2, q)) if q < 0.5 else lerp(0, W, ss(0.8, 1.0, q))
    cv.drawRect(skia.Rect(x, 0, x + W, H), P(C("ffd21f")))
    cv.save(); cv.translate(x, 0)
    text(cv, label, 540, 980, 96, C("141414"), tf=TF_BLACK)
    cv.restore()

def render_frame(cv, t):
    z, wx, wy = camera(t)
    sx, sy = shake(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    CO.draw_room(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    wall_clock(cv, t)
    draw_door(cv, t)
    us = guy_state(t); ux = guy_x(t)
    if ux < 1350: M.draw_person(cv, t, us, ux, "guy")
    if BEARD[0] <= t < S(18): beard(cv, ux, min(1, (t - BEARD[0]) / 0.2))
    if S(18) <= t < S(18) + 0.4:
        q = (t - S(18)) / 0.4
        for j in range(8): cv.drawCircle(ux + 90 * q * math.cos(j * 0.785), M.SEAT - 218 - 300 + 60 * q * math.sin(j * 0.785), 40 * (1 - q) + 8, P(C("e0e0e0", 1 - q)))
    gs = girl_state(t); gx = girl_x(t)
    if gx < 1340:
        M.draw_person(cv, t, gs, gx, "girl")
        if gs.get("bag"): handbag(cv, gx, gs)
        if gs.get("pillow"):
            hip = M.SEAT - 18 - 200
            pillow_shape(cv, gx + 84 + gs["handR"][0], hip - 224 + gs["handR"][1] - 40, 15 * math.sin(t * 12))
    for t0 in (S(8) - 0.3, S(13) - 0.3, S(18) - 0.3):
        sparkles(cv, t, gx, M.SEAT - 218 - 366, t0, 1.0, "ff9ec4" if t0 > S(17) else "ffe24a")
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    lab = None
    for t0, l in WAIT:
        if t >= t0: lab = l
    if lab and t < GRAB: chip(cv, 540, 470, f"TIME WAITED: {lab}", a=1, col="e8262a", fg="ffffff", size=52)
    wipe_card(cv, t, CARD1, "20 MINUTES LATER…")
    wipe_card(cv, t, CARD2, "15 MINUTES LATER…")
    wipe_card(cv, t, CARD3, "1 HOUR LATER…")
    if not any(a <= t < b for a, b in (CARD1, CARD2, CARD3)): draw_caption(cv, t)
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
