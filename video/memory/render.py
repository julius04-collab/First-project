import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When she tests your memory…", "\"YOU DON'T KNOW THAT?!\""]

# ---------------------------------------------------------------- beats
STARE = (E(16) + 0.05, S(17))
FREEZE = (E(25) + 0.1, S(26))
STAND = (E(26) + 0.1, E(26) + 0.5)
LEAVE = (E(29) + 0.05, E(29) + 1.6)
PEEK = (S(31) - 0.5, S(31) - 0.1)
GONE = (E(31) + 0.1, E(31) + 0.9)
ANGRY.update({7, 8, 13, 26, 30, 32})

move("H", STAND[0], STAND[1], 300.0, 1.0)
move("H", LEAVE[0], LEAVE[1], -260.0)
move("H", PEEK[0], PEEK[1], 70.0)
move("H", GONE[0], GONE[1], -260.0)

# ---------------------------------------------------------------- acting
act("H", 0, "smug", "rest", look=(1.0, 0.0))
act("G", 0, "smile", "rest")
act("H", S(0), "sus", "chin", brows=(-12, -12))
act("G", S(1), "proud", "chest")
act("H", S(2), "sus", "point", handR=(180, -60))
act("G", S(3), "smug", "rest", handR=(-130, -120))
act("H", S(4), "happy", "up")
act("H", S(4) + 0.9, "sus", "point", handR=(180, -60))
act("G", S(5), "proud", "both_up")
act("H", S(6), "flat", "fold")
act("G", S(7), "shock", "both_up")
act("H", S(8), "mad", "hips")
act("H", S(9), "sus", "chin")
act("G", S(10), "nervous", "chin", look=(-0.6, -0.6))
act("H", S(11), "sus", "point", handR=(180, -60))
act("G", S(12), "smug", "shrug")
act("H", S(13), "mad", "both_up")
act("G", S(14), "nervous", "rest", handR=(-150, -60), look=(-1.0, 0.0))
act("H", S(15), "sus", "fold", brows=(-14, -14))
act("G", S(16), "proud", "point", handR=(-120, 60), look=(-0.6, 0.7))
act("H", STARE[0], "flat", "fold", eyes="squint")
act("G", STARE[0] + 0.5, "nervous", "rest", sweat=True)
act("G", S(17), "happy", "up")
act("H", S(18), "smug", "rest", look=(1.0, 0.0))
act("G", S(19), "happy", "both_up")
act("H", S(20), "sweet", "point", handR=(180, -60))
act("G", S(21), "smile", "shrug")
act("H", S(22), "happy", "up")
act("G", S(23), "love", "present")
act("H", S(24), "flat", "fold")
act("H", S(25), "sus", "up", handR=(40, -230), brows=(-14, -14))
act("G", S(25), "smile", "rest")
act("G", FREEZE[0], "frozen", "rest", sweat=True, grass=None)
act("G", S(26), "shock", "rest", grass=None)
act("H", STAND[0], "angry", "hips")
act("G", S(27), "nervous", "up", handR=(-60, -230))
act("G", S(27) + 1.0, "happy", "point", handR=(-200, -60), grass=None)
act("H", S(28), "mad", "point", handR=(160, -40), brows=(-22, -22))
act("G", S(28) + 0.3, "panic", "rest", sweat=True, grass=None)
act("G", S(29), "nervous", "both_up", grass=None)
act("H", LEAVE[0], "flat", "rest", look=(-1.0, 0.0))
act("G", S(30), "panic", "rest", handL=(-240, -100), handR=(-150, -150), look=(-1.0, 0.0), grass=None)
act("H", PEEK[0], "sus", "fold", look=(1.0, 0.0), brows=(-16, -16))
act("G", S(31) + 0.4, "frozen", "rest", sweat=True, grass=None)
act("H", GONE[0], "flat", "rest", look=(-1.0, 0.0))
act("G", S(32), "nervous", "both_up", look=(0.0, 0.0), grass=None)
act("G", E(32) + 0.2, "smug", "shrug", look=(0.0, 0.0), grass=None)

# ---------------------------------------------------------------- inserts
def check_mark(cv, x, y, s, ok):
    if ok:
        p = skia.Path(); p.moveTo(x - s, y); p.lineTo(x - s * 0.3, y + s * 0.7); p.lineTo(x + s, y - s * 0.8)
        cv.drawPath(p, P(C("23a455"), stroke=s * 0.35))
    else:
        cv.drawLine(x - s * 0.8, y - s * 0.8, x + s * 0.8, y + s * 0.8, P(C("e8262a"), stroke=s * 0.35))
        cv.drawLine(x + s * 0.8, y - s * 0.8, x - s * 0.8, y + s * 0.8, P(C("e8262a"), stroke=s * 0.35))

