import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "..", "couple", "common.py")).read())

TOP = ["When you both fight over the AC…", "\"TURN IT DOWN!\""]

# ---------------------------------------------------------------- beats
GRAB1 = E(4) + 0.1                      # Sophia takes the remote
RAISE = (E(4) + 0.6, E(4) + 1.4)        # temp up
SNATCH = E(7) + 0.1                     # Daniel snatches it
LOWER = (E(7) + 0.5, E(7) + 1.1)        # temp down
WAR = (S(9) - 0.1, E(13) + 0.9)
OFF = E(13) + 0.9
CHECK = (E(16) + 0.1, E(17) + 1.4)
HOT = E(17) + 0.2
ANGRY.update({2, 4, 5, 8, 9, 10, 11, 12, 13})

# ---------------------------------------------------------------- temperature
def temp(t):
    if t < RAISE[0]: return 16
    if t < RAISE[1]: return int(lerp(16, 30, ss(*RAISE, t)))
    if t < LOWER[0]: return 30
    if t < LOWER[1]: return int(lerp(30, 16, ss(*LOWER, t)))
    if t < WAR[0] + 0.4: return 16
    if t < OFF:
        k = int((t - WAR[0]) / 0.45); return (16, 30, 18, 29, 16, 31, 17, 30, 15, 29, 16, 30, 18)[k % 13]
    return None

def cold(t):
    v = temp(t); return v is not None and v <= 18
def hot(t):
    v = temp(t); return (v is not None and v >= 26) or t >= HOT

# ---------------------------------------------------------------- acting
def OUTFIT(t):
    d = dict(dress="8e6bd6", skirt="5a4a9a", nodots=True)
    if cold(t) and not (WAR[0] <= t < OFF): d["lean"] = 3 * math.sin(t * 70)
    return d

act("H", 0, "sad", "fold", look=(1.0, 0.0))
act("G", 0, "happy", "rest")
act("H", S(0), "sad", "fold", brows=(20, 20))
act("G", S(1), "proud", "chest")
act("H", S(2), "mad", "fold")
act("G", S(3), "smug", "shrug")
act("H", S(4), "angry", "both_up")
act("H", GRAB1 - 0.3, "angry", "rest", handR=(66, 190))
act("H", GRAB1, "smug", "rest", handR=(150, -150), look=(1.0, -0.6))
act("H", RAISE[1] + 0.2, "happy", "rest", handR=(90, 40))
act("G", RAISE[0], "n", "rest", look=(0.0, -0.8))
act("G", RAISE[1], "nervous", "rest", sweat=True)
act("G", S(5), "panic", "rest", sweat=True, handL=(-60, -150), handR=(60, -150))
act("H", S(6), "sweet", "rest", handR=(90, 40), tilt=10)
act("G", S(7), "mad", "rest", sweat=True, handR=(120, -120))
act("G", SNATCH - 0.3, "mad", "rest", sweat=True, handL=(-120, 60))
act("G", SNATCH, "smug", "rest", sweat=True, handL=(-40, -190), look=(0.6, -0.7))
act("H", SNATCH, "shock", "rest", handR=(120, -40))
act("G", LOWER[1] + 0.2, "happy", "rest", handL=(-70, 60))
act("H", LOWER[1], "sad", "fold")
act("H", S(8), "angry", "rest", handR=(66, 40))
act("G", S(8) + 0.4, "shock", "rest")

