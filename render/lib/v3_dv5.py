"""Layout DV-5 'DNA decode' (V4b, built Jan 1 2027 for the 28-item gate + lean pipeline): prestige vs K-beauty salmon-DNA
duel. CLAIM open (both line numbers of the shared ingredient), both bottles in a product row in EVERY frame, a frosted
card per beat in the top half (each brand's numbered lines with a true total, the printed-% turn with the FDA <= 1% order
rule, the evidence split injected vs on-skin), a fair two-beat verdict (Fair to the prestige brand / Best value) and a
<= 3 s cream takeaway card with the decode CTA. No prices on screen (spec `a`/`b` carry none). Beats: a card change, a
pill, or a 2-camera cut on the photo at least every ~1 s (motionaudit #27).

spec: photos {hook, a_lines, b_lines, turn, evidence, verdict, takeaway}, a / b {slug, brand, product}, a_tag / b_tag,
a_rows / b_rows [[no, name, hot, word-regex]], a_total / b_total, takeaway [lines], credit.
Sentences: S0 claim, S1 brands, S2 A lines, S3 B lines, S4 turn (printed %), S5 evidence, S6 fair verdict, S7 takeaway."""
import math
from PIL import Image
import v4b
from v4b import Shot, P, inout, clamp, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE

OX = (150, 52, 62)
ROW_Y, HT = 1110, 470


def fill(evs, a, b, gap=0.95):
    ev = sorted(set([a] + [e for e in evs if a <= e < b])); out = []
    for x, y in zip(ev, ev[1:] + [b]):
        out.append(x); n = int((y - x) / gap)
        for j in range(1, n + 1): out.append(x + (y - x) * j / (n + 1))
    return sorted(set(round(x, 3) for x in out))


