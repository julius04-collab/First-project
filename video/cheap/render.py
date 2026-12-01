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
_s = open(os.path.join(HERE, "..", "mia", "render.py")).read()
def _rep(a, b):
    global _s
    assert a in _s, a; _s = _s.replace(a, b)
_rep('TEE = "7d8494" if friend else "161616"', 'TEE = "7d8494" if friend else ("f4f4f4" if st.get("waiter") else "161616")')
_rep('cv.drawPath(shorts, P(C("4f7fb0")))', 'cv.drawPath(shorts, P(C("26262c" if st.get("waiter") else "4f7fb0")))')
_rep('cv.drawPath(cuff, P(C("6f9fcc")))', 'cv.drawPath(cuff, P(C("3a3a42" if st.get("waiter") else "6f9fcc")))')
_rep('    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n',
     '    if st.get("waiter"):\n'
     '        bc = rot(0, -228)\n'
     '        for k in (-1, 1):\n'
     '            bt = poly([(bc[0], bc[1]), (bc[0] + k * 34, bc[1] - 18), (bc[0] + k * 34, bc[1] + 18)]); cv.drawPath(bt, P(C("141414")))\n'
     '        cv.drawCircle(bc[0], bc[1], 8, P(C("141414")))\n'
     '        for yy in (-170, -110, -50): p_ = rot(0, yy); cv.drawCircle(p_[0], p_[1], 6, P(C("141414")))\n'
     '    shL, shR = rot(-(84 if girl else 94), -224), rot((84 if girl else 94), -224)\n')
MW = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_w", loader=None)); MW.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_s, "mia_w", "exec"), MW.__dict__)

GSEAT, HSEAT, WX = 320.0, 760.0, 975.0
GEXIT, HEXIT = 190.0, 470.0
ENTER = (0.1, 1.6)
SITDOWN = (1.6, 2.2)
MENU = (E(1) + 0.05, E(4))
W_IN = (E(4) + 0.05, S(5) - 0.05)
W_OUT = (E(9) + 0.05, E(9) + 0.85)
FOOD = (E(13) + 0.05, S(14) - 0.05)          # waiter brings food
SHAKE_HEAD = (E(13), E(13) + 0.8)
SNEAK = (E(15) + 0.1, S(16))
BILL = (E(17) + 0.05, S(18) - 0.05)
STARE = (E(22), S(23))
STANDUP = (E(24) + 0.05, E(24) + 0.4)
WALKOUT = (E(24) + 0.35, E(24) + 1.05)
PHONE = (S(25) + 0.35, E(26) + 0.1)
FREEZE = (E(26) + 0.1, S(27))
DRAG = E(29) + 0.05
BLACK = TOTAL - 0.45
REST_L, REST_R = (-30, 175), (30, 175)
ANGRY = (12, 16, 19, 21, 27, 29)

def tf(t):     # frozen time during the freeze-frame
    return FREEZE[0] if FREEZE[0] <= t < FREEZE[1] else t

def sitk(t):   # 1 = standing
    r = 1 - ss(SITDOWN[0], SITDOWN[1], t)
    return max(r, ss(STANDUP[0], STANDUP[1], t))
def guy_x(t):
    x = lerp(-260, GSEAT, ss(ENTER[0] + 0.3, ENTER[1], t))
    x = lerp(x, GEXIT, ss(WALKOUT[0], WALKOUT[1], t))
    if t >= DRAG: x = lerp(GEXIT, 760, ss(DRAG + 0.25, TOTAL + 1.5, t))
    return x
def girl_x(t):
    x = lerp(-200, HSEAT, ss(ENTER[0], ENTER[1], t))
    x = lerp(x, HEXIT, ss(WALKOUT[0], WALKOUT[1], t))
    if t >= DRAG: x = lerp(HEXIT, 1040, ss(DRAG, TOTAL + 1.5, t))
    return x
def waiter_x(t):
    x = 1350
    if W_IN[0] <= t < W_OUT[1]: x = lerp(1350, WX, ss(W_IN[0], W_IN[1], t)) if t < W_OUT[0] else lerp(WX, 1350, ss(W_OUT[0], W_OUT[1], t))
    for a, b in (FOOD, BILL):
        if a - 0.6 <= t < b + 1.4:
            x = lerp(1350, WX, ss(a - 0.6, a + 0.2, t)) if t < b + 0.6 else lerp(WX, 1350, ss(b + 0.6, b + 1.4, t))
    return x

