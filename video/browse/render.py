import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When she says she's \"just browsing\"…", "JUST ONE MORE STORE!"]

# ---------------------------------------------------------------- beats
LATER = (E(5) + 0.3, S(6) - 0.2)
LATER_T = (LATER[0] + LATER[1]) / 2
HANDOFF = E(13) + 0.1                 # he ends up carrying everything
CASH = (E(19) + 0.1, S(20) - 0.2)     # she goes to the cashier
GIVE = S(21) + 1.0
SHOES = S(24)
DOWN = (E(24) + 0.2, S(25) - 0.1)
ANGRY.update({12, 16, 24})

HX, GX = 330.0, 720.0
POS["H"] = [(0, 0, -220.0, -220.0, 1.0, 1.0)]
move("H", 0.1, 0.9, HX)
POS["G"] = [(0, 0, -420.0, -420.0, 1.0, 1.0)]
move("G", 0.2, 1.1, GX)
move("H", CASH[0], CASH[0] + 0.7, 860.0)
move("H", CASH[1] - 0.7, CASH[1], HX)

def her_bags(t):
    if t < LATER_T: return 0
    if t < HANDOFF: return 2
    return 0
def his_bags(t):
    if t < HANDOFF: return 0
    if t < GIVE: return 4
    return 5

# ---------------------------------------------------------------- acting
CARRY = dict(handL=(-30, 170), handR=(30, 170))
act("H", 0, "happy", "rest")
act("G", 0, "smile", "rest")
act("H", S(0), "sweet", "pray")
act("G", S(1), "smile", "rest", look=(-1.0, 0.0))
act("H", S(2), "love", "both_up", look=(-0.6, -0.4))
act("G", S(3), "flat", "point", handR=(200, -40))
act("H", S(4), "n", "rest", handL=(-120, -120), look=(-1.0, -0.2))
act("H", S(5), "love", "both_up", look=(1.0, 0.0))
act("G", S(5), "nervous", "rest")
act("H", LATER_T, "happy", "rest", handL=(-60, 150), handR=(60, 150))
act("G", LATER_T, "sus", "rest", look=(-1.0, 0.3))
act("G", S(6), "sus", "shrug")
act("H", S(7), "sweet", "rest", handL=(-60, 150), handR=(60, 150))
act("G", S(8), "sus", "point", handR=(-200, 40))
act("H", S(9), "sweet", "rest", handL=(-60, 150), handR=(60, 150), tilt=10)
act("G", S(10), "nervous", "rest")
act("H", S(11), "smile", "rest", handL=(-60, 150), handR=(60, 150))
act("G", S(12), "mad", "both_up")
act("H", S(13), "happy", "point", handR=(220, -80), handL=(-60, 150))
act("G", HANDOFF, "dead", "rest", **CARRY)
act("G", S(14), "mad", "rest", **CARRY)
act("H", S(15), "smug", "hips")
act("G", S(16), "mad", "rest", **CARRY, lean=-4)
act("H", S(17), "sus", "fold")
act("H", S(18), "sweet", "rest", handR=(140, -120))
act("G", S(19), "dead", "rest", **CARRY, sweat=True, lean=-6)
act("H", CASH[0], "happy", "rest")
act("G", S(20), "mad", "rest", **CARRY, sweat=True, lean=-6)
act("H", S(21), "sweet", "rest", handR=(200, -40))
act("G", GIVE, "dead", "rest", **CARRY, sweat=True, lean=-10)
act("H", S(22) + 0.2, "sweet", "pray")
act("G", S(22), "flat", "rest", **CARRY, sweat=True, lean=-10)
act("H", S(23), "happy", "pray")
act("H", SHOES, "love", "point", handR=(220, -140), look=(1.0, -0.6))
act("G", SHOES, "shock", "rest", **CARRY, sweat=True, lean=-10)
act("G", DOWN[0], "dead", "rest", handL=lambda t: lerp2((-30, 170), (-30, 230), ss(*DOWN, t)), handR=lambda t: lerp2((30, 170), (30, 230), ss(*DOWN, t)), sweat=True, lean=-14)
act("G", S(25), "dead", "rest", look=(0.0, 0.1), sweat=True)

# ---------------------------------------------------------------- props
BAG_COLS = ("ff6b9d", "3a7bd5", "ffd23f", "23a455", "8a3aff", "ff8a3c")
def bag(cv, x, y, col, s=1.0, logo=True):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawArc(skia.Rect(-26, -26, 26, 22), 180, 180, False, P(INK, stroke=6))
    b = poly([(-50, 0), (50, 0), (58, 120), (-58, 120)])
    cv.drawPath(b, P(C(col))); cv.drawPath(b, P(INK, stroke=5))
    if logo: heart(cv, 0, 60, 16, "ffffff")
    cv.restore()

