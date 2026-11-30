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
GSTAND, GX, HX, GAWAY = 420.0, 330.0, 740.0, 140.0
ENTER = (0.1, 1.7)
SQUEEZE = (E(3), S(4) + 0.3)
SIT1 = (E(4) + 0.1, E(4) + 0.9)
UP = (E(10) + 0.05, E(10) + 0.5)
FIX = (E(10) + 0.5, S(11) + 0.6)
SITH = (E(14) + 0.1, E(14) + 0.7)
AWAY = (E(17) + 0.05, E(17) + 1.2)
COMEBACK = (E(22) + 0.1, E(22) + 1.4)
BREATH = (E(22) + 1.4, S(23))
HPAUSE = (E(25), S(26))
GETUP = (E(30) + 0.1, E(30) + 0.7)
LEAVE = (E(31) + 0.1, S(33) - 0.1)
BLACK = TOTAL - 0.5
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (10, 14, 16, 18, 20, 22, 24, 26, 28, 30)

def guy_x(t):
    if t < ENTER[1]: return lerp(-250, GSTAND, ss(ENTER[0], ENTER[1], t))
    if t < AWAY[0]: return lerp(GSTAND, GX, ss(SIT1[0], SIT1[1] - 0.3, t))
    if t < COMEBACK[0]: return lerp(GX, GAWAY, ss(AWAY[0] + 0.3, AWAY[1], t))
    if t < LEAVE[0]: return lerp(GAWAY, GX, ss(COMEBACK[0], COMEBACK[1] - 0.4, t))
    return lerp(GX, GAWAY, ss(LEAVE[0], LEAVE[1], t))
def guy_rise(t):
    r = 1 - ss(SIT1[1] - 0.4, SIT1[1], t)
    if AWAY[0] <= t < COMEBACK[1]: r = max(r, ss(AWAY[0], AWAY[0] + 0.3, t) * (1 - ss(COMEBACK[1] - 0.4, COMEBACK[1], t)))
    if t >= GETUP[0]: r = ss(GETUP[0], GETUP[1], t)
    return r
def guy_walking(t):
    return t < ENTER[1] or (SIT1[0] <= t < SIT1[1] - 0.3) or (AWAY[0] + 0.3 <= t < AWAY[1]) or (COMEBACK[0] <= t < COMEBACK[1] - 0.4) or (LEAVE[0] <= t < LEAVE[1])
def girl_rise(t): return ss(UP[0], UP[1], t) * (1 - ss(SITH[0], SITH[1], t))

