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
def heart_(cv, x, y, s, col="ff3b5c", ink=True):
    p = skia.Path(); p.moveTo(x, y + 18 * s); p.cubicTo(x - 40 * s, y - 8 * s, x - 24 * s, y - 40 * s, x, y - 20 * s); p.cubicTo(x + 24 * s, y - 40 * s, x + 40 * s, y - 8 * s, x, y + 18 * s)
    cv.drawPath(p, P(C(col)))
    if ink: cv.drawPath(p, P(INK, stroke=max(2, 4 * s)))

def sparkles(cv, t, x, y, t0, dur=0.9, col="ffe24a", s0=1.0):
    if not (t0 <= t < t0 + dur): return
    q = (t - t0) / dur
    for j in range(8):
        an = j * 0.785 + q * 2; r = (60 + 120 * q) * s0
        px, py = x + r * math.cos(an), y + r * math.sin(an); s = (20 * (1 - q) + 5) * s0
        pts = [(px + s * math.cos(k * math.pi / 4) * (1 if k % 2 == 0 else 0.35), py + s * math.sin(k * math.pi / 4) * (1 if k % 2 == 0 else 0.35)) for k in range(8)]
        cv.drawPath(poly(pts), P(C(col, 1 - q)))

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


WHITE = C("ffffff")
GX, HX = 340.0, 720.0
CX0, CX1 = 150, 910
INS_A = (S(4) - 0.1, E(4) + 0.55)
STAND = (E(16) + 0.05, S(17) - 0.05)
CRY = (S(17), E(17) + 0.3)
ZOOM = E(20)
SITBACK = (E(20) + 0.9, S(21) - 0.05)
INS_B = (S(25) - 0.1, E(25) + 0.35)
SNATCH = (E(25) + 0.35, S(26) + 0.1)
UPT = S(26) + 0.1
BLACK = TOTAL - 0.45
FOLD_L, FOLD_R = (60, 60), (-60, 60)
ANGRY = (12, 13, 17)
ACTOR = "MARCO BLAZE"

def guy_rise(t): return ss(*STAND, t) * (1 - ss(*SITBACK, t)) + ss(SNATCH[1] - 0.1, UPT + 0.2, t)
def hands_world(x, st, girl):
    hip = M.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])
def head_world(x, st):
    hip = M.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0); ln = math.radians(st.get("lean", 0))
    return (x + 366 * math.sin(ln), hip - 366 * math.cos(ln))

