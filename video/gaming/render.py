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
# ---- variant: apron
_s = open(os.path.join(HERE, "..", "mia", "render.py")).read()
def _rep(a, b):
    global _s
    assert a in _s, a; _s = _s.replace(a, b)
_rep('    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n',
     '    if st.get("apron"):\n'
     '        ap = poly([rot(-58, -206), rot(58, -206), rot(66, -120), rot(100, -100), rot(112, 60), rot(-112, 60), rot(-100, -100), rot(-66, -120)])\n'
     '        cv.drawPath(ap, P(C("ffffff"))); cv.save(); cv.clipPath(ap)\n'
     '        for gx_ in range(-120, 130, 36):\n'
     '            a_, b_ = rot(gx_, -220), rot(gx_, 70); cv.drawLine(a_[0], a_[1], b_[0], b_[1], P(C("e8434a", 0.55), stroke=16))\n'
     '        for gy_ in range(-206, 70, 36):\n'
     '            a_, b_ = rot(-130, gy_), rot(130, gy_); cv.drawLine(a_[0], a_[1], b_[0], b_[1], P(C("e8434a", 0.55), stroke=16))\n'
     '        cv.restore(); cv.drawPath(ap, P(INK, stroke=6))\n'
     '        pk = poly([rot(-44, -40), rot(44, -40), rot(40, 14), rot(-40, 14)]); cv.drawPath(pk, P(C("ffffff"))); cv.drawPath(pk, P(INK, stroke=4))\n'
     '        for k in (-1, 1):\n'
     '            a_, b_ = rot(k * 56, -204), rot(k * 34, -246); cv.drawLine(a_[0], a_[1], b_[0], b_[1], P(INK, stroke=6))\n'
     '    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n')
_rep('    if st.get("sweat"):\n',
     '    if st.get("soot"):\n'
     '        for (sx_, sy_, sr_) in ((-50, 20, 22), (40, -40, 16), (70, 30, 12)):\n'
     '            cv.drawCircle(sx_, sy_, sr_, P(C("3a3a3a", 0.55 * st["soot"])))\n'
     '    if st.get("sweat"):\n')
_rep('        elif eyes == "wide":\n',
     '        elif eyes == "squint":\n'
     '            cv.drawOval(skia.Rect(ecx - 12, ecy - 6, ecx + 12, ecy + 14), P(INK))\n'
     '            cv.drawLine(ecx - 18, ecy - 6, ecx + 18, ecy - 6, P(INK, stroke=7))\n'
     '        elif eyes == "wide":\n')
_rep('    lx, ly = st.get("look", (0, 0))\n',
     '    if st.get("headset"):\n'
     '        hb = skia.Path(); hb.addArc(skia.Rect(-HEAD_R - 14, -HEAD_R - 16, HEAD_R + 14, HEAD_R + 12), 180, 180)\n'
     '        cv.drawPath(hb, P(INK, stroke=22)); cv.drawPath(hb, P(C("e8434a"), stroke=12))\n'
     '        for k_ in (-1, 1):\n'
     '            er = skia.RRect.MakeRectXY(skia.Rect(k_ * (HEAD_R + 4) - 22, -34, k_ * (HEAD_R + 4) + 22, 34), 14, 14)\n'
     '            cv.drawRRect(er, P(C("2b2b38"))); cv.drawRRect(er, P(INK, stroke=5)); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(k_ * (HEAD_R + 4) - 10, -18, k_ * (HEAD_R + 4) + 10, 18), 6, 6), P(C("3af0ff")))\n'
     '        mp = skia.Path(); mp.moveTo(-(HEAD_R + 4), 20); mp.quadTo(-HEAD_R + 10, 70, -40, 62); cv.drawPath(mp, P(INK, stroke=6))\n'
     '        cv.drawCircle(-38, 62, 8, P(INK))\n'
     '    lx, ly = st.get("look", (0, 0))\n')
MV = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_v", loader=None)); MV.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_s, "mia_v", "exec"), MV.__dict__)
WHITE = C("ffffff")

# ---------------------------------------------------------------- beats
GX, HST, HS = 390.0, 800.0, 690.0
CX0, CX1 = 170, 910
TVR = (220, 520, 860, 880)
ENTER = (0.5, 1.8)
SCREEN = (S(2) + 0.3, E(3) + 0.1)
SHOCK = (E(3) + 0.05, S(4) + 0.3)
CHART = (S(8) + 0.2, E(9) + 0.2)
FLASH = (S(11) + 0.1, E(13) + 0.2)
VS = (S(14), E(15) + 0.2)
LOOKTV = (E(16) + 0.05, S(17))
LEAVE = (S(20), E(20) + 0.4)
PAUSE = E(20) + 0.25
SIT = (S(22) + 0.2, E(22) + 0.7)
VICT = E(24) + 0.35
TAKE = (E(27) + 0.05, S(28) + 0.2)
BLACK = TOTAL - 0.35
ANGRY = (4, 10, 12, 18, 20)

def girl_x(t):
    x = lerp(1350, HST, ss(*ENTER, t))
    x = lerp(x, 1060, ss(LEAVE[0] + 0.3, LEAVE[1] + 0.2, t))                   # heads for the door
    x = lerp(x, HST, ss(PAUSE + 0.05, PAUSE + 0.5, t))                          # ...comes back
    return lerp(x, HS, ss(SIT[0], SIT[1] - 0.3, t))
