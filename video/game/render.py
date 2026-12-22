import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When he takes games too seriously…", "\"IT'S JUST A GAME, DANIEL!\""]

# ---------------------------------------------------------------- beats
MOVE1 = (E(1) + 0.2, E(1) + 0.9)
ROLL = (E(5) + 0.1, E(5) + 0.9)
MOVE2 = (E(11) + 0.1, E(11) + 0.8)
CHECK = (E(15) + 0.1, S(16))
WIN = (E(20) + 0.1, E(20) + 0.9)
STAND = (S(26), S(26) + 0.4)
ANGRY.update({2, 4, 12, 14, 21, 25})
move("G", STAND[0], STAND[1], 640.0, 1.0)

def her_square(t):
    if t < MOVE1[0]: return 3.0
    if t < MOVE1[1]: return lerp(3, 6, ss(*MOVE1, t))
    if t < MOVE2[0]: return 6.0
    if t < MOVE2[1]: return lerp(6, 10, ss(*MOVE2, t))
    if t < WIN[0]: return 10.0
    return lerp(10, 15, ss(*WIN, t))
def his_square(t): return 5.0

# ---------------------------------------------------------------- acting
act("H", 0, "sweet", "rest", look=(1.0, 0.0))
act("G", 0, "n", "rest", handL=(-40, 60), handR=(40, 60), look=(0.0, 0.8), brows=(-16, -16), sweat=True)
act("H", S(0), "sweet", "rest", tilt=10)
act("G", S(1), "smile", "rest", handL=(-40, 60), handR=(40, 60), look=(-1.0, 0.0), sweat=True, brows=(-6, -6))
act("H", MOVE1[0], "n", "rest", handR=(150, 140), look=(1.0, 0.8))
act("G", S(2), "shock", "both_up")
act("H", S(3), "flat", "rest", look=(1.0, 0.0))
act("G", S(4), "mad", "point", handR=(-210, 40))
act("H", S(5), "mad", "both_up")
act("H", ROLL[0], "happy", "rest", handR=(160, 60), look=(1.0, 0.8))
act("G", ROLL[0], "sus", "rest", handL=(-40, 60), handR=(40, 60), look=(-0.6, 0.6), brows=(-24, -24))
act("G", S(6), "sus", "point", handR=(-200, 40), brows=(-24, -24))
act("H", S(7), "sus", "fold")
act("G", S(8), "sus", "chin", brows=(-24, -24))
act("H", S(9), "mad", "point", handR=(220, -40))
act("G", S(10), "smug", "shrug", brows=(-10, 18))
act("H", S(11), "dead", "fold")
act("H", MOVE2[0], "n", "rest", handR=(150, 140), look=(1.0, 0.8))
act("G", S(12), "mad", "point", handR=(-180, 120), look=(-0.4, 0.8))
act("H", S(13), "flat", "fold")
act("G", S(14), "mad", "both_up")
act("H", S(15), "mad", "point", handR=(200, 120))
act("G", CHECK[0], "sus", "rest", handL=(-120, 40), handR=(-60, 60), lean=-18, look=(0.0, 1.0), brows=(-20, -20))
act("G", S(16), "think", "chin")
act("H", S(17), "shock", "rest", mouth="smile")
act("G", S(18), "flat", "rest")
act("H", S(19), "smug", "fold")
act("G", S(20), "sus", "rest", handR=(-20, -150), handL=(-80, -150), look=(-1.0, 0.0), brows=(-26, -26))
act("H", WIN[0], "happy", "rest", handR=(150, 140), look=(1.0, 0.8))
act("H", S(21), "happy", "both_up", look=(1.0, -0.4))
act("G", S(21), "shock", "rest")
act("G", S(22), "dead", "fold")
act("H", S(23), "smug", "point", handR=(220, -40))
act("G", S(24), "sus", "chin")
act("H", S(25), "mad", "both_up")
act("G", S(26), "proud", "up", handR=(60, -220))
act("H", S(27), "sus", "fold")
act("G", S(28), "smug", "rest", handR=(140, -100))
act("H", S(29), "dead", "fold", look=(0.0, 0.1))

