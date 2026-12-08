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
GX, HX = 400.0, 840.0
INS_A = (S(2) + 0.2, E(4) + 0.3)
INS_B = (S(10) - 0.1, E(11) + 0.2)
INS_C = (S(14) + 0.2, E(15) + 0.1)
STARE = (E(17), S(18))
DRAMA = (E(19), S(20))
INS_D = (S(21) - 0.1, E(21) + 0.45)
SILENT = (E(23), S(24))
LOOK = (E(25) + 0.05, S(26))
DELETE = S(26) + 1.2
BLACK = TOTAL - 0.45
REST_L, REST_R = (-30, 175), (30, 175)
BEHIND_L, BEHIND_R = (60, -150), (-60, -150)
ANGRY = (3, 5, 10, 12, 25)

def guy_x(t): return GX
def girl_x(t): return HX
def panic(t):
    pts = [(0, 0.0), (S(3), 0.3), (S(8), 0.3), (S(10), 0.55), (S(14), 0.6), (S(16), 0.75), (E(17), 0.9), (S(19), 0.7), (S(21), 0.85), (S(23), 1.0), (TOTAL, 1.0)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t < b: return lerp(va, vb, ss(a, min(b, a + 0.4), t))
    return 1.0

def guy_state(t):
    st = dict(handL=BEHIND_L, handR=BEHIND_R, look=(0.2, -0.3), brows=(10, 10), mouth="smile", eyes="happy", grass="mouth", tilt=-8, rise=0.0, lean=-10)   # lounging
    st["blink"] = (t % 3.7) < 0.12
    p = panic(t)
    if S(0) <= t: st.update(look=(1.0, 0.0), eyes="n", mouth="smirk", tilt=-4)
    if S(1) <= t < E(1): st.update(brows=(14, 6), mouth="smirk")
    if S(2) <= t < S(3): st.update(brows=(20, 20), eyes="n", mouth="flat")
    if S(3) <= t: st.update(handL=REST_L, handR=REST_R, lean=0, tilt=0)
    if S(3) <= t < E(3): st.update(eyes="wide", brows=(26, 26), mouth="o", handL=(-140, -150), handR=(140, -150))
    if S(4) <= t < S(5): st.update(eyes="wide", brows=(18, 18), mouth="flat")
    if S(5) <= t < E(5): st.update(handL=(-140, -60), handR=(150, -80), brows=(22, 22), mouth="o")
    if S(6) <= t < S(7): st.update(brows=(14, 14), mouth="flat")
    if S(7) <= t < E(7): st.update(handR=(150, -150), handL=(-30, 175), eyes="happy", mouth="smile", brows=(16, 16))
    if S(8) <= t < S(9): st.update(eyes="wide", brows=(20, 20), mouth="flat")
    if S(9) <= t < E(9): st.update(handR=(140, -60), brows=(14, 6), mouth="smile")
    if S(10) <= t < S(11): st.update(eyes="wide", brows=(24, 24), mouth="o", sweat=True)
    if S(11) <= t < E(11): st.update(handL=(-140, -100), handR=(150, -100), brows=(22, 22), mouth="o", sweat=True)
    if S(12) <= t < S(13): st.update(eyes="wide", brows=(24, 24), mouth="flat", sweat=True)
    if S(13) <= t < E(13): st.update(handR=(150, -130), eyes="happy", mouth="smile", brows=(18, 18), sweat=True)
    if S(14) <= t < S(15): st.update(eyes="wide", brows=(28, 28), mouth="flat", sweat=True)
    if S(15) <= t < E(15): st.update(handL=(-140, -150), handR=(140, -150), brows=(24, 24), mouth="o", sweat=True)
    if S(16) <= t < S(17): st.update(eyes="wide", brows=(24, 24), mouth="flat", sweat=True)
    if S(17) <= t < E(17): st.update(handR=(150, -190), handL=(-30, 175), eyes="happy", mouth="grin", brows=(18, 18))
    if STARE[0] <= t < S(18): st.update(eyes="wide", brows=(26, 26), mouth="flat", sweat=True, handR=REST_R)
    if S(18) <= t < E(18) + 0.3: st.update(handR=(80, -230), look=(0.6, 0.4), brows=(16, 16), mouth="flat", tilt=6)   # scratches head
    if S(19) <= t < S(20): st.update(eyes="n", brows=(18, 18), mouth="flat", tilt=0)
    if DRAMA[0] <= t < S(20): st.update(eyes="wide", brows=(22, 22), mouth="flat", sweat=True)
    if S(20) <= t < E(20): st.update(brows=(18, 18), mouth="o")
    if S(21) <= t < S(22): st.update(eyes="wide", brows=(26, 26), mouth="flat", sweat=True)
    if S(22) <= t < E(22): st.update(handR=(150, -150), eyes="happy", mouth="grin", brows=(18, 18))
    if S(23) <= t < S(24): st.update(eyes="wide", brows=(24, 24), mouth="flat")
    if SILENT[0] <= t < S(24): st.update(eyes="n", brows=(16, 16), mouth="flat", sweat=True, look=(0.6, -0.4))
    if S(24) <= t < E(24): st.update(handR=(150, -130), handL=(-30, 175), eyes="n", mouth="smirk", brows=(10, 16), look=(1.0, 0.0))
    if S(25) <= t < LOOK[0]: st.update(eyes="wide", brows=(26, 26), mouth="o", lean=-10, sweat=True)
    if LOOK[0] <= t: st.update(look=(0.0, 0.0), eyes="n", brows=(-14, -14), mouth="flat", tilt=-6, lean=0, handL=REST_L, handR=REST_R, sweat=False)
    if S(26) + 1.0 <= t: st.update(phone=False)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(-30, 175), handR=(-70, -30), look=(0.0, 0.6), brows=(10, 10), mouth="flat", tilt=6, rise=1.0, phone=True)   # scrolling his phone
    st["blink"] = (t % 4.1) < 0.12
    if t < S(0): st.update(handL=(-10 + 10 * math.sin(t * 10), -10))
    if S(0) <= t < E(0) + 0.3: st.update(look=(-1.0, 0.0), brows=(4, 16), mouth="o", tilt=-4)                  # curious
    if S(1) <= t < S(2): st.update(look=(-1.0, 0.0), eyes="n", brows=(-8, 12), mouth="flat")
    if S(2) <= t < E(4) + 0.2: st.update(handR=(-210, -30), look=(-1.0, 0.0), brows=(-12, 10), mouth="smirk")    # shows him
    if S(5) <= t < S(6): st.update(look=(-1.0, 0.0), brows=(-10, -10), mouth="flat")
    if S(6) <= t < E(6): st.update(look=(-1.0, 0.0), brows=(-14, 8), mouth="o", handL=(-120, -60))
    if S(7) <= t < S(8): st.update(look=(0.0, 0.6), brows=(-10, -10))
    if S(8) <= t < E(8): st.update(look=(-1.0, 0.0), brows=(-16, 6), mouth="smirk")
    if S(9) <= t < S(10): st.update(look=(0.0, 0.6), eyes="n", brows=(-10, -10))
    if S(10) <= t < E(10): st.update(handR=(-210, -40), look=(-1.0, 0.0), brows=(-22, -22), mouth="o")
    if S(11) <= t < S(12): st.update(look=(-1.0, 0.0), brows=(-14, 10), mouth="flat")
    if S(12) <= t < E(12): st.update(look=(-1.0, 0.0), brows=(-24, -24), mouth="o", handL=(-130, -100))
    if S(13) <= t < S(14): st.update(look=(0.0, 0.6), handL=(-10 + 10 * math.sin(t * 14), -10), brows=(-14, -14))
    if S(14) <= t < E(14) + 0.2: st.update(look=(-1.0, 0.0), eyes="wide", brows=(-20, 20), mouth="o", handR=(-210, -40))
    if S(15) <= t < S(16): st.update(look=(-1.0, 0.0), brows=(-16, -16), mouth="flat")
    if S(16) <= t < E(16): st.update(look=(-1.0, 0.0), brows=(-18, 10), mouth="o")
    if S(17) <= t < E(17): st.update(look=(-1.0, 0.0), brows=(-12, -12), mouth="flat")
    if STARE[0] <= t < E(18): st.update(look=(-1.0, 0.0), eyes="n", brows=(-30, -30), mouth="flat", tilt=-10)    # deadly stare
    if E(18) <= t < S(19): st.update(look=(0.0, 0.6), handL=(-10 + 10 * math.sin(t * 14), -10), brows=(-16, -16))
    if S(19) <= t < S(21): st.update(look=(0.0, 0.6), eyes="wide", brows=(16, 16), mouth="o", tilt=0)            # stops
    if S(21) <= t < E(21): st.update(handR=(-210, -40), look=(-1.0, 0.0), eyes="n", brows=(-10, 10), mouth="smirk")
    if S(22) <= t < S(23): st.update(look=(-1.0, 0.0), brows=(-14, -14), mouth="flat")
    if S(23) <= t < S(24): st.update(look=(-1.0, 0.0), brows=(-16, 12), mouth="smirk", eyes="n")
    if S(24) <= t < S(25): st.update(look=(-1.0, 0.0), brows=(-20, -20), mouth="flat")
    if S(25) <= t < E(25) + 0.3: st.update(handL=(-130, -170), handR=(130, -170), brows=(-28, -28), mouth="o", look=(-1.0, 0.0), tilt=0)
    if E(25) + 0.3 <= t: st.update(handL=(60, 60), handR=(-60, 60), phone=False, look=(-1.0, 0.0), brows=(-18, -18), mouth="flat", eyes="n", tilt=-6)
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- room (evening, mint walls, bookshelf, mustard couch)
def draw_room(cv, t):
    cv.drawRect(skia.Rect(-200, -400, W + 200, 1430), P(C("a9d6c4")))
    for i in range(12): cv.drawRect(skia.Rect(i * 100 + 20, -400, i * 100 + 30, 1430), P(C("9ecdb9")))
    # window (evening)
    wr = skia.Rect(700, 520, 1010, 900)
    cv.drawRRect(skia.RRect.MakeRectXY(wr, 10, 10), P(C("ffffff")))
    cv.drawRect(skia.Rect(716, 536, 994, 884), P(0, shader=lin(0, 536, 0, 884, [C("2d2a5a"), C("c2577a"), C("f7a35c")], [0, 0.6, 1])))
    cv.drawCircle(940, 820, 34, P(C("ffe9a8")))
    for (x, y) in ((760, 580), (850, 620), (930, 570)): cv.drawCircle(x, y, 4, P(C("ffffff")))
    cv.drawLine(855, 536, 855, 884, P(C("ffffff"), stroke=10)); cv.drawLine(716, 710, 994, 710, P(C("ffffff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(wr, 10, 10), P(INK, stroke=7))
    # bookshelf
    cv.drawRect(skia.Rect(60, 520, 330, 960), P(C("8a5a3a"))); cv.drawRect(skia.Rect(60, 520, 330, 960), P(INK, stroke=6))
    for y in (660, 810): cv.drawLine(60, y, 330, y, P(INK, stroke=6))
    cols = ["e86f7c", "3d5a8f", "f2c94c", "6fae9a", "d9c2ff", "e8a33d"]
    for row, y1 in enumerate((660, 810, 960)):
        x = 76
        for j in range(7):
            w = 24 + (j * 7 + row * 5) % 14; h = 100 + (j * 13 + row * 11) % 30
            if x + w > 314: break
            cv.drawRect(skia.Rect(x, y1 - 6 - h, x + w, y1 - 6), P(C(cols[(j + row * 2) % 6]))); cv.drawRect(skia.Rect(x, y1 - 6 - h, x + w, y1 - 6), P(INK, stroke=3))
            x += w + 4
    # floor lamp near window
    cv.drawRect(skia.Rect(1040, 640, 1052, 1430), P(C("3a3040")))
    cv.drawPath(poly([(980, 640), (1110, 640), (1080, 540), (1010, 540)]), P(C("ffe2a0"))); cv.drawPath(poly([(980, 640), (1110, 640), (1080, 540), (1010, 540)]), P(INK, stroke=6))
    cv.drawCircle(1045, 660, 220, P(C("ffe2a0", 0.25), blur=60))
    cv.drawRect(skia.Rect(-200, 1400, W + 200, 1430), P(C("ffffff"))); cv.drawLine(-200, 1430, W + 200, 1430, P(INK, stroke=5))
    cv.drawRect(skia.Rect(-200, 1430, W + 200, H + 300), P(C("8a6a50")))
    for i in range(8): cv.drawLine(-200, 1470 + i * 64, W + 200, 1470 + i * 64, P(C("7a5c44"), stroke=4))
    cv.drawOval(skia.Rect(60, 1660, 1020, 1900), P(C("e86f7c"))); cv.drawOval(skia.Rect(60, 1660, 1020, 1900), P(INK, stroke=6))
    cv.drawOval(skia.Rect(140, 1700, 940, 1860), P(C("f29aa2"), stroke=8))

CX0, CX1 = 110, 720
def couch_back(cv):
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 1000, CX1, 1330), 60, 60)
    cv.drawRRect(r, P(C("d9a03a"))); cv.drawRRect(r, P(INK, stroke=7))
    cv.drawLine(415, 1030, 415, 1300, P(C("b8862c"), stroke=6))
    cv.save(); cv.translate(640, 1180); cv.rotate(8)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 28, 28), P(C("6fae9a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 28, 28), P(INK, stroke=6))
    cv.restore()

def couch_front(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.25), blur=14))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C("e8b04a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C("b8862c"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1180, x + 90, 1560), 40, 40), P(C("d9a03a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1180, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("3a2a20")))

