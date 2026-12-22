import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When she wants to share EVERYTHING…", "\"WHAT'S YOURS IS MINE\""]

# ---------------------------------------------------------------- beats
TAKE1 = E(1) + 0.1            # she takes the burger
BITE = E(1) + 0.55            # MEGA bite
BACK1 = E(1) + 1.25           # gives it back
JUICE = E(4) + 0.1            # opens juice
GRAB2 = E(9) + 0.1            # takes the bottle
GULP = (E(9) + 0.45, E(9) + 1.6)
BACK2 = E(9) + 1.75
LATER = (E(10) + 0.15, S(11) - 0.15)
LATER_T = (LATER[0] + LATER[1]) / 2
LOOK1 = (E(20) + 0.1, E(20) + 1.1)   # looks at burger
LOOK2 = (E(20) + 1.1, S(21))          # looks at hoodie
ANGRY.update({8, 15})

def after(t): return t >= LATER_T

# positions: Sophia walks in from the left, then sits
POS["H"] = [(0, 0, -160.0, -160.0, 1.0, 1.0)]
move("H", 0.2, 1.4, 300.0)
move("H", 1.45, 1.85, rise=0.0)

def burger_left(t):
    if t < BITE: return 1.0
    return lerp(1.0, 0.38, ss(BITE, BITE + 0.15, t))
def juice_left(t):
    if t < GULP[0]: return 1.0
    return lerp(1.0, 0.42, ss(GULP[0] + 0.2, GULP[1], t))

# ---------------------------------------------------------------- acting
EAT = lambda t: (-50, -150 + 12 * math.sin(t * 7))
act("G", 0, "happy", "rest", handL=EAT, grass=None, look=(-0.2, 0.2))
act("H", 0, "sweet", "rest", look=(1.0, 0.0))
act("H", S(0), "sweet", "pray", look=(1.0, 0.2))
act("G", S(0) + 0.3, "n", "rest", handL=(-60, -110), grass=None, look=(-1.0, 0.0))
act("G", S(1), "smile", "rest", handL=(-200, -60), grass=None)
act("H", TAKE1, "happy", "rest", handR=(150, -130))
act("H", BITE - 0.1, "shock", "rest", handR=(110, -170), lean=6)
act("H", BITE + 0.2, "happy", "rest", handR=(130, -140), eyes="closed")
act("G", BITE, "shock", "rest", handL=(-120, 60), grass=None)
act("H", BACK1, "sweet", "rest")
act("G", BACK1, "shock", "rest", handL=(-60, -60), grass=None, look=(-0.3, 0.6))
act("G", S(2), "mad", "rest", handL=(-60, -60), handR=(150, -90), grass=None, look=(-1.0, 0.0))
act("H", S(3), "sweet", "chest", look=(1.0, -0.2))
act("G", S(4), "sus", "rest", handL=(-60, -60), grass=None, look=(-0.2, 0.6))
act("G", JUICE, "happy", "rest", handL=(-60, -60), handR=(60, -100), grass=None, look=(0.3, 0.3))
act("H", S(5), "sweet", "pray", look=(1.0, 0.2))
act("G", S(6), "sus", "rest", handR=(90, -80), grass=None, look=(-1.0, 0.0))
act("H", S(7), "sweet", "rest", tilt=10)
act("G", S(8), "mad", "rest", handR=(150, -120), handL=(-150, -40), grass=None)
act("H", S(9), "love", "chest", tilt=10)
act("G", S(9) + 0.6, "flat", "rest", handR=(90, -80), grass=None)
act("H", GRAB2, "happy", "rest", handR=(140, -120))
act("G", GRAB2, "shock", "rest", grass=None, look=(-1.0, -0.2))
act("H", GULP[0], "happy", "rest", handR=(90, -200), eyes="closed", tilt=-14, lean=-6)
act("H", BACK2, "sweet", "rest")
act("G", BACK2, "dead", "rest", handR=(60, -60), grass=None, look=(0.1, 0.5))
act("G", S(10), "dead", "rest", handR=(60, -60), grass=None, look=(-0.3, -0.2))
# --- later: she wears his hoodie and holds the burger remains
act("H", LATER_T, "happy", "rest", handL=(-60, -40), look=(0.6, -0.2))
act("G", LATER_T, "n", "rest", look=(-0.5, 0.2))
act("G", S(11), "shock", "point", handR=(-120, -40), look=(-1.0, 0.2))
act("H", S(12), "sweet", "chest", handL=(-60, -40), tilt=10)
act("G", S(13), "mad", "rest", handR=(140, -120))
act("H", S(14), "smug", "rest", handL=(-60, -40), handR=(140, -120), look=(1.0, -0.2))
act("G", S(15), "mad", "both_up")
act("H", S(16), "sweet", "rest", handL=(-60, -40), tilt=12)
act("G", S(17), "smug", "rest", handL=(-180, -20), look=(-1.0, 0.0))
act("H", S(17) + 1.6, "sus", "rest", handL=(-60, -40), handR=(-40, 40))
act("H", S(18), "flat", "rest", handL=(-60, -40), handR=(-40, -60), brows=(-6, -6))
act("G", S(19), "sus", "shrug", look=(-1.0, 0.0))
act("H", S(20), "smug", "rest", handL=(-60, -40), handR=(-40, 40))
act("G", LOOK1[0], "sus", "rest", look=(-1.0, 0.7), brows=(-10, -10))
act("G", LOOK2[0], "sus", "rest", look=(-1.0, -0.1), brows=(-14, -14))
act("G", S(21), "mad", "present", look=(-1.0, 0.0))
act("H", S(22), "happy", "rest", handL=(-60, -40), handR=(-40, -60), tilt=10)
act("G", S(23), "dead", "rest", look=(0.0, 0.1))
act("G", E(23) + 0.3, "dead", "rest", look=(0.0, 0.1), sweat=True)

