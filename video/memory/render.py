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
GX, HX = 330.0, 740.0
SIT = (0.1, 1.5)
FREEZE = (E(4), S(5))
GLARE = (E(16), S(17))
THINK = (E(17), S(18))
UPRIGHT = S(24)
GRAB = E(30) + 0.05
THROW = (E(31) - 0.35, E(31) + 0.15)
BLACK = E(31) + 0.6
ANGRY = (6, 15, 21, 31)
QS = [(4, 5), (7, 8), (9, 10), (13, 14), (17, 18), (19, 20)]

def girl_x(t):
    return lerp(1300, HX, ss(SIT[0], SIT[1] - 0.3, t))

REST_L, REST_R = (-30, 175), (30, 175)
UP_L, UP_R = (-120, -190), (120, -190)
CLASP_L, CLASP_R = (60, 60), (-60, 60)

def guy_state(t):
    st = dict(handL=REST_L, handR=REST_R, look=(1.0, 0.0), brows=(10, 10), mouth="smile", grass="mouth", tilt=0, rise=0.0)
    st["blink"] = (t % 3.7) < 0.12
    if t < S(1): st.update(phone=True, handL=(90, 40), look=(0.4, 0.7), lean=-6)
    if S(3) <= t < E(3): st.update(handR=(120, -130), eyes="happy" if amp("G", t) < 0.03 else "n", brows=(16, 16), tilt=6)      # confident
    if FREEZE[0] <= t < S(5) or THINK[0] <= t < S(18):
        st.update(eyes="wide", brows=(24, 24), mouth="flat", sweat=True, look=(0.3, -0.8), handR=(-70, -60))                  # freezes, thinking hard
    for (q, a) in QS:
        if S(a) <= t < E(a): st.update(look=(1.0, 0.0), mouth="smile", brows=(18, 18), sweat=True, eyes="n", tilt=8, handR=(120, -90))
    if S(6) <= t < S(7): st.update(eyes="wide", brows=(22, 22), mouth="flat")
    if S(9) <= t < S(10) or S(13) <= t < S(14) or S(7) <= t < S(8): st.update(look=(0.3, -0.7), brows=(18, 8), mouth="flat", sweat=True)
    if S(12) <= t < E(12): st.update(mouth="smile", eyes="happy", brows=(14, 14), handR=(130, -100))
    if S(14) <= t < E(14): st.update(eyes="wide", brows=(20, 6), mouth="o", look=(1.0, 0.0), handR=REST_R)
    if S(15) <= t < S(16): st.update(eyes="wide", brows=(24, 24), mouth="o")
    if S(16) <= t < S(17): st.update(mouth="smile", handR=(120, -110), eyes="n", brows=(14, 14))
    if GLARE[0] <= t < S(17): st.update(eyes="wide", mouth="flat", sweat=True)
    if S(21) <= t < S(22): st.update(eyes="wide", brows=(24, 24), mouth="o")
    if S(22) <= t < E(22): st.update(handL=(-130, -80), handR=(130, -80), brows=(-6, 16), mouth="flat", tilt=-6)
    if S(23) <= t < UPRIGHT: st.update(eyes="n", brows=(14, 14), mouth="flat", look=(0.2, 0.5), lean=-4)
    if UPRIGHT <= t < GRAB:
        st.update(handR=(110, -170) if t < E(24) else REST_R, eyes="wide" if t < E(24) else "n", brows=(18, 18), mouth="smile", lean=6 if t < E(24) else 0)   # sits upright
        if S(26) <= t: st.update(mouth="smirk", brows=(12, 4), tilt=6)
        if S(28) <= t < E(28): st.update(handR=(130, -110), eyes="happy" if amp("G", t) < 0.03 else "n")
        if S(29) <= t < S(30): st.update(eyes="wide", mouth="flat", brows=(20, 20), sweat=True)
        if S(30) <= t: st.update(handR=(130, -90), mouth="smirk", brows=(10, 4), sweat=False)
    if GRAB <= t:
        st.update(eyes="wide", mouth="o", brows=(24, 24), sweat=True, handL=UP_L, handR=UP_R, lean=-8)
        if THROW[1] - 0.05 <= t: st.update(eyes="closed", tilt=-18, lean=-18)
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=CLASP_L, handR=CLASP_R, look=(-1.0, 0.0), brows=(-8, -8), mouth="flat", tilt=-4, rise=0.0)
    st["blink"] = (t % 4.1) < 0.12
    if t < SIT[1]: st.update(rise=1 - ss(SIT[1] - 0.4, SIT[1], t), walk=t * 9 if t < SIT[1] - 0.4 else None)
    if S(0) <= t < S(4): st.update(brows=(-10, -10), mouth="flat", notebook=True, handR=(-110, 30), handL=(-50, 30))         # serious, holding notebook
    if S(4) <= t < S(24):
        st.update(notebook=True, handR=(-110, 30), handL=(-50, 30), brows=(-12, 12))
        for (q, a) in QS:
            if S(q) <= t < E(q): st.update(look=(-0.4, 0.6), brows=(-10, 10))                                                   # reads the question
        for i in (6, 11, 15, 21):
            if S(i) <= t < E(i) + 0.2: st.update(notebook=False, handL=(-120, -190 + 10 * math.sin(t * 20)), handR=(120, -190 + 10 * math.cos(t * 20)), brows=(-24, -24), mouth="o", tilt=-10)
        if GLARE[0] <= t < S(17): st.update(brows=(-24, -24), eyes="n", look=(-1.0, 0.0))
        if S(22) <= t < E(22) + 0.2: st.update(brows=(-14, 16), tilt=-8)
        if S(23) <= t: st.update(notebook=False, handL=CLASP_L, handR=CLASP_R, brows=(-20, -20), tilt=-6)                       # folds arms
    if S(24) <= t < GRAB:
        st.update(brows=(-12, 10), mouth="flat")
        if S(26) <= t < S(27): st.update(eyes="wide", brows=(16, 16), mouth="o")
        if S(27) <= t < E(27) + 0.2: st.update(handR=(-150, -60), brows=(-18, 14), mouth="o")
        if E(28) <= t < S(29): st.update(eyes="n", brows=(-20, -20))                                                            # stares
        if S(29) <= t: st.update(handR=(-160, -70 + 12 * math.sin(t * 9)), brows=(-24, -24))
        if S(30) <= t: st.update(handR=CLASP_R, brows=(-26, -26))
    if GRAB <= t:
        st.update(rise=0.0, handR=(30, -230), handL=(-120, -60), brows=(-28, -28), mouth="o", pillow=t < THROW[0], tilt=-8)
        if THROW[0] <= t: st.update(handR=(-200, -80))
    st["amp"] = amp("H", t)
    return st