# ---------------------------------------------------------------- board and table
TRACK = [(-300 + (i % 8) * 86 if (i // 8) % 2 == 0 else 302 - (i % 8) * 86, -40 if i < 8 else 50) for i in range(16)]
TCOL = ("ff6b6b", "ffd23f", "6fbf4a", "3a7bd5", "8a3aff", "ff9db0")
def sq_xy(f):
    i = int(min(15, max(0, math.floor(f)))); j = min(15, i + 1); q = f - i
    a, b = TRACK[i], TRACK[j]
    return (lerp(a[0], b[0], q), lerp(a[1], b[1], q) - 26 * math.sin(math.pi * q))

def board_flat(cv, t, s=1.0, highlight=None):
    """front-facing board drawing centred at 0,0"""
    cv.save(); cv.scale(s, s)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-360, -110, 360, 110), 20, 20), P(C("fff6e0"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-360, -110, 360, 110), 20, 20), P(INK, stroke=5))
    for i, (x, y) in enumerate(TRACK):
        r = skia.Rect(x - 38, y - 34, x + 38, y + 34)
        cv.drawRect(r, P(C(TCOL[i % 6]))); cv.drawRect(r, P(INK, stroke=3))
        if i == 15: text(cv, "WIN", x, y + 12, 30, C("141414"), tf=TF_BLACK)
    if highlight:
        for i in highlight:
            x, y = TRACK[i]; cv.drawCircle(x, y, 30, P(C("ffffff", 0.0)))
    for (f, col) in ((his_square(t), "1d1d24"), (her_square(t), "ff4f7b")):
        x, y = sq_xy(f); dx = 12 if col == "1d1d24" else -12
        cv.drawCircle(x + dx, y - 6, 20, P(C(col))); cv.drawCircle(x + dx, y - 6, 20, P(INK, stroke=4))
        cv.drawCircle(x + dx, y - 34, 12, P(C(col))); cv.drawCircle(x + dx, y - 34, 12, P(INK, stroke=4))
    cv.restore()

def dice(cv, x, y, s, rot, pips):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect(-30, -30, 30, 30), 10, 10)
    cv.drawRRect(r, P(WHITE)); cv.drawRRect(r, P(INK, stroke=4))
    spots = {1: [(0, 0)], 2: [(-12, -12), (12, 12)], 3: [(-14, -14), (0, 0), (14, 14)], 4: [(-12, -12), (12, -12), (-12, 12), (12, 12)],
             5: [(-14, -14), (14, -14), (0, 0), (-14, 14), (14, 14)], 6: [(-12, -15), (12, -15), (-12, 0), (12, 0), (-12, 15), (12, 15)]}
    for (a, b) in spots[pips]: cv.drawCircle(a, b, 5, P(INK))
    cv.restore()

def couch_front(cv):
    c0, cd, cf = ROOM["couch"]
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(C(cf))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX0 + 20, 1330, CX1 - 20, 1440), 30, 30), P(INK, stroke=7))
    # coffee table with the board
    cv.drawRect(skia.Rect(160, 1470, 760, 1500), P(C("8a5a3a"))); cv.drawRect(skia.Rect(160, 1470, 760, 1500), P(INK, stroke=6))
    for x in (190, 730): cv.drawRect(skia.Rect(x - 12, 1500, x + 12, 1600), P(C("5a3a24")))
    bd = poly([(220, 1470), (700, 1470), (660, 1430), (260, 1430)])
    cv.drawPath(bd, P(C("fff6e0"))); cv.drawPath(bd, P(INK, stroke=4))
    for i in range(8): cv.drawRect(skia.Rect(275 + i * 48, 1438, 315 + i * 48, 1462), P(C(TCOL[i % 6])))

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ga, gb = hands_world(gx, us, False)
    # pieces + dice on the little board
    for (f, col) in ((his_square(t), "1d1d24"), (her_square(t), "ff4f7b")):
        x = 285 + f * 26; cv.drawCircle(x, 1435, 11, P(C(col))); cv.drawCircle(x, 1435, 11, P(INK, stroke=3))
    if ROLL[0] <= t < ROLL[1]:
        q = ss(*ROLL, t); dice(cv, lerp(440, 620, q), 1400 - 120 * math.sin(math.pi * q), 0.8, 720 * q, 1 + int(t * 12) % 6)
    else:
        dice(cv, 620, 1440, 0.6, 12, 4)
    if CHECK[0] <= t < S(16) + 0.5:
        cv.save(); cv.translate(ga[0] - 30, ga[1] - 50)
        cv.drawLine(30, 30, 80, 90, P(C("8a5a3a"), stroke=14)); cv.drawCircle(0, 0, 46, P(C("bfe6ff", 0.6))); cv.drawCircle(0, 0, 46, P(INK, stroke=8)); cv.restore()
    if S(26) + 0.3 <= t:
        cv.save(); cv.translate(gb[0] + 20, gb[1] - 40); cv.rotate(8)
        cv.drawRect(skia.Rect(-40, -55, 40, 55), P(WHITE)); cv.drawRect(skia.Rect(-40, -55, 40, 55), P(INK, stroke=4))
        for j in range(4): cv.drawLine(-28, -35 + j * 20, 28, -35 + j * 20, P(C("9aa0ad"), stroke=3))
        cv.restore(); hand_dot(cv, gb)
    if S(21) <= t < E(21) + 1.0:
        for j in range(18):
            q = ((t - S(21)) * 0.8 + j / 18) % 1
            cv.drawRect(skia.Rect(hx - 300 + j * 34, 600 + 700 * q, hx - 288 + j * 34, 616 + 700 * q), P(C(TCOL[j % 6])))

