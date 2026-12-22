import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When she asks: \"Me or your mother?\"…", "THE QUESTION EVERY MAN FEARS"]

# ---------------------------------------------------------------- beats
FREEZE = (E(2) + 0.05, S(3))
SMILE_OFF = S(18) + 0.75          # "married"
GRAB = (E(23) + 0.1, E(23) + 0.55)
DESPERATE = (E(23) + 0.5, S(24))
WIND = (E(24) + 0.05, E(24) + 0.35)
FLY = (E(24) + 0.35, E(24) + 0.7)
ANGRY.update({4, 10, 12})

# ---------------------------------------------------------------- acting
act("G", 0, "happy", "rest", look=(-0.3, -0.2))
act("H", 0, "n", "rest")
act("H", S(0), "sweet", "pray")
act("G", S(1), "nervous", "rest", look=(-1.0, 0.0))
act("H", S(2), "sus", "fold", lean=4)
act("G", S(2) + 1.2, "shock", "rest")
act("G", FREEZE[0], "frozen", "rest", mute=True)
act("H", FREEZE[0], "sus", "fold")
act("G", S(3), "nervous", "phone", look=(-0.6, 0.4))
act("H", S(4), "mad", "both_up")
act("G", S(4), "shock", "rest")
act("G", S(5), "nervous", "shrug")
act("H", S(6), "angry", "fold")
act("G", S(7), "smile", "present", look=(-1.0, 0.0))
act("H", S(8), "sus", "fold", brows=(-20, -20))
act("G", S(9), "panic", "both_up")
act("H", S(10), "mad", "both_up", lean=6)
act("G", S(10), "shock", "rest", lean=-6)
act("G", S(11), "smug", "shrug")
act("H", S(12), "angry", "fold")
act("G", S(12), "nervous", "rest")
act("G", S(13), "smile", "chest", eyes="happy")
act("H", S(14), "shock", "rest", mouth="smile", brows=(20, 20))
act("G", S(15), "love", "pray")
act("H", E(15) + 0.1, "sweet", "chest", blush=1.0)
act("H", S(16), "sweet", "chest", blush=1.0, tilt=12)
act("G", S(17), "happy", "facepalm", sweat=True)
act("H", S(18), "sweet", "rest", tilt=6)
act("G", S(18), "happy", "rest")
act("G", SMILE_OFF, "frozen", "rest")
act("H", E(18) + 0.2, "sus", "fold")
act("G", S(19), "nervous", "present")
act("H", S(20), "sus", "fold", brows=(-20, -20))
act("G", S(21), "smile", "shrug")
act("H", S(22), "angry", "both_up")
act("G", S(23), "smug", "chest", eyes="closed")
act("H", E(23) + 0.05, "angry", "rest", handL=(-40, 160))
act("G", DESPERATE[0], "panic", "rest", look=(0.0, 0.0), brows=(30, 30))
act("H", GRAB[1], "angry", "rest", handL=(-60, 140))
act("G", S(24), "panic", "both_up", look=(0.0, -0.2))
act("H", WIND[0], "angry", "rest", handL=(-100, -190), tilt=-8)
act("H", FLY[0], "angry", "rest", handL=(230, -110), tilt=6, mouth="o")
act("G", FLY[1], "shock", "rest", eyes="closed", lean=-14, tilt=12)

# ---------------------------------------------------------------- mom photo on the wall
def mom_face(cv, x, y, s, t, glare=False, look=(0, 0)):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    for (hx_, hy_, hr_) in ((-46, -40, 30), (0, -60, 34), (46, -40, 30), (-56, 0, 24), (56, 0, 24)):
        cv.drawCircle(hx_, hy_, hr_, P(C("8a8a98"))); cv.drawCircle(hx_, hy_, hr_, P(INK, stroke=3))
    cv.drawCircle(0, 0, 52, P(WHITE)); cv.drawCircle(0, 0, 52, P(INK, stroke=4))
    for k in (-1, 1):
        cv.drawCircle(k * 20, -4, 15, P(C("ffffff"))); cv.drawCircle(k * 20, -4, 15, P(INK, stroke=3))
        cv.drawCircle(k * 20 + look[0] * 5, -4 + look[1] * 4, 5, P(INK))
        if glare: cv.drawLine(k * 34, -26, k * 6, -16, P(INK, stroke=4))
    cv.drawLine(-6, -4, 6, -4, P(INK, stroke=3))
    p = skia.Path(); p.moveTo(-16, 24); p.quadTo(0, 32 if not glare else 18, 16, 24); cv.drawPath(p, P(INK, stroke=4))
    cv.drawCircle(0, 54, 8, P(C("ffffff"))); cv.drawCircle(0, 54, 8, P(INK, stroke=2))
    cv.restore()