WIG = lambda ph: (lambda t: (66 + 22 * math.sin(t * 24 + ph), 50 + 14 * math.cos(t * 19 + ph)))
WIGD = lambda ph: (lambda t: (-56 + 22 * math.sin(t * 24 + ph), 50 + 14 * math.cos(t * 19 + ph)))
act("H", WAR[0], "angry", "rest", handR=WIG(0), handL=(150, 40), lean=8)
act("G", WAR[0], "angry", "rest", handL=WIGD(0), handR=(-140, 40), lean=-8)
act("H", S(10), "mad", "rest", handR=WIG(0), handL=(150, 40), lean=10)
act("G", S(11), "mad", "point", handL=WIGD(0), handR=(-200, -60), lean=-8)
act("H", S(12), "mad", "point", handR=WIG(0), handL=(-30, 230), lean=8)
act("G", S(13), "panic", "rest", handL=WIGD(0), handR=(60, 200), lean=-10, sweat=True)
act("H", OFF, "shock", "rest", handR=(66, 50), look=(0.6, -0.8))
act("G", OFF, "shock", "rest", handL=(-56, 50), look=(-0.4, -0.8))
act("H", S(14), "sus", "rest", handR=(66, 50), look=(1.0, 0.0))
act("G", S(15), "nervous", "rest", handL=(-56, 50))
act("H", S(16), "sus", "fold")
act("G", CHECK[0], "think", "rest", handL=(-40, -150), look=(-0.6, -0.4))
act("G", S(17), "dead", "rest", handL=(-40, -150), look=(0.0, 0.0))
act("H", S(17) + 0.3, "dead", "rest")
act("G", HOT, "dead", "rest", handL=(-70, 60), sweat=True, look=(0.0, 0.0))
act("H", HOT, "dead", "rest", sweat=True, look=(0.0, 0.0))
act("H", S(18), "flat", "shrug", sweat=True)
act("G", S(19), "sus", "rest", handL=(-70, 60), sweat=True)
act("H", S(20), "smile", "rest", sweat=True, handL=(-40, -170))
act("G", S(21), "smug", "rest", handL=(-70, -40), handR=(120, -120), sweat=True)
act("H", S(21) + 1.4, "happy", "rest", sweat=True)

# ---------------------------------------------------------------- room / props
def wall_photo(cv, t):
    x0, y0, x1, y1 = 500, 540, 840, 690
    v = temp(t); on = v is not None
    r = skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 26, 26)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 + 6, y0 + 10, x1 + 6, y1 + 10), 26, 26), P(C("000000", 0.15), blur=8))
    cv.drawRRect(r, P(C("f7f9fc"))); cv.drawRRect(r, P(INK, stroke=6))
    for j in range(4): cv.drawLine(x0 + 30, y1 - 22 - j * 12, x1 - 30, y1 - 22 - j * 12, P(C("c9d3e0"), stroke=4))
    d = skia.RRect.MakeRectXY(skia.Rect(x1 - 130, y0 + 22, x1 - 26, y0 + 82), 10, 10)
    cv.drawRRect(d, P(C("1d2a3a" if on else "2a2a2a"))); cv.drawRRect(d, P(INK, stroke=4))
    if on:
        col = "8fd8ff" if v <= 20 else ("ffb02e" if v < 26 else "ff5a3c")
        cv.drawRect(skia.Rect(x1 - 112, y0 + 46, x1 - 44, y0 + 58), P(C(col)))
        cv.drawCircle(x0 + 34, y0 + 30, 8, P(C("23e07a")))
    else:
        cv.drawCircle(x0 + 34, y0 + 30, 8, P(C("e8262a")))
    if on:   # air flow
        col = "8fd8ff" if v <= 20 else "ffb02e"
        for j in range(5):
            q = ((t * 0.9) + j / 5) % 1
            x = x0 + 50 + j * 60; y = y1 + 20 + 160 * q
            p = skia.Path(); p.moveTo(x, y); p.quadTo(x + 18, y + 30, x, y + 60)
            cv.drawPath(p, P(C(col, 0.8 * (1 - q)), stroke=7))

def remote(cv, x, y, rot=0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect(-20, -56, 20, 56), 12, 12)
    cv.drawRRect(r, P(C("2b2b38"))); cv.drawRRect(r, P(INK, stroke=5))
    cv.drawCircle(0, -36, 8, P(C("e8262a")))
    for j in range(3):
        for k in (-1, 1): cv.drawCircle(k * 9, -10 + j * 18, 5, P(C("9aa0ad")))
    cv.restore()

def remote_pos(t, us, gs):
    hx = pos("H", t)[0]; gx = pos("G", t)[0]
    ha, hb = hands_world(hx, gs, True)
    ga, gb = hands_world(gx, us, False)
    if t < GRAB1: return (450, 1322, 82, None)
    if t < SNATCH: return (hb[0], hb[1] - 30, -8, hb)
    if t < WAR[0] + 0.25: return (ga[0], ga[1] - 30, 8, ga)
    if t < S(14): return ((hb[0] + ga[0]) / 2, (hb[1] + ga[1]) / 2 - 10, 20 * math.sin(t * 20), None)
    return (ga[0], ga[1] - 30, 6, ga)

