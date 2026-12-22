import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When you can't agree on what to watch…", "\"JUST PICK SOMETHING!\""]

# ---------------------------------------------------------------- beats
PICK = E(18) + 0.15
DROP = (E(21) + 0.1, E(21) + 0.5)
CLOCK = (E(22) + 0.1, S(23))
LIE = (E(25) + 0.1, E(25) + 0.7)
ANGRY.update({15, 20})
PIV = (520.0, 1290.0)

# posters: (shown from, rejected at, title, colours, kind)
POSTERS = [(S(3), S(4), "BOOM BOOM 3", ("e8262a", "ff8a3c"), "action"),
           (S(7), S(8), "LAUGH CLUB", ("ffd23f", "ff9db0"), "comedy"),
           (S(9), S(10), "THE BASEMENT", ("1a1a24", "3a1a40"), "horror"),
           (S(11), S(12), "PENGUINS: VOL. 7", ("bfe6ff", "ffffff"), "doc"),
           (S(13), S(14), "RAINY TUESDAY", ("6b6f7a", "9aa0ad"), "sad"),
           (PICK, S(19), "BOOM BOOM 4", ("e8262a", "ff8a3c"), "action")]

# ---------------------------------------------------------------- acting
REMOTE = dict(handR=(60, -40))
act("H", 0, "happy", "rest")
act("H", S(0), "happy", "both_up")
act("G", 0, "happy", "rest", **REMOTE)
act("G", S(1), "proud", "rest", handR=(90, -110))
act("H", S(2), "sus", "rest", handL=(120, 60), look=(1.0, 0.3))
act("G", S(3), "smug", "rest", handR=(120, -60), look=(-0.5, -0.3))
act("H", S(4), "sweet", "chest")
act("G", S(5), "dead", "rest", **REMOTE)
act("H", S(6), "sus", "fold")
act("G", S(7), "smile", "rest", handR=(120, -60), look=(-0.5, -0.3))
act("H", S(8), "flat", "fold")
act("G", S(9), "smug", "rest", handR=(120, -60), look=(-0.5, -0.3), brows=(-10, 16))
act("H", S(10), "shock", "fold")
act("G", S(11), "n", "rest", handR=(120, -60), look=(-0.5, -0.3))
act("H", S(12), "dead", "fold", eyes="closed")
act("G", S(13), "nervous", "rest", handR=(120, -60), look=(-0.5, -0.3))
act("H", S(14), "sad", "fold")
act("G", S(15), "mad", "both_up", handR=(60, -210))
act("H", S(16), "flat", "shrug")
act("G", S(17), "shock", "rest", **REMOTE)
act("H", S(18), "smile", "rest")
act("G", E(18), "happy", "rest", handR=(120, -60), look=(0.0, -0.4))
act("H", S(19), "shock", "point", handR=(200, -80))
act("G", S(20), "mad", "both_up", handR=(60, -210))
act("H", S(21), "smug", "fold")
act("G", DROP[0], "dead", "rest", handR=(-40, 150))
act("G", S(22), "dead", "facepalm")
act("H", CLOCK[0], "shock", "rest", look=(0.4, -0.8))
act("H", S(23), "shock", "rest")
act("G", S(24), "happy", "both_up")
act("H", S(25), "sweet", "rest", eyes="closed")
act("H", LIE[0], "sweet", "rest", eyes="closed", handL=(20, 110), handR=(-20, 110))
act("G", S(26), "shock", "shrug")
act("H", S(27), "sweet", "rest", eyes="closed", mouth="smile", handL=(20, 110), handR=(-20, 110))
act("G", S(28), "love", "rest", handR=(60, -60), look=(0.4, 0.5))
act("G", E(28) + 0.2, "smile", "rest", handR=(60, -60), look=(0.0, 0.1))

def remote_held(t): return t < DROP[0]
_soph_base = soph_state
def soph_state(t):
    st = _soph_base(t)
    if t >= LIE[0]:
        q = ss(*LIE, t)
        st.update(rot=(lerp(0, -90, q), lerp(300, PIV[0], q), lerp(1327, PIV[1], q)), rise=lerp(0, 1, q), layer="front")
    return st