def guy_state(t):
    st = dict(handL=(60, 60), handR=(-60, 60), look=(1.0, 0.0), brows=(-8, 6), mouth="flat", grass="mouth", tilt=0, rise=guy_rise(t), eyes="n", lean=0)
    st["blink"] = (t % 3.7) < 0.12
    if t < S(1): st.update(look=(1.0, 0.1), brows=(-12, 10))                                                         # side-eye
    if S(1) <= t < E(1): st.update(eyes="n", brows=(-14, 14), mouth="o", tilt=4)
    if S(3) <= t < E(3): st.update(handR=(150, -80), brows=(-20, 18), mouth="o", eyes="n")
    if S(4) <= t < S(5):
        st.update(look=(0.6, 0.4), brows=(-16, -6), mouth="flat", eyes="n")
        if INS_A[1] <= t: st.update(look=(1.0, -0.1), brows=(-24, -24))                                             # back at her
    if S(5) <= t < E(5): st.update(mouth="grin", eyes="wide", brows=(16, 16), look=(0.0, 0.0), handR=(30, -150))       # forced grin
    if E(5) <= t < S(7): st.update(look=(1.0, 0.0), brows=(-18, -10), mouth="flat")
    if S(7) <= t < E(7): st.update(mouth="grin", eyes="n", brows=(-10, 18), handR=(10, -170), look=(1.0, 0.0), lean=4)
    if S(8) <= t < S(9): st.update(look=(1.0, 0.0), brows=(-20, -20), mouth="flat", eyes="n")
    if S(9) <= t < E(9): st.update(handL=(-30, -10), handR=(30, -10), lean=-6, brows=(10, 10), mouth="smirk", eyes="n", look=(0.4, -0.2), tilt=-8)   # hands on hips, chest out
    if S(10) <= t < S(11): st.update(look=(1.0, 0.0), brows=(6, 6), mouth="smile")
    if S(11) <= t < E(11): st.update(handL=(-160, -140), handR=(160, -140), eyes="happy", mouth="grin", brows=(18, 18), look=(0.0, 0.0))
    if S(12) <= t < S(13): st.update(look=(1.0, 0.0), eyes="wide", brows=(-10, 20), mouth="flat")
    if S(13) <= t < E(13) + 0.3: st.update(handL=FOLD_L, handR=FOLD_R, look=(1.0, 0.0), brows=(-24, -24), mouth="flat", eyes="n")
    if E(13) + 0.3 <= t < STAND[0]: st.update(handL=FOLD_L, handR=FOLD_R, look=(1.0, 0.0), brows=(-22, -22), mouth="flat", eyes="n", sweat=True)
    if S(15) <= t < E(15): st.update(handL=(60, 60), handR=(140, -120), brows=(14, 4), mouth="smirk", eyes="n", sweat=False)
    if S(16) <= t < STAND[0]: st.update(handL=(60, 60), handR=(-60, 60), sweat=False, eyes="wide", brows=(14, 14), mouth="o")
    if STAND[0] <= t < CRY[0]: st.update(handL=(60, 60), handR=(-60, 60), look=(0.3, 0.0), brows=(16, 16), mouth="smirk", eyes="n", lean=0)
    if CRY[0] <= t < CRY[1]:                                                                                          # the performance
        w = math.sin(t * 9)
        st.update(handL=(80, -180), handR=(170, -110 + 20 * w), lean=-12 + 4 * w, look=(0.3, -0.3), eyes="closed", mouth="o", brows=(28, 28), tilt=-10 + 6 * w, cry=True, bob=8 * abs(w))
    if CRY[1] <= t < S(20): st.update(handL=(60, 60), handR=(150, -120), look=(1.0, 0.0), eyes="happy", mouth="grin", brows=(20, 20), lean=4)
    if S(20) <= t < SITBACK[0]: st.update(handL=(60, 60), handR=(150, -120), look=(1.0, 0.0), eyes="happy", mouth="grin", brows=(20, 20), lean=4)
    if ZOOM <= t < SITBACK[0]: st.update(eyes="wide", mouth="flat", brows=(26, 26), handR=(150, -120))       # frozen
    if SITBACK[0] <= t < S(21): st.update(look=(0.2, 0.6), eyes="n", brows=(14, 14), mouth="flat", handL=(60, 60), handR=(-60, 60))
    if S(21) <= t < S(22): st.update(look=(1.0, 0.1), eyes="n", brows=(14, 14), mouth="flat")
    if S(22) <= t < E(22): st.update(look=(1.0, -0.1), eyes="wide", brows=(20, 20), mouth="o", tilt=6)
    if E(22) <= t < S(24): st.update(look=(1.0, 0.0), eyes="happy", brows=(14, 14), mouth="smile")
    if S(24) <= t < S(25): st.update(handL=(-30, -10), handR=(30, -10), lean=-6, eyes="happy", mouth="grin", brows=(18, 18), look=(0.3, -0.2), tilt=-6)   # proud
    if S(25) <= t < SNATCH[0]: st.update(look=(1.0, 0.0), eyes="wide", brows=(-24, 24), mouth="flat")
    if SNATCH[0] <= t < UPT:
        k = math.sin(math.pi * ss(SNATCH[0], SNATCH[1] - 0.05, t))
        st.update(lean=22 * k, handR=(lerp(-60, 330, k), lerp(60, -60, k)), look=(1.0, 0.0), eyes="n", brows=(-24, -24), mouth="flat", grab=t >= SNATCH[0] + 0.2)
    if UPT <= t: st.update(handR=(40, -230), handL=(-30, -10), lean=-6, eyes="closed", mouth="smirk", brows=(18, 18), look=(0.0, 0.0), tilt=-6, grab=True)   # victorious
    if E(26) <= t: st.update(eyes="happy", mouth="grin")
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    w = math.sin(t * 7)
    st = dict(handL=(60, 60), handR=(-80, -20), look=(-0.3, 0.6), brows=(14, 14), mouth="grin", tilt=6 + 4 * w, rise=0.0, eyes="happy", lean=0, phone=True)   # giggling at her phone
    st["blink"] = (t % 4.1) < 0.12
    if S(1) <= t < S(3): st.update(look=(-1.0, -0.1), eyes="happy", mouth="smile")
    if S(2) <= t < E(2): st.update(handL=(-120, -120), mouth="grin")
    if S(3) <= t < S(4): st.update(look=(-0.3, 0.6))
    if S(4) <= t < S(5): st.update(handR=(-170, -90), look=(-1.0, 0.0), eyes="happy", mouth="grin")                 # shows him the phone
    if S(5) <= t < S(6): st.update(look=(-1.0, 0.0), eyes="n", mouth="smile", brows=(-4, 14), tilt=0)
    if S(6) <= t < E(6): st.update(look=(-1.0, 0.0), eyes="happy", mouth="smile", handL=(-110, -60), tilt=-4)
    if S(7) <= t < S(8): st.update(look=(-1.0, 0.0), eyes="n", mouth="flat", brows=(-4, 16), tilt=0)
    if S(8) <= t < E(8): st.update(look=(-1.0, 0.0), handL=(-140, -100), eyes="n", mouth="o", brows=(16, 16), tilt=0)
    if S(9) <= t < S(10): st.update(look=(-1.0, 0.0), eyes="n", mouth="flat", brows=(-6, 16), tilt=0)
    if S(10) <= t < E(10): st.update(look=(-1.0, 0.0), eyes="n", mouth="o", brows=(-4, 18), tilt=6)
    if E(10) <= t < S(12): st.update(look=(-1.0, 0.0), eyes="wide", mouth="flat", brows=(10, 10), tilt=0)
    if S(12) <= t < S(13) + 0.3: st.update(look=(-1.0, 0.0), eyes="closed", mouth="grin", brows=(18, 18), lean=-14, bob=10 * abs(math.sin(t * 16)), handL=(-20, 10), tilt=-8)   # cracking up
    if S(13) + 0.3 <= t < S(14): st.update(look=(-1.0, 0.0), eyes="happy", mouth="smile", brows=(14, 14))
    if S(14) <= t < S(15): st.update(look=(-0.3, 0.6), eyes="happy", mouth="grin")
    if S(15) <= t < S(17): st.update(look=(-1.0, -0.2 * guy_rise(t)), eyes="n", mouth="smirk", brows=(-4, 16), tilt=0)
    if S(16) <= t < E(16): st.update(handL=(-120, -60))
    if S(17) <= t < S(20): st.update(look=(-1.0, -0.2), eyes="wide", mouth="flat", brows=(-10, 22), tilt=0, lean=6)
    if S(18) <= t < E(18): st.update(handL=(-140, -60), mouth="o")
    if S(20) <= t < S(21): st.update(look=(-1.0, -0.2), eyes="n", mouth="flat", brows=(-2, -2), tilt=-6, lean=0)     # deadpan
    if S(21) <= t < S(25): st.update(phone=False, handR=(-60, 60), look=(-1.0, 0.0), eyes="happy", mouth="smile", brows=(14, 14), tilt=-6, lean=0)
    if S(21) <= t < E(21): st.update(handL=(-130, -40))
    if S(23) <= t < E(23): st.update(handL=(-110, -80), eyes="n", mouth="smile")
    if S(25) <= t < SNATCH[0] + 0.25: st.update(phone=True, handR=(-150, -100), look=(-0.3, 0.6), eyes="happy", mouth="grin", tilt=6 + 4 * w)
    if SNATCH[0] + 0.25 <= t: st.update(phone=False, handR=(-60, 60), look=(-1.0, -0.2), eyes="wide", mouth="o", brows=(-10, 22), tilt=0)
    if UPT <= t: st.update(handL=(-120, -200 + 20 * math.sin(t * 10)), handR=(-60, 60), look=(-1.0, -0.6), eyes="n", mouth="o", brows=(-20, -20))   # reaching for it
    if E(26) <= t: st.update(mouth="flat", brows=(-24, -24))
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- set: balcony at dusk
def draw_set(cv, t):
    cv.drawRect(skia.Rect(-200, -400, W + 200, 1430), P(0, shader=lin(0, 0, 0, 1300, [C("3b2f6b"), C("b5527a"), C("f59a5b")], [0, 0.55, 1])))
    for (x, y) in ((120, 520), (300, 470), (620, 540), (860, 480), (960, 600), (480, 620)): cv.drawCircle(x, y, 3, P(C("ffffff", 0.8)))
    cv.drawCircle(880, 760, 60, P(C("ffe9a8", 0.9))); cv.drawCircle(880, 760, 120, P(C("ffe9a8", 0.2), blur=30))
    rng_ = np.random.default_rng(3)
    for (x0, x1, top, col) in ((-60, 120, 860, "4a3a6e"), (110, 260, 760, "3f3262"), (250, 380, 900, "4a3a6e"), (370, 540, 700, "352a56"), (530, 640, 840, "4a3a6e"),
                               (630, 800, 780, "3f3262"), (790, 930, 880, "352a56"), (920, 1140, 740, "4a3a6e")):
        cv.drawRect(skia.Rect(x0, top, x1, 1200), P(C(col)))
        for yy in range(top + 24, 1180, 40):
            for xx in range(x0 + 14, x1 - 14, 30):
                if rng_.random() < 0.45: cv.drawRect(skia.Rect(xx, yy, xx + 14, yy + 18), P(C("ffd77a", 0.85)))
    # string lights
    for row, (y0, sag) in enumerate(((420, 90), (440, 70))):
        pts = [(x, y0 + sag * math.sin(math.pi * (x + 200) / (W + 400)) + 20 * row) for x in range(-200, W + 220, 20)]
        pth = skia.Path(); pth.moveTo(*pts[0]); [pth.lineTo(*p) for p in pts[1:]]; cv.drawPath(pth, P(INK, stroke=3))
        for j, (x, y) in enumerate(pts[::4]):
            on = 0.75 + 0.25 * math.sin(t * 3 + j * 1.7 + row)
            cv.drawCircle(x, y + 14, 22, P(C("ffd77a", 0.35 * on), blur=10)); cv.drawCircle(x, y + 14, 9, P(C("ffe9a8", on))); cv.drawCircle(x, y + 14, 9, P(INK, stroke=3))
    # railing
    cv.drawRect(skia.Rect(-200, 1080, W + 200, 1430), P(C("bfe3f0", 0.18)))
    for x in range(-180, W + 200, 70): cv.drawLine(x, 1080, x, 1430, P(C("2a2340"), stroke=8))
    cv.drawRect(skia.Rect(-200, 1062, W + 200, 1084), P(C("2a2340"))); cv.drawRect(skia.Rect(-200, 1062, W + 200, 1084), P(INK, stroke=4))
    # deck
    cv.drawRect(skia.Rect(-200, 1430, W + 200, H + 300), P(C("a0714a")))
    for i in range(9): cv.drawLine(-200, 1450 + i * 60, W + 200, 1450 + i * 60, P(C("8a5f3c"), stroke=5))
    cv.drawLine(-200, 1430, W + 200, 1430, P(INK, stroke=5))
    # plants
    for (x, s) in ((60, 1.0), (1030, 1.1)):
        cv.drawPath(poly([(x - 60 * s, 1330), (x + 60 * s, 1330), (x + 46 * s, 1440), (x - 46 * s, 1440)]), P(C("c86b4a"))); cv.drawPath(poly([(x - 60 * s, 1330), (x + 60 * s, 1330), (x + 46 * s, 1440), (x - 46 * s, 1440)]), P(INK, stroke=5))
        for a in (-55, -25, 0, 25, 55):
            cv.save(); cv.translate(x, 1330); cv.rotate(a)
            cv.drawOval(skia.Rect(-20 * s, -190 * s, 20 * s, 0), P(C("3a8f5a"))); cv.drawOval(skia.Rect(-20 * s, -190 * s, 20 * s, 0), P(INK, stroke=4))
            cv.restore()

