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
# ---- styled character variant: shades / quiff / watch / kicks / collar / black-and-white outfits
_s = open(os.path.join(HERE, "..", "mia", "render.py")).read()
def _rep(a, b):
    global _s
    assert a in _s, a; _s = _s.replace(a, b)
_rep('cv.drawRRect(sh, P(WHITE)); cv.drawRRect(sh, P(INK, stroke=6))',
     'cv.drawRRect(sh, P(C("1d1d24") if st.get("kicks") else WHITE)); cv.drawRRect(sh, P(INK, stroke=6))\n'
     '        if st.get("kicks"): cv.drawLine(foot[0] - 30 + k * 10, foot[1] - 10, foot[0] + 26 + k * 10, foot[1] - 18, P(WHITE, stroke=6))')
_s = _s.replace('P(C("ffcf3f"))', 'P(C("1d1d24" if st.get("bw") else "ffcf3f"))')
_rep('cv.drawPath(shorts, P(C("4f7fb0")))', 'cv.drawPath(shorts, P(C("f2f2f2" if st.get("bw") else "4f7fb0")))')
_rep('cv.drawPath(cuff, P(C("6f9fcc")))', 'cv.drawPath(cuff, P(C("dcdcdc" if st.get("bw") else "6f9fcc")))')
_rep('    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n',
     '    if st.get("collar"):\n'
     '        for k in (-1, 1):\n'
     '            cp = poly([rot(k * 6, -244), rot(k * 62, -246), rot(k * 34, -196)]); cv.drawPath(cp, P(WHITE)); cv.drawPath(cp, P(INK, stroke=5))\n'
     '    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n')
_rep('    hdR = arm(shR, st["handR"], 1)\n',
     '    hdR = arm(shR, st["handR"], 1)\n'
     '    if st.get("watch"):\n'
     '        dx, dy = shL[0] - hdL[0], shL[1] - hdL[1]; dl = max(1, math.hypot(dx, dy)); wx_, wy_ = hdL[0] + dx / dl * 34, hdL[1] + dy / dl * 34\n'
     '        cv.drawCircle(wx_, wy_, 15, P(C("1d1d24"))); cv.drawCircle(wx_, wy_, 15, P(INK, stroke=4)); cv.drawCircle(wx_, wy_, 7, P(WHITE))\n')
_rep('for (x0, c1, x1, y1) in ((-22, -40, -60, -150), (0, 0, 8, -160), (20, 40, 48, -148)):',
     'for (x0, c1, x1, y1) in (() if st.get("quiff") else ((-22, -40, -60, -150), (0, 0, 8, -160), (20, 40, 48, -148))):')
_rep('    if st.get("sweat"):\n',
     '    if st.get("quiff"):\n'
     '        q_ = skia.Path(); q_.moveTo(-70, -66); q_.cubicTo(-60, -170, 60, -190, 110, -110); q_.cubicTo(60, -140, 10, -120, 40, -84); q_.cubicTo(0, -110, -40, -100, -70, -66); q_.close()\n'
     '        cv.drawPath(q_, P(C("1d1d24"))); cv.drawPath(q_, P(INK, stroke=5))\n'
     '    if st.get("shades"):\n'
     '        for ex in (-1, 1):\n'
     '            r_ = skia.RRect.MakeRectXY(skia.Rect(ex * 38 - 30, -24, ex * 38 + 30, 20), 14, 14); cv.drawRRect(r_, P(C("141418"))); cv.drawRRect(r_, P(INK, stroke=5))\n'
     '            cv.drawLine(ex * 38 - 16, -14, ex * 38 - 4, -14, P(C("ffffff", 0.6), stroke=4))\n'
     '        cv.drawLine(-8, -8, 8, -8, P(INK, stroke=6))\n'
     '    if st.get("sweat"):\n')
MF = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_f", loader=None)); MF.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_s, "mia_f", "exec"), MF.__dict__)