# ---------------------------------------------------------------- props
def remote(cv, x, y, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    r = skia.RRect.MakeRectXY(skia.Rect(-16, -56, 16, 40), 12, 12)
    cv.drawRRect(r, P(C("2b2b38"))); cv.drawRRect(r, P(INK, stroke=4))
    cv.drawCircle(0, -36, 7, P(C("e8262a")))
    for j in range(3): cv.drawCircle(-6, -14 + j * 16, 4, P(C("9aa0ad"))); cv.drawCircle(6, -14 + j * 16, 4, P(C("9aa0ad")))
    cv.restore()

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; ga, gb = hands_world(gx, us, False)
    if remote_held(t):
        remote(cv, gb[0], gb[1] - 26, 10); hand_dot(cv, gb)
    else:
        q = ss(*DROP, t); remote(cv, lerp(gb[0] if False else 720, 700, q), lerp(1150, 1330, q), 80 * q)
    if t >= LIE[1]:
        zx = 160
        for j in range(3):
            q = ((t * 0.7) + j / 3) % 1; f = skia.Font(TF_BLACK, 40 + 30 * q); al = min(1, q * 4) * (1 - q)
            cv.save(); cv.translate(zx + 50 * q, 1150 - 160 * q); cv.drawString("z", 0, 0, f, P(C("ffffff", al), stroke=8)); cv.drawString("z", 0, 0, f, P(C("3b6fd8", al))); cv.restore()
    # TV glow on faces
    cv.drawRect(skia.Rect(0, 0, W, H), P(C("7cc8ff", 0.04 + 0.02 * math.sin(t * 5))))

# ---------------------------------------------------------------- inserts
def poster(cv, t, x, y, title, cols, kind, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    r = skia.Rect(-150, -220, 150, 220)
    cv.drawRect(r, P(0, shader=lin(0, -220, 0, 220, [C(cols[0]), C(cols[1])])))
    if kind == "action":
        for j in range(9):
            a_ = j * 0.7; cv.drawLine(0, -20, 140 * math.cos(a_), -20 + 140 * math.sin(a_), P(C("ffd23f"), stroke=18))
        cv.drawCircle(0, -20, 60, P(C("ffd23f")))
    elif kind == "comedy":
        cv.drawCircle(0, -40, 80, P(C("ffffff"))); cv.drawCircle(0, -40, 80, P(INK, stroke=5))
        p = skia.Path(); p.moveTo(-40, -20); p.quadTo(0, 30, 40, -20); cv.drawPath(p, P(INK, stroke=8))
        for k in (-1, 1): cv.drawCircle(k * 26, -64, 9, P(INK))
    elif kind == "horror":
        for k in (-1, 1): cv.drawCircle(k * 40, -40, 20, P(C("e8262a"))); cv.drawCircle(k * 40, -40, 30, P(C("e8262a", 0.3), blur=10))
        cv.drawRect(skia.Rect(-150, 60, 150, 220), P(C("000000", 0.6)))
    elif kind == "doc":
        for k in (-60, 0, 60):
            cv.drawOval(skia.Rect(k - 26, -80, k + 26, 20), P(C("141414"))); cv.drawOval(skia.Rect(k - 16, -60, k + 16, 14), P(C("ffffff")))
            cv.drawCircle(k, -88, 18, P(C("141414")))
    else:
        for j in range(30): cv.drawLine((j * 37) % 300 - 150, (j * 53) % 300 - 200, (j * 37) % 300 - 160, (j * 53) % 300 - 170, P(C("dfe6f2", 0.7), stroke=3))
        cv.drawCircle(0, 10, 40, P(C("ffffff", 0.7)))
        p = skia.Path(); p.moveTo(-14, 30); p.quadTo(0, 18, 14, 30); cv.drawPath(p, P(INK, stroke=4))
    cv.drawRect(skia.Rect(-150, 120, 150, 220), P(C("000000", 0.55)))
    f = skia.Font(TF_BLACK, 40)
    while f.measureText(title) > 270: f = skia.Font(TF_BLACK, f.getSize() - 2)
    w = f.measureText(title); cv.drawString(title, -w / 2, 186, f, P(C("ffffff")))
    cv.drawRect(r, P(INK, stroke=6))
    cv.restore()

def tv(cv, t):
    cur = None
    for p_ in POSTERS:
        if p_[0] <= t: cur = p_
    if cur is None or not (S(3) - 0.1 <= t < E(19) + 0.6) or (E(6) <= t < S(7)) or (S(15) <= t < PICK - 0.2): return
    ts = cur[0]
    a = clamp((t - S(3) + 0.1) / 0.2) if t < S(3) + 0.2 else 1
    cv.save(); cv.translate(880, 1140); cv.rotate(4); cv.scale(0.56, 0.56)
    body = skia.RRect.MakeRectXY(skia.Rect(-250, -310, 250, 310), 24, 24)
    cv.drawRRect(body, P(C("000000", 0.35), blur=16)); cv.drawRRect(body, P(C("1d1d26")))
    text(cv, "MOVIE NIGHT", 0, -262, 36, C("ff6b6b"), tf=TF_BLACK)
    k = ease_out_back(min(1, (t - ts) / 0.25), 1.8)
    cv.save(); cv.translate(0, 30); cv.scale(k, k); poster(cv, t, 0, 0, *cur[2:]); cv.restore()
    if t >= cur[1]:
        kk = 1 + 1.2 * max(0, 1 - (t - cur[1]) * 5)
        cv.save(); cv.translate(0, 30); cv.scale(kk, kk)
        for d in (1, -1):
            cv.drawLine(-120, -120 * d, 120, 120 * d, P(C("ffffff"), stroke=46)); cv.drawLine(-120, -120 * d, 120, 120 * d, P(C("e8262a"), stroke=30))
        cv.restore()
    cv.restore()

def paint_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1080, -5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-220, -200, 220, 200), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRect(skia.Rect(-160, -120, 160, 100), P(C("8fd3c7"))); cv.drawRect(skia.Rect(-160, -120, 160, 100), P(INK, stroke=4))
    for j in range(4):
        q = ((t * 0.4 + j / 4) % 1); cv.drawOval(skia.Rect(-120 + j * 70, -110 + 180 * q, -100 + j * 70, -80 + 180 * q), P(C("6fbfb0")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-200, -190, -70, -140), 10, 10), P(C("e8262a"))); text(cv, "LIVE", -135, -152, 34, C("ffffff"), tf=TF_BLACK)
    text(cv, "PAINT DRYING", 0, 160, 40, C("141414"), tf=TF_BLACK)
    card_out(cv)