def seat_back(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.3), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 920, CX1, 1340), 60, 60)
    cv.drawRRect(r, P(C("c99a5b"))); cv.drawRRect(r, P(INK, stroke=7))
    for x in range(CX0 + 40, CX1 - 20, 46): cv.drawLine(x, 950, x, 1320, P(C("b0844a"), stroke=5))
    for y in range(980, 1320, 50): cv.drawLine(CX0 + 20, y, CX1 - 20, y, P(C("b0844a"), stroke=3))
    for x in (CX0 + 140, CX1 - 140):
        cv.save(); cv.translate(x, 1200); cv.rotate(-8 if x < 540 else 8)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 28, 28), P(C("f2ead8"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 28, 28), P(INK, stroke=6))
        cv.restore()
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1550), 24, 24), P(C("b0844a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1550), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1140, x + 90, 1550), 40, 40), P(C("c99a5b"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1140, x + 90, 1550), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1550, x + 10, 1610), P(C("3a2a20")))

def seat_front(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C("f2ead8"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C("d8ccb4"), stroke=5))

def tears(cv, t, x, st):
    hx, hy = head_world(x, st)
    for side in (-1, 1):
        for k in range(12):
            ph = (t * 1.6 + k / 12) % 1
            px = hx + side * (40 + 260 * ph); py = hy - 10 - 140 * ph + 420 * ph * ph
            r = 12 * (1 - 0.4 * ph)
            cv.drawOval(skia.Rect(px - r * 0.8, py - r, px + r * 0.8, py + r), P(C("5ab8ff", 0.95))); cv.drawOval(skia.Rect(px - r * 0.8, py - r, px + r * 0.8, py + r), P(INK, stroke=3))

def small_phone(cv, x, y, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-24, -76, 24, 10), 9, 9), P(C("2b2b38"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-18, -70, 18, 2), 5, 5), P(C("8fd3ff")))
    cv.restore()

