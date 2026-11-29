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
GX, HX, HBEHIND = 330.0, 770.0, 560.0
ENTER = (0.1, 1.6)
TURN = (E(5), S(6))
WRAP = (S(21) + 0.3, E(22) + 0.6)
LEAVE = (E(24) + 0.1, E(24) + 0.9)
REACH = (E(24) + 0.9, E(24) + 2.1)
APPEAR = (E(25) + 0.0, S(26))
FROZEN = (S(26), S(28))
GRAB = S(28) + 0.1
BLACK = TOTAL - 0.3
ANGRY = (8, 14, 22, 26)

def girl_pos(t):
    if t < LEAVE[0]: return lerp(1300, HX, ss(ENTER[0], ENTER[1], t)), False
    if t < APPEAR[0] - 0.6: return lerp(HX, 1350, ss(LEAVE[0], LEAVE[1], t)), False
    return lerp(1350, HBEHIND, ss(APPEAR[0] - 0.6, APPEAR[0] + 0.2, t)), True     # sneaks up behind the couch

REST_L, REST_R = (-30, 175), (30, 175)
UP_L, UP_R = (-120, -190), (120, -190)
CLASP_L, CLASP_R = (60, 60), (-60, 60)
HIPS_L, HIPS_R = (-18, 168), (18, 168)

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(0.0, 0.1), brows=(8, 8), mouth="smirk", grass="mouth", tilt=0, rise=0.0, lean=-8)
    st["blink"] = (t % 3.7) < 0.12
    if S(1) <= t: st.update(look=(1.0, 0.0), lean=-4)
    if S(3) <= t < E(3): st.update(look=(0.2, 0.7), brows=(16, 6), mouth="flat")                              # glances at crumbs
    if S(5) <= t < S(7): st.update(mouth="smile", brows=(14, 14), eyes="n")
    if S(7) <= t < S(15):
        st.update(mouth="smile", brows=(12, 12))
        if S(8) <= t < E(8) + 0.2: st.update(eyes="wide", brows=(22, 22), mouth="o")
        if S(11) <= t < E(11): st.update(eyes="happy" if amp("G", t) < 0.03 else "n", handR=(-60, -40), tilt=8)  # enjoyed them
        if S(13) <= t < E(13): st.update(handR=(130, -100), brows=(14, 4), mouth="smirk")
        if S(14) <= t: st.update(eyes="wide", brows=(22, 22), mouth="o")
    if S(15) <= t < WRAP[0]:
        st.update(mouth="smile", brows=(14, 14))
        if S(15) <= t < E(15): st.update(handL=(-130, -60), handR=(130, -60))
        if S(19) <= t < E(19): st.update(handR=(120, -110), mouth="smirk", brows=(12, 4))
        if S(20) <= t: st.update(eyes="wide", mouth="flat", brows=(20, 20))
    if WRAP[0] <= t < WRAP[1]: st.update(handR=(110, -190), mouth="smile", eyes="happy", brows=(16, 16), tilt=6, wrapper=True)  # proudly holds up the wrapper
    if S(22) <= t < WRAP[1]: st.update(eyes="wide", mouth="o", brows=(24, 24))
    if WRAP[1] <= t < LEAVE[0]: st.update(eyes="n", mouth="smile", brows=(16, 16), handL=(70, 40), handR=(-70, 40))
    if S(24) <= t < E(24): st.update(mouth="smile", eyes="happy")
    if LEAVE[0] <= t < REACH[0]: st.update(look=(1.0, 0.0), mouth="smirk", brows=(10, 4))
    if REACH[0] <= t < FROZEN[0]:
        q = (t - REACH[0]) / (REACH[1] - REACH[0])
        st.update(look=(-0.6, -0.3) if q < 0.6 else (0.0, 0.0), handR=(-60, -230) if q < 0.5 else (90, -40), lean=-14 if q < 0.6 else -6, mouth="smirk", brows=(12, 4), pack=q >= 0.5)
        if S(25) <= t: st.update(eyes="happy" if amp("G", t) < 0.03 else "n", mouth="smile", handR=(90, -40), pack=True)
    if FROZEN[0] <= t:
        st.update(pack=t < GRAB, handR=(-50, -90) if t < GRAB else (60, -40), cookie=t < GRAB + 0.4, eyes="wide", mouth="o", brows=(24, 24), sweat=True, look=(0.6, -0.6), lean=-6)   # frozen, cookie halfway
        if S(27) <= t < E(27): st.update(mouth="smile", eyes="n", brows=(18, 18))
        if GRAB <= t: st.update(look=(0.6, -0.6), eyes="wide", mouth="flat", brows=(20, 20), cookie=False)
        if E(28) <= t: st.update(look=(0.0, 0.0), eyes="n", mouth="flat", brows=(10, 10), sweat=False)      # deadpan to camera
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    x, behind = girl_pos(t)
    st = dict(handL=HIPS_L, handR=HIPS_R, look=(-1.0, 0.0), brows=(12, 12), mouth="smile", tilt=6, rise=1.0)
    st["blink"] = (t % 4.1) < 0.12
    if t < S(2): st.update(phone=True, handR=(-110, 40), eyes="happy" if t < S(0) else "n", look=(-1.0, 0.0))   # excited
    if S(2) <= t < S(5): st.update(brows=(10, 10), mouth="smile")
    if TURN[0] <= t < S(6): k = ss(TURN[0], TURN[1] - 0.1, t); st.update(mouth="flat", brows=(lerp(10, -14, k), lerp(10, 14, k)), tilt=lerp(6, -6, k))   # slowly turns
    if S(6) <= t: st.update(mouth="flat", brows=(-12, 14), tilt=-4)
    if S(8) <= t < E(8) + 0.2: st.update(handL=(-120, -190 + 10 * math.sin(t * 20)), handR=(120, -190 + 10 * math.cos(t * 20)), brows=(-24, -24), mouth="o", tilt=-10)
    for i in (10, 12, 16, 18):
        if S(i) <= t < E(i): st.update(handR=(-160, -70 + 12 * math.sin(t * 9)), brows=(-20, -20))
    if S(11) <= t < E(11) + 0.3: st.update(eyes="wide", mouth="o", brows=(16, 16))
    if S(14) <= t < E(14) + 0.2: st.update(handL=(-120, -195 + 12 * math.sin(t * 22)), handR=(120, -195 + 12 * math.cos(t * 22)), brows=(-28, -28), mouth="o", tilt=-10)
    if S(20) <= t < E(20) + 0.2: st.update(handL=(-130, -150), handR=(130, -150), brows=(-24, -24), mouth="o")
    if WRAP[0] <= t < S(22): st.update(eyes="wide", brows=(-6, 16), mouth="o")
    if S(22) <= t < E(22) + 0.4: st.update(handL=(-120, -200 + 14 * math.sin(t * 24)), handR=(120, -200 + 14 * math.cos(t * 24)), brows=(-30, -30), mouth="o", tilt=-12)
    if S(23) <= t < LEAVE[0]: st.update(handL=CLASP_L, handR=CLASP_R, brows=(-18, -18), mouth="flat", tilt=-6)    # folds arms
    if LEAVE[0] <= t < APPEAR[0] - 0.6: st.update(look=(1.0, 0.0), walk=t * 9, tilt=12, brows=(-14, -14))
    if behind:
        st.update(look=(-0.6, 0.6), handL=HIPS_L, handR=HIPS_R, brows=(-24, -24), mouth="flat", tilt=-4)
        if APPEAR[0] - 0.6 <= t < APPEAR[0] + 0.2: st["walk"] = t * 7; st["look"] = (-1.0, 0.0)
        if S(26) <= t < E(26) + 0.3: st.update(handL=(-120, -190), handR=(120, -190), mouth="o", brows=(-28, -28))
        if GRAB - 0.3 <= t: st.update(handR=(-200, 60) if t < GRAB + 0.3 else (-60, -60), pack=t >= GRAB, mouth="smirk", brows=(-16, 10), tilt=8)
    if t < ENTER[1]: st["walk"] = t * 9
    st["amp"] = amp("H", t)
    return st

