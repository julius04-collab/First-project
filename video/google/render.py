import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When he tries to win an argument with Google…", "\"LET'S ASK GOOGLE\""]

# ---------------------------------------------------------------- beats
READ12 = (E(12) + 0.1, E(12) + 0.9)          # reads result -> panic
LOCK = E(12) + 0.9                             # locks phone
FOLD = (E(18) + 0.05, S(19))
SPONGE_OUT = (E(24) + 0.1, S(25))
TAKE = E(25) + 0.15
ENEMY = S(26)
ANGRY.update({2, 4, 15})

def phone_on(t):  # Daniel holding his phone
    return (S(6) + 0.6 <= t < LOCK) or (S(20) <= t < E(24) + 0.1)

# ---------------------------------------------------------------- acting
act("H", 0, "mad", "point", look=(1.0, 0.0))
act("G", 0, "smug")
act("G", S(1), "smug", "shrug")
act("H", E(0) + 0.2, "sus", "fold")
act("H", S(2), "mad", "up", look=(1.0, -0.1))
act("G", S(2), "shock")
act("G", S(3), "proud", "chest")
act("H", S(4), "angry", "point")
act("G", S(4), "flat")
act("G", S(5), "smug", "chin")
act("H", S(5) + 0.4, "sus", "fold")
act("G", S(6), "happy", "up", brows=(24, 24), tilt=-6)
act("G", S(6) + 0.6, "smug", "phone", look=(-0.2, 0.7))
act("H", S(7), "sus", "fold", look=(1.0, 0.2))
act("G", S(8), "smug", "phone", look=(0.0, 0.8))
act("G", S(9), "proud", "phone", handL=(-170, -110), handR=(-120, -80), look=(-1.0, 0.0))
act("H", S(10), "sus", "fold")
act("G", S(11), "smug", "phone", look=(-0.6, 0.3))
act("G", S(12), "n", "phone", look=(0.0, 0.8), brows=(16, 16))
act("G", READ12[0], "panic", "phone", look=(0.0, 0.8))
act("G", LOCK, "nervous", "rest", look=(0.6, -0.6))
act("H", S(13), "sus", "fold", lean=6)
act("G", S(14), "nervous", "rest", look=(0.8, -0.5), mouth="smirk")
act("H", S(15), "mad", "both_up")
act("G", S(15), "shock", "rest")
act("G", S(16), "nervous", "shrug")
act("H", S(17), "sus", "fold")
act("G", S(18), "smile", "chest", eyes="happy", tilt=-4)
act("H", S(18) + 0.4, "dead", "rest")
act("H", FOLD[0], "angry", "fold")
act("G", FOLD[0], "nervous", "rest", look=(-0.6, 0.0))
act("H", S(19), "angry", "point", handR=(220, -20))
act("G", S(20), "flat", "phone", look=(0.0, 0.8), brows=(-8, -8))
act("H", S(20) + 0.5, "sus", "fold")
act("G", S(21), "n", "phone", look=(0.0, 0.8), brows=(14, 14))
act("H", S(22), "smug", "fold", eyes="happy")
act("G", S(23), "nervous", "phone", look=(0.0, 0.8))
act("H", E(23) + 0.1, "sweet", "rest")
act("G", S(24), "sus", "phone", look=(0.0, 0.8), brows=(-20, -20))
act("H", SPONGE_OUT[0], "smile", "rest", handR=(240, -30), look=(1.0, 0.0))
act("H", S(25), "smug", "rest", handR=(250, -40))
act("G", S(25), "dead", "rest", look=(-1.0, 0.3))
act("H", TAKE, "happy", "fold")
act("G", TAKE, "dead", "rest", handL=(-120, -70), look=(-0.4, 0.4))
act("G", ENEMY, "angry", "rest", handR=(220, -120), lean=-8, look=(1.0, -0.4))
act("G", E(26) + 0.2, "dead", "rest", handR=(220, -120), lean=-8, look=(0.0, 0.1), sweat=True)