def props(cv, t, us, gs):
    lh, rh = hands_world(GX, us, False)
    if us.get("grab"):
        small_phone(cv, rh[0], rh[1]); cv.drawCircle(rh[0], rh[1], 16, P(WHITE)); cv.drawCircle(rh[0], rh[1], 16, P(INK, stroke=5))
    if us.get("cry"): tears(cv, t, GX, us)
    # floating crush hearts
    if (t < S(1) or S(14) <= t < S(15) or S(25) <= t < SNATCH[0]) and gs.get("phone"):
        hx, hy = head_world(HX, gs)
        for k in range(4):
            ph = (t * 0.7 + k / 4) % 1
            heart_(cv, hx + 70 + 40 * math.sin(ph * 6 + k), hy - 120 - 200 * ph, 0.5 + 0.3 * (1 - ph), "ff5a8a")

# ---------------------------------------------------------------- inserts
def actor_fig(cv, t, s=0.62, oy=0, grin=True, pose=None):
    st = dict(handL=(-30, 175), handR=(30, 175), look=(0.0, 0.0), brows=(12, 12), mouth="grin" if grin else "smile", eyes="happy" if grin else "n", tilt=4, rise=1.0,
              hair="quiff", tee="7a1f3d", collar=True, grass=None)
    if pose: st.update(pose)
    cv.save(); cv.translate(0, oy); cv.scale(s, s); cv.translate(0, -720)
    MV.draw_person(cv, t, st, 0, "guy")
    cv.restore()