def WORLD_TOP(cv, t, us, gs):
    x, y, rot, hd = remote_pos(t, us, gs)
    remote(cv, x, y, rot)
    if hd: hand_dot(cv, hd)
    if WAR[0] + 0.25 <= t < S(14):
        hx = pos("H", t)[0]; gx = pos("G", t)[0]
        hand_dot(cv, hands_world(hx, gs, True)[1]); hand_dot(cv, hands_world(gx, us, False)[0])
    if (RAISE[0] <= t < RAISE[1]) or (LOWER[0] <= t < LOWER[1]):
        k = ((t * 4) % 1)
        cv.drawLine(x, y - 60, lerp(x, 600, k), lerp(y - 60, 700, k), P(C("e8262a", 0.6 * (1 - k)), stroke=6))
    # shiver frost on Sophia
    if cold(t) and t < WAR[0]:
        hx, hy = head_world(pos("H", t)[0], gs)
        for j in range(5):
            ang = j * 1.3 + t * 0.6
            sx, sy = hx + 150 * math.cos(ang), hy + 40 + 130 * math.sin(ang)
            for k in range(3):
                aa = math.radians(k * 60)
                cv.drawLine(sx - 14 * math.cos(aa), sy - 14 * math.sin(aa), sx + 14 * math.cos(aa), sy + 14 * math.sin(aa), P(C("8fd8ff", 0.9), stroke=4))
    # heat waves
    if hot(t):
        a = 1.0 if t >= HOT else 0.6
        who = ("G",) if t < HOT else ("G", "H")
        for w in who:
            st = us if w == "G" else gs
            hx, hy = head_world(pos(w, t)[0], st)
            for j in range(3):
                x0 = hx - 60 + j * 60; q = (t * 0.8 + j / 3) % 1; yy = hy - 150 - 80 * q
                p = skia.Path(); p.moveTo(x0, yy + 50); p.quadTo(x0 + 16, yy + 25, x0, yy); p.quadTo(x0 - 16, yy - 25, x0, yy - 50)
                cv.drawPath(p, P(C("ff7a3c", a * (1 - q)), stroke=6))

def OVERLAY_TOP(cv, t):
    if t >= HOT:
        cv.drawRect(skia.Rect(0, 0, W, H), P(C("ff8a3c", 0.12 * clamp((t - HOT) / 0.8))))

# ---------------------------------------------------------------- inserts
def battery_card(cv, t, t0, t1):
    if not (t0 <= t < t1): return
    card_in(cv, t, t0, t1, 540, 1150, -3, 0.95)
    r = skia.RRect.MakeRectXY(skia.Rect(-300, -170, 300, 170), 30, 30)
    cv.drawRRect(r, P(C("000000", 0.3), blur=14)); cv.drawRRect(r, P(C("ffffff"))); cv.drawRRect(r, P(INK, stroke=6))
    text(cv, "REMOTE BATTERY", 0, -100, 44, C("141414"), tf=TF_BLACK)
    b = skia.RRect.MakeRectXY(skia.Rect(-150, -50, 130, 60), 14, 14)
    cv.drawRRect(b, P(INK, stroke=10)); cv.drawRect(skia.Rect(132, -20, 156, 30), P(INK))
    if (t * 3) % 1 < 0.6: cv.drawRect(skia.Rect(-136, -36, -124, 46), P(C("e8262a")))
    text(cv, "0%", 0, 138, 60, C("e8262a"), tf=TF_BLACK)
    card_out(cv)

HUD = dict(labels=("SOPHIA'S COMFORT", "DANIEL'S COMFORT"), t0=S(0) + 0.2,
           keys=([(0, 0.1), (RAISE[1], 1.0), (LOWER[1], 0.1), (WAR[0], 0.5), (OFF, 0.5), (HOT, 0.1), (E(21), 0.1)],
                 [(0, 1.0), (RAISE[1], 0.1), (LOWER[1], 1.0), (WAR[0], 0.5), (OFF, 0.5), (HOT, 0.0), (E(21), 0.0)]),
           hide=[])

def temp_chip(cv, t):
    if t < S(0) + 0.2: return
    a, k = pop(t, S(0) + 0.2, 0.35)
    v = temp(t)
    cv.save(); cv.translate(930, 640); cv.scale(k, k)
    r = skia.RRect.MakeRectXY(skia.Rect(-110, -70, 110, 70), 24, 24)
    cv.drawRRect(r, P(C("000000", 0.3), blur=10)); cv.drawRRect(r, P(C("1d2a3a"))); cv.drawRRect(r, P(C("ffffff"), stroke=5))
    text(cv, "AC", 0, -34, 30, C("ffffff", 0.8), tf=TF_BLACK)
    if v is None:
        text(cv, "OFF", 0, 44, 66, C("e8262a"), tf=TF_BLACK)
    else:
        col = "8fd8ff" if v <= 20 else ("ffb02e" if v < 26 else "ff5a3c")
        text(cv, "%d°" % v, 0, 46, 70, C(col), tf=TF_BLACK)
    cv.restore()

