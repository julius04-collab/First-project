import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When she takes forever to reply…", "\"SHE'S ONLINE!\""]
NAMES["H"] = "SOPHIA"

# ---------------------------------------------------------------- beats
WAIT0 = (E(0) + 0.1, S(1))
WAIT1 = (E(1) + 0.1, S(2))
PACE = (S(4) - 0.2, E(4) + 0.2)
TYPING = (E(5) + 0.3, S(6))
STARE = (E(8) + 0.1, E(8) + 0.8)
ENTER = (E(8) + 0.5, S(9) + 0.6)
POCKET = E(18) + 0.2
TEXTING = lambda t: t < ENTER[0]
ANGRY.update({2, 13, 14, 20})

POS["H"] = [(0, 0, -300.0, -300.0, 1.0, 1.0)]
move("H", ENTER[0], ENTER[1], 300.0)
POS["G"] = [(0, 0, 600.0, 600.0, 0.0, 0.0)]
move("G", PACE[0], PACE[0] + 0.4, rise=1.0)
move("G", PACE[0] + 0.4, PACE[0] + 1.6, 820.0)
move("G", PACE[0] + 1.6, PACE[0] + 3.2, 420.0)
move("G", PACE[0] + 3.2, PACE[1] - 0.4, 600.0)
move("G", PACE[1] - 0.4, PACE[1], rise=0.0)

def g_phone(t): return t < S(9) + 0.2 or S(16) <= t < E(18)

# ---------------------------------------------------------------- acting
act("G", 0, "happy", "phone", look=(0.0, 0.8))
act("G", S(0), "sweet", "phone", look=(0.0, 0.8))
act("G", WAIT0[0], "n", "phone", look=(0.0, 0.8))
act("G", S(1), "sus", "phone", look=(0.0, 0.8))
act("G", WAIT1[0], "flat", "phone", look=(0.0, 0.8))
act("G", S(2), "shock", "phone", look=(0.0, 0.8))
act("G", S(3), "mad", "phone", look=(0.0, 0.8))
act("G", S(4), "nervous", "phone", look=(0.0, 0.8))
act("G", S(5), "sad", "phone", look=(0.0, 0.8))
act("G", TYPING[0], "shock", "phone", look=(0.0, 0.8), mouth="smile")
act("G", S(7), "sus", "phone", look=(0.0, 0.8))
act("G", S(8), "dead", "phone", look=(0.0, 0.8))
act("G", ENTER[0], "dead", "phone", look=(-1.0, 0.0))
act("G", S(9), "mad", "point", handR=(-200, -60), look=(-1.0, 0.0))
act("G", S(11), "mad", "shrug", look=(-1.0, 0.0))
act("G", S(13), "sad", "chest", look=(-1.0, 0.0))
act("G", S(14), "nervous", "rest", look=(-1.0, 0.0))
act("G", S(16), "nervous", "phone", look=(0.0, 0.6))
act("G", S(18), "smile", "phone", look=(-1.0, 0.0))
act("G", POCKET + 0.3, "shock", "rest", look=(-1.0, 0.0))
act("G", S(20), "mad", "both_up")
act("G", S(21), "dead", "rest", look=(-1.0, 0.0))
act("G", S(22), "dead", "rest", look=(0.0, 0.1))

act("H", 0, "n", "rest")
act("H", ENTER[0], "smile", "rest")
act("H", ENTER[1], "sweet", "hips")
act("H", S(10), "sweet", "rest", tilt=10)
act("H", S(12), "sus", "hips")
act("H", S(14), "mad", "up")
act("H", S(15), "n", "hips")
act("H", S(17), "sus", "hips")
act("H", POCKET, "smug", "rest", handR=(150, -150))
act("H", S(20), "smug", "rest", handR=(150, -150))
act("H", S(21), "smug", "fold")

# ---------------------------------------------------------------- props
def charger(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    p = skia.Path(); p.moveTo(0, 20); p.cubicTo(-60, 80, 60, 120, -20, 180)
    cv.drawPath(p, P(INK, stroke=12)); cv.drawPath(p, P(WHITE, stroke=7))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-22, -40, 22, 24), 8, 8), P(WHITE)); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-22, -40, 22, 24), 8, 8), P(INK, stroke=4))
    for k in (-1, 1): cv.drawRect(skia.Rect(k * 9 - 4, -66, k * 9 + 4, -40), P(C("c9ced8"))); cv.drawRect(skia.Rect(k * 9 - 4, -66, k * 9 + 4, -40), P(INK, stroke=3))
    cv.restore()

def WORLD_TOP(cv, t, us, gs):
    gx = pos("G", t)[0]; hx = pos("H", t)[0]
    ga, gb = hands_world(gx, us, False); ha, hb = hands_world(hx, gs, True)
    if g_phone(t) and not walking("G", t):
        phone(cv, (ga[0] + gb[0]) / 2, (ga[1] + gb[1]) / 2 - 30, glow=True); hand_dot(cv, ga); hand_dot(cv, gb)
    if POCKET <= t:
        charger(cv, hb[0], hb[1] - 30, 1.0 + 0.1 * math.sin(t * 6)); hand_dot(cv, hb)
        if t < S(20) + 1: sparkles(cv, t, hb[0], hb[1] - 60, 90, 4, "ffffff")
    if S(10) <= t < E(10) + 0.3: floating_hearts(cv, t, hx, 760, 3)

