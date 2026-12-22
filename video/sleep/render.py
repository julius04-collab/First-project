import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When she talks in her sleep…", "\"WHO IS MICHAEL?!\""]

# ---------------------------------------------------------------- beats
OPEN = (E(0) + 0.1, S(1))
SIT = (E(3) + 0.1, E(3) + 0.5)
ROLL = (E(16) + 0.1, S(17))
JUMP = (E(17) + 0.1, E(17) + 0.6)
WALK = (S(18) + 0.2, S(18) + 1.4)
BACK = (E(20) + 0.2, E(20) + 1.1)
ANGRY.update({4, 6, 8, 9, 13, 18})
GX_OUT = 900.0

POS["G"] = [(0, 0, 600.0, 600.0, 0.0, 0.0)]
move("G", SIT[0], SIT[1], 600.0, 0.22)
move("G", JUMP[0], JUMP[1], 760.0, 1.0)
move("G", WALK[0], WALK[1], GX_OUT, 1.0)
move("G", BACK[0], BACK[0] + 0.6, 640.0, 1.0)
move("G", BACK[0] + 0.6, BACK[1], 600.0, 0.22)
POS["H"] = [(0, 0, 300.0, 300.0, 0.0, 0.0)]
move("H", E(4) + 0.1, E(4) + 0.4, 300.0, 0.12)
move("H", ROLL[0], ROLL[1], 300.0, 0.0)
move("H", S(19), S(19) + 0.4, 300.0, 0.22)

# ---------------------------------------------------------------- acting
ZZ = dict(eyes="closed", mouth="flat", brows=(6, 6), grass=None)
act("H", 0, "n", "rest", tilt=-14, **ZZ)
act("G", 0, "n", "rest", tilt=14, **ZZ)
act("H", S(0), "n", "rest", tilt=-14, **dict(ZZ, brows=(22, 22)))
act("G", OPEN[0], "n", "rest", tilt=14, eyes="dot", mouth="flat", brows=(0, 0), grass=None)
act("G", S(1), "sus", "rest", tilt=8, look=(-1.0, 0.0), grass=None)
act("G", S(2), "shock", "rest", tilt=0, look=(-1.0, 0.0), grass=None)
act("H", E(0) + 0.2, "n", "rest", tilt=-14, **dict(ZZ, mouth="smile"))
act("H", S(3), "n", "rest", tilt=-14, **dict(ZZ, brows=(22, 22)))
act("H", E(3) + 0.2, "n", "rest", tilt=-14, **dict(ZZ, mouth="smile"))
act("G", SIT[0], "panic", "both_up", grass=None)
act("G", S(4), "panic", "rest", handL=(-150, -20), look=(-1.0, 0.0), grass=None)
act("H", S(5), "n", "rest", tilt=-8, eyes="squint", mouth="o", brows=(0, 0), grass=None)
act("G", S(6), "mad", "rest", handL=(-150, -20), grass=None)
act("H", S(7), "n", "rest", tilt=-4, eyes="squint", mouth="o", brows=(10, 10))
act("G", S(8), "angry", "point", handR=(-200, -60), grass=None)
act("H", S(9), "mad", "rest", eyes="squint")
act("G", S(10), "panic", "both_up", grass=None)
act("H", S(11), "flat", "rest")
act("G", S(12), "sus", "chin", grass=None, brows=(-16, -16))
act("H", S(13), "mad", "both_up")
act("G", S(14), "sus", "point", handR=(-200, -60), grass=None)
act("H", S(15), "nervous", "shrug")
act("G", S(16), "mad", "rest", handL=(-150, -20), handR=(60, -120), grass=None)
act("H", ROLL[0], "flat", "rest", look=(-1.0, -0.8), brows=(-10, -10))
act("H", ROLL[0] + 0.8, "n", "rest", tilt=-16, **dict(ZZ, brows=(-6, -6)))
act("G", ROLL[0] + 0.8, "sus", "rest", grass=None, look=(-1.0, 0.0))
act("H", S(17), "n", "rest", tilt=-16, **dict(ZZ, mouth="smile"))
act("G", S(17) + 0.6, "shock", "rest", grass=None, look=(-1.0, 0.0))
act("G", JUMP[0], "angry", "both_up", grass=None)
act("G", WALK[0], "angry", "rest", grass=None, look=(1.0, 0.0), held=True, handL=(-60, 20))
act("H", S(18) + 0.6, "happy", "rest", eyes="squint", mouth="grin")
act("H", S(19), "happy", "both_up")
act("G", WALK[1] + 0.1, "mad", "rest", grass=None, look=(-1.0, 0.0), handL=(-60, 20))
act("H", S(19) + 2.2, "happy", "point", handR=(200, -40))
act("G", S(20), "frozen", "rest", grass=None, look=(-1.0, 0.0), handL=(-60, 20))
act("G", BACK[0], "nervous", "rest", grass=None, look=(-1.0, 0.0), held=True, handL=(-60, 20))
act("G", BACK[1], "nervous", "rest", grass=None, look=(-1.0, 0.0), blush=1.0)
act("H", S(21), "smug", "rest", tilt=10)
act("G", S(22), "proud", "chest", grass=None)
act("H", E(22) + 0.1, "happy", "rest", eyes="closed")

