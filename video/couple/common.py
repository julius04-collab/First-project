# Shared engine for the Sophia & Daniel couch shorts (same look as romantic/hoodie/etc.)
# Each video's render.py sets HERE and then exec()s this file.
import importlib.util, json, math, os, subprocess, sys
import numpy as np
import skia

ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "video"))
from render import C, clamp, ss, ease_out_back, P, lin, rad, poly, text, chip, pop, TF_BLACK, TF_B

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.path.join(HERE, "vo.json")))
SEGS, TOTAL = D["segs"], D["total"]
INK, WHITE = C("141414"), C("ffffff")
sys.path.insert(0, HERE)
import lines as _LN
LINES = _LN.L

def lerp(a, b, t): return a + (b - a) * t
def lerp2(p, q, t): return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))
def S(i): return SEGS[i]["start"]
def E(i): return SEGS[i]["end"]
def amp(who, t):
    for s in SEGS:
        if s["who"] == who and s["start"] <= t < s["end"]:
            j = int((t - s["start"]) * FPS)
            if j < len(s["env"]): return s["env"][j]
    return 0.0

# ---------------------------------------------------------------- characters (mia style + patches)
_s = open(os.path.join(ROOT, "mia", "render.py")).read()
def _rep(a, b):
    global _s
    assert a in _s, a; _s = _s.replace(a, b)
_rep('        cv.drawPath(dress, P(C("ffcf3f"))); cv.drawPath(dress, P(INK, stroke=6))\n',
     '        cv.drawPath(dress, P(C(st.get("skirt", st.get("dress", "ffcf3f"))))); cv.drawPath(dress, P(INK, stroke=6))\n')
_rep('        cv.drawPath(top, P(C("ffcf3f"))); cv.drawPath(top, P(INK, stroke=6))\n',
     '        cv.drawPath(top, P(C(st.get("dress", "ffcf3f")))); cv.drawPath(top, P(INK, stroke=6))\n')
_rep('        for (dx, dy) in ((-50, -150), (30, -90), (-20, -40), (60, -190), (70, -30)):\n',
     '        for (dx, dy) in (() if st.get("nodots") else ((-50, -150), (30, -90), (-20, -40), (60, -190), (70, -30))):\n')
_rep('    if st.get("sweat"):\n',
     '    if st.get("shades"):\n'
     '        for k_ in (-1, 1):\n'
     '            sr_ = skia.RRect.MakeRectXY(skia.Rect(k_ * 36 - 30, -24, k_ * 36 + 30, 20), 12, 12)\n'
     '            cv.drawRRect(sr_, P(C("141414"))); cv.drawLine(k_ * 36 - 16, -14, k_ * 36 - 2, -14, P(C("ffffff", 0.6), stroke=5))\n'
     '        cv.drawLine(-8, -6, 8, -6, P(INK, stroke=7))\n'
     '    if st.get("blush"):\n'
     '        for k_ in (-1, 1): cv.drawOval(skia.Rect(k_ * 58 - 22, 22, k_ * 58 + 22, 44), P(C("ff6b8b", 0.55 * st["blush"])))\n'
     '    if st.get("tear"):\n'
     '        for k_ in (-1, 1):\n'
     '            ty_ = 20 + (t * 160 + k_ * 40) % 70\n'
     '            cv.drawOval(skia.Rect(k_ * 40 - 8, ty_ - 10, k_ * 40 + 8, ty_ + 10), P(C("8fd8ff")))\n'
     '    if st.get("sweat"):\n')
_rep('        elif eyes == "wide":\n',
     '        elif eyes == "squint":\n'
     '            cv.drawOval(skia.Rect(ecx - 12, ecy - 6, ecx + 12, ecy + 14), P(INK))\n'
     '            cv.drawLine(ecx - 18, ecy - 6, ecx + 18, ecy - 6, P(INK, stroke=7))\n'
     '        elif eyes == "heart":\n'
     '            hp_ = skia.Path(); hp_.moveTo(ecx, ecy + 16); hp_.cubicTo(ecx - 30, ecy - 4, ecx - 16, ecy - 28, ecx, ecy - 12); hp_.cubicTo(ecx + 16, ecy - 28, ecx + 30, ecy - 4, ecx, ecy + 16)\n'
     '            cv.drawPath(hp_, P(C("ff4f7b"))); cv.drawPath(hp_, P(INK, stroke=4))\n'
     '        elif eyes == "dot":\n'
     '            cv.drawCircle(ecx, ecy, 7, P(INK))\n'
     '        elif eyes == "wide":\n')