def notebook(cv, gx, st):
    hip = M.SEAT - 18 - 200 * st["rise"]
    hx, hy = gx + 84 + st["handR"][0], hip - 224 + st["handR"][1]
    cv.save(); cv.translate(hx - 15, hy - 45); cv.rotate(-8)
    cv.drawRect(skia.Rect(-50, -62, 50, 62), P(C("e8424a"))); cv.drawRect(skia.Rect(-50, -62, 50, 62), P(INK, stroke=5))
    cv.drawRect(skia.Rect(-38, -50, 38, 50), P(C("fffdf2")))
    for j in range(5): cv.drawLine(-30, -36 + j * 18, 30, -36 + j * 18, P(C("9ab0cc"), stroke=3))
    text(cv, "?", 0, 12, 50, C("e8262a"), tf=TF_BLACK)
    cv.restore()

def qmarks(cv, t, gx, rise):
    a = 0
    for (a0, a1) in (FREEZE, THINK):
        if a0 <= t < a1 + 0.3: a = min(1, (t - a0) / 0.2, (a1 + 0.3 - t) / 0.2)
    if a <= 0: return
    hip = M.SEAT - 18 - 200 * rise
    for j in range(5):
        an = j * 1.25 + t * 1.5
        x = gx + 150 * math.cos(an); y = hip - 400 + 70 * math.sin(an) - 60
        text(cv, "?", x, y, 70 + 10 * math.sin(t * 5 + j), C(["ffd21f", "e8262a", "3a7bd5", "3ccf5a", "ff7aa8"][j], a), tf=TF_BLACK, stroke=8, stroke_col=C("000000", a))