# ---------------------------------------------------------------- props
def dishes(cv, t, x=900, y=1100):
    for j in range(7):
        w = 120 - j * 4; yy = y - 14 - j * 16; xx = x + 70 + 6 * math.sin(j * 1.7)
        cv.drawOval(skia.Rect(xx - w / 2, yy - 10, xx + w / 2, yy + 10), P(C("ffffff"))); cv.drawOval(skia.Rect(xx - w / 2, yy - 10, xx + w / 2, yy + 10), P(INK, stroke=3))
        cv.drawCircle(xx - 20 + j * 7, yy - 2, 5, P(C("c98a3a")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x + 120, y - 90, x + 160, y), 8, 8), P(C("ffcf3f"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x + 120, y - 90, x + 160, y), 8, 8), P(INK, stroke=3))
    for k in range(3):   # stink lines
        p = skia.Path(); x0 = x + 40 + k * 35; p.moveTo(x0, y - 140)
        for s_ in range(6): p.lineTo(x0 + 10 * math.sin(t * 4 + s_ + k), y - 140 - s_ * 18)
        cv.drawPath(p, P(C("6aa84f", 0.8), stroke=5))
    for k in range(2):   # flies
        fx_, fy_ = x + 70 + 50 * math.cos(t * 5 + k * 3), y - 200 + 25 * math.sin(t * 7 + k)
        cv.drawCircle(fx_, fy_, 6, P(INK))
        for d in (-1, 1): cv.drawOval(skia.Rect(fx_ + d * 2 - 6, fy_ - 12, fx_ + d * 2 + 6, fy_ - 2), P(C("ffffff", 0.8)))
def kitchen_extra(cv, t): dishes(cv, t)

def sponge(cv, x, y, rot=0, s=1.0, face=False, t=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    body = skia.RRect.MakeRectXY(skia.Rect(-54, -30, 54, 34), 14, 14)
    cv.drawRRect(body, P(C("ffd23f"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-54, -40, 54, -8), 10, 10), P(C("3fa34d")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-54, -40, 54, 34), 14, 14), P(INK, stroke=5))
    for (a, b) in ((-30, 10), (0, 20), (28, 6), (-14, 24)): cv.drawCircle(a, b, 4, P(C("e0b020")))
    if face:
        for k in (-1, 1):
            cv.drawCircle(k * 18, 6, 7, P(INK)); cv.drawLine(k * 30, -8, k * 8, 0, P(INK, stroke=5))
        cv.drawLine(-12, 22, 12, 22, P(INK, stroke=4))
    cv.restore()

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ga, gb = hands_world(gx, us, False); ha, hb = hands_world(hx, gs, True)
    if phone_on(t):
        mx, my = (ga[0] + gb[0]) / 2, (ga[1] + gb[1]) / 2 - 30
        lock = S(20) <= t < S(20) + 0.01
        phone(cv, mx, my, rot=-6 if S(9) <= t < S(10) else 0, s=1.0, glow=True)
        hand_dot(cv, ga); hand_dot(cv, gb)
    if SPONGE_OUT[0] <= t < TAKE:
        sponge(cv, hb[0] + 10, hb[1] - 26, rot=-10); hand_dot(cv, hb)
    if ENEMY <= t:
        sponge(cv, gb[0] + 10, gb[1] - 30, rot=-12 + 6 * math.sin(t * 30), face=True, t=t); hand_dot(cv, gb)
    elif TAKE <= t:
        sponge(cv, ga[0] - 10, ga[1] - 30, rot=12 + (6 * math.sin(t * 30) if ENEMY <= t else 0), face=ENEMY <= t, t=t); hand_dot(cv, ga)
    if E(23) + 0.1 <= t < S(24): sparkles(cv, t, hx, 880, 130, 4, "ff6b9d")
    if S(3) <= t < E(3) + 0.2 or S(9) <= t < E(9) + 0.2: sparkles(cv, t, gx, 880)
    if READ12[0] <= t < S(14):
        for j in range(3):
            q = ((t * 1.5 + j / 3) % 1); cv.drawCircle(gx + 130 + 20 * j, 820 - 40 * q, 10 * (1 - q) + 4, P(C("8fd8ff", 1 - q)))