def OUTFIT(t):
    if after(t): return dict(dress="2c2c36", skirt="2c2c36", nodots=True)
    return {}

# ---------------------------------------------------------------- props
def burger(cv, x, y, s=1.0, left=1.0, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.saveLayer()
    cv.drawOval(skia.Rect(-60, -10, 60, 30), P(C("e8a650"))); cv.drawOval(skia.Rect(-60, -10, 60, 30), P(INK, stroke=4))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-64, -22, 64, 0), 10, 10), P(C("7a3e1c"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-64, -22, 64, 0), 10, 10), P(INK, stroke=4))
    lp = skia.Path(); lp.moveTo(-66, -26)
    for xx in range(-66, 67, 12): lp.lineTo(xx, -26 + (6 if (xx // 12) % 2 else -2))
    cv.drawPath(lp, P(C("5cc26a"), stroke=10)); cv.drawRect(skia.Rect(-60, -34, 60, -26), P(C("ffcf3f")))
    bun = skia.Path(); bun.moveTo(-62, -30); bun.cubicTo(-60, -90, 60, -90, 62, -30); bun.close()
    cv.drawPath(bun, P(C("f0b25a"))); cv.drawPath(bun, P(INK, stroke=4))
    for (a, b) in ((-30, -56), (0, -66), (24, -54), (-8, -46)): cv.drawOval(skia.Rect(a - 5, b - 3, a + 5, b + 3), P(C("fff3d6")))
    if left < 0.999:
        clr = skia.Paint(BlendMode=skia.BlendMode.kClear)
        r_ = 30 + 90 * (1 - left)
        for (bx, by) in ((70 - 10 * (1 - left), -60), (80, -10), (66, 30)): cv.drawCircle(bx, by, r_, clr)
    cv.restore(); cv.restore()

def bottle(cv, x, y, s=1.0, rot=0, level=1.0, cap=True):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    body = skia.Path(); body.moveTo(-26, 60); body.lineTo(-26, -20); body.quadTo(-26, -44, -12, -54); body.lineTo(-12, -78); body.lineTo(12, -78); body.lineTo(12, -54); body.quadTo(26, -44, 26, -20); body.lineTo(26, 60); body.close()
    cv.drawPath(body, P(C("eaf6ff")))
    cv.save(); cv.clipPath(body); top = 60 - 130 * level; cv.drawRect(skia.Rect(-30, top, 30, 62), P(C("ff9a3c"))); cv.restore()
    cv.drawRect(skia.Rect(-26, -10, 26, 24), P(C("ffffff"))); heart(cv, 0, 8, 9, "ff6b9d")
    cv.drawPath(body, P(INK, stroke=4))
    if cap: cv.drawRect(skia.Rect(-14, -92, 14, -78), P(C("e8262a"))); cv.drawRect(skia.Rect(-14, -92, 14, -78), P(INK, stroke=3))
    cv.restore()

def hoodie(cv, t, x, st):
    ha, hb = hands_world(x, st, True)
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0)
    dark = C("1d1d24")
    sh = [(x - 84, hip - 224), (x + 84, hip - 224)]
    for s_, h_ in zip(sh, (ha, hb)):
        cv.drawLine(s_[0], s_[1], h_[0], h_[1], P(INK, stroke=44)); cv.drawLine(s_[0], s_[1], h_[0], h_[1], P(dark, stroke=34))
        cv.drawCircle(h_[0], h_[1], 22, P(dark)); cv.drawCircle(h_[0], h_[1], 22, P(INK, stroke=4))
    hood = skia.Path(); hood.moveTo(x - 80, hip - 236); hood.quadTo(x, hip - 300, x + 80, hip - 236); hood.quadTo(x, hip - 260, x - 80, hip - 236); hood.close()
    cv.drawPath(hood, P(C("2c2c36"))); cv.drawPath(hood, P(INK, stroke=5))
    for dx in (-18, 18): cv.drawLine(x + dx, hip - 240, x + dx * 1.2, hip - 170, P(C("ffffff"), stroke=5))
    text(cv, "DANIEL'S", x, hip - 120, 30, C("ffffff"), tf=TF_BLACK)

def WORLD_BACK(cv, t, us, gs):
    if not after(t):   # her own (identical) drink on the side table
        bottle(cv, 70, 1080, 0.9)
    else:
        burger_wrapper = True
        cv.drawOval(skia.Rect(650, 1325, 720, 1345), P(C("e8e0d0"))); cv.drawOval(skia.Rect(650, 1325, 720, 1345), P(INK, stroke=3))
        bottle(cv, 70, 1080, 0.9, level=0.05)

def WORLD_FRONT(cv, t, us, gs):
    hx = pos("H", t)[0]
    if after(t): hoodie(cv, t, hx, gs)

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ga, gb = hands_world(gx, us, False); ha, hb = hands_world(hx, gs, True)
    # burger
    if t < TAKE1 or BACK1 <= t < LATER_T:
        burger(cv, ga[0] - 4, ga[1] - 34, 0.95, burger_left(t)); hand_dot(cv, ga)
    elif t < BACK1:
        burger(cv, hb[0] + 6, hb[1] - 34, 0.95, burger_left(t), rot=6); hand_dot(cv, hb)
    elif after(t):
        burger(cv, ha[0], ha[1] - 30, 0.85, 0.22); cv.drawCircle(ha[0], ha[1], 22, P(C("1d1d24"))); cv.drawCircle(ha[0], ha[1], 22, P(INK, stroke=4))
    # juice
    if JUICE <= t < GRAB2 or BACK2 <= t < LATER_T:
        bottle(cv, gb[0] + 4, gb[1] - 40, 1.0, level=juice_left(t), cap=False); hand_dot(cv, gb)
    elif GRAB2 <= t < BACK2:
        tilt = -150 if GULP[0] <= t < GULP[1] else -10
        bottle(cv, hb[0] + 10, hb[1] - 20, 1.0, rot=tilt * ss(GRAB2, GULP[0], t) if t < GULP[1] else -10, level=juice_left(t), cap=False); hand_dot(cv, hb)
    # her phone (password scene)
    if S(17) + 1.6 <= t < S(21) and after(t):
        phone(cv, hb[0], hb[1] - 20, rot=0, s=0.9, back=True)
        cv.drawCircle(hb[0], hb[1], 22, P(C("1d1d24"))); cv.drawCircle(hb[0], hb[1], 22, P(INK, stroke=4))
    if BITE <= t < BITE + 0.5:
        for j in range(8):
            q = (t - BITE) / 0.5; a_ = j * 0.785
            cv.drawCircle(hb[0] + 40 + 120 * q * math.cos(a_), hb[1] - 60 + 120 * q * math.sin(a_), 9 * (1 - q) + 3, P(C("e8a650")))
    if S(9) <= t < GRAB2: floating_hearts(cv, t, hx, 860)
    if S(12) <= t < E(12) + 0.3 or S(16) <= t < E(16) + 0.3 or S(22) <= t < E(22) + 0.3: sparkles(cv, t, hx, 880, 140, 4, "ff6b9d")

# ---------------------------------------------------------------- inserts
def later_card(cv, t):
    if not (LATER[0] <= t < LATER[1]): return
    q = (t - LATER[0]) / (LATER[1] - LATER[0])
    x0 = lerp(-W, 0, ss(0, 0.3, q)) + lerp(0, W, ss(0.7, 1.0, q))
    cv.save(); cv.translate(x0, 0)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=lin(0, 0, 0, H, [C("ffcf3f"), C("ff8a3c")])))
    for j in range(30): cv.drawCircle((j * 197) % W, (j * 331) % H, 6 + (j % 4) * 3, P(C("ffffff", 0.35)))
    text(cv, "5 MINUTES LATER…", W / 2, 940, 100, C("141414"), tf=TF_BLACK)
    text(cv, "(nothing is safe)", W / 2, 1030, 52, C("ffffff"), tf=TF_BLACK)
    cv.restore()