def guy_state(t):
    st = dict(handL=(60, 100), handR=(-60, 100), look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=sitk(t))
    st["blink"] = (t % 3.7) < 0.12
    if t < SITDOWN[1]: st.update(walk=t * 9 if t < ENTER[1] else None, handL=REST_L, handR=REST_R)
    if S(1) <= t < E(1): st.update(handR=(120, -60), eyes="happy", mouth="smile", brows=(18, 18))
    if MENU[0] <= t < MENU[1]: st.update(handL=(110, -40), handR=(-110, -40), look=(0.0, 0.5), mouth="flat")      # reading menu
    if S(2) <= t < E(2): st.update(eyes="wide", brows=(28, 28), mouth="o", sweat=True)
    if S(3) <= t < E(3): st.update(eyes="wide", brows=(20, 20), mouth="flat", sweat=True)
    if S(4) <= t < E(4): st.update(mouth="grin", eyes="n", brows=(16, 16), sweat=True, look=(1.0, 0.0))
    if S(5) <= t < E(9): st.update(look=(1.0, -0.4))
    if S(7) <= t < E(7): st.update(mouth="grin", handR=(150, -60), brows=(18, 18))
    if S(8) <= t < E(8): st.update(look=(1.0, 0.0), eyes="wide", mouth="flat")
    if S(9) <= t < E(9): st.update(look=(1.0, 0.0), mouth="grin", handR=(120, -120), brows=(18, 18))           # fake confident
    for i in (11, 13):
        if S(i) <= t < E(i): st.update(mouth="grin", brows=(18, 18), handR=(120, -60))
    if S(12) <= t < E(12): st.update(eyes="wide", brows=(22, 22), mouth="flat", sweat=True)
    if FOOD[0] <= t < S(14): st.update(look=(0.8, 0.6), mouth="flat", brows=(18, 18))                         # eyes on the food
    if S(14) <= t < E(14): st.update(look=(0.8, 0.6), eyes="n", brows=(18, 18), mouth="o")
    if S(15) <= t < E(15): st.update(mouth="grin", brows=(16, 16), handR=(120, -60), look=(1.0, 0.0))
    if SNEAK[0] <= t < SNEAK[1]:
        k = math.sin(math.pi * ss(SNEAK[0], SNEAK[1] - 0.15, t))
        st.update(lean=26 * k, handR=(lerp(30, 300, k), lerp(100, 40, k)), look=(1.0, -0.2), eyes="n", brows=(-6, 20), mouth="smirk" if k < 0.7 else ("o" if (t * 8) % 1 < 0.5 else "flat"))
    if S(16) <= t < E(16): st.update(eyes="wide", brows=(26, 26), mouth="o", handR=(130, -30), sweat=True)
    if S(17) <= t < E(17): st.update(mouth="grin", brows=(18, 18), handL=(-120, -60), handR=(120, -60))
    if BILL[0] <= t < S(18): st.update(look=(0.6, 0.6), eyes="wide", brows=(22, 22), mouth="flat", sweat=True)
    if S(18) <= t < E(18): st.update(look=(1.0, -0.4), handR=(120, -160), mouth="smile", brows=(16, 16))
    if S(19) <= t < E(19): st.update(eyes="wide", brows=(20, 20), mouth="flat")
    if S(20) <= t < E(20): st.update(mouth="grin", handR=(130, -110), brows=(18, 18))
    if S(21) <= t < E(21): st.update(eyes="wide", brows=(20, 20), mouth="flat", sweat=True)
    if S(22) <= t < E(22): st.update(mouth="grin", handL=(-120, -60), handR=(120, -60), brows=(18, 18))
    if STARE[0] <= t < S(23): st.update(mouth="grin", sweat=True, brows=(16, 16))
    if S(24) <= t < E(24): st.update(eyes="happy", mouth="smile", handL=(-130, -150), handR=(130, -150), brows=(20, 20))
    if STANDUP[0] <= t: st.update(phone=True, handL=(60, -120), handR=REST_R, look=(0.0, 0.5), mouth="smile")
    if WALKOUT[0] <= t < WALKOUT[1]: st["walk"] = t * 9
    if S(25) <= t: st.update(look=(1.0, 0.0), mouth="flat")
    if PHONE[0] <= t: st.update(eyes="wide", brows=(24, 24), mouth="flat", sweat=True)
    if FREEZE[0] <= t < S(27): st.update(eyes="wide", brows=(28, 28), mouth="o", phone=True, sweat=True)
    if S(27) <= t: st.update(phone=False, handL=REST_L)
    if S(28) <= t < E(28): st.update(mouth="grin", handL=(-120, -60), handR=(120, -60), brows=(18, 18), sweat=True)
    if S(29) <= t: st.update(eyes="wide", brows=(26, 26), mouth="o", sweat=True)
    if DRAG <= t: st.update(handR=(200, -40), handL=(-140, -120), lean=-22, look=(-0.6, 0.0))                    # dragged, heels dug in
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=(60, 100), handR=(-60, 100), look=(-1.0, 0.0), brows=(14, 14), mouth="smile", tilt=4, rise=sitk(t), eyes="n")
    st["blink"] = (t % 4.1) < 0.12
    if t < SITDOWN[1]: st.update(walk=t * 9 if t < ENTER[1] else None, handL=REST_L, handR=REST_R, look=(1.0, -0.3), eyes="happy")
    if S(0) <= t < E(0): st.update(eyes="happy", handL=(-120, -150), handR=(120, -150), look=(0.3, -0.6), tilt=8)   # looks around
    if MENU[0] <= t < S(3): st.update(look=(0.0, 0.5), handL=(110, -40), handR=(-110, -40))
    if S(3) <= t < E(3): st.update(look=(-1.0, 0.0), brows=(14, -4), mouth="flat")
    if S(5) <= t < S(7): st.update(look=(1.0, -0.4), eyes="happy")
    if S(6) <= t < E(6): st.update(handR=(130, -80))
    if S(8) <= t < E(8): st.update(look=(-1.0, 0.0), brows=(14, -4), mouth="flat")
    if S(9) <= t < E(9): st.update(look=(-1.0, 0.0), brows=(-6, 10), mouth="flat")
    for i in (10, 12):
        if S(i) <= t < E(i): st.update(brows=(-10, -10), mouth="flat", handR=(-140, -60))
    if S(11) <= t < E(11) or S(13) <= t < E(13): st.update(brows=(-6, 10), mouth="flat")
    if SHAKE_HEAD[0] <= t < SHAKE_HEAD[1]: st.update(eyes="closed", mouth="flat", tilt=10 * math.sin((t - SHAKE_HEAD[0]) * 18))
    if FOOD[0] + 0.5 <= t < S(16): st.update(handR=(-20, 40), look=(-0.4, 0.6), eyes="happy", mouth="smile")      # eating
    if S(14) <= t < E(14): st.update(look=(-1.0, 0.0), eyes="n")
    if SNEAK[0] <= t < SNEAK[1]: st.update(look=(1.0, -0.3), handR=(20, 40), eyes="happy", tilt=10)                # looks away
    if S(16) <= t < E(16): st.update(look=(-1.0, 0.0), eyes="wide", brows=(-22, -22), mouth="o", handR=(-160, -80))
    if S(17) <= t < E(17): st.update(brows=(-10, 10), mouth="flat")
    if S(19) <= t < E(19): st.update(eyes="wide", brows=(-20, -20), mouth="o", handL=(-130, -150), handR=(130, -150))
    if S(20) <= t < S(21): st.update(brows=(-8, 12), mouth="flat")
    if S(21) <= t < E(21): st.update(handR=(-150, -100), brows=(-18, -18), mouth="o")
    if E(21) <= t < STANDUP[0]: st.update(handL=(150, 30), handR=(-150, 30), brows=(-14, -14), mouth="flat")
    if S(23) <= t < E(23): st.update(mouth="smirk", brows=(-6, 12))
    if WALKOUT[0] <= t < WALKOUT[1]: st.update(walk=t * 9, look=(-1.0, 0.0), handL=REST_L, handR=REST_R)
    if S(25) <= t < S(27): st.update(look=(-1.0, 0.3), handL=REST_L, handR=(-160, -60), brows=(14, 14), mouth="flat", lean=-8)
    if S(26) <= t < E(26): st.update(eyes="n", brows=(-6, 14), mouth="flat")
    if S(27) <= t < E(27): st.update(eyes="wide", brows=(-24, -24), mouth="o", handL=(-130, -150), handR=(130, -150), lean=0)
    if E(27) <= t < S(29): st.update(handL=(150, 30), handR=(-150, 30), brows=(-18, -18), mouth="flat", lean=0)
    if S(29) <= t: st.update(eyes="wide", brows=(-24, -24), mouth="o", handL=(-200, -40), handR=REST_R, lean=0)
    if DRAG <= t: st.update(walk=t * 11, look=(1.0, 0.0), handL=(-200, -40), lean=8, mouth="flat", brows=(-18, -18))
    st["amp"] = amp("H", t)
    return st