FOLD_L, FOLD_R = (150, 30), (-150, 30)
def anger(t):
    """0..1 'I'm fine' meter"""
    pts = [(0, 0.3), (S(1), 0.45), (S(3), 0.6), (E(3), 0.7), (S(10), 0.75), (S(10) + 0.3, 1.0), (S(13), 1.0), (S(14), 0.95), (S(16), 0.9), (S(18), 1.0),
           (S(26), 1.0), (E(26), 0.6), (S(30), 1.0), (E(30), 0.85), (S(32), 0.4), (S(33), 0.1), (TOTAL, 0.1)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t < b: return lerp(va, vb, ss(a, b, t) if b - a < 1 else (t - a) / (b - a))
    return 0.1

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(14, 14), mouth="flat", grass="mouth", tilt=0, rise=guy_rise(t))
    st["blink"] = (t % 3.7) < 0.12
    if t < SIT1[0]: st.update(phone=True, handL=(60, -120))
    if S(0) <= t < E(0): st.update(look=(1.0, 0.0), mouth="smile")
    if S(2) <= t < E(2): st.update(brows=(18, 18), tilt=6)
    if SQUEEZE[0] <= t < SIT1[0]: st.update(eyes="wide", brows=(22, 22), sweat=True, lean=-6)
    for i in (5, 7, 9):
        if S(i) <= t < E(i): st.update(handR=(120, -90), brows=(18, 18), tilt=6)
    if S(10) <= t < E(10) + 0.3: st.update(eyes="wide", brows=(24, 24), mouth="o", lean=-10)
    if FIX[0] <= t < S(11): st.update(look=(1.0, -0.6), brows=(18, 6))
    if S(11) <= t < E(11): st.update(look=(0.0, 0.0), mouth="smirk", brows=(16, 4), tilt=6)          # aside to camera
    if S(12) <= t < E(12): st.update(eyes="wide", brows=(24, 24), mouth="o", sweat=True)
    if S(13) <= t < E(13): st.update(eyes="happy", mouth="smile", handL=(-130, -150), handR=(130, -150), brows=(20, 20), sweat=True)
    if S(14) <= t < E(14): st.update(eyes="wide", brows=(22, 22), sweat=True)
    if S(15) <= t < E(15): st.update(handL=(-120, -60), handR=(120, -60), brows=(16, 16), mouth="smile")
    if S(17) <= t < E(17): st.update(handR=(120, -90), brows=(16, 16), mouth="smile")
    if AWAY[0] <= t < COMEBACK[0]: st.update(look=(-1.0, 0.0), mouth="smile")
    if S(18) <= t < E(18): st.update(look=(1.0, 0.0), eyes="wide", brows=(24, 24), mouth="o", sweat=True)
    if S(19) <= t < E(19): st.update(look=(1.0, 0.0), handL=(-130, -100), handR=(130, -100), brows=(22, 22), mouth="o")
    if S(20) <= t < E(20): st.update(look=(1.0, 0.0), eyes="wide", brows=(24, 24))
    if S(21) <= t < E(21): st.update(look=(1.0, 0.0), handL=(-90, -150), handR=(150, -40), brows=(22, 6), tilt=-8)   # scratching head
    if S(22) <= t < COMEBACK[0]: st.update(look=(1.0, 0.0), eyes="wide", brows=(24, 24), sweat=True)
    if COMEBACK[0] <= t < S(23): st.update(look=(1.0, 0.0), brows=(16, 16), mouth="flat")
    if BREATH[0] <= t < S(23): st.update(eyes="closed", rise=guy_rise(t), bob=-12 * math.sin(math.pi * ss(BREATH[0], S(23), t)))
    if S(23) <= t < E(23): st.update(handR=(120, -90), brows=(16, 16), mouth="smile")
    if S(24) <= t < E(24): st.update(eyes="wide", brows=(22, 22), mouth="o")
    if S(25) <= t < E(25): st.update(handL=(-130, -60), handR=(130, -60), brows=(18, 18), mouth="smile")
    if HPAUSE[0] <= t < S(26): st.update(brows=(18, 18), mouth="flat", lean=6)
    if S(26) <= t < E(26): st.update(brows=(18, 18), mouth="flat")
    if S(27) <= t < E(27) + 0.2: st.update(eyes="wide", brows=(26, 26), mouth="o", handL=(-130, -150), handR=(130, -150))
    if S(29) <= t < E(29): st.update(handL=(-140, -60), handR=(140, -60), brows=(20, 20), mouth="o")
    if S(30) <= t < GETUP[0]: st.update(eyes="wide", brows=(24, 24), mouth="flat", lean=-10, sweat=True)
    if GETUP[0] <= t < LEAVE[0]: st.update(brows=(16, 16), mouth="flat")
    if LEAVE[0] <= t: st.update(look=(-1.0, 0.0), mouth="smile")
    if S(32) <= t < E(32): st.update(look=(1.0, 0.0), handR=(120, -150), mouth="smile", brows=(18, 18))        # thumbs up "okay!"
    if S(33) <= t: st.update(look=(0.0, 0.0), eyes="happy", mouth="smile", handR=(120, -170), brows=(18, 18), tilt=6)
    if guy_walking(t): st["walk"] = t * 9
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=FOLD_L, handR=FOLD_R, look=(-1.0, 0.0), brows=(-14, -14), mouth="flat", tilt=0, rise=girl_rise(t), eyes="n", lean=0)
    st["blink"] = (t % 4.1) < 0.12
    if t < S(1): st.update(look=(0.3, 0.0))
    if SQUEEZE[0] <= t < SQUEEZE[1]: st.update(handL=(110, 40), handR=(-110, 40), brows=(-20, -20), look=(0.0, 0.0), eyes="closed" if (t % 0.5) < 0.25 else "n")
    for i in (6, 8):
        if S(i) <= t < E(i) + 0.4: st.update(look=(1.0, 0.0), brows=(-16, -16))      # looks away
    if S(10) <= t < E(10): st.update(handL=(-130, -150), handR=(130, -150), mouth="o", brows=(-22, -22), eyes="wide")
    if FIX[0] <= t < S(12): st.update(look=(1.0, 0.6), handL=(170, 170), handR=(40, 170), brows=(-16, -16), lean=10)     # straightens the cushion
    if S(12) <= t < E(12): st.update(look=(-1.0, 0.0), handL=REST_L, handR=REST_R, brows=(-22, -22), eyes="wide")
    if E(12) <= t < SITH[0]: st.update(handL=(-30, 175), handR=(-140, -100), brows=(-20, -20), mouth="o" if amp("H", t) > 0.03 else "flat")
    if S(16) <= t < E(16): st.update(handL=(-130, -150), handR=(130, -150), mouth="o")
    if S(18) <= t < E(18): st.update(handR=(-200, -60), eyes="wide", mouth="o", brows=(-22, -22))
    if S(20) <= t < E(20): st.update(handR=(-160, -120), mouth="o", brows=(-22, -22))
    if S(22) <= t < E(22): st.update(look=(1.0, 0.0), brows=(-18, -18), tilt=-8)
    if S(24) <= t < E(24): st.update(handL=(-130, -100), handR=(130, -100), eyes="wide", mouth="o")
    if HPAUSE[0] <= t < S(26): st.update(look=(0.0, 0.6), brows=(10, 10), mouth="flat", tilt=-6)   # softens
    if S(26) <= t < E(26): st.update(handL=FOLD_L, handR=FOLD_R, brows=(-10, 10), mouth="o")
    if S(28) <= t < E(28): st.update(handL=(-130, -150), handR=(130, -150), mouth="o", eyes="wide")
    if S(30) <= t < E(30) + 0.3: st.update(handR=(-210, -80), eyes="wide", mouth="o", brows=(-24, -24), lean=-8)
    if S(32) <= t < E(32): st.update(handR=(-120, -170), mouth="smile", brows=(14, 14), eyes="happy", look=(-1.0, 0.0))
    if S(33) <= t: st.update(handL=(60, 60), handR=(-60, 60), mouth="smile", brows=(14, 14), eyes="happy", tilt=6)
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- props
def pillow(cv, t, gx):
    if not (SQUEEZE[0] - 0.2 <= t < SIT1[1] + 0.5): return
    a = min(1, (t - SQUEEZE[0] + 0.2) * 5, (SIT1[1] + 0.5 - t) * 3)
    sq = 1 - 0.35 * max(0, math.sin((t - SQUEEZE[0]) * 14)) if t < SQUEEZE[1] else 1
    cv.save(); cv.translate(gx, 1180); cv.scale(sq, 2 - sq)
    r = skia.RRect.MakeRectXY(skia.Rect(-85, -70, 85, 70), 34, 34)
    cv.drawRRect(r, P(C("7ec8a0", a))); cv.drawRRect(r, P(C("141414", a), stroke=6)); cv.restore()