def same_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1080, -3, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-300, -210, 300, 210), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    bottle(cv, -150, 0, 1.6); bottle(cv, 150, 0, 1.6)
    text(cv, "=", 0, 30, 120, C("141414"), tf=TF_BLACK)
    text(cv, "HIS", -150, 170, 34, C("141414"), tf=TF_BLACK); text(cv, "HERS", 150, 170, 34, C("141414"), tf=TF_BLACK)
    text(cv, "SPOT THE DIFFERENCE", 0, -160, 36, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def math_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1080, 3, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-330, -200, 330, 200), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("1f3a5a"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "SOPHIA MATH", 0, -130, 40, C("ffd23f"), tf=TF_BLACK)
    def hd(x, y, col):
        hp = poly([(-40, -30), (-15, -38), (15, -38), (40, -30), (55, 5), (35, 10), (30, 40), (-30, 40), (-35, 10), (-55, 5)])
        cv.save(); cv.translate(x, y); cv.drawPath(hp, P(C(col))); cv.drawPath(hp, P(INK, stroke=3)); cv.restore()
    for j in range(3): hd(-250 + j * 50, -30, "ff8fb1")
    text(cv, "+", -60, -10, 70, C("ffffff"), tf=TF_BLACK)
    for j in range(3): hd(30 + j * 50, -30, "2c2c36")
    text(cv, "= 6", 250, -10, 70, C("ffffff"), tf=TF_BLACK)
    if t > t0 + 1.4: text(cv, "\"OURS\"", 0, 130, 64, C("ff8fb1"), tf=TF_BLACK)
    card_out(cv)