def pillow_shape(cv, x, y, rot):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    r = skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 26, 26)
    cv.drawRRect(r, P(C("7ec8a0"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.restore()

def throw_fx(cv, t, gx):
    if THROW[0] <= t < THROW[1] + 0.4:
        x0, y0, x1, y1 = HX - 40, 980, gx + 20, 960
        if t < THROW[1]:
            q = (t - THROW[0]) / (THROW[1] - THROW[0])
            pillow_shape(cv, lerp(x0, x1, q), lerp(y0, y1, q) - 160 * math.sin(math.pi * q), -600 * q)
        else:
            d = t - THROW[1]; a = 1 - d / 0.4
            pts = [(x1 + (130 if k % 2 == 0 else 60) * (1 + d) * math.cos(k * math.pi / 8), y1 + (130 if k % 2 == 0 else 60) * (1 + d) * math.sin(k * math.pi / 8)) for k in range(16)]
            cv.drawPath(poly(pts), P(C("ffd21f", a))); cv.drawPath(poly(pts), P(INK, stroke=6))
            text(cv, "BONK!", x1, y1 + 22, 60, C("e8262a", a), tf=TF_BLACK)

def G_CU(t, z=1.85): return (z, GX + 30, 990)
def H_CU(t, z=1.85): return (z, girl_x(t) - 20, 1040)
MED = (1.2, 560, 1060)
TWO = (1.35, 540, 1060)

def camera(t):
    if t < S(1): return MED
    if FREEZE[0] <= t < S(6): k = (t - FREEZE[0]) / (S(6) - FREEZE[0]); return G_CU(t, lerp(1.8, 2.3, k))
    if GLARE[0] <= t < S(17): return H_CU(t, 2.2)
    if THINK[0] <= t < S(19): k = (t - THINK[0]) / (S(19) - THINK[0]); return G_CU(t, lerp(1.8, 2.3, k))
    if UPRIGHT <= t < S(25): return G_CU(t, 2.0)
    if E(28) <= t < S(29) + 0.2: return H_CU(t, 2.1)
    if GRAB <= t: return TWO if t < THROW[0] else (1.5, 420, 1020)
    shots = [(1, G_CU), (2, H_CU), (3, G_CU), (4, H_CU), (6, lambda t: H_CU(t, 2.2)), (7, H_CU), (8, G_CU), (9, H_CU), (10, G_CU),
             (11, lambda t: H_CU(t, 2.2)), (12, G_CU), (13, H_CU), (14, G_CU), (15, lambda t: H_CU(t, 2.3)), (16, G_CU), (17, H_CU),
             (19, H_CU), (20, G_CU), (21, lambda t: H_CU(t, 2.3)), (22, G_CU), (23, H_CU), (25, H_CU), (26, G_CU), (27, lambda t: H_CU(t, 2.1)),
             (28, G_CU), (29, lambda t: H_CU(t, 2.1)), (30, G_CU), (31, G_CU)]
    cur = None
    for i, c in shots:
        if S(i) <= t: cur = (i, c)
    i, c = cur
    c = c(t) if callable(c) else c
    nx = [S(j) for j, _ in shots if S(j) > S(i)]
    b = nx[0] if nx else TOTAL
    q = (t - S(i)) / max(0.1, b - S(i))
    return (c[0] * (1 + 0.05 * q), c[1], c[2])

def shake(t):
    for a, amt in ((S(6), 10), (S(15), 12), (S(21), 14), (THROW[1], 14)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"GAME.": "y"}, 2: {"MEMORY": "b", "TEST.": "b"}, 3: {"EASY!": "y", "EXCELLENT.": "y"}, 4: {"WEARING": "y", "FIRST": "b", "DATE?": "b"},
      5: {"CLOTHES?": "b"}, 6: {"DANIEL!": "b"}, 7: {"ORDER": "y", "THIRD": "y"}, 8: {"FOOD.": "b"}, 9: {"COLOUR": "y", "DRESS": "y", "BIRTHDAY,": "y"},
      10: {"BEAUTIFUL?": "b"}, 11: {"COLOUR!": "b"}, 12: {"EVERY": "y", "COLOUR.": "y"}, 13: {"RESTAURANT": "y", "ARGUMENT?": "b"},
      14: {"ARGUMENT": "b"}, 15: {"YES!": "b"}, 16: {"TERRIBLE.": "b"}, 17: {"MOST": "y", "IMPORTANT": "y", "DATE": "b"}, 18: {"ANNIVERSARY?": "y"},
      19: {"WHICH": "b"}, 20: {"MET?": "y"}, 21: {"WHICH": "b", "DAY?!": "b"}, 22: {"DATES?": "y", "HISTORICAL": "b", "ARCHIVE?": "b"},
      23: {"NOTHING!": "b"}, 24: {"REMEMBER": "y"}, 26: {"PASSWORD.": "b"}, 27: {"PASSWORD?": "b"}, 28: {"SIX": "b", "EVERY": "y"},
      29: {"PASSWORD,": "y", "ANNIVERSARY?": "b"}, 30: {"FREQUENTLY": "y", "UPDATED.": "b"}, 31: {"CHOCOLATES!": "b"}}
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





def score(cv, t):
    if not (S(4) <= t < E(23) + 0.5): return
    n = sum(1 for (q, a) in QS if t >= E(a))
    qi = sum(1 for (q, a) in QS if t >= S(q))
    label = "LAST QUESTION" if qi == 5 or qi == 6 else f"QUESTION {qi}"
    chip(cv, 540, 400, label, a=1, col="3a7bd5", fg="ffffff", size=46)
    for j in range(n):
        a_end = E(QS[j][1]); k = ease_out_back(min(1, (t - a_end) / 0.2), 2.5)
        x = 540 - (6 - 1) * 55 + j * 110; s = 34 * (1.8 - 0.8 * k)
        for d in (1, -1):
            cv.drawLine(x - s, 490 - s * d, x + s, 490 + s * d, P(C("ffffff"), stroke=s * 0.62))
            cv.drawLine(x - s, 490 - s * d, x + s, 490 + s * d, P(C("e8262a"), stroke=s * 0.42))

TOP = ["When your girlfriend tests your memory…", "HE REMEMBERS THE WRONG THINGS"]

def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 46).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 46, C("e74c3c"), tf=TF_BLACK)

