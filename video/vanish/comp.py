import json, math, os, subprocess, sys
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "video"))
from render import C, clamp, ss, ease_out_back, P, rad, poly, text, chip, pop, TF_BLACK, TF_B

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.path.join(HERE, "vo.json")))
SEGS, TOTAL = D["segs"], D["total"]
def S(i): return SEGS[i]["start"]
def E(i): return SEGS[i]["end"]
def lerp(a, b, t): return a + (b - a) * t

STARE = (E(7) + .05, S(8)); AWW = (S(10), E(10) + .2); WARM = (E(17) + .05, S(18)); THINK = (E(19) + .05, S(20))
DROP = (E(20) + .05, S(21)); ZOOM = (E(24) + .05, S(25)); FOLD = E(26) + .1; GRAB = (E(28) + .05, S(29))
BLACK = TOTAL - 0.45
ANGRY = (21, 23, 25, 27)

# ---------------------------------------------------------------- background (Blender, rendered on twos)
_cache = {}
def bg(cv, f):
    g = (f // 2) * 2
    for d in ("frames", "stills"):
        p = os.path.join(HERE, d, f"f_{g:05d}.png")
        if os.path.exists(p): break
        p = os.path.join(HERE, d, f"f_{f:05d}.png")
        if os.path.exists(p): break
    if p not in _cache:
        _cache.clear(); _cache[p] = skia.Image.open(p)
    cv.drawImage(_cache[p], 0, 0)

# ---------------------------------------------------------------- pieces
def heart_(cv, x, y, s, col="ff3b5c", a=1.0):
    p = skia.Path(); p.moveTo(x, y + s * 0.35)
    p.cubicTo(x - s * 1.1, y - s * 0.4, x - s * 0.5, y - s * 1.1, x, y - s * 0.5)
    p.cubicTo(x + s * 0.5, y - s * 1.1, x + s * 1.1, y - s * 0.4, x, y + s * 0.35); p.close()
    cv.drawPath(p, P(C(col, a))); cv.drawPath(p, P(C("141414", a), stroke=max(2, s * 0.12)))

def hearts(cv, t, t0, t1, cx, cy, n=9, seed=1):
    if not (t0 <= t < t1 + 0.6): return
    for k in range(n):
        ph = ((k * 0.37 + seed * 0.13) % 1)
        lt = t - t0 - ph * 0.6
        if lt < 0: continue
        u = lt / 1.6
        if u > 1: continue
        x = cx + 260 * math.sin(k * 2.1 + seed) + 30 * math.sin(lt * 4 + k)
        y = cy - 420 * u
        heart_(cv, x, y, 26 + 18 * ((k * 7) % 3), a=min(1, (1 - u) * 3) * min(1, lt * 6))

def stamp(cv, t, t0, label, x, y, col="e8262a", size=60, rot=-10):
    if t < t0: return
    k = 1 + 1.2 * max(0, 1 - (t - t0) * 5)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
    f = skia.Font(TF_BLACK, size); w = f.measureText(label) + 50
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -size * 0.85, w / 2, size * 0.45), 14, 14)
    cv.drawRRect(r, P(C("ffffff", 0.92))); cv.drawRRect(r, P(C(col), stroke=8))
    text(cv, label, 0, 0, size, C(col), tf=TF_BLACK)
    cv.restore()

def tag(cv, t, t0, t1, label, y, col="ffd23f", fg="141414", size=52, x=540):
    if t0 <= t < t1:
        a, k = pop(t, t0, 0.35); a = min(a, (t1 - t) / 0.15)
        chip(cv, x, y, label, a=a, scale=k, col=col, fg=fg, size=size)

def bubble(cv, t, t0, t1, label, x, y, col="ffffff", fg="141414", size=64, rot=-6):
    if t0 <= t < t1:
        a, k = pop(t, t0, 0.3); a = min(a, (t1 - t) / 0.15)
        cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(k, k)
        chip(cv, 0, 0, label, a=a, col=col, fg=fg, size=size)
        cv.restore()