def heart_(cv, x, y, s, col="ff3b5c", ink=True):
    p = skia.Path(); p.moveTo(x, y + 18 * s); p.cubicTo(x - 40 * s, y - 8 * s, x - 24 * s, y - 40 * s, x, y - 20 * s); p.cubicTo(x + 24 * s, y - 40 * s, x + 40 * s, y - 8 * s, x, y + 18 * s)
    cv.drawPath(p, P(C(col)))
    if ink: cv.drawPath(p, P(INK, stroke=max(2, 4 * s)))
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

# ---------------------------------------------------------------- chat UI
def chat_header(cv, name, avatar, icon=None):
    cv.drawRect(skia.Rect(-226, -440, 226, -330), P(C("f4f4f8"))); cv.drawLine(-226, -330, 226, -330, P(C("dddddd"), stroke=3))
    cv.drawPath(poly([(-196, -385), (-176, -405), (-176, -365)]), P(C("3a7bd5")))
    cv.drawCircle(-130, -385, 32, P(C(avatar))); cv.drawCircle(-130, -385, 32, P(INK, stroke=4))
    if icon: icon(cv, -130, -385)
    text(cv, name, -86, -376, 34, C("141414"), tf=TF_BLACK, align="l")
    text(cv, "last seen: a long time ago", -86, -348, 18, C("999999"), tf=TF_B, align="l")
    cv.drawRect(skia.Rect(-226, -330, 226, 440), P(C("eef1f6")))