def crumbs(cv, gx, t):
    if t >= LEAVE[0]: return
    for (dx, dy) in ((-30, 1150), (20, 1170), (45, 1140), (-10, 1195), (60, 1185), (-55, 1180), (10, 1130)):
        cv.drawCircle(gx + dx, dy, 7, P(C("a0683f"))); cv.drawCircle(gx + dx, dy, 7, P(INK, stroke=2))

def hand_at(x, st, side, girl=False):
    hip = M.SEAT - 18 - 200 * st["rise"]
    sh = (84 if girl else 94) * (1 if side == "R" else -1)
    rel = st["handR" if side == "R" else "handL"]
    return x + sh + rel[0], hip - 224 + rel[1]

def wrapper(cv, x, y):
    cv.save(); cv.translate(x, y - 50); cv.rotate(-12)
    w = poly([(-50, -40), (-30, -48), (0, -38), (30, -50), (52, -36), (46, 40), (20, 30), (-10, 44), (-40, 34), (-52, 42)])
    cv.drawPath(w, P(C("8a5a3a"))); cv.drawPath(w, P(INK, stroke=4))
    text(cv, "COOKIES", 0, 8, 20, C("ffd21f"), tf=TF_BLACK)
    cv.restore()

def pack(cv, x, y, rot=-8):
    cv.save(); cv.translate(x, y - 46); cv.rotate(rot)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-52, -42, 52, 42), 8, 8), P(C("3a7bd5"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-52, -42, 52, 42), 8, 8), P(INK, stroke=5))
    text(cv, "COOKIES", 0, -10, 20, C("ffffff"), tf=TF_BLACK)
    for j in range(3): cv.drawCircle(-24 + j * 24, 18, 11, P(C("a0683f"))); cv.drawCircle(-24 + j * 24, 18, 11, P(INK, stroke=3))
    cv.restore()

