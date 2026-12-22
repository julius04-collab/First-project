import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When he doesn't know how to take pictures…", "\"WHO TOOK THIS PICTURE?!\""]

# ---------------------------------------------------------------- beats
CLICK1 = E(3) + 0.3
CLICK2 = E(7) + 0.3
TAKE = E(13) - 0.2               # she takes the phone, shows him, gives it back
CLICK3 = E(14) + 0.35
SELFIE1 = E(19) + 0.35
STEPIN = (E(23) + 0.05, E(23) + 0.6)
SELFIE2 = E(23) + 0.9
ANGRY.update({5, 8, 10, 12, 15, 17, 24})

HX, GX = 290.0, 790.0
POS["H"] = [(0, 0, HX, HX, 1.0, 1.0)]
POS["G"] = [(0, 0, GX, GX, 1.0, 1.0)]
move("H", S(13), S(13) + 0.8, 560.0)
move("H", E(14) - 0.1, E(14) + 0.3, 400.0)
move("G", STEPIN[0], STEPIN[1], 600.0)

def his_phone(t): return t < TAKE or (S(14) + 0.6 <= t < E(15))
def her_phone(t): return TAKE <= t < S(14) + 0.6 or t >= E(18)

# ---------------------------------------------------------------- acting
POSE_V = dict(handR=(140, -180), handL=(-60, 130))
SHOOT = dict(handR=(-90, -100), handL=(-150, -110))
act("H", 0, "sweet", "hips", tilt=8)
act("G", 0, "smile", "rest", look=(-1.0, 0.0))
act("G", S(1), "proud", "chest", shades=True)
act("H", S(2), "sweet", "rest", **POSE_V, tilt=10)
act("G", S(3), "smug", "rest", **SHOOT, shades=True, look=(-1.0, 0.0))
act("H", CLICK1 - 0.2, "happy", "rest", **POSE_V, tilt=10)
act("H", S(4), "n", "rest")
act("H", S(5), "mad", "both_up")
act("G", S(5), "shock", "rest", shades=True)
act("G", S(6), "smile", "shrug", shades=True)
act("H", S(7), "angry", "point", handR=(200, -40))
act("G", E(7) - 0.4, "flat", "rest", **SHOOT, shades=True)
act("H", CLICK2 - 0.3, "happy", "rest", **POSE_V, tilt=10)
act("H", S(8), "mad", "both_up")
act("G", S(9), "nervous", "shrug", shades=True)
act("H", S(10), "mad", "up")
act("G", S(11), "smile", "rest", shades=True)
act("H", S(12), "mad", "both_up")
act("H", S(13), "angry", "rest", handR=(150, -60))
act("H", TAKE, "flat", "rest", handR=(60, -110), handL=(20, -100), look=(1.0, 0.4))
act("H", S(14), "n", "rest", handR=(200, -60))
act("G", S(14) + 0.6, "flat", "rest", **SHOOT, shades=True)
act("H", CLICK3 - 0.4, "happy", "rest", **POSE_V, tilt=10)
act("H", S(15), "mad", "both_up")
act("G", S(16), "smile", "chest", shades=True)
act("H", S(17), "mad", "up")
act("G", S(18), "nervous", "shrug", shades=True)
act("H", S(19), "dead", "rest", handR=(150, -60))
act("H", E(19), "happy", "rest", handR=(150, -220), handL=(-60, 130), look=(0.6, -0.6), tilt=10)
act("H", SELFIE1 + 0.3, "sweet", "rest", handR=(60, -100), handL=(20, -100), look=(0.6, 0.4))
act("G", S(20), "love", "rest", shades=False)
act("H", S(21), "smug", "rest", handR=(60, -100))
act("G", S(22), "smile", "pray")
act("H", S(23), "sweet", "rest", handR=(60, -100))
act("H", STEPIN[1] - 0.1, "happy", "rest", handR=(150, -220), look=(0.6, -0.6), tilt=10)
act("G", STEPIN[1] - 0.1, "happy", "rest", eyes="closed", mouth="grin", look=(-0.5, -0.4), tilt=-8)
act("H", SELFIE2 + 0.3, "mad", "rest", handR=(60, -100), look=(1.0, 0.0))
act("G", SELFIE2 + 0.3, "smile", "rest", look=(-1.0, 0.0))
act("G", S(25), "smug", "chest", look=(0.0, 0.1))

