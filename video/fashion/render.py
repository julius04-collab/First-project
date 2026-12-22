import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When he pretends to understand fashion…", "\"THIS ONE LOOKS BETTER!\""]

# ---------------------------------------------------------------- beats
SUS1 = (E(7) + 0.1, E(7) + 1.1)
CH1 = E(7) + 1.25                  # -> black
STARE = (E(13) + 0.1, S(14))
VISION = (S(17) + 0.9, E(17) + 0.25)
PAUSE18 = (E(18) + 0.1, S(19))
CH2 = E(19) + 0.6                  # -> red again
ANGRY.update({10, 16})

RED, BLACK_ = "e8262a", "26262e"
def OUTFIT(t):
    if VISION[0] <= t < VISION[1]: return dict(dress=RED, skirt=BLACK_, nodots=True)
    if t < CH1 or t >= CH2: return dict(dress=RED, skirt=RED, nodots=True)
    return dict(dress=BLACK_, skirt=BLACK_, nodots=True)

HX = 290.0
POS["H"] = [(0, 0, -170.0, -170.0, 1.0, 1.0)]
move("H", 0.2, 1.5, HX)

# ---------------------------------------------------------------- acting
EXPERT = dict(shades=True)
act("G", 0, "smile", "rest", look=(-1.0, 0.0))
act("H", 0, "happy", "rest", look=(1.0, 0.0))
act("H", S(0), "sweet", "hips", look=(1.0, 0.0), tilt=10)
act("G", S(1), "love", "chest")
act("H", S(2), "n", "rest", handR=(140, -80), look=(1.0, 0.0))
act("G", S(3), "proud", "point", handR=(-200, -60))
act("H", S(4), "sus", "hips")
act("G", S(5), "proud", "chest", tilt=-10)
act("H", S(6), "sus", "hips", brows=(-6, 12))
act("G", S(7), "smug", "rest", handR=(150, -60), look=(-1.0, 0.0))
act("H", SUS1[0], "sus", "fold", lean=-4)
act("G", SUS1[0], "nervous", "rest", look=(-1.0, 0.2))
act("H", CH1 + 0.15, "happy", "both_up", tilt=8)
act("H", S(8), "sweet", "hips", tilt=8)
act("G", S(9), "smug", "chin", **EXPERT)
act("H", S(10), "mad", "point", handR=(200, -80))
act("G", S(11), "proud", "up", handR=(60, -220), **EXPERT)
act("H", S(12), "sus", "hips")
act("G", S(13), "smug", "chin", **EXPERT)
act("H", STARE[0], "dead", "fold")
act("G", STARE[0], "smug", "chin", **EXPERT)
act("H", S(14), "n", "hips", brows=(14, 14))
act("G", S(15), "proud", "point", handR=(-200, -80), **EXPERT)
act("H", S(16), "shock", "both_up")
act("G", S(17), "proud", "present", **EXPERT)
act("H", S(18), "dead", "fold", brows=(-14, -14))
act("G", S(18) + 0.4, "smug", "rest", **EXPERT)
act("H", PAUSE18[0], "dead", "fold")
act("G", PAUSE18[0], "nervous", "rest", **EXPERT)
act("G", S(19), "proud", "chest", **EXPERT)
act("H", S(19), "sus", "fold")
act("H", CH2 + 0.15, "smile", "hips")
act("H", S(20), "flat", "hips")
act("G", S(21), "proud", "point", handR=(-200, -60), **EXPERT)
act("H", S(22), "smug", "rest", handR=(40, -40), look=(0.6, 0.4))
act("G", S(23), "shock", "chest", **EXPERT)
act("H", S(24), "sweet", "rest", handR=(40, -40), look=(1.0, 0.0))
act("G", S(25), "love", "pray", **EXPERT)
act("H", S(26), "smug", "rest", handR=(40, -40), look=(1.0, 0.0))
act("G", S(26) + 0.5, "shock", "rest", **EXPERT)
act("G", S(27), "sad", "rest", look=(0.0, 0.1))
act("G", E(27) + 0.2, "sad", "rest", look=(0.0, 0.1), tear=True)