def handbag(cv, x, y, col="e8262a", s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawArc(skia.Rect(-40, -60, 40, 20), 180, 180, False, P(INK, stroke=9)); cv.drawArc(skia.Rect(-40, -60, 40, 20), 180, 180, False, P(C(col), stroke=5))
    b = skia.RRect.MakeRectXY(skia.Rect(-62, -20, 62, 70), 18, 18)
    cv.drawRRect(b, P(C(col))); cv.drawRRect(b, P(INK, stroke=5)); cv.drawRect(skia.Rect(-10, 4, 10, 18), P(C("ffd23f")))
    cv.restore()

def draw_room(cv, t):
    cv.drawRect(skia.Rect(0, 0, W, FLOOR), P(C("dff5ec")))
    for x in range(0, W, 120): cv.drawLine(x, 380, x, FLOOR, P(C("cdeee0"), stroke=6))
    # shelves with handbags
    for (y, cols) in ((620, ("e8262a", "ff9db0", "3a7bd5")), (900, ("ffd23f", "8a3aff", "23a455"))):
        cv.drawRect(skia.Rect(40, y + 70, 560, y + 90), P(C("b9773f"))); cv.drawRect(skia.Rect(40, y + 70, 560, y + 90), P(INK, stroke=4))
        for j, c_ in enumerate(cols): handbag(cv, 130 + j * 170, y + 4, c_, 0.9)
    # SALE banner
    sb = skia.RRect.MakeRectXY(skia.Rect(620, 470, 1020, 640), 20, 20)
    cv.drawRRect(sb, P(C("e8262a"))); cv.drawRRect(sb, P(INK, stroke=6))
    text(cv, "SALE", 820, 565, 90, C("ffffff"), tf=TF_BLACK); text(cv, "UP TO 50% OFF", 820, 618, 34, C("ffd23f"), tf=TF_BLACK)
    # SHOES neon sign
    lit = t >= SHOES
    glow = 0.5 + 0.5 * math.sin(t * 10) if lit else 0
    sr = skia.RRect.MakeRectXY(skia.Rect(660, 720, 1000, 840), 24, 24)
    if lit: cv.drawRRect(sr, P(C("ff6b9d", 0.5 * glow), blur=40))
    cv.drawRRect(sr, P(C("2a1a3a"))); cv.drawRRect(sr, P(INK, stroke=5))
    text(cv, "SHOES →", 830, 805, 64, C("ff6b9d" if lit else "6a4a6a"), tf=TF_BLACK)
    # cashier counter
    cv.drawRect(skia.Rect(850, 1180, W, FLOOR), P(C("f3d9b8"))); cv.drawRect(skia.Rect(850, 1180, W, FLOOR), P(INK, stroke=6))
    cv.drawRect(skia.Rect(930, 1080, 1060, 1180), P(C("3a3a48"))); cv.drawRect(skia.Rect(930, 1080, 1060, 1180), P(INK, stroke=5))
    cv.drawRect(skia.Rect(950, 1100, 1040, 1140), P(C("8fd3ff")))
    text(cv, "PAY HERE", 965, 1260, 32, C("141414"), tf=TF_BLACK)
    cv.drawRect(skia.Rect(0, FLOOR, W, H), P(C("f0ece4")))
    for i in range(0, W, 120):
        for j in range(FLOOR, H, 120): cv.drawRect(skia.Rect(i, j, i + 120, j + 120), P(C("e2ddd2"), stroke=3))
def draw_couch(cv): pass
def couch_front(cv): pass

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ga, gb = hands_world(gx, us, False); ha, hb = hands_world(hx, gs, True)
    nb = her_bags(t)
    if nb:
        bag(cv, ha[0], ha[1] + 20, BAG_COLS[0]); bag(cv, hb[0], hb[1] + 20, BAG_COLS[1]); hand_dot(cv, ha); hand_dot(cv, hb)
    n = his_bags(t)
    if n:
        if DOWN[0] <= t:
            q = ss(*DOWN, t)
            for j in range(n): bag(cv, gx - 180 + j * 85, lerp(ga[1] + 20, FLOOR - 120, q) if j < 3 else lerp(gb[1] + 20, FLOOR - 120, q), BAG_COLS[j % 6])
        else:
            for j in range(n):
                side = ga if j % 2 == 0 else gb; off = (j // 2) * 26 * (-1 if j % 2 == 0 else 1)
                bag(cv, side[0] + off, side[1] + 20 + (j // 2) * 10, BAG_COLS[(j + 2) % 6])
            hand_dot(cv, ga); hand_dot(cv, gb)
    if S(18) <= t < CASH[0] or S(21) <= t < GIVE:
        handbag(cv, hb[0], hb[1] - 10, "8a3aff" if t < CASH[0] else "ff8a3c"); hand_dot(cv, hb)
    if GIVE <= t < DOWN[0]:
        pass
    if S(2) <= t < E(2) + 0.4 or S(5) <= t < E(5) + 0.4 or SHOES <= t < E(24) + 0.5: sparkles(cv, t, hx, 860, 150, 6, "ff6b9d")
    if CASH[0] + 0.7 <= t < CASH[1] - 0.7:
        text(cv, "$$$", 990, 1040 - 40 * ((t * 1.5) % 1), 60, C("23a455"), tf=TF_BLACK)

# ---------------------------------------------------------------- inserts
def later_card(cv, t):
    if not (LATER[0] <= t < LATER[1]): return
    q = (t - LATER[0]) / (LATER[1] - LATER[0])
    x0 = lerp(-W, 0, ss(0, 0.3, q)) + lerp(0, W, ss(0.7, 1.0, q))
    cv.save(); cv.translate(x0, 0)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=lin(0, 0, 0, H, [C("ff9db0"), C("ff6b9d")])))
    for j in range(30): cv.drawCircle((j * 197) % W, (j * 331) % H, 6 + (j % 4) * 3, P(C("ffffff", 0.35)))
    text(cv, "20 MINUTES LATER…", W / 2, 940, 96, C("ffffff"), tf=TF_BLACK)
    text(cv, "(still \"just browsing\")", W / 2, 1030, 50, C("141414"), tf=TF_BLACK)
    cv.restore()

def price_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 760, 1080, 6, 0.8)
    tg = poly([(-200, -110), (160, -110), (230, 0), (160, 110), (-200, 110)])
    cv.drawPath(tg, P(C("000000", 0.3), blur=12)); cv.drawPath(tg, P(C("fff6e0"))); cv.drawPath(tg, P(INK, stroke=6))
    cv.drawCircle(160, 0, 16, P(C("dff5ec"))); cv.drawCircle(160, 0, 16, P(INK, stroke=4))
    text(cv, "$240", -40, -30, 60, C("888888"), tf=TF_BLACK); cv.drawLine(-120, -50, 40, -50, P(C("e8262a"), stroke=8))
    if t > S(5): text(cv, "$199!", -30, 70, 80, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def receipt_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1080, 5, 0.82)
    p = skia.Path(); p.moveTo(-190, -290)
    for x in range(-190, 191, 38): p.lineTo(x + 19, -274); p.lineTo(x + 38, -290)
    p.lineTo(190, 290)
    for x in range(190, -191, -38): p.lineTo(x - 19, 274); p.lineTo(x - 38, 290)
    p.close()
    cv.drawPath(p, P(C("000000", 0.3), blur=10)); cv.drawPath(p, P(C("ffffff"))); cv.drawPath(p, P(INK, stroke=5))
    text(cv, "RECEIPT", 0, -220, 40, C("141414"), tf=TF_BLACK)
    rows = (("Bag", "$199"), ("Bag (blue)", "$149"), ("Scarf", "$59"), ("\"Just looking\"", "$320"))
    for j, (a_, b_) in enumerate(rows):
        if t > t0 + 0.2 + j * 0.2:
            text(cv, a_, -150, -140 + j * 60, 30, C("333333"), tf=TF_B, align="l"); text(cv, b_, 150, -140 + j * 60, 30, C("333333"), tf=TF_B, align="r")
    cv.drawLine(-160, 120, 160, 120, P(INK, stroke=3))
    if t > t0 + 1.0:
        text(cv, "You saved: $12", 0, 175, 32, C("23a455"), tf=TF_BLACK); text(cv, "You spent: $727", 0, 230, 38, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def store_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1060, -3, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-300, -200, 300, 200), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("fff0f6"))); cv.drawRRect(r, P(INK, stroke=6))
    aw = poly([(-300, -200), (300, -200), (300, -110), (-300, -110)])
    cv.save(); cv.clipPath(aw)
    for j in range(-300, 300, 60): cv.drawRect(skia.Rect(j, -200, j + 30, -110), P(C("ff6b9d")))
    cv.restore()
    text(cv, "SOPHIA'S", 0, -20, 70, C("141414"), tf=TF_BLACK); text(cv, "BOUTIQUE", 0, 60, 70, C("ff6b9d"), tf=TF_BLACK)
    text(cv, "stock: Daniel's arms", 0, 140, 32, C("888888"), tf=TF_B)
    card_out(cv)