# ---------------------------------------------------------------- set: sunset promenade
def scene_bg(cv, x0, y0, x1, y1, t=0):
    cv.drawRect(skia.Rect(x0, y0, x1, y1), P(0, shader=lin(0, y0, 0, y1, [C("ff9a5a"), C("ffcf8a"), C("ffe7c2")])))
    hy = y0 + (y1 - y0) * 0.55
    cv.drawCircle((x0 + x1) / 2 + (x1 - x0) * 0.18, hy - (y1 - y0) * 0.06, (x1 - x0) * 0.12, P(C("fff2a0")))
    cv.drawRect(skia.Rect(x0, hy, x1, y1), P(0, shader=lin(0, hy, 0, y1, [C("4aa8d8"), C("2b6fa8")])))
    for j in range(6):
        yy = hy + 20 + j * (y1 - hy) / 7
        cv.drawLine(x0 + (j * 97) % 200, yy, x0 + (j * 97) % 200 + (x1 - x0) * 0.25, yy, P(C("ffffff", 0.35), stroke=4))

def palm(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    p = skia.Path(); p.moveTo(0, 0); p.quadTo(30, -200, -10, -420)
    cv.drawPath(p, P(INK, stroke=34)); cv.drawPath(p, P(C("8a5a3a"), stroke=24))
    for a in (-150, -110, -60, -20, 30):
        cv.save(); cv.translate(-10, -420); cv.rotate(a)
        lf = skia.Path(); lf.moveTo(0, 0); lf.quadTo(90, -40, 200, 10); lf.quadTo(90, 10, 0, 0)
        cv.drawPath(lf, P(C("3fa65a"))); cv.drawPath(lf, P(INK, stroke=5)); cv.restore()
    cv.restore()

def draw_room(cv, t):
    scene_bg(cv, 0, 0, W, 1450, t)
    palm(cv, 120, 1450, 1.2); palm(cv, 980, 1450, 1.0)
    cv.drawRect(skia.Rect(0, 1380, W, 1420), P(C("ffffff"))); cv.drawRect(skia.Rect(0, 1380, W, 1420), P(INK, stroke=4))
    for x in range(20, W, 90): cv.drawRect(skia.Rect(x, 1300, x + 14, 1390), P(C("ffffff"))); cv.drawRect(skia.Rect(x, 1300, x + 14, 1390), P(INK, stroke=3))
    cv.drawRect(skia.Rect(0, 1295, W, 1315), P(C("ffffff"))); cv.drawRect(skia.Rect(0, 1295, W, 1315), P(INK, stroke=3))
    cv.drawRect(skia.Rect(0, 1420, W, H), P(C("e8c49a")))
    for i in range(0, W, 140): cv.drawLine(i, 1420, i - 60, H, P(C("d9b088"), stroke=4))
def draw_couch(cv): pass
def couch_front(cv): pass

# ---------------------------------------------------------------- props
def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ga, gb = hands_world(gx, us, False); ha, hb = hands_world(hx, gs, True)
    if his_phone(t):
        mx, my = (ga[0] + gb[0]) / 2, (ga[1] + gb[1]) / 2
        if (S(14) + 0.6 <= t < CLICK3 + 0.2):
            mx += 10 * math.sin(t * 40); my += 8 * math.cos(t * 33)
        phone(cv, mx, my - 10, rot=90, back=True); hand_dot(cv, ga); hand_dot(cv, gb)
    if her_phone(t):
        phone(cv, hb[0], hb[1] - 30, rot=-6, back=hb[1] < 800, glow=hb[1] >= 800); hand_dot(cv, hb)
    if S(14) + 0.6 <= t < CLICK3:
        for j in range(3):
            q = ((t * 1.2 + j / 3) % 1); cv.drawCircle(gx - 60 - 60 * q, 760 + 10 * j, 10 + 16 * q, P(C("ffffff", 0.7 * (1 - q))))
    if S(1) <= t < E(1) + 0.2: sparkles(cv, t, gx, 860, 160)
    if S(20) <= t < E(20) + 0.2: floating_hearts(cv, t, gx, 860, 3)

# ---------------------------------------------------------------- photos
def mini_person(cv, t, x, y, s, kind="girl", **kw):
    st = dict(handL=(60, 150), handR=(-60, 150), look=(0, 0), brows=(14, 14), mouth="grin", eyes="happy", rise=1.0, tilt=6, lean=0, amp=0)
    if kind == "girl": st.update(dict(POSE_V))
    st.update(kw)
    cv.save(); cv.translate(x, y); cv.scale(s, s); MV.draw_person(cv, t, st, 0, kind); cv.restore()

def photo(cv, t, n):
    W2, H2 = 300, 380
    cv.save(); cv.clipRect(skia.Rect(-W2, -H2, W2, H2))
    if n == 1:
        scene_bg(cv, -W2, -H2, W2, H2); mini_person(cv, t, -40, -H2 - 40 - 761 * 0.62, 0.62)
    elif n == 2:
        scene_bg(cv, -W2, -H2, W2, H2); palm(cv, -220, H2, 0.6); mini_person(cv, t, 200, 180 - 1600 * 0.06, 0.06)
    elif n == 3:
        cv.saveLayer(skia.Rect(-W2, -H2, W2, H2), skia.Paint(ImageFilter=skia.ImageFilters.Blur(14, 14)))
        scene_bg(cv, -W2, -H2, W2, H2); mini_person(cv, t, 0, -150 - 761 * 0.5, 0.5); mini_person(cv, t, 30, -150 - 761 * 0.5, 0.5)
        cv.restore()
    elif n == 4:
        scene_bg(cv, -W2, -H2, W2, H2); mini_person(cv, t, 0, -60 - 761 * 1.25, 1.25, eyes="happy", mouth="grin")
        sparkles(cv, t, 0, -120, 200, 6, "ffffff")
    elif n == 5:
        scene_bg(cv, -W2, -H2, W2, H2)
        mini_person(cv, t, 140, -40 - 761, 1.0, "guy", eyes="closed", mouth="grin", tilt=-10, grass="mouth")
        mini_person(cv, t, -120, -20 - 761, 1.0, eyes="happy", mouth="grin")
    cv.restore()
    cv.drawRect(skia.Rect(-W2, -H2, W2, H2), P(INK, stroke=4))

CAPT = {1: "#1: HEADLESS", 2: "#2: WHERE'S SOPHIA?", 3: "#3: EARTHQUAKE MODE", 4: "#4: PERFECT", 5: "#5: SLEEPING BEAUTY"}
def polaroid(cv, t, t0, t1, n, x=540, y=900, rot=-3):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, x, y, rot, 0.85)
    r = skia.Rect(-340, -420, 340, 520)
    cv.drawRect(r, P(C("000000", 0.35), blur=16)); cv.drawRect(r, P(C("ffffff"))); cv.drawRect(r, P(INK, stroke=6))
    photo(cv, t, n)
    text(cv, CAPT[n], 0, 470, 50, C("e8262a" if n in (1, 2, 3, 5) else "23a455"), tf=TF_BLACK)
    if n == 2 and t >= S(12):
        cv.drawLine(120, 0, 190, 90, P(C("e8262a"), stroke=10)); text(cv, "YOU", 90, -10, 54, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def flash(cv, t):
    for c_ in (CLICK1, CLICK2, CLICK3, SELFIE1, SELFIE2):
        if c_ <= t < c_ + 0.25:
            cv.drawRect(skia.Rect(0, 0, W, H), P(C("ffffff", 1 - (t - c_) / 0.25)))

HUD = dict(labels=("DANIEL'S PHOTO SKILLS", "SOPHIA'S PATIENCE"), t0=S(0) + 0.2,
           keys=([(0, 0.5), (S(1), 1.0), (S(5), 0.3), (S(8), 0.15), (S(15), 0.05), (SELFIE2 + 0.3, 0.0)],
                 [(0, 0.9), (S(5), 0.6), (S(8), 0.4), (S(12), 0.25), (S(15), 0.12), (S(17), 0.05), (S(20), 0.4), (S(24), 0.0)]))

def OVERLAY(cv, t):
    tag(cv, t, S(1) + 0.4, E(1) + 0.3, "*PROFESSIONAL MODE*", 486, col="141414", fg="ffd23f")
    tag(cv, t, CLICK1, S(4), "*CLICK*", 486, col="ffffff", fg="141414")
    polaroid(cv, t, S(5) - 0.1, E(6) + 0.3, 1)
    polaroid(cv, t, S(8) - 0.1, E(12) + 0.3, 2)
    tag(cv, t, TAKE, S(14), "*SHOWS HIM HOW*", 486, col="23a455", fg="ffffff")
    polaroid(cv, t, S(15) - 0.1, E(18) + 0.2, 3)
    stamp(cv, t, S(16) + 0.4, E(16) + 0.4, "BREATHING", 760, 1180, col="3a7bd5", size=60, rot=8) if False else None
    polaroid(cv, t, SELFIE1 + 0.2, E(21) + 0.2, 4, rot=3)
    polaroid(cv, t, SELFIE2 + 0.2, E(25) + 0.2, 5, rot=-3)
    flash(cv, t)
    tag(cv, t, E(25) + 0.25, BLACK, "PHOTOGRAPHER: FIRED", 486, col="e8262a", fg="ffffff", size=50)

PUNCH = [(S(5), 0.14), (S(10), 0.1), (S(12), 0.1), (S(17), 0.12), (S(24), 0.1)]
SHAKE = [(S(5), 12), (S(10), 10), (S(12), 10), (S(17), 12)]
def G_CU(t, z=1.85):
    x, r = pos("G", t); return (z * 0.82, x - 20, 900)
def H_CU(t, z=1.85):
    x, r = pos("H", t); return (z * 0.82, max(x + 20, 400), 900)
CAM = [(0, S(0) + 0.5, lambda t: (1.05, 540, 1000)),
       (CLICK1 - 0.4, S(5), lambda t: (1.1, 540, 1000)),
       (CLICK2 - 0.4, S(8), lambda t: (1.1, 540, 1000)),
       (TAKE - 0.2, S(14) + 0.6, lambda t: (1.2, 640, 960)),
       (S(14) + 0.6, S(15), lambda t: (1.1, 540, 1000)),
       (STEPIN[0], S(24), lambda t: (1.25, 500, 960)),
       (S(25), TOTAL, lambda t: G_CU(t, lerp(1.85, 2.2, ss(S(25), TOTAL, t))))]

def MUSIC():
    return [("sweet", 0, S(5), 0.5), ("bouncy", S(5), S(19), 0.5), ("romantic", SELFIE1, S(22), 0.5), ("sweet", S(22), S(24), 0.45), ("bouncy", S(24), TOTAL, 0.5)]
def SFX():
    out = [("chime", S(1) + 0.3, 0.06)]
    for c_ in (CLICK1, CLICK2, CLICK3, SELFIE1, SELFIE2):
        out += [("tick", c_, 0.15, 900), ("whoosh", c_, 0.12, 0.3)]
    out += [("thud", S(5), 0.45, 60), ("pop", S(5) - 0.1, 0.15), ("pop", S(8) - 0.1, 0.15), ("thud", S(10), 0.35, 70), ("boing", S(12) + 0.2, 0.2),
            ("pop", S(15) - 0.1, 0.15), ("gasp", S(16) + 0.1, 0.15), ("thud", S(17), 0.4, 60), ("chime", SELFIE1 + 0.2, 0.08),
            ("steps", STEPIN[0], STEPIN[1], 0.15, 0.12), ("pop", SELFIE2 + 0.2, 0.15), ("thud", S(24), 0.4, 70), ("sad_trombone", E(25) + 0.2, 0.15)]
    return out

if __name__ == "__main__":
    main()