def frame_fix(cv, t):
    """she straightens the (already straight) green cushion"""
    if not (FIX[0] <= t < FIX[1] + 0.2): return
    ang = 8 + 6 * math.sin((t - FIX[0]) * 9) * (1 - ss(FIX[0], FIX[1], t))
    cv.drawRect(skia.Rect(788, 1080, 978, 1290), P(C("e46f4a")))
    cv.save(); cv.translate(880, 1180); cv.rotate(ang)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-80, -80, 80, 80), 30, 30), P(C("7ec8a0"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-80, -80, 80, 80), 30, 30), P(INK, stroke=6))
    cv.restore()

def steam(cv, t, gx, gy):
    lv = anger(t)
    if lv < 0.85 or t >= S(32): return
    for side in (-1, 1):
        for j in range(3):
            q = ((t * 1.6) + j / 3) % 1
            x = gx + side * (90 + 40 * q); y = gy - 100 * q
            cv.drawCircle(x, y, 18 + 26 * q, P(C("ffffff", 0.85 * (1 - q)))); cv.drawCircle(x, y, 18 + 26 * q, P(C("9aa0aa", 0.6 * (1 - q)), stroke=4))

def choc(cv, x, y, s=1.0, rot=0, bitten=True):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    pth = skia.Path(); pth.addRRect(skia.RRect.MakeRectXY(skia.Rect(-110, -50, 110, 50), 10, 10))
    if bitten:
        for (bx, by) in ((110, -30), (110, 10), (95, 45)):
            c = skia.Path(); c.addCircle(bx, by, 26); pth = skia.Op(pth, c, skia.PathOp.kDifference_PathOp)
    cv.drawPath(pth, P(C("6b3a1f"))); cv.drawPath(pth, P(INK, stroke=6))
    for gx in (-70, -20, 30):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(gx - 20, -36, gx + 20, -4), 5, 5), P(C("845030")))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(gx - 20, 4, gx + 20, 36), 5, 5), P(C("845030")))
    w = poly([(-130, -58), (-40, -58), (-40, 58), (-130, 58)]); cv.drawPath(w, P(C("e8262a"))); cv.drawPath(w, P(INK, stroke=6))
    text(cv, "CHOC", -85, 10, 26, C("ffffff"), tf=TF_BLACK)
    cv.restore()

