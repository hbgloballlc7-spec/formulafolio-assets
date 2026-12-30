"""Layout DV-4 'broth decode' (La Mer part 4, V4b, built Dec 29 2026 for the 28-item gate, strategist review 2026-12-28
§1-§3): CLAIM open (line 1 of the luxury jar), both jars in a product row in EVERY frame, a frosted card per beat in the
top half (label lines counting up with a true header, the occlusive fact, the water line-number turn, the drugstore
active, the evidence grade on the brand's own ingredient), a fair two-beat verdict (Best for very dry skin / Best value)
and a <= 3 s cream takeaway card with the decode CTA. Beats: a card change, a pill, or a 2-camera cut on the photo at
least every ~1 s (kit/lib/motionaudit.py #27).

spec: photos {hook, lines, petro, water, olay, broth, verdict, takeaway}, a (luxury) / b (drugstore) {slug, brand,
product, price?}, b_tag, a_rows [[no, name, role, word-regex]], takeaway [lines], credit.
Sentences: S0 claim (line 1), S1 brands, S2 lines 2-4, S3 petrolatum study, S4 water line numbers, S5 drugstore active,
S6 brand ingredient evidence, S7 fair verdict, S8 takeaway."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)
ROLE = {'seal': ((214, 150, 70), "SEALS"), 'pull': ((96, 186, 196), ""), 'extract': ((190, 182, 170), "BROTH")}
ROW_Y, HT = 1110, 470


def fill(evs, a, b, gap=0.95):
    ev = sorted(set([a] + [e for e in evs if a <= e < b])); out = []
    for x, y in zip(ev, ev[1:] + [b]):
        out.append(x); n = int((y - x) / gap)
        for j in range(1, n + 1): out.append(x + (y - x) * j / (n + 1))
    return sorted(set(round(x, 3) for x in out))


def layout_DV4(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']
    s1, s2, s3, s4, s5, s6, s7, s8 = (S(i) for i in range(1, 9))
    W_ = tl.word
    t_pj = W_(r"petrol", 0.6, 1.0, before=s1)
    t_lm = W_(r"mer", s1, s1 + 0.3, before=s2)
    t_b = W_(r"olay", s1 + 0.6, s1 + 1.2, before=s2)
    t_broth = t_lm
    rows = spec['a_rows']
    t_rows = [s2 - 0.3] + [W_(r[3], s2 + 2.4 + 0.6 * j, s2 + 2.8 + 0.7 * j, before=s3) for j, r in enumerate(rows[1:])]
    t_sped = W_(r"sped|faster", s3 + 0.5, s3 + 1.2, before=s4)
    t_human = W_(r"human", t_sped + 0.6, t_sped + 1.4, before=s4)
    t_gB = W_(r"grade", t_human + 0.4, t_human + 1.0, before=s4)
    t_25 = W_(r"twenty|25", s4 + 0.6, s4 + 1.4, before=s5)
    t_one = W_(r"^one|^1", t_25 + 0.9, t_25 + 1.6, before=s5)
    t_nia = W_(r"niacin", s5 + 0.8, s5 + 1.4, before=s6)
    t_bar = W_(r"barrier", t_nia + 0.8, t_nia + 1.6, before=s6)
    t_brand = W_(r"brand", s6 + 0.8, s6 + 1.2, before=s7)
    t_gC = W_(r"grade", t_brand + 0.6, t_brand + 1.2, before=s7)
    t_rich = W_(r"rich", s7 + 0.8, s7 + 1.4, before=s8)
    t_rit = W_(r"ritual", t_rich + 0.6, t_rich + 1.2, before=s8)
    t_dry = W_(r"dry", t_rit + 0.6, t_rit + 1.4, before=s8)
    t_val = W_(r"value", t_dry + 1.0, t_dry + 1.8, before=s8)
    s8c = W_(r"find", s8 + 0.5, s8 + 0.8) - 0.1                       # takeaway card from 'find ...' (<= 3 s on screen)

    def sh(k, f, z, br=1.0): return Shot(ph[k], f, (f[0] + 0.02, f[1] - 0.01), z, z * 1.05, bright=br)
    CR = [[sh('hook', (0.5, 0.36), 1.08, 1.12), sh('hook', (0.62, 0.30), 1.8, 1.12), sh('hook', (0.45, 0.6), 1.5, 1.12)],
          [sh('lines', (0.45, 0.5), 1.05), sh('lines', (0.65, 0.4), 1.6), sh('lines', (0.3, 0.6), 1.35)],
          [sh('petro', (0.5, 0.45), 1.05), sh('petro', (0.62, 0.55), 1.6), sh('petro', (0.38, 0.35), 1.35)],
          [sh('water', (0.5, 0.5), 1.1), sh('water', (0.3, 0.4), 1.7), sh('water', (0.7, 0.65), 1.4)],
          [sh('olay', (0.62, 0.45), 1.35), sh('olay', (0.4, 0.6), 1.8), sh('olay', (0.75, 0.3), 1.15)],
          [sh('broth', (0.4, 0.55), 1.3), sh('broth', (0.6, 0.4), 1.75), sh('broth', (0.5, 0.65), 1.1)],
          [sh('verdict', (0.55, 0.40), 1.3, 1.12), sh('verdict', (0.4, 0.62), 1.7, 1.12), sh('verdict', (0.6, 0.3), 1.05, 1.12)],
          [sh('takeaway', (0.42, 0.5), 1.0), sh('takeaway', (0.6, 0.4), 1.4)]]
    cuts = [(0, s2), (s2, s3), (s3, s4), (s4, s5), (s5, s6), (s6, s7), (s7, s8c), (s8c, end)]
    EV = [[0.9, t_pj, t_lm, t_b], t_rows, [t_sped, t_human, t_gB], [t_25, t_one, t_one + 0.9], [t_nia, t_bar],
          [t_brand, t_gC], [t_rich, t_rit, t_dry, t_val], [s8c + 0.3, s8c + 0.6, s8c + 1.2, s8c + 1.8, s8c + 2.4]]
    BEATS = [fill(EV[i], a, b) for i, (a, b) in enumerate(cuts)]

    for t in [t_pj, s1, t_b, s2] + t_rows[1:] + [s3, t_sped, t_gB, s4, t_25, t_one, s5, t_nia, s6, t_gC, s7, t_dry, t_val, s8c]:
        tl.fx(t, 'tick', 0.6)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(t_25, 'slam', 0.6); tl.fx(t_dry, 'pop', 0.8); tl.fx(s8c + 0.1, 'ding', 0.6)

    def nbeat(i, t): return max(0, sum(1 for x in BEATS[i] if x <= t) - 1)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        im = K.base(CR[i][nbeat(i, t) % len(CR[i])], u, t, top=520, bot=380)
        if i + 1 < len(cuts) and t > b - 0.15:
            k = (t - (b - 0.15)) / 0.15
            im = Image.blend(im, K.base(CR[i + 1][0], 0.0, t, top=520, bot=380), inout(k))
        return im

    def row(im, t, cy=ROW_Y, aa=1.0, ab=1.0):
        i, _ = v4b.scenes_at(t, cuts); hot = nbeat(i, t) % 2
        K.tile(im, A, 290, cy, HT, t, -9, scale=1.07 if hot else 0.97, a=aa)
        K.tile(im, B, 790, cy, HT, t, -9, scale=0.97 if hot else 1.07, a=ab)

    def row0(im, t):                       # frame-0 hero row (Dec 30 r: products >= 1/3 of frame 0): tall, tight tiles
        hot = nbeat(0, t) % 2
        if spec.get('f0v2'):               # rescue 2026-12-30 §2.5: bigger jar tiles under a smaller hook card, pills on the tiles
            ra = K.tile(im, A, 274, 905, 800, t, -9, scale=1.02 if hot else 0.99, wmax=520, pad=0.02)
            rb = K.tile(im, B, 806, 905, 800, t, -9, scale=0.99 if hot else 1.02, wmax=520, pad=0.02)
            return ra, rb
        K.tile(im, A, 274, 1010, 650, t, -9, scale=1.02 if hot else 0.99, wmax=515, pad=0.05)
        K.tile(im, B, 806, 1010, 650, t, -9, scale=0.99 if hot else 1.02, wmax=515, pad=0.05)

    def pill_at(im, s, cx, cy, t, t0, bg, size=92):
        k = P(t, t0, 0.25)
        if k > 0: K.pill(im, s, cx, cy, int(size * (1 + 0.12 * math.sin(math.pi * clamp((t - t0) / 0.4))) if t - t0 < 0.4 else size), bg, WHITE, k, 'sans:Bold', 0.4)

    def card(im, y1, tone='dark', a=1.0): K.glass(im, (40, 110, 1040, y1), tone, a, 40)

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t); a, b = cuts[i]
        if i == 0:                                                     # ---- CLAIM + STAKE in frame 0
            if spec.get('f0v2'):
                card(im, 330)
                text(im, f"{A.get('price', '')} jar, line 3:", 540, 180, 96, WHITE, 'bod:700-normal', 1.0)
                text(im, "petroleum jelly.", 540, 282, 96, AMBER, 'bod:700-normal', 1.0)
                ra, rb = row0(im, t)
                if t < t_lm - 0.05:
                    if A.get('price'): K.pill(im, A['price'], 274, ra[1] + 75, 104, AMBER_D, WHITE, 1.0, 'bod:700-normal', 0.35)
                    K.pill(im, spec.get('b_tag', 'DRUGSTORE'), 795, rb[1] + 75, 92, TEAL, WHITE, 1.0, 'sans:Bold', 0.08)
                else: K.pill(im, f"{A['brand'].upper()} vs {B['brand'].upper()}", 540, max(ra[3], rb[3]) + 70, 92, OX, WHITE, 1.0, 'sans:Bold', 0.4)
                K.credit_footer(im, spec['credit']); return K.grain(im, t)
            card(im, 400)
            text(im, f"{A.get('price', '')} jar, line 3:", 540, 200, 112, WHITE, 'bod:700-normal', 1.0)
            text(im, "petroleum jelly.", 540, 325, 112, AMBER, 'bod:700-normal', 1.0)
            row0(im, t)
            if t < t_lm - 0.05:
                if A.get('price'): K.pill(im, A['price'], 265, 515, 104, AMBER_D, WHITE, 1.0, 'bod:700-normal', 0.35)
                K.pill(im, spec.get('b_tag', 'DRUGSTORE'), 765, 515, 92, TEAL, WHITE, 1.0, 'sans:Bold', 0.2)
            else: K.pill(im, f"{A['brand'].upper()} vs {B['brand'].upper()}", 540, 515, 92, OX, WHITE, 1.0, 'sans:Bold', 0.4)
        elif i == 1:                                                   # ---- lines 1-4, header counts up with the rows
            n = sum(1 for x in t_rows if t >= x - 0.1)
            card(im, 290 + 115 * n)
            text(im, f"{A['brand'].upper()} · " + ("LINE 1" if n <= 1 else f"LINES 1-{n}"), 90, 190, 92, TEAL_L, 'sans:Bold', 1.0, 1, 'l')
            for j, (no, name, role, _) in enumerate(rows):
                k = P(t, t_rows[j] - 0.1, 0.2)
                if k <= 0: continue
                y = 310 + 115 * j; col, lab = ROLE[role]
                text(im, f"{no}  {name}", 80, y, 92, WHITE, 'sans:SemiBold', k, 1, 'l')
                if role != 'extract' and lab: text(im, lab, 1015, y, 92, col, 'sans:Bold', k, 1, 'r')
            row(im, t)
        elif i == 2:                                                   # ---- petrolatum = petroleum jelly, barrier repair
            nr = 2 + (t >= t_sped - 0.1) + (t >= t_human - 0.1)
            card(im, 160 + 120 * nr)
            text(im, "Petrolatum", 90, 205, 120, AMBER, 'bod:700-normal', 1.0, 1, 'l')
            text(im, "= petroleum jelly", 90, 330, 96, WHITE, 'sans:SemiBold', 1.0, 1, 'l')
            text(im, "Barrier repair: faster", 90, 450, 92, (200, 232, 210), 'sans:SemiBold', P(t, t_sped - 0.1, 0.2), 1, 'l')
            text(im, "Human study, 1992", 90, 570, 92, (224, 214, 198), 'sans:SemiBold', P(t, t_human - 0.1, 0.2), 1, 'l')
            K.chip(im, 'B', 960, 205, 116, t, t_gB - 0.05)
            row(im, t)
        elif i == 3:                                                   # ---- TURN: the water line numbers
            card(im, 420 + 160 * (t >= t_one - 0.1) + 120 * (t >= t_one + 0.7), 'cream')
            text(im, "WATER IS LISTED", 90, 190, 92, TEAL, 'sans:Bold', 1.0, 1, 'l')
            k1 = P(t, t_25 - 0.1, 0.2); k2 = P(t, t_one - 0.1, 0.2)
            text(im, f"{A['brand']}: line 25", 90, 340, 124, INK, 'bod:700-normal', 1.0 if t >= min(t_25 - 0.1, a + 0.1) else 0.0, 1 + 0.06 * math.sin(math.pi * clamp((t - t_25) / 0.4)) if 0 < t - t_25 < 0.4 else 1, 'l')
            text(im, f"{B['brand']}: line 1", 90, 500, 124, TEAL, 'bod:700-normal', 1.0 if t >= t_one - 0.1 else 0.0, 1, 'l')
            pill_at(im, "ORDER = AMOUNT", 540, 625, t, t_one + 0.8, OX)
            row(im, t)
        elif i == 4:                                                   # ---- the drugstore active
            nr = 2 + (t >= t_bar - 0.1)
            card(im, 190 + 125 * nr)
            text(im, f"{B['brand'].upper()} · LINE 5", 90, 190, 92, TEAL_L, 'sans:Bold', 1.0, 1, 'l')
            text(im, "Niacinamide", 90, 330, 124, WHITE, 'bod:700-normal', P(t, min(t_nia, a + 0.3) - 0.1, 0.2), 1, 'l')
            text(im, "May help the barrier", 90, 455, 92, (200, 232, 210), 'sans:SemiBold', P(t, t_bar - 0.1, 0.2), 1, 'l')
            K.chip(im, 'B', 960, 190, 116, t, t_bar + 0.3)
            row(im, t, ab=1.0)
        elif i == 5:                                                   # ---- the broth's evidence
            card(im, 300 + 120 * (t >= t_brand - 0.1) + 160 * (t >= t_brand + 0.3))
            text(im, "The broth itself", 590, 200, 112, WHITE, 'bod:700-normal', 1.0)
            K.chip(im, 'C', 110, 200, 100, t, t_brand + 0.2)
            text(im, "Brand studies only", 540, 330, 96, AMBER, 'sans:SemiBold', P(t, t_brand - 0.1, 0.2))
            K.pill(im, "NO OUTSIDE TRIAL", 540, 470, 92, (40, 34, 30), WHITE, 1.0, 'sans:Bold', 0.25) if t >= t_brand + 0.3 else None
            row(im, t)
        elif i == 6:                                                   # ---- fair verdict: experience, then 2 picks
            if t < t_dry - 0.1:
                card(im, 520)
                K.pill(im, f"FAIR TO {A['brand'].upper()}", 540, 195, 92, AMBER_D, WHITE, 1.0, 'sans:Bold', 0.4)
                text(im, "Richer texture", 540, 330, 104, WHITE, 'bod:700-normal', 1.0)
                text(im, "and a ritual", 540, 445, 104, WHITE, 'bod:700-normal', P(t, t_rit - 0.15, 0.2))
            elif t < t_val - 0.1:
                card(im, 640)
                K.pill(im, "BEST: VERY DRY", 540, 195, 92, AMBER_D, WHITE, 1.0, 'sans:Bold', 0.4)
                text(im, A['brand'], 540, 335, 124, WHITE, 'bod:700-normal', 1.0)
                text(im, "4 sealers in lines 1-7", 540, 480, 92, AMBER, 'sans:SemiBold', 1.0)
            else:
                card(im, 640)
                K.pill(im, "BEST VALUE", 540, 195, 92, TEAL, WHITE, 1.0, 'sans:Bold', 0.4)
                text(im, B['brand'], 540, 335, 124, WHITE, 'bod:700-normal', 1.0)
                text(im, "Glycerin No. 2", 540, 470, 92, TEAL_L, 'sans:SemiBold', 1.0)
                text(im, "Niacinamide No. 5", 540, 575, 92, TEAL_L, 'sans:SemiBold', P(t, t_val + 0.3, 0.2))
            hotA = t_dry - 0.1 <= t < t_val - 0.1; hotB = t >= t_val - 0.1
            row(im, t)
        else:                                                          # ---- YOUR TAKEAWAY (<= 3 s) + decode CTA
            ka = 1.0
            K.glass(im, (40, 100, 1040, 960), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 90, 170, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 90, 280 + j * 105, 96, INK, 'bod:700-normal', 1.0, 1, 'l')
            yy = 280 + len(spec['takeaway']) * 105
            text(im, "Save this.", 90, yy + 10, 92, AMBER_D, 'sans:SemiBold', P(t, a + 0.3, 0.2), 1, 'l')
            text(im, "Comment a product,", 90, yy + 110, 92, INK, 'sans:SemiBold', 1.0 if t >= a + 0.3 else 0.0, 1, 'l')
            text(im, "we'll decode it.", 90, yy + 205, 92, INK, 'sans:SemiBold', 1.0 if t >= a + 0.3 else 0.0, 1, 'l')
            row(im, t, cy=ROW_Y + 160)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