def sep(cv, y, label, hot=False):
    f = skia.Font(TF_BLACK, 22); w = f.measureText(label) + 36
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, y - 22, w / 2, y + 14), 18, 18)
    cv.drawRRect(r, P(C("e8262a" if hot else "d6dbe4"))); text(cv, label, 0, y + 2, 22, C("ffffff" if hot else "5a6070"), tf=TF_BLACK)

def bub(cv, y, msg, mine, a=1.0, hl=False, w_max=300):
    f = skia.Font(TF_B, 28)
    lines = []; cur = ""
    for wd in msg.split():
        tryl = (cur + " " + wd).strip()
        if f.measureText(tryl) > w_max - 40 and cur: lines.append(cur); cur = wd
        else: cur = tryl
    lines.append(cur)
    w = max(f.measureText(l) for l in lines) + 40; h = 36 * len(lines) + 24
    x0 = 206 - w if mine else -206
    cv.save(); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(x0, y, x0 + w, y + h), 24, 24)
    cv.drawRRect(r, P(C("3a7bd5" if mine else "ffffff"))); cv.drawRRect(r, P(C("c8cdd8") if not mine else C("2f66b5"), stroke=2))
    for j, l in enumerate(lines): text(cv, l, x0 + 20, y + 42 + j * 36, 28, C("ffffff" if mine else "141414"), tf=TF_B, align="l")
    if hl: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 10, y - 10, x0 + w + 10, y + h + 10), 30, 30), P(C("e8262a"), stroke=7))
    cv.restore(); cv.restore()
    return y + h + 16

