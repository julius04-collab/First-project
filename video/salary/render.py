import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When she wants to know your salary…", "\"HOW MUCH DO YOU EARN?!\""]

# ---------------------------------------------------------------- beats
INTERRO = (S(7), E(13) + 0.3)
PHONE = E(13) + 0.1
LEAN = (E(25) + 0.05, S(26))
GRAB = (E(26) + 0.1, E(26) + 0.6)
WIND = (E(27) + 0.05, E(27) + 0.35)
FLY = (E(27) + 0.35, E(27) + 0.7)
ANGRY.update({6, 13, 19, 21, 24})

# ---------------------------------------------------------------- acting
act("H", 0, "sweet", "rest", look=(1.0, 0.0))
act("G", 0, "smile", "rest")
act("H", S(0), "sweet", "pray")
act("G", S(1), "sus", "rest", look=(-1.0, 0.0))
act("H", S(2), "sweet", "rest", tilt=12)
act("G", S(3), "sus", "chin", brows=(-16, -16))
act("H", S(4), "flat", "hips")
act("G", S(5), "smug", "shrug")
act("H", S(6), "mad", "both_up")
act("H", S(7), "sus", "rest", handR=(120, -60), handL=(40, 40), lean=6, brows=(-14, -14))
act("G", S(8), "nervous", "rest", look=(-1.0, 0.0))
act("H", S(9), "sus", "point", handR=(200, -40), lean=6, brows=(-14, -14))
act("G", S(10), "panic", "rest")
act("H", S(11), "flat", "rest", handR=(120, -60), handL=(40, 40))
act("G", S(12), "sus", "point", handR=(-200, -60))
act("H", S(13), "mad", "up")
act("H", PHONE, "smug", "rest", handR=(100, -80), look=(0.6, 0.6))
act("G", S(15), "shock", "rest")
act("H", S(16), "smug", "rest", handR=(100, -80), look=(1.0, 0.0))
act("G", S(16) + 2.5, "nervous", "rest", handL=(-40, -170), handR=(40, -170), look=(-1.0, 0.0))
act("G", S(17), "panic", "rest")
act("H", S(18), "proud", "rest", handR=(100, -80))
act("G", S(19), "shock", "both_up")
act("H", S(20), "sweet", "rest", handR=(100, -80), tilt=10)
act("G", S(21), "mad", "rest", handR=(150, -80))
act("H", S(22), "sus", "fold")
act("G", S(23), "smug", "chest")
act("H", S(24), "mad", "both_up")
act("G", S(25), "nervous", "shrug")
act("G", LEAN[0], "smug", "rest", lean=-16, look=(-1.0, 0.1), handL=(-60, -120))
act("H", LEAN[0], "n", "rest", lean=10, look=(1.0, 0.0))
act("G", E(26) + 0.05, "smug", "rest", lean=-6, look=(-1.0, 0.0))
act("H", E(26) + 0.05, "angry", "rest", handL=(-40, 160))
act("H", GRAB[1], "angry", "rest", handL=(-60, 140))
act("G", GRAB[1], "panic", "rest", look=(0.0, 0.0))
act("G", S(27), "panic", "both_up", look=(0.0, -0.1))
act("H", WIND[0], "angry", "rest", handL=(-100, -190), tilt=-8)
act("H", FLY[0], "angry", "rest", handL=(230, -110), tilt=6, mouth="o")
act("G", FLY[1], "shock", "rest", eyes="closed", lean=-14, tilt=12)