def waiter_state(t):
    st = dict(handL=(60, 60), handR=(-60, 60), look=(-1.0, 0.0), brows=(12, 12), mouth="smile", tilt=0, rise=1.0, eyes="n", waiter=True, grass=None)
    st["blink"] = (t % 3.3) < 0.12
    x = waiter_x(t)
    if 1000 < x < 1340: st["walk"] = t * 9
    if S(5) <= t < E(5): st.update(handR=(40, -150), look=(-1.0, -0.2))              # notepad pose
    if S(7) <= t < E(8): st.update(eyes="n", brows=(20, 4), mouth="flat")             # judging the water order
    if FOOD[0] - 0.6 <= t < FOOD[1] + 0.6 or BILL[0] - 0.6 <= t < BILL[1] + 0.6: st.update(handR=(-120, -40), handL=(-30, 175))
    if S(18) <= t < E(19): st.update(eyes="n", brows=(20, 4), mouth="flat")
    st["amp"] = amp("W", t)
    return st

def hands_world(x, st, girl):
    hip = M.SEAT - 18 - 200 * st["rise"] - st.get("bob", 0)
    sh = 84 if girl else 94
    return (x - sh + st["handL"][0], hip - 224 + st["handL"][1]), (x + sh + st["handR"][0], hip - 224 + st["handR"][1])