def appear(lt, t0): return min(1, max(0, (lt - t0) * 6))

def dog_pic(cv, x, y):
    r = skia.RRect.MakeRectXY(skia.Rect(x, y, x + 240, y + 190), 20, 20)
    cv.drawRRect(r, P(C("bfe3f2"))); cv.drawRRect(r, P(C("c8cdd8"), stroke=2))
    cx, cy = x + 120, y + 110
    for d in (-1, 1): cv.drawOval(skia.Rect(cx + d * 52 - 22, cy - 60, cx + d * 52 + 22, cy + 10), P(C("8a5a32"))); 
    cv.drawCircle(cx, cy, 58, P(C("d9a066"))); cv.drawCircle(cx, cy, 58, P(INK, stroke=4))
    for d in (-1, 1): cv.drawOval(skia.Rect(cx + d * 52 - 22, cy - 60, cx + d * 52 + 22, cy + 10), P(INK, stroke=4))
    for d in (-1, 1): cv.drawCircle(cx + d * 22, cy - 10, 8, P(INK))
    cv.drawOval(skia.Rect(cx - 16, cy + 6, cx + 16, cy + 26), P(INK)); cv.drawOval(skia.Rect(cx - 10, cy + 30, cx + 10, cy + 52), P(C("ff7aa8")))
    return y + 206