WHITE = C("ffffff")
GX0, GSTAND, GPOSE, HX0, HX = 330.0, 450.0, 530.0, 1300.0, 730.0
HENTER = (0.1, 1.5)
TOUCH = (E(13), S(14) + 0.4)
MONT = E(15) + 0.1
BEAT = 0.6
BEATS = [MONT + 0.1 + j * BEAT for j in range(5)]            # collar, shoes, watch, hair, shades
GUP = (E(14) + 0.05, MONT)
TURN1 = (E(16) + 0.05, E(16) + 0.5)
TURN2 = (E(17) + 0.05, E(17) + 0.5)
STEPBACK = (E(19) + 0.05, S(20))
EYESX = (E(22), S(23))
POSE = (E(26) + 0.05, E(26) + 0.6)
FLASH = E(26) + 0.95
HOLD = (E(30), S(31))
CLOCK = (E(31), S(32))
BLACK = TOTAL - 0.5
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (12, 14, 18, 23, 25, 31, 32)

def guy_x(t):
    x = lerp(GX0, GSTAND, ss(GUP[0], GUP[1], t))
    return lerp(x, GPOSE, ss(POSE[0], POSE[1], t))
def guy_rise(t): return ss(GUP[0], GUP[1] - 0.1, t)
def girl_x(t):
    x = lerp(HX0, HX, ss(HENTER[0], HENTER[1], t))
    return lerp(x, HX + 60, ss(STEPBACK[0], STEPBACK[1], t)) - 60 * ss(POSE[0], POSE[1], t)
def guy_flip(t):
    f = 1.0
    if TURN1[0] <= t < TURN2[0]: f = math.cos(math.pi * ss(TURN1[0], TURN1[1], t))
    if TURN2[0] <= t: f = -math.cos(math.pi * ss(TURN2[0], TURN2[1], t))
    return f