# ---------------------------------------------------------------- set
def draw_restaurant(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, 1420), P(0, shader=lin(0, 0, 0, 1420, [C("4a1c2a"), C("6b2a3b")])))
    for i in range(9): cv.drawRect(skia.Rect(i * 130 + 40, 0, i * 130 + 46, 1040), P(C("5a2232")))
    cv.drawRect(skia.Rect(0, 1040, W, 1420), P(C("3b2219"))); cv.drawRect(skia.Rect(0, 1030, W, 1050), P(C("8a5a3a")))
    for i in range(8): cv.drawRect(skia.Rect(30 + i * 135, 1090, 130 + i * 135, 1380), P(C("4a2b20"), stroke=5))
    # window: night city
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(80, 290, 470, 800), 10, 10), P(C("2b1a14")))
    cv.drawRect(skia.Rect(100, 310, 450, 780), P(0, shader=lin(0, 310, 0, 780, [C("0e1230"), C("2a2f63")])))
    for j, (bx, bw, bh) in enumerate(((110, 60, 260), (180, 70, 330), (260, 50, 220), (320, 80, 360), (410, 40, 250))):
        cv.drawRect(skia.Rect(bx, 780 - bh, bx + bw, 780), P(C("161a3a")))
        for wy in range(int(780 - bh + 16), 770, 34):
            for wx_ in range(bx + 8, bx + bw - 10, 18):
                if (wx_ * 7 + wy * 3 + j) % 5 < 3: cv.drawRect(skia.Rect(wx_, wy, wx_ + 8, wy + 12), P(C("ffd77a", 0.8)))
    cv.drawCircle(380, 380, 26, P(C("fff2c4")))
    cv.drawLine(275, 310, 275, 780, P(C("2b1a14"), stroke=10)); cv.drawLine(100, 545, 450, 545, P(C("2b1a14"), stroke=10))
    for (x0, x1) in ((50, 130), (420, 500)):
        cp = poly([(x0, 260), (x1, 260), (x1 - 10, 860), (x0 + 10, 860)]); cv.drawPath(cp, P(C("a3243a"))); cv.drawPath(cp, P(INK, stroke=5))
    cv.drawRect(skia.Rect(40, 250, 510, 274), P(C("c9a24a"))); cv.drawRect(skia.Rect(40, 250, 510, 274), P(INK, stroke=4))
    # painting
    cv.drawRect(skia.Rect(640, 380, 880, 580), P(C("c9a24a"))); cv.drawRect(skia.Rect(656, 396, 864, 564), P(C("f0e2c4")))
    cv.drawCircle(720, 470, 40, P(C("e8762a"))); cv.drawPath(poly([(656, 564), (760, 450), (864, 564)]), P(C("3a6b55")))
    cv.drawRect(skia.Rect(640, 380, 880, 580), P(INK, stroke=6))
    # sconces
    for x in (590, 935):
        cv.drawCircle(x, 640, 120, P(C("ffcf7a", 0.18), blur=40))
        cv.drawPath(poly([(x - 26, 620), (x + 26, 620), (x + 16, 670), (x - 16, 670)]), P(C("f7d58a"))); cv.drawPath(poly([(x - 26, 620), (x + 26, 620), (x + 16, 670), (x - 16, 670)]), P(INK, stroke=4))
    # pendant lamp over table
    cv.drawLine(540, 0, 540, 600, P(INK, stroke=5))
    cv.drawCircle(540, 760, 380, P(C("ffcf7a", 0.16), blur=80))
    lp = poly([(470, 640), (610, 640), (575, 590), (505, 590)]); cv.drawPath(lp, P(C("2f6b5a"))); cv.drawPath(lp, P(INK, stroke=5))
    cv.drawOval(skia.Rect(500, 630, 580, 660), P(C("fff0b0")))
    # plant
    cv.drawPath(poly([(960, 1290), (1060, 1290), (1045, 1420), (975, 1420)]), P(C("8a5a3a"))); cv.drawPath(poly([(960, 1290), (1060, 1290), (1045, 1420), (975, 1420)]), P(INK, stroke=5))
    for a in (-40, -15, 10, 35):
        cv.save(); cv.translate(1010, 1290); cv.rotate(a); cv.drawOval(skia.Rect(-22, -170, 22, 0), P(C("3fa65a"))); cv.drawOval(skia.Rect(-22, -170, 22, 0), P(INK, stroke=4)); cv.restore()
    # floor
    cv.drawRect(skia.Rect(0, 1420, W, H), P(C("3a241a")))
    for i in range(8): cv.drawLine(0, 1460 + i * 64, W, 1460 + i * 64, P(C("2c1a12"), stroke=4))