def girl_rise(t): return 1 - ss(SIT[1] - 0.35, SIT[1], t)
def moving(t): return abs(girl_x(t + 0.03) - girl_x(t - 0.03)) > 2
def game_state(t):
    if t < PAUSE: return "play"
    if t < VICT: return "paused"
    if t < TAKE[1]: return "victory"
    return "sophia"

PADL, PADR = (40, 120), (-40, 120)
def mash(t, amt=6, sp=40):
    return (amt * math.sin(t * sp), amt * math.cos(t * sp * 1.3))
def guy_state(t):
    j = mash(t)
    st = dict(handL=(PADL[0] + j[0], PADL[1] + j[1]), handR=(PADR[0] - j[1], PADR[1] + j[0]), pad=True, look=(0.3, -0.9), brows=(16, 16), mouth="smirk",
              grass="mouth", tilt=0, lean=6, rise=0.0, headset=True, eyes="n")
    st["blink"] = (t % 3.9) < 0.1
    if t < S(2): st.update(eyes="wide", mouth="grin" if (t % 2) < 1 else "smirk", tilt=4 * math.sin(t * 3), lean=8)                     # absorbed
    if S(1) <= t < E(1): st.update(look=(0.3, -0.9), mouth="smirk", brows=(18, 18))
    if S(3) <= t < E(3) + 0.3: st.update(look=(0.8, -0.3), mouth="smirk", brows=(10, 10))
    if S(5) <= t < E(5): st.update(look=(0.8, -0.2), eyes="happy", mouth="smile", tilt=6)
    if S(6) <= t < S(14):
        st.update(look=(0.4, -0.8), brows=(12, 12))
        for i in (7, 9, 11, 13):
            if S(i) <= t < E(i): st.update(look=(0.9, -0.3), mouth="smirk")
        if S(13) <= t < E(13): st.update(eyes="happy", tilt=6)
        if S(10) <= t < E(10) or S(12) <= t < E(12): st.update(brows=(20, 20))
    if S(14) <= t < LOOKTV[0]:
        st.update(look=(0.9, -0.4), brows=(14, 14), mouth="smile")
        if S(15) <= t < E(15): st.update(eyes="happy", mouth="smile")
        if S(16) <= t: st.update(eyes="wide", mouth="flat", brows=(22, 22))
    if LOOKTV[0] <= t < S(18): st.update(look=(0.0, -1.0), eyes="wide", mouth="flat", brows=(4, 22))
    if S(17) <= t < E(17): st.update(look=(0.9, -0.4), mouth="o")
    if S(18) <= t < E(18) + 0.2: st.update(eyes="wide", mouth="o", brows=(24, 24), look=(0.9, -0.3), sweat=True)
    if S(19) <= t < PAUSE: st.update(look=(0.0, -1.0), eyes="wide", mouth="grin", brows=(20, 20), sweat=True, handL=(PADL[0] + 2 * j[0], PADL[1] + 2 * j[1]))
    if S(20) <= t < PAUSE: st.update(look=(1.0, -0.2), mouth="o", brows=(26, 26))
    if PAUSE <= t < VICT:
        st.update(handL=(-60, -10), handR=(-20, 150), pad=False, look=(1.0, -0.3), eyes="n", mouth="smile", brows=(14, 14), lean=0)                  # pad set down
        if S(21) <= t < E(21): st.update(handL=(-150, -110), mouth="grin")
        if SIT[0] <= t: st.update(handL=(40, 120), handR=(120, 60), look=(1.0, 0.0), mouth="smile", eyes="happy")
        if S(23) <= t: st.update(eyes="n", brows=(10, 10))
        if S(24) <= t: st.update(eyes="happy", mouth="smile")
    if VICT <= t < TAKE[0]:
        k = ss(VICT, VICT + 0.25, t)
        jj = mash(t, 16, 60)
        st.update(pad=k > 0.5, handL=(PADL[0] + jj[0], PADL[1] + jj[1]), handR=(PADR[0] - jj[1], PADR[1] + jj[0]), look=(0.0, -1.0), eyes="wide", mouth="grin", brows=(24, 24), lean=10, frantic=True)
        if S(25) <= t < E(25): st.update(mouth="o")
        if S(26) <= t: st.update(look=(1.0, 0.0), mouth="flat", sweat=True, frantic=t < S(26) + 0.3)
        if S(27) <= t < E(27): st.update(mouth="grin", brows=(26, 26), frantic=True)
    if TAKE[0] <= t:
        k = ss(TAKE[0], TAKE[0] + 0.4, t)
        st.update(pad=False, handL=lerp2(PADL, (120, 80), k), handR=lerp2(PADR, (140, 40), k), look=(1.0, 0.0), eyes="wide", mouth="o", brows=(24, 24), lean=0, sweat=True)
        if S(28) + 0.5 <= t: st.update(handL=(-120, -190), handR=(120, -190), mouth="o", look=(0.8, -0.4))         # hands on head
        if S(29) <= t: st.update(handL=(150, -40), handR=(160, -80), look=(1.0, -0.2), eyes="wide", mouth="o", brows=(28, 28), tilt=-6)   # begging
        if E(29) <= t: st.update(look=(0.0, 0.0), handL=(-120, -190), handR=(120, -190), tilt=4)                     # terrified, to camera
    st["amp"] = amp("G", t)
    return st

