import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When she becomes your alarm clock…", "\"FIVE MORE MINUTES…\""]

# ---------------------------------------------------------------- beats
LEAVE = (E(3) + 0.7, E(3) + 1.5)
LATER = (E(3) + 1.6, S(4) - 0.2)
LATER_T = (LATER[0] + LATER[1]) / 2
RINGING = (LATER[1], E(7) + 0.3)
EVIL = (E(8) + 0.1, S(9))
PLAY = E(11) + 0.25
JUMP = (S(12) + 0.7, S(12) + 1.05)
OFF = E(17) + 0.15
REACH = (E(20) + 0.2, S(21))
RUN = E(21) + 0.1
ANGRY.update({0, 2, 4, 6, 12, 13, 15, 17, 21})

PIV = (830.0, 1205.0)        # Daniel's hip while lying in bed
GX_STAND = 760.0
HX = 175.0

POS["H"] = [(0, 0, HX, HX, 1.0, 1.0)]
move("H", LEAVE[0], LEAVE[1], -260.0)
POS["H"].append((LATER_T, LATER_T, -260.0, HX, 1.0, 1.0))
POS["G"] = [(0, 0, GX_STAND, GX_STAND, 1.0, 1.0)]
move("G", RUN, RUN + 0.6, 1500.0)

def lying(t): return t < JUMP[0]

# ---------------------------------------------------------------- acting
SLEEP = dict(eyes="closed", mouth="flat", brows=(4, 4), grass=None, mute=False)
act("G", 0, "n", "rest", **dict(SLEEP, mouth="o"))
act("G", S(1), "n", "rest", **SLEEP)
act("G", E(3), "n", "rest", **dict(SLEEP, mouth="o"))
act("G", S(5), "n", "rest", **SLEEP)
act("G", S(10), "n", "rest", **dict(SLEEP, mouth="smile"))
act("G", JUMP[0], "panic", "both_up")
act("G", S(13), "panic", "both_up")
act("G", S(15), "mad", "point", handR=(-200, -60))
act("G", S(17), "panic", "pray")
act("G", OFF + 0.2, "dead", "rest", sweat=True)
act("G", S(18), "smug", "chin", look=(-1.0, 0.0))
act("G", S(20), "smug", "chest", eyes="happy")
act("G", REACH[0] + 0.3, "panic", "rest", look=(-1.0, 0.2))
act("G", S(21), "panic", "both_up", look=(-1.0, 0.2))
act("G", RUN, "panic", "rest", look=(1.0, 0.0), lean=12)

act("H", 0, "mad", "hips", look=(1.0, 0.4))
act("H", S(0), "mad", "both_up", look=(1.0, 0.4))
act("H", S(1), "angry", "hips", look=(1.0, 0.4))
act("H", S(2), "mad", "up", look=(1.0, 0.4))
act("H", E(3) + 0.1, "sad", "rest", eyes="closed", look=(1.0, 0.4))
act("H", S(4) - 0.3, "mad", "both_up", look=(1.0, 0.4))
act("H", S(5), "angry", "hips", look=(1.0, 0.4))
act("H", S(6), "mad", "point", handR=(220, 20), look=(1.0, 0.4))
act("H", S(7), "dead", "fold", look=(1.0, 0.4))
act("H", S(8), "sus", "fold", look=(1.0, 0.4))
act("H", EVIL[0], "smug", "rest", look=(0.0, 0.0), brows=(-20, -20))
act("H", S(9), "sweet", "pray", look=(1.0, 0.4))
act("H", S(11), "smug", "rest", handR=(120, -40), look=(1.0, 0.4))
act("H", PLAY - 0.15, "smug", "rest", handR=(150, -170), look=(1.0, 0.2))
act("H", S(14), "happy", "rest", handR=(150, -170), look=(1.0, 0.0))
act("H", S(16), "smug", "rest", handR=(150, -170))
act("H", OFF, "sweet", "rest", handR=(90, -40))
act("H", S(19), "flat", "fold")
act("H", REACH[0], "smug", "rest", handR=lambda t: lerp2((90, -40), (150, -170), ss(REACH[0], REACH[1], t)), brows=(-20, -20))
act("H", S(21), "smug", "rest", handR=(150, -170), brows=(-20, -20))

def OUTFIT(t): return dict(dress="7ec8f0", skirt="7ec8f0")