def crime_card(cv, t):
    if not (S(26) + 0.9 <= t < S(29)): return
    q = ease_out_back(min(1, (t - S(26) - 0.9) * 4)); al = min(1, (S(29) - t) * 5)
    cv.save(); cv.translate(540, 1150); cv.rotate(-4); cv.scale(0.85 * q, 0.85 * q)
    r = skia.RRect.MakeRectXY(skia.Rect(-250, -120, 250, 130), 20, 20)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=12)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=6))
    text(cv, "THE CRIME:", 0, -72, 42, C("e8262a", al), tf=TF_BLACK)
    choc(cv, 0, 10, 0.9, 0); text(cv, "HER LAST CHOCOLATE BAR", 0, 108, 30, C("141414", al), tf=TF_BLACK)
    cv.restore()

def meter(cv, t):
    if not (S(1) <= t < BLACK): return
    lv = anger(t); al = min(1, (t - S(1)) * 4)
    x0, x1, y = 270, 810, 340
    label = "SHE'S \"FINE\" METER"
    text(cv, label, 540, y - 14, 30, C("141414", al), tf=TF_BLACK)
    r = skia.RRect.MakeRectXY(skia.Rect(x0, y, x1, y + 40), 20, 20)
    cv.drawRRect(r, P(C("ffffff", al))); cv.save(); cv.clipRRect(r, doAntiAlias=True)
    cv.drawRect(skia.Rect(x0, y, x0 + (x1 - x0) * lv, y + 40), P(0, shader=lin(x0, 0, x1, 0, [C("4cd07a"), C("ffd23f"), C("ff7a2a"), C("e8262a")])))
    cv.restore(); cv.drawRRect(r, P(C("141414", al), stroke=5))
    if lv > 0.97 and (t * 6) % 1 < 0.5:
        text(cv, "DANGER", x0 + (x1 - x0) * 0.86, y + 30, 26, C("ffffff", al), tf=TF_BLACK)

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, HX - 20, 1040 - 190 * girl_rise(t))
WIDE = (1.0, 560, 1130)
TWO = (1.25, 540, 1050)