def check(cv, x, y, s, a=1.0):
    p = skia.Path(); p.moveTo(x - s, y); p.lineTo(x - s * 0.3, y + s * 0.7); p.lineTo(x + s, y - s * 0.8)
    cv.drawPath(p, P(C("141414", a), stroke=s * 0.55)); cv.drawPath(p, P(C("23a455", a), stroke=s * 0.32))

def checklist(cv, t):
    t0, t1 = S(9) + 0.3, S(10) + 0.2
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.35); a = min(a, (t1 - t) / 0.15)
    items = ["HOUSE", "FRIENDS", "POLICE"]
    dur = E(9) - S(9)
    cv.save(); cv.translate(800, 1190); cv.rotate(4); cv.scale(k * 0.85, k * 0.85)
    cv.saveLayerAlpha(None, int(255 * a))
    r = skia.RRect.MakeRectXY(skia.Rect(-190, -150, 190, 170), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("fff8d6"))); cv.drawRRect(r, P(C("141414"), stroke=5))
    text(cv, "SEARCH PLAN", 0, -100, 34, C("e8262a"), tf=TF_BLACK)
    for n, it in enumerate(items):
        y = -30 + n * 70
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-160, y - 24, -114, y + 22), 6, 6), P(C("141414"), stroke=4))
        if t > S(9) + dur * (0.18 + 0.27 * n): check(cv, -137, y, 22)
        text(cv, it, -90, y + 14, 38, C("141414"), tf=TF_BLACK, align="l")
    cv.restore(); cv.restore()

def plate(cv, x, y, s):
    cv.drawOval(skia.Rect(x - 110 * s, y - 38 * s, x + 110 * s, y + 38 * s), P(C("ffffff"))); cv.drawOval(skia.Rect(x - 110 * s, y - 38 * s, x + 110 * s, y + 38 * s), P(C("141414"), stroke=5))
    cv.drawOval(skia.Rect(x - 80 * s, y - 26 * s, x + 80 * s, y + 24 * s), P(C("dfe6ee")))
    for (dx, dy) in ((-40, -6), (-20, -16), (0, -8), (-50, 4), (-28, 2)):
        cv.drawOval(skia.Rect(x + (dx - 18) * s, y + (dy - 10) * s, x + (dx + 18) * s, y + (dy + 10) * s), P(C("fdfbf2")))  # rice
    leg = skia.Path(); leg.addOval(skia.Rect(x + 4 * s, y - 40 * s, x + 74 * s, y + 10 * s))
    cv.drawPath(leg, P(C("b5651d"))); cv.drawPath(leg, P(C("141414"), stroke=4))
    cv.drawLine(x + 60 * s, y - 2 * s, x + 96 * s, y + 18 * s, P(C("141414"), stroke=16 * s)); cv.drawLine(x + 60 * s, y - 2 * s, x + 96 * s, y + 18 * s, P(C("fff2dc"), stroke=10 * s))
    for k in range(3):  # steam
        p = skia.Path(); bx = x - 40 * s + k * 40 * s; p.moveTo(bx, y - 50 * s)
        p.cubicTo(bx - 20 * s, y - 80 * s, bx + 20 * s, y - 100 * s, bx, y - 130 * s)
        cv.drawPath(p, P(C("ffffff", 0.8), stroke=6))

def thought(cv, t):
    t0, t1 = THINK[0] + 0.15, E(20) + 0.1
    if not (t0 <= t < t1): return
    a, k = pop(t, t0, 0.4); a = min(a, (t1 - t) / 0.12)
    cv.saveLayerAlpha(None, int(255 * a))
    for (bx, by, br) in ((330, 690, 12), (290, 645, 18)):
        cv.drawCircle(bx, by, br * k, P(C("ffffff"))); cv.drawCircle(bx, by, br * k, P(C("141414"), stroke=4))
    cv.save(); cv.translate(210, 500); cv.scale(k * 0.7, k * 0.7)
    pth = skia.Path()
    for (cx, cy, r) in ((-120, 0, 80), (-40, -60, 90), (70, -50, 90), (140, 10, 75), (60, 70, 85), (-60, 70, 80)):
        pth.addCircle(cx, cy, r)
    pth = skia.Op(pth, skia.Path(), skia.PathOp.kUnion_PathOp) or pth
    cv.drawPath(pth, P(C("000000", 0.3), blur=10)); cv.drawPath(pth, P(C("ffffff"))); cv.drawPath(pth, P(C("141414"), stroke=6))
    plate(cv, 10, 20, 1.0 + 0.04 * math.sin(t * 6))
    cv.restore(); cv.restore()