def star(cv, x, y, s, a=1.0, col="ffffff"):
    pts = [(x + s * math.cos(k * math.pi / 4) * (1 if k % 2 == 0 else 0.3), y + s * math.sin(k * math.pi / 4) * (1 if k % 2 == 0 else 0.3)) for k in range(8)]
    cv.drawPath(poly(pts), P(C(col, a)))

def ins_a(cv, lt):
    cv.drawRect(skia.Rect(-226, -440, 226, 440), P(C("101014")))
    text(cv, "▶ StarTube", -200, -372, 34, C("ff4f4f"), tf=TF_BLACK, align="l")
    vid = skia.Rect(-226, -330, 226, 120)
    cv.save(); cv.clipRect(vid)
    cv.drawRect(vid, P(0, shader=lin(0, -330, 0, 120, [C("2c3e66"), C("6c4bd8")], [0, 1])))
    for k in range(6): cv.drawCircle(-180 + k * 76, -250 + 30 * (k % 2), 40, P(C("ffffff", 0.08)))
    actor_fig(cv, lt, 0.75, -190)
    q = (lt * 1.3) % 1
    star(cv, 22, -205, 30 * math.sin(math.pi * q), 1.0); star(cv, -30, -180, 16 * math.sin(math.pi * ((q + 0.4) % 1)), 0.9)
    cv.drawRect(skia.Rect(-226, 40, 226, 120), P(C("000000", 0.55)))
    text(cv, "EXCLUSIVE INTERVIEW", -206, 74, 26, C("ffd23f"), tf=TF_BLACK, align="l"); text(cv, f"{ACTOR} on fame & his smile", -206, 106, 22, C("ffffff"), tf=TF_B, align="l")
    cv.restore()
    cv.drawRect(skia.Rect(-226, 120, 226, 128), P(C("444455"))); cv.drawRect(skia.Rect(-226, 120, -226 + 452 * (0.3 + lt * 0.1), 128), P(C("ff4f4f")))
    text(cv, f"{ACTOR} ✓", -200, 180, 30, C("ffffff"), tf=TF_BLACK, align="l"); text(cv, "38.2M subscribers · 12M views", -200, 214, 20, C("9aa0b4"), tf=TF_B, align="l")
    for k, (u, c) in enumerate((("sophia_sunshine", "HIS SMILE 😍" if False else "HIS SMILE!!! I'M SCREAMING"), ("fan_4ever", "he's perfect"), ("k.jay", "acting legend"))):
        y = 270 + k * 52; cv.drawCircle(-196, y - 6, 16, P(C(("ffd23f", "8fd3ff", "ff9a6b")[k])))
        text(cv, u, -170, y - 10, 18, C("9aa0b4"), tf=TF_B, align="l"); text(cv, c, -170, y + 12, 20, C("ffffff"), tf=TF_BLACK, align="l")