# ---------------------------------------------------------------- inserts
def board_card(cv, t, t0, t1, label=None):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1060, -2, 0.95)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-400, -170, 400, 170), 30, 30), P(C("000000", 0.35), blur=14))
    board_flat(cv, t, 1.05)
    if label: text(cv, label, 0, -136, 40, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def eyes_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 760, 0, 1.0)
    r = skia.RRect.MakeRectXY(skia.Rect(-320, -90, 320, 90), 20, 20)
    cv.drawRRect(r, P(C("141414"))); cv.drawRRect(r, P(INK, stroke=5))
    for k in (-1, 1):
        cv.drawOval(skia.Rect(k * 130 - 90, -40, k * 130 + 90, 40), P(WHITE))
        dx = 40 * math.sin(t * 3)
        cv.drawCircle(k * 130 + dx, 0, 28, P(INK)); cv.drawLine(k * 130 - 100, -50 + k * 6, k * 130 + 100, -40 - k * 6, P(C("141414"), stroke=16))
    card_out(cv)

def appeal_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1080, -3, 0.85)
    r = skia.Rect(-300, -240, 300, 240)
    cv.drawRect(r, P(C("000000", 0.3), blur=12)); cv.drawRect(r, P(C("fff6e0"))); cv.drawRect(r, P(INK, stroke=6))
    text(cv, "OFFICIAL APPEAL", 0, -170, 50, C("141414"), tf=TF_BLACK)
    text(cv, "To: The Game Manufacturer", 0, -90, 34, C("333333"), tf=TF_B)
    text(cv, "Complaint: girlfriend won", 0, -30, 34, C("333333"), tf=TF_B)
    text(cv, "Evidence: \"vibes\"", 0, 30, 34, C("333333"), tf=TF_B)
    if t > t0 + 0.8:
        cv.save(); cv.translate(0, 140); cv.rotate(-10); kk = 1 + 1.2 * max(0, 1 - (t - t0 - 0.8) * 5); cv.scale(kk, kk)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-200, -60, 200, 30), 14, 14), P(C("ffffff", 0.9))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-200, -60, 200, 30), 14, 14), P(C("e8262a"), stroke=10))
        text(cv, "DENIED", 0, 14, 70, C("e8262a"), tf=TF_BLACK); cv.restore()
    card_out(cv)

HUD = dict(labels=("DANIEL'S CHILL", "SOPHIA'S PATIENCE"), t0=S(0) + 0.2,
           keys=([(0, 0.3), (S(2), 0.1), (S(6), 0.05), (S(12), 0.02), (S(18), 0.3), (S(20), 0.1), (S(21), 0.0)],
                 [(0, 0.9), (S(3), 0.7), (S(7), 0.5), (S(9), 0.35), (S(13), 0.2), (S(19), 0.4), (S(21), 0.9), (S(25), 0.2), (S(29), 0.0)]),
           hide=[(CHECK[0] - 0.1, S(18))])