def render_frame(cv, t):
    z, wx, wy = camera(t)
    sx, sy = shake(t)
    wy = min(wy, H - H / 2 / z); wx = min(max(wx, W / 2 / z), W - W / 2 / z)
    cv.save(); cv.translate(W / 2 + sx, H / 2 + sy); cv.scale(z, z); cv.translate(-wx, -wy)
    CO.draw_room(cv, t); CO.draw_couch_back(cv); CO.draw_couch_front(cv)
    gs = girl_state(t); gx = girl_x(t)
    M.draw_person(cv, t, gs, gx, "girl")
    if gs.get("notebook"): notebook(cv, gx, gs)
    us = guy_state(t)
    M.draw_person(cv, t, us, GX, "guy")
    qmarks(cv, t, GX, 0)
    if gs.get("pillow"):
        hip = M.SEAT - 18 - 200 * gs.get("rise", 0)
        pillow_shape(cv, gx + 84 + gs["handR"][0], hip - 224 + gs["handR"][1] - 40, 15 * math.sin(t * 12))
    throw_fx(cv, t, GX)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    tag(cv, t, S(2) + 0.6, S(4), "MEMORY TEST", 470, col="3a7bd5", fg="ffffff", size=60)
    score(cv, t)
    tag(cv, t, S(28) + 0.8, S(30), "PASSWORDS REMEMBERED: 6/6", 470, col="3ccf5a", fg="141414", size=50)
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