def photo_puppy(cv, lt):
    cv.drawRect(skia.Rect(-226, -260, 226, 192), P(0, shader=lin(0, -260, 0, 192, [C("a8e6cf"), C("fff1c4")], [0, 1])))
    actor_fig(cv, lt, 0.6, -150, pose=dict(handL=(60, -40), handR=(-60, -40), tilt=8))
    # puppy in his arms
    cv.save(); cv.translate(30, 45)
    cv.drawOval(skia.Rect(-70, -40, 70, 50), P(C("e8b06a"))); cv.drawOval(skia.Rect(-70, -40, 70, 50), P(INK, stroke=4))
    cv.drawCircle(-40, -50, 40, P(C("e8b06a"))); cv.drawCircle(-40, -50, 40, P(INK, stroke=4))
    for dx in (-70, -12): cv.drawOval(skia.Rect(-40 + dx * 0.6 - 30, -82, -40 + dx * 0.6 - 4, -30), P(C("a8703a")))
    cv.drawCircle(-54, -56, 5, P(INK)); cv.drawCircle(-28, -56, 5, P(INK)); cv.drawCircle(-41, -42, 7, P(INK))
    cv.restore()
    for (x, y) in ((-170, -200), (170, -160)): heart_(cv, x, y, 0.8, "ffffff")

def ins_b(cv, lt):
    post(cv, lt, "marco.blaze ✓", "7a1f3d", photo_puppy, "Liked by sophia_sunshine and 4.2M others", "meet my new best friend", True, 0.6, sub="New post · 2 min ago")

def mag_cover(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    k = ease_out_back(min(1, (t - t0) * 4)); a = min(1, (t1 - t) / 0.2)
    cv.save(); cv.translate(800, 760); cv.rotate(6); cv.scale(0.8 * k, 0.8 * k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.Rect(-170, -230, 170, 230)
    cv.drawRect(r, P(C("000000", 0.3), blur=12)); cv.drawRect(r, P(C("ff4f7b"))); cv.drawRect(r, P(INK, stroke=6))
    text(cv, "STARZ", 0, -170, 64, C("ffffff"), tf=TF_BLACK)
    cv.save(); cv.clipRect(r)
    st = dict(handL=(-30, -10), handR=(30, -10), look=(0.0, 0.0), brows=(14, 14), mouth="grin", eyes="happy", tilt=-6, rise=1.0, lean=-4, grass="mouth")
    cv.translate(0, 330); cv.scale(0.55, 0.55); cv.translate(0, -1000); M.draw_person(cv, t, st, 0, "guy")
    cv.restore()
    cv.drawRect(skia.Rect(-170, 120, 170, 200), P(C("141414", 0.8)))
    text(cv, "BOYFRIEND OF", 0, 152, 30, C("ffd23f"), tf=TF_BLACK); text(cv, "THE YEAR: DANIEL", 0, 188, 30, C("ffffff"), tf=TF_BLACK)
    if t >= S(12):
        for d in (1, -1): cv.drawLine(-150, -200 * d, 150, 200 * d, P(C("e8262a"), stroke=18))
    cv.restore(); cv.restore()

def stamp(cv, t, t0, label, x, y, col="e8262a", size=60, rot=-10):
    if t < t0: return
    k = 1 + 1.2 * max(0, 1 - (t - t0) * 5)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
    f = skia.Font(TF_BLACK, size); w = f.measureText(label) + 50
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -size * 0.85, w / 2, size * 0.45), 14, 14)
    cv.drawRRect(r, P(C("ffffff", 0.9))); cv.drawRRect(r, P(C(col), stroke=8))
    text(cv, label, 0, 0, size, C(col), tf=TF_BLACK)
    cv.restore()