def lock_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    def draw(cv, t):
        cv.drawRect(skia.Rect(-400, -620, 400, 620), P(0, shader=lin(0, -600, 0, 600, [C("3a1a5a"), C("1a2a5a")])))
        text(cv, "12:04", 0, -330, 150, C("ffffff"), tf=TF_BLACK)
        text(cv, "Enter passcode", 0, -170, 48, C("ffffff"), tf=TF_B)
        for j in range(6): cv.drawCircle(-150 + j * 60, -90, 16, P(C("ffffff"), stroke=4))
        for j in range(9):
            cx, cy = -200 + (j % 3) * 200, 60 + (j // 3) * 170
            cv.drawCircle(cx, cy, 70, P(C("ffffff", 0.18))); text(cv, str(j + 1), cx, cy + 22, 64, C("ffffff"), tf=TF_B)
        if t > S(18):
            cv.drawRect(skia.Rect(-400, -620, 400, 620), P(C("000000", 0.35)))
            cv.save(); cv.translate(0, 60); cv.rotate(-12)
            k = 1 + 1.2 * max(0, 1 - (t - S(18)) * 5); cv.scale(k, k)
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-330, -80, 330, 80), 16, 16), P(C("ffffff")))
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-330, -80, 330, 80), 16, 16), P(C("e8262a"), stroke=12))
            text(cv, "CLASSIFIED", 0, 32, 96, C("e8262a"), tf=TF_BLACK); cv.restore()
    phone_screen(cv, t, t0, t1, 540, 880, 0.72, 4, draw)