def OVERLAY(cv, t):
    temp_chip(cv, t)
    tag(cv, t, S(0) + 0.4, S(2), "*SHIVERING*", 486, col="8fd8ff", fg="141414")
    stamp(cv, t, S(3) + 1.0, E(3) + 0.4, "COLD-HEARTED", 540, 1180, col="3a7bd5", size=58, rot=-6)
    tag(cv, t, GRAB1, S(5), "*TEMPERATURE UP*", 486, col="ff5a3c", fg="ffffff")
    tag(cv, t, S(5), E(5) + 0.3, "*SWEATING*", 486, col="ffb02e", fg="141414")
    tag(cv, t, SNATCH, S(8), "*TEMPERATURE DOWN*", 486, col="3a7bd5", fg="ffffff")
    tag(cv, t, WAR[0], S(11), "*THE REMOTE WAR*", 486, col="141414", fg="ffd23f")
    stamp(cv, t, S(11) + 0.6, E(11) + 0.3, "SWEATER", 300, 1180, col="8e6bd6", size=58, rot=-8)
    stamp(cv, t, S(12) + 0.6, E(12) + 0.3, "SHORTS", 760, 1180, col="3a7bd5", size=58, rot=8)
    bigtext(cv, t, OFF, S(14), "*CLICK*", 540, 760, 110, "141414", -4)
    tag(cv, t, OFF + 0.2, S(14), "*AC TURNS OFF*", 486, col="e8262a", fg="ffffff")
    battery_card(cv, t, S(17) - 0.1, E(17) + 1.0)
    tag(cv, t, HOT + 0.4, S(18), "*SILENCE. BOTH SWEATING*", 486, col="ff7a3c", fg="ffffff", size=44)
    tag(cv, t, E(21) + 0.1, BLACK, "BATTERIES: ON THE LIST", 486, col="141414", fg="ffd23f", size=48)

DIM = [CHECK]
PUNCH = [(S(2), 0.08), (S(4), 0.12), (S(5), 0.1), (S(8), 0.14), (OFF, 0.12), (S(17), 0.06)]
SHAKE = [(S(4), 8), (S(8), 12), (OFF, 6)]
CAM = [(0, S(0), lambda t: (1.12, 540, 1040)),
       (GRAB1, S(5), lambda t: (1.12, 540, 1000)),
       (SNATCH, S(8), lambda t: (1.12, 540, 1000)),
       (WAR[0], S(11), lambda t: (lerp(1.2, 1.5, ss(WAR[0], S(11), t)), 450, 1020)),
       (S(13), S(14), lambda t: (lerp(1.3, 1.12, ss(S(13), OFF, t)), 520, lerp(1040, 920, ss(OFF - 0.2, OFF + 0.4, t)))),
       (HOT, S(18), lambda t: (lerp(1.15, 1.3, ss(HOT, S(18), t)), 450, 1000)),
       (E(21) + 0.1, TOTAL, lambda t: (1.15, 480, 1000))]

def MUSIC():
    return [("bouncy", 0, S(9) - 0.2, 0.45), ("chase", S(9) - 0.2, OFF, 0.5), ("tension", OFF, S(18), 0.35), ("sweet", S(18), TOTAL, 0.45)]
def SFX():
    return [("pop", S(3) + 1.0, 0.15), ("whoosh", GRAB1 - 0.2, 0.25, 0.3), ("beeps", RAISE[0], RAISE[1], 0.08), ("whoosh", SNATCH - 0.2, 0.25, 0.3),
            ("beeps", LOWER[0], LOWER[1], 0.08), ("scratch", S(8)), ("beeps", WAR[0] + 0.4, OFF - 0.2, 0.05), ("pop", S(11) + 0.6, 0.15),
            ("pop", S(12) + 0.6, 0.15), ("thud", OFF, 0.4, 90), ("crickets", OFF + 0.2, S(14)), ("pop", S(17) - 0.1, 0.15),
            ("buzz", S(17) + 0.3, S(17) + 0.7), ("crickets", HOT, S(18)), ("chime", S(21) + 1.6, 0.06)]

if __name__ == "__main__":
    main()