def style(t):
    """what's been applied so far"""
    b = BEATS
    return dict(collar=t >= b[0], kicks=t >= b[1], watch=t >= b[2], quiff=t >= b[3], shades=t >= b[4], bw=t >= b[0])

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=guy_rise(t))
    st["blink"] = (t % 3.7) < 0.12
    if t < S(0): st.update(handL=(60, -150), handR=(-60, -150), look=(0.0, 0.3), eyes="happy", tilt=-6)        # relaxing, hands behind head
    if S(1) <= t < E(1): st.update(handR=(120, -80), mouth="smile", eyes="happy")
    if S(3) <= t < E(3): st.update(handL=(-120, -60), handR=(130, -150), mouth="smile", brows=(18, 18))
    if S(4) <= t < E(4): st.update(eyes="wide", brows=(18, 18), mouth="flat")
    if S(5) <= t < E(5): st.update(handL=(-130, -60), handR=(130, -60), brows=(16, -6), mouth="o")
    if S(6) <= t < S(7): st.update(eyes="wide", brows=(22, 22), mouth="flat", tilt=-6)
    # progressively more exhausted
    for i, lv in ((8, 0), (10, 1), (12, 2)):
        if S(i) <= t < (S(i + 1) if i < 12 else E(12)):
            st.update(mouth=["smile", "flat", "o"][lv], brows=[(14, 14), (6, 6), (20, 20)][lv], eyes="n", tilt=[0, -4, 0][lv])
    if S(12) <= t < E(12): st.update(handL=(-130, -60), handR=(130, -60), lean=6)
    if TOUCH[0] <= t < E(14): st.update(handR=(-40, -230), eyes="wide", brows=(20, 20), mouth="flat")        # touches hair
    if S(14) <= t < E(14): st.update(handL=(-130, -100), mouth="o")
    if GUP[0] <= t < GUP[1]: st.update(walk=t * 9)
    if MONT <= t < S(16):
        st.update(look=(0.0, 0.0), mouth="flat", brows=(12, 12), eyes="n")
        j = int((t - BEATS[0]) // BEAT) if t >= BEATS[0] else -1
        if j == 2: st.update(handL=(-60, -40))                       # watch being put on
        if j == 3: st.update(eyes="closed")
    if S(16) <= t < S(18): st.update(look=(1.0, 0.0), mouth="flat", brows=(12, 12))
    if S(18) <= t < E(18): st.update(look=(0.0, 0.0), eyes="n", brows=(0, 0), mouth="flat", tilt=0)        # deadpan to camera
    if S(19) <= t < E(19): st.update(look=(1.0, 0.0), brows=(6, 6), mouth="flat")
    if S(20) <= t < E(20): st.update(look=(1.0, 0.0), brows=(16, 16), mouth="smile")
    if S(21) <= t < E(21): st.update(handL=(-130, -150), handR=(130, -150), eyes="happy", mouth="smile", brows=(20, 20))
    if S(22) <= t < E(22): st.update(eyes="wide", brows=(18, 18), mouth="flat")
    if EYESX[0] <= t < S(23): st.update(eyes="closed", brows=(16, 16), mouth="flat", look=(0.0, -0.2))
    if S(23) <= t < E(23): st.update(handL=(-140, -100), handR=(140, -100), brows=(-8, -8), mouth="o")
    if S(24) <= t < E(24): st.update(eyes="n", brows=(14, 14), mouth="flat")
    if S(25) <= t < E(25) + 0.2: st.update(eyes="wide", brows=(26, 26), mouth="o", lean=-6)
    if S(26) <= t < POSE[0]: st.update(eyes="wide", brows=(18, 18), mouth="flat", sweat=True)
    if POSE[0] <= t < S(28):
        st.update(handR=(lerp(30, 140, ss(POSE[0], POSE[1], t)), lerp(175, 130, ss(POSE[0], POSE[1], t))), look=(0.0, 0.0), mouth="smile", brows=(18, 18), sweat=True, tilt=4)
    if S(28) <= t: st.update(handR=REST_R, look=(1.0, 0.0), mouth="flat", brows=(14, 14))
    if S(30) <= t < E(30): st.update(handR=(130, -80), mouth="smile", brows=(16, 16))
    if HOLD[0] <= t < S(31): st.update(mouth="smile", brows=(14, 14))
    if S(31) <= t < E(31): st.update(eyes="wide", brows=(24, 24), mouth="o", lean=-8)
    if CLOCK[0] <= t < S(32): st.update(look=(0.2, -1.0), brows=(18, 18), mouth="flat", tilt=6)
    if S(32) <= t: st.update(look=(0.0, 0.0), eyes="wide", brows=(26, 26), mouth="o", handL=(-130, -160), handR=(130, -160), sweat=True)
    st.update(style(t)); st["shades"] = st["shades"] and not (S(32) <= t and False)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(-120, -60), handR=(120, -60), look=(-1.0, 0.0), brows=(16, 16), mouth="smile", tilt=6, rise=1.0, eyes="happy")
    st["blink"] = (t % 4.1) < 0.12
    if t < HENTER[1]: st.update(walk=t * 9)
    if t < S(7): st.update(handL=(-120, -140), handR=(120, -140))                                    # holds up two hangers
    if S(4) <= t < E(6): st.update(eyes="n", mouth="smirk", brows=(-6, 12), handL=(-120, -60), handR=(120, -60))
    if S(6) <= t < E(6): st.update(eyes="closed", mouth="flat")
    if S(7) <= t < S(16): st.update(phone=True, handR=(-120, -150), handL=(-30, 175), eyes="happy", mouth="smile")   # shows pics
    if S(8) <= t < S(9) or S(10) <= t < S(11) or S(12) <= t < S(13): st.update(eyes="n", mouth="smile")
    if S(15) <= t < E(15): st.update(phone=False, handL=(-120, -150), handR=(120, -150), eyes="happy")
    if MONT <= t < S(16):
        st.update(phone=False, eyes="n", mouth="smile", look=(-1.0, 0.0), handL=(-180 + 40 * math.sin(t * 20), -60), handR=(-120, -120 + 30 * math.sin(t * 17)))
    if S(16) <= t < S(18): st.update(handR=(-160, -100), handL=(-30, 175), eyes="n", mouth="smile")
    if S(18) <= t < E(18): st.update(eyes="n", mouth="flat", brows=(-6, 12))
    if S(19) <= t < S(20): st.update(handL=(150, 30), handR=(-150, 30), eyes="n", mouth="smirk")
    if S(20) <= t < E(20): st.update(handL=(-120, -160), handR=(120, -160), eyes="happy", mouth="smile")
    if S(22) <= t < E(22): st.update(handR=(-120, -170), eyes="n", mouth="smirk")
    if S(24) <= t < E(24): st.update(eyes="happy", mouth="smile", handL=(-120, -60), handR=(120, -60))
    if S(26) <= t < POSE[0]: st.update(handR=(-150, -60), eyes="n")
    if POSE[0] <= t < S(28): st.update(phone=True, handR=(-20, -220), handL=(-30, 175), look=(0.0, -0.3), eyes="happy", mouth="smile", tilt=-10)  # selfie
    if S(27) <= t < S(28): st.update(look=(0.0, 0.3))
    if S(28) <= t: st.update(handL=REST_L, handR=REST_R, look=(-1.0, 0.0), eyes="n", mouth="smile", tilt=0)
    if S(29) <= t < E(29): st.update(brows=(14, -4), mouth="flat")
    if HOLD[0] <= t < S(31): st.update(eyes="n", mouth="flat", brows=(-4, -4), tilt=0)            # the stare
    if S(31) <= t < E(31): st.update(eyes="wide", mouth="o", brows=(-24, -24), handL=(-130, -160), handR=(130, -160), lean=-8)
    if E(31) <= t: st.update(handL=(150, 30), handR=(-150, 30), brows=(-16, -16), mouth="flat", eyes="n")
    stl = style(t); stl["collar"] = False; stl["quiff"] = False
    st.update(stl)
    st["amp"] = amp("H", t)
    return st