def draw_chair(cv, x, flip):
    wood = C("6b3f25")
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 120, 980, x + 120, 1350), 30, 30), P(wood)); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 120, 980, x + 120, 1350), 30, 30), P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 92, 1010, x + 92, 1330), 22, 22), P(C("9c2b3e"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 92, 1010, x + 92, 1330), 22, 22), P(INK, stroke=4))
    for dx in (-110, 96): cv.drawRect(skia.Rect(x + dx, 1350, x + dx + 16, 1600), P(wood)); cv.drawRect(skia.Rect(x + dx, 1350, x + dx + 16, 1600), P(INK, stroke=4))

def draw_table(cv, t):
    cv.drawOval(skia.Rect(320, 1570, 760, 1630), P(C("000000", 0.3), blur=12))
    cloth = poly([(330, 1262), (750, 1262), (790, 1560), (290, 1560)]); cv.drawPath(cloth, P(C("f6f1e7"))); cv.drawPath(cloth, P(INK, stroke=6))
    for x in (390, 470, 540, 610, 690): cv.drawLine(x, 1290, x + (x - 540) * 0.25, 1555, P(C("e2d9c6"), stroke=4))
    cv.drawOval(skia.Rect(320, 1230, 760, 1295), P(C("ffffff"))); cv.drawOval(skia.Rect(320, 1230, 760, 1295), P(INK, stroke=6))
    # candle + rose
    cv.drawRect(skia.Rect(528, 1180, 552, 1262), P(C("fff4dc"))); cv.drawRect(skia.Rect(528, 1180, 552, 1262), P(INK, stroke=4))
    fl = 1 + 0.12 * math.sin(t * 23) + 0.08 * math.sin(t * 37)
    cv.drawCircle(540, 1160, 50, P(C("ffcf6a", 0.35), blur=18))
    fp = skia.Path(); fp.moveTo(540, 1176); fp.cubicTo(522, 1160, 532, 1146 - 10 * fl, 540, 1130 - 12 * fl); fp.cubicTo(548, 1146 - 10 * fl, 558, 1160, 540, 1176)
    cv.drawPath(fp, P(C("ffb43a"))); cv.drawPath(fp, P(INK, stroke=3))

def water(cv, x, y):
    g = poly([(x - 22, y - 70), (x + 22, y - 70), (x + 17, y), (x - 17, y)]); cv.drawPath(g, P(C("dff3ff", 0.9))); cv.drawPath(g, P(INK, stroke=4))
    cv.drawRect(skia.Rect(x - 19, y - 52, x + 19, y - 2), P(C("8fd3ff", 0.6)))
def lemonade(cv, x, y):
    g = poly([(x - 22, y - 80), (x + 22, y - 80), (x + 17, y), (x - 17, y)]); cv.drawPath(g, P(C("fff2a0"))); cv.drawPath(g, P(INK, stroke=4))
    cv.drawCircle(x + 18, y - 80, 14, P(C("ffe14a"))); cv.drawCircle(x + 18, y - 80, 14, P(INK, stroke=3)); cv.drawLine(x - 6, y - 70, x + 4, y - 110, P(C("e8262a"), stroke=6))
def pasta(cv, x, y, eaten=0.0):
    cv.drawOval(skia.Rect(x - 70, y - 22, x + 70, y + 14), P(C("ffffff"))); cv.drawOval(skia.Rect(x - 70, y - 22, x + 70, y + 14), P(INK, stroke=4))
    r = 44 * (1 - 0.35 * eaten)
    cv.drawOval(skia.Rect(x - r, y - 30, x + r, y + 2), P(C("f2c45a"))); cv.drawOval(skia.Rect(x - r, y - 30, x + r, y + 2), P(INK, stroke=3))
    for j in range(5): cv.drawLine(x - r + 10 + j * r * 0.4, y - 22, x - r + 22 + j * r * 0.4, y - 8, P(C("d69a2a"), stroke=3))
    cv.drawCircle(x, y - 22, 9, P(C("d6402a")))