def sun_icon(cv, x, y):
    cv.drawCircle(x, y, 16, P(C("ffd23f"))); cv.drawCircle(x, y, 16, P(INK, stroke=3))
    for j in range(8):
        a = j * math.pi / 4; cv.drawLine(x + 21 * math.cos(a), y + 21 * math.sin(a), x + 28 * math.cos(a), y + 28 * math.sin(a), P(INK, stroke=3))

def ins_a(cv, lt):
    chat_header(cv, "Jessica", "c2a0ff")
    y = sep(cv, -280, "2 YEARS AGO", hot=lt > S(4) - INS_A[0]) or -230
    y = bub(cv, -230, "Do you like my new profile pic?", False, appear(lt, 0.2))
    y = bub(cv, y, "You look beautiful!", True, appear(lt, 0.5), hl=lt > 1.0)
    y = bub(cv, y, "aww thank you!", False, appear(lt, 0.8))
    sep(cv, y + 40, "TODAY")
    bub(cv, y + 80, "new phone who dis?", False, appear(lt, 1.3))

def ins_b(cv, lt):
    chat_header(cv, "Emily", "ffb3c6")
    sep(cv, -280, "1 YEAR AGO")
    y = bub(cv, -230, "I miss you!!", True, appear(lt, 0.2), hl=0.5 < lt < S(11) - INS_B[0])
    y = bub(cv, y, "Biscuit misses you too!", False, appear(lt, 0.5))
    if lt > 0.8:
        y2 = dog_pic(cv, -206, y)
        if lt > S(11) - INS_B[0] + 0.3: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-216, y - 10, 44, y2 - 6), 28, 28), P(C("e8262a"), stroke=7))
        y = y2
    bub(cv, y, "Give him a hug for me", True, appear(lt, 1.2))