def hands_world(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    sh = 84 if girl else 94
    return (x - sh + st["handL"][0], hip - 224 + st["handL"][1]), (x + sh + st["handR"][0], hip - 224 + st["handR"][1])

def hanger(cv, x, y, kind):
    cv.drawLine(x, y - 20, x, y, P(INK, stroke=5))
    hp = skia.Path(); hp.moveTo(x - 60, y + 30); hp.lineTo(x, y); hp.lineTo(x + 60, y + 30); cv.drawPath(hp, P(INK, stroke=6))
    if kind == "tee":
        g = poly([(x - 56, y + 30), (x + 56, y + 30), (x + 80, y + 60), (x + 56, y + 70), (x + 52, y + 150), (x - 52, y + 150), (x - 56, y + 70), (x - 80, y + 60)])
        cv.drawPath(g, P(C("1d1d24"))); cv.drawPath(g, P(INK, stroke=5)); cv.drawRect(skia.Rect(x - 52, y + 120, x + 52, y + 150), P(C("f2f2f2")))
    else:
        g = poly([(x - 44, y + 30), (x + 44, y + 30), (x + 70, y + 160), (x - 70, y + 160)])
        cv.drawPath(g, P(C("1d1d24"))); cv.drawPath(g, P(INK, stroke=5))
        for (dx, dy) in ((-20, 70), (20, 110), (-30, 130), (25, 60)): cv.drawCircle(x + dx, y + dy, 6, P(C("ffffff")))

def draw_clock(cv, t):
    x, y, r = 555, 440, 62
    cv.drawCircle(x, y, r, P(C("ffffff"))); cv.drawCircle(x, y, r, P(INK, stroke=7))
    for j in range(12):
        a = j * math.pi / 6; cv.drawLine(x + 48 * math.sin(a), y - 48 * math.cos(a), x + 54 * math.sin(a), y - 54 * math.cos(a), P(INK, stroke=4))
    m = (t * 6) % 360; h = 7.5 * 30 + t * 0.5
    for ang, ln, w in ((h, 30, 7), (m, 46, 5)):
        a = math.radians(ang); cv.drawLine(x, y, x + ln * math.sin(a), y - ln * math.cos(a), P(INK, stroke=w))
    cv.drawCircle(x, y, 6, P(C("e8262a")))

# ---------------------------------------------------------------- HUD: energy battery + checklist icons
def icon(cv, kind, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    if kind == "kicks":
        p = poly([(-30, -10), (0, -12), (30, 4), (34, 14), (-34, 14), (-34, -8)]); cv.drawPath(p, P(C("1d1d24"))); cv.drawPath(p, P(INK, stroke=4))
        cv.drawLine(-20, 2, 18, -2, P(WHITE, stroke=4))
    elif kind == "watch":
        cv.drawRect(skia.Rect(-8, -26, 8, 26), P(C("1d1d24"))); cv.drawCircle(0, 0, 16, P(C("ffffff"))); cv.drawCircle(0, 0, 16, P(INK, stroke=4)); cv.drawLine(0, 0, 0, -9, P(INK, stroke=3))
    elif kind == "shades":
        for ex in (-1, 1): cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(ex * 16 - 13, -9, ex * 16 + 13, 9), 6, 6), P(C("141418")))
        cv.drawLine(-4, -4, 4, -4, P(INK, stroke=3))
    elif kind == "hair":
        q_ = skia.Path(); q_.moveTo(-26, 12); q_.cubicTo(-22, -30, 22, -36, 34, -6); q_.cubicTo(14, -16, 4, -10, 10, 6); q_.close(); cv.drawPath(q_, P(C("1d1d24"))); cv.drawPath(q_, P(INK, stroke=3))
    elif kind == "outfit":
        g = poly([(-20, -18), (20, -18), (30, -6), (20, 0), (18, 22), (-18, 22), (-20, 0), (-30, -6)]); cv.drawPath(g, P(C("1d1d24"))); cv.drawPath(g, P(INK, stroke=3))
        cv.drawRect(skia.Rect(-18, 12, 18, 22), P(C("f2f2f2")))
    cv.restore()