# ---------------------------------------------------------------- set: night bedroom
STARS = [((j * 137) % 300 + 210, (j * 71) % 220 + 470) for j in range(14)]
def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), P(C("34406e")))
    for y in range(420, FLOOR, 90):
        for x in range((y // 90 % 2) * 45, W, 90): cv.drawCircle(x, y, 7, P(C("3d4a7c")))
    # window with moon
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(180, 440, 540, 760), 16, 16), P(C("e9e4ff")))
    cv.drawRect(skia.Rect(196, 456, 524, 744), P(0, shader=lin(0, 456, 0, 744, [C("0f1638"), C("2b3a7a")])))
    for i, (sx, sy) in enumerate(STARS):
        a = 0.5 + 0.5 * math.sin(t * 2 + i)
        cv.drawCircle(sx, sy, 3 + (i % 3), P(C("ffffff", a)))
    cv.drawCircle(450, 530, 44, P(C("fff2c0"))); cv.drawCircle(470, 518, 40, P(C("2b3a7a")))
    cv.drawCircle(440, 535, 70, P(C("fff2c0", 0.25), blur=20))
    cv.drawLine(360, 456, 360, 744, P(C("e9e4ff"), stroke=10)); cv.drawLine(196, 600, 524, 600, P(C("e9e4ff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(180, 440, 540, 760), 16, 16), P(INK, stroke=6))
    # lamp glow + nightstand
    cv.drawCircle(940, 1050, 260, P(C("ffd27a", 0.22), blur=60))
    cv.drawRect(skia.Rect(840, 1180, 1040, 1590), P(C("6b4a32"))); cv.drawRect(skia.Rect(840, 1180, 1040, 1590), P(INK, stroke=6))
    cv.drawLine(850, 1380, 1030, 1380, P(INK, stroke=5)); cv.drawCircle(940, 1300, 10, P(C("ffd27a")))
    cv.drawRect(skia.Rect(930, 1060, 950, 1180), P(C("4a4a5a")))
    lp = poly([(880, 1070), (1000, 1070), (970, 970), (910, 970)])
    cv.drawPath(lp, P(C("ffe7a8"))); cv.drawPath(lp, P(INK, stroke=5))
    cv.drawRect(skia.Rect(0, FLOOR, W, H), P(C("5a4438")))
    for i in range(6): cv.drawLine(0, FLOOR + 40 + i * 56, W, FLOOR + 40 + i * 56, P(C("4d3a30"), stroke=4))
    cv.drawOval(skia.Rect(80, 1690, 760, 1870), P(C("7a6fb0"))); cv.drawOval(skia.Rect(80, 1690, 760, 1870), P(INK, stroke=6))

def draw_couch(cv):   # headboard + pillows behind people
    hb = skia.RRect.MakeRectXY(skia.Rect(90, 800, 810, 1400), 60, 60)
    cv.drawRRect(hb, P(C("7a5236"))); cv.drawRRect(hb, P(INK, stroke=7))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(130, 840, 770, 1380), 40, 40), P(C("8d6040")))
    for x in (300, 600):
        pl = skia.RRect.MakeRectXY(skia.Rect(x - 150, 930, x + 150, 1120), 60, 60)
        cv.drawRRect(pl, P(C("f4f1ff"))); cv.drawRRect(pl, P(INK, stroke=6))

def couch_front(cv):
    t = _NOW[0]
    p = skia.Path(); p.moveTo(70, 1150); p.quadTo(300, 1120, 450, 1150); p.quadTo(600, 1125, 830, 1150)
    p.lineTo(830, 1560); p.lineTo(70, 1560); p.close()
    cv.drawOval(skia.Rect(60, 1560, 840, 1630), P(C("000000", 0.25), blur=14))
    cv.drawPath(p, P(C("6a8fe8")))
    cv.save(); cv.clipPath(p)
    for k in range(0, 900, 80): cv.drawLine(k, 1100, k + 60, 1600, P(C("8fb0ff"), stroke=24))
    cv.restore(); cv.drawPath(p, P(INK, stroke=7))
    cv.drawRect(skia.Rect(70, 1150, 830, 1200), P(C("f4f1ff"))); cv.drawRect(skia.Rect(70, 1150, 830, 1200), P(INK, stroke=5))

_NOW = [0.0]
_rf = render_frame
def render_frame(*a, **k):
    _NOW[0] = a[1] if len(a) > 1 else k.get("t", 0); return _rf(*a, **k)

def zzz(cv, t, x, y):
    for j in range(3):
        q = ((t * 0.7) + j / 3) % 1; f = skia.Font(TF_BLACK, 44 + 36 * q); al = min(1, q * 4) * (1 - q)
        cv.save(); cv.translate(x + 60 * q, y - 180 * q); cv.rotate(-12)
        cv.drawString("Z", 0, 0, f, P(C("ffffff", al), stroke=10)); cv.drawString("Z", 0, 0, f, P(C("3b6fd8", al))); cv.restore()

def WORLD_TOP(cv, t, us, gs):
    hx, hy = head_world(pos("H", t)[0], gs)
    if (t < S(4) or ROLL[0] + 1 <= t < S(18) + 0.4) and not any(S(i) <= t < E(i) for i in (0, 3, 17)):
        zzz(cv, t, hx - 120, hy - 120)
    if t < OPEN[0]:
        gx, gy = head_world(pos("G", t)[0], us); zzz(cv, t + 0.4, gx + 60, gy - 120)
    if pos("G", t)[1] >= 0.5:      # carrying pillow
        ga = hands_world(pos("G", t)[0], us, False)[0]
        pillow(cv, ga[0] - 10, ga[1] - 20, -10, 1.0); hand_dot(cv, ga)
    if WALK[0] <= t < WALK[1]: speed_lines(cv, pos("G", t)[0] - 160, 950, -1)

# ---------------------------------------------------------------- inserts
def silhouette(cv, x, y, s, col):
    cv.drawCircle(x, y - 70 * s, 48 * s, P(C(col)))
    p = skia.Path(); p.moveTo(x - 90 * s, y + 110 * s); p.quadTo(x - 90 * s, y, x, y - 10 * s); p.quadTo(x + 90 * s, y, x + 90 * s, y + 110 * s); p.close()
    cv.drawPath(p, P(C(col)))

def michael_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1140, 5, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-210, -200, 210, 200), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.35), blur=12)); cv.drawRRect(r, P(C("141a33"))); cv.drawRRect(r, P(C("ffffff"), stroke=6))
    silhouette(cv, 0, 10, 1.1, "6b7394")
    text(cv, "?", 0, -40, 90, C("ffd23f"), tf=TF_BLACK)
    text(cv, "MICHAEL??", 0, 170, 48, C("ff6b6b"), tf=TF_BLACK)
    card_out(cv)