MV = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_v", loader=None)); MV.__dict__["__file__"] = os.path.join(ROOT, "mia", "render.py")
exec(compile(_s, "mia_v", "exec"), MV.__dict__)
heart_m = MV.heart

# ---------------------------------------------------------------- acting engine
# expression presets
EX = {
    "n":       dict(eyes="n", mouth="smile", brows=(10, 10)),
    "flat":    dict(eyes="n", mouth="flat", brows=(4, 4)),
    "happy":   dict(eyes="happy", mouth="grin", brows=(18, 18)),
    "smile":   dict(eyes="n", mouth="smile", brows=(14, 14)),
    "sweet":   dict(eyes="happy", mouth="smile", brows=(20, 20), tilt=8),
    "smug":    dict(eyes="happy", mouth="smirk", brows=(-4, 18), tilt=-6),
    "proud":   dict(eyes="closed", mouth="grin", brows=(22, 22), tilt=-8),
    "shock":   dict(eyes="wide", mouth="o", brows=(26, 26)),
    "panic":   dict(eyes="wide", mouth="flat", brows=(28, 28), sweat=True),
    "nervous": dict(eyes="n", mouth="flat", brows=(20, 26), sweat=True),
    "angry":   dict(eyes="squint", mouth="flat", brows=(-28, -28)),
    "mad":     dict(eyes="n", mouth="o", brows=(-30, -30)),
    "sus":     dict(eyes="squint", mouth="flat", brows=(-12, 12)),
    "dead":    dict(eyes="n", mouth="flat", brows=(0, 0)),
    "sad":     dict(eyes="n", mouth="flat", brows=(26, 26), tilt=6),
    "think":   dict(eyes="n", mouth="flat", brows=(16, 4), look=(0.0, -0.6)),
    "frozen":  dict(eyes="dot", mouth="flat", brows=(0, 0)),
    "love":    dict(eyes="heart", mouth="grin", brows=(20, 20)),
}
REST = {"G": dict(handL=(60, 150), handR=(-40, 150)), "H": dict(handL=(60, 150), handR=(-60, 150))}
POSE = {
    "rest": {}, "fold": dict(handL=(150, 60), handR=(-150, 60)), "shrug": dict(handL=(-120, -30), handR=(120, -30)),
    "chest": dict(handR=(-90, 60)), "point": dict(handR=(200, -60)), "pointL": dict(handL=(-200, -60)),
    "hips": dict(handL=(-60, 130), handR=(60, 130)), "facepalm": dict(handR=(-20, -150)), "chin": dict(handR=(-40, -120)),
    "mouth": dict(handR=(-60, -100), handL=(60, 150)), "up": dict(handR=(60, -210)), "both_up": dict(handL=(-60, -210), handR=(60, -210)),
    "wave": dict(handR=(140, -150)), "phone": dict(handR=(30, 30), handL=(-30, 30)), "hold": dict(handR=(130, -20)),
    "holdL": dict(handL=(-130, -20)), "present": dict(handL=(-130, -40), handR=(130, -40)), "pray": dict(handL=(30, -60), handR=(-30, -60)),
}
KF = {"G": [], "H": []}
def act(who, t, ex="n", pose="rest", **kw):
    d = dict(EX[ex]); d.update(POSE[pose]); d.update(kw); KF[who].append((t, d))
def _kf_sorted():
    for k in KF: KF[k].sort(key=lambda x: x[0])
