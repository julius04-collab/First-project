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
GX, HX, GAWAY, HMEET = 330.0, 740.0, 150.0, 500.0
BUZZ1 = E(4) + 0.15
BUZZ2 = E(8) + 0.1
WALK = (E(8) + 0.4, S(9) - 0.1)
STAND = (E(12) + 0.1, S(13) - 0.1)
HESIT = (E(19), S(20))
REACH = (E(22) + 0.05, S(23))
BUZZ3 = E(27) + 0.2
GRAB = E(30) + 0.05
RUN0 = GRAB + 0.3
BLACK = TOTAL - 0.25
ANGRY = (11, 17, 22, 24, 30)
TRUST = [(0.0, 1.0), (BUZZ1, 0.85), (BUZZ2, 0.6), (S(13), 0.4), (S(21), 0.2), (BUZZ3, 0.0)]

def guy_x(t):
    if t < WALK[0]: return GX
    if t < RUN0: return lerp(GX, GAWAY, ss(WALK[0], WALK[1], t))
    return GAWAY - 700 * (t - RUN0)
def guy_rise(t): return ss(WALK[0] - 0.4, WALK[0], t)
def girl_x(t):
    if t < STAND[0]: return HX
    x = lerp(HX, HMEET, ss(STAND[0] + 0.4, STAND[1], t))
    if t >= RUN0 + 0.2: x = max(GAWAY + 150, HMEET - 600 * (t - RUN0 - 0.2))
    return x
def girl_rise(t): return ss(STAND[0], STAND[0] + 0.4, t)

REST_L, REST_R = (-30, 175), (30, 175)
UP_L, UP_R = (-120, -190), (120, -190)
CLASP_L, CLASP_R = (60, 60), (-60, 60)
HIPS_L, HIPS_R = (-18, 168), (18, 168)
HIDE_L = (-150, 40)

def guy_state(t):
    st = dict(handL=(90, 90), handR=REST_R, look=(1.0, 0.0), brows=(4, 4), mouth="flat", grass="mouth", tilt=0, rise=guy_rise(t), phone=True)
    st["blink"] = (t % 3.7) < 0.12
    if S(0) <= t < S(4): st.update(brows=(2, 2), mouth="flat")                                                         # unusually serious
    if S(2) <= t < E(2): st.update(handR=(120, -60))
    if S(4) <= t < BUZZ1: st.update(mouth="smile", brows=(12, 4), tilt=6, eyes="happy" if amp("G", t) < 0.03 else "n")  # confident smile
    if BUZZ1 <= t < S(5): st.update(eyes="wide", brows=(20, 20), handL=(90, 110), mouth="flat")                          # turns phone face down
    if S(5) <= t < WALK[0]: st.update(mouth="smile", brows=(16, 16), sweat=True)
    if S(7) <= t < S(8): st.update(eyes="wide", mouth="flat")
    if BUZZ2 <= t < WALK[0]: st.update(eyes="wide", brows=(22, 22), handL=(80, -40), look=(0.4, 0.6))
    if WALK[0] <= t < S(13):
        st.update(handL=(80, -60), look=(-1.0, 0.1) if t < WALK[1] else (1.0, 0.0), sweat=True, mouth="smile", brows=(14, 14))
        if S(10) <= t < E(10): st.update(handR=(120, -120), look=(0.5, -0.5))
        if S(12) <= t < E(12): st.update(handR=(130, -80), mouth="smirk", brows=(12, 4))
    if S(13) <= t < REACH[0]:
        st.update(handL=(100, 30), look=(1.0, 0.0), sweat=True, brows=(18, 18), mouth="flat")
        if S(16) <= t < E(16): st.update(handR=(130, -80), brows=(-6, 14), mouth="flat")
        if S(18) <= t < E(18): st.update(handR=(-60, -40), brows=(14, 14), tilt=-8, mouth="flat")                       # wounded
        if HESIT[0] <= t < S(21): st.update(look=(0.3, 0.6), eyes="wide", brows=(22, 22))
        if S(21) <= t < E(21): st.update(mouth="smirk", brows=(10, 4), look=(1.0, 0.0), eyes="n")
    if REACH[0] <= t < GRAB:
        st.update(handL=HIDE_L, eyes="wide", brows=(24, 24), sweat=True, mouth="o", lean=-6)                            # pulls it away, behind back
        if S(25) <= t: st.update(mouth="smile", handR=(130, -120), brows=(16, 16), eyes="n", lean=0)
        if S(27) <= t: st.update(mouth="smirk", brows=(12, 4), handR=(-60, -40))
        if BUZZ3 <= t: st.update(handL=(90, -40), look=(0.4, 0.6), eyes="wide", mouth="flat", brows=(24, 24))
        if S(29) <= t: st.update(look=(1.0, 0.0), mouth="smile", brows=(18, 18), handL=HIDE_L)
        if S(30) <= t: st.update(eyes="wide", mouth="o")
    if GRAB <= t:
        st.update(eyes="wide", mouth="o", brows=(24, 24), sweat=True, handL=UP_L, handR=UP_R, look=(-1.0, 0.0), phone=False)
        if RUN0 <= t: st.update(walk=t * 16, lean=-10)
    if WALK[0] <= t < WALK[1]: st["walk"] = t * 9
    st["amp"] = amp("G", t)
    return st