def poster_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 830, 1060, 4, 0.66)
    r = skia.Rect(-230, -300, 230, 300)
    cv.drawRect(r, P(C("000000", 0.35), blur=14))
    cv.drawRect(r, P(0, shader=lin(0, -300, 0, 300, [C("ff8a6b"), C("8a3aff"), C("1f1a44")])))
    cv.drawRect(r, P(C("ffffff"), stroke=8))
    text(cv, "NOW STREAMING", 0, -240, 30, C("ffffff"), tf=TF_BLACK)
    silhouette(cv, 0, 20, 1.4, "1a1430")
    text(cv, "MICHAEL", 0, 190, 84, C("ffd23f"), tf=TF_BLACK)
    text(cv, "a love story", 0, 240, 34, C("ffffff"), tf=TF_B)
    card_out(cv)

HUD = dict(labels=("DANIEL'S JEALOUSY", "SOPHIA'S SLEEP"), t0=S(0) + 0.2,
           keys=([(0, 0.0), (S(1), 0.3), (S(3), 0.6), (SIT[0], 0.8), (S(12), 0.9), (S(16), 1.0), (S(17), 1.0), (S(19) + 1.0, 0.3), (S(20), 0.05), (S(21), 0.2), (E(22), 0.1)],
                 [(0, 1.0), (S(4), 0.6), (S(5), 0.3), (S(9), 0.1), (ROLL[0], 0.4), (S(17), 0.9), (S(18), 0.0), (E(22), 0.2)]),
           hide=[])