# ---------------------------------------------------------------- props
def dress_icon(cv, x, y, col, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawLine(-40, -120, 0, -140, P(INK, stroke=5)); cv.drawLine(40, -120, 0, -140, P(INK, stroke=5)); cv.drawCircle(0, -150, 10, P(INK, stroke=5))
    d = poly([(-36, -118), (36, -118), (44, -40), (90, 110), (-90, 110), (-44, -40)])
    cv.drawPath(d, P(C(col))); cv.drawPath(d, P(INK, stroke=5)); cv.drawLine(-44, -40, 44, -40, P(INK, stroke=4))
    cv.restore()

def necklace(cv, x, st):
    hip = MV.SEAT - 18 - 200 * st.get("rise", 0)
    cv.drawArc(skia.Rect(x - 50, hip - 260, x + 50, hip - 200), 20, 140, False, P(C("ffd23f"), stroke=5))
    cv.drawCircle(x, hip - 200, 8, P(C("ffd23f"))); cv.drawCircle(x, hip - 200, 8, P(INK, stroke=3))

def warning_sign(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    tri = poly([(0, -110), (120, 100), (-120, 100)])
    cv.drawPath(tri, P(C("ffd23f"))); cv.drawPath(tri, P(INK, stroke=12))
    text(cv, "!", 0, 80, 150, C("141414"), tf=TF_BLACK)
    cv.restore()

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ha, hb = hands_world(hx, gs, True); ga, gb = hands_world(gx, us, False)
    necklace(cv, hx, gs)
    if S(22) + 0.3 <= t < E(26) + 0.5:
        phone(cv, hb[0], hb[1] - 30, rot=4, s=0.9, glow=True); hand_dot(cv, hb)
    if S(1) <= t < E(1) + 0.2 or S(25) <= t < E(25) + 0.2: floating_hearts(cv, t, gx, 860)
    if any(S(i) <= t < E(i) + 0.2 for i in (11, 15, 17, 19, 21)): sparkles(cv, t, gx, 860, 160, 5)
    if S(0) <= t < E(0) + 0.3 or CH2 + 0.2 <= t < S(20): sparkles(cv, t, hx, 1000, 220, 6, "ffffff")
    poof(cv, t, hx, 1000, CH1 - 0.1); poof(cv, t, hx, 1000, CH2 - 0.1)
    poof(cv, t, hx, 1000, VISION[0] - 0.1); poof(cv, t, hx, 1000, VISION[1] - 0.1)
    if SUS1[0] <= t < CH1 - 0.1:
        cv.drawRect(skia.Rect(hx - 200, 600, hx + 200, 1650), P(C("000000", 0)))

# ---------------------------------------------------------------- inserts
def choose_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 760, 1100, 5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-230, -220, 230, 220), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    dress_icon(cv, -100, 40, RED, 0.9); dress_icon(cv, 100, 40, BLACK_, 0.9)
    text(cv, "VS", 0, 30, 50, C("141414"), tf=TF_BLACK)
    text(cv, "WHICH ONE?", 0, -170, 40, C("141414"), tf=TF_BLACK)
    card_out(cv)

def love_card(cv, t, t0, t1, dark=False):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 760, 1100, -5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-220, -170, 220, 170), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("1a1a24" if dark else "ffe0ea"))); cv.drawRRect(r, P(INK, stroke=6))
    if dark:
        lb = poly([(10, -120), (-50, 10), (0, 10), (-30, 120), (60, -20), (10, -20), (40, -120)])
        cv.drawPath(lb, P(C("ffd23f"))); cv.drawPath(lb, P(INK, stroke=4))
        text(cv, "DARKNESS", 0, 150, 40, C("ffffff"), tf=TF_BLACK)
    else:
        heart(cv, 0, -10, 80, "e8262a"); text(cv, "LOVE", 0, 140, 44, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def channel_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1080, -3, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-320, -200, 320, 200), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-320, -200, 320, -60), 30, 30), P(C("8a3aff")))
    text(cv, "DANIEL'S FASHION TV", 0, -112, 46, C("ffffff"), tf=TF_BLACK)
    cv.drawCircle(-220, 40, 64, P(C("f3d9b8"))); cv.drawCircle(-220, 40, 64, P(INK, stroke=5))
    for k in (-1, 1): cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-220 + k * 22 - 18, 20, -220 + k * 22 + 18, 44), 8, 8), P(INK))
    text(cv, "Subscribers: 0", 70, 20, 44, C("141414"), tf=TF_BLACK)
    text(cv, "Videos: 1 (deleted)", 70, 80, 34, C("888888"), tf=TF_B)
    text(cv, "Mom liked this", 70, 130, 30, C("e8262a"), tf=TF_B)
    card_out(cv)