def acting(who, t):
    lst = KF[who]; base = dict(look=(1.0, 0.0) if who == "H" else (-1.0, 0.0), brows=(10, 10), mouth="smile", tilt=0, eyes="n", lean=0)
    base.update(REST[who])
    cur, prev, tcur = {}, {}, -99
    for (tk, d) in lst:
        if tk <= t: prev, cur, tcur = cur, d, tk
        else: break
    st = dict(base); st.update(cur)
    # smooth hands between keyframes
    k = ss(tcur, tcur + 0.22, t)
    for hk in ("handL", "handR"):
        a = prev.get(hk, base[hk]); b = cur.get(hk, base[hk])
        if not callable(a) and not callable(b): st[hk] = lerp2(a, b, k)
    for hk in ("handL", "handR"):
        if callable(st[hk]): st[hk] = st[hk](t)
    return st

# positions: list of (t0, t1, x0, x1, rise0, rise1)
POS = {"G": [(0, 0, 600.0, 600.0, 0.0, 0.0)], "H": [(0, 0, 300.0, 300.0, 0.0, 0.0)]}
def move(who, t0, t1, x1=None, rise=None):
    x0, r0 = pos(who, t0)
    POS[who].append((t0, t1, x0, x1 if x1 is not None else x0, r0, rise if rise is not None else r0))
def pos(who, t):
    x, r = POS[who][0][2], POS[who][0][4]
    for (a, b, x0, x1, r0, r1) in POS[who]:
        if t >= a:
            q = ss(a, b, t) if b > a else 1.0; x, r = lerp(x0, x1, q), lerp(r0, r1, q)
    return x, r
def walking(who, t): return abs(pos(who, t + 0.04)[0] - pos(who, t - 0.04)[0]) > 3

def guy_state(t):
    st = acting("G", t); x, r = pos("G", t); st["rise"] = r
    st.setdefault("grass", "mouth")
    if st.get("grass") is None: st.pop("grass")
    st["blink"] = st.get("eyes") not in ("closed", "dot", "heart") and (t % 3.7) < 0.1
    if walking("G", t) or st.get("run"):
        sw_ = math.sin(t * 22); st.update(walk=t * 22, handR=(90 * sw_, 60))
        if not st.get("held"): st.update(handL=(-90 * sw_, 60))
    st["amp"] = amp("G", t) if not st.get("mute") else 0
    return st
def soph_state(t):
    st = acting("H", t); x, r = pos("H", t); st["rise"] = r
    st["blink"] = st.get("eyes") not in ("closed", "dot", "heart") and (t % 4.1) < 0.12
    if walking("H", t):
        sw_ = math.sin(t * 18); st.update(walk=t * 18, handL=(-80 * sw_, 60), handR=(80 * sw_, 60))
    st.update(OUTFIT(t))
    st["amp"] = amp("H", t)
    return st
def OUTFIT(t): return {}

def hands_world(x, st, girl):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); s = 84 if girl else 94
    sh = [(x + k * s * math.cos(ln) + 224 * math.sin(ln), hip + k * s * math.sin(ln) - 224 * math.cos(ln)) for k in (-1, 1)]
    return (sh[0][0] + st["handL"][0], sh[0][1] + st["handL"][1]), (sh[1][0] + st["handR"][0], sh[1][1] + st["handR"][1])
def head_world(x, st):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0) - st.get("bob", 0)
    ln = math.radians(st.get("lean", 0)); y = -240 - 28 - MV.HEAD_R
    return (x - y * math.sin(ln), hip + y * math.cos(ln))
def hand_dot(cv, p):
    cv.drawCircle(p[0], p[1], 16, P(WHITE)); cv.drawCircle(p[0], p[1], 16, P(INK, stroke=5))

# ---------------------------------------------------------------- props
def heart(cv, x, y, s, col, a=1.0):
    p = skia.Path(); p.moveTo(x, y + 0.9 * s); p.cubicTo(x - 1.6 * s, y - 0.2 * s, x - 0.8 * s, y - 1.3 * s, x, y - 0.4 * s)
    p.cubicTo(x + 0.8 * s, y - 1.3 * s, x + 1.6 * s, y - 0.2 * s, x, y + 0.9 * s)
    cv.drawPath(p, P(C(col, a))); cv.drawPath(p, P(C("141414", a), stroke=max(2, s * 0.12)))