def wall_photo(cv, t):
    cv.drawRect(skia.Rect(560, 540, 730, 730), P(C("b9773f"))); cv.drawRect(skia.Rect(576, 556, 714, 714), P(C("ffe9c9")))
    glare = S(2) <= t < S(3) or S(18) <= t < S(19) or S(22) <= t < E(22) + 0.4
    look = (-1.0, 0.3) if glare else (0.6, 0.3) if S(7) <= t < E(7) or S(21) <= t < E(23) else (0, 0)
    cv.save(); cv.clipRect(skia.Rect(576, 556, 714, 714)); mom_face(cv, 645, 650, 1.05, t, glare, look); cv.restore()
    cv.drawRect(skia.Rect(560, 540, 730, 730), P(INK, stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(595, 735, 695, 770), 8, 8), P(C("ffd23f"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(595, 735, 695, 770), 8, 8), P(INK, stroke=3))
    text(cv, "MOM", 645, 762, 26, C("141414"), tf=TF_BLACK)

# ---------------------------------------------------------------- props
def pillow_pos(t, gs):
    hx = pos("H", t)[0]
    if t < GRAB[1]: return (178, 1262, -12)
    a, b = hands_world(hx, gs, True)
    if t < FLY[0]: return (a[0], a[1] - 10, -20)
    q = ss(*FLY, t); x0, y0 = hands_world(hx, soph_state(FLY[0]), True)[0]
    hgx, hgy = head_world(pos("G", t)[0], guy_state(FLY[0]))
    return (lerp(x0, hgx - 40, q), lerp(y0, hgy, q) - 140 * math.sin(math.pi * q), 540 * q)

def WORLD_FRONT(cv, t, us, gs):
    if t < FLY[0]:
        pp = pillow_pos(t, gs); pillow(cv, *pp[:2], pp[2])

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ga, gb = hands_world(gx, us, False); ha, hb = hands_world(hx, gs, True)
    if S(3) <= t < E(3) + 0.2:
        phone(cv, (ga[0] + gb[0]) / 2, (ga[1] + gb[1]) / 2 - 30, glow=True); hand_dot(cv, ga); hand_dot(cv, gb)
    if GRAB[1] <= t < FLY[0]: hand_dot(cv, ha)
    if FLY[0] <= t:
        pp = pillow_pos(t, gs); pillow(cv, *pp[:2], pp[2])
    if FREEZE[0] <= t < FREEZE[1] or SMILE_OFF <= t < E(18) + 1.2:
        hx_, hy_ = head_world(gx, us)
        cv.drawCircle(hx_, hy_, 120, P(C("8fd8ff", 0.35)))
        for j in range(6):
            a_ = t * 6 + j * 1.047; cv.drawCircle(hx_ + 30 * math.cos(a_), hy_ - 190 + 30 * math.sin(a_), 7, P(C("141414", (j + 1) / 6)))
    if S(15) <= t < E(16) + 0.3: floating_hearts(cv, t, hx, 860)
    if S(13) <= t < E(13) + 0.2: sparkles(cv, t, gx, 880)

# ---------------------------------------------------------------- inserts
def error_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1100, -2, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-330, -150, 330, 150), 20, 20)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRect(skia.Rect(-330, -150, 330, -80), P(C("3a7bd5"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "DANIEL.EXE", -170, -102, 36, C("ffffff"), tf=TF_BLACK)
    text(cv, "has stopped responding", 0, -10, 42, C("141414"), tf=TF_BLACK)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-260, 40, 260, 80), 10, 10), P(C("e6e9ef")))
    q = clamp((t - t0) / (t1 - t0)) * 0.12
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-260, 40, -260 + 520 * q, 80), 10, 10), P(C("23a455")))
    text(cv, "please wait…", 0, 125, 30, C("888888"), tf=TF_B)
    card_out(cv)