def quiz_card(cv, t, t0, t1, head, q, ans, ta, tv, ok, fix=None, col="ff5fa2"):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1170, -2, 0.92)
    r = skia.RRect.MakeRectXY(skia.Rect(-380, -150, 380, 150), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=14)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-380, -150, 380, -76), 30, 30), P(C(col)))
    cv.drawRect(skia.Rect(-380, -110, 380, -76), P(C(col))); cv.drawLine(-380, -76, 380, -76, P(INK, stroke=6))
    text(cv, head, 0, -98, 40, C("ffffff"), tf=TF_BLACK)
    text(cv, q, 0, -12, 52, C("141414"), tf=TF_BLACK)
    ax = (-170 if fix else -40) if t >= tv else 0
    if t >= ta:
        text(cv, ans, ax, 92, 60, C("3a7bd5"), tf=TF_BLACK)
    if t >= tv:
        k = ease_out_back(clamp((t - tv) / 0.25), 2.0)
        f = skia.Font(TF_BLACK, 60); w = f.measureText(ans)
        cv.save(); cv.translate(ax + w / 2 + 50, 72); cv.scale(k, k); check_mark(cv, 0, 0, 30, ok); cv.restore()
        if not ok:
            cv.drawLine(ax - w / 2, 72, ax + w / 2, 72, P(C("e8262a"), stroke=8))
            if fix:
                cv.save(); cv.translate(200, 92); cv.scale(k, k); text(cv, fix, 0, 0, 60, C("23a455"), tf=TF_BLACK); cv.restore()
    card_out(cv)

def frost(cv, t):
    if not (FREEZE[0] <= t < S(26) + 0.3): return
    a = clamp((t - FREEZE[0]) / 0.4) * clamp((S(26) + 0.3 - t) / 0.2)
    hx, hy = head_world(pos("G", t)[0], guy_state(t))
    cv.drawCircle(hx, hy + 120, 260, P(C("8fd8ff", 0.28 * a), blur=40))
    for j in range(7):
        ang = j * 0.9 + 0.3; rr = 180 + 30 * (j % 3)
        x, y = hx + rr * math.cos(ang), hy + 60 + rr * math.sin(ang) * 0.9
        for k in range(3):
            aa = math.radians(k * 60)
            cv.drawLine(x - 18 * math.cos(aa), y - 18 * math.sin(aa), x + 18 * math.cos(aa), y + 18 * math.sin(aa), P(C("ffffff", a), stroke=5))

def WORLD_TOP(cv, t, us, gs):
    frost(cv, t)
    if S(30) <= t < E(30):
        hx, hy = head_world(pos("G", t)[0], us)
        speed_lines(cv, hx - 220, hy + 60, -1)