def phone(cv, x, y, rot=0, s=1.0, screen="8fd3ff", glow=False, back=False):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    if glow: cv.drawCircle(0, 0, 90, P(C("8fd3ff", 0.35), blur=30))
    r = skia.RRect.MakeRectXY(skia.Rect(-34, -58, 34, 58), 10, 10)
    cv.drawRRect(r, P(C("1c1c24"))); cv.drawRRect(r, P(INK, stroke=4))
    if back: cv.drawCircle(-14, -40, 8, P(C("444455")))
    else: cv.drawRect(skia.Rect(-27, -48, 27, 48), P(C(screen)))
    cv.restore()

def pillow(cv, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    p = skia.Path(); p.moveTo(-60, -50); p.quadTo(0, -36, 60, -50); p.quadTo(48, 0, 60, 50); p.quadTo(0, 36, -60, 50); p.quadTo(-48, 0, -60, -50)
    cv.drawPath(p, P(C("ff8fb1"))); cv.drawPath(p, P(INK, stroke=6)); heart(cv, 0, 2, 16, "ffffff")
    cv.restore()

def poof(cv, t, x, y, t0, s=1.0):
    if not (t0 <= t < t0 + 0.45): return
    q = (t - t0) / 0.45
    for j in range(10):
        cv.drawCircle(x + 160 * s * q * math.cos(j * 0.628), y + 200 * s * q * math.sin(j * 0.628), (70 * (1 - q) + 10) * s, P(C("f4f0ff", 1 - q * 0.8)))
        cv.drawCircle(x + 160 * s * q * math.cos(j * 0.628), y + 200 * s * q * math.sin(j * 0.628), (70 * (1 - q) + 10) * s, P(C("141414", 0.5 * (1 - q)), stroke=4))
    for j in range(6):
        a = j * 1.047 + 0.4; r_ = 260 * s * q
        text(cv, "+", x + r_ * math.cos(a), y + r_ * math.sin(a), 60, C("ffd23f", 1 - q), tf=TF_BLACK)

def sparkles(cv, t, x, y, r=150, n=4, col="ffd23f"):
    for j in range(n):
        a_ = t * 2 + j * 6.28 / n; cv.drawCircle(x + r * math.cos(a_), y + 0.6 * r * math.sin(a_), 6 + 3 * math.sin(t * 9 + j), P(C(col)))

def floating_hearts(cv, t, x, y, n=5):
    for j in range(n):
        q = ((t * 0.6 + j / n) % 1)
        heart(cv, x - 120 + j * 60 + 16 * math.sin(t * 3 + j), y - 220 * q, 18 + 6 * (j % 2), "ff6b9d", a=1 - q)

def speed_lines(cv, x, y, d=-1):
    for j in range(5): cv.drawLine(x + d * (140 + j * 30), y + j * 70, x + d * (320 + j * 30), y + j * 70, P(C("141414", 0.5), stroke=6))

# ---------------------------------------------------------------- set
ROOM = dict(wall="ffe2cc", dot="ffd0b0", photo="couple", couch=("2bb3a3", "1f978a", "3fc8b8"), rug="8fd3c7")
CX0, CX1, FLOOR = 130, 770, 1590
def wall_photo(cv, t):
    cv.drawRect(skia.Rect(560, 560, 720, 720), P(C("b9773f"))); cv.drawRect(skia.Rect(576, 576, 704, 704), P(C("fff3f8")))
    heart(cv, 640, 640, 26, "ff6b9d"); cv.drawRect(skia.Rect(560, 560, 720, 720), P(INK, stroke=5))
def kitchen_extra(cv, t): pass
def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), P(C(ROOM["wall"])))
    for y in range(420, FLOOR, 90):
        for x in range((y // 90 % 2) * 45, W, 90): cv.drawCircle(x, y, 7, P(C(ROOM["dot"])))
    cv.drawRect(skia.Rect(0, 1380, W, 1400), P(C("ffffff"))); cv.drawRect(skia.Rect(0, 1380, W, 1400), P(INK, stroke=3))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(190, 470, 470, 760), 16, 16), P(C("ffffff")))
    cv.drawRect(skia.Rect(206, 486, 454, 744), P(0, shader=lin(0, 486, 0, 744, [C("7cc8ff"), C("d9f2ff")])))
    cv.drawCircle(400, 540, 30, P(C("ffe066"))); cv.drawCircle(260 + 10 * math.sin(t * 0.3), 660, 26, P(C("ffffff"))); cv.drawCircle(292 + 10 * math.sin(t * 0.3), 650, 30, P(C("ffffff")))
    cv.drawLine(330, 486, 330, 744, P(C("ffffff"), stroke=10)); cv.drawLine(206, 615, 454, 615, P(C("ffffff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(190, 470, 470, 760), 16, 16), P(INK, stroke=6))
    wall_photo(cv, t)
    dx0, dx1, dy0 = 860, 1070, 600
    cv.drawRect(skia.Rect(dx0 - 16, dy0 - 16, dx1 + 16, FLOOR), P(C("ffffff"))); cv.drawRect(skia.Rect(dx0 - 16, dy0 - 16, dx1 + 16, FLOOR), P(INK, stroke=5))
    cv.drawRect(skia.Rect(dx0, dy0, dx1, FLOOR), P(C("e6f4ff")))
    for y in range(700, 1100, 50):
        for x in range(dx0, dx1, 50): cv.drawRect(skia.Rect(x + 2, y + 2, x + 48, y + 48), P(C("d2e9fb")))
    cv.drawRect(skia.Rect(dx0, 1100, dx1, 1140), P(C("8a5a2b"))); cv.drawRect(skia.Rect(dx0, 1140, dx1, FLOOR), P(C("c98b50")))
    cv.drawRect(skia.Rect(dx0, 1100, dx1, FLOOR), P(INK, stroke=4))
    kitchen_extra(cv, t)
    text(cv, "KITCHEN", (dx0 + dx1) / 2, dy0 - 40, 34, C("141414"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(0, FLOOR, W, H), P(C("c79a6b")))
    for i in range(6): cv.drawLine(0, FLOOR + 40 + i * 56, W, FLOOR + 40 + i * 56, P(C("b48a5e"), stroke=4))
    cv.drawOval(skia.Rect(60, 1680, 800, 1880), P(C(ROOM["rug"]))); cv.drawOval(skia.Rect(60, 1680, 800, 1880), P(INK, stroke=6))

def draw_couch(cv):
    c0, cd, cf = ROOM["couch"]
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.25), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 960, CX1, 1340), 70, 70)
    cv.drawRRect(r, P(C(c0))); cv.drawRRect(r, P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 990, (CX0 + CX1) / 2, 1320, P(C(cd), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C(cd))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(C(c0))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("3a2a1a")))
