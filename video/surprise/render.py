import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When he tries to surprise you…", "\"IT'S A SURPRISE!\""]

# ---------------------------------------------------------------- beats
NOTIF = E(7) + 0.15
HIDE = (NOTIF + 0.3, NOTIF + 0.6)       # turns phone away
SLIP = E(15) + 0.05                      # covers mouth
SHAKE_HEAD = (E(19) + 0.1, S(20))
SILENCE = (E(25) + 0.15, S(26))
RUN = E(27) + 0.15
ANGRY.update({18, 26, 28})

# Daniel stands and tries to run at the end; Sophia grabs his arm
move("G", RUN, RUN + 0.35, 760.0, 1.0)
move("H", RUN + 0.1, RUN + 0.5, 320.0, 1.0)

def phone_state(t):
    if t < NOTIF + 0.3: return "front"
    if t < S(13): return "away"
    if t < S(16): return "pocket" if t >= S(14) else "away"
    return None

# ---------------------------------------------------------------- acting
GIGGLE = lambda t: (30, 30 + 4 * math.sin(t * 20))
act("G", 0, "happy", "phone", look=(0.0, 0.8), grass="mouth")
act("H", 0, "sus", "rest", look=(1.0, 0.2))
act("H", S(0), "sus", "fold")
act("G", S(1), "smug", "phone", look=(-0.6, 0.3))
act("H", S(2), "sus", "fold", brows=(-16, 10))
act("G", S(3), "happy", "phone", look=(-0.6, 0.0))
act("H", S(4), "sus", "point", handR=(200, -40))
act("G", S(5), "smug", "phone", look=(-0.8, 0.0), tilt=-6)
act("H", S(6), "shock", "rest", mouth="smile", brows=(22, 22))
act("G", S(7), "happy", "both_up")
act("G", E(7) + 0.1, "happy", "phone", look=(0.0, 0.8))
act("G", NOTIF + 0.3, "panic", "rest", handR=(170, -40), handL=(60, 150), look=(-1.0, 0.0))
act("H", NOTIF + 0.2, "sus", "rest", lean=8, look=(1.0, 0.3))
act("H", S(8), "sus", "rest", lean=6)
act("G", S(9), "nervous", "rest", handR=(170, -40), look=(-0.8, -0.4))
act("H", S(10), "shock", "rest", eyes="wide", mouth="smile", brows=(24, 24))
act("G", S(10), "panic", "rest", handR=(170, -40))
act("G", S(11), "nervous", "rest", handR=(170, -40), look=(0.5, -0.6), mouth="smirk")
act("H", S(12), "dead", "fold")
act("G", S(13), "nervous", "shrug")
act("H", S(14), "smug", "chin", handR=(-30, -110))
act("G", S(15), "love", "pray", look=(0.0, -0.5))
act("G", SLIP, "panic", "mouth", handR=(-70, -95))
act("H", S(16), "happy", "rest", eyes="wide", brows=(24, 24), tilt=6)
act("G", S(17), "nervous", "shrug")
act("H", S(18), "mad", "both_up")
act("G", S(19), "smile", "chest", sweat=True)
act("H", SHAKE_HEAD[0], "smile", "fold", tilt=lambda: 0)
act("H", S(20), "sweet", "rest")
act("G", S(21), "panic", "both_up")
act("H", S(22), "smug", "rest", handR=(140, -100))
act("G", S(23), "happy", "both_up")
act("H", S(24), "sus", "fold")
act("G", S(25), "happy", "present")
act("G", E(25) + 0.1, "frozen", "rest", handR=(150, -60))
act("H", E(25) + 0.1, "frozen", "rest")
act("H", S(26), "shock", "both_up")
act("G", S(26), "panic", "rest", handR=(150, -60))
act("G", S(27), "sad", "rest", look=(0.0, 0.1), sweat=True)
act("G", RUN, "panic", "rest", look=(1.0, 0.0), lean=10, run=True, held=True, handL=(-240, 60))
act("H", RUN + 0.1, "mad", "rest", handR=(110, 50), handL=(80, 70), look=(1.0, 0.0), lean=-8)

def _fix_tilt():
    for who in KF:
        for (_, d) in KF[who]:
            if callable(d.get("tilt")): d.pop("tilt")
_fix_tilt()

_soph_base = soph_state
def soph_state(t):
    st = _soph_base(t)
    if SHAKE_HEAD[0] <= t < SHAKE_HEAD[1]: st["tilt"] = 10 * math.sin((t - SHAKE_HEAD[0]) * 14)
    return st