def tick_clock(cv, t):
    if not (THINK[0] <= t < THINK[1]): return
    a = min(1, (t - THINK[0]) * 6)
    cv.save(); cv.translate(880, 600)
    cv.drawCircle(0, 0, 56, P(C("ffffff", a))); cv.drawCircle(0, 0, 56, P(C("141414", a), stroke=6))
    ang = math.radians(-90 + 360 * int((t - THINK[0]) * 4) / 8)
    cv.drawLine(0, 0, 40 * math.cos(ang), 40 * math.sin(ang), P(C("e8262a", a), stroke=6))
    text(cv, "...", 0, 100, 44, C("ffffff", a), tf=TF_BLACK, stroke=10, stroke_col=C("141414", a))
    cv.restore()

# ---------------------------------------------------------------- HUD
TRAPS = [(DROP[0], 1), (ZOOM[0], 2), (S(27), 3)]
def traps(t):
    n, ta = 0, -9
    for a, m in TRAPS:
        if t >= a: n, ta = m, a
    return n, ta
ROM = [(0, 0.5), (S(5), 0.42), (S(7), 0.3), (S(9) + 0.5, 0.62), (S(10), 0.85), (S(11) + 0.5, 0.7), (S(15), 0.75), (S(17), 0.95), (S(19), 1.0),
       (DROP[0], 0.4), (S(23), 0.25), (ZOOM[0], 0.05), (S(26) + 1.0, 0.18), (S(27), 0.02), (GRAB[0], 0.0)]
def romance(t):
    v = ROM[0][1]
    for (a, b), (c, d) in zip(ROM, ROM[1:] + [(TOTAL + 1, ROM[-1][1])]):
        if a <= t: v = lerp(b, d, ss(c - 0.4, c, t)) if t >= c - 0.4 else b
    return v

def hud(cv, t):
    if not (S(0) + 0.3 <= t < BLACK): return
    al = min(1, (t - S(0) - 0.3) * 4)
    y0 = 304
    r = skia.RRect.MakeRectXY(skia.Rect(150, y0, 930, y0 + 96), 18, 18)
    cv.drawRRect(r, P(C("000000", 0.3 * al), blur=10)); cv.drawRRect(r, P(C("fffaf0", al))); cv.drawRRect(r, P(C("141414", al), stroke=5))
    text(cv, "TRAPS STEPPED ON", 345, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    n, ta = traps(t); k = 1 + 0.5 * max(0, 1 - (t - ta) * 4)
    for j in range(3):
        cx = 280 + j * 65; cy = y0 + 66
        cv.save(); cv.translate(cx, cy)
        if j < n:
            kk = k if j == n - 1 else 1; cv.scale(kk, kk)
            cv.drawCircle(0, 0, 22, P(C("e8262a", al))); cv.drawCircle(0, 0, 22, P(C("141414", al), stroke=4))
            text(cv, "!", 0, 12, 32, C("ffffff", al), tf=TF_BLACK)
        else:
            cv.drawCircle(0, 0, 22, P(C("dddddd", al))); cv.drawCircle(0, 0, 22, P(C("141414", 0.4 * al), stroke=3))
        cv.restore()
    cv.drawLine(540, y0 + 14, 540, y0 + 82, P(C("141414", 0.3 * al), stroke=3))
    text(cv, "ROMANCE METER", 735, y0 + 30, 22, C("141414", al), tf=TF_BLACK)
    lv = romance(t); bx0, bx1, by0, by1 = 575, 895, y0 + 46, y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("ffffff", al)))
    c2 = "ff4f8b" if lv > 0.6 else ("f39c12" if lv > 0.25 else "e8262a")
    if lv > 0.005: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0 + 4, by0 + 4, bx0 + 4 + (bx1 - bx0 - 8) * lv, by1 - 4), 7, 7), P(C(c2, al)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx0, by0, bx1, by1), 10, 10), P(C("141414", al), stroke=4))
    text(cv, f"{int(round(lv * 100))}%", (bx0 + bx1) / 2, by1 - 8, 26, C("141414", al), tf=TF_BLACK)