HUD = dict(labels=("DANIEL'S WALLET", "DANIEL'S ARMS"), t0=S(0) - 0.2,
           keys=([(0, 1.0), (S(5), 0.85), (S(6), 0.45), (S(12), 0.3), (CASH[0] + 0.8, 0.1), (GIVE, 0.05), (SHOES + 0.3, 0.0)],
                 [(0, 1.0), (HANDOFF + 0.3, 0.6), (S(19), 0.4), (GIVE, 0.15), (SHOES + 0.3, 0.02)]),
           hide=[(LATER[0], LATER[1])])

def OVERLAY(cv, t):
    tag(cv, t, S(1) + 0.4, E(1) + 0.3, "*JUST LOOKING*", 486, col="23a455", fg="ffffff")
    price_card(cv, t, S(4) + 0.3, E(5) + 0.3)
    tag(cv, t, LATER[1], S(6) + 0.6, "BAGS: 2", 486, col="ff6b9d", fg="ffffff")
    receipt_card(cv, t, S(11) + 0.6, E(12) + 0.4)
    tag(cv, t, HANDOFF, S(14) + 0.5, "BAGS: 4 (DANIEL'S PROBLEM)", 486, col="141414", fg="ffd23f", size=46)
    store_card(cv, t, S(16) + 0.4, E(16) + 0.5)
    stamp(cv, t, S(17) + 0.4, E(17) + 0.3, "DRAMATIC?", 400, 1180, col="8a3aff", size=58, rot=-8)
    tag(cv, t, CASH[0], CASH[1], "*GOES TO THE CASHIER*", 486, col="141414", fg="ffffff")
    tag(cv, t, GIVE, S(22) + 0.6, "BAGS: 5", 486, col="e8262a", fg="ffffff")
    bigtext(cv, t, SHOES, E(24) + 0.6, "SHOES!", 760, 760, 120, "ff6b9d", -6)
    tag(cv, t, DOWN[0], S(25), "*SLOWLY PUTS THE BAGS DOWN*", 486, col="141414", fg="ffffff", size=46)
    stamp(cv, t, E(25) - 0.2, BLACK, "RETURNS: NOT ACCEPTED", 540, 1180, col="e8262a", size=48, rot=-6)