def lifeline_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1080, 2, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-320, -160, 320, 160), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("14224a"))); cv.drawRRect(r, P(C("ffd23f"), stroke=8))
    text(cv, "LIFELINES", 0, -90, 44, C("ffd23f"), tf=TF_BLACK)
    for j, lab in enumerate(("50:50", "PHONE", "RUN")):
        cx = -200 + j * 200
        cv.drawOval(skia.Rect(cx - 85, -40, cx + 85, 50), P(C("2a3a7a"))); cv.drawOval(skia.Rect(cx - 85, -40, cx + 85, 50), P(C("ffffff"), stroke=4))
        text(cv, lab, cx, 20, 38, C("ffffff"), tf=TF_BLACK)
    if t > t0 + 0.6:
        cv.drawLine(-260, 5, 260, 5, P(C("e8262a"), stroke=10))
        text(cv, "NOT AVAILABLE", 0, 120, 40, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def timeline_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1080, -2, 0.88)
    r = skia.RRect.MakeRectXY(skia.Rect(-360, -180, 360, 180), 26, 26)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("fff6e0"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "DANIEL'S TIMELINE", 0, -110, 42, C("141414"), tf=TF_BLACK)
    cv.drawLine(-300, 20, 300, 20, P(INK, stroke=8))
    pts = ((-260, "DAY 1", "Mom arrives", "3a7bd5"), (0, "AGE 7", "bike", "888888"), (240, "3 YRS AGO", "Sophia arrives", "e8262a"))
    for j, (x, a_, b_, col) in enumerate(pts):
        if t > t0 + 0.25 + j * 0.45:
            cv.drawCircle(x, 20, 22, P(C(col))); cv.drawCircle(x, 20, 22, P(INK, stroke=4))
            text(cv, a_, x, -30, 32, C(col), tf=TF_BLACK); text(cv, b_, x, 90, 30, C("333333"), tf=TF_B)
    card_out(cv)

def lawyer_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1060, 3, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-320, -230, 320, 230), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("1f2a44"))); cv.drawRRect(r, P(INK, stroke=6))
    mom_face(cv, -170, -20, 1.6, t, glare=True, look=(0.6, 0))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-250, 120, -90, 200), 12, 12), P(C("7a4a22"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-250, 120, -90, 200), 12, 12), P(INK, stroke=4))
    cv.drawRect(skia.Rect(-195, 102, -145, 120), P(INK, stroke=5))
    text(cv, "MOM", 110, -80, 80, C("ffd23f"), tf=TF_BLACK)
    text(cv, "ATTORNEY", 110, 0, 52, C("ffffff"), tf=TF_BLACK)
    text(cv, "AT LAW", 110, 60, 52, C("ffffff"), tf=TF_BLACK)
    text(cv, "undefeated since 1985", 110, 130, 26, C("9fb3d9"), tf=TF_B)
    card_out(cv)

HUD = dict(labels=("DANIEL'S SURVIVAL", "SOPHIA'S MOOD"), t0=S(0) + 0.2,
           keys=([(0, 0.8), (S(2) + 1.0, 0.3), (S(5), 0.25), (S(7) + 1.5, 0.15), (S(10), 0.05), (S(13), 0.4), (S(15), 0.75), (S(17), 0.88), (SMILE_OFF, 0.1), (S(23) + 2.0, 0.02), (FLY[1], 0.0)],
                 [(0, 0.7), (S(3), 0.4), (S(6), 0.3), (S(10), 0.1), (S(14), 0.6), (S(16), 0.95), (E(18) + 0.3, 0.45), (S(22), 0.15), (E(23), 0.0)]),
           hide=[(FREEZE[0], FREEZE[1] + 0.1)])