# ---------------------------------------------------------------- props
def ring_box(cv, x, y, s=1.0, open_=1.0, t=0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, -10, 34, 30), 8, 8), P(C("c0283a"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, -10, 34, 30), 8, 8), P(INK, stroke=4))
    cv.save(); cv.rotate(-70 * open_)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, -30, 34, -10), 8, 8), P(C("d63a4c"))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, -30, 34, -10), 8, 8), P(INK, stroke=4)); cv.restore()
    if open_ > 0.5:
        cv.drawCircle(0, -14, 14, P(C("ffd23f"), stroke=6)); cv.drawCircle(0, -30, 9, P(C("bff0ff"))); cv.drawCircle(0, -30, 9, P(INK, stroke=3))
        for j in range(4):
            a_ = t * 3 + j * 1.57; cv.drawLine(28 * math.cos(a_), -30 + 28 * math.sin(a_), 40 * math.cos(a_), -30 + 40 * math.sin(a_), P(C("ffffff"), stroke=4))
    cv.restore()

def thought_bubble(cv, t, x, y, t0, t1):
    if not (t0 <= t < t1): return
    k = ease_out_back(min(1, (t - t0) / 0.3), 1.8) * min(1, (t1 - t) / 0.15)
    cv.save(); cv.translate(x, y); cv.scale(max(0.01, k), max(0.01, k))
    for (cx, cy, r) in ((-120, 180, 14), (-90, 140, 22)): cv.drawCircle(cx, cy, r, P(WHITE)); cv.drawCircle(cx, cy, r, P(INK, stroke=4))
    b = skia.RRect.MakeRectXY(skia.Rect(-200, -150, 200, 110), 90, 90)
    cv.drawRRect(b, P(C("2a1a3a"))); cv.drawRRect(b, P(INK, stroke=6))
    for cx in (-110, 110):
        cv.drawRect(skia.Rect(cx - 12, -20, cx + 12, 60), P(C("fff3d6")))
        cv.drawOval(skia.Rect(cx - 10, -56 - 4 * math.sin(t * 12 + cx), cx + 10, -20), P(C("ffcf40"))); cv.drawCircle(cx, -36, 38, P(C("ffcf40", 0.25), blur=12))
    for j, (bx, by) in enumerate(((-30, -40), (0, -60), (30, -40), (-15, -18), (15, -16))):
        cv.drawCircle(bx, by, 22, P(C("e8262a"))); cv.drawCircle(bx, by, 22, P(INK, stroke=3))
    for gx_ in (-8, 8): cv.drawLine(gx_, 0, gx_ * 3, 80, P(C("2e8b3a"), stroke=6))
    cv.restore()

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ga, gb = hands_world(gx, us, False); ha, hb = hands_world(hx, gs, True)
    ps = phone_state(t)
    if ps == "front":
        buzz = 5 * math.sin(t * 80) if NOTIF <= t < NOTIF + 0.3 else 0
        phone(cv, (ga[0] + gb[0]) / 2 + buzz, (ga[1] + gb[1]) / 2 - 30, glow=True); hand_dot(cv, ga); hand_dot(cv, gb)
    elif ps == "away":
        phone(cv, gb[0] + 6, gb[1] - 30, rot=10, back=True); hand_dot(cv, gb)
    if S(0) - 0.5 <= t < E(7) and int(t * 2) % 3 == 0:
        text(cv, "hehe", gx + 150, 740 - 10 * math.sin(t * 8), 44, C("ff6b9d"), tf=TF_BLACK)
    thought_bubble(cv, t, gx + 230, 650, S(15) + 1.6, SLIP + 0.1)
    if S(25) + 0.25 <= t < RUN:
        q = ss(S(25) + 0.25, S(25) + 0.5, t)
        ring_box(cv, gb[0] + 6, gb[1] - 30, 1.2, q, t); hand_dot(cv, gb)
    if RUN + 0.25 <= t:
        cv.drawCircle(ga[0] - 6, ga[1], 18, P(WHITE)); cv.drawCircle(ga[0] - 6, ga[1], 18, P(INK, stroke=5))
        speed_lines(cv, gx - 60, 900, -1)
    if S(23) <= t < E(23) + 0.2 or S(25) <= t < E(25) + 0.1: sparkles(cv, t, gx, 860, 170, 6)