def clock_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 900, 0, 0.9)
    cv.drawCircle(0, 0, 230, P(C("000000", 0.3), blur=14)); cv.drawCircle(0, 0, 220, P(C("ffffff"))); cv.drawCircle(0, 0, 220, P(INK, stroke=10))
    for j in range(12):
        a_ = j / 12 * 2 * math.pi; cv.drawLine(190 * math.cos(a_), 190 * math.sin(a_), 210 * math.cos(a_), 210 * math.sin(a_), P(INK, stroke=8))
    q = clamp((t - t0) / max(0.1, t1 - t0))
    mm = -math.pi / 2 + q * 2 * math.pi * 1.0; hh = -math.pi / 2 + (8 + q) / 12 * 2 * math.pi
    cv.drawLine(0, 0, 110 * math.cos(hh), 110 * math.sin(hh), P(INK, stroke=16)); cv.drawLine(0, 0, 170 * math.cos(mm), 170 * math.sin(mm), P(C("e8262a"), stroke=10))
    text(cv, "1 HOUR LATER", 0, 300, 70, C("ffffff"), tf=TF_BLACK, stroke=0)
    card_out(cv)

def committee_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1080, 4, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-230, -190, 230, 190), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("1f2a44"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "MOVIE SELECTION", 0, -120, 38, C("ffd23f"), tf=TF_BLACK); text(cv, "COMMITTEE", 0, -76, 38, C("ffd23f"), tf=TF_BLACK)
    text(cv, "Members: 0", 0, 10, 36, C("ffffff"), tf=TF_B); text(cv, "Next meeting:", 0, 70, 36, C("ffffff"), tf=TF_B); text(cv, "never", 0, 120, 40, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

HUD = dict(labels=("MOVIE NIGHT MOOD", "TIME WASTED"), t0=S(0) + 0.2,
           keys=([(0, 0.95), (S(4), 0.8), (S(6), 0.65), (S(8), 0.55), (S(10), 0.45), (S(12), 0.35), (S(14), 0.2), (S(19), 0.1), (S(23), 0.05), (S(25), 0.0)],
                 [(0, 0.02), (S(4), 0.1), (S(8), 0.25), (S(12), 0.4), (S(15), 0.55), (S(20), 0.7), (CLOCK[0] + 0.6, 1.0)]),
           inv=(False, True), hide=[(CLOCK[0], CLOCK[1])])

def OVERLAY(cv, t):
    tv(cv, t)
    paint_card(cv, t, S(5) + 1.0, E(6) + 0.1)
    stamp(cv, t, S(15) + 1.5, E(15) + 0.5, "NOT A CHILD", 400, 1180, col="3a7bd5", size=58, rot=-8)
    stamp(cv, t, S(17) + 0.2, E(18) + 0.4, "PERMISSION GRANTED", 540, 1180, col="23a455", size=52, rot=-6)
    tag(cv, t, DROP[0], S(22), "*DROPS THE REMOTE*", 486, col="141414", fg="ffffff")
    committee_card(cv, t, S(22) + 0.8, E(22) + 0.2)
    clock_card(cv, t, CLOCK[0], CLOCK[1])
    tag(cv, t, LIE[0], S(26), "*LIES DOWN*", 486, col="3a7bd5", fg="ffffff")
    stamp(cv, t, S(27) + 1.0, E(27) + 0.4, "1 HOUR OF SCROLLING", 540, 1180, col="8a3aff", size=48, rot=-6)
    tag(cv, t, E(28) + 0.2, BLACK, "MOVIES WATCHED: 0", 486, col="141414", fg="ffd23f", size=50)

DIM = [CLOCK]
PUNCH = [(S(15), 0.12), (S(19), 0.08), (S(20), 0.12)]
SHAKE = [(S(15), 10), (S(20), 14)]
CAM = [(0, S(0), lambda t: (1.12, 540, 1040)),
       (S(3), E(14) + 0.3, lambda t: (1.15, 520, 1020)),
       (PICK - 0.3, S(19) + 0.6, lambda t: (1.15, 520, 1020)),
       (CLOCK[0], S(24), lambda t: (1.12, 540, 1040)),
       (LIE[0], S(27), lambda t: (1.2, 540, 1040)),
       (S(28), TOTAL, lambda t: G_CU(t, lerp(1.7, 2.0, ss(S(28), TOTAL, t))))]

def MUSIC():
    return [("sweet", 0, S(3), 0.5), ("bouncy", S(3), S(15), 0.5), ("tension", S(16), DROP[1], 0.45), ("bouncy", DROP[1], S(25), 0.45), ("romantic", LIE[0], TOTAL, 0.5)]
def SFX():
    out = [("chime", S(0), 0.06), ("pop", S(5) + 1.0, 0.15)]
    for (a, b, *_r) in POSTERS:
        out += [("tick", a, 0.1, 1700), ("whoosh", a, 0.18, 0.2), ("thud", b, 0.3, 90), ("pop", b + 0.02, 0.12)]
    out += [("thud", S(15), 0.4, 70), ("chime", S(17) + 0.2, 0.06), ("thud", S(20), 0.45, 60), ("thud", DROP[1], 0.3, 120),
            ("pop", S(22) + 0.8, 0.15), ("whoosh", CLOCK[0], 0.3, 0.4), ("chime", CLOCK[0] + 0.3, 0.06), ("whoosh", LIE[0], 0.3, 0.3),
            ("pop", S(27) + 1.0, 0.15), ("chime", E(28) + 0.1, 0.06)]
    return out

if __name__ == "__main__":
    main()