def tick(cv, x, y, a=1.0):
    pth = skia.Path(); pth.moveTo(x - 12, y); pth.lineTo(x - 3, y + 9); pth.lineTo(x + 13, y - 11)
    cv.drawPath(pth, P(C("ffffff", a), stroke=11)); cv.drawPath(pth, P(C("23a455", a), stroke=6))

def energy(t):
    pts = [(0, 1.0), (S(7), 1.0), (S(8), 0.85), (S(9), 0.85), (S(10), 0.7), (S(11), 0.7), (S(12), 0.55), (S(13), 0.55), (S(14), 0.4), (MONT, 0.4), (S(16), 0.2),
           (S(18), 0.12), (S(22), 0.12), (S(23), 0.06), (S(25), 0.03), (TOTAL, 0.0)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t < b: return lerp(va, vb, ss(a, min(b, a + 0.4), t))
    return 0.0

ITEMS = [("outfit", S(0) + 0.6, 0), ("kicks", S(7) + 0.3, 1), ("watch", S(9) + 0.3, 2), ("shades", S(11) + 0.3, 4), ("hair", S(13) + 0.6, 3)]
def hud(cv, t):
    if not (S(0) + 0.5 <= t < BLACK): return
    al = min(1, (t - S(0) - 0.5) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "DANIEL'S ENERGY", 300, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lv = energy(t); bx0, bx1, by0, by1 = 190, 400, y0 + 44, y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 8, 8), P(C("ffffff", al))); cv.drawRect(skia.Rect(bx1 + 2, by0 + 10, bx1 + 12, by1 - 10), P(C("141414", al)))
    col = "23a455" if lv > 0.5 else ("f39c12" if lv > 0.2 else "e8262a")
    if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 5, 5), P(C(col, al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 8, 8), P(C("141414", al), stroke=4))
    pc = f"{int(round(lv * 100))}%"
    if lv < 0.04 and (t * 4) % 1 < 0.5: pc = "LOW!"
    text(cv, pc, (bx0 + bx1) / 2, by1 - 9, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(440, y0 + 14, 440, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "MATCHING CHECKLIST", 685, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    for j, (kind, t0, bi) in enumerate(ITEMS):
        if t < t0: continue
        x = 500 + j * 92; s_ = ease_out_back(min(1, (t - t0) * 4))
        icon(cv, kind, x, y0 + 64, 0.95 * s_)
        done = (t >= BEATS[bi]) if bi > 0 else (t >= BEATS[0])
        if done: tick(cv, x + 26, y0 + 50, min(1, (t - (BEATS[bi] if bi > 0 else BEATS[0])) * 6))

def calendar(cv, t):
    if not (S(31) + 0.3 <= t < BLACK): return
    q = ease_out_back(min(1, (t - S(31) - 0.3) * 4))
    cv.save(); cv.translate(540, 1140); cv.rotate(-4); cv.scale(0.8 * q, 0.8 * q)
    r = skia.RRect.MakeRectXY(skia.Rect(-200, -130, 200, 140), 20, 20)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    hd = skia.RRect.MakeRectXY(skia.Rect(-200, -130, 200, -60), 20, 20); cv.drawRRect(hd, P(C("e8262a"))); cv.drawRect(skia.Rect(-200, -90, 200, -60), P(C("e8262a")))
    text(cv, "TODAY", 0, -80, 44, C("ffffff"), tf=TF_BLACK)
    text(cv, "DATE NIGHT", 0, 20, 52, C("141414"), tf=TF_BLACK)
    cv.drawOval(skia.Rect(-170, -30, 170, 50), P(C("e8262a"), stroke=6))
    text(cv, "(a.k.a. \"tomorrow\")", 0, 110, 30, C("666666"), tf=TF_B)
    cv.restore()

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 850)
WIDE = (1.0, 560, 1130)
TWO = (1.3, 590, 1020)

def camera(t):
    if t < S(0) + 0.4: return WIDE
    if TOUCH[0] <= t < S(14): return G_CU(t, 2.1)
    if GUP[0] <= t < MONT: return (1.15, 580, 1060)
    if MONT <= t < S(16):
        j = int((t - BEATS[0]) // BEAT) if t >= BEATS[0] else 0
        j = max(0, min(4, j))
        gx = guy_x(t)
        return [(2.1, gx + 20, 900), (2.3, gx, 1500), (2.5, gx - 150, 900), (2.4, gx + 10, 700), (2.4, gx + 10, 760)][j]
    if S(16) <= t < S(18): return (1.3, 600, 1040)
    if S(18) <= t < E(18): return G_CU(t, 2.2)
    if STEPBACK[0] <= t < S(21): return (1.15, 600, 1060)
    if EYESX[0] <= t < S(23): return G_CU(t, 2.2)
    if POSE[0] <= t < S(28): return (1.6, 640, 980)
    if HOLD[0] <= t < S(31): return H_CU(t, lerp(1.9, 2.3, ss(HOLD[0], S(31), t)))
    if CLOCK[0] <= t < S(32): return (1.3, 520, 800)
    if S(32) <= t: k = ss(S(32), TOTAL, t); return G_CU(t, lerp(1.9, 2.3, k))
    shots = [(0, H_CU), (1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (5, G_CU), (6, lambda t: H_CU(t, 2.1)), (7, TWO_f := (lambda t: TWO)), (12, G_CU), (13, H_CU),
             (14, G_CU), (15, H_CU), (18, G_CU), (19, H_CU), (21, G_CU), (22, H_CU), (23, G_CU), (24, H_CU), (25, lambda t: G_CU(t, 2.2)), (26, H_CU),
             (28, G_CU), (29, H_CU), (30, G_CU), (31, lambda t: H_CU(t, 2.1))]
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
    for a, amt in ((S(12), 8), (S(25), 14), (S(31), 16), (S(32), 10)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"MATCHING": "y", "OUTFITS": "y", "TOMORROW!": "y"}, 1: {"CUTE.": "y", "COLOUR?": "y"}, 2: {"BLACK": "y", "WHITE!": "y"}, 3: {"EASY!": "y"}, 4: {"PERFECTLY.": "b"},
      5: {"WRONG": "y"}, 6: {"EVERYTHING.": "b"}, 7: {"SNEAKERS.": "y"}, 8: {"OKAY.": "y"}, 9: {"WATCHES.": "y"}, 10: {"SURE.": "y"}, 11: {"SUNGLASSES.": "y"},
      12: {"RESTAURANT,": "y", "FASHION": "b", "SHOW!": "b"}, 13: {"HAIRSTYLES": "y"}, 14: {"HAIR?!": "b"}, 15: {"TRUST": "y"}, 16: {"TURN": "y", "AROUND.": "y"},
      17: {"OTHER": "b", "WAY.": "b"}, 18: {"ASSEMBLING": "b", "FURNITURE?!": "b"}, 19: {"COMPLAINING.": "b", "DONE.": "y"}, 20: {"PERFECT!": "y"}, 21: {"FINALLY!": "y"},
      22: {"ONE": "b", "MORE": "b"}, 23: {"NOW?!": "b"}, 24: {"POSES": "y"}, 25: {"POSES?!": "b"}, 26: {"WAIST.": "y"}, 27: {"CUTE!": "y"}, 28: {"CHANGE": "y"},
      29: {"WHY?": "y"}, 30: {"TOMORROW!": "y", "BUY": "y"}, 31: {"TODAY": "b", "TOMORROW!": "b"}, 32: {"TOMORROW": "b", "YESTERDAY?!": "b"}}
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


TOP = ["When your girlfriend wants matching outfits…", "WE HAVE TO MATCH?!"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

MONT_LABELS = ["COLLAR", "SNEAKERS", "WATCH", "HAIR", "SUNGLASSES"]

def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    CO.draw_room(cv, t); draw_clock(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    us = guy_state(t); ux = guy_x(t); f = guy_flip(t)
    cv.save(); cv.translate(ux, 0); cv.scale(f if abs(f) > 0.05 else 0.05, 1); cv.translate(-ux, 0)
    MF.draw_person(cv, t, us, ux, "guy"); cv.restore()
    gs = girl_state(t); gx = girl_x(t)
    if gx < 1250: MF.draw_person(cv, t, gs, gx, "girl")
    if t < S(7) and gx < 1250:
        lh, rh = hands_world(gx, gs, True); hanger(cv, lh[0], lh[1] - 10, "tee"); hanger(cv, rh[0], rh[1] - 10, "dress")
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    # montage flashes + labels
    for j, b in enumerate(BEATS):
        if b - 0.06 <= t < b + 0.1:
            cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.85 * (1 - abs(t - b) / 0.1))))
        if b <= t < b + BEAT and t < S(16):
            bubble(cv, t, b, b + BEAT, MONT_LABELS[j] + " ✓" if False else MONT_LABELS[j], 540, 560, col="ffd23f", fg="141414", size=70, rot=-5 + 10 * (j % 2))
    if FLASH <= t < FLASH + 0.25: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 1 - (t - FLASH) / 0.25)))
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, S(18), E(18) + 0.3, "IKEA MODE: ON", 470, col="3a7bd5", fg="ffffff", size=52) if False else None
    tag(cv, t, FLASH + 0.1, S(28), "SO CUTE!", 470, col="ff7aa8", fg="141414", size=58)
    tag(cv, t, S(31) + 0.2, BLACK, "TOMORROW IS TODAY", 470, col="e8262a", fg="ffffff", size=54)
    calendar(cv, t)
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