def OVERLAY(cv, t):
    tag(cv, t, 0.2, S(1) - 0.2, "*SLEEP TALKING*", 486, col="3a7bd5", fg="ffffff")
    tag(cv, t, OPEN[0], S(2), "*EYES SLOWLY OPEN*", 486, col="141414", fg="ffd23f")
    michael_card(cv, t, S(2), E(3) + 0.3)
    tag(cv, t, SIT[0], S(4) + 0.4, "*SITS UP IMMEDIATELY*", 486, col="e8262a", fg="ffffff")
    stamp(cv, t, S(10) + 1.2, E(10) + 0.3, "BETRAYAL?!", 760, 1180, col="e8262a", size=58, rot=8)
    stamp(cv, t, S(16) + 1.0, E(16) + 0.4, "SUSPICIOUS SALESMAN", 540, 1180, col="8a3aff", size=48, rot=-6)
    tag(cv, t, ROLL[0], S(17), "*ROLLS EYES*", 486, col="141414", fg="ffd23f")
    bigtext(cv, t, JUMP[0], JUMP[0] + 0.9, "THAT'S IT!", 540, 760, 110, "e8262a", -6)
    poster_card(cv, t, S(19) + 1.6, E(19) + 0.5)
    tag(cv, t, BACK[0], S(21), "*QUIETLY GETS BACK INTO BED*", 486, col="141414", fg="ffd23f", size=44)
    tag(cv, t, E(22) + 0.1, BLACK, "JEALOUS OF: A DREAM", 486, col="141414", fg="ffd23f", size=48)

DIM = [ROLL]
PUNCH = [(S(2), 0.1), (SIT[0], 0.12), (S(9), 0.08), (S(17) + 0.6, 0.12)]
SHAKE = [(SIT[0], 10), (JUMP[0], 14), (S(18), 10)]
CAM = [(0, S(1), lambda t: (1.12, 540, 1060)),
       (ROLL[0], S(17), lambda t: H_CU(t, 1.6)),
       (S(17), JUMP[0], lambda t: G_CU(t, lerp(1.6, 2.1, ss(S(17), E(17), t)))),
       (JUMP[0], S(19), lambda t: (1.05, 560, 1020)),
       (BACK[0], S(21), lambda t: (1.05, 560, 1040)),
       (E(22) + 0.1, TOTAL, lambda t: (1.12, 480, 1040))]

def MUSIC():
    return [("romantic", 0, S(1), 0.35), ("tension", S(1), S(11), 0.4), ("bouncy", S(11), S(17), 0.45), ("chase", JUMP[0], S(19) + 1.0, 0.5), ("sweet", S(19) + 1.0, TOTAL, 0.45)]
def SFX():
    return [("chime", 0.2, 0.04), ("tick", OPEN[0], 0.12, 1500), ("scratch", S(2)), ("pop", S(2), 0.15), ("whoosh", SIT[0], 0.3, 0.4), ("thud", SIT[0] + 0.3, 0.3, 80),
            ("pop", S(10) + 1.2, 0.15), ("pop", S(16) + 1.0, 0.15), ("crickets", ROLL[0], S(17)), ("freeze", S(17) + 0.6),
            ("whoosh", JUMP[0], 0.35, 0.5), ("thud", JUMP[1], 0.5, 70), ("steps", WALK[0], WALK[1], 0.2, 0.14), ("gasp", S(18) + 0.6, 0.15),
            ("pop", S(19) + 1.6, 0.15), ("chime", S(19) + 1.7, 0.06), ("crickets", E(20), BACK[0] + 0.4), ("steps", BACK[0], BACK[1], 0.2, 0.12), ("boing", E(22) + 0.1)]

if __name__ == "__main__":
    main()