# ---------------------------------------------------------------- inserts
def calendar(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 790, 1120, 5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-230, -230, 230, 230), 26, 26)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRect(skia.Rect(-230, -230, 230, -140), P(C("e8262a"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "DISHES STATUS", 0, -170, 40, C("ffffff"), tf=TF_BLACK)
    for j, (d, lab) in enumerate((("MON", "\"I'll do them soon\""), ("TUE", "not washed"), ("WED", "not washed"), ("THU", "still \"soon\""))):
        y = -90 + j * 72
        if t >= t0 + 0.2 + j * 0.25:
            text(cv, d, -170, y, 34, C("141414"), tf=TF_BLACK); text(cv, lab, 40, y, 32, C("555a66" if j else "3a7bd5"), tf=TF_B)
            if j: xm = -170; cv.drawLine(xm - 30, y - 30, xm + 30, y + 6, P(C("e8262a"), stroke=7)); cv.drawLine(xm + 30, y - 30, xm - 30, y + 6, P(C("e8262a"), stroke=7))
    card_out(cv)

def dishes_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 800, 1130, -5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-220, -210, 220, 210), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("e6f4ff"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.save(); cv.translate(-150, 80); cv.scale(1.6, 1.6); dishes(cv, t, 0, 0); cv.restore()
    text(cv, "THE DISHES", 0, -150, 44, C("141414"), tf=TF_BLACK)
    text(cv, "day 3", 0, 180, 32, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def lawyer_card(cv, t, t0, t1):
    pass

def search1(cv, t):
    search_ui(cv, t, "meaning of soon", S(8) + 0.1, ("soon (adverb)", "|in or after", "|a short time."), S(9) + 0.1)
def search2(cv, t):
    res = ("Short answer:", "!NO.", "|Please wash", "|the dishes.") if t >= READ12[0] + 0.25 else ()
    search_ui(cv, t, "is three days considered soon", S(12) + 0.1, res, READ12[0] if res else None)
    if t >= LOCK - 0.15:
        cv.drawRect(skia.Rect(-400, -620, 400, 620), P(C("000000", clamp((t - LOCK + 0.15) / 0.12))))
def search3(cv, t):
    res = []
    if t >= S(21): res += ["Communicate.", "|It's important."]
    if t >= S(23): res += ["Share chores.", "|Sharing household", "|responsibilities", "|is healthy."]
    search_ui(cv, t, "how to deal with a lazy boyfriend", S(20) + 0.5, tuple(res), S(21) if res else None)

def end_card(cv, t):
    if t < E(26) + 0.3: return
    tag(cv, t, E(26) + 0.3, BLACK, "DISHES WASHED: STILL 0", 486, col="141414", fg="ffd23f", size=48)

HUD = dict(labels=("DANIEL'S ARGUMENT", "SOPHIA'S PATIENCE"), t0=S(0) + 0.2,
           keys=([(0, 0.7), (S(3), 0.85), (S(4), 0.5), (S(6), 0.9), (S(9), 1.0), (READ12[0] + 0.3, 0.12), (S(16), 0.35), (S(18), 0.05), (S(21), 0.03), (S(23), 0.01), (S(24), 0.0)],
                 [(0, 0.6), (S(3), 0.4), (S(5), 0.3), (S(11), 0.2), (S(15), 0.12), (FOLD[0], 0.03), (E(23) + 0.2, 0.55), (S(24) + 0.6, 0.05)]),
           hide=[(S(8) - 0.15, E(9) + 0.45), (S(12) - 0.15, LOCK + 0.3), (S(20) - 0.15, E(23) + 0.35)])

def OVERLAY(cv, t):
    dishes_card(cv, t, S(0) + 0.6, E(0) + 0.25)
    calendar(cv, t, S(2) + 0.2, E(3) + 0.3)
    stamp(cv, t, S(3) + 0.6, E(3) + 0.3, "\"SOON\"", 300, 1180, col="3a7bd5", size=64, rot=-8)
    stamp(cv, t, S(5) + 0.5, E(5) + 0.5, "OBJECTION!", 760, 1180, col="e8262a", size=62, rot=8)
    tag(cv, t, S(6) + 0.3, E(6) + 0.4, "*CONFIDENCE: 1000%*", 486, col="23a455", fg="ffffff")
    phone_screen(cv, t, S(8) - 0.1, E(9) + 0.4, 540, 880, 0.78, 0, search1)
    stamp(cv, t, S(11) + 0.6, E(11) + 0.4, "CASE OPEN", 760, 1180, col="8a3aff", size=58, rot=-8)
    phone_screen(cv, t, S(12) - 0.1, LOCK + 0.2, 540, 880, 0.78, 0, search2)
    tag(cv, t, LOCK + 0.1, S(13) + 0.4, "*QUIETLY LOCKS PHONE*", 486, col="141414", fg="ffffff")
    stamp(cv, t, S(16) + 0.7, E(16) + 0.4, "TECHNICALLY TRUE", 760, 1180, col="f39c12", size=50, rot=8)
    tag(cv, t, FOLD[0], S(19) + 0.3, "*FOLDS ARMS*", 486, col="e8262a", fg="ffffff")
    phone_screen(cv, t, S(20) - 0.1, E(23) + 0.3, 540, 880, 0.78, 0, search3)
    stamp(cv, t, S(24) + 0.5, E(24) + 0.6, "SOURCE: BIASED", 760, 1180, col="f39c12", size=54, rot=-8)
    tag(cv, t, SPONGE_OUT[0] + 0.2, E(25) + 0.4, "ONE (1) SPONGE", 486, col="ffd23f", fg="141414")
    stamp(cv, t, S(26) + 0.7, E(26) + 0.5, "NEW ENEMY", 640, 1180, col="e8262a", size=62, rot=-8)
    end_card(cv, t)

DIM = [FOLD, (READ12[0] - 0.1, LOCK + 0.2)]
PUNCH = [(READ12[0], 0.18), (S(2), 0.08), (S(15), 0.1)]
SHAKE = [(S(2), 8), (S(15), 12), (READ12[0], 10)]
def _two(t): return (1.25, 470, 1000)
CAM = [(FOLD[0], S(19), lambda t: (1.12, 540, 1040)),
       (SPONGE_OUT[0], S(26), lambda t: (lerp(1.3, 1.4, ss(SPONGE_OUT[0], S(26), t)), 460, 1000)),
       (S(26), TOTAL, lambda t: (lerp(1.55, 1.8, ss(S(26), TOTAL, t)), 680, 960))]

def MUSIC():
    return [("bouncy", 0, S(12), 0.5), ("tension", READ12[0], S(19), 0.45), ("sweet", S(19), S(24), 0.45), ("chase", S(24), TOTAL, 0.5)]
def SFX():
    return [("thud", S(2), 0.3, 80), ("pop", S(3) + 0.6, 0.18), ("thud", S(5) + 0.5, 0.4, 90), ("chime", S(6) + 0.3, 0.07), ("whoosh", S(6) + 0.5, 0.25, 0.3),
            ("typing", S(8) + 0.1, S(8) + 0.75), ("ding", S(9) + 0.1, 0.08, 1568), ("pop", S(11) + 0.6, 0.18),
            ("typing", S(12) + 0.1, S(12) + 1.3), ("scratch", READ12[0]), ("thud", READ12[0] + 0.05, 0.4, 60), ("tick", LOCK, 0.12, 1500),
            ("thud", S(15), 0.35, 80), ("pop", S(16) + 0.7, 0.15), ("crickets", FOLD[0], FOLD[1]),
            ("typing", S(20) + 0.5, S(20) + 1.9), ("ding", S(21), 0.08, 1568), ("ding", S(23), 0.08, 1760), ("chime", E(23) + 0.15, 0.06),
            ("thud", S(24) + 0.5, 0.35, 70), ("whoosh", SPONGE_OUT[0], 0.25, 0.3), ("boing", TAKE, 0.25), ("thud", S(26) + 0.7, 0.4, 70), ("sad_trombone", E(26) + 0.2, 0.2)]

if __name__ == "__main__":
    main()