# ---------------------------------------------------------------- props
def headphones(cv, x, st):
    hx, hy = head_world(x, st)
    p = skia.Path(); p.addArc(skia.Rect(hx - 84, hy + 40, hx + 84, hy + 150), 10, 160)
    cv.drawPath(p, P(INK, stroke=20)); cv.drawPath(p, P(C("8a3aff"), stroke=12))
    for k in (-1, 1):
        r = skia.RRect.MakeRectXY(skia.Rect(hx + k * 86 - 24, hy + 70, hx + k * 86 + 24, hy + 136), 16, 16)
        cv.drawRRect(r, P(C("2b2b38"))); cv.drawRRect(r, P(INK, stroke=5))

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
    if not us.get("lean"): headphones(cv, gx, us)
    ha, hb = hands_world(hx, gs, True)
    if PHONE <= t < E(22):
        phone(cv, hb[0], hb[1] - 30, rot=-6, glow=True); hand_dot(cv, hb)
    if S(7) - 0.2 <= t < PHONE:
        cv.save(); cv.translate(ha[0] + 10, ha[1] - 20); cv.rotate(-10)
        cv.drawRect(skia.Rect(-40, -55, 40, 55), P(C("fff6a0"))); cv.drawRect(skia.Rect(-40, -55, 40, 55), P(INK, stroke=4))
        for j in range(4): cv.drawLine(-28, -35 + j * 20, 28, -35 + j * 20, P(C("9aa0ad"), stroke=3))
        cv.restore(); hand_dot(cv, ha)
    if GRAB[1] <= t < FLY[0]: hand_dot(cv, ha)
    if FLY[0] <= t:
        pp = pillow_pos(t, gs); pillow(cv, *pp[:2], pp[2])
    if S(16) + 2.5 <= t < E(16) + 0.4:
        hgx, hgy = head_world(gx, us)
        cv.drawCircle(hgx, hgy + 130, 140, P(C("ffd23f", 0.35), blur=30))
    if INTERRO[0] <= t < INTERRO[1]:
        cv.drawLine(560, 0, 560, 520, P(INK, stroke=6))
        lp = poly([(480, 520), (640, 520), (600, 460), (520, 460)])
        cv.drawPath(lp, P(C("3a3a48"))); cv.drawPath(lp, P(INK, stroke=5))
        cv.drawPath(poly([(480, 520), (640, 520), (900, 1500), (220, 1500)]), P(C("fff6a0", 0.18)))

# ---------------------------------------------------------------- inserts
def calc_screen(cv, t):
    cv.drawRect(skia.Rect(-400, -620, 400, 620), P(C("1f2a44")))
    text(cv, "DANIEL: FINANCIAL", 0, -460, 52, C("ffd23f"), tf=TF_BLACK); text(cv, "INVESTIGATION", 0, -400, 52, C("ffd23f"), tf=TF_BLACK)
    rows = (("Lifestyle", "comfy", S(16) + 0.4), ("Expenses", "suspicious", S(16) + 1.5), ("Headphones", "$350", S(16) + 2.6))
    for j, (a_, b_, ta) in enumerate(rows):
        if t >= ta:
            y = -280 + j * 110
            text(cv, a_, -320, y, 50, C("ffffff"), tf=TF_B, align="l"); text(cv, b_, 320, y, 50, C("ff6b6b" if j == 2 else "8fd3ff"), tf=TF_BLACK, align="r")
    cv.drawLine(-330, 80, 330, 80, P(C("ffffff", 0.5), stroke=4))
    if t >= S(18) + 0.4:
        text(cv, "ESTIMATE:", 0, 200, 56, C("ffffff"), tf=TF_B)
        k = ease_out_back(clamp((t - S(18) - 0.4) / 0.3), 2.0)
        cv.save(); cv.translate(0, 340); cv.scale(max(0.01, k), max(0.01, k)); text(cv, "$4,000", 0, 0, 150, C("23e07a"), tf=TF_BLACK); cv.restore()
        text(cv, "per month", 0, 430, 46, C("ffffff"), tf=TF_B)

def whisper_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 820, -2, 0.9)
    r = skia.RRect.MakeRectXY(skia.Rect(-260, -90, 260, 90), 60, 60)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "*whispers*", 0, 20, 60, C("888888"), tf=TF_BLACK)
    card_out(cv)

HUD = dict(labels=("SALARY: SECRET", "SOPHIA'S INVESTIGATION"), t0=S(0) + 0.2,
           keys=([(0, 1.0), (S(7), 0.9), (S(13), 0.8), (S(16) + 2.6, 0.5), (S(18) + 0.4, 0.15), (S(26), 0.3), (FLY[1], 0.0)],
                 [(0, 0.1), (S(7), 0.3), (S(11), 0.5), (S(14), 0.7), (S(18) + 0.4, 0.95), (S(26), 0.5), (E(26) + 0.3, 1.0)]),
           hide=[(S(14) - 0.2, E(18) + 1.0)])