def camera(t):
    if t < S(1): return WIDE
    if SQUEEZE[0] <= t < S(4): return H_CU(t, 1.7)
    if SIT1[0] <= t < S(5): return TWO
    if UP[0] <= t < S(11): return (1.15, 640, 1000)
    if SITH[0] <= t < S(15): return TWO
    if AWAY[0] <= t < S(18): return (1.1, 480, 1080)
    if S(18) <= t < S(19): return (1.1, 480, 1080)
    if E(22) <= t < S(23): return (1.15, 520, 1080) if t < COMEBACK[1] else G_CU(t, 1.9)
    if HPAUSE[0] <= t < S(26): return H_CU(t, 2.0)
    if GETUP[0] <= t < S(32): return (1.1, 480, 1060)
    if S(32) <= t < S(33): return H_CU(t, 1.9)
    if S(33) <= t: k = ss(S(33), TOTAL, t); return (lerp(1.8, 2.1, k), GAWAY + 40, 820)
    shots = [(1, H_CU), (2, G_CU), (3, H_CU), (5, G_CU), (6, H_CU), (7, G_CU), (8, H_CU), (9, G_CU), (10, lambda t: H_CU(t, 2.1)),
             (11, lambda t: G_CU(t, 2.0)), (12, H_CU), (13, G_CU), (14, H_CU), (15, G_CU), (16, H_CU), (17, G_CU),
             (19, G_CU), (20, H_CU), (21, G_CU), (22, H_CU), (23, G_CU), (24, H_CU), (25, G_CU), (26, H_CU), (27, lambda t: G_CU(t, 2.2)),
             (28, lambda t: H_CU(t, 2.1)), (29, G_CU), (30, lambda t: H_CU(t, 2.1)), (31, G_CU)]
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
    for a, amt in ((S(10), 14), (S(18), 10), (S(27), 14), (S(30), 14)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"OKAY?": "y"}, 1: {"FINE.": "b"}, 2: {"SURE?": "y"}, 3: {"FINE.": "b"}, 4: {"CHECKING.": "y"}, 5: {"DO": "y"}, 6: {"NO.": "b"}, 7: {"SAY": "y"}, 8: {"NO.": "b"},
      9: {"ANGRY?": "y"}, 10: {"NOT": "b", "ANGRY!": "b"}, 11: {"PEACEFUL": "y"}, 12: {"WHAT": "b", "SAY?": "b"}, 13: {"BEAUTIFUL!": "y"}, 14: {"CHANGE": "b", "SUBJECT!": "b"},
      15: {"WRONG?": "y"}, 16: {"NOTHING!": "b"}, 17: {"SPACE.": "y"}, 18: {"LEAVE": "b"}, 19: {"SPACE!": "y"}, 20: {"WANT!": "b"}, 21: {"STAY": "y", "GO?": "y"},
      22: {"WHATEVER": "b"}, 23: {"COMMUNICATE.": "y"}, 24: {"PROBLEM?": "b"}, 25: {"BOTHERING": "y"}, 26: {"CHOCOLATE": "b", "BAR!": "b"}, 27: {"THAT'S": "b", "IT?!": "b"},
      28: {"YES!": "b"}, 29: {"SAID": "y"}, 30: {"BOUGHT": "b", "ANOTHER": "b"}, 31: {"STORE.": "y"}, 32: {"TWO!": "y"}, 33: {"COMMUNICATION": "y", "WORKS!": "y"}}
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





TOP = ["When she says she's NOT angry…", "SHE'S DEFINITELY ANGRY"]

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
    CO.draw_room(cv, t); frame_fix(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    gs = girl_state(t)
    M.draw_person(cv, t, gs, HX, "girl")
    pillow(cv, t, HX)
    steam(cv, t, HX, 1345 - 18 - 200 * gs["rise"] - 470)
    us = guy_state(t); ux = guy_x(t)
    M.draw_person(cv, t, us, ux, "guy")
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    meter(cv, t)
    tag(cv, t, FIX[0] + 0.2, E(11), "IT WAS ALREADY STRAIGHT", 470, col="3a7bd5", fg="ffffff", size=50)
    tag(cv, t, S(21), E(22) + 0.4, "STAY?  GO?  ERROR 404", 470, col="ffd23f", fg="141414", size=50)
    crime_card(cv, t)
    tag(cv, t, E(32), BLACK, "COMMUNICATION: UNLOCKED", 470, col="23a455", fg="ffffff", size=50)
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