# ---------------------------------------------------------------- HUD
SCORE = [(S(4) + 0.5, 1, 0), (S(8) + 0.4, 2, 0), (S(12) + 0.2, 3, 0), (S(14) + 0.5, 4, 0), (S(20) + 0.6, 5, 0), (S(23) + 1.4, 5, 1), (UPT, 5, 2)]
def score(t):
    s = (0, 0, -9)
    for (a, m, d) in SCORE:
        if t >= a: s = (m, d, a)
    return s
JEAL = [(0, 0.1), (S(1), 0.2), (S(3), 0.3), (S(5), 0.5), (S(7), 0.62), (S(9), 0.72), (S(12), 0.84), (S(14), 0.9), (S(15), 0.95), (S(21), 0.5), (S(23) + 1.2, 0.12), (S(25) + 0.3, 1.0), (UPT + 0.2, 0.0)]
def jealousy(t):
    v = 0.1
    for (a, b), (c, d) in zip(JEAL, JEAL[1:] + [(TOTAL + 1, JEAL[-1][1])]):
        if a <= t: v = lerp(b, d, ss(c - 0.4, c, t)) if t >= c - 0.4 else b
    return v

def hud(cv, t):
    if not (S(0) + 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) - 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "THE COMPETITION", 345, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    m, d, ta = score(t); k = 1 + 0.4 * max(0, 1 - (t - ta) * 4)
    cv.save(); cv.translate(345, y0 + 78); cv.scale(k, k)
    text(cv, f"MARCO {m}  –  {d} DANIEL", 0, 0, 30, C("141414", al), tf=TF_BLACK); cv.restore()
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "DANIEL'S JEALOUSY", 735, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lv = jealousy(t); bx0, bx1, by0, by1 = 575, 895, y0 + 46, y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
    c2 = "e8262a" if lv > 0.7 else ("f39c12" if lv > 0.35 else "23a455")
    if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
    text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)

def G_CU(t, z=1.85): return (z, GX + 20, 990 - 200 * guy_rise(t))
def H_CU(t, z=1.85): return (z, HX - 20, 990)
WIDE = (1.0, 540, 1130)
TWO = (1.2, 530, 1010)

def camera(t):
    if t < S(0): return (lerp(1.15, 1.3, t / S(0)), 560, 1040)
    if STAND[0] <= t < CRY[0]: return (1.15, 470, 900)
    if CRY[0] <= t < CRY[1]: return (lerp(1.3, 1.6, ss(CRY[0], CRY[1], t)), GX + 40, 840)
    if ZOOM <= t < SITBACK[0]: return G_CU(t, lerp(1.9, 3.0, ss(ZOOM, ZOOM + 0.25, t)))
    if SITBACK[0] <= t < S(21): return TWO
    if SNATCH[0] <= t < UPT: return (1.25, 540, 1030)
    if UPT <= t: return (lerp(1.25, 1.45, ss(UPT, TOTAL, t)), 450, 930)
    shots = [(0, lambda t: (1.3, 560, 1040)), (1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (5, lambda t: G_CU(t, 2.1)), (6, H_CU), (7, G_CU), (8, H_CU), (9, G_CU), (10, H_CU),
             (11, G_CU), (12, lambda t: H_CU(t, 1.6)), (13, lambda t: G_CU(t, 2.0)), (14, H_CU), (15, G_CU), (16, H_CU), (18, H_CU), (19, lambda t: G_CU(t, 1.6)), (20, lambda t: H_CU(t, lerp(1.9, 2.6, ss(S(20), E(20), t)))),
             (21, H_CU), (22, G_CU), (23, H_CU), (24, lambda t: G_CU(t, 2.0)), (25, H_CU)]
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
    for a, amt in ((S(12), 8), (ZOOM, 16), (SNATCH[0] + 0.2, 12), (S(13), 8)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"HANDSOME!": "y"}, 1: {"WHO?": "y"}, 2: {"FAVOURITE": "y", "ACTOR!": "y"}, 3: {"FAVOURITE": "y", "ACTOR?": "b"}, 4: {"SMILE!": "y"}, 5: {"WRONG": "b", "MY": "y", "SMILE?": "y"},
      6: {"RELAX.": "y"}, 7: {"BETTER": "b", "SMILE": "y"}, 8: {"FAMOUS!": "y"}, 9: {"FAMOUS": "y", "TOO.": "y"}, 10: {"WHAT?": "y"}, 11: {"BOYFRIEND!": "y"}, 12: {"HAHAHAHA!": "y"},
      13: {"DON'T": "b", "LAUGH.": "b", "SERIOUS.": "y"}, 14: {"TALENTED": "y"}, 15: {"ACT.": "y"}, 16: {"SHOW": "y", "ME.": "y"}, 17: {"LOVE": "y", "ANYMORE?!": "b"}, 18: {"DOING?": "y"},
      19: {"ACTING!": "y", "EMOTION?": "y"}, 20: {"EMBARRASSED.": "b"}, 21: {"LOVE,": "y", "ONE": "y"}, 22: {"REALLY?": "y"}, 23: {"EXIST.": "y"}, 24: {"EXACTLY!": "y"},
      25: {"NEW": "y", "PICTURE!": "y"}, 26: {"ENOUGH": "b", "INTERNET": "y"}}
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