# ---------------------------------------------------------------- captions
HL = {0: {"SOMETHING?": "y"}, 2: {"DISAPPEARED?": "y"}, 3: {"WHERE?": "y"}, 4: {"ANYWHERE!": "y"}, 5: {"CALL": "y"}, 6: {"OFF?": "y"}, 7: {"AGAIN.": "b"},
      8: {"DANIEL!": "y", "LOOK": "y"}, 9: {"HOUSE,": "y", "FRIENDS,": "y", "POLICE…": "y"}, 10: {"AWW!": "y", "LOVE": "y"}, 11: {"LOCATION": "y", "HISTORY.": "y"},
      12: {"WHY?": "y"}, 13: {"TELLING": "y"}, 14: {"EVERYWHERE": "y"}, 15: {"PANIC.": "y"}, 16: {"AND?": "y"}, 17: {"MISS": "y", "TERRIBLY.": "y"}, 18: {"TERRIBLY?": "y"},
      19: {"VERY": "y", "TERRIBLY.": "y"}, 20: {"COOK.": "b"}, 21: {"EXCUSE": "y", "ME?!": "y"}, 22: {"GOOD": "y", "FOOD.": "y"}, 23: {"COOKING": "b", "ME?!": "y"},
      24: {"BOTH": "y", "EQUALLY.": "b"}, 25: {"EQUALLY?!": "b"}, 26: {"SLIGHTLY": "b", "MORE.": "y"}, 27: {"SLIGHTLY?!": "b"}, 28: {"TRAPS.": "y"}, 29: {"DISAPPEARING!": "y"}}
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
CAP_Y = 1520

def draw_caption(cv, t):
    for n, (a, b, words, who, i) in enumerate(CAPS):
        nxt = CAPS[n + 1][0] if n + 1 < len(CAPS) else b + 0.4
        if a <= t < min(b + 0.35, nxt):
            k = ease_out_back(min(1, (t - a) / 0.16), 2.2)
            ws = [w.upper() for w in words]
            size = 96 if i != 25 else 130
            f = skia.Font(TF_BLACK, size); gap = 26
            wid = lambda: sum(f.measureText(w) for w in ws) + gap * (len(ws) - 1)
            if wid() > 960:
                size *= 960 / wid(); f = skia.Font(TF_BLACK, size); gap *= size / 96
            tw = wid()
            jx = 6 * math.sin(t * 50) if i in ANGRY else 0
            cv.save(); cv.translate(540 + jx, CAP_Y); cv.scale(k, k)
            x = -tw / 2
            for w in ws:
                st = HL.get(i, {}).get(w); ww = f.measureText(w)
                if st == "b":
                    r = skia.RRect.MakeRectXY(skia.Rect(x - 12, -size * 0.78, x + ww + 12, size * 0.2), 14, 14)
                    cv.drawRRect(r, P(C("000000"), stroke=12)); cv.drawRRect(r, P(C("e8262a")))
                    cv.drawString(w, x, 0, f, P(C("ffffff")))
                else:
                    cv.drawString(w, x, 0, f, P(C("000000"), stroke=18))
                    cv.drawString(w, x, 0, f, P(C("ffd21f") if st == "y" else C("ffffff")))
                x += ww + gap
            cv.restore()
            chip(cv, 540, CAP_Y - 128 - (30 if i == 25 else 0), {"H": "SOPHIA", "G": "DANIEL"}[who], a=0.95, col="ffd23f" if who == "H" else "ffffff", fg="1a1a1a", size=30)
            return

TOP = ["When she asks \"What if I disappeared?\"", "\"I'D CALL AGAIN.\""]
def draw_top(cv, t):
    f = skia.Font(TF_B, 44)
    w = max(f.measureText(TOP[0]), skia.Font(TF_BLACK, 48).measureText(TOP[1])) + 70
    r = skia.RRect.MakeRectXY(skia.Rect(540 - w / 2, 150, 540 + w / 2, 286), 16, 16)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("ffffff")))
    text(cv, TOP[0], 540, 208, 44, C("111111"), tf=TF_B)
    text(cv, TOP[1], 540, 264, 48, C("e74c3c"), tf=TF_BLACK)

