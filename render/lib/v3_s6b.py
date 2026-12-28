"""Layout S6B 'Ingredient myths in 20 seconds', V4b real-photo look (directive 2026-12-28 V4 §2 S6 + V4b §7): the myth
as a question over a real face photo with the two highest-% bottles on white tiles, the lineup with stated % and price,
the studied-dose gauge on cream glass over a real macro skin photo (the TURN: no trial of the high % vs the studied %),
'20% vs 5%: not proven better (or worse)' + the bottle that states a studied dose, and the cream YOUR TAKEAWAY card.

spec: photos {hook, lineup, gauge, truth, takeaway}, a/b/c {slug, brand, pct, price}, takeaway [lines], credit.
Sentences: hook question, lineup, studied range + no trial, truth + in-range bottle, takeaway."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)


def layout_S6B(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B, C = spec['a'], spec['b'], spec['c']
    s1, s2, s3, s4 = (S(i) for i in range(1, 5))
    t_nat = tl.word(r"naturium", s1, s1 + 0.6, before=s2)
    t_pc0 = tl.word(r"paula", 1.0, 1.6, before=s1); t_to0 = tl.word(r"ordinary", t_pc0 + 0.5, t_pc0 + 1.6, before=s1)
    t_tri = tl.word(r"trial", s2 + 1.2, s2 + 2.6, before=s3)
    t_ord = tl.word(r"ordinary", s3 + 0.8, s3 + 1.8, before=s4)
    t_pm = t_ord + 0.9

    hook = Shot(ph['hook'], (0.5, 0.42), (0.5, 0.38), 1.10, 1.16)
    line = Shot(ph['lineup'], (0.38, 0.62), (0.42, 0.58), 1.6, 1.5)
    gau = Shot(ph['gauge'], (0.5, 0.45), (0.5, 0.55), 1.12, 1.04)
    tru = Shot(ph['truth'], (0.62, 0.5), (0.58, 0.5), 1.0, 1.05)
    take = Shot(ph['takeaway'], (0.42, 0.45), (0.46, 0.45), 1.0, 1.05, bright=1.25)
    cuts = [(0, s1), (s1, s2), (s2, s3), (s3, s4), (s4, end)]
    shots = [hook, line, gau, tru, take]

    for t in (s1, t_nat, s2, t_tri, s3, t_ord, s4): tl.fx(t, 'tick', 0.6)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(t_tri + 0.1, 'slam', 0.6); tl.fx(s4 + 0.2, 'ding', 0.6)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        im = K.base(shots[i], u, t, top=620, bot=640)
        if i + 1 < len(cuts) and t > b - 0.25:
            k = (t - (b - 0.25)) / 0.25
            im = Image.blend(K.base(shots[i], u, t, top=620, bot=640, extra=1 + 0.10 * inout(k)),
                             K.base(shots[i + 1], 0.0, t, top=620, bot=640), inout(k))
        return im

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                     # ---- hook: the myth as a question
            K.headline(im, f"{A['pct']} isn't proven", 200, t, -1, 116)
            K.headline(im, f"better than {C['pct']}.", 335, t, -1, 116)
            mk = P(t, 0.55, 0.3)
            K.pill(im, "MYTH CHECK", 540, 505, int(92 * (0.7 + 0.3 * back(mk))), OX, WHITE, mk, 'sans:Bold', 0.4)
            if t < t_to0 - 0.1: K.ring(im, 280, 990, 200, 250, t, t_pc0 - 0.1, d=0.5, double=False, pulse=True, col=AMBER)
            else: K.ring(im, 800, 990, 200, 250, t, t_to0 - 0.1, d=0.5, double=False, pulse=True, col=TEAL_L)
            hA = P(t, t_pc0 - 0.1, 0.25) * (1 - P(t, t_to0 - 0.1, 0.25)); hC = P(t, t_to0 - 0.1, 0.25)
            K.tile(im, A, 280, 1135, 500, t, -9, scale=1 + 0.07 * hA, a=1 - 0.2 * hC)
            K.tile(im, C, 800, 1135, 500, t, -9, scale=1 + 0.07 * hC, a=1 - 0.2 * hA)
            K.pill(im, A['pct'], 280, 700, 110, INK, WHITE, 1, 'bod:700-normal', 0.4)
            K.pill(im, C['pct'], 800, 700, 110, TEAL, WHITE, 1, 'bod:700-normal', 0.4)
        elif i == 1:                                                   # ---- the lineup: stated % + price
            a, b = cuts[1]
            K.headline(im, "On the shelf:", 200, t, a, 130)
            for j, (p, t0, x) in enumerate(((A, a, 190), (B, t_nat - 0.1, 540), (C, a + 0.25, 890))):
                K.tile(im, p, x, 880, 420, t, t0, bsize=50)
                pa = P(t, t0 + 0.15, 0.3)
                K.pill(im, p['pct'], x, 470, 100, OX if j < 2 else TEAL, WHITE, pa, 'bod:700-normal', 0.35)
                if p.get('price_ok', True): text(im, p['price'], x, 1240 + 60, 92, WHITE, 'sans:Bold', pa)
        elif i == 2:                                                   # ---- TURN: studied 2-5 % vs no trial of 20 vs 5
            a, b = cuts[2]
            ca = P(t, a, 0.35)
            K.glass(im, (60, 140, 1020, 960), 'cream', ca, 44)
            text(im, "MOST STUDIES:", 110, 220, 92, TEAL, 'sans:Bold', ca, 1, 'l')
            text(im, "2–5%", 110, 360, 190, INK, 'bod:700-normal', ca, 0.9 + 0.1 * ease(ca), 'l')
            gk = P(t, a + 0.55, 0.15)
            X = K.gauge(im, 120, 960, 530, 2, 5, 20, t, a, ca, 34) if gk >= 1 else (lambda v: 120 + 840 * v / 20)
            if gk < 1:
                ImageDraw.Draw(im, 'RGBA').rounded_rectangle((120, 513, 960, 547), radius=17, fill=(218, 208, 192, int(255 * ca)))
            text(im, "5%", X(5), 620, 92, (90, 84, 76), 'sans:SemiBold', gk * ca)
            d = ImageDraw.Draw(im, 'RGBA')
            for j, (v, lab) in enumerate(((12, "12%"), (20, "20%"))):
                tk = P(t, a + 1.15 + 0.55 * j, 0.2)
                if tk > 0:
                    d.line([(X(v) - 3, 490), (X(v) - 3, 570)], fill=OX + (int(255 * tk),), width=8)
                    text(im, lab, X(v), 620, 92, OX, 'sans:SemiBold', tk, 1, 'r' if v == 20 else 'c')
            nk = P(t, t_tri - 0.1, 0.35)
            if nk > 0:
                text(im, "20% vs 5%:", 110, 755, 120, INK, 'bod:700-normal', nk, 1, 'l')
                text(im, "no trial found", 110, 885, 120, OX, 'bod:700-normal', nk, 1, 'l')
            K.tile(im, A, 200, 1215, 330, t, a - 0.6)
            K.tile(im, B, 540, 1215, 330, t, a - 0.6)
            K.tile(im, C, 880, 1215, 330, t, a - 0.6)
        elif i == 3:                                                   # ---- truth: 20% vs 5%, + the bottle that states a studied dose
            a, b = cuts[3]
            K.headline(im, "20% vs 5%:", 190, t, a, 120)
            K.headline(im, "not proven better", 320, t, a + 0.9, 104, color=(250, 226, 190))
            K.headline(im, "(or worse).", 440, t, a + 1.7, 104, color=(250, 226, 190))
            hot = P(t, t_ord - 0.15, 0.3); push = P(t, t_ord + 1.3, 0.4)
            K.tile(im, A, 290, 870, 430, t, a - 0.6, a=1.0 - 0.15 * hot)
            K.tile(im, C, 790 - 60 * push, 870, 430, t, a - 0.6, scale=1 + 0.06 * hot + 0.1 * push)
            K.ring(im, 790 - 60 * push, 770 - 20 * push, 195 + 20 * push, 210 + 22 * push, t, t_ord - 0.15, d=0.5, double=False, pulse=True, col=TEAL_L)
            ka = P(t, t_ord - 0.1, 0.35)
            K.glass(im, (90, 1260, 990, 1460), 'dark', ka, 40)
            if t < t_pm:
                text(im, f"{C['pct']} · {C['price']}", 540, 1320, 100, WHITE, 'bod:700-normal', ka)
                text(im, "a studied dose", 540, 1410, 92, AMBER, 'sans:SemiBold', ka)
            else:                                       # verified: $59 / 20 ml = $2.95, $14 / 100 ml = $0.14 (V4b §9)
                pk = P(t, t_pm, 0.3)
                text(im, f"{C['pct']}: $0.14 per ml", 540, 1315, 92, AMBER, 'sans:SemiBold', pk)
                text(im, f"{A['pct']}: $2.95 per ml", 540, 1410, 92, WHITE, 'sans:SemiBold', pk)
        else:                                                          # ---- YOUR TAKEAWAY
            a, b = cuts[4]
            ka = P(t, a, 0.4)
            K.glass(im, (60, 120, 1020, 1030), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 110, 215, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 110, 345 + j * 122, 108, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
            text(im, "Studied: 2–5%", 110, 725, 100, TEAL, 'bod:700-normal', P(t, a + 0.3, 0.3), 1, 'l')
            text(im, "Save this.", 110, 860, 92, AMBER_D, 'sans:SemiBold', P(t, a + 1.0, 0.3), 1, 'l')
            text(im, "Which % is yours?", 110, 955, 92, INK, 'sans:SemiBold', P(t, a + 1.7, 0.25), 1, 'l')
            beat = int((t - a - 0.9) / 0.8) if t > a + 0.9 else -1         # end card keeps moving: the in-range 5% bottle pulses
            for j, (p, x) in enumerate(((A, 200), (B, 540), (C, 880))):
                K.tile(im, p, x, 1285, 270, t, a - 0.6, a=0.85 if (j < 2 and beat >= 0) else 1.0,
                       scale=(1.08 if beat % 2 == 0 else 1.0) if (j == 2 and beat >= 0) else 1.0)
            if beat >= 0:
                K.ring(im, 880, 1200, 118 + 8 * (beat % 2), 122 + 8 * (beat % 2), t, a + 0.9, d=0.35, double=beat % 2 == 1, pulse=False, col=TEAL_L)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