def couch_front(cv):
    c0, cd, cf = ROOM["couch"]
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C(cf))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C(cd), stroke=5))

# ---------------------------------------------------------------- screen-space inserts
def card_in(cv, t, t0, t1, x, y, rot, s):
    a, k = pop(t, t0, 0.4); a = clamp(min(a, (t1 - t) / 0.15))
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s * k, s * k); cv.saveLayerAlpha(None, int(255 * a))
def card_out(cv): cv.restore(); cv.restore()

def tag(cv, t, t0, t1, label, y=486, col="ffd23f", fg="141414", size=50):
    if t0 <= t < t1:
        a, k = pop(t, t0, 0.35); a = min(a, (t1 - t) / 0.15)
        chip(cv, 540, y, label, a=a, scale=k, col=col, fg=fg, size=size)

def stamp(cv, t, t0, t1, label, x, y, col="e8262a", size=60, rot=-10):
    if not (t0 <= t < t1): return
    k = 1 + 1.2 * max(0, 1 - (t - t0) * 5)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
    f = skia.Font(TF_BLACK, size); w = f.measureText(label) + 50
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -size * 0.85, w / 2, size * 0.45), 14, 14)
    cv.drawRRect(r, P(C("ffffff", 0.92))); cv.drawRRect(r, P(C(col), stroke=8))
    text(cv, label, 0, 0, size, C(col), tf=TF_BLACK)
    cv.restore()

def bigtext(cv, t, t0, t1, label, x, y, size=100, col="e8262a", rot=0):
    if not (t0 <= t < t1): return
    k = ease_out_back(min(1, (t - t0) / 0.2), 2.5)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
    f = skia.Font(TF_BLACK, size); w = f.measureText(label)
    cv.drawString(label, -w / 2, 0, f, P(C("ffffff"), stroke=16)); cv.drawString(label, -w / 2, 0, f, P(C(col)))
    cv.restore()