def OVERLAY(cv, t):
    tag(cv, t, S(1) + 0.4, E(1) + 0.3, "*PREPARES FOR DANGER*", 486, col="e8262a", fg="ffffff")
    error_card(cv, t, FREEZE[0] + 0.05, FREEZE[1] + 0.2)
    lifeline_card(cv, t, S(3) + 0.3, E(3) + 0.5)
    stamp(cv, t, S(5) + 1.0, E(5) + 0.4, "SAFE ANSWER?", 760, 1180, col="f39c12", size=54, rot=8)
    stamp(cv, t, S(6) + 0.6, E(6) + 0.3, "DENIED", 300 + 100, 1180, col="e8262a", size=64, rot=-8)
    timeline_card(cv, t, S(7) + 0.5, E(7) + 0.4)
    stamp(cv, t, S(11) + 1.1, E(11) + 0.4, "HISTORICAL FACT", 760, 1180, col="3a7bd5", size=52, rot=8)
    stamp(cv, t, S(12) + 0.4, E(12) + 0.4, "WORSE", 400, 1180, col="e8262a", size=64, rot=-8)
    stamp(cv, t, S(15) + 1.2, E(15) + 0.6, "SMOOTH", 760, 1180, col="23a455", size=64, rot=8)
    tag(cv, t, S(17) + 0.6, E(17) + 0.3, "*SURVIVED (FOR NOW)*", 486, col="23a455", fg="ffffff")
    tag(cv, t, SMILE_OFF + 0.1, S(19) + 0.2, "*SMILE DELETED*", 486, col="141414", fg="ffffff")
    stamp(cv, t, S(21) + 0.9, E(21) + 0.4, "+ MOM", 760, 1180, col="8a3aff", size=64, rot=8)
    lawyer_card(cv, t, S(23) + 2.0, E(23) + 0.3)
    tag(cv, t, GRAB[0], S(24), "*GRABS PILLOW*", 486, col="e8262a", fg="ffffff")
    if FLY[1] <= t < BLACK: bigtext(cv, t, FLY[1], BLACK, "BONK!", 820, 820, 110, "e8262a", 8)
    tag(cv, t, FLY[1] + 0.2, BLACK, "MOM WOULD NOT APPROVE", 486, col="141414", fg="ffd23f", size=48)

DIM = [FREEZE, (SMILE_OFF, S(19)), DESPERATE]
PUNCH = [(S(10), 0.16), (S(2) + 1.2, 0.08), (SMILE_OFF, 0.1), (FLY[1], 0.08)]
SHAKE = [(S(4), 10), (S(10), 12), (FLY[1], 14)]
CAM = [(0, S(0), lambda t: (1.12, 540, 1040)),
       (S(2), E(2), lambda t: (lerp(1.9, 2.2, ss(S(2), E(2), t)), 290, 1000)),
       (FREEZE[0], FREEZE[1], lambda t: G_CU(t, lerp(1.9, 2.5, ss(*FREEZE, t)))),
       (S(7), E(7) + 0.3, lambda t: (1.25, 560, 960)),
       (S(18), SMILE_OFF, lambda t: H_CU(t, 1.9)),
       (SMILE_OFF, S(19), lambda t: G_CU(t, lerp(2.0, 2.5, ss(SMILE_OFF, SMILE_OFF + 0.4, t)))),
       (S(21), E(21) + 0.3, lambda t: (1.3, 620, 950)),
       (E(23), S(24), lambda t: (lerp(1.3, 1.9, ss(E(23), DESPERATE[0], t)), lerp(470, 620, ss(E(23), DESPERATE[0], t)), 1000)),
       (S(24), TOTAL, lambda t: (1.15, 520, 1000))]

def MUSIC():
    return [("sweet", 0, S(2), 0.5), ("tension", S(3), S(13), 0.45), ("romantic", S(13), SMILE_OFF, 0.55), ("tension", SMILE_OFF + 0.6, E(23), 0.45), ("chase", GRAB[0], TOTAL, 0.5)]
def SFX():
    return [("thud", S(2) + 1.2, 0.4, 55), ("freeze", FREEZE[0], FREEZE[1] - FREEZE[0]), ("ding", FREEZE[0] + 0.1, 0.07, 700),
            ("pop", S(3) + 0.3, 0.15), ("thud", S(4), 0.35, 80), ("pop", S(5) + 1.0, 0.15), ("thud", S(6) + 0.6, 0.35, 70), ("pop", S(7) + 0.5, 0.15),
            ("scratch", S(10)), ("pop", S(11) + 1.1, 0.15), ("thud", S(12) + 0.4, 0.3, 70), ("chime", S(15) + 1.2, 0.07), ("chime", S(16), 0.05),
            ("scratch", SMILE_OFF, 0.35), ("freeze", SMILE_OFF + 0.1, 1.2), ("crickets", E(18), S(19)), ("pop", S(21) + 0.9, 0.18),
            ("drumroll", S(23) + 1.6, E(23)), ("thud", S(23) + 2.0, 0.45, 60), ("whoosh", GRAB[0], 0.25, 0.3),
            ("whoosh", FLY[0], 0.35, 0.5), ("thud", FLY[1], 0.6, 120), ("pop", FLY[1] + 0.02, 0.3)]

if __name__ == "__main__":
    main()