def ins_c(cv, lt):
    chat_header(cv, "My Sunshine", "ffe9a8", sun_icon)
    sep(cv, -280, "3 YEARS AGO")
    y = bub(cv, -230, "Good morning, my sunshine!", True, appear(lt, 0.2), hl=lt > 0.8)
    y = bub(cv, y, "Good morning! Did you eat?", False, appear(lt, 0.5))
    y = bub(cv, y, "Not yet", True, appear(lt, 0.8))
    bub(cv, y, "EAT SOMETHING!!!", False, appear(lt, 1.1))

def ins_d(cv, lt):
    def me_icon(cv, x, y):
        cv.drawCircle(x, y + 2, 18, P(C("ffffff"))); cv.drawCircle(x, y + 2, 18, P(INK, stroke=3))
        for (x0, x1) in ((-6, -14), (0, 2), (6, 14)): cv.drawLine(x + x0, y - 14, x + x1, y - 26, P(INK, stroke=3))
    chat_header(cv, "Daniel (You)", "8fd3ff", me_icon)
    sep(cv, -280, "6 MONTHS AGO", hot=True)
    y = bub(cv, -230, "Don't forget to buy Sophia flowers!", True, appear(lt, 0.3), hl=lt > 1.2)
    text(cv, "Read", 206, y + 6, 20, C("999999"), tf=TF_B, align="r")
    if lt > 1.6:
        k = ease_out_back(min(1, (lt - 1.6) * 4))
        cv.save(); cv.translate(0, y + 120); cv.rotate(-8); cv.scale(k, k)
        chip(cv, 0, 0, "STATUS: NOT DONE", col="e8262a", fg="ffffff", size=34); cv.restore()

# ---------------------------------------------------------------- HUD: case file
SUSPECTS = [("JESSICA", "c2a0ff", S(0) + 0.3, [(S(4), "2 YRS AGO")]), ("EMILY", "ffb3c6", S(8) + 0.2, [(S(11), "THE DOG?")]),
            ("SUNSHINE", "ffe9a8", S(14) + 0.3, [(E(17), "IN THE SUN?")]), ("FLOWERS", "ff7aa8", S(21) + 0.5, [(S(23), "6 MO. LATE")])]
def hud(cv, t):
    if not (S(0) + 0.2 <= t < BLACK): return
    al = min(1, (t - S(0) - 0.2) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(110, y0, 970, y0 + 110), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("f6ecd2", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "CASE FILE", 180, y0 + 46, 26, C("e8262a", al), tf=TF_BLACK); text(cv, "DANIEL'S", 180, y0 + 76, 22, C("141414", al), tf=TF_BLACK)
    cv.drawLine(250, y0 + 14, 250, y0 + 96, P(C("141414", 0.3 * al), stroke=3))
    for j, (nm, col, t0, notes) in enumerate(SUSPECTS):
        if t < t0: continue
        x = 330 + j * 182; k = ease_out_back(min(1, (t - t0) * 4))
        cv.save(); cv.translate(x, y0 + 40); cv.scale(k, k)
        cv.drawCircle(-52, 0, 22, P(C(col))); cv.drawCircle(-52, 0, 22, P(INK, stroke=3))
        if nm == "SUNSHINE": sun_icon(cv, -52, 0)
        if nm == "FLOWERS":
            for (dx, dy) in ((-8, -4), (8, -4), (0, 8)): cv.drawCircle(-52 + dx, dy, 7, P(C("ffffff")))
        else:
            text(cv, "?", -52, 10, 30, C("141414"), tf=TF_BLACK)
        text(cv, nm, -24, 8, 21, C("141414"), tf=TF_BLACK, align="l")
        note = [n for (a, n) in notes if t >= a]
        if note: text(cv, note[-1], 20, 46, 20, C("e8262a"), tf=TF_BLACK)
        cv.restore()

def delete_dialog(cv, t):
    if not (DELETE <= t < BLACK): return
    lt = t - DELETE; k = ease_out_back(min(1, lt * 4))
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000", 0.35 * min(1, lt * 4))))
    cv.save(); cv.translate(540, 1150); cv.scale(0.85 * k, 0.85 * k)
    r = skia.RRect.MakeRectXY(skia.Rect(-380, -170, 380, 170), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.4), blur=16)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=7))
    text(cv, "DELETE ENTIRE PAST?", 0, -96, 48, C("141414"), tf=TF_BLACK)
    text(cv, "This cannot be undone. (Neither can the flowers.)", 0, -50, 24, C("777777"), tf=TF_B)
    pressed = lt > 0.7
    for (x, lab, col) in ((-170, "CANCEL", "d6dbe4"), (170, "DELETE", "e8262a")):
        s_ = 0.92 if (pressed and lab == "DELETE" and lt < 0.85) else 1.0
        cv.save(); cv.translate(x, 30); cv.scale(s_, s_)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-140, -40, 140, 40), 20, 20), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-140, -40, 140, 40), 20, 20), P(INK, stroke=5))
        text(cv, lab, 0, 13, 36, C("ffffff" if lab == "DELETE" else "141414"), tf=TF_BLACK); cv.restore()
    if pressed:
        p = min(0.97, (lt - 0.85) * 0.6) if lt > 0.85 else 0
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-320, 100, 320, 136), 14, 14), P(C("e6e6ee")))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-320, 100, -320 + 640 * p, 136), 14, 14), P(C("e8262a")))
        text(cv, f"DELETING PAST… {int(p * 100)}%", 0, 128, 24, C("141414"), tf=TF_BLACK)
    cv.restore()