FOLD_L, FOLD_R = (150, 60), (-150, 60)
def girl_state(t):
    st = dict(handL=(60, 150), handR=(-60, 120), look=(-1.0, 0.0), brows=(10, 10), mouth="flat", tilt=0, rise=girl_rise(t), phone=True, eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if moving(t): st["walk"] = t * 9
    if t < S(2): st.update(handR=(-80, -40), brows=(-6, 12), tilt=-4)
    if S(2) <= t < SCREEN[1]: st.update(handR=(-170, -90), brows=(-10, 14), eyes="n", tilt=-6)
    if SHOCK[0] <= t < E(4) + 0.2: st.update(eyes="wide", mouth="o", brows=(-26, -26), handR=(-80, -40), handL=(120, -120), tilt=0, blink=False)
    if E(4) + 0.2 <= t < S(14):
        st.update(eyes="squint", brows=(-18, -10), mouth="flat", handR=(-60, 120))
        if S(6) <= t < E(6): st.update(handR=(-170, -50), brows=(-10, 14), eyes="n")
        if S(8) <= t < E(8): st.update(handL=(120, -60), brows=(-6, 16), eyes="n", tilt=-8)
        if S(10) <= t < E(10): st.update(handR=(-180, -60), eyes="n", mouth="o", brows=(-26, -26))
        if S(12) <= t < E(12): st.update(handR=(-180, -70), eyes="wide", mouth="o", brows=(-28, -28), tilt=-6)
    if S(13) <= t < S(17):
        st.update(phone=False, handL=FOLD_L, handR=FOLD_R, eyes="squint", brows=(-20, -20), mouth="flat")       # arms folded
        if S(14) <= t < E(14): st.update(brows=(-14, 12), tilt=-8)
        if S(16) <= t: st.update(eyes="n", brows=(-24, -24))
    if S(17) <= t < LEAVE[0]: st.update(phone=False, handL=FOLD_L, handR=FOLD_R, eyes="n", brows=(-24, -24), mouth="flat")
    if S(18) <= t < E(18) + 0.2: st.update(handR=(-180, -60), mouth="o", brows=(-30, -30), handL=(60, 150))
    if LEAVE[0] <= t < PAUSE + 0.5: st.update(phone=False, handL=FOLD_L, handR=FOLD_R, eyes="n", brows=(-24, -10), mouth="o" if t < E(20) else "flat", look=(1.0, 0.0) if t > LEAVE[0] + 0.3 else (-1.0, 0))
    if PAUSE + 0.5 <= t < VICT:
        st.update(phone=False, handL=(60, 150), handR=(-60, 150), eyes="n", brows=(4, 12), mouth="smirk")
        if S(22) <= t: st.update(eyes="happy", mouth="smile", brows=(14, 14), tilt=8)
        if SIT[1] <= t: st.update(handL=(-60, 60), handR=(-120, 20), look=(-1.0, 0.0), heart_eyes=True)          # cuddles up
        if S(23) <= t < E(23): st.update(eyes="happy", mouth="smile")
    if VICT <= t < TAKE[0]:
        st.update(phone=False, handL=(60, 60), handR=(-60, 60), eyes="n", look=(-1.0, 0.0), mouth="flat", brows=(4, 4))
        if S(25) <= t: st.update(eyes="squint", brows=(-28, -28))
        if S(26) - 0.6 <= t < S(27): st.update(tilt=lerp(0, -8, ss(S(26) - 0.6, S(26), t)))
    if TAKE[0] <= t:
        k = ss(TAKE[0], TAKE[0] + 0.4, t)
        st.update(phone=False, handL=lerp2((-60, 60), (40, 120), k), handR=lerp2((-120, 20), (-40, 120), k), pad=k > 0.6, eyes="squint", mouth="smirk", brows=(-20, -20), look=(-1.0, 0.0))
        if S(28) <= t: st.update(look=(-0.2, -1.0), eyes="n", mouth="grin", brows=(-14, -14), tilt=4)
        if S(29) <= t: st.update(look=(-0.2, -1.0), eyes="happy", mouth="grin", brows=(14, 14), tilt=-4)
    st["amp"] = amp("H", t)
    return st

# ---------------------------------------------------------------- set (night gaming den)
def led(t, ph=0):
    h = (t * 0.15 + ph) % 1
    cols = [(255, 60, 120), (140, 80, 255), (40, 200, 255), (60, 255, 160)]
    i = int(h * 4); f = h * 4 - i; a, b = cols[i % 4], cols[(i + 1) % 4]
    return "%02x%02x%02x" % tuple(int(lerp(a[k], b[k], f)) for k in range(3))

def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1590), P(C("1d2240")))
    for x in range(0, W, 120): cv.drawRect(skia.Rect(x, 0, x + 60, 1590), P(C("212748")))
    cv.drawRect(skia.Rect(0, 440, W, 452), P(C(led(t))))                         # LED strip
    cv.drawRect(skia.Rect(0, 400, W, 500), P(C(led(t), 0.25), blur=30))
    cv.drawRect(skia.Rect(TVR[0] - 40, TVR[1] - 40, TVR[2] + 40, TVR[3] + 40), P(C(led(t, 0.3), 0.45), blur=40))    # bias light
    # shelves with figurines + posters
    for (x, y) in ((30, 560), (930, 560)):
        cv.drawRect(skia.Rect(x, y, x + 120, y + 14), P(C("3a3f60"))); cv.drawRect(skia.Rect(x, y, x + 120, y + 14), P(INK, stroke=4))
        cv.drawCircle(x + 30, y - 24, 22, P(C("ffcf3f"))); cv.drawCircle(x + 30, y - 24, 22, P(INK, stroke=4))
        cv.drawRect(skia.Rect(x + 66, y - 60, x + 100, y), P(C("e8434a"))); cv.drawRect(skia.Rect(x + 66, y - 60, x + 100, y), P(INK, stroke=4))
    for (x, y, col, lab) in ((40, 700, "6c4bd8", "GG"), (940, 700, "23a455", "1UP")):
        cv.drawRect(skia.Rect(x, y, x + 110, y + 150), P(C(col))); cv.drawRect(skia.Rect(x, y, x + 110, y + 150), P(INK, stroke=5))
        text(cv, lab, x + 55, y + 95, 44, C("ffffff"), tf=TF_BLACK)
    # TV
    x0, y0, x1, y1 = TVR
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 16, y0 - 16, x1 + 16, y1 + 16), 18, 18), P(C("101014"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 16, y0 - 16, x1 + 16, y1 + 16), 18, 18), P(INK, stroke=6))
    cv.save(); cv.clipRect(skia.Rect(x0, y0, x1, y1)); game(cv, t, x0, y0, x1, y1); cv.restore()
    # floor + rug
    cv.drawRect(skia.Rect(0, 1590, W, H), P(C("2a2a3a")))
    cv.drawOval(skia.Rect(60, 1650, 1020, 1890), P(C("3a2d66"))); cv.drawOval(skia.Rect(60, 1650, 1020, 1890), P(INK, stroke=6))
    # snacks + cans on the floor
    for (x, col) in ((960, "e8434a"), (1000, "3af0ff")):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1560, x + 30, 1620), 6, 6), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1560, x + 30, 1620), 6, 6), P(INK, stroke=4))