def phone_screen(cv, t, t0, t1, x=540, y=900, s=0.9, rot=0, draw=None):
    """Large phone insert; draw(cv, t) draws inside a 760x1180 screen centred at 0,0."""
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, x, y, rot, s)
    body = skia.RRect.MakeRectXY(skia.Rect(-410, -640, 410, 640), 70, 70)
    cv.drawRRect(body, P(C("000000", 0.4), blur=26)); cv.drawRRect(body, P(C("1d1d26")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-380, -600, 380, 600), 46, 46), P(C("ffffff")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-90, -586, 90, -556), 15, 15), P(C("1d1d26")))
    cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect(-380, -600, 380, 600), 46, 46)); draw(cv, t); cv.restore()
    card_out(cv)

def search_ui(cv, t, query, t_type, results=(), t_res=None, title="Search", res_col="141414"):
    text(cv, title, 0, -450, 76, C("3a3a4a"), tf=TF_BLACK)
    r = skia.RRect.MakeRectXY(skia.Rect(-345, -400, 345, -280), 60, 60)
    cv.drawRRect(r, P(C("f1f3f6"))); cv.drawRRect(r, P(C("c9ced8"), stroke=5))
    cv.drawCircle(-285, -346, 20, P(C("707888"), stroke=6)); cv.drawLine(-270, -331, -252, -313, P(C("707888"), stroke=7))
    n = int(clamp((t - t_type) / 0.04, 0, len(query)))
    q = query[:n] + ("|" if (t * 3) % 1 < 0.5 else "")
    sz = 46; f = skia.Font(TF_B, sz)
    while f.measureText(q) > 560 and sz > 24: sz -= 2; f = skia.Font(TF_B, sz)
    cv.drawString(q, -235, -325, f, P(C("141414")))
    if t_res is not None and t >= t_res:
        y = -180
        for j, ln in enumerate(results):
            a = clamp((t - t_res - j * 0.15) / 0.2); k = ease_out_back(clamp((t - t_res - j * 0.15) / 0.25), 1.8)
            if ln.startswith("|"):
                text(cv, ln[1:], 0, y + 56, 50, C("555a66", a), tf=TF_B); y += 80
            elif ln.startswith("!"):
                cv.save(); cv.translate(0, y + 120); cv.scale(max(0.01, k), max(0.01, k)); text(cv, ln[1:], 0, 0, 170, C("e8262a", a), tf=TF_BLACK); cv.restore(); y += 190
            else:
                cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-350, y - 6, 350, y + 96), 22, 22), P(C("fff3a0", a)))
                text(cv, ln, 0, y + 64, 52 if len(ln) < 24 else 44, C(res_col, a), tf=TF_BLACK); y += 120

# ---------------------------------------------------------------- HUD (two meters)
HUD = None   # dict(labels=(l1, l2), keys=(fn1, fn2), t0=, hide=[(a,b)])
def keyed(K, t):
    v = K[0][1]
    for (c, d) in K[1:]:
        if t >= c - 0.35: v = lerp(v, d, ss(c - 0.35, c, t))
    return v
def hud(cv, t):
    if HUD is None: return
    if not (HUD["t0"] <= t < BLACK): return
    for a, b in HUD.get("hide", ()):
        if a <= t < b: return
    al = min(1, (t - HUD["t0"]) * 4); y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    for (cx, label, K, inv) in zip((345, 735), HUD["labels"], HUD["keys"], HUD.get("inv", (False, False))):
        lv = clamp(keyed(K, t))
        text(cv, label, cx, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
        bx0, bx1, by0, by1 = cx - 160, cx + 160, y0 + 46, y0 + 80
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
        g = (1 - lv) if inv else lv
        c2 = "23a455" if g > 0.6 else ("f39c12" if g > 0.25 else "e8262a")
        if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
        text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): x, r = pos("G", t); return (z, x + 20, 1000 - 200 * r)
