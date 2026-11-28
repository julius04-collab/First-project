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
_src = open(os.path.join(HERE, "..", "mia", "render.py")).read().replace('C("ffcf3f")', 'C("8e44ad")').replace('C("2a1a14")', 'C("141414")')
MW = importlib.util.module_from_spec(importlib.util.spec_from_loader("mia_w", loader=None)); MW.__dict__["__file__"] = os.path.join(HERE, "..", "mia", "render.py")
exec(compile(_src, "mia_w", "exec"), MW.__dict__)

GX, HX = 330.0, 770.0
ENTER = (0.1, 1.6)
STOPCHEW = (E(2), S(3))
SNACKS_DOWN = E(18) + 0.1
LEAN = S(21)
DROP = (E(25), S(26))
GRAB = E(27) + 0.05
RUN0 = GRAB + 0.3
BLACK = TOTAL - 0.25
ANGRY = (10, 17, 18, 27)
DREAMS = [(S(2) + 0.3, E(4) + 0.5, "cheat"), (S(8), E(8) + 0.4, "hands"), (S(10), E(10) + 0.4, "love"), (S(14) + 1.0, E(16) + 0.5, "flowers")]
HIS_DREAM = (S(23), S(25) + 1.0)
POOF = S(25) + 0.5

def girl_x(t):
    x = lerp(1300, HX, ss(ENTER[0], ENTER[1], t))
    if t >= RUN0 + 0.15: x = max(GX + 100, HX - 500 * (t - RUN0 - 0.15))
    return x
def guy_x(t): return GX if t < RUN0 else GX - 650 * (t - RUN0)
def guy_rise(t): return ss(GRAB, RUN0, t)