# ---------------------------------------------------------------- inserts
def notif_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 760, 0, 0.9)
    r = skia.RRect.MakeRectXY(skia.Rect(-420, -110, 420, 110), 40, 40)
    cv.drawRRect(r, P(C("000000", 0.3), blur=14)); cv.drawRRect(r, P(C("ffffff", 0.97))); cv.drawRRect(r, P(INK, stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-390, -70, -270, 50), 24, 24), P(C("8a3aff")))
    heart(cv, -330, -6, 22, "ffffff")
    text(cv, "Luna Bistro", -240, -40, 40, C("141414"), tf=TF_BLACK, align="l")
    text(cv, "Table for 2, Saturday 8 PM", -240, 14, 34, C("333333"), tf=TF_B, align="l")
    text(cv, "is CONFIRMED. Roses ready!", -240, 60, 34, C("23a455"), tf=TF_BLACK, align="l")
    card_out(cv)

def weather_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1100, 5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-210, -190, 210, 190), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(0, shader=lin(0, -190, 0, 190, [C("7cc8ff"), C("d9f2ff")]))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "WEATHER", 0, -120, 40, C("141414"), tf=TF_BLACK)
    cv.drawCircle(0, 0, 60, P(C("ffe066"))); cv.drawCircle(0, 0, 60, P(INK, stroke=4))
    text(cv, "Saturday:", 0, 110, 32, C("141414"), tf=TF_B)
    text(cv, "100% romantic", 0, 160, 36, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

def groceries_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1090, -5, 0.8)
    r = skia.RRect.MakeRectXY(skia.Rect(-210, -230, 210, 230), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("fff6e0"))); cv.drawRRect(r, P(INK, stroke=6))
    bag = poly([(-110, -40), (110, -40), (130, 160), (-130, 160)])
    for (bx, by, col) in ((-40, -90, "e8262a"), (10, -110, "e8262a"), (50, -80, "e8262a")):
        cv.drawLine(bx, by, bx, -30, P(C("2e8b3a"), stroke=6)); cv.drawCircle(bx, by, 22, P(C(col))); cv.drawCircle(bx, by, 22, P(INK, stroke=3))
    cv.drawPath(bag, P(C("c9965a"))); cv.drawPath(bag, P(INK, stroke=5))
    heart(cv, 0, 60, 40, "ff6b9d")
    text(cv, "ROMANTIC GROCERIES", 0, -170, 34, C("141414"), tf=TF_BLACK)
    text(cv, "(roses + candles)", 0, 205, 28, C("888888"), tf=TF_B)
    card_out(cv)

def checklist(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1060, -3, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-300, -250, 300, 250), 26, 26)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "SECRETS LEAKED", 0, -180, 46, C("e8262a"), tf=TF_BLACK)
    items = (("Restaurant", S(22) + 0.2), ("Roses", S(22) + 0.9), ("Candles", S(22) + 1.5), ("THE PROPOSAL", S(25) + 0.2))
    for j, (lab, ta) in enumerate(items):
        y = -100 + j * 90
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, y - 30, -180, y + 20), 8, 8), P(INK, stroke=5))
        text(cv, lab, -150, y + 14, 44, C("e8262a" if j == 3 else "141414"), tf=TF_BLACK, align="l")
        if t >= ta:
            k = clamp((t - ta) / 0.15); p = skia.Path(); p.moveTo(-226, y - 6); p.lineTo(-208, y + 14); p.lineTo(-170 + 0 * k, y - 46)
            cv.drawPath(p, P(C("23a455"), stroke=10))
    card_out(cv)

HUD = dict(labels=("DANIEL'S SECRET", "SOPHIA KNOWS"), t0=S(0) + 0.2,
           keys=([(0, 1.0), (S(9) + 1.3, 0.75), (S(13) + 1.2, 0.6), (S(15) + 2.5, 0.3), (S(22), 0.15), (S(25) + 0.3, 0.0)],
                 [(0, 0.0), (S(9) + 1.3, 0.25), (S(13) + 1.2, 0.4), (S(15) + 2.5, 0.7), (S(22), 0.85), (S(25) + 0.3, 1.0)]),
           inv=(False, True), hide=[(NOTIF, S(9) + 0.2)])