def H_CU(t, z=1.85): x, r = pos("H", t); return (z, x - 10, 1000 - 200 * r)
TWO = (1.12, 540, 1040)
CAM = []      # list of (t0, t1, fn(t)->(z,x,y))
PUNCH = []    # list of (t0, amount) quick zoom punches
SHAKE = []    # list of (t0, amount)
DIM = []      # list of (t0, t1) dark vignette moments
def camera(t):
    for (a, b, fn) in CAM:
        if a <= t < b: c = fn(t); break
    else:
        cur = 0
        for i in range(len(SEGS)):
            if S(i) - 0.05 <= t: cur = i
        who = SEGS[cur]["who"]; zz = LINES[cur][2].get("z", 1.85) if len(LINES[cur]) > 2 else 1.85
        base = G_CU(t, zz) if who == "G" else H_CU(t, zz)
        b = S(cur + 1) if cur + 1 < len(SEGS) else TOTAL
        q = (t - S(cur)) / max(0.1, b - S(cur))
        c = (base[0] * (1 + 0.05 * clamp(q)), base[1], base[2])
    z = c[0]
    for (a, amt) in PUNCH:
        if a <= t < a + 1.2: z *= 1 + amt * ease_out_back(min(1, (t - a) / 0.18), 2) * (1 - ss(a + 0.9, a + 1.2, t))
    return (z, c[1], c[2])
def shake(t):
    for a, amt in SHAKE:
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

# ---------------------------------------------------------------- captions
def chunks():
    out = []
    for s in SEGS:
        words = s["text"].replace('"', "").split()
        cs, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= 3 or w[-1] in ",.?!…:—":
                cs.append(cur); cur = []
        if cur: cs.append(cur)
        wt = [sum(len(w) + 2 for w in c) for c in cs]; tot = sum(wt); acc = 0
        for c, x in zip(cs, wt):
            out.append((s["start"] + (s["end"] - s["start"]) * acc / tot, s["start"] + (s["end"] - s["start"]) * (acc + x) / tot, c, s["who"], s["i"]))
            acc += x
    return out
CAPS = chunks()
CAP_Y = 1460
NAMES = {"H": "SOPHIA", "G": "DANIEL", "R": "RECORDING"}
ANGRY = set()
def hl(i):
    o = LINES[i][2] if len(LINES[i]) > 2 else {}
    return o.get("hl", {})
def draw_caption(cv, t):
    for n, (a, b, words, who, i) in enumerate(CAPS):
        nxt = CAPS[n + 1][0] if n + 1 < len(CAPS) else b + 0.4
        if a <= t < min(b + 0.35, nxt):
            k = ease_out_back(min(1, (t - a) / 0.16), 2.2)
            ws = [w.upper() for w in words]
            size = 96; f = skia.Font(TF_BLACK, size); gap = 26
            wid = lambda: sum(f.measureText(w) for w in ws) + gap * (len(ws) - 1)
            if wid() > 960:
                size *= 960 / wid(); f = skia.Font(TF_BLACK, size); gap *= size / 96
            tw = wid(); jx = 6 * math.sin(t * 50) if i in ANGRY else 0
            cv.save(); cv.translate(540 + jx, CAP_Y); cv.scale(k, k); x = -tw / 2
            H_ = {kk.upper(): vv for kk, vv in hl(i).items()}
            for w in ws:
                st = H_.get(w.strip(",.?!…:—\"'")) or H_.get(w)
                ww = f.measureText(w)
                if st == "b":
                    r = skia.RRect.MakeRectXY(skia.Rect(x - 12, -size * 0.78, x + ww + 12, size * 0.2), 14, 14)
                    cv.drawRRect(r, P(C("000000"), stroke=12)); cv.drawRRect(r, P(C("e8262a"))); cv.drawString(w, x, 0, f, P(C("ffffff")))
                else:
                    cv.drawString(w, x, 0, f, P(C("000000"), stroke=18)); cv.drawString(w, x, 0, f, P(C("ffd21f") if st == "y" else C("ffffff")))
                x += ww + gap
            cv.restore()
            chip(cv, 540, CAP_Y - 128, NAMES.get(who, who), a=0.95, col="ffd23f" if who == "H" else "ffffff", fg="1a1a1a", size=30)
            return