def license_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1060, -4, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-320, -200, 320, 200), 26, 26)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("eef4ff"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "FASHION ADVISOR LICENSE", 0, -130, 40, C("1f3a5a"), tf=TF_BLACK)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-280, -90, -120, 110), 14, 14), P(C("dfe6f2")))
    cv.drawCircle(-200, -20, 44, P(C("ffffff"))); cv.drawCircle(-200, -20, 44, P(INK, stroke=4))
    for k in (-1, 1): cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-200 + k * 18 - 14, -34, -200 + k * 18 + 14, -16), 6, 6), P(INK))
    text(cv, "Name: Daniel", 80, -50, 36, C("141414"), tf=TF_B)
    text(cv, "Skill: \"Both\"", 80, 0, 36, C("141414"), tf=TF_B)
    text(cv, "Status:", 80, 50, 36, C("141414"), tf=TF_B)
    if t > t0 + 0.6:
        cv.save(); cv.translate(60, 120); cv.rotate(-12); k = 1 + 1.2 * max(0, 1 - (t - t0 - 0.6) * 5); cv.scale(k, k)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, -70, 230, 40), 14, 14), P(C("ffffff", 0.9))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, -70, 230, 40), 14, 14), P(C("e8262a"), stroke=10))
        text(cv, "REVOKED", 0, 20, 80, C("e8262a"), tf=TF_BLACK); cv.restore()
    card_out(cv)

def vision_fx(cv, t):
    if not (VISION[0] <= t < VISION[1]): return
    al = min(1, (t - VISION[0]) / 0.2, (VISION[1] - t) / 0.2)
    cv.drawRect(skia.Rect(0, 0, W, H), P(0, shader=rad(540, 960, 1100, [C("ffffff", 0), C("c9a0ff", 0.55 * al)], [0.5, 1])))
    for j in range(14):
        a_ = j * 0.45 + t; cv.drawCircle(540 + 470 * math.cos(a_), 960 + 820 * math.sin(a_), 40 + 10 * math.sin(t * 4 + j), P(C("ffffff", 0.6 * al)))

HUD = dict(labels=("DANIEL: FASHION IQ", "SOPHIA'S TRUST"), t0=S(0) + 0.2,
           keys=([(0, 0.5), (S(5), 0.72), (S(7), 0.35), (S(11), 0.85), (S(13), 0.3), (S(17), 0.95), (S(18), 0.05), (S(21), 0.6), (S(26) + 0.4, 0.0)],
                 [(0, 0.8), (S(5), 0.7), (SUS1[0], 0.45), (S(10), 0.3), (STARE[0], 0.2), (S(18), 0.04), (S(24), 0.55), (S(26) + 0.4, 0.0)]),
           hide=[(VISION[0], VISION[1])])