def cookie(cv, x, y):
    cv.drawCircle(x + 20, y - 26, 22, P(C("c9874a"))); cv.drawCircle(x + 20, y - 26, 22, P(INK, stroke=4))
    for (dx, dy) in ((-8, -6), (6, 6), (8, -10)): cv.drawCircle(x + 20 + dx, y - 26 + dy, 4, P(C("4a2a14")))

def G_CU(t, z=1.85): return (z, GX + 30, 990)
def H_CU(t, z=1.85): x, b = girl_pos(t); return (z, x - 10, 805)
WIDE = (1.0, 560, 1130)
TWO = (1.2, 560, 1050)

def camera(t):
    if t < S(1): return WIDE
    if S(3) <= t < E(3) + 0.3: return (2.6, GX + 10, 1130)                                                 # zoom on the crumbs
    if TURN[0] <= t < S(6): return H_CU(t, 2.1)
    if WRAP[0] <= t < S(22): return G_CU(t, 2.0)
    if LEAVE[0] <= t < REACH[0] + 0.2: return (1.0, 560, 1130)
    if REACH[0] + 0.2 <= t < APPEAR[0]: return G_CU(t, 1.9)
    if APPEAR[0] <= t < S(26) + 0.4: return (1.5, 450, 960)
    if FROZEN[0] + 0.4 <= t < S(27): return G_CU(t, 2.2)
    if GRAB - 0.3 <= t < E(28) + 0.3: return (1.5, 450, 960)
    if E(28) + 0.3 <= t: k = ss(E(28) + 0.3, TOTAL, t); return G_CU(t, lerp(1.8, 2.2, k))
    shots = [(1, G_CU), (2, H_CU), (4, H_CU), (5, G_CU), (6, H_CU), (7, G_CU), (8, lambda t: H_CU(t, 2.2)), (9, G_CU), (10, H_CU), (11, G_CU),
             (12, H_CU), (13, G_CU), (14, lambda t: H_CU(t, 2.3)), (15, G_CU), (16, H_CU), (17, G_CU), (18, H_CU), (19, G_CU), (20, lambda t: H_CU(t, 2.1)),
             (21, G_CU), (22, lambda t: H_CU(t, 2.4)), (23, H_CU), (24, G_CU), (27, G_CU)]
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
    for a, amt in ((S(8), 12), (S(14), 14), (S(22), 20), (S(26), 16)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"CHOCOLATE": "y", "COOKIES?": "b"}, 1: {"COOKIES?": "y"}, 2: {"KITCHEN!": "y"}, 3: {"THOSE": "y", "COOKIES.": "y"}, 4: {"WHERE": "y"},
      5: {"NO": "b", "LONGER": "b", "AVAILABLE.": "b"}, 6: {"MEAN?": "y"}, 7: {"ATE": "b"}, 8: {"ALL": "b", "OF": "b", "THEM?!": "b"}, 9: {"HUNGRY.": "y"},
      10: {"FAVOURITE!": "y"}, 11: {"ENJOYED": "y"}, 12: {"MINE?!": "b"}, 13: {"RESPECTED": "y", "OWNERSHIP": "b"}, 14: {"OWNERSHIP": "b"},
      15: {"ANOTHER": "y", "PACK.": "y"}, 16: {"LAST": "b", "TIME!": "b"}, 17: {"MEANT": "y"}, 18: {"12": "b", "COOKIES": "y"}, 19: {"WASTE.": "y"},
      20: {"UNBELIEVABLE!": "b"}, 21: {"WRAPPER.": "b"}, 22: {"DANIEL!!!": "b"}, 23: {"SNACKS": "y", "EVER": "b"}, 24: {"PROMISE.": "y"},
      25: {"SAFE.": "y"}, 26: {"WHAT": "b", "IS": "b", "THAT?!": "b"}, 27: {"EMERGENCY": "b", "SUPPLIES.": "b"}, 28: {"EMERGENCY": "y", "OVER!": "b"}}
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