def game(cv, t, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    gs = game_state(t)
    cv.drawRect(skia.Rect(x0, y0, x1, y1), P(0, shader=lin(0, y0, 0, y1, [C("0b0b2a"), C("2a1050")])))
    for j in range(40):
        sx = x0 + (j * 97) % w; sy = y0 + ((j * 53) + (t * 160 * (1 + j % 3) if gs != "paused" else PAUSE * 160 * (1 + j % 3))) % h
        cv.drawCircle(sx, sy, 2 + j % 2, P(C("ffffff", 0.7)))
    tt = t if gs != "paused" else PAUSE
    # enemies
    if gs in ("play", "paused"):
        for j in range(4):
            ex = x0 + w * (0.2 + 0.2 * j) + 30 * math.sin(tt * 2 + j); ey = y0 + 60 + 30 * math.sin(tt * 3 + j * 2)
            cv.drawPath(poly([(ex - 26, ey - 14), (ex + 26, ey - 14), (ex, ey + 22)]), P(C("ff4f7b"))); cv.drawPath(poly([(ex - 26, ey - 14), (ex + 26, ey - 14), (ex, ey + 22)]), P(C("ffffff"), stroke=2))
        # boss with hp bar
        bx = x0 + w / 2 + 120 * math.sin(tt * 0.8); by = y0 + 150
        cv.drawOval(skia.Rect(bx - 70, by - 34, bx + 70, by + 34), P(C("8a3aff"))); cv.drawOval(skia.Rect(bx - 70, by - 34, bx + 70, by + 34), P(C("ffffff"), stroke=3))
        cv.drawCircle(bx, by, 14, P(C("ff2a2a")))
        hp = clamp(1 - tt / max(1, PAUSE) * 0.97)
        cv.drawRect(skia.Rect(x0 + 120, y0 + 18, x1 - 120, y0 + 34), P(C("3a0a0a"))); cv.drawRect(skia.Rect(x0 + 120, y0 + 18, x0 + 120 + (w - 240) * hp, y0 + 34), P(C("ff2a2a")))
        # player ship + lasers
        px = x0 + w / 2 + 180 * math.sin(tt * 1.7) + 40 * math.sin(tt * 7); py = y1 - 60
        for k in range(5):
            ly = py - 40 - ((tt * 900 + k * 70) % (h - 120))
            cv.drawLine(px, ly, px, ly - 24, P(C("3af0ff"), stroke=5))
        cv.drawPath(poly([(px, py - 34), (px + 28, py + 20), (px - 28, py + 20)]), P(C("3af0ff"))); cv.drawPath(poly([(px, py - 34), (px + 28, py + 20), (px - 28, py + 20)]), P(C("ffffff"), stroke=3))
        text(cv, "RANKED · FINAL ROUND", x0 + 14, y1 - 14, 20, C("ffffff", 0.8), tf=TF_BLACK, align="l")
        text(cv, f"SCORE {int(98000 + tt * 1234)}", x1 - 14, y1 - 14, 20, C("ffd23f"), tf=TF_BLACK, align="r")
    if gs == "paused":
        cv.drawRect(skia.Rect(x0, y0, x1, y1), P(C("000000", 0.55)))
        text(cv, "PAUSED", (x0 + x1) / 2, (y0 + y1) / 2 + 30, 96, C("ffffff"), tf=TF_BLACK)
        for k in (-1, 1): cv.drawRect(skia.Rect((x0 + x1) / 2 + k * 30 - 12, y0 + 70, (x0 + x1) / 2 + k * 30 + 12, y0 + 150), P(C("ffffff")))
    if gs == "victory":
        lt = t - VICT
        for j in range(60):
            cx = x0 + (j * 61) % w; cy = y0 + ((j * 37) % 100) + lt * (150 + j % 5 * 40)
            cv.drawRect(skia.Rect(cx, cy % h + y0, cx + 10, cy % h + y0 + 16), P(C(["ffd23f", "ff4f7b", "3af0ff", "6cff8a"][j % 4])))
        k = ease_out_back(min(1, lt / 0.4), 2.2)
        cv.save(); cv.translate((x0 + x1) / 2, (y0 + y1) / 2); cv.scale(k, k)
        text(cv, "VICTORY!", 0, 30, 120, C("ffd23f"), tf=TF_BLACK, stroke=14, stroke_col=C("8a3aff"))
        text(cv, "+25 RANK POINTS", 0, 100, 34, C("ffffff"), tf=TF_BLACK)
        cv.restore()
    if gs == "sophia":
        lt = t - TAKE[1]
        px = x0 + w / 2 + 260 * math.sin(lt * 5.3) * math.cos(lt * 2.1); py = y1 - 80 - 120 * abs(math.sin(lt * 3))
        cv.save(); cv.translate(px, py); cv.rotate(lt * 400)
        cv.drawPath(poly([(0, -34), (28, 20), (-28, 20)]), P(C("ff9ec4"))); cv.drawPath(poly([(0, -34), (28, 20), (-28, 20)]), P(C("ffffff"), stroke=3))
        cv.restore()
        for j in range(3):
            ex = x0 + w * (0.25 + 0.25 * j); ey = y0 + 200 + 60 * math.sin(lt * 2 + j)
            cv.drawCircle(ex, ey, 30 + 6 * math.sin(lt * 9 + j), P(C("ff8a2a", 0.8)))
        rank = ["DIAMOND", "PLATINUM", "GOLD", "SILVER", "BRONZE"][min(4, int(lt / 0.9))]
        rc = {"DIAMOND": "3af0ff", "PLATINUM": "c9e8ff", "GOLD": "ffd23f", "SILVER": "b8bcc8", "BRONZE": "c97a3a"}[rank]
        text(cv, f"RANK: {rank}", (x0 + x1) / 2, y0 + 70, 52, C(rc), tf=TF_BLACK, stroke=10, stroke_col=C("000000"))
        if int(lt * 3) % 2 == 0: text(cv, "▼ RANK DOWN", (x0 + x1) / 2, y0 + 120, 32, C("ff2a2a"), tf=TF_BLACK)
    # scanline glare
    cv.drawLine(x0 + 30, y0 + 30, x0 + 140, y0 + 10, P(C("ffffff", 0.12), stroke=10))

def draw_couch(cv):
    cv.drawOval(skia.Rect(CX0 - 40, 1590, CX1 + 40, 1660), P(C("000000", 0.35), blur=14))
    r = skia.RRect.MakeRectXY(skia.Rect(CX0, 960, CX1, 1340), 70, 70)
    cv.drawRRect(r, P(C("3a3a4a"))); cv.drawRRect(r, P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 990, (CX0 + CX1) / 2, 1320, P(C("2e2e3c"), stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(C("2e2e3c"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0, 1430, CX1, 1560), 24, 24), P(INK, stroke=7))
    for x in (CX0 - 50, CX1 - 40):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(C("3a3a4a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, 1150, x + 90, 1560), 40, 40), P(INK, stroke=7))
    for x in (CX0 + 20, CX1 - 20): cv.drawRect(skia.Rect(x - 10, 1560, x + 10, 1610), P(C("1a1a20")))

def couch_front(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C("4a4a5c"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    cv.drawLine((CX0 + CX1) / 2, 1340, (CX0 + CX1) / 2, 1430, P(C("2e2e3c"), stroke=5))

def finger_lines(cv, t, x, y):
    for j in range(6):
        a = j * math.pi / 3 + t * 20
        r0, r1 = 50, 80 + 10 * math.sin(t * 50 + j)
        cv.drawLine(x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a), P(C("ffd23f"), stroke=6))

# ---------------------------------------------------------------- inserts
def screen_time(cv, t):
    a0, a1 = SCREEN
    if not (a0 <= t < a1): return
    a = min(1, (t - a0) / 0.15, (a1 - t) / 0.15); k = ease_out_back(min(1, (t - a0) / 0.3), 1.8)
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000", 0.45 * a)))
    cv.save(); cv.translate(540, 1000); cv.rotate(3); cv.scale(k * 0.9, k * 0.9)
    cv.saveLayerAlpha(None, int(255 * a))
    body = skia.RRect.MakeRectXY(skia.Rect(-280, -520, 280, 520), 56, 56)
    cv.drawRRect(body, P(C("000000", 0.4), blur=20)); cv.drawRRect(body, P(C("1c1c24"))); cv.drawRRect(body, P(INK, stroke=8))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-250, -470, 250, 470), 34, 34), P(C("f6f6fa")))
    text(cv, "Screen Time", -210, -390, 44, C("141414"), tf=TF_BLACK, align="l")
    text(cv, "This week", -210, -345, 30, C("8a8a99"), tf=TF_B, align="l")
    days = ["M", "T", "W", "T", "F", "S", "S"]; vals = [5, 6, 4, 7, 6, 8, 6]
    for j, (d, v) in enumerate(zip(days, vals)):
        bx = -200 + j * 62; hgt = v * 30 * min(1, (t - a0) * 3)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx, -40 - hgt, bx + 40, -40), 8, 8), P(C("8a3aff")))
        text(cv, d, bx + 20, 0, 26, C("8a8a99"), tf=TF_B)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-210, 50, 210, 190), 20, 20), P(C("efe8ff")))
    text(cv, "🎮", -170, 140, 50, C("141414"), tf=TF_B, align="l")
    text(cv, "SPACE BLASTER X", -110, 110, 30, C("141414"), tf=TF_BLACK, align="l")
    text(cv, "42 hrs", -110, 160, 40, C("e8262a"), tf=TF_BLACK, align="l")
    text(cv, "Messages (Sophia): 9 min", -210, 260, 28, C("8a8a99"), tf=TF_B, align="l")
    cv.restore(); cv.restore()
    if t > a0 + 0.5: stamp(cv, t, a0 + 0.5, "42 HOURS", 540, 600, size=80, rot=-8)

