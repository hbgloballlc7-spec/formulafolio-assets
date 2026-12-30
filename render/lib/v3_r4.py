"""Layout R4 (V4b), rebuilt Dec 29 2026 for the 28-item gate (strategist review 2026-12-28 §1-§2), round 3:
CLAIM + STAKE open (>= 96 px, prices in frame 0). Every scene has TWO compositions (switch at a key word, so no layout
holds > ~2.5 s): A = frosted card on top + both packshots in a row below; B = a different arrangement (packshots on top +
a stamp card below, or one packshot as a big hero beside a narrow card). Science drawn ON the photos: turnover layers +
callout on the eye macro (ILLUSTRATION), a frosted dose gauge with markers, an irritation ring on the skin. A packshot
>= 180 px wide is on screen in every frame; captions sit in their own band above the legal footer (spec cap_margin).

spec: photos {hook, strength, chain, trial, time, new, used, takeaway}, a (gentle start) / b (strong) {slug, brand, price,
product}, takeaway [lines], credit.
Sentences: S0 claim, S1 brands + prices, S2 strengths, S3 mechanism, S4 trial dose, S5 time + irritation, S6 new to it,
S7 used to it, S8 takeaway."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)
HA, HB = 660, 600
DARK = (40, 34, 30)


def fill(evs, a, b, gap=0.95):
    ev = sorted(set([a] + [e for e in evs if a <= e < b])); out = []
    for x, y in zip(ev, ev[1:] + [b]):
        out.append(x); n = int((y - x) / gap)
        for j in range(1, n + 1): out.append(x + (y - x) * j / (n + 1))
    return sorted(set(round(x, 3) for x in out))


def layout_R4(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']
    s1, s2, s3, s4, s5, s6, s7, s8 = (S(i) for i in range(1, 9))
    W_ = tl.word
    t_a = W_(r"medi", s1 - 0.2, s1 + 0.1, before=s2)
    t_b = W_(r"ordinary", t_a + 0.8, t_a + 1.8, before=s2)
    t_001 = W_(r"point|zero", s2 + 1.0, s2 + 1.6, before=s3)
    t_ord2 = W_(r"ordinary", t_001 + 1.0, t_001 + 2.0, before=s3)
    t_once = W_(r"retinol", s3 + 1.4, s3 + 2.2, before=s4)
    t_chem = W_(r"chemistry", t_once + 0.4, t_once + 1.0, before=s4)
    t_005 = W_(r"point|zero", s4 + 1.0, s4 + 1.6, before=s5)
    t_smo = W_(r"smooth", t_005 + 1.0, t_005 + 1.6, before=s5)
    t_not = W_(r"^not", t_smo + 0.6, t_smo + 1.2, before=s5)
    t_12 = W_(r"twelve|12", s5 + 0.4, s5 + 1.0, before=s6)
    t_irr = W_(r"irrit", t_12 + 0.8, t_12 + 1.4, before=s6)
    t_med = W_(r"medi", s6 + 1.0, s6 + 1.6, before=s7)
    t_step = W_(r"step", t_med + 0.8, t_med + 1.6, before=s7)
    t_ord = W_(r"ordinary", s7 + 0.6, s7 + 1.0, before=s8)
    t_week = W_(r"week", t_ord + 0.6, t_ord + 1.4, before=s8)
    s8c = W_(r"start", s8 + 0.5, s8 + 0.8) - 0.1                       # takeaway card from 'start low' (<= 3 s)

    def sh(k, f, z, br=1.0, sat=None): return Shot(ph[k], f, (f[0] + 0.02, f[1] - 0.01), z, z * 1.05, bright=br, sat=sat)
    CR = [
        [sh('hook', (0.5, 0.36), 1.08, 1.15), sh('hook', (0.70, 0.30), 1.9, 1.15), sh('hook', (0.5, 0.62), 1.6, 1.15)],
        [sh('strength', (0.64, 0.42), 1.10, 1.25), sh('strength', (0.40, 0.55), 1.7, 1.25), sh('strength', (0.75, 0.35), 1.45, 1.25)],
        [sh('chain', (0.62, 0.45), 1.15, 1.25), sh('chain', (0.45, 0.40), 1.5, 1.25), sh('chain', (0.5, 0.30), 1.8, 1.25)],
        [sh('trial', (0.72, 0.30), 1.5, 1.12), sh('trial', (0.5, 0.45), 1.05, 1.12), sh('trial', (0.35, 0.60), 1.7, 1.12)],
        [sh('time', (0.62, 0.30), 1.2, 1.06, 0.62), sh('time', (0.35, 0.55), 1.6, 1.06, 0.62), sh('time', (0.7, 0.7), 1.9, 1.06, 0.62)],
        [sh('new', (0.78, 0.43), 1.7), sh('new', (0.6, 0.5), 1.25), sh('new', (0.85, 0.35), 2.1)],
        [sh('used', (0.40, 0.45), 1.4, 1.25), sh('used', (0.62, 0.38), 1.9, 1.25), sh('used', (0.5, 0.6), 1.15, 1.25)],
        [sh('takeaway', (0.5, 0.40), 1.05, 1.15), sh('takeaway', (0.6, 0.55), 1.5, 1.15)]]
    cuts = [(0, s2), (s2, s3), (s3, s4), (s4, s5), (s5, s6), (s6, s7), (s7, s8c), (s8c, end)]
    # composition switch (A -> B) per scene
    SW = [min(2.0, s1 + 0.2), t_ord2 - 0.15, t_chem - 0.2, t_not - 0.15, t_irr - 0.15, t_step - 0.15, t_week - 0.4, s8c + 1.4]
    SW = [clamp(x, a + 1.2, max(a + 1.2, b - 1.0)) for x, (a, b) in zip(SW, cuts)]
    SW2 = {2: clamp(W_(r"acid", s3 + 1.2, s3 + 1.6, before=s4) - 0.1, s3 + 1.3, SW[2] - 1.0),      # mechanism: hero + stamp
           3: clamp(W_(r"retinal", s4 + 2.0, s4 + 2.4, before=s5) - 0.55, s4 + 1.4, SW[3] - 1.0)}   # trial: stamp card
    EV = [[1.0, t_a, t_b], [t_001], [t_once, SW2[2]], [t_005, t_smo, SW2[3]], [t_12], [t_med], [t_ord], [s8c + 0.6, s8c + 2.2]]
    BEATS = [fill(EV[i] + [SW[i]], a, b) for i, (a, b) in enumerate(cuts)]

    for t in (s1, t_a, t_b, s2, t_001, t_ord2, s3, t_chem, s4, t_005, t_not, s5, t_12, t_irr, s6, t_med, t_step, s7, t_ord, t_week):
        tl.fx(t, 'tick', 0.6)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    for x in SW + list(SW2.values()): tl.fx(x, 'whoosh', 0.4)
    tl.fx(t_ord2, 'slam', 0.6); tl.fx(t_not, 'slam', 0.6); tl.fx(s8c + 0.1, 'ding', 0.6)

    def nbeat(i, t): return max(0, sum(1 for x in BEATS[i] if x <= t) - 1)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        im = K.base(CR[i][nbeat(i, t) % len(CR[i])], u, t, top=520, bot=420)
        if i + 1 < len(cuts) and t > b - 0.15:
            k = (t - (b - 0.15)) / 0.15
            im = Image.blend(im, K.base(CR[i + 1][0], 0.0, t, top=520, bot=420), inout(k))
        return im

    def hot(i, t): return nbeat(i, t) % 2

    def row(im, t, i, cy=1010):                                       # A: both packshots side by side
        h = hot(i, t)
        K.tile(im, A, 290, cy, HA, t, -9, scale=1.05 if h else 0.98)
        K.tile(im, B, 790, cy, HB, t, -9, scale=0.98 if h else 1.05)

    def row_top(im, t, i, cy=600):                                    # B: packshots on top
        h = hot(i, t)
        K.tile(im, A, 300, cy, HA, t, -9, scale=1.03 if h else 0.98)
        K.tile(im, B, 780, cy, HB, t, -9, scale=0.98 if h else 1.03)

    def hero(im, t, P_, x=290, cy=900, h=780):                        # B: one packshot as the hero, left
        K.tile(im, P_, x, cy, h, t, -9, scale=1.0 + 0.03 * (int(t * 1.4) % 2))

    def pill(im, s, cx, cy, size, bg, pad=0.4): K.pill(im, s, cx, cy, size, bg, WHITE, 1.0, 'sans:Bold', pad)

    def on(t, t0): return 1.0 if t >= t0 else 0.0

    def card(im, box, tone='dark'): K.glass(im, box, tone, 1.0, 40)

    def layers(im, x0, x1, y0, y1, t, t0):
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        bh = (y1 - y0) / 4.0; off = ((t - t0) * 110) % bh
        for j in range(-1, 5):
            yy = y1 - j * bh - off; top, bot = max(y0, yy - bh + 6), min(y1, yy)
            if bot <= top: continue
            fr = clamp((y1 - yy) / (y1 - y0)); col = (int(15 + 200 * fr), int(76 + 150 * fr), int(92 + 120 * fr))
            d.rounded_rectangle((x0, top, x1, bot), radius=10, fill=col + (int(70 + 40 * (1 - fr)),))
            d.line([(x0 + 10, bot), (x1 - 10, bot)], fill=(252, 246, 236, 220), width=3)
        im.alpha_composite(ov)

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t); a, b = cuts[i]; B_ = t >= SW[i]
        if i == 0:                                                     # ---- CLAIM + STAKE
            if not B_:
                card(im, (40, 110, 1040, 450))
                text(im, "20x the retinal %", 540, 210, 108, AMBER, 'bod:700-normal', 1.0)
                text(im, f"{B['price']} vs {A['price']}", 540, 345, 112, WHITE, 'bod:700-normal', 1.0)
                row(im, t, 0)
            else:
                row_top(im, t, 0)
                card(im, (40, 1060, 1040, 1420))
                K.pill(im, "0.01%", 300, 1150, 104, DARK, WHITE, 1.0, 'bod:700-normal', 0.3)
                K.pill(im, "0.2%", 780, 1150, 104, OX, WHITE, 1.0, 'bod:700-normal', 0.3)
                text(im, "20x the retinal %", 540, 1320, 104, AMBER, 'bod:700-normal', 1.0)
        elif i == 1:                                                   # ---- strengths: 0.01% -> 0.2% = 20x
            if not B_:
                card(im, (40, 110, 1040, 480 + 120 * (t >= t_001 - 0.1)))
                text(im, f"{A['brand'].upper()}: 1 OF 6", 540, 200, 92, TEAL_L, 'sans:Bold', 1.0)
                text(im, "0.01% retinal", 540, 345, 120, WHITE, 'bod:700-normal', 1.0)
                text(im, "its lowest strength", 540, 490, 92, AMBER, 'sans:SemiBold', 1.0) if t >= t_001 - 0.1 else None
                row(im, t, 1, cy=1060)
            else:
                hero(im, t, B, 300, 880, 820)
                card(im, (560, 300, 1040, 1300))
                text(im, "0.2%", 800, 560, 150, AMBER, 'bod:700-normal', 1.0)
                pill(im, "= 20x", 800, 900, 120, OX, 0.3)
                text(im, "Medik8 1:", 800, 1080, 92, WHITE, 'sans:SemiBold', 1.0); text(im, "0.01%", 800, 1190, 92, WHITE, 'sans:SemiBold', 1.0)
        elif i == 2:                                                   # ---- mechanism ON the macro (illustration)
            if not B_ and t < SW2[2]:
                card(im, (40, 110, 1040, 430))
                text(im, "Retinal: 1 step", 540, 200, 112, AMBER, 'bod:700-normal', 1.0)
                text(im, "Retinol: 2 steps", 540, 335, 104, WHITE, 'bod:700-normal', 1.0)
                layers(im, 60, 1020, 470, 760, t, a)
                K.pill(im, "ILLUSTRATION", 790, 715, 64, DARK, WHITE, 1.0, 'sans:Bold', 0.3)
                row(im, t, 2, cy=1150)
            elif not B_:                                               # A2: Medik8 hero right + 1-step stamp left
                hero(im, t, A, 790, 860, 820)
                card(im, (40, 300, 540, 1300))
                text(im, "1 STEP", 290, 470, 124, AMBER, 'bod:700-normal', 1.0)
                text(im, "to retinoic", 290, 660, 92, WHITE, 'sans:SemiBold', 1.0)
                text(im, "acid", 290, 770, 92, WHITE, 'sans:SemiBold', 1.0)
                text(im, "Retinol: 2", 290, 960, 96, (214, 204, 190), 'bod:700-normal', 1.0 if t >= t_once - 0.1 else 0.0)
                text(im, "chemistry", 290, 1170, 92, TEAL_L, 'sans:Bold', 1.0)
            else:
                row_top(im, t, 2)
                card(im, (40, 1040, 1040, 1430))
                for j, (lb, col) in enumerate((("Retinol", (214, 204, 190)), ("Retinal", AMBER), ("Acid", TEAL_L))):
                    x = 200 + 340 * j
                    ImageDraw.Draw(im, 'RGBA').ellipse((x - 26, 1094, x + 26, 1146), fill=col + (255,))
                    text(im, lb, x, 1215, 92, col, 'sans:Bold', 1.0)
                    if j < 2: text(im, "→", x + 170, 1120, 92, WHITE, 'sans:Bold', 1.0)
                pill(im, "NOT A TRIAL", 540, 1345, 92, OX, 0.3)
        elif i == 3:                                                   # ---- TURN: dose gauge, trial dose 0.05%
            if not B_ and t >= SW2[3]:                                 # A2: packshots on top + trial stamp card
                row_top(im, t, 3)
                card(im, (40, 1050, 1040, 1430))
                text(im, "0.05%", 90, 1130, 124, AMBER, 'bod:700-normal', 1.0, 1, 'l')
                text(im, "18-week trial dose", 90, 1245, 92, TEAL_L, 'sans:Bold', 1.0, 1, 'l')
                text(im, "wrinkles: smoother", 90, 1355, 92, WHITE, 'sans:SemiBold', P(t, t_smo - 0.1, 0.2), 1, 'l')
                K.chip(im, 'B', 940, 1130, 92, t, -9)
            elif not B_:
                card(im, (40, 110, 1040, 520))
                text(im, "THE TRIAL DOSE", 90, 180, 92, TEAL_L, 'sans:SemiBold', 1.0, 1, 'l')
                K.chip(im, 'B', 975, 180, 92, t, -9)
                d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((190, 335, 895, 361), radius=13, fill=(218, 208, 192, 255))
                for x, lb, hotd in ((215, "0.01%", False), (540, "0.05%", True), (870, "0.2%", False)):
                    d.ellipse((x - 24, 324, x + 24, 372), fill=(AMBER_D if hotd else (240, 236, 228)) + (255,))
                    text(im, lb, x, 445, 96 if hotd else 92, AMBER if hotd else WHITE, 'bod:700-normal', 1.0)
                text(im, "×5", 390, 270, 92, (224, 214, 198), 'sans:Bold', 1.0); text(im, "×4", 690, 270, 92, (224, 214, 198), 'sans:Bold', 1.0)
                row(im, t, 3)
            else:                                                      # B: The Ordinary hero left + 4x card right
                hero(im, t, B, 300, 800, 740)
                card(im, (560, 300, 1040, 1240))
                text(im, "4x", 800, 480, 200, AMBER, 'bod:700-normal', 1.0)
                text(im, "the trial", 800, 700, 96, WHITE, 'bod:700-normal', 1.0)
                text(im, "dose", 800, 815, 96, WHITE, 'bod:700-normal', 1.0)
                text(im, "Medik8 1:", 800, 990, 92, (214, 204, 190), 'sans:SemiBold', 1.0)
                text(im, "1/5 of it", 800, 1100, 92, (214, 204, 190), 'sans:SemiBold', 1.0)
                pill(im, "NOT THESE BOTTLES", 540, 1390, 92, OX, 0.25) if t >= t_not - 0.1 else None
        elif i == 4:                                                   # ---- 12+ weeks, then irritation on the skin
            if not B_:
                card(im, (40, 110, 1040, 520), 'cream')
                text(im, "TRIALS RAN", 540, 190, 92, TEAL, 'sans:Bold', 1.0)
                text(im, "12+ weeks", 540, 340, 150, INK, 'bod:700-normal', 1.0)
                row(im, t, 4)
            else:
                row_top(im, t, 4)
                K.ring(im, 540, 1260, 200, 120, t, SW[4], d=0.4, col=(240, 120, 100))
                pill(im, "irritation → quitting", 540, 1090, 92, DARK, 0.4)
        elif i == 5:                                                   # ---- new to retinal: the gentle start
            if not B_:
                card(im, (40, 110, 1040, 450))
                pill(im, "NEW TO RETINAL?", 540, 200, 92, AMBER_D)
                text(im, f"{A['brand']} Strength 1", 540, 345, 104, WHITE, 'bod:700-normal', 1.0)
                row(im, t, 5)
            else:
                hero(im, t, A, 290, 880, 820)
                card(im, (560, 300, 1040, 1300))
                text(im, "STEP UP", 800, 390, 92, AMBER, 'sans:Bold', 1.0)
                lit = int((t - SW[5]) / 0.25)
                for j, s_ in enumerate(("1", "3", "6", "10", "20", "24")):
                    x = 690 + (j % 2) * 220; y = 560 + (j // 2) * 230
                    ImageDraw.Draw(im, 'RGBA').rounded_rectangle((x - 90, y - 80, x + 90, y + 80), radius=24, fill=(AMBER if j <= lit else (64, 58, 54)) + (240,))
                    text(im, s_, x, y, 110, INK if j <= lit else WHITE, 'sans:Bold', 1.0)
        elif i == 6:                                                   # ---- used to it: the strong one
            if not B_:
                card(im, (40, 110, 1040, 560))
                pill(im, "USED TO IT?", 540, 200, 92, TEAL)
                text(im, f"{B['brand']} 0.2%", 540, 340, 100, WHITE, 'bod:700-normal', 1.0)
                text(im, "once a week at first", 540, 470, 96, AMBER, 'bod:700-normal', 1.0)
                row(im, t, 6)
            else:
                hero(im, t, B, 300, 880, 820)
                card(im, (560, 360, 1040, 1200))
                text(im, "1x", 800, 560, 200, AMBER, 'bod:700-normal', 1.0)
                text(im, "a week", 800, 760, 104, WHITE, 'bod:700-normal', 1.0)
                text(im, "at first", 800, 900, 104, WHITE, 'bod:700-normal', 1.0)
        else:                                                          # ---- YOUR TAKEAWAY (<= 3 s), 2 compositions
            tk = spec['takeaway']
            y0 = 90 if not B_ else 960
            K.glass(im, (40, y0, 1040, y0 + 725), 'cream', 1.0, 44)
            text(im, "YOUR TAKEAWAY", 90, y0 + 70, 92, TEAL, 'sans:Bold', 1.0, 1, 'l')
            for j, ln in enumerate(tk):
                text(im, ln, 90, y0 + 172 + j * 100, 96, INK, 'bod:700-normal', 1.0, 1, 'l')
            text(im, "Save this.", 90, y0 + 482, 92, AMBER_D, 'sans:SemiBold', on(t, a + 0.3), 1, 'l')
            text(im, "Comment a product,", 90, y0 + 577, 92, INK, 'sans:SemiBold', on(t, a + 0.5), 1, 'l')
            text(im, "we'll decode it.", 90, y0 + 667, 92, INK, 'sans:SemiBold', on(t, a + 0.5), 1, 'l')
            if not B_: row(im, t, 7, cy=1290)
            else: row_top(im, t, 7, cy=500)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