TOP = ["When he's jealous of your celebrity crush…", "\"I CAN BE FAMOUS TOO!\""]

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
    draw_set(cv, t); seat_back(cv)
    us = guy_state(t); gs = girl_state(t)
    M.draw_person(cv, t, gs, HX, "girl")
    if us["rise"] < 0.5: M.draw_person(cv, t, us, GX, "guy")
    seat_front(cv)
    if us["rise"] >= 0.5: M.draw_person(cv, t, us, GX, "guy")
    props(cv, t, us, gs)
    hx, hy = head_world(GX, us)
    cv.restore()
    def scr(x, y): return ((x - wx) * z + W / 2, (y - wy) * z + H / 2)
    if CRY[0] <= t < CRY[1]:                                                          # spotlight
        sxp, syp = scr(hx, hy + 200)
        cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(sxp, syp, 900, [C("000000", 0), C("000000", 0), C("0a0820", 0.75)], [0, 0.45, 1])))
    dark = ZOOM <= t < SITBACK[0]
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.6 if dark else 0.3)], [0.55, 1])))
    if ZOOM <= t < ZOOM + 0.1: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.8)))
    gxs, gys = scr(hx, hy)
    if S(5) + 0.3 <= t < E(5): sparkles(cv, t, gxs + 20, gys + 40, S(5) + 0.3, 0.8, col="b0b0b0", s0=0.8)        # his sparkle fizzles
    draw_top(cv, t)
    hud(cv, t)
    phone_frame(cv, t, INS_A[0], INS_A[1], ins_a, cy=1000, rot=3)
    tag(cv, t, INS_A[1], E(5) + 0.3, "SMILE CHECK: FAILED", 486, col="e8262a", fg="ffffff", size=50)
    mag_cover(cv, t, S(11) + 0.2, S(13))
    tag(cv, t, S(12) + 0.2, S(13) + 0.3, "FAME: DENIED", 486, col="141414", fg="ffffff", size=52)
    tag(cv, t, STAND[0] + 0.1, CRY[1], "DANIEL'S AUDITION", 486, col="6c4bd8", fg="ffffff", size=52)
    if CRY[0] + 0.3 <= t < CRY[1]: bubble(cv, t, CRY[0] + 0.3, CRY[1], "*FAKE SOBBING*", 760, 1180, col="8fd3ff", size=52, rot=6)
    if ZOOM + 0.05 <= t < SITBACK[0] + 0.3: stamp(cv, t, ZOOM + 0.05, "EMBARRASSED", 540, 1300, size=80, rot=-8)
    tag(cv, t, ZOOM + 0.3, SITBACK[1] + 0.3, "OSCAR: DENIED", 486, col="ffd23f", fg="141414", size=54)
    phone_frame(cv, t, INS_B[0], INS_B[1], ins_b, cy=1000, rot=-3)
    if SNATCH[0] + 0.2 <= t < UPT + 0.4: bubble(cv, t, SNATCH[0] + 0.2, UPT + 0.4, "SNATCH!", 700, 760, col="ffd23f", size=76, rot=-8)
    tag(cv, t, UPT + 0.3, BLACK, "INTERNET: CONFISCATED", 486, col="e8262a", fg="ffffff", size=52)
    tag(cv, t, E(26) + 0.1, BLACK, "DANIEL WINS (BY DEFAULT)", 1240, col="23a455", fg="ffffff", size=48)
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