def chart(cv, t):
    a0, a1 = CHART
    if not (a0 <= t < a1): return
    a, k = pop(t, a0, 0.35); a = min(a, (a1 - t) / 0.15)
    cv.save(); cv.translate(540, 640); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-300, -140, 300, 150), 24, 24)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("fffaf0"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "TIME THIS WEEK", 0, -90, 34, C("141414"), tf=TF_BLACK)
    g = min(1, (t - a0) * 2)
    for j, (lab, v, col) in enumerate((("GAME", 1.0, "8a3aff"), ("SOPHIA", 0.03, "ff6b9d"))):
        y = -30 + j * 90
        text(cv, lab, -270, y + 30, 32, C("141414"), tf=TF_BLACK, align="l")
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-110, y, -110 + 360 * v * g + 8, y + 44), 10, 10), P(C(col))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-110, y, -110 + 360 * v * g + 8, y + 44), 10, 10), P(INK, stroke=4))
        text(cv, "42h" if j == 0 else "0.1h", -110 + 360 * v * g + 50 if j == 0 else -40, y + 34, 28, C("141414"), tf=TF_BLACK)
    cv.restore(); cv.restore()

def flashback(cv, t):
    a0, a1 = FLASH
    if not (a0 <= t < a1): return
    a, k = pop(t, a0, 0.35); a = min(a, (a1 - t) / 0.15)
    cv.save(); cv.translate(540, 760); cv.rotate(-4); cv.scale(k, k); cv.saveLayerAlpha(None, int(255 * a))
    cv.drawRect(skia.Rect(-280, -250, 280, 290), P(C("000000", 0.35), blur=12)); cv.drawRect(skia.Rect(-280, -250, 280, 290), P(C("ffffff"))); cv.drawRect(skia.Rect(-280, -250, 280, 290), P(INK, stroke=5))
    cv.save(); cv.clipRect(skia.Rect(-250, -220, 250, 210))
    cv.drawRect(skia.Rect(-250, -220, 250, 210), P(C("2a2236")))
    cv.drawRect(skia.Rect(-180, -200, 180, -60), P(C("101014"))); text(cv, "♥ MOVIE ♥", 0, -110, 40, C("ff9ec4"), tf=TF_BLACK)
    cv.save(); cv.scale(0.3, 0.3); cv.translate(-540, -1300)
    MV.draw_person(cv, t, dict(handL=(60, 60), handR=(-60, 60), look=(0.0, -1), brows=(10, 10), mouth="smile", eyes="happy", rise=0, amp=0), 700, "girl")
    MV.draw_person(cv, t, dict(handL=PADL, handR=PADR, pad=True, look=(0.3, 0.9), brows=(16, 16), mouth="smirk", grass="mouth", eyes="wide", rise=0, lean=8, amp=0, headset=True), 380, "guy")
    cv.restore()
    cv.drawRect(skia.Rect(-250, -220, 250, 210), P(C("a07a40", 0.22)))
    cv.restore()
    text(cv, "MONDAY · \"MOVIE NIGHT\"", 0, 258, 32, C("141414"), tf=TF_BLACK)
    cv.restore(); cv.restore()