TOP = ["", ""]
def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

# ---------------------------------------------------------------- frame
def WORLD_BACK(cv, t, us, gs): pass      # behind people
def WORLD_FRONT(cv, t, us, gs): pass     # after people, before couch front for seated?
def WORLD_TOP(cv, t, us, gs): pass       # above everything in world
def OVERLAY(cv, t): pass                 # screen space, under captions
def OVERLAY_TOP(cv, t): pass             # screen space, above captions
BLACK = TOTAL - 0.3

def draw_p(cv, t, st, x, k):
    if st.get("hidden"): return
    if st.get("rot"):
        ang, px, py = st["rot"]; hip = MV.SEAT - 18 - 200 * st.get("rise", 0)
        cv.save(); cv.translate(px, py); cv.rotate(ang); cv.translate(-x, -hip); MV.draw_person(cv, t, st, x, k); cv.restore()
    else:
        MV.draw_person(cv, t, st, x, k)

def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t); draw_couch(cv)
    us = guy_state(t); gs = soph_state(t); gx = pos("G", t)[0]; hx = pos("H", t)[0]
    WORLD_BACK(cv, t, us, gs)
    people = [("H", gs, hx, "girl"), ("G", us, gx, "guy")]
    seated = [p for p in people if (p[1]["rise"] < 0.5 or p[1].get("layer") == "back") and p[1].get("layer") != "front"]
    standing = [p for p in people if p not in seated]
    for (_, st, x, k) in seated: draw_p(cv, t, st, x, k)
    WORLD_FRONT(cv, t, us, gs)
    couch_front(cv)
    for (_, st, x, k) in standing: draw_p(cv, t, st, x, k)
    WORLD_TOP(cv, t, us, gs)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("201a30", 0.25)], [0.6, 1])))
    for (a, b) in DIM:
        if a <= t < b:
            al = min(1, (t - a) / 0.2, (b - t) / 0.2)
            cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 900, 800, [C("000000", 0), C("000000", 0.55 * al)], [0.35, 1])))
    draw_top(cv, t)
    hud(cv, t)
    OVERLAY(cv, t)
    draw_caption(cv, t)
    OVERLAY_TOP(cv, t)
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

def main():
    _kf_sorted()
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        surf = skia.Surface(W, H); names = []
        for ts in sys.argv[2:]:
            cv = surf.getCanvas(); cv.clear(C("000000")); render_frame(cv, float(ts))
            fn = os.path.join(HERE, f"still_{ts}.png"); surf.makeImageSnapshot().save(fn, skia.kPNG); names.append(fn)
        print("total", TOTAL)
    elif len(sys.argv) > 1 and sys.argv[1] == "sheet":
        ts = [float(x) for x in sys.argv[2:]]; cols = 8; rows = (len(ts) + cols - 1) // cols
        surf = skia.Surface(W, H); sheet = skia.Surface(270 * cols, 480 * rows); sc = sheet.getCanvas(); sc.clear(C("ffffff"))
        for i, tt in enumerate(ts):
            cv = surf.getCanvas(); cv.clear(C("000000")); render_frame(cv, tt)
            sc.drawImageRect(surf.makeImageSnapshot(), skia.Rect(270 * (i % cols), 480 * (i // cols), 270 * (i % cols) + 270, 480 * (i // cols) + 480))
            text(sc, f"{tt:.1f}", 270 * (i % cols) + 40, 480 * (i // cols) + 30, 24, C("ff0000"), tf=TF_BLACK)
        sheet.makeImageSnapshot().save(os.path.join(HERE, "sheet.png"), skia.kPNG); print("total", TOTAL)
    else:
        from multiprocessing import Pool
        N = int(TOTAL * FPS); nw = 4; step = N // nw
        jobs = [(k, k * step, N if k == nw - 1 else (k + 1) * step, os.path.join(HERE, f"part{k}.mp4")) for k in range(nw)]
        with Pool(nw) as p: outs = p.map(worker, jobs)
        with open(os.path.join(HERE, "parts.txt"), "w") as f:
            for o in outs: f.write(f"file '{o}'\n")
        print("frames", N)