def wilted(cv, t):
    if not (SILENT[0] + 0.2 <= t < S(25)): return
    lt = t - SILENT[0] - 0.2; k = ease_out_back(min(1, lt * 4))
    cv.save(); cv.translate(820, 640); cv.scale(k, k)
    cv.drawCircle(0, 0, 110, P(C("ffffff", 0.9))); cv.drawCircle(0, 0, 110, P(INK, stroke=6))
    droop = min(1, lt * 0.8)
    for j, dx in enumerate((-30, 0, 30)):
        tip = (dx * 1.6 + 40 * droop * (1 if dx >= 0 else -1), -50 + 70 * droop)
        p = skia.Path(); p.moveTo(dx * 0.3, 70); p.quadTo(dx, -10, tip[0], tip[1]); cv.drawPath(p, P(C("6a8a3a"), stroke=6))
        cv.drawCircle(tip[0], tip[1], 18, P(C("c98aa0"))); cv.drawCircle(tip[0], tip[1], 18, P(INK, stroke=3))
    cv.drawPath(poly([(-40, 40), (40, 40), (28, 90), (-28, 90)]), P(C("8fd3ff"))); cv.drawPath(poly([(-40, 40), (40, 40), (28, 90), (-28, 90)]), P(INK, stroke=4))
    cv.restore()

def G_CU(t, z=1.85): return (z, guy_x(t) + 20, 990)
def H_CU(t, z=1.85): return (z, girl_x(t) - 30, 820)
def PUNCH(t, i, z0=1.8, z1=2.5): return (lerp(z0, z1, ss(S(i), S(i) + 0.12, t)), guy_x(t) + 20, 990)
WIDE = (1.0, 540, 1130)
TWO = (1.2, 600, 1030)