def vs_screen(cv, t):
    a0, a1 = VS
    if not (a0 <= t < a1 - 0.0) or t > S(15): return
    a = min(1, (t - a0) / 0.12, (S(15) - t) / 0.12)
    cv.saveLayerAlpha(None, int(255 * a))
    sl = ease_out_back(min(1, (t - a0) / 0.35), 1.6)
    cv.drawPath(poly([(0, 520), (W * 0.58 * sl, 520), (W * 0.42 * sl, 1400), (0, 1400)]), P(C("ff6b9d")))
    cv.drawPath(poly([(W, 520), (W - W * 0.42 * sl, 520), (W - W * 0.58 * sl, 1400), (W, 1400)]), P(C("8a3aff")))
    cv.save(); cv.translate(270 - 300 * (1 - sl), 980); cv.scale(0.95, 0.95)
    cv.translate(-HST, -800)
    MV.draw_person(cv, t, dict(handL=FOLD_L, handR=FOLD_R, look=(0.6, 0), eyes="squint", brows=(-24, -24), mouth="flat", rise=1.0, amp=0), HST, "girl")
    cv.restore()
    cv.save(); cv.translate(810 + 300 * (1 - sl), 980); cv.scale(2.4, 2.4)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, -26, 62, 26), 24, 24), P(C("2b2b38"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, -26, 62, 26), 24, 24), P(INK, stroke=4))
    cv.drawCircle(-34, 0, 9, P(C("8a8fa0"))); cv.drawCircle(30, -8, 6, P(C("ff5a5a"))); cv.drawCircle(42, 6, 6, P(C("5ab0ff")))
    cv.restore()
    text(cv, "SOPHIA", 230, 1350, 60, C("ffffff"), tf=TF_BLACK, stroke=10, stroke_col=C("000000"))
    text(cv, "THE GAME", 850, 1350, 60, C("ffffff"), tf=TF_BLACK, stroke=10, stroke_col=C("000000"))
    k = 1 + 0.5 * max(0, 1 - (t - a0 - 0.3) * 5) if t > a0 + 0.3 else 0
    if k > 0:
        cv.save(); cv.translate(540, 980); cv.scale(k, k); text(cv, "VS", 0, 50, 170, C("ffd23f"), tf=TF_BLACK, stroke=18, stroke_col=C("000000")); cv.restore()
    cv.restore()