TOP = ["When he finishes your favourite snack…", "AND THINKS HE'S INNOCENT"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def bubble(cv, t, t0, t1, label, x, y, col="ffffff", fg="141414", size=70, rot=-6):
    if t0 <= t < t1:
        a, k = pop(t, t0, 0.3); a = min(a, (t1 - t) / 0.15)
        cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
        chip(cv, 0, 0, label, a=a, col=col, fg=fg, size=size)
        cv.restore()

def render_frame(cv, t):
    z, wx, wy = camera(t)
    sx, sy = shake(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    CO.draw_room(cv, t)
    gs = girl_state(t); gx, behind = girl_pos(t)
    if behind and gx < 1340:
        M.draw_person(cv, t, gs, gx, "girl")
        if gs.get("pack"): pack(cv, *hand_at(gx, gs, "R", True), rot=10)
    CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    us = guy_state(t)
    M.draw_person(cv, t, us, GX, "guy")
    crumbs(cv, GX, t)
    if us.get("wrapper"): wrapper(cv, *hand_at(GX, us, "R"))
    if us.get("pack"): pack(cv, *hand_at(GX, us, "R"))
    if us.get("cookie"): cookie(cv, *hand_at(GX, us, "L") if False else hand_at(GX, us, "R"))
    if not behind and gx < 1340: M.draw_person(cv, t, gs, gx, "girl")
    if t < LEAVE[0] - 0.0:
        cv.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P(C("6fb0ff", 0.03 + 0.02 * math.sin(t * 11))))      # TV glow
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    bubble(cv, t, S(3) + 0.2, E(3) + 0.3, "EVIDENCE", 540, 700, col="e8262a", fg="ffffff", size=80)
    tag(cv, t, S(8), S(11), "COOKIES LEFT: 0 / 12", 470, col="e8262a", fg="ffffff", size=56)
    tag(cv, t, S(13) + 1.0, S(15), "\"RESPECTED YOUR OWNERSHIP\"", 470, col="3a7bd5", fg="ffffff", size=46)
    bubble(cv, t, WRAP[0] + 0.2, S(22), "A GIFT?", 760, 600, col="ffd23f", size=70)
    tag(cv, t, REACH[0] + 0.6, APPEAR[0], "SECRET STASH", 470, col="3ccf5a", fg="141414", size=58)
    tag(cv, t, S(27) + 0.4, S(28), "\"EMERGENCY SUPPLIES\"", 470, col="ffd23f", size=54)
    bubble(cv, t, E(28) + 0.2, BLACK, "EMERGENCY: OVER", 540, 1250, col="e8262a", fg="ffffff", size=70)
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