def fork(cv, x, y, ang=-30, full=False):
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    cv.drawLine(0, 0, 0, -70, P(C("9aa0aa"), stroke=7))
    for dx in (-8, 0, 8): cv.drawLine(dx, -70, dx, -92, P(C("9aa0aa"), stroke=4))
    if full: cv.drawOval(skia.Rect(-20, -112, 20, -84), P(C("f2c45a"))); cv.drawOval(skia.Rect(-20, -112, 20, -84), P(INK, stroke=3))
    cv.restore()
def menu_card(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    m = skia.RRect.MakeRectXY(skia.Rect(-110, -80, 110, 80), 10, 10); cv.drawRRect(m, P(C("7a1e2e"))); cv.drawRRect(m, P(INK, stroke=5))
    text(cv, "MENU", 0, 12, 40, C("e8c870"), tf=TF_BLACK); cv.restore()
def bill_folder(cv, x, y):
    b = skia.RRect.MakeRectXY(skia.Rect(x - 60, y - 24, x + 60, y + 10), 6, 6); cv.drawRRect(b, P(C("1d1d24"))); cv.drawRRect(b, P(INK, stroke=4))
    cv.drawRect(skia.Rect(x - 40, y - 40, x + 30, y - 22), P(C("ffffff"))); cv.drawRect(skia.Rect(x - 40, y - 40, x + 30, y - 22), P(INK, stroke=3))

def table_props(cv, t, gs, us, ux):
    if MENU[0] <= t < MENU[1] + 0.2:
        lh, rh = hands_world(ux, us, False); menu_card(cv, (lh[0] + rh[0]) / 2, (lh[1] + rh[1]) / 2 - 30, 0.9)
        menu_card(cv, HSEAT - 10, 1180, 0.75) if t < S(3) else None
    if t >= S(7) + 0.5 and t < STANDUP[0]: water(cv, 440, 1262)
    if FOOD[0] + 0.3 <= t < STANDUP[0]:
        pasta(cv, 650, 1262, ss(S(14), S(17), t)); lemonade(cv, 720, 1262)
    if FOOD[0] - 0.6 <= t < FOOD[0] + 0.3:
        lh, rh = hands_world(waiter_x(t), waiter_state(t), False); pasta(cv, rh[0], rh[1], 0)
    if SNEAK[0] <= t < SNEAK[1]:
        lh, rh = hands_world(ux, us, False); k = math.sin(math.pi * ss(SNEAK[0], SNEAK[1] - 0.15, t))
        fork(cv, rh[0], rh[1], lerp(-20, 30, k), full=t > SNEAK[0] + (SNEAK[1] - SNEAK[0]) * 0.5)
    if BILL[0] + 0.2 <= t < STANDUP[0]: bill_folder(cv, 540, 1278)
    if BILL[0] - 0.6 <= t < BILL[0] + 0.2:
        lh, rh = hands_world(waiter_x(t), waiter_state(t), False); bill_folder(cv, rh[0], rh[1])

# ---------------------------------------------------------------- overlays
def menu_insert(cv, t):
    a0, a1 = E(1) + 0.1, S(2) + 0.2
    if not (a0 <= t < a1): return
    q = ease_out_back(min(1, (t - a0) * 5)); al = min(1, (a1 - t) * 6)
    cv.save(); cv.translate(540, 960); cv.scale(q, q)
    r = skia.RRect.MakeRectXY(skia.Rect(-400, -380, 400, 380), 24, 24)
    cv.drawRRect(r, P(C("000000", 0.4 * al), blur=16)); cv.drawRRect(r, P(C("7a1e2e", al))); cv.drawRRect(r, P(C("e8c870", al), stroke=8))
    text(cv, "MENU", 0, -280, 72, C("e8c870", al), tf=TF_BLACK)
    rows = [("Chicken Pasta", "₦38,000"), ("Grilled Steak", "₦85,000"), ("Lemonade", "₦9,500"), ("Dessert", "₦22,000"), ("Water", "FREE")]
    for j, (n, p) in enumerate(rows):
        y = -160 + j * 100
        text(cv, n, -340 + skia.Font(TF_B, 44).measureText(n) / 2, y, 44, C("fff4dc", al), tf=TF_B)
        col = "7dff9a" if p == "FREE" else "ffd23f"
        text(cv, p, 340 - skia.Font(TF_BLACK, 46).measureText(p) / 2, y, 46, C(col, al), tf=TF_BLACK)
    cv.restore()

def phone_insert(cv, t):
    if not (PHONE[0] <= t < PHONE[1]): return
    q = ease_out_back(min(1, (t - PHONE[0]) * 5)); al = min(1, (PHONE[1] - t) * 8)
    cv.save(); cv.translate(540, 900); cv.scale(q, q)
    ph = skia.RRect.MakeRectXY(skia.Rect(-230, -420, 230, 420), 50, 50)
    cv.drawRRect(ph, P(C("000000", 0.45 * al), blur=18)); cv.drawRRect(ph, P(C("1d1d24", al)))
    sc = skia.RRect.MakeRectXY(skia.Rect(-206, -390, 206, 390), 34, 34); cv.drawRRect(sc, P(C("ffffff", al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-60, -380, 60, -356), 12, 12), P(C("1d1d24", al)))
    cv.drawCircle(0, -220, 70, P(C("23a455", al))); tk = skia.Path(); tk.moveTo(-32, -222); tk.lineTo(-8, -196); tk.lineTo(36, -246); cv.drawPath(tk, P(C("ffffff", al), stroke=16))
    text(cv, "BOOKING CONFIRMED", 0, -100, 34, C("141414", al), tf=TF_BLACK)
    text(cv, "Rosé Garden Bistro", 0, -40, 32, C("7a1e2e", al), tf=TF_B)
    text(cv, "Dinner for two", 0, 30, 40, C("141414", al), tf=TF_B)
    text(cv, "Table 7 • 8:00 PM", 0, 84, 30, C("666666", al), tf=TF_B)
    pf = skia.RRect.MakeRectXY(skia.Rect(-180, 140, 180, 230), 20, 20); cv.drawRRect(pf, P(C("23a455", al)))
    text(cv, "PAID IN FULL ✓" if False else "PAID IN FULL", 0, 202, 46, C("ffffff", al), tf=TF_BLACK)
    text(cv, "Total: ₦155,000", 0, 300, 32, C("141414", al), tf=TF_BLACK)
    cv.restore()

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * sitk(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 1040 - 190 * sitk(t))
def W_CU(t, z=1.85): return (z, waiter_x(t) - 40, 840)
WIDE = (1.0, 560, 1130)
TWO = (1.3, 540, 1060)

def camera(t):
    if t < S(0): return WIDE
    if MENU[0] <= t < S(2) + 0.2: return G_CU(t, 2.0)
    if S(2) + 0.2 <= t < E(2): return (lerp(2.2, 3.2, ss(S(2) + 0.2, S(2) + 0.6, t)), guy_x(t) + 20, 960)   # zoom on his eyes
    if W_IN[0] <= t < S(5): return (1.1, 640, 1080)
    if W_OUT[0] <= t < S(10): return (1.1, 640, 1080)
    if FOOD[0] - 0.6 <= t < S(14): return (1.15, 640, 1080)
    if SNEAK[0] <= t < S(16): return (1.5, 520, 1050)
    if BILL[0] - 0.6 <= t < S(18): return (1.15, 640, 1080)
    if STARE[0] <= t < S(23): return H_CU(t, 2.1)
    if STANDUP[0] <= t < S(25): return (1.1, 420, 1060)
    if PHONE[0] <= t < PHONE[1]: return (1.2, 360, 1000)
    if FREEZE[0] <= t < FREEZE[1]: return G_CU(t, 2.4)
    if DRAG <= t: return (1.2, lerp(380, 820, ss(DRAG, TOTAL, t)), 1050)
    shots = [(0, H_CU), (1, G_CU), (3, H_CU), (4, G_CU), (5, W_CU), (6, H_CU), (7, G_CU), (8, H_CU), (9, G_CU), (10, H_CU), (11, G_CU), (12, H_CU),
             (13, G_CU), (14, H_CU), (15, G_CU), (16, lambda t: H_CU(t, 2.1)), (17, G_CU), (18, G_CU), (19, lambda t: H_CU(t, 2.1)), (20, G_CU), (21, H_CU),
             (22, G_CU), (23, H_CU), (24, G_CU), (25, H_CU), (27, lambda t: H_CU(t, 2.1)), (28, G_CU), (29, lambda t: H_CU(t, 2.1))]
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
    for a, amt in ((S(12), 8), (S(16), 12), (S(19), 12), (S(27), 16), (S(29), 12)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"BEAUTIFUL!": "y"}, 1: {"SPECIAL": "y", "EVENING.": "y"}, 2: {"PRICES": "b", "SPECIAL": "b"}, 3: {"WHAT?": "y"}, 4: {"NOTHING,": "y", "NOTHING.": "y"},
      5: {"ORDER?": "y"}, 6: {"PASTA": "y", "LEMONADE.": "y"}, 7: {"WATER.": "b"}, 8: {"WATER?": "b"}, 9: {"HYDRATED.": "y"}, 10: {"FOOD?": "y"}, 11: {"ATE": "y", "BEFORE": "y"},
      12: {"STARVING!": "b"}, 13: {"HUNGER": "y", "CHANGED.": "y"}, 14: {"TRY": "y"}, 15: {"FINE.": "y"}, 16: {"DANIEL!": "b"}, 17: {"SAFE.": "y"}, 18: {"SEPARATE": "b", "BILLS?": "b"},
      19: {"SEPARATE": "b", "BILLS?!": "b"}, 20: {"FINANCIAL": "y", "INDEPENDENCE": "y"}, 21: {"INVITED": "b"}, 22: {"ENCOURAGING": "y", "INDEPENDENCE.": "y"},
      23: {"SOMEWHERE": "y", "ELSE.": "y"}, 24: {"GREAT": "y", "IDEA!": "y"}, 25: {"THIS?": "y"}, 26: {"PAID": "y", "FULL.": "y"}, 27: {"ALREADY": "b", "PAID?!": "b"},
      28: {"TESTING": "y", "INDEPENDENCE.": "y"}, 29: {"DANIEL!": "b"}, 30: {"DESSERT": "y", "CHEAPER?!": "b"}}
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
            if who in ("G", "H", "W"):
                chip(cv, 540, CAP_Y - 128, {"H": "SOPHIA", "G": "DANIEL", "W": "WAITER"}[who], a=0.95, col="ffd23f" if who == "H" else "ffffff", fg="1a1a1a", size=30)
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