def OVERLAY(cv, t):
    board_card(cv, t, MOVE1[0] - 0.2, S(2) + 1.0)
    stamp(cv, t, S(4) + 0.4, E(4) + 0.4, "ILLEGAL?!", 760, 1180, col="e8262a", size=64, rot=8)
    eyes_card(cv, t, ROLL[0], S(6) + 0.6)
    tag(cv, t, ROLL[0], S(6), "*SUSPICIOUS EYES*", 486, col="141414", fg="ffffff")
    stamp(cv, t, S(10) + 2.0, E(10) + 0.4, "SUSPICIOUS", 760, 1180, col="f39c12", size=58, rot=8)
    board_card(cv, t, MOVE2[0] - 0.2, E(12) + 0.3, "1 - 2 - 3 - 4")
    tag(cv, t, CHECK[0], S(16) + 0.3, "*INVESTIGATES THE BOARD*", 486, col="3a7bd5", fg="ffffff")
    board_card(cv, t, CHECK[0] + 0.2, E(16) + 0.2, "NO SPACE SKIPPED")
    eyes_card(cv, t, S(20) + 0.6, E(20) + 0.3)
    board_card(cv, t, WIN[0] - 0.2, S(21) + 0.4, "WINNER: SOPHIA")
    bigtext(cv, t, S(21), E(21) + 0.6, "VICTORY!", 540, 760, 120, "ff4f7b", -6)
    stamp(cv, t, S(25) + 0.4, E(25) + 0.4, "RULES BY: DANIEL", 760, 1180, col="3a7bd5", size=52, rot=8)
    appeal_card(cv, t, S(28) + 0.2, E(28) + 0.7)
    tag(cv, t, E(29) + 0.2, BLACK, "GAME NIGHT: CANCELLED", 486, col="141414", fg="ffd23f", size=48)

DIM = [ROLL, CHECK]
PUNCH = [(S(2), 0.12), (ROLL[0], 0.1), (S(12), 0.1), (S(21), 0.1)]
SHAKE = [(S(2), 10), (S(4), 8), (S(12), 8), (S(21), 10)]
CAM = [(0, S(0), lambda t: (1.12, 540, 1040)),
       (MOVE1[0], S(2), lambda t: (1.25, 460, 1080)),
       (ROLL[0], S(6), lambda t: G_CU(t, lerp(1.9, 2.4, ss(*ROLL, t)))),
       (MOVE2[0], S(12), lambda t: (1.25, 460, 1080)),
       (CHECK[0], S(16), lambda t: (1.3, 500, 1080)),
       (WIN[0], S(21), lambda t: (1.25, 460, 1080)),
       (STAND[0], E(28) + 0.6, lambda t: (1.12, 540, 1000)),
       (S(29), TOTAL, lambda t: H_CU(t, lerp(1.8, 2.2, ss(S(29), TOTAL, t))))]

def MUSIC():
    return [("sweet", 0, S(2), 0.45), ("tension", S(2), S(16), 0.45), ("sweet", S(16), WIN[0], 0.45), ("chase", WIN[0], S(26), 0.5), ("bouncy", S(26), TOTAL, 0.5)]
def SFX():
    return [("tick", MOVE1[0] + 0.2, 0.1, 1500), ("tick", MOVE1[0] + 0.45, 0.1, 1500), ("tick", MOVE1[0] + 0.7, 0.1, 1500), ("scratch", S(2), 0.3),
            ("pop", S(4) + 0.4, 0.15), ("thud", S(5), 0.25, 90), ("drumroll", ROLL[0], ROLL[1]), ("thud", ROLL[1], 0.3, 140), ("pop", S(10) + 2.0, 0.15),
            ("tick", MOVE2[0] + 0.15, 0.1, 1500), ("tick", MOVE2[0] + 0.3, 0.1, 1500), ("tick", MOVE2[0] + 0.45, 0.1, 1500), ("tick", MOVE2[0] + 0.6, 0.1, 1500),
            ("thud", S(12), 0.35, 70), ("crickets", CHECK[0], CHECK[1]), ("chime", S(19), 0.05), ("drumroll", S(20) + 0.6, WIN[0]),
            ("chime", S(21), 0.1), ("pop", S(21) + 0.05, 0.2), ("pop", S(25) + 0.4, 0.15), ("whoosh", STAND[0], 0.25, 0.3),
            ("pop", S(28) + 0.2, 0.15), ("thud", S(28) + 1.0, 0.4, 60), ("sad_trombone", E(29) + 0.2, 0.15)]

if __name__ == "__main__":
    main()