REST_L, REST_R = (-30, 175), (30, 175)
UP_L, UP_R = (-120, -190), (120, -190)
CLASP_L, CLASP_R = (60, 60), (-60, 60)
HIPS_L, HIPS_R = (-18, 168), (18, 168)

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=guy_rise(t))
    st["blink"] = (t % 3.7) < 0.12
    if t < SNACKS_DOWN:
        chew = (t % 1.0) < 0.5 and t < STOPCHEW[0]
        st.update(snack=True, handL=(80, 40), handR=(-50, -110) if (t % 2.0) < 0.4 and t < S(2) else (60, 40), mouth="o" if chew else "smile", lean=-6)
        if S(1) <= t < E(1): st.update(eyes="happy" if amp("G", t) < 0.03 else "n", brows=(16, 16), tilt=6)
        if STOPCHEW[0] <= t: st.update(eyes="wide", mouth="o", brows=(22, 22), lean=0)                                   # stops chewing
        if S(3) <= t: st.update(mouth="flat", brows=(16, 6), eyes="n")
        if S(5) <= t < E(5): st.update(handR=(130, -80), mouth="smile", brows=(14, 14))
        if S(7) <= t: st.update(sweat=True, brows=(20, 20), mouth="flat")
        for i in (7, 9, 11, 13, 15, 17):
            if S(i) <= t < E(i): st.update(handR=(140, -90 + 20 * math.sin(t * 8)), mouth="o")
        if S(17) <= t < E(17) + 0.2: st.update(handL=(-130, -170), handR=(130, -170), snack=False, eyes="wide", brows=(-10, -10))
    else:
        st.update(look=(1.0, 0.0), brows=(14, 14), mouth="flat")
        if S(19) <= t < E(19): st.update(handL=(-130, -60), handR=(130, -60), brows=(16, 16))
        if S(20) <= t < LEAN: st.update(look=(0.3, 0.6), brows=(16, 16))
        if LEAN <= t: st.update(lean=6, mouth="smirk", brows=(12, 4), look=(1.0, 0.0))                                 # leans forward
        if S(23) <= t < DROP[0]: st.update(eyes="happy" if amp("G", t) < 0.03 else "n", mouth="smile", handR=(130, -110), lean=2)
        if S(26) <= t < S(27): st.update(mouth="smile", brows=(16, 16), handR=(120, -60), eyes="n")
        if S(27) <= t: st.update(eyes="wide", mouth="o", brows=(22, 22))
    if GRAB <= t:
        st.update(eyes="wide", mouth="o", brows=(24, 24), sweat=True, handL=UP_L, handR=UP_R, look=(-1.0, 0.0), snack=False)
        if RUN0 <= t: st.update(walk=t * 16, lean=-10)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=HIPS_L, handR=HIPS_R, look=(-1.0, 0.0), brows=(-12, -12), mouth="flat", tilt=-4, rise=1.0)
    st["blink"] = (t % 4.1) < 0.12
    if t < ENTER[1]: st["walk"] = t * 9
    if S(0) <= t < S(2): st.update(handL=CLASP_L, handR=CLASP_R, brows=(-10, -10))                                      # unusually serious
    if S(2) <= t < E(2): st.update(handR=(-170, -80), brows=(-20, -20))
    for i in (6, 8, 10, 12, 14, 16, 18):
        if S(i) <= t < E(i): st.update(handR=(-170, -80 + 14 * math.sin(t * 8)), brows=(-20, -20))
    if S(10) <= t < E(10) + 0.2: st.update(handL=(-120, -190 + 10 * math.sin(t * 20)), handR=(120, -190 + 10 * math.cos(t * 20)), mouth="o", tilt=-10)
    if S(18) <= t < E(18) + 0.2: st.update(handL=(-120, -190 + 10 * math.sin(t * 20)), handR=(120, -190 + 10 * math.cos(t * 20)), brows=(-26, -26), mouth="o", tilt=-10)
    if S(19) <= t < S(21): st.update(handL=CLASP_L, handR=CLASP_R, brows=(-14, 10), mouth="smirk", tilt=-8)
    if S(21) <= t < S(24): st.update(handL=CLASP_L, handR=CLASP_R, brows=(4, 12), mouth="flat", tilt=0)
    if S(24) <= t < DROP[0] + 0.3: st.update(mouth="smile", eyes="happy", brows=(14, 14), tilt=8, handL=CLASP_L, handR=CLASP_R)
    if DROP[0] + 0.3 <= t < S(27): st.update(mouth="flat", eyes="n", brows=(-16, -16), tilt=-4, handL=HIPS_L, handR=HIPS_R)   # smile disappears
    if S(27) <= t: st.update(handL=(-120, -195 + 12 * math.sin(t * 22)), handR=(120, -195 + 12 * math.cos(t * 22)), brows=(-28, -28), mouth="o", tilt=-10)
    if GRAB <= t:
        st.update(handR=(30, -230), handL=(-120, -60), pillow=True)
        if RUN0 + 0.15 <= t: st.update(walk=t * 14)
    st["amp"] = amp("H", t)
    return st
def snack(cv, gx, st):
    hip = M.SEAT - 18 - 200 * st["rise"]
    hx, hy = gx - 94 + st["handL"][0], hip - 224 + st["handL"][1]
    cv.save(); cv.translate(hx + 10, hy - 30); cv.rotate(-10)
    bag = poly([(-46, -70), (46, -70), (54, 60), (-54, 60)])
    cv.drawPath(bag, P(C("3a7bd5"))); cv.drawPath(bag, P(INK, stroke=5))
    text(cv, "CHIPS", 0, 6, 26, C("ffd21f"), tf=TF_BLACK)
    cv.restore()
    cv.drawCircle(hx, hy, 16, P(C("ffffff"))); cv.drawCircle(hx, hy, 16, P(INK, stroke=5))