# ---------------------------------------------------------------- HUD
def hud(cv, t):
    if not (S(0) - 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) + 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "GAMING THIS WEEK", 345, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    run = min(t, PAUSE) + max(0, t - VICT) * (t < TAKE[1])
    m = int(run / 1.2)
    text(cv, f"42h {m:02d}m", 345, y0 + 80, 40, C("8a3aff", al), tf=TF_BLACK)
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "SOPHIA'S PATIENCE", 735, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    K = [(0, 0.7), (S(4), 0.4), (S(10), 0.3), (S(12), 0.15), (S(18), 0.05), (PAUSE + 0.3, 0.6), (SIT[1], 0.95), (VICT + 0.3, 0.2), (S(26), 0.02), (S(28), 1.0)]
    lv = K[0][1]
    for (a_, b_), (c_, d_) in zip(K, K[1:] + [(TOTAL + 9, K[-1][1])]):
        if a_ <= t: lv = lerp(b_, d_, ss(c_ - 0.4, c_, t)) if t >= c_ - 0.4 else b_
    bx0, bx1, by0, by1 = 575, 895, y0 + 46, y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
    c2 = "23a455" if lv > 0.6 else ("f39c12" if lv > 0.3 else "e8262a")
    if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
    text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)

# ---------------------------------------------------------------- camera
def G_CU(t, z=1.85): return (z, GX + 40, 1000)
def H_CU(t, z=1.85): return (z, girl_x(t) - 30, 1000 - 200 * girl_rise(t))
TWO = (1.1, 540, 1000)
TVS = (1.55, 540, 740)

def camera(t):
    if t < S(0) + 0.3: return (lerp(1.7, 1.4, ss(0, S(0), t)), 540, 800)                 # open on the game + him
    if SHOCK[0] <= t < S(4) + 0.5: return H_CU(t, lerp(1.9, 3.2, ss(SHOCK[0], SHOCK[0] + 0.25, t)))   # shocked face
    if LOOKTV[0] <= t < S(17): return TVS
    if S(19) <= t < E(19) + 0.1: return (1.4, 540, 820)
    if LEAVE[0] <= t < PAUSE + 0.6: return TWO
    if SIT[0] <= t < S(23): return TWO
    if VICT <= t < min(S(25), VICT + 1.0): return TVS
    if TAKE[0] <= t < S(28): return (1.4, 560, 1060)
    if S(28) <= t < E(29): return (1.25, 560, 900)
    if E(29) <= t: return G_CU(t, lerp(2.0, 2.6, ss(E(29), TOTAL, t)))
    shots = [(0, lambda t: (1.15, 640, 1000)), (1, G_CU), (2, lambda t: TWO), (3, G_CU), (5, lambda t: G_CU(t, 2.0)), (6, H_CU), (7, G_CU), (8, H_CU), (9, G_CU), (10, lambda t: H_CU(t, 2.1)),
             (11, G_CU), (12, lambda t: H_CU(t, 2.2)), (13, lambda t: G_CU(t, 2.0)), (14, lambda t: TWO), (15, G_CU), (16, lambda t: H_CU(t, 2.0)), (17, G_CU), (18, lambda t: H_CU(t, 2.3)),
             (21, G_CU), (22, H_CU), (23, H_CU), (24, G_CU), (25, lambda t: G_CU(t, 2.0)), (26, lambda t: H_CU(t, 2.2)), (27, lambda t: G_CU(t, 2.1)), (28, H_CU), (29, lambda t: G_CU(t, 2.1))]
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
    for a, amt in ((S(4), 18), (S(12), 10), (S(18), 14), (S(20), 10), (VICT, 12), (S(25), 12), (S(29), 10)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"SOMETHING?": "y"}, 1: {"SECOND,": "y", "MATCH.": "y"}, 2: {"42": "b", "HOURS": "b"}, 3: {"NOT": "y", "BAD.": "y"}, 4: {"42": "b", "HOURS?!": "b"},
      5: {"PRODUCTIVE": "y"}, 6: {"TWO": "y", "FULL": "y", "DAYS": "y"}, 7: {"TECHNICALLY,": "y"}, 8: {"WITH": "y", "ME?": "y"}, 9: {"RIGHT": "y", "NOW.": "y"},
      10: {"QUALITY": "b", "TIME!": "b"}, 11: {"MOVIE": "y", "MONDAY.": "y"}, 12: {"DURING": "b", "MOVIE!": "y"}, 13: {"MULTITASKING.": "y"}, 14: {"ME,": "y", "GAME?": "y"},
      15: {"OBVIOUSLY.": "y"}, 16: {"OFF.": "b"}, 17: {"NOW?": "y"}, 18: {"YES!": "b"}, 19: {"WIN!": "y"}, 20: {"LEAVE!": "b"}, 21: {"HAPPY?": "y"}, 22: {"VERY.": "y"},
      23: {"QUALITY": "y", "TIME": "y"}, 24: {"ABSOLUTELY.": "y"}, 25: {"WON?!": "y"}, 26: {"DANIEL…": "b"}, 27: {"MUSCLE": "y", "MEMORY!": "y"}, 28: {"I'M": "y", "PLAYING.": "b"},
      29: {"RANKED": "b", "ACCOUNT!": "b"}}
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