SCORE_T = (E(23) - 0.2, E(24) + 0.3)
def score_card(cv, t):
    if not (SCORE_T[0] <= t < SCORE_T[1]): return
    card_in(cv, t, SCORE_T[0], SCORE_T[1], 540, 1170, 2, 0.92)
    r = skia.RRect.MakeRectXY(skia.Rect(-360, -130, 360, 130), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=14)); cv.drawRRect(r, P(C("1f2a44"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "SCOREBOARD", 0, -66, 44, C("ffd23f"), tf=TF_BLACK)
    text(cv, "SOPHIA", -170, 10, 46, C("ffffff"), tf=TF_B); text(cv, "2 / 2", -170, 86, 64, C("23e07a"), tf=TF_BLACK)
    text(cv, "DANIEL", 170, 10, 46, C("ffffff"), tf=TF_B); text(cv, "1 / 4", 170, 86, 64, C("ff6b6b"), tf=TF_BLACK)
    card_out(cv)

HUD = dict(labels=("DANIEL'S CONFIDENCE", "SOPHIA'S PATIENCE"), t0=S(0) + 0.2,
           keys=([(0, 0.8), (S(1), 1.0), (S(6), 0.7), (S(11), 0.5), (S(16), 0.7), (STARE[0] + 0.5, 0.3), (S(19), 0.8), (S(23), 1.0), (FREEZE[0], 0.1), (S(27), 0.4), (S(28), 0.05), (S(29), 0.5), (S(31) + 0.4, 0.0), (E(32), 0.3)],
                 [(0, 1.0), (S(6), 0.8), (S(13), 0.55), (STARE[0], 0.4), (S(22), 0.5), (S(25), 0.45), (S(26), 0.2), (S(28), 0.05), (LEAVE[0], 0.0)]),
           hide=[])

def OVERLAY(cv, t):
    tag(cv, t, S(0) + 0.3, S(2), "*MEMORY TEST BEGINS*", 486, col="141414", fg="ffd23f")
    quiz_card(cv, t, S(2), S(4) + 1.0, "QUESTION 1", "Favourite colour?", "PINK", S(3), S(4), True)
    quiz_card(cv, t, S(4) + 1.0, E(8) + 0.3, "QUESTION 2", "Favourite food?", "PIZZA", S(5), S(6), False, fix="PASTA")
    quiz_card(cv, t, S(9), E(13) + 0.2, "QUESTION 3", "Her birthday?", "JUNE... ??", S(10) + 0.3, S(13), False)
    quiz_card(cv, t, S(15), E(16) + 1.2, "QUESTION 4", "Her shoe size?", "TWO FEET", S(16) + 0.3, E(16) + 0.3, False)
    tag(cv, t, STARE[0] + 0.2, S(17), "*STARES*", 486, col="e8262a", fg="ffffff")
    quiz_card(cv, t, S(17) + 0.8, E(19) + 0.2, "DANIEL'S TURN", "His football team?", "MAN UNITED", S(18) + 0.4, S(19), True, col="3a7bd5")
    quiz_card(cv, t, S(20), E(22) + 0.1, "DANIEL'S TURN", "His favourite game?", "SHE KNOWS", S(21) + 0.4, S(22), True, col="3a7bd5")
    score_card(cv, t)
    quiz_card(cv, t, S(25) + 0.6, FREEZE[1] - 0.1, "FINAL QUESTION", "Her middle name?", "...", FREEZE[0], 99, True, col="e8262a")
    tag(cv, t, FREEZE[0] + 0.2, S(26), "*DANIEL HAS FROZEN*", 486, col="8fd8ff", fg="141414")
    bigtext(cv, t, E(27) - 0.4, E(27) + 0.5, "WRONG!", 540, 820, 130, "e8262a", -6)
    stamp(cv, t, S(28) + 0.4, E(28) + 0.5, "WARNING 1 OF 1", 540, 1180, col="e8262a", size=58, rot=-6)
    tag(cv, t, LEAVE[0] + 0.1, S(30), "*SOPHIA WALKS AWAY*", 486, col="141414", fg="ffd23f")
    tag(cv, t, E(32) + 0.1, BLACK, "MEMORY TEST: FAILED", 486, col="141414", fg="ffd23f", size=48)

DIM = [FREEZE]
PUNCH = [(S(5), 0.06), (S(7), 0.12), (S(13), 0.1), (S(26), 0.14), (S(28), 0.1), (S(32), 0.08)]
SHAKE = [(S(7), 10), (S(13), 10), (S(28), 12), (S(32), 8)]
CAM = [(0, S(0), lambda t: (1.12, 540, 1040)),
       (STARE[0], S(17), lambda t: (lerp(1.2, 1.45, ss(*STARE, t)), 450, 1000)),
       (S(25), FREEZE[0], lambda t: (lerp(1.12, 1.35, ss(S(25), FREEZE[0], t)), 460, 1000)),
       (FREEZE[0], S(26), lambda t: G_CU(t, lerp(1.6, 1.9, ss(*FREEZE, t)))),
       (LEAVE[0], S(31) - 0.6, lambda t: (1.12, 480, 1000)),
       (S(32), TOTAL, lambda t: G_CU(t, 1.5))]

def MUSIC():
    return [("bouncy", 0, S(9), 0.45), ("tension", S(9), S(17), 0.4), ("sweet", S(17), S(25), 0.45),
            ("tension", S(25), S(29), 0.45), ("chase", S(29), TOTAL, 0.5)]
def SFX():
    return [("tick", S(2), 0.15, 1200), ("ding", S(4), 0.1, 2093), ("tick", S(4) + 1.0, 0.15, 1200), ("buzz", S(6), S(6) + 0.35),
            ("scratch", S(7)), ("tick", S(9), 0.15, 1200), ("thud", S(13), 0.35, 80), ("buzz", S(13) + 0.2, S(13) + 0.5),
            ("tick", S(15), 0.15, 1200), ("buzz", E(16) + 0.3, E(16) + 0.6), ("crickets", STARE[0], S(17)),
            ("tick", S(17) + 0.8, 0.15, 1200), ("ding", S(19), 0.1, 2093), ("ding", S(22), 0.1, 2093), ("pop", SCORE_T[0], 0.15),
            ("drumroll", S(25) + 0.6, E(25)), ("freeze", FREEZE[0]), ("crickets", FREEZE[0] + 0.3, S(26)),
            ("whoosh", STAND[0], 0.25, 0.3), ("buzz", E(27) - 0.4, E(27)), ("thud", S(28) + 0.4, 0.5, 70),
            ("steps", LEAVE[0], LEAVE[1], 0.2, 0.12), ("steps", PEEK[0], PEEK[1], 0.2, 0.12), ("steps", GONE[0], GONE[1], 0.2, 0.12), ("boing", E(32) + 0.1)]

if __name__ == "__main__":
    main()