# ---------------------------------------------------------------- chat UI
MSGS = [(S(0) + 0.9, "me", "Babe, are you free?"), (S(1) + 0.4, "me", "Babe?"), (S(3) + 0.3, "me", "Hello???"),
        (S(5) + 0.9, "me", "Are you ignoring me?"), (E(5) + 0.1, "me", "???????????"),
        (S(6) + 0.2, "her", "Sorry babe. I was busy."), (S(7) + 0.4, "me", "Busy doing what?"), (S(8) + 0.2, "her", "Watching videos.")]
def chat(cv, t):
    cv.drawRect(skia.Rect(-400, -620, 400, 620), P(C("eef1f6")))
    cv.drawRect(skia.Rect(-400, -620, 400, -380), P(C("ffffff"))); cv.drawLine(-400, -380, 400, -380, P(C("d6dae2"), stroke=4))
    cv.drawCircle(-270, -470, 56, P(C("ff9db0"))); cv.drawCircle(-270, -470, 56, P(INK, stroke=4))
    text(cv, "Sophia", -190, -480, 56, C("141414"), tf=TF_BLACK, align="l")
    typing = TYPING[0] <= t < S(6)
    stt = "typing…" if typing else "online"
    pk = 1 + 0.25 * max(0, 1 - abs(t - S(2) - 0.1) * 4)
    cv.save(); cv.translate(-190, -415); cv.scale(pk, pk)
    cv.drawCircle(12, -12, 10, P(C("23a455"))); text(cv, stt, 32, 0, 40, C("23a455"), tf=TF_BLACK, align="l"); cv.restore()
    shown = [m for m in MSGS if t >= m[0]]
    y = 520
    for (ta, who, txt) in reversed(shown):
        f = skia.Font(TF_B, 54); w = min(700, f.measureText(txt) + 70); h = 104
        y -= h + 26
        if y < -360: break
        a = clamp((t - ta) / 0.15); k = ease_out_back(clamp((t - ta) / 0.25), 2.0)
        x0 = 370 - w if who == "me" else -370
        cv.save(); cv.translate(x0 + w / 2, y + h / 2); cv.scale(k, k)
        r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), 40, 40)
        cv.drawRRect(r, P(C("3a7bd5" if who == "me" else "ffffff", a))); cv.drawRRect(r, P(C("141414", 0.15 * a), stroke=3))
        text(cv, txt, 0, 19, 54, C("ffffff" if who == "me" else "141414", a), tf=TF_B)
        cv.restore()
        if who == "me":
            read = t >= S(6)
            text(cv, "Seen" if read else "Delivered", 360 - 10, y + h + 22, 26, C("3a7bd5" if read else "9aa0ad"), tf=TF_BLACK, align="r")
    if typing:
        y -= 0
        for k in range(3): cv.drawCircle(-300 + k * 40, 470, 14 + 4 * math.sin(t * 10 + k), P(C("9aa0ad")))

def activity_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1000, -3, 0.85)
    r = skia.RRect.MakeRectXY(skia.Rect(-340, -230, 340, 230), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=12)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "SOPHIA'S ACTIVITY", 0, -160, 44, C("141414"), tf=TF_BLACK)
    rows = (("online 2 min ago", "23a455", S(4) + 0.3), ("watched your story", "3a7bd5", S(4) + 1.9), ("liked someone's post", "e8262a", S(4) + 3.3))
    for j, (lab, col, ta) in enumerate(rows):
        if t >= ta:
            y = -80 + j * 100
            cv.drawCircle(-260, y - 12, 18, P(C(col))); text(cv, lab, -220, y, 44, C(col), tf=TF_BLACK, align="l")
    if t >= S(4) + 4.2: text(cv, "replies to Daniel: 0", 0, 200, 38, C("888888"), tf=TF_B)
    card_out(cv)