def girl_state(t):
    st = dict(handL=CLASP_L, handR=CLASP_R, look=(-1.0, 0.0), brows=(10, 10), mouth="smile", tilt=6, rise=girl_rise(t))
    st["blink"] = (t % 4.1) < 0.12
    if S(3) <= t < BUZZ1: st.update(eyes="happy", brows=(14, 14), tilt=8)
    if BUZZ1 <= t < S(9): st.update(brows=(-10, 12), mouth="flat", tilt=-4, eyes="n")                                   # suspicious
    if S(7) <= t < E(7): st.update(brows=(-14, 18), tilt=-8)
    if S(9) <= t < STAND[0]:
        st.update(brows=(-14, 10), mouth="flat")
        if S(11) <= t < E(11) + 0.2: st.update(handR=(-160, -70 + 12 * math.sin(t * 9)), brows=(-20, -20))
    if STAND[0] <= t < REACH[0]:
        st.update(handL=CLASP_L, handR=CLASP_R, brows=(-16, 8), mouth="flat", tilt=-4)                                  # arms folded
        if S(13) <= t < E(13) + 0.3: st.update(handR=(-170, 0), handL=HIPS_L)                                          # hand out
        if S(15) <= t < E(15): st.update(handR=(-160, -60))
        if S(17) <= t < E(17) + 0.2: st.update(handL=(-120, -190 + 10 * math.sin(t * 20)), handR=(120, -190 + 10 * math.cos(t * 20)), brows=(-24, -24), mouth="o")
        if S(19) <= t: st.update(handR=(-170, 0), handL=HIPS_L, brows=(-18, 10))
        if S(22) <= t < E(22) + 0.2: st.update(brows=(-24, -24), mouth="o")
    if REACH[0] <= t < GRAB:
        st.update(handR=(-200, 20), handL=HIPS_L, brows=(-22, -22), mouth="o", lean=-8, tilt=-6)                         # reaches for it
        if S(25) <= t: st.update(handR=CLASP_R, handL=CLASP_L, lean=0, mouth="flat", brows=(10, -6), tilt=6)            # pauses
        if S(26) <= t < E(26): st.update(brows=(-12, 16), tilt=-8)
        if BUZZ3 <= t: st.update(look=(-0.6, 0.4), brows=(-16, 12))
        if S(28) <= t: st.update(handR=(-170, 0), handL=HIPS_L, look=(-1.0, 0.0))
        if S(30) <= t: st.update(handL=(-120, -195 + 12 * math.sin(t * 22)), handR=(120, -195 + 12 * math.cos(t * 22)), brows=(-28, -28), mouth="o", tilt=-10)
    if GRAB <= t:
        st.update(handR=(30, -230), handL=(-120, -60), pillow=True, brows=(-28, -28))
        if RUN0 + 0.2 <= t: st.update(walk=t * 14)
    if STAND[0] + 0.4 <= t < STAND[1]: st["walk"] = t * 9
    st["amp"] = amp("H", t)
    return st