def OVERLAY(cv, t):
    choose_card(cv, t, S(2) + 1.0, E(2) + 0.3)
    love_card(cv, t, S(5) + 0.8, E(5) + 0.3)
    love_card(cv, t, S(7) + 0.3, E(7) + 0.4, dark=True)
    tag(cv, t, SUS1[0], CH1, "*SUSPICIOUS LOOK*", 486, col="141414", fg="ffffff")
    bigtext(cv, t, CH1 - 0.05, CH1 + 0.7, "OUTFIT CHANGE!", 540, 760, 90, "8a3aff", -6)
    tag(cv, t, S(9) + 0.4, E(9) + 0.3, "*FASHION EXPERT MODE*", 486, col="8a3aff", fg="ffffff")
    stamp(cv, t, S(11) + 1.2, E(11) + 0.3, "RECONSIDERED", 760, 1180, col="3a7bd5", size=52, rot=8)
    stamp(cv, t, S(13) + 0.9, E(13) + 0.4, "EXPIRY: NEVER", 760, 1180, col="23a455", size=56, rot=-8)
    tag(cv, t, STARE[0], S(14) + 0.2, "*STARES*", 486, col="141414", fg="ffffff")
    tag(cv, t, VISION[0], VISION[1], "*DANIEL'S VISION*", 486, col="8a3aff", fg="ffffff")
    if S(18) + 1.3 <= t < E(18) + 1.4:
        k = ease_out_back(min(1, (t - S(18) - 1.3) / 0.25), 2.2); cv.save(); cv.translate(190, 1000); cv.scale(k, k); warning_sign(cv, 0, 0, 1.2); cv.restore()
    tag(cv, t, PAUSE18[0], S(19), "*AWKWARD PAUSE*", 486, col="141414", fg="ffffff")
    channel_card(cv, t, S(19) + 1.6, E(19) + 0.6)
    bigtext(cv, t, CH2 - 0.05, CH2 + 0.7, "BACK TO RED!", 540, 760, 90, "e8262a", -6)
    stamp(cv, t, S(21) + 1.6, E(21) + 0.3, "SOURCE: THE EXPERT", 760, 1180, col="f39c12", size=48, rot=8)
    tag(cv, t, S(22) + 1.0, E(22) + 0.3, "*TEXTING JESSICA*", 486, col="ff6b9d", fg="ffffff")
    license_card(cv, t, E(26) - 0.2, S(27) + 1.2)
    tag(cv, t, E(27) + 0.2, BLACK, "FASHION CAREER: 0 DAYS", 486, col="141414", fg="ffd23f", size=48)
def OVERLAY_TOP(cv, t): pass
def _vfx_wrap():
    global OVERLAY
    base = OVERLAY
    def ov(cv, t): vision_fx(cv, t); base(cv, t)
    OVERLAY = ov
_vfx_wrap()

DIM = [SUS1, STARE, PAUSE18]
PUNCH = [(S(16), 0.12), (S(18) + 1.3, 0.08), (S(26) + 0.5, 0.1)]
SHAKE = [(S(10), 8), (S(16), 12)]
CAM = [(0, S(0) + 0.6, lambda t: (lerp(1.05, 1.2, ss(0, S(0) + 0.6, t)), 470, 1000)),
       (S(0) + 0.6, S(1), lambda t: (1.35, HX + 40, 880)),
       (SUS1[0], CH1 + 0.8, lambda t: (lerp(1.5, 1.8, ss(SUS1[0], CH1, t)), HX, 860)),
       (VISION[0], VISION[1], lambda t: (1.3, HX + 60, 900)),
       (S(18), PAUSE18[1], lambda t: (1.2, 470, 960)),
       (CH2 - 0.3, S(20), lambda t: (1.4, HX + 40, 880)),
       (S(27), TOTAL, lambda t: G_CU(t, lerp(1.8, 2.2, ss(S(27), TOTAL, t))))]
def H_CU(t, z=1.85):
    x, r = pos("H", t); return (z * 0.85, x + 10, 870)

def MUSIC():
    return [("romantic", 0, S(4), 0.5), ("sweet", S(4), S(14), 0.5), ("bouncy", S(14), S(22), 0.5), ("tension", S(22), S(27), 0.45)]
def SFX():
    return [("steps", 0.2, 1.5, 0.2, 0.12), ("chime", S(0) + 0.1, 0.07), ("pop", S(2) + 1.0, 0.15), ("chime", S(5) + 0.8, 0.06), ("thud", S(7) + 0.3, 0.35, 55),
            ("crickets", SUS1[0], CH1), ("poof", CH1 - 0.1), ("pop", S(11) + 1.2, 0.15), ("pop", S(13) + 0.9, 0.15), ("crickets", STARE[0], STARE[1]),
            ("thud", S(16), 0.35, 80), ("poof", VISION[0] - 0.1), ("chime", VISION[0] + 0.2, 0.06), ("poof", VISION[1] - 0.1), ("scratch", S(18) + 1.2, 0.3),
            ("crickets", PAUSE18[0], PAUSE18[1]), ("pop", S(19) + 1.6, 0.18), ("poof", CH2 - 0.1), ("pop", S(21) + 1.6, 0.15), ("notif", S(22) + 1.0, 0.08),
            ("thud", E(26) + 0.4, 0.45, 60), ("sad_trombone", S(27) + 0.2, 0.2)]

if __name__ == "__main__":
    main()