def OVERLAY(cv, t):
    tag(cv, t, 0.3, S(0) + 0.3, "*SMILING SUSPICIOUSLY*", 486, col="ff6b9d", fg="ffffff")
    stamp(cv, t, S(4) + 1.6, E(4) + 0.3, "20 MINUTES", 760, 1180, col="e8262a", size=58, rot=8)
    tag(cv, t, S(5) + 2.0, E(5) + 0.3, "SATURDAY: TOP SECRET", 486, col="141414", fg="ffd23f")
    tag(cv, t, NOTIF, NOTIF + 0.6, "*BZZT*", 486, col="ffd23f", fg="141414")
    notif_card(cv, t, NOTIF + 0.05, S(9) + 0.2)
    stamp(cv, t, S(9) + 1.4, E(9) + 0.3, "LEAK #1", 760, 1180, col="e8262a", size=62, rot=8)
    weather_card(cv, t, S(11) + 0.6, E(11) + 0.4)
    stamp(cv, t, S(12) + 0.2, E(12) + 0.4, "NICE TRY", 400, 1180, col="3a7bd5", size=62, rot=-8)
    stamp(cv, t, S(14) + 0.3, E(14) + 0.5, "NOTED", 400, 1180, col="8a3aff", size=62, rot=-8)
    if SLIP <= t < S(16) + 0.2: bigtext(cv, t, SLIP, S(16) + 0.2, "OOPS!", 780, 860, 120, "e8262a", 8)
    stamp(cv, t, S(16) + 0.6, E(16) + 0.3, "LEAK #2", 760, 1180, col="e8262a", size=62, rot=8)
    groceries_card(cv, t, S(19) + 0.3, E(19) + 0.6)
    tag(cv, t, SHAKE_HEAD[0], S(20) + 0.2, "*SHAKES HEAD*", 486, col="141414", fg="ffffff")
    checklist(cv, t, S(22) - 0.1, E(22) + 0.4)
    checklist(cv, t, S(25) + 0.1, SILENCE[0] + 0.9)
    tag(cv, t, SILENCE[0], S(26), "*SILENCE*", 486, col="141414", fg="ffffff")
    bigtext(cv, t, S(26), E(26) + 0.4, "THE WHAT?!", 540, 860, 130, "e8262a", -6)
    tag(cv, t, S(27) + 0.3, RUN, "*REGRETS EVERYTHING*", 486, col="141414", fg="ffd23f")
    tag(cv, t, RUN + 0.2, BLACK, "SURPRISE STATUS: RUINED", 486, col="e8262a", fg="ffffff", size=48)

DIM = [SILENCE, (S(27), RUN)]
PUNCH = [(S(9) + 1.3, 0.1), (S(15) + 2.4, 0.1), (SLIP, 0.12), (S(18), 0.1), (S(25), 0.15), (S(26), 0.14)]
SHAKE = [(S(18), 10), (S(26), 16)]
CAM = [(0, S(0), lambda t: (lerp(1.12, 1.4, ss(0, S(0), t)), 560, 1000)),
       (NOTIF, S(8), lambda t: (1.35, 520, 980)),
       (S(15) + 1.4, SLIP, lambda t: (lerp(1.35, 1.45, ss(S(15) + 1.4, SLIP, t)), 720, 900)),
       (SLIP, S(16), lambda t: G_CU(t, 2.1)),
       (SILENCE[0], S(26), lambda t: (lerp(1.25, 1.5, ss(*SILENCE, t)), 460, 1000)),
       (S(27), RUN, lambda t: G_CU(t, lerp(1.9, 2.3, ss(S(27), RUN, t)))),
       (RUN, TOTAL, lambda t: (1.15, 560, 980))]

def MUSIC():
    return [("bouncy", 0, NOTIF, 0.5), ("tension", NOTIF, S(15), 0.45), ("romantic", S(15), SLIP, 0.6), ("bouncy", S(16), S(25), 0.5), ("chase", RUN, TOTAL, 0.55)]
def SFX():
    return [("chime", 0.3, 0.05), ("pop", S(4) + 1.6, 0.15), ("chime", S(7), 0.06), ("notif", NOTIF, 0.12), ("whoosh", HIDE[0], 0.2, 0.3),
            ("thud", S(9) + 1.4, 0.4, 70), ("pop", S(11) + 0.6, 0.15), ("pop", S(12) + 0.2, 0.15), ("pop", S(14) + 0.3, 0.15),
            ("chime", S(15) + 1.6, 0.07), ("scratch", SLIP, 0.4), ("thud", S(16) + 0.6, 0.4, 70), ("thud", S(18), 0.35, 80),
            ("pop", S(19) + 0.3, 0.15), ("tick", S(22) + 0.2, 0.1, 1800), ("tick", S(22) + 0.9, 0.1, 1800), ("tick", S(22) + 1.5, 0.1, 1800),
            ("chime", S(25) + 0.3, 0.08), ("scratch", E(25), 0.5), ("crickets", SILENCE[0], SILENCE[1]), ("thud", S(26), 0.6, 55), ("gasp", S(26) - 0.2, 0.25),
            ("sad_trombone", S(27) + 0.3, 0.16), ("whoosh", RUN, 0.3, 0.5), ("steps", RUN + 0.3, TOTAL - 0.3, 0.09, 0.18)]

if __name__ == "__main__":
    main()