def pillow_shape(cv, x, y, rot):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    r = skia.RRect.MakeRectXY(skia.Rect(-70, -70, 70, 70), 26, 26)
    cv.drawRRect(r, P(C("7ec8a0"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.restore()

def trust_meter(cv, t):
    if t < S(4): return
    lvl = 1.0
    for t0, v in TRUST:
        if t >= t0: lvl = lvl + (v - lvl) * min(1, (t - t0) / 0.4)
    cv.save(); cv.translate(150, 440)
    text(cv, "SOPHIA'S TRUST", 110, -40, 34, C("ffffff"), tf=TF_BLACK, stroke=8, stroke_col=C("000000"))
    body = skia.RRect.MakeRectXY(skia.Rect(-20, -18, 240, 40), 12, 12)
    cv.drawRRect(body, P(C("141414"))); cv.drawRRect(body, P(C("ffffff"), stroke=6))
    col = "3ccf5a" if lvl > 0.6 else ("ffb020" if lvl > 0.25 else "e8262a")
    if lvl > 0.01 and not (lvl < 0.1 and (t * 4) % 1 < 0.4): cv.drawRect(skia.Rect(-10, -8, -10 + 240 * lvl, 30), P(C(col)))
    text(cv, f"{int(round(lvl * 100))}%", 300, 26, 44, C("ffffff"), tf=TF_BLACK, stroke=8, stroke_col=C("000000"))
    cv.restore()

def banner(cv, t, t0, dur, title, l1, l2):
    if not (t0 <= t < t0 + dur): return
    a = min(1, (t - t0) / 0.25, (t0 + dur - t) / 0.25)
    y = lerp(300, 560, ease_out_back(min(1, (t - t0) / 0.3), 1.4))
    r = skia.RRect.MakeRectXY(skia.Rect(60, y - 80, 1020, y + 110), 36, 36)
    cv.drawRRect(r, P(C("000000", 0.35 * a), blur=16)); cv.drawRRect(r, P(C("f4f6fa", 0.97 * a))); cv.drawRRect(r, P(INK, stroke=4))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(90, y - 50, 180, y + 40), 20, 20), P(C("ff8a1f", a)))
    cv.drawRect(skia.Rect(112, y - 20, 158, y + 22), P(C("c88a4a", a))); cv.drawRect(skia.Rect(112, y - 20, 158, y + 22), P(INK, stroke=3))
    text(cv, title, 210, y - 14, 42, C("141414", a), tf=TF_BLACK, align="l")
    text(cv, l1, 210, y + 38, 38, C("333333", a), tf=TF_B, align="l")
    text(cv, l2, 210, y + 84, 40, C("e8262a", a), tf=TF_BLACK, align="l")
    text(cv, "now", 990, y - 14, 30, C("8a8f99", a), tf=TF_B, align="r")

def buzz_lines(cv, t, gx, st):
    for b in (BUZZ1, BUZZ2, BUZZ3):
        if b <= t < b + 0.7:
            hip = M.SEAT - 18 - 200 * st["rise"]
            hx, hy = gx - 94 + st["handL"][0], hip - 224 + st["handL"][1] - 40
            for j in range(3):
                r = 40 + 25 * (((t * 4) + j / 3) % 1)
                cv.drawArc(skia.Rect(hx - r, hy - r, hx + r, hy + r), -60, 120, False, P(C("ffd21f", 0.9), stroke=6))
                cv.drawArc(skia.Rect(hx - r, hy - r, hx + r, hy + r), 120, 120, False, P(C("ffd21f", 0.9), stroke=6))

def G_CU(t, z=1.85): return (z, guy_x(t) + 30, 990 - 190 * guy_rise(t))
def H_CU(t, z=1.85): return (z, girl_x(t) - 10, 1040 - 235 * girl_rise(t))
MED = (1.2, 560, 1060)
TWO = (1.25, 380, 1000)

def camera(t):
    if t < S(1): return MED
    if BUZZ1 <= t < S(5): return G_CU(t, 2.1)
    if BUZZ2 <= t < S(9): return (1.0, 500, 1130)
    if STAND[0] <= t < S(13) + 0.3: return (1.0, 500, 1130)
    if HESIT[0] <= t < S(20): return G_CU(t, 2.2)
    if REACH[0] <= t < S(23): return TWO
    if BUZZ3 - 0.1 <= t < S(28): return G_CU(t, 2.0)
    if GRAB <= t: return (1.0, 420, 1130)
    shots = [(1, H_CU), (2, lambda t: G_CU(t, 2.0)), (3, H_CU), (4, G_CU), (5, H_CU), (6, G_CU), (7, lambda t: H_CU(t, 2.1)), (8, G_CU),
             (9, H_CU), (10, G_CU), (11, lambda t: H_CU(t, 2.1)), (12, G_CU), (13, H_CU), (14, G_CU), (15, H_CU), (16, G_CU),
             (17, lambda t: H_CU(t, 2.2)), (18, G_CU), (19, H_CU), (20, H_CU), (21, lambda t: G_CU(t, 2.1)), (22, lambda t: H_CU(t, 2.2)),
             (23, G_CU), (24, lambda t: H_CU(t, 2.2)), (25, G_CU), (26, H_CU), (27, G_CU), (28, H_CU), (29, lambda t: G_CU(t, 2.1)), (30, lambda t: H_CU(t, 2.4))]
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
    for a, amt in ((S(11), 10), (S(17), 12), (S(22), 12), (S(24), 12), (S(30), 18)):
        if a <= t < a + 0.4:
            d = 1 - (t - a) / 0.4
            return (amt * d * math.sin(t * 90), amt * d * math.cos(t * 77))
    return (0, 0)

HL = {0: {"ASK": "y"}, 2: {"TRUST": "b"}, 3: {"COURSE!": "y"}, 4: {"GOOD.": "y", "LIKE": "y"}, 5: {"WHO'S": "y"}, 6: {"NOBODY.": "b"},
      7: {"NOBODY": "y", "NAME?": "b"}, 8: {"NOTIFICATION.": "y"}, 9: {"WALKING": "b", "AWAY?": "b"}, 10: {"NETWORK": "y", "RECEPTION.": "y"},
      11: {"SAME": "b", "HOUSE!": "b"}, 12: {"DISTURB": "y", "PEACE.": "y"}, 13: {"PHONE.": "b"}, 15: {"SUSPICIOUS.": "b"}, 16: {"TRUST": "y"},
      17: {"FIVE": "b", "MINUTES": "b"}, 18: {"TRUST": "y", "FRAGILE.": "b"}, 19: {"UNLOCK": "b"}, 20: {"PASSWORD?": "y"}, 21: {"PRIVACY.": "b"},
      22: {"NOT": "b", "PASSWORD!": "y"}, 23: {"WAIT!": "b", "EXPLAIN!": "y"}, 24: {"WHAT?!": "b"}, 25: {"BIRTHDAY": "y", "SURPRISE!": "y"},
      26: {"SIX": "b", "MONTHS.": "b"}, 27: {"PLANS": "y", "AHEAD.": "y"}, 28: {"ORDER?": "b"}, 29: {"BIRTHDAY": "y", "SURPRISE?": "b"}, 30: {"DANIEL!": "b"}}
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





TOP = ["When he asks \"Do you trust me?\"…", "THEN ACTS SUSPICIOUS"]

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
    gs = girl_state(t); gx = girl_x(t)
    M.draw_person(cv, t, gs, gx, "girl")
    us = guy_state(t); ux = guy_x(t)
    if ux > -300:
        M.draw_person(cv, t, us, ux, "guy")
        buzz_lines(cv, t, ux, us)
    if gs.get("pillow"):
        hip = M.SEAT - 18 - 200 * gs.get("rise", 0)
        pillow_shape(cv, gx + 84 + gs["handR"][0], hip - 224 + gs["handR"][1] - 40, 15 * math.sin(t * 12))
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("1a1010", 0.35)], [0.6, 1])))
    draw_top(cv, t)
    trust_meter(cv, t)
    tag(cv, t, S(21) + 0.3, S(22) + 0.3, "PASSWORD: \"PRIVACY\"", 560, col="ffd23f", size=54)
    tag(cv, t, S(26) + 0.4, S(27) + 0.4, "6 MONTHS AWAY", 560, col="ffffff", size=56)
    banner(cv, t, BUZZ3, 2.6, "Shopping App", "Your SECRET shopping order", "has been delivered 📦".replace(" 📦", ""))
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