def OVERLAY(cv, t):
    stamp(cv, t, S(3) + 0.8, E(3) + 0.3, "DANGER", 760, 1180, col="e8262a", size=66, rot=8)
    stamp(cv, t, S(5) + 0.6, E(5) + 0.4, "VAGUE", 760, 1180, col="f39c12", size=66, rot=-8)
    tag(cv, t, INTERRO[0], INTERRO[1], "*INTERROGATION MODE*", 486, col="141414", fg="ffd23f")
    stamp(cv, t, S(12) + 1.2, E(12) + 0.4, "TAX DEPARTMENT", 760, 1180, col="3a7bd5", size=54, rot=8)
    phone_screen(cv, t, S(14) - 0.1, E(18) + 0.9, 540, 880, 0.78, 0, calc_screen)
    bigtext(cv, t, S(19), E(19) + 0.5, "$4,000?!", 540, 760, 130, "23a455", -6)
    stamp(cv, t, S(21) + 1.2, E(21) + 0.4, "LIFE: RUINED", 760, 1180, col="e8262a", size=60, rot=8)
    whisper_card(cv, t, LEAN[0], E(26) + 0.2)
    tag(cv, t, GRAB[0], S(27), "*GRABS PILLOW*", 486, col="e8262a", fg="ffffff")
    if FLY[1] <= t < BLACK: bigtext(cv, t, FLY[1], BLACK, "BONK!", 820, 820, 110, "e8262a", 8)
    tag(cv, t, FLY[1] + 0.2, BLACK, "SALARY: STILL CLASSIFIED", 486, col="141414", fg="ffd23f", size=48)

DIM = [INTERRO, (GRAB[0], S(27))]
PUNCH = [(S(6), 0.1), (S(19), 0.16), (S(24), 0.1), (FLY[1], 0.08)]
SHAKE = [(S(6), 8), (S(19), 14), (S(24), 10), (FLY[1], 14)]
CAM = [(0, S(0), lambda t: (1.12, 540, 1040)),
       (INTERRO[0], INTERRO[1], lambda t: (lerp(1.2, 1.4, ss(*INTERRO, t)), 470, 1000)),
       (LEAN[0], E(26) + 0.1, lambda t: (1.6, 450, 960)),
       (GRAB[0], S(27), lambda t: (lerp(1.4, 1.9, ss(GRAB[0], GRAB[1], t)), lerp(470, 620, ss(GRAB[0], GRAB[1], t)), 1000)),
       (S(27), TOTAL, lambda t: (1.15, 520, 1000))]

def MUSIC():
    return [("sweet", 0, S(7), 0.45), ("tension", S(7), S(19), 0.45), ("bouncy", S(19), LEAN[0], 0.5), ("tension", LEAN[0], GRAB[1], 0.4), ("chase", GRAB[1], TOTAL, 0.5)]
def SFX():
    return [("thud", S(3) + 0.8, 0.35, 70), ("pop", S(5) + 0.6, 0.15), ("thud", S(6), 0.35, 80), ("tick", S(7) - 0.1, 0.15, 1200),
            ("pop", S(12) + 1.2, 0.15), ("pop", S(14) - 0.1, 0.15), ("calc", S(16) + 0.4, 8, 0.07), ("calc", S(16) + 1.5, 6, 0.07), ("calc", S(16) + 2.6, 6, 0.07),
            ("ding", S(18) + 0.4, 0.1, 2093), ("scratch", S(19)), ("thud", S(19) + 0.05, 0.4, 60), ("pop", S(21) + 1.2, 0.15),
            ("thud", S(24), 0.35, 80), ("whoosh", LEAN[0], 0.3, 0.2), ("crickets", E(26), GRAB[1]), ("whoosh", GRAB[0], 0.25, 0.3),
            ("whoosh", FLY[0], 0.35, 0.5), ("thud", FLY[1], 0.6, 120), ("pop", FLY[1] + 0.02, 0.3)]

if __name__ == "__main__":
    main()