def layout_DV5(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']
    s1, s2, s3, s4, s5, s6, s7 = (S(i) for i in range(1, 8))
    W_ = tl.word
    t_a = W_(r"rodial", s1, s1 + 0.2, before=s2)
    t_b = W_(r"medicube", t_a + 0.4, t_a + 1.0, before=s2)
    t_both = W_(r"both", t_b + 0.4, t_b + 1.0, before=s2)
    ra, rb = spec['a_rows'], spec['b_rows']
    t_ra = [s2 - 0.05] + [W_(r[3], s2 + 0.5 + 0.6 * j, s2 + 0.8 + 0.7 * j, before=s3) for j, r in enumerate(ra[1:])]
    t_rb = [s3 - 0.05] + [W_(r[3], s3 + 0.4 + 0.5 * j, s3 + 0.7 + 0.6 * j, before=s4) for j, r in enumerate(rb[1:])]
    t_only = W_(r"only", s4, s4 + 0.3, before=s5)
    t_one = W_(r"^one|^1", t_only + 0.6, t_only + 1.2, before=s5)
    t_less = W_(r"less", t_one + 0.5, t_one + 1.2, before=s5)
    t_ord = W_(r"order", t_less + 0.2, t_less + 0.6, before=s5)
    t_inj = W_(r"inject", s5 + 0.5, s5 + 1.0, before=s6)
    t_skin = W_(r"skin", t_inj + 0.5, t_inj + 1.0, before=s6)
    t_mice = W_(r"mice", t_skin + 0.5, t_skin + 1.0, before=s6)
    t_gC = W_(r"grade", t_mice + 0.2, t_mice + 0.6, before=s6)
    t_oils = W_(r"oils", s6 + 0.6, s6 + 1.2, before=s7)
    t_dry = W_(r"dry", t_oils + 0.3, t_oils + 0.8, before=s7)
    t_val = W_(r"value", t_dry + 0.6, t_dry + 1.2, before=s7)
    t_nia = W_(r"niacin", t_val + 0.5, t_val + 1.0, before=s7)
    s7c = W_(r"buying", s7 + 0.6, s7 + 1.0) - 0.1                         # takeaway card from "find ..." (<= 3 s on screen)

    def sh(k, f, z, br=1.0): return Shot(ph[k], f, (f[0] + 0.02, f[1] - 0.01), z, z * 1.05, bright=br)
    CR = [[sh('hook', (0.5, 0.45), 1.05), sh('hook', (0.62, 0.35), 1.7), sh('hook', (0.4, 0.6), 1.4)],
          [sh('a_lines', (0.5, 0.5), 1.05), sh('a_lines', (0.3, 0.4), 1.6), sh('a_lines', (0.7, 0.6), 1.35)],
          [sh('b_lines', (0.55, 0.45), 1.1), sh('b_lines', (0.45, 0.5), 1.7), sh('b_lines', (0.6, 0.4), 1.4)],
          [sh('turn', (0.5, 0.5), 1.1), sh('turn', (0.45, 0.42), 1.7), sh('turn', (0.55, 0.6), 1.4)],
          [sh('evidence', (0.5, 0.35), 1.2), sh('evidence', (0.35, 0.65), 1.8), sh('evidence', (0.65, 0.5), 1.45)],
          [sh('verdict', (0.4, 0.5), 1.3), sh('verdict', (0.65, 0.4), 1.75), sh('verdict', (0.5, 0.65), 1.1)],
          [sh('takeaway', (0.6, 0.45), 1.15), sh('takeaway', (0.5, 0.5), 1.5)]]
    cuts = [(0, s2), (s2, s3), (s3, s4), (s4, s5), (s5, s6), (s6, s7c), (s7c, end)]
    EV = [[0.9, t_a, t_b, t_both], t_ra, t_rb, [t_only, t_one, t_less, t_ord], [t_inj, t_skin, t_mice, t_gC],
          [t_oils, t_dry, t_val, t_nia], [s7c + 0.3, s7c + 0.6, s7c + 1.2, s7c + 1.8, s7c + 2.4]]
    BEATS = [fill(EV[i], a, b) for i, (a, b) in enumerate(cuts)]

    for t in [0.9, t_a, t_b, s2] + t_ra[1:] + [s3] + t_rb[1:] + [s4, t_only, t_less, s5, t_inj, t_mice, s6, t_dry, t_val, t_nia, s7c]:
        tl.fx(t, 'tick', 0.6)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(t_one, 'slam', 0.6); tl.fx(t_val, 'pop', 0.8); tl.fx(s7c + 0.1, 'ding', 0.6)

    def nbeat(i, t): return max(0, sum(1 for x in BEATS[i] if x <= t) - 1)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        im = K.base(CR[i][nbeat(i, t) % len(CR[i])], u, t, top=520, bot=380)
        if i + 1 < len(cuts) and t > b - 0.15:
            k = (t - (b - 0.15)) / 0.15
            im = Image.blend(im, K.base(CR[i + 1][0], 0.0, t, top=520, bot=380), inout(k))
        return im

    def row(im, t, cy=ROW_Y, hot=None):
        i, _ = v4b.scenes_at(t, cuts); h = nbeat(i, t) % 2 if hot is None else hot
        K.tile(im, A, 290, cy, HT, t, -9, scale=1.07 if h == 1 else 0.97)
        K.tile(im, B, 790, cy, HT, t, -9, scale=0.97 if h == 1 else 1.07)

    def row0(im, t):                       # frame 0: tall, tight tiles (products >= 1/3 of frame 0)
        hot = nbeat(0, t) % 2
        ra_ = K.tile(im, A, 274, 905, 800, t, -9, scale=1.02 if hot else 0.99, wmax=520, pad=0.02)
        rb_ = K.tile(im, B, 806, 905, 800, t, -9, scale=0.99 if hot else 1.02, wmax=520, pad=0.02)
        return ra_, rb_

    def card(im, y1, tone='dark', a=1.0): K.glass(im, (40, 110, 1040, y1), tone, a, 40)

    def lines_card(im, t, P_, rows, times, total, col):
        n = sum(1 for x in times if t >= x - 0.1)
        card(im, 300 + 118 * n)
        text(im, P_['brand'], 90, 190, 96, col, 'sans:Bold', 1.0, 1, 'l')        # brand's own casing ('medicube')
        text(im, f"{total} lines", 990, 190, 92, (224, 214, 198), 'sans:Bold', 1.0, 1, 'r')
        for j, (no, name, hot, _) in enumerate(rows):
            k = P(t, times[j] - 0.1, 0.2)
            if k <= 0: continue
            y = 310 + 118 * j
            text(im, f"{no}", 80, y, 92, AMBER if hot else (224, 214, 198), 'sans:Bold', k, 1, 'l')
            text(im, name, 215, y, 92, AMBER if hot else WHITE, 'sans:SemiBold', k, 1, 'l')

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t); a, b = cuts[i]
        if i == 0:                                                     # ---- CLAIM in frame 0
            card(im, 330)
            text(im, "Salmon DNA:", 540, 180, 96, WHITE, 'bod:700-normal', 1.0)
            text(im, "line 9 vs line 8.", 540, 282, 96, AMBER, 'bod:700-normal', 1.0)
            r1, r2 = row0(im, t)
            if t < t_a - 0.05:
                K.pill(im, spec.get('a_tag', 'PRESTIGE'), 274, r1[1] + 75, 92, AMBER_D, WHITE, 1.0, 'sans:Bold', 0.3)
                K.pill(im, spec.get('b_tag', 'K-BEAUTY'), 806, r2[1] + 75, 92, TEAL, WHITE, 1.0, 'sans:Bold', 0.3)
            elif t < t_both - 0.1:
                K.pill(im, f"{A['brand'].upper()} vs {B['brand'].upper()}", 540, max(r1[3], r2[3]) + 70, 92, OX, WHITE, 1.0, 'sans:Bold', 0.4)
            else:
                K.pill(im, "BOTH: SODIUM DNA", 540, max(r1[3], r2[3]) + 70, 92, OX, WHITE, 1.0, 'sans:Bold', 0.4)
            K.credit_footer(im, spec['credit']); return K.grain(im, t)
        elif i == 1:                                                   # ---- A's numbered lines (true total)
            lines_card(im, t, A, ra, t_ra, spec['a_total'], AMBER)
            row(im, t, hot=1)
        elif i == 2:                                                   # ---- B's numbered lines
            lines_card(im, t, B, rb, t_rb, spec['b_total'], TEAL_L)
            row(im, t, hot=0)
        elif i == 3:                                                   # ---- TURN: only one prints the amount
            k1 = 1.0 if t >= min(t_one, a + 0.6) - 0.1 else 0.0
            card(im, 560 + 125 * (t >= t_less - 0.1), 'cream')
            text(im, "PRINTED DOSE", 90, 180, 92, TEAL, 'sans:Bold', 1.0, 1, 'l')
            pop = 1 + 0.08 * math.sin(math.pi * clamp((t - t_one) / 0.4)) if 0 < t - t_one < 0.4 else 1
            text(im, "1%", 90, 330, 200, INK, 'bod:700-normal', 1.0, pop, 'l')
            text(im, f"on {B['brand']}", 420, 330, 96, TEAL, 'sans:SemiBold', 1.0, 1, 'l')
            text(im, f"{A['brand']}: no %", 90, 480, 96, OX, 'sans:SemiBold', P(t, t_one + 0.3, 0.2), 1, 'l')
            if t >= t_less - 0.1:
                text(im, "At ≤1%: any order", 90, 605, 96, INK, 'sans:SemiBold', P(t, t_less - 0.1, 0.2), 1, 'l')
            row(im, t, hot=0 if t < t_less - 0.1 else None)
        elif i == 4:                                                   # ---- evidence split
            n1 = True; n2 = t >= t_mice - 0.1        # r1 fix: no empty research card
            card(im, 290 + 215 * n1 + 215 * n2)
            text(im, "THE RESEARCH", 90, 190, 92, TEAL_L, 'sans:Bold', 1.0, 1, 'l')
            if n1:
                k = 1.0
                text(im, "Human trials:", 90, 320, 92, WHITE, 'sans:SemiBold', k, 1, 'l')
                text(im, "mostly injected", 90, 425, 92, WHITE, 'sans:SemiBold', k, 1, 'l')
            if n2:
                k = P(t, t_mice - 0.1, 0.2)
                text(im, "Salmon, on skin:", 90, 535, 92, AMBER, 'sans:SemiBold', k, 1, 'l')
                text(im, "tested in mice", 90, 640, 92, AMBER, 'sans:SemiBold', k, 1, 'l')
                K.chip(im, 'C', 940, 640, 116, t, t_gC - 0.05)
            row(im, t)
        elif i == 5:                                                   # ---- fair verdict, then value
            if t < t_val - 0.1:
                card(im, 520 + 120 * (t >= t_oils + 0.35))
                K.pill(im, f"FAIR TO {A['brand'].upper()}", 540, 195, 92, AMBER_D, WHITE, 1.0, 'sans:Bold', 0.4)
                text(im, "9 plant oils", 540, 330, 112, WHITE, 'bod:700-normal', 1.0)
                if t >= t_oils + 0.35: text(im, "Best for dry skin", 540, 460, 104, AMBER, 'bod:700-normal', P(t, t_oils + 0.35, 0.2))
                row(im, t, hot=1)
            else:
                card(im, 640)
                K.pill(im, "BEST VALUE", 540, 195, 92, TEAL, WHITE, 1.0, 'sans:Bold', 0.4)
                text(im, B['brand'], 540, 335, 124, WHITE, 'bod:700-normal', 1.0)
                text(im, "Niacinamide No. 6", 540, 470, 92, TEAL_L, 'sans:SemiBold', 1.0)
                text(im, "+ 5 peptides", 540, 575, 92, TEAL_L, 'sans:SemiBold', P(t, t_nia + 0.4, 0.2))
                row(im, t, hot=0)
        else:                                                          # ---- YOUR TAKEAWAY (<= 3 s) + decode CTA
            K.glass(im, (40, 100, 1040, 960), 'cream', 1.0, 44)
            text(im, "YOUR TAKEAWAY", 90, 170, 92, TEAL, 'sans:Bold', 1.0, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 90, 280 + j * 105, 96, INK, 'bod:700-normal', 1.0, 1, 'l')
            yy = 280 + len(spec['takeaway']) * 105
            text(im, "Save this.", 90, yy + 10, 92, AMBER_D, 'sans:SemiBold', P(t, a + 0.3, 0.2), 1, 'l')
            text(im, "Comment a product,", 90, yy + 110, 92, INK, 'sans:SemiBold', 1.0 if t >= a + 0.3 else 0.0, 1, 'l')
            text(im, "we'll decode it.", 90, yy + 205, 92, INK, 'sans:SemiBold', 1.0 if t >= a + 0.3 else 0.0, 1, 'l')
            row(im, t, cy=ROW_Y + 160)
            K.pill(im, "NO %", 290, 1675, 92, OX, WHITE, 1.0, 'sans:Bold', 0.3)      # r1 fix #9: the number on the end card
            K.pill(im, "PRINTS 1%", 790, 1675, 92, TEAL, WHITE, 1.0, 'sans:Bold', 0.3)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