TOP = ["When she wants ONE more picture…", "\"OKAY, ONE MORE!\""]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def stamp(cv, t, t0, label, x, y, col="e8262a", size=60, rot=-10):
    if t < t0: return
    k = 1 + 1.2 * max(0, 1 - (t - t0) * 5)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
    f = skia.Font(TF_BLACK, size); w = f.measureText(label) + 50
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -size * 0.85, w / 2, size * 0.45), 14, 14)
    cv.drawRRect(r, P(C("ffffff", 0.92))); cv.drawRRect(r, P(C(col), stroke=8))
    text(cv, label, 0, 0, size, C(col), tf=TF_BLACK)
    cv.restore()

def render_frame(cv, t):
    z, wx, wy = camera(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_room(cv, t); draw_couch(cv)
    us = guy_state(t); gs = girl_state(t); gx = girl_x(t)
    MV.draw_person(cv, t, us, GX, "guy")
    if gs["rise"] < 0.5: MV.draw_person(cv, t, gs, gx, "girl")
    couch_front(cv)
    if gs["rise"] >= 0.5 and gx < 1300: MV.draw_person(cv, t, gs, gx, "girl")
    if us.get("frantic"):
        hip = MV.SEAT - 18; finger_lines(cv, t, GX + (PADL[0] - 94 + PADR[0] + 94) / 2, hip - 224 + 120)
    if PAUSE + 0.5 <= t < VICT and SIT[1] <= t:
        for j in range(4):
            ph = (t * 0.7 + j / 4) % 1; MV.heart(cv, 540 + 60 * math.sin(j * 2 + t), 900 - 200 * ph, 0.8 * (1 - ph) + 0.2)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("05051a", 0.4)], [0.55, 1])))
    if S(26) - 0.6 <= t < S(27): cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 900, 900, [C("000000", 0), C("100000", 0.6)], [0.35, 1])))
    if S(4) <= t < S(4) + 0.1: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.6)))
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, 0.3, S(1), "RANKED MATCH IN PROGRESS", 486, col="8a3aff", fg="ffffff", size=46)
    screen_time(cv, t)
    if S(4) + 0.1 <= t < E(4) + 0.4: stamp(cv, t, S(4) + 0.1, "42 HOURS?!", 540, 1200, size=96, rot=-8)
    tag(cv, t, S(5) + 0.3, E(5) + 0.4, "\"PRODUCTIVE\"", 486, col="ffd23f", size=52)
    tag(cv, t, S(6) + 0.5, E(6) + 0.3, "42 HOURS = 1.75 DAYS", 486, col="141414", fg="ffffff", size=48)
    chart(cv, t)
    flashback(cv, t)
    vs_screen(cv, t)
    if LOOKTV[0] + 0.1 <= t < S(17) + 0.2: bubble(cv, t, LOOKTV[0] + 0.1, S(17) + 0.2, "BOSS: 1% HP", 540, 1180, col="e8262a", fg="ffffff", size=56, rot=-4)
    tag(cv, t, S(19) + 0.2, E(19) + 0.2, "WIN CHANCE: 99%", 486, col="23a455", fg="ffffff", size=50)
    tag(cv, t, S(20) + 0.2, PAUSE, "SOPHIA: LEAVING", 486, col="e8262a", fg="ffffff", size=50)
    if PAUSE <= t < E(21): bubble(cv, t, PAUSE, E(21), "*PAUSE*", 540, 1180, col="ffffff", size=64, rot=4)
    tag(cv, t, SIT[1], VICT, "QUALITY TIME: ACTIVATED", 486, col="ff6b9d", fg="ffffff", size=48)
    if VICT <= t < E(25) + 0.3: stamp(cv, t, VICT + 0.05, "VICTORY!", 540, 1220, col="8a3aff", size=90, rot=-6)
    tag(cv, t, S(27) + 0.2, TAKE[0] + 0.3, "MUSCLE MEMORY: 100%", 486, col="ffd23f", size=50)
    if TAKE[0] + 0.2 <= t < S(28) + 0.4: bubble(cv, t, TAKE[0] + 0.2, S(28) + 0.4, "CONTROLLER: CONFISCATED", 540, 1220, col="ff6b9d", fg="ffffff", size=46, rot=-5)
    tag(cv, t, S(29) + 0.4, BLACK, "RANK: DIAMOND → BRONZE", 486, col="c97a3a", fg="ffffff", size=48)
    draw_caption(cv, t)
    if t >= BLACK: cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000")))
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

TOP = ["When she checks your gaming time…", "\"42 HOURS?!\""]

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