def contract(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1060, -3, 0.85)
    r = skia.Rect(-320, -300, 320, 300)
    cv.drawRect(r, P(C("000000", 0.3), blur=12)); cv.drawRect(r, P(C("fff6e0"))); cv.drawRect(r, P(INK, stroke=6))
    text(cv, "RELATIONSHIP CONTRACT", 0, -220, 46, C("141414"), tf=TF_BLACK)
    cv.drawLine(-260, -190, 260, -190, P(INK, stroke=4))
    rows = (("His burger:", "OURS"), ("His drink:", "OURS"), ("His hoodie:", "OURS"), ("Her password:", "CLASSIFIED"))
    for j, (a_, b_) in enumerate(rows):
        if t > t0 + 0.3 + j * 0.35:
            text(cv, a_, -50, -120 + j * 80, 40, C("333333"), tf=TF_B, align="r") if False else text(cv, a_, -60, -120 + j * 80, 40, C("333333"), tf=TF_B)
            text(cv, b_, 170, -120 + j * 80, 40, C("e8262a" if j == 3 else "23a455"), tf=TF_BLACK)
    if t > t0 + 1.9:
        text(cv, "signed: Sophia  ♥", 0, 250, 40, C("b0204a"), tf=TF_B)
    card_out(cv)

HUD = dict(labels=("DANIEL'S STUFF", "SOPHIA'S STUFF"), t0=S(0) - 0.2,
           keys=([(0, 1.0), (BITE, 0.72), (GULP[0] + 0.6, 0.45), (S(11), 0.18), (S(18), 0.02)],
                 [(0, 0.5), (BITE, 0.66), (GULP[0] + 0.6, 0.82), (S(11), 0.96), (S(18), 1.0)]),
           hide=[(S(17) + 1.4, E(18) + 0.6), (LATER[0], LATER[1])])

def OVERLAY(cv, t):
    bigtext(cv, t, BITE, BITE + 0.8, "CHOMP!", 760, 1120, 120, "e8262a", -8)
    stamp(cv, t, S(2) + 1.2, E(2) + 0.4, "CHAPTER 1: GONE", 760, 1180, col="8a3aff", size=50, rot=8)
    tag(cv, t, S(3) + 0.2, E(3) + 0.3, "*INNOCENT SMILE*", 486, col="ff6b9d", fg="ffffff")
    same_card(cv, t, S(8) + 0.15, E(8) + 0.5)
    bigtext(cv, t, GULP[0] + 0.1, GULP[1], "GLUG GLUG GLUG", 540, 1180, 90, "ff8a3c", -6)
    stamp(cv, t, S(10) + 0.5, E(10) + 0.4, "HALF GONE", 300, 1180, col="e8262a", size=58, rot=-8)
    tag(cv, t, S(11) + 0.2, E(12) + 0.4, "THE HOODIE: \"OURS\"", 486, col="141414", fg="ffd23f")
    math_card(cv, t, S(14) + 0.2, E(14) + 0.5)
    stamp(cv, t, S(16) + 0.5, E(16) + 0.4, "RELATIONSHIP LAW", 420, 1180, col="3a7bd5", size=52, rot=-8)
    lock_card(cv, t, S(17) + 1.5, E(18) + 0.6)
    tag(cv, t, LOOK1[0], LOOK1[1], "*LOOKS AT MY BURGER*", 486, col="141414", fg="ffffff")
    tag(cv, t, LOOK2[0], S(21) + 0.2, "*LOOKS AT MY HOODIE*", 486, col="141414", fg="ffffff")
    stamp(cv, t, S(21) + 2.2, S(21) + 3.6, "PUBLIC PROPERTY", 420, 1180, col="23a455", size=52, rot=-8)
    stamp(cv, t, S(21) + 4.4, E(21) + 0.4, "CLASSIFIED", 760, 1180, col="e8262a", size=60, rot=8)
    contract(cv, t, E(23) + 0.2, BLACK)