_guy_base = guy_state
def guy_state(t):
    st = _guy_base(t)
    if lying(t):
        st.update(rot=(-90, PIV[0], PIV[1]), layer="back", rise=1.0, handL=(10, 110), handR=(-10, 110))
        st["bob"] = 4 * math.sin(t * 2.2)
        return st
    if t < JUMP[1]:
        q = ss(*JUMP, t)
        st.update(rot=(lerp(-90, 0, q), lerp(PIV[0], GX_STAND, q), lerp(PIV[1], 1127 - 160 * math.sin(math.pi * q), q)), layer="front", rise=1.0)
        return st
    st["layer"] = "front"
    if t < JUMP[1] + 0.3: st["bob"] = 60 * math.sin(math.pi * (t - JUMP[1]) / 0.3)
    return st

def phone_ringing(t): return RINGING[0] <= t < RINGING[1]

# ---------------------------------------------------------------- set: bedroom
def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), P(C("e8e0ff")))
    for y in range(420, FLOOR, 90):
        for x in range((y // 90 % 2) * 45, W, 90): cv.drawCircle(x, y, 7, P(C("dcd2fa")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(600, 430, 940, 760), 16, 16), P(C("ffffff")))
    cv.drawRect(skia.Rect(616, 446, 924, 744), P(0, shader=lin(0, 446, 0, 744, [C("ffb36b"), C("ffe2a0"), C("bfe6ff")])))
    cv.drawCircle(700, 640, 50, P(C("fff2a0"))); cv.drawCircle(700, 640, 80, P(C("fff2a0", 0.4), blur=20))
    cv.drawLine(770, 446, 770, 744, P(C("ffffff"), stroke=10)); cv.drawLine(616, 595, 924, 595, P(C("ffffff"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(600, 430, 940, 760), 16, 16), P(INK, stroke=6))
    # wall clock
    cv.drawCircle(220, 560, 80, P(C("ffffff"))); cv.drawCircle(220, 560, 80, P(INK, stroke=6))
    hh = -math.pi / 2 + (7 + t / 60) / 12 * 2 * math.pi; mm = -math.pi / 2 + ((t * 0.5) % 60) / 60 * 2 * math.pi
    cv.drawLine(220, 560, 220 + 40 * math.cos(hh), 560 + 40 * math.sin(hh), P(INK, stroke=8)); cv.drawLine(220, 560, 220 + 60 * math.cos(mm), 560 + 60 * math.sin(mm), P(C("e8262a"), stroke=5))
    text(cv, "LATE!", 220, 680, 30, C("e8262a"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(0, FLOOR, W, H), P(C("b98b62")))
    for i in range(6): cv.drawLine(0, FLOOR + 40 + i * 56, W, FLOOR + 40 + i * 56, P(C("a87a52"), stroke=4))
    cv.drawOval(skia.Rect(80, 1690, 760, 1870), P(C("f6a6c0"))); cv.drawOval(skia.Rect(80, 1690, 760, 1870), P(INK, stroke=6))

def draw_couch(cv):   # bed (behind people)
    cv.drawOval(skia.Rect(330, 1570, 1120, 1640), P(C("000000", 0.22), blur=14))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(320, 900, 400, 1600), 30, 30), P(C("8a5a3a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(320, 900, 400, 1600), 30, 30), P(INK, stroke=7))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(380, 1240, 1110, 1420), 24, 24), P(C("ffffff"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(380, 1240, 1110, 1420), 24, 24), P(INK, stroke=7))
    cv.drawRect(skia.Rect(380, 1420, 1110, 1500), P(C("8a5a3a"))); cv.drawRect(skia.Rect(380, 1420, 1110, 1500), P(INK, stroke=6))
    for x in (420, 1070): cv.drawRect(skia.Rect(x - 12, 1500, x + 12, 1580), P(C("5a3a24")))
    pl = skia.RRect.MakeRectXY(skia.Rect(400, 1150, 560, 1250), 40, 40)
    cv.drawRRect(pl, P(C("fff6ea"))); cv.drawRRect(pl, P(INK, stroke=6))
def couch_front(cv): pass

def blanket(cv, t):
    if t >= JUMP[0] + 0.9: return
    q = ss(JUMP[0], JUMP[0] + 0.7, t)
    cv.save(); cv.translate(800 + 500 * q, 1170 - 700 * math.sin(math.pi * min(1, q * 1.2)) * 0.6 - 200 * q); cv.rotate(40 * q)
    bob = 4 * math.sin(t * 2.2) if lying(t) else 0
    p = skia.Path(); p.moveTo(-290, 30); p.quadTo(-280, -70 - bob, -200, -80 - bob); p.quadTo(0, -110 - bob, 160, -70)
    p.quadTo(300, -60, 310, 30); p.lineTo(310, 250); p.lineTo(-290, 250); p.close()
    cv.drawPath(p, P(C("6a8fe8")))
    cv.save(); cv.clipPath(p)
    for k in range(-300, 320, 70): cv.drawLine(k, -120, k + 40, 180, P(C("8fb0ff"), stroke=22))
    cv.restore(); cv.drawPath(p, P(INK, stroke=7))
    cv.restore()

def alarm_phone(cv, t, x=560, y=1110):
    jit = (6 * math.sin(t * 70), 4 * math.cos(t * 63)) if phone_ringing(t) else (0, 0)
    cv.save(); cv.translate(x + jit[0], y + jit[1]); cv.rotate(80)
    r = skia.RRect.MakeRectXY(skia.Rect(-30, -52, 30, 52), 10, 10)
    cv.drawRRect(r, P(C("1c1c24"))); cv.drawRRect(r, P(INK, stroke=4))
    cv.drawRect(skia.Rect(-24, -44, 24, 44), P(C("ff6b6b" if phone_ringing(t) and (t * 4) % 1 < 0.5 else "8fd3ff")))
    cv.restore()
    if phone_ringing(t):
        for k in range(3):
            q = ((t * 1.5 + k / 3) % 1); r_ = 40 + 70 * q
            cv.drawArc(skia.Rect(x - r_, y - r_, x + r_, y + r_), -60, 120, False, P(C("e8262a", 1 - q), stroke=6))
            cv.drawArc(skia.Rect(x - r_, y - r_, x + r_, y + r_), 120, 120, False, P(C("e8262a", 1 - q), stroke=6))

def zzz(cv, t, x, y):
    for j in range(3):
        q = ((t * 0.7) + j / 3) % 1; f = skia.Font(TF_BLACK, 50 + 40 * q); al = min(1, q * 4) * (1 - q)
        cv.save(); cv.translate(x + 60 * q, y - 200 * q); cv.rotate(-12)
        cv.drawString("Z", 0, 0, f, P(C("ffffff", al), stroke=10)); cv.drawString("Z", 0, 0, f, P(C("3b6fd8", al))); cv.restore()

def WORLD_FRONT(cv, t, us, gs):
    blanket(cv, t)
    if t < JUMP[0]: alarm_phone(cv, t)

def WORLD_TOP(cv, t, us, gs):
    hx = pos("H", t)[0]; ha, hb = hands_world(hx, gs, True)
    if lying(t) and not (S(1) <= t < E(1) or S(3) <= t < E(3) or S(5) <= t < E(5) or S(7) <= t < E(7) or S(10) <= t < E(10)):
        zzz(cv, t, 470, 1080)
    if JUMP[0] <= t: alarm_phone(cv, t, 560, 1250) if False else None
    if PLAY - 0.15 <= t < OFF + 0.3 or REACH[0] <= t:
        loud = PLAY <= t < OFF or t >= S(21) + 0.4
        phone(cv, hb[0], hb[1] - 30, rot=-10, s=1.0, glow=loud, screen="ffd23f" if loud else "8fd3ff"); hand_dot(cv, hb)
        if loud:
            for k in range(3):
                q = ((t * 2 + k / 3) % 1); r_ = 50 + 120 * q
                cv.drawArc(skia.Rect(hb[0] - r_, hb[1] - 30 - r_, hb[0] + r_, hb[1] - 30 + r_), -50, 100, False, P(C("ff8a3c", 1 - q), stroke=8))
    if EVIL[0] <= t < S(9) + 0.5:
        cv.drawCircle(hx, 850, 170, P(C("8a3aff", 0.18), blur=40))
    if JUMP[0] <= t < JUMP[1] + 0.6:
        for j in range(6): cv.drawLine(GX_STAND - 200 + j * 70, 650, GX_STAND - 220 + j * 70, 560, P(C("141414", 0.5), stroke=6))
    if RUN <= t: speed_lines(cv, pos("G", t)[0], 900, -1)

# ---------------------------------------------------------------- inserts
def later_card(cv, t):
    if not (LATER[0] <= t < LATER[1]): return
    q = (t - LATER[0]) / (LATER[1] - LATER[0])
    x0 = lerp(-W, 0, ss(0, 0.3, q)) + lerp(0, W, ss(0.7, 1.0, q))
    cv.save(); cv.translate(x0, 0)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=lin(0, 0, 0, H, [C("8fd3ff"), C("3a7bd5")])))
    for j in range(30): cv.drawCircle((j * 197) % W, (j * 331) % H, 6 + (j % 4) * 3, P(C("ffffff", 0.35)))
    text(cv, "10 MINUTES LATER…", W / 2, 940, 96, C("ffffff"), tf=TF_BLACK)
    text(cv, "(the alarm is still ringing)", W / 2, 1030, 46, C("141414"), tf=TF_BLACK)
    cv.restore()

def snooze_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1100, 5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-220, -170, 220, 170), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("141414"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "SNOOZE COUNT", 0, -90, 38, C("ffd23f"), tf=TF_BLACK)
    n = 4 + (1 if t > S(3) + 0.6 else 0)
    text(cv, str(n), 0, 90, 190, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def brain_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1100, -5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-220, -200, 220, 200), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    for (bx, by, br) in ((-50, -40, 60), (40, -50, 64), (-70, 20, 50), (20, 20, 70), (80, 0, 50)): cv.drawCircle(bx, by, br, P(C("ff9db0")))
    for (bx, by, br) in ((-50, -40, 60), (40, -50, 64), (-70, 20, 50), (20, 20, 70), (80, 0, 50)): cv.drawCircle(bx, by, br, P(INK, stroke=4))
    for (bx, by, br) in ((-50, -40, 56), (40, -50, 60), (-70, 20, 46), (20, 20, 66), (80, 0, 46)): cv.drawCircle(bx, by, br, P(C("ff9db0")))
    text(cv, "NOISE FILTER: ON", 0, 140, 34, C("23a455"), tf=TF_BLACK)
    text(cv, "blocks: alarms, Sophia", 0, 180, 26, C("888888"), tf=TF_B)
    card_out(cv)

def speaker_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 800, -4, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-330, -150, 330, 150), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ff8a3c"))); cv.drawRRect(r, P(INK, stroke=6))
    sp = poly([(-250, -40), (-200, -40), (-130, -100), (-130, 100), (-200, 40), (-250, 40)])
    cv.drawPath(sp, P(C("ffffff"))); cv.drawPath(sp, P(INK, stroke=5))
    for k in range(3):
        r_ = 60 + k * 40 + 6 * math.sin(t * 20 + k)
        cv.drawArc(skia.Rect(-130 - r_, -r_, -130 + r_, r_), -45, 90, False, P(C("ffffff"), stroke=10))
    text(cv, "MOTIVATION.mp3", 110, -20, 46, C("ffffff"), tf=TF_BLACK)
    text(cv, "VOLUME: MAX", 110, 50, 40, C("141414"), tf=TF_BLACK)
    card_out(cv)

HUD = dict(labels=("DANIEL: AWAKE", "SOPHIA'S PATIENCE"), t0=S(0) - 0.3,
           keys=([(0, 0.02), (S(5), 0.04), (JUMP[0], 1.0)],
                 [(0, 0.55), (S(2), 0.35), (S(4), 0.18), (S(6), 0.08), (EVIL[0], 0.0), (S(14), 1.0)]),
           hide=[(LATER[0], LATER[1])])

def OVERLAY(cv, t):
    tag(cv, t, 0.1, S(0), "*SLEEPING LIKE A BABY*", 486, col="3a7bd5", fg="ffffff")
    snooze_card(cv, t, S(2) + 0.3, E(3) + 0.4)
    tag(cv, t, E(3) + 0.15, LEAVE[1], "*SIGHS*", 486, col="141414", fg="ffffff")
    if RINGING[0] <= t < S(5): bigtext(cv, t, RINGING[0] + 0.2, S(5), "RING RING!", 760, 980, 90, "e8262a", -8)
    if S(6) + 0.6 <= t < E(6) + 0.4: bigtext(cv, t, S(6) + 0.6, E(6) + 0.4, "← EAR", 760, 1000, 80, "e8262a", 0)
    brain_card(cv, t, S(7) + 0.3, E(7) + 0.4)
    tag(cv, t, EVIL[0], S(9) + 0.3, "*EVIL SMILE*", 486, col="8a3aff", fg="ffffff")
    speaker_card(cv, t, PLAY, E(12) + 0.4)
    bigtext(cv, t, JUMP[0], JUMP[0] + 1.0, "BOING!", 760, 520, 100, "e8262a", 8) if False else None
    stamp(cv, t, S(14) + 0.5, E(14) + 0.4, "ALARM 2.0", 400, 1180, col="ff8a3c", size=62, rot=-8)
    tag(cv, t, OFF, S(18), "*SWITCHES IT OFF*", 486, col="23a455", fg="ffffff")
    stamp(cv, t, S(18) + 2.4, E(18) + 0.3, "5 AM REVENGE", 760, 1180, col="3a7bd5", size=54, rot=8)
    tag(cv, t, REACH[0], S(21), "*SLOWLY REACHES FOR PHONE*", 486, col="141414", fg="ffffff")
    tag(cv, t, RUN + 0.2, BLACK, "DANIEL: WIDE AWAKE", 486, col="e8262a", fg="ffffff", size=50)
def OVERLAY_TOP(cv, t): later_card(cv, t)

DIM = [EVIL, REACH]
PUNCH = [(JUMP[0], 0.12), (S(13), 0.1), (S(21), 0.1)]
SHAKE = [(S(0), 6), (S(12), 16), (S(12) + 0.45, 12), (JUMP[0], 14), (S(13), 10)]
def G_CU(t, z=1.85):
    if lying(t): return (1.55, 520, 1150)
    x, r = pos("G", t); return (z * 0.85, x, 880)
def H_CU(t, z=1.85):
    x, r = pos("H", t); return (z * 0.82, max(x + 160, 420), 900)
CAM = [(0, S(0), lambda t: (1.05, 560, 1050)),
       (LEAVE[0] - 0.3, LATER[0], lambda t: (1.05, 560, 1050)),
       (LATER[1], S(4) + 0.6, lambda t: (1.15, 540, 1030)),
       (S(12), JUMP[1] + 0.6, lambda t: (lerp(1.25, 1.05, ss(S(12), JUMP[1], t)), 560, 1020)),
       (RUN, TOTAL, lambda t: (1.0, 540, 1000))]

def MUSIC():
    return [("romantic", 0, S(0), 0.4), ("bouncy", S(0), LATER[0], 0.45), ("tension", LATER[1], S(9), 0.4), ("sweet", S(9), PLAY, 0.45),
            ("chase", JUMP[0], OFF, 0.6), ("bouncy", OFF + 0.3, REACH[0], 0.45), ("chase", RUN, TOTAL, 0.6)]
def SFX():
    return [("chime", 0.2, 0.05), ("thud", S(2) + 0.3, 0.3, 80), ("pop", S(3) + 0.6, 0.15), ("steps", LEAVE[0], LEAVE[1], 0.18, 0.12),
            ("whoosh", LATER[0], 0.35, 0.5), ("whoosh", LATER[1] - 0.3, 0.3, 0.4), ("ring", RINGING[0], RINGING[1], 0.06), ("pop", S(7) + 0.3, 0.15),
            ("chime", EVIL[0], 0.05), ("tick", PLAY, 0.12, 1500), ("beeps", PLAY + 0.1, OFF, 0.05), ("buzz", S(12), E(12), 0.06),
            ("boing", JUMP[0], 0.35), ("whoosh", JUMP[0], 0.3, 0.5), ("thud", JUMP[1] + 0.25, 0.5, 70), ("tick", OFF, 0.12, 1500),
            ("pop", S(14) + 0.5, 0.15), ("pop", S(18) + 2.4, 0.15), ("crickets", REACH[0], REACH[1]), ("beeps", S(21) + 0.4, TOTAL, 0.05),
            ("whoosh", RUN, 0.3, 0.5), ("steps", RUN, RUN + 0.8, 0.08, 0.18)]

if __name__ == "__main__":
    main()