def exam_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 780, 1080, 5, 0.8)
    r = skia.Rect(-220, -260, 220, 260)
    cv.drawRect(r, P(C("000000", 0.3), blur=12)); cv.drawRect(r, P(C("ffffff"))); cv.drawRect(r, P(INK, stroke=6))
    text(cv, "REPLY EXAM", 0, -190, 42, C("141414"), tf=TF_BLACK)
    for j, q in enumerate(("Q1. Reply in 3 words", "Q2. Explain videos", "Q3. Why online?")):
        text(cv, q, -180, -110 + j * 70, 30, C("333333"), tf=TF_B, align="l")
    text(cv, "Time: 2 minutes", 0, 160, 32, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

HUD = dict(labels=("DANIEL'S PATIENCE", "DANIEL'S BATTERY"), t0=S(0) - 0.3,
           keys=([(0, 0.95), (S(1), 0.8), (S(3), 0.6), (S(4) + 2, 0.4), (S(5), 0.25), (S(6), 0.45), (S(8), 0.1), (S(13), 0.05), (S(20), 0.0)],
                 [(0, 0.3), (S(4), 0.22), (S(9), 0.15), (S(16), 0.08), (S(19), 0.03), (S(22), 0.01)]),
           hide=[(S(0) - 0.25, E(3) + 0.5), (S(5) - 0.25, STARE[1] + 0.1), (S(14) + 0.3, E(14) + 0.6)])

def OVERLAY(cv, t):
    phone_screen(cv, t, S(0) - 0.2, E(3) + 0.4, 540, 880, 0.78, 0, chat)
    tag(cv, t, WAIT0[0] + 0.1, S(1), "*NO REPLY*", 486, col="141414", fg="ffffff")
    tag(cv, t, WAIT1[0] + 0.1, S(2), "*STILL NO REPLY*", 486, col="141414", fg="ffffff")
    activity_card(cv, t, S(4) + 0.1, E(4) + 0.5)
    phone_screen(cv, t, S(5) - 0.2, STARE[1], 540, 880, 0.78, 0, chat)
    tag(cv, t, STARE[0], ENTER[0] + 0.2, "*STARES AT PHONE*", 486, col="141414", fg="ffffff")
    exam_card(cv, t, S(12) + 0.8, E(12) + 0.4)
    phone_screen(cv, t, S(14) + 0.3, E(14) + 0.6, 540, 880, 0.72, 4, chat)
    stamp(cv, t, S(14) + 1.4, E(14) + 0.6, "11 x ?", 760, 1300, col="e8262a", size=70, rot=8)
    stamp(cv, t, S(16) + 0.2, E(16) + 0.3, "SUSPICIOUS", 760, 1180, col="f39c12", size=56, rot=8)
    tag(cv, t, POCKET, S(19), "*PULLS OUT HIS CHARGER*", 486, col="23a455", fg="ffffff")
    stamp(cv, t, S(21) + 1.6, E(21) + 0.5, "WASTED", 760, 1180, col="e8262a", size=66, rot=8)
    tag(cv, t, E(22) + 0.2, BLACK, "BATTERY: 1%", 486, col="e8262a", fg="ffffff", size=50)

DIM = [STARE]
PUNCH = [(S(2), 0.15), (S(20), 0.12), (POCKET + 0.2, 0.06)]
SHAKE = [(S(2), 8), (S(14), 8), (S(20), 14)]
def H_CU(t, z=1.85):
    x, r = pos("H", t); return (z * 0.85, max(x + 40, 380), 870)
CAM = [(PACE[0], PACE[1], lambda t: (1.15, 540, 1000)),
       (ENTER[0], S(9), lambda t: (1.12, 520, 1000)),
       (POCKET - 0.2, S(20), lambda t: (1.35, 450, 960)),
       (S(22), TOTAL, lambda t: G_CU(t, lerp(1.8, 2.2, ss(S(22), TOTAL, t))))]

def MUSIC():
    return [("sweet", 0, S(2), 0.45), ("tension", S(2), S(6), 0.45), ("bouncy", S(6), S(14), 0.5), ("sweet", S(15), S(20), 0.45), ("bouncy", S(20), TOTAL, 0.5)]
def SFX():
    return [("typing", 0.3, S(0) + 0.8), ("pop", S(0) + 0.9, 0.15), ("crickets", WAIT0[0], WAIT0[1]), ("pop", S(1) + 0.4, 0.15), ("crickets", WAIT1[0], WAIT1[1]),
            ("scratch", S(2), 0.3), ("typing", S(3) - 0.3, S(3) + 0.3), ("pop", S(3) + 0.3, 0.15), ("steps", PACE[0] + 0.4, PACE[1] - 0.4, 0.22, 0.12),
            ("ding", S(4) + 0.3, 0.06, 1400), ("ding", S(4) + 1.9, 0.06, 1500), ("ding", S(4) + 3.3, 0.06, 1600),
            ("typing", S(5) + 0.2, S(5) + 0.9), ("pop", S(5) + 0.9, 0.15), ("typing", E(5) - 0.4, E(5) + 0.1), ("pop", E(5) + 0.1, 0.15),
            ("notif", S(6) + 0.2, 0.1), ("pop", S(7) + 0.4, 0.15), ("notif", S(8) + 0.2, 0.1), ("crickets", STARE[0], STARE[1]),
            ("steps", ENTER[0], ENTER[1], 0.2, 0.12), ("pop", S(12) + 0.8, 0.15), ("pop", S(14) + 0.3, 0.15), ("thud", S(14) + 1.4, 0.4, 70),
            ("chime", POCKET + 0.2, 0.07), ("thud", S(20), 0.5, 60), ("thud", S(21) + 1.6, 0.4, 70), ("sad_trombone", E(22) + 0.2, 0.18)]

if __name__ == "__main__":
    main()