def render_frame(cv, fi):
    t = fi / FPS
    bg(cv, fi)
    # grade / vignette
    red = ZOOM[0] <= t < S(26)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1300, [C("000000", 0), C("3a0808" if red else "100810", 0.55 if red else 0.28)], [0.5, 1])))
    if ZOOM[0] + 0.25 <= t < ZOOM[0] + 0.33 or DROP[0] <= t < DROP[0] + 0.06: cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 0.7)))
    if WARM[0] <= t < S(18) + 0.3:  # warm glow
        cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(700, 900, 900, [C("ff9ec4", 0.22), C("ff9ec4", 0)], [0, 1])))
    draw_top(cv, t)
    hud(cv, t)
    tag(cv, t, S(5) + 0.2, E(5) + 0.4, "PLAN A: CALL HER", 486, col="ffffff", size=48)
    tag(cv, t, S(7) + 0.3, STARE[1], "PLAN B: CALL AGAIN", 486, col="ffffff", size=48)
    bubble(cv, t, STARE[0] + 0.1, STARE[1], "*STARES*", 760, 760, col="8fd3ff", size=52, rot=6)
    checklist(cv, t)
    hearts(cv, t, AWW[0], AWW[1], 760, 1150, seed=1)
    tag(cv, t, S(11) + 0.6, E(11) + 0.4, "WAIT... LOCATION HISTORY?", 486, col="6c4bd8", fg="ffffff", size=46)
    hearts(cv, t, WARM[0], S(18) + 0.4, 760, 1150, n=12, seed=2)
    tag(cv, t, E(17) - 0.2, S(19), "ROMANCE +100", 486, col="ff4f8b", fg="ffffff", size=52)
    thought(cv, t)
    if DROP[0] <= t < S(22): stamp(cv, t, DROP[0], "RECORD SCRATCH", 540, 1300, col="141414", size=56, rot=-6)
    tag(cv, t, DROP[0] + 0.1, E(23) + 0.3, "TRAP #1: THE COOKING", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, E(25) + 0.1, S(27), "TRAP #2: \"EQUALLY\"", 486, col="e8262a", fg="ffffff", size=50)
    tag(cv, t, S(27), E(28) + 0.2, "TRAP #3: \"SLIGHTLY\"", 486, col="e8262a", fg="ffffff", size=50)
    bubble(cv, t, GRAB[0] + 0.3, S(29) + 1.0, "PILLOW EQUIPPED", 760, 1250, col="ff9ec4", size=56, rot=-7)
    tag(cv, t, E(29) - 0.3, BLACK, "DANIEL HAS DISAPPEARED", 486, col="141414", fg="ffffff", size=50)
    draw_caption(cv, t)
    if t >= BLACK - 0.3: cv.drawRect(skia.Rect(0, 0, W, H), P(C("000000", min(1, (t - BLACK + 0.3) / 0.3))))

def worker(args):
    k, f0, f1, out = args
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    surf = skia.Surface(W, H)
    for fi in range(f0, f1):
        cv = surf.getCanvas(); cv.clear(C("000000"))
        render_frame(cv, fi)
        ff.stdin.write(surf.makeImageSnapshot().toarray().tobytes())
    ff.stdin.close(); ff.wait()
    return out

if __name__ == "__main__":
    if sys.argv[1] == "still":
        surf = skia.Surface(W, H)
        for fs in sys.argv[2:]:
            cv = surf.getCanvas(); cv.clear(C("000000"))
            render_frame(cv, int(fs))
            surf.makeImageSnapshot().save(os.path.join(HERE, f"comp_{fs}.png"), skia.kPNG)
    else:
        from multiprocessing import Pool
        N = int(TOTAL * FPS); nw = 4; step = N // nw
        jobs = [(k, k * step, N if k == nw - 1 else (k + 1) * step, os.path.join(HERE, f"part{k}.mp4")) for k in range(nw)]
        with Pool(nw) as p: outs = p.map(worker, jobs)
        with open(os.path.join(HERE, "parts.txt"), "w") as f:
            for o in outs: f.write(f"file '{o}'\n")
        print("frames", N)