TOP = ["When he tries to save money on a date…", "HE'S SO CHEAP!"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 42)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 60
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 42, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

GRAY = skia.ColorFilters.Matrix([0.33, 0.33, 0.33, 0, 0, 0.33, 0.33, 0.33, 0, 0, 0.33, 0.33, 0.33, 0, 0, 0, 0, 0, 1, 0])

def render_frame(cv, t0):
    frozen = FREEZE[0] <= t0 < FREEZE[1]
    t = tf(t0)
    if frozen:
        lp = skia.Paint(); lp.setColorFilter(GRAY); cv.saveLayer(None, lp)
    z, wx, wy = camera(t0)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    sx, sy = shake(t0)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    draw_restaurant(cv, t)
    draw_chair(cv, GSEAT, False); draw_chair(cv, HSEAT, True)
    us = guy_state(t); ux = guy_x(t); gs = girl_state(t); gx = girl_x(t)
    if gx > -150: M.draw_person(cv, t, gs, gx, "girl")
    if ux > -150: M.draw_person(cv, t, us, ux, "guy")
    if t < STANDUP[0] or t > 1e9: draw_table(cv, t)
    else: draw_table(cv, t)
    table_props(cv, t, gs, us, ux)
    wxx = waiter_x(t)
    if wxx < 1300: MW.draw_person(cv, t, waiter_state(t), wxx, "guy")
    if FOOD[0] - 0.6 <= t < FOOD[0] + 0.3 or BILL[0] - 0.6 <= t < BILL[0] + 0.2: table_props(cv, t, gs, us, ux)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("12060a", 0.4)], [0.6, 1])))
    draw_top(cv, t0)
    menu_insert(cv, t0)
    tag(cv, t, S(7) + 0.5, E(9) + 0.2, "ORDER: 1 GLASS OF WATER", 340, col="3a7bd5", fg="ffffff", size=50)
    tag(cv, t, SNEAK[0] + 0.3, S(16), "*NOT HUNGRY*", 340, col="ffd23f", fg="141414", size=54)
    tag(cv, t, BILL[0] + 0.2, E(19) + 0.2, "BILL: ₦47,500", 340, col="1d1d24", fg="ffffff", size=54)
    tag(cv, t, S(20), E(22) + 0.3, "\"FINANCIAL INDEPENDENCE\"", 340, col="e8262a", fg="ffffff", size=48)
    phone_insert(cv, t0)
    if frozen:
        cv.restore()
        bubble(cv, t0, FREEZE[0], FREEZE[1] + 0.05, "*FROZEN*", 540, 520, col="8fd8ff", fg="141414", size=80, rot=-6)
    if S(27) <= t0 < DRAG: tag(cv, t0, S(27), DRAG, "HE ALREADY PAID", 340, col="23a455", fg="ffffff", size=54)
    draw_caption(cv, t0)
    if t0 >= BLACK: cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000")))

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