def OVERLAY_TOP(cv, t): later_card(cv, t)

DIM = [(LOOK1[0], S(21))]
PUNCH = [(BITE, 0.12), (GULP[0], 0.06), (S(18), 0.12), (S(21) + 4.4, 0.06)]
SHAKE = [(BITE, 10), (S(8), 8), (S(15), 8), (S(18), 6)]
CAM = [(0, S(0) + 0.8, lambda t: (lerp(1.05, 1.25, ss(0, S(0) + 0.8, t)), 480, 1000)),
       (TAKE1, BACK1 + 0.3, lambda t: (1.55, 450, 980)),
       (GRAB2, BACK2 + 0.2, lambda t: (1.6, 380, 960)),
       (LOOK1[0], LOOK1[1], lambda t: (lerp(1.6, 2.0, ss(*LOOK1, t)), 300, 1020)),
       (LOOK2[0], LOOK2[1], lambda t: (lerp(1.7, 2.0, ss(*LOOK2, t)), 300, 950)),
       (S(23), TOTAL, lambda t: G_CU(t, lerp(1.7, 2.0, ss(S(23), TOTAL, t))))]

def MUSIC():
    return [("sweet", 0, S(8), 0.5), ("bouncy", S(8), LATER[0], 0.5), ("sweet", LATER[1], S(17), 0.5),
            ("tension", S(17), S(21), 0.45), ("bouncy", S(21), TOTAL, 0.5)]
def SFX():
    return [("steps", 0.2, 1.4, 0.2, 0.12), ("pop", S(0) + 0.2, 0.12), ("whoosh", TAKE1, 0.2, 0.25), ("crunch", BITE, 0.6), ("thud", BITE, 0.3, 90),
            ("pop", S(2) + 1.2, 0.15), ("chime", S(3) + 0.2, 0.06), ("pop", JUICE, 0.25), ("pop", S(8) + 0.15, 0.15),
            ("whoosh", GRAB2, 0.2, 0.25), ("gulp", GULP[0] + 0.15, 4, 0.35), ("ding", BACK2, 0.06, 900), ("thud", S(10) + 0.5, 0.3, 70),
            ("whoosh", LATER[0], 0.35, 0.5), ("chime", LATER[0] + 0.3, 0.07), ("whoosh", LATER[1] - 0.3, 0.3, 0.4),
            ("scratch", S(11) + 0.3, 0.3), ("chime", S(12), 0.06), ("pop", S(14) + 1.6, 0.15), ("pop", S(16) + 0.5, 0.15),
            ("tick", S(17) + 1.6, 0.1, 1500), ("thud", S(18), 0.5, 60), ("crickets", LOOK1[0], S(21)), ("pop", S(21) + 2.2, 0.15),
            ("thud", S(21) + 4.4, 0.4, 70), ("chime", S(22), 0.06), ("pop", E(23) + 0.2, 0.18), ("sad_trombone", E(23) + 0.6, 0.18)]

if __name__ == "__main__":
    main()