def pillow_shape(cv, x, y, rot):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    r = skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 26, 26)
    cv.drawRRect(r, P(C("7ec8a0"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.restore()

def bouquet(cv, x, y):
    for j in range(3): cv.drawLine(x, y, x - 20 + j * 20, y - 60, P(C("3fa65a"), stroke=6))
    for j, col in enumerate(("e8424a", "ff7aa8", "ffd21f")):
        cx, cy = x - 22 + j * 22, y - 66 - (j % 2) * 10
        for k in range(5): cv.drawCircle(cx + 12 * math.cos(k * 1.256), cy + 12 * math.sin(k * 1.256), 9, P(C(col)))
        cv.drawCircle(cx, cy, 6, P(C("ffffff")))

def cloud_path(cx, cy, w, h):
    p = skia.Path(); p.addOval(skia.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    for k in range(10):
        an = k * 2 * math.pi / 10
        c = skia.Path(); c.addCircle(cx + (w / 2 - 30) * math.cos(an), cy + (h / 2 - 25) * math.sin(an), 70)
        p = skia.Op(p, c, skia.PathOp.kUnion_PathOp)
    return p

def dream_bubble(cv, t):
    kind, win = None, None
    for a0, a1, k in DREAMS:
        if a0 <= t < a1: kind, win = k, (a0, a1)
    mine = HIS_DREAM[0] <= t < HIS_DREAM[1]
    if mine: kind, win = "console", HIS_DREAM
    if not kind: return
    a = min(1, (t - win[0]) / 0.25, (win[1] - t) / 0.2)
    k = ease_out_back(min(1, (t - win[0]) / 0.35), 1.6)
    cx, cy, w, h = 540, 545, 760, 390
    cv.save(); cv.translate(cx, cy); cv.scale(k, k); cv.translate(-cx, -cy)
    path = cloud_path(cx, cy, w, h)
    cv.drawPath(path, P(C("000000", 0.25 * a), blur=14)); cv.drawPath(path, P(C("f4ecff", a))); cv.drawPath(path, P(INK, stroke=6))
    tx = 300 if mine else 780
    for j, (dx, r) in enumerate(((0, 26), (40, 18), (70, 12))):
        cv.drawCircle(tx + (dx if not mine else -dx), cy + h / 2 + 30 + j * 46, r, P(C("f4ecff", a))); cv.drawCircle(tx + (dx if not mine else -dx), cy + h / 2 + 30 + j * 46, r, P(INK, stroke=4))
    cv.save(); cv.clipPath(path, doAntiAlias=True)
    if kind == "console":
        if t < POOF:
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(400, 560, 680, 700), 50, 50), P(C("2b2b38"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(400, 560, 680, 700), 50, 50), P(INK, stroke=6))
            cv.drawCircle(460, 630, 22, P(C("5a5a6a"))); cv.drawCircle(610, 610, 12, P(C("e8424a"))); cv.drawCircle(640, 640, 12, P(C("3a7bd5"))); cv.drawCircle(580, 640, 12, P(C("3ccf5a")))
            text(cv, "NEW!", 540, 735, 46, C("e8262a"), tf=TF_BLACK)
            for j in range(6):
                an = j * 1.05 + t * 2; cv.drawCircle(540 + 200 * math.cos(an), 630 + 110 * math.sin(an), 8, P(C("ffd21f")))
        else:
            q = min(1, (t - POOF) / 0.5)
            for j in range(8):
                an = j * 0.785; cv.drawCircle(540 + 120 * q * math.cos(an), 630 + 80 * q * math.sin(an), 50 * (1 - q) + 10, P(C("c9cbe0", 1 - q)))
            if q > 0.4: text(cv, "GONE", 540, 660, 90, C("8a8f99", min(1, (q - 0.4) * 3)), tf=TF_BLACK)
    else:
        cv.save(); cv.translate(cx, cy + 10); cv.scale(0.36, 0.36); cv.translate(-560, -1140)
        g = dict(handL=(-30, 175), handR=(150, 60), look=(1.0, 0.0), brows=(12, 12), mouth="smile", grass="mouth", rise=1.0, eyes="happy")
        wst = dict(handL=(-150, 60), handR=(18, 168), look=(-1.0, 0.0), brows=(10, 10), mouth="smile", rise=1.0, tilt=-6)
        if kind == "flowers": g.update(handR=(150, -40)); wst.update(handL=(-18, 168))
        M.draw_person(cv, t, g, 400, "guy")
        MW.draw_person(cv, t, wst, 720, "girl")
        text(cv, "?", 720, 800, 170, C("ffffff"), tf=TF_BLACK, stroke=14, stroke_col=INK)
        if kind == "flowers": bouquet(cv, 400 + 94 + 150 + 30, 1127 - 224 - 40)
        if kind in ("love", "cheat"):
            for j in range(4): M.heart(cv, 560 + 140 * math.cos(j * 1.6 + t), 620 - 60 * j % 180, 1.4)
        if kind == "love": text(cv, "I LOVE YOU", 560, 540, 90, C("e8262a"), tf=TF_BLACK, stroke=10, stroke_col=C("ffffff"))
        cv.restore()
    cv.restore()
    cv.restore()

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 10, 805)
WIDE = (1.0, 560, 1130)
TWO = (1.2, 560, 1060)

def camera(t):
    if t < S(1): return WIDE
    if STOPCHEW[0] <= t < S(3): return G_CU(t, 2.2)
    if any(a0 <= t < a1 for a0, a1, k in DREAMS) and not (S(7) <= t < E(7) or S(9) <= t < E(9) or S(11) <= t < E(11) or S(15) <= t < E(15)): return TWO
    if HIS_DREAM[0] <= t < HIS_DREAM[1]: return TWO
    if S(26) <= t < S(27): return G_CU(t, 2.0)
    if GRAB <= t: return WIDE
    shots = [(1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (5, G_CU), (6, H_CU), (7, G_CU), (8, H_CU), (9, G_CU), (10, lambda t: H_CU(t, 2.2)),
             (11, G_CU), (12, H_CU), (13, G_CU), (14, H_CU), (15, G_CU), (16, H_CU), (17, lambda t: G_CU(t, 2.2)), (18, lambda t: H_CU(t, 2.2)),
             (19, G_CU), (20, H_CU), (21, lambda t: G_CU(t, 2.0)), (22, H_CU), (24, H_CU), (27, lambda t: H_CU(t, 2.4))]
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
    for a, amt in ((S(10), 10), (S(17), 16), (S(18), 10), (S(27), 18)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"DREAM": "y"}, 1: {"HANDSOME?": "y"}, 2: {"CHEATING": "b"}, 3: {"DREAM?": "y"}, 4: {"ANOTHER": "b", "GIRL.": "b"}, 5: {"CHECKING": "y"},
      6: {"WHO": "y"}, 7: {"WASN'T": "b", "THERE!": "b"}, 8: {"LIE.": "b", "HOLDING": "y", "HAND.": "y"}, 9: {"ASLEEP!": "y", "CASTING!": "b"},
      10: {"LOVED": "b"}, 11: {"REMEMBER": "y"}, 12: {"DENYING": "b"}, 13: {"ENTIRE": "y", "PRODUCTION!": "b"}, 14: {"WORST": "y", "FLOWERS.": "b"},
      15: {"MYSELF": "y", "FLOWERS!": "y"}, 16: {"HER?": "b"}, 17: {"DREAM?!": "b"}, 18: {"SHOUTING?": "y", "DEFENSIVE!": "b"},
      19: {"PUNISHMENT": "b", "DIDN'T": "y"}, 20: {"KNOW": "y", "BETTER.": "b"}, 21: {"DREAM": "y", "TOO.": "y"}, 23: {"GAMING": "b", "CONSOLE.": "b"},
      24: {"SWEET!": "y"}, 25: {"GONE.": "b"}, 26: {"BUYING": "b"}, 27: {"DANIEL!": "b"}}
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





TOP = ["When she says \"I had a dream about you\"…", "HE CHEATED IN HER DREAM"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def render_frame(cv, t):
    z, wx, wy = camera(t)
    sx, sy = shake(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    CO.draw_room(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    us = guy_state(t); ux = guy_x(t)
    if ux > -300:
        M.draw_person(cv, t, us, ux, "guy")
        if us.get("snack"): snack(cv, ux, us)
    gs = girl_state(t); gx = girl_x(t)
    M.draw_person(cv, t, gs, gx, "girl")
    if gs.get("pillow"):
        hip = M.SEAT - 18 - 200 * gs.get("rise", 0)
        pillow_shape(cv, gx + 84 + gs["handR"][0], hip - 224 + gs["handR"][1] - 40, 15 * math.sin(t * 12))
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    dream_bubble(cv, t)
    tag(cv, t, S(13) + 0.3, S(14), "DENYING THE PRODUCTION", 1250, col="ffffff", size=50)
    tag(cv, t, S(20) + 0.3, S(21), "GUILTY (IN A DREAM)", 470, col="e8262a", fg="ffffff", size=54)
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