def camera(t):
    if t < S(0): return WIDE
    if STARE[0] <= t < S(18): return H_CU(t, lerp(2.0, 2.5, ss(STARE[0], S(18), t)))
    if DRAMA[0] <= t < S(20): return (lerp(1.8, 2.3, ss(DRAMA[0], S(20), t)), girl_x(t) - 80, 900)
    if SILENT[0] <= t < S(24): return G_CU(t, lerp(1.9, 2.3, ss(SILENT[0], S(24), t)))
    if LOOK[0] <= t: return G_CU(t, lerp(2.0, 2.4, ss(LOOK[0], TOTAL, t)))
    shots = [(0, lambda t: TWO), (1, lambda t: PUNCH(t, 1)), (2, H_CU), (3, lambda t: PUNCH(t, 3, 1.9, 2.4)), (4, H_CU), (5, G_CU), (6, H_CU), (7, G_CU),
             (8, H_CU), (9, lambda t: PUNCH(t, 9)), (10, H_CU), (11, G_CU), (12, H_CU), (13, G_CU), (14, H_CU), (15, lambda t: PUNCH(t, 15)), (16, H_CU),
             (17, G_CU), (18, G_CU), (19, lambda t: TWO), (20, G_CU), (21, H_CU), (22, G_CU), (23, H_CU), (24, G_CU), (25, lambda t: H_CU(t, 2.1))]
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
    for a, amt in ((S(3), 12), (S(10), 10), (S(12), 10), (S(14), 8), (S(25), 16)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"JESSICA?": "y"}, 1: {"ANY": "y", "JESSICA.": "y"}, 2: {"BEAUTIFUL.": "b"}, 3: {"WHEN?!": "b"}, 4: {"2": "y", "YEARS": "y"}, 5: {"WEREN'T": "y", "DATING!": "b"},
      6: {"COMPLIMENTING": "y", "GIRLS": "y"}, 7: {"LIFE": "y", "BEFORE": "y"}, 8: {"EMILY?": "y"}, 9: {"PAST.": "y"}, 10: {"MISSED": "b", "HER!": "b"}, 11: {"DOG!": "y"},
      12: {"DOGS!": "b"}, 13: {"POLITE!": "y"}, 14: {"MY": "y", "SUNSHINE\"?": "y"}, 15: {"REMEMBER!": "y"}, 16: {"SUNSHINE?": "b"}, 17: {"SUN!": "y"},
      18: {"BETTER": "y", "HEAD.": "y"}, 19: {"MESSAGE?": "y"}, 20: {"WHAT?": "y"}, 21: {"YOURSELF:": "y", "FLOWERS.\"": "b"}, 22: {"REMINDER!": "y"},
      23: {"6": "b", "MONTHS": "b"}, 24: {"PLANNING": "y", "AHEAD.": "y"}, 25: {"STILL": "y", "HAVEN'T": "b"}, 26: {"DELETE": "b", "PAST.": "y"}}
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


TOP = ["When she reads your old messages…", "\"WHO'S JESSICA?!\""]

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
    M.draw_person(cv, t, guy_state(t), GX, "guy")
    M.draw_person(cv, t, girl_state(t), HX, "girl")
    cv.restore()
    red = STARE[0] <= t < S(18)
    dark = red or DRAMA[0] <= t < S(20) or SILENT[0] <= t < S(24)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("5a0000" if red else "1a1010", 0.7 if dark else 0.35)], [0.5, 1])))
    for i in (1, 3, 9, 15):
        if S(i) <= t < S(i) + 0.08: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.6)))
    draw_top(cv, t)
    hud(cv, t)
    phone_frame(cv, t, INS_A[0], INS_A[1], ins_a, rot=3)
    phone_frame(cv, t, INS_B[0], INS_B[1], ins_b, rot=-3)
    phone_frame(cv, t, INS_C[0], INS_C[1], ins_c, rot=3)
    phone_frame(cv, t, INS_D[0], INS_D[1], ins_d, rot=-2)
    tag(cv, t, S(7) + 0.4, E(7) + 0.3, "HE HAD A LIFE (ALLEGEDLY)", 486, col="3a7bd5", fg="ffffff", size=46)
    tag(cv, t, S(13) + 0.2, E(13) + 0.4, "DANIEL: DOESN'T LIKE DOGS", 486, col="141414", fg="ffffff", size=46)
    tag(cv, t, STARE[0] + 0.1, S(18), "DEADLY STARE: ACTIVATED", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, DRAMA[0] + 0.1, S(20), "…", 486, col="ffffff", fg="141414", size=60)
    tag(cv, t, SILENT[0] + 0.1, S(25), "DAYS WITHOUT FLOWERS: 183", 486, col="e8262a", fg="ffffff", size=46)
    wilted(cv, t)
    delete_dialog(cv, t)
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