def OVERLAY_TOP(cv, t): later_card(cv, t)

DIM = [DOWN]
PUNCH = [(S(2), 0.1), (S(12), 0.12), (SHOES, 0.15)]
SHAKE = [(S(12), 10), (S(16), 8), (SHOES, 12)]
def G_CU(t, z=1.85):
    x, r = pos("G", t); return (z * 0.82, x - 20, 900)
def H_CU(t, z=1.85):
    x, r = pos("H", t); return (z * 0.82, max(x + 20, 420), 900)
CAM = [(0, S(0) + 0.6, lambda t: (1.05, 540, 1000)),
       (LATER[1], S(6) + 0.8, lambda t: (1.15, 530, 980)),
       (HANDOFF, S(14) + 0.5, lambda t: (1.15, 530, 980)),
       (CASH[0], CASH[1], lambda t: (1.05, 560, 1000)),
       (SHOES, S(25), lambda t: (lerp(1.1, 1.3, ss(SHOES, S(25), t)), 560, 980)),
       (S(25), TOTAL, lambda t: G_CU(t, lerp(1.85, 2.2, ss(S(25), TOTAL, t))))]

def MUSIC():
    return [("bouncy", 0, LATER[0], 0.5), ("sweet", LATER[1], S(12), 0.5), ("bouncy", S(12), S(20), 0.5), ("sweet", S(20), SHOES, 0.45), ("chase", SHOES, TOTAL, 0.5)]
def SFX():
    return [("steps", 0.1, 1.1, 0.2, 0.12), ("chime", S(2), 0.07), ("pop", S(4) + 0.3, 0.15), ("ding", S(5), 0.08, 1760), ("chime", S(5) + 0.1, 0.06),
            ("whoosh", LATER[0], 0.35, 0.5), ("whoosh", LATER[1] - 0.3, 0.3, 0.4), ("pop", S(11) + 0.6, 0.15), ("thud", S(12), 0.4, 60),
            ("whoosh", HANDOFF, 0.25, 0.3), ("thud", HANDOFF + 0.2, 0.3, 90), ("pop", S(16) + 0.4, 0.15), ("pop", S(17) + 0.4, 0.15),
            ("steps", CASH[0], CASH[0] + 0.7, 0.2, 0.12), ("calc", CASH[0] + 0.8, 6, 0.07), ("ding", CASH[0] + 1.6, 0.1, 2093), ("steps", CASH[1] - 0.7, CASH[1], 0.2, 0.12),
            ("thud", GIVE, 0.35, 80), ("chime", SHOES, 0.08), ("scratch", SHOES + 0.1, 0.3), ("thud", DOWN[1] - 0.1, 0.4, 90), ("sad_trombone", S(25) + 0.2, 0.15)]

if __name__ == "__main__":
    main()
