"""Layout R1V 'Want brighter skin?' (V4b result-first R1 grammar, variant R1-2, vitamin C; directive 2026-12-28-v4b §8/§11).

Differs from R1-1 (niacinamide): the vitamin C overlay is a light/brightness SWEEP across a real skin crop (dull -> bright,
labelled ILLUSTRATION), the turn is about the FORM (L-ascorbic acid vs derivatives, lab grade C) before the dose gauge,
the proof scene carries a 'B = some human data' key, and the takeaway card bookends on the hook face.

Scenes (real Pexels photos, Ken Burns, match-cut dissolves): 0 hook (result face, ring, both packshots + prices + 'same 3
actives'), 1 molecule + top-layer depth slice on a freckled skin macro, 2 brightness sweep + mechanism callouts, 3 THE FORM
MATTERS (lab test rows, grade C), 4 dose gauge (trials 5-15 %, uptake peak 20 %), 5 proof grades, 6 best formula,
7 best value, 8 YOUR TAKEAWAY.

spec: photos {hook, macro, sweep, form, dose, apply, formula, value}, hook_focus, molecule, a/b {slug, brand, price, product},
takeaway [lines], credit. Sentences S0..S11 as in work/v3/v4b_r1v_vitc.json."""
import json, math
import numpy as np
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, W, H, TEAL, TEAL_L, AMBER, AMBER_D, INK, WHITE

RED = (166, 50, 44)


def _mol(path):
    d = json.load(open(path)); return d['atoms'], d.get('bonds', [])


def layout_R1V(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']
    s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11 = (S(i) for i in range(1, 12))
    t_sk = min(0.7, tl.word(r"skinceut", 0.3, s1, before=s2))
    t_tl = tl.word(r"timeless", t_sk + 0.3, t_sk + 1.6, before=s2)
    t_same = tl.word(r"^same", t_tl + 0.3, t_tl + 1.4, before=s2)
    t_pig = tl.word(r"pigment", s3 + 0.8, s3 + 2.6, before=s4)
    t_slow = tl.word(r"^slow", s3 + 0.6, t_pig - 0.4, before=s4)
    t_deriv = tl.word(r"derivative", s4 + 1.0, s4 + 2.4, before=s5)
    t_peak = tl.word(r"^uptake", s6 + 0.8, s6 + 2.2, before=s7)
    t_hum = tl.word(r"^human", s9 + 1.0, s9 + 2.6, before=s10)
    t_nost = tl.word(r"^but$|^no$", s10 + 1.2, s10 + 2.4, before=s11)

    hook = Shot(ph['hook'], tuple(spec.get('hook_focus', (0.5, 0.45))), (0.5, 0.42), 1.0, 1.05, bright=1.08)
    hook2 = Shot(ph['hook'], (0.36, 0.42), (0.38, 0.42), 2.2, 2.3, bright=1.08)
    macro = Shot(ph['macro'], (0.45, 0.5), (0.5, 0.48), 1.12, 1.05)
    sweep = Shot(ph['sweep'], (0.5, 0.45), (0.48, 0.42), 1.04, 1.09)
    form = Shot(ph['form'], (0.5, 0.5), (0.5, 0.46), 1.0, 1.05, bright=0.72)
    dose = Shot(ph['dose'], (0.55, 0.5), (0.5, 0.5), 1.06, 1.01, bright=0.85)
    apply_ = Shot(ph['apply'], (0.40, 0.45), (0.44, 0.42), 1.08, 1.14)
    formula = Shot(ph['formula'], (0.5, 0.4), (0.5, 0.36), 1.0, 1.05)
    value = Shot(ph['value'], (0.5, 0.45), (0.5, 0.5), 1.06, 1.01)
    take = Shot(ph['hook'], (0.5, 0.55), (0.5, 0.5), 1.15, 1.08, bright=1.0)
    cuts = [(0, s2), (s2, s3), (s3, s4), (s4, s6), (s6, s7), (s7, s9), (s9, s10), (s10, s11), (s11, end)]
    shots = [hook, macro, sweep, form, dose, apply_, formula, value, take]
    at, bonds = _mol(spec['molecule'])

    for t in (s1, t_sk, t_tl, t_same, s2, s3, t_slow, t_pig, s4, s5, t_deriv, s6, t_peak, s7, s8, s9, t_hum, s10, t_nost, s11):
        tl.fx(t, 'tick', 0.6)
    for t in (s2, s3, s4, s6, s7, s9, s10, s11): tl.fx(t - 0.12, 'whoosh', 0.7)
    tl.fx(s4 + 0.1, 'slam', 0.6); tl.fx(s9 + 0.1, 'pop', 0.8); tl.fx(s11 + 0.2, 'ding', 0.6)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        if i == 0 and t_sk + 0.5 <= t < t_tl - 0.05:                 # hook beat 2: cut in tight on the sunlit cheek
            return K.base(hook2, clamp((t - t_sk) / 2.0), t, top=620, bot=640)
        if i == 0 and t_tl - 0.05 <= t < t_same - 0.05:              # hook beat 3: back out, pushed in
            return K.base(hook, 1.0, t, top=620, bot=640, extra=1.12)
        im = K.base(shots[i], u, t, top=620, bot=640)
        if i + 1 < len(cuts) and t > b - 0.3:                   # match cut: push in + dissolve into the next photo
            k = (t - (b - 0.3)) / 0.3
            im2 = K.base(shots[i + 1], 0.0, t, top=620, bot=640)
            im = K.base(shots[i], u, t, top=620, bot=640, extra=1 + 0.10 * inout(k))
            im = Image.blend(im, im2, inout(k))
        return im

    def molecule(im, x0, y0, sz, a):
        xs = [p['x'] for p in at]; ys = [p['y'] for p in at]
        mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; sc = sz * 0.8 / max(max(xs) - min(xs), max(ys) - min(ys))
        pt = lambda p: (x0 + sz / 2 + (p['x'] - mx) * sc, y0 + sz / 2 - (p['y'] - my) * sc)
        d = ImageDraw.Draw(im, 'RGBA')
        for bd in bonds:
            p0, p1 = pt(at[bd['a']]), pt(at[bd['b']])
            d.line([p0, p1], fill=(252, 246, 236, int(230 * a)), width=5)
            if bd.get('order', 1) == 2:
                dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * 9, dx / L * 9
                d.line([(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny)], fill=(252, 246, 236, int(160 * a)), width=3)
        for p in at:
            if p['el'] == 'O':
                x, y = pt(p); r = 12; d.ellipse((x - r, y - r, x + r, y + r), fill=AMBER + (int(255 * a),))

    def price_tag(im, s, cx, cy, hot, a=1.0):
        sc = 1 + 0.12 * math.sin(math.pi * clamp(hot / 0.5)) if 0 < hot < 0.5 else 1
        K.pill(im, s, cx, cy, int(120 * sc), INK, WHITE, a, 'bod:700-normal', 0.35)

    def brighten(im, x0, k):
        """vitamin C overlay: a warm light sweep. Left of the sweep line = the photo dulled (grey, flat); right = brightened."""
        arr = np.asarray(im.convert('RGB')).astype(np.float32)
        lum = arr @ np.array([0.299, 0.587, 0.114], np.float32)
        dull = lum[..., None] * 0.55 + arr * 0.45; dull = dull * 0.86 + 6
        bright = np.clip((arr - 128) * 1.06 + 128 + 22, 0, 255) * np.array([1.03, 1.0, 0.95], np.float32)
        xx = np.arange(W, dtype=np.float32)[None, :, None]
        m = np.clip((xx - x0) / 90.0 + 0.5, 0, 1)                 # soft edge at the sweep line
        out = dull * (1 - m) + bright * m if k > 0 else dull
        out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
        if 0 < k < 1:                                              # light band riding the sweep line
            K.glow(out, x0, 760, 260, 0.8); K.glow(out, x0, 1150, 260, 0.6)
            ImageDraw.Draw(out, 'RGBA').line([(x0, 420), (x0, 1420)], fill=(255, 240, 210, 200), width=4)
        return out

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                     # ---- hook: result + stake + both bottles (>= 450 px)
            K.headline(im, "Want brighter", 150, t, -1, 120)
            K.headline(im, "skin?", 270, t, -1, 120)
            K.glass(im, (20, 345, 1060, 485), 'dark', 1.0, 36)
            text(im, "6.6x per ml. Worth it?", 540, 415, 96, AMBER, 'bod:700-normal', 1.0)
            hotA = t_sk - 0.05 <= t < t_tl - 0.05; hotB = t_tl - 0.05 <= t < t_same - 0.05
            sA = 1 + 0.07 * P(t, t_sk - 0.05, 0.25) * (1 - P(t, t_tl - 0.05, 0.25))
            sB = 1 + 0.07 * P(t, t_tl - 0.05, 0.25) * (1 - P(t, t_same - 0.05, 0.25))
            if t < t_same - 0.05:
                K.ring(im, 540, 600, 190, 90, t, 0.0, d=0.9)
                K.tile(im, A, 275, 1080, 470, t, -9, a=0.75 if hotB else 1.0, scale=sA, wmax=500)
                K.tile(im, B, 805, 1080, 470, t, -9, a=0.75 if hotA else 1.0, scale=sB, wmax=500)
                price_tag(im, A['price'], 275, 790, t - t_sk)
                price_tag(im, B['price'], 805, 790, t - t_tl)
                K.pill(im, "vs", 540, 1100, 92, (40, 34, 30), WHITE, 1.0, 'sans:Bold', 0.45)
            else:                                                      # hook beat 3: the 3 shared actives on a glass card
                ka = P(t, t_same - 0.05, 0.3)
                K.glass(im, (60, 470, 1020, 760), 'cream', ka, 40)
                text(im, "BOTH LIST", 540, 535, 92, TEAL, 'sans:Bold', ka)
                text(im, "C + E + ferulic", 540, 665, 110, INK, 'bod:700-normal', ka)
                K.tile(im, A, 275, 1110, 420, t, t_same - 0.1, wmax=480)
                K.tile(im, B, 805, 1110, 420, t, t_same, wmax=480)
        elif i == 1:                                                   # ---- what it is: molecule + top layer on real skin
            a, b = cuts[1]
            K.headline(im, "Vitamin C", 215, t, a, 132, x=330, anchor='l')
            ma = P(t, a + 0.15, 0.4)
            K.glass(im, (60, 110, 290, 340), 'dark', ma, 32); molecule(im, 70, 120, 210, ma)
            text(im, "= L-ascorbic acid", 80, 420, 92, AMBER, 'sans:SemiBold', P(t, a + 0.5, 0.35), 1, 'l')
            ys, yb = 560, 660; k = P(t, a + 0.6, 0.6)
            if k > 0:
                ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
                d.rectangle((0, ys, int(W * k), yb), fill=AMBER + (60,))
                d.line([(0, ys), (W * k, ys)], fill=(252, 246, 236, 220), width=3); d.line([(0, yb), (W * k, yb)], fill=(252, 246, 236, 150), width=2)
                im.alpha_composite(ov)
            pk = clamp((t - a - 0.9) / 0.9)
            if pk > 0:
                py = 470 + (610 - 470) * inout(pk); K.glow(im, 760, py, 70, 1.0)
                ImageDraw.Draw(im, 'RGBA').ellipse((748, py - 12, 772, py + 12), fill=(255, 240, 210, 255))
            ca = P(t, a + 1.1, 0.35)
            K.glass(im, (50, 700, 760, 820), 'dark', ca, 36)
            text(im, "Top layer of skin", 80, 760, 92, WHITE, 'sans:SemiBold', ca, 1, 'l')
            K.line(im, (420, 700), (420, 665), t, a + 1.3, 0.25, ca)
            pz = 1 + 0.08 * P(t, a + 2.0, 0.4)                        # second beat: bottles push in
            K.tile(im, A, 275, 1130, 380, t, a - 0.6, wmax=440, scale=pz)
            K.tile(im, B, 805, 1130, 380, t, a - 0.4, wmax=440, scale=pz)
        elif i == 2:                                                   # ---- vitamin C overlay: the brightness sweep
            a, b = cuts[2]
            k = clamp((t - a - 0.3) / max(0.6, (b - a) - 0.9))
            x0 = -60 + (W + 120) * inout(k)
            im = brighten(im, x0, k)
            c1 = P(t, a + 0.25, 0.35)
            K.glass(im, (50, 110, 1030, 350), 'dark', c1, 36)
            text(im, "Mops up free", 90, 175, 92, WHITE, 'sans:SemiBold', c1, 1, 'l')
            text(im, "radicals from sun", 90, 282, 92, AMBER, 'sans:SemiBold', c1, 1, 'l')
            c2 = P(t, t_slow - 0.1, 0.35)
            K.glass(im, (50, 390, 1030, 630), 'dark', c2, 36)
            text(im, "May slow new", 90, 455, 92, WHITE, 'sans:SemiBold', c2, 1, 'l')
            text(im, "pigment", 90, 562, 92, AMBER, 'sans:SemiBold', c2, 1, 'l')
            K.pill(im, "ILLUSTRATION", 540, 720, 92, (40, 34, 30), WHITE, 1.0, 'sans:Bold', 0.4)
            K.tile(im, A, 275, 1130, 380, t, a - 0.6, wmax=440)
            K.tile(im, B, 805, 1130, 380, t, a - 0.4, wmax=440)
        elif i == 3:                                                   # ---- TURN: derivatives didn't raise it (lab, grade C)
            a, b = cuts[3]
            K.headline(im, "The form matters.", 190, t, a - 0.2, 120)
            ca = P(t, t_deriv - 0.1, 0.3)
            K.glass(im, (50, 290, 1030, 680 + (260 if t >= s5 - 0.1 else 0)), 'cream', P(t, a + 0.2, 0.3), 44)
            ha = P(t, a + 0.2, 0.3)
            text(im, "LAB TEST", 100, 360, 92, TEAL, 'sans:Bold', ha, 1, 'l')
            K.chip(im, 'C', 950, 360, 100, t, a + 0.3)
            text(im, "Derivatives:", 100, 500, 110, INK, 'bod:700-normal', P(t, a + 0.4, 0.3), 1, 'l')
            ns = 1 + 0.12 * math.sin(math.pi * clamp((t - t_deriv) / 0.5)) if t_deriv < t < t_deriv + 0.5 else 1
            K.pill(im, "NO RISE", 300, 625, int(110 * ns), RED, WHITE, ca, 'sans:Bold', 0.35)
            ga = P(t, s5 - 0.1, 0.3)
            text(im, "L-ascorbic acid:", 100, 750, 100, INK, 'bod:700-normal', ga, 1, 'l')
            K.pill(im, "GOT IN", 862, 860, 92, (36, 112, 72), WHITE, ga, "sans:Bold", 0.25)
            if t >= s5 - 0.1: text(im, "Pinnell 2001", 100, 860, 92, (96, 88, 80), 'sans:SemiBold', 1.0, 1, 'l')
            elif t < t_deriv - 0.1: text(im, "Pinnell 2001", 1000, 625, 92, (96, 88, 80), 'sans:SemiBold', P(t, a + 0.4, 0.3), 1, 'r')
            K.tile(im, A, 275, 1210, 300, t, a + 0.3, wmax=400)
            K.tile(im, B, 805, 1210, 300, t, a + 0.45, wmax=400)
        elif i == 4:                                                   # ---- the dose (cream gauge)
            a, b = cuts[4]
            ca = P(t, a, 0.35)
            K.glass(im, (60, 130, 1020, 880), 'cream', ca, 44)
            text(im, "TRIALS USED", 110, 220, 92, TEAL, 'sans:Bold', ca, 1, 'l')
            text(im, "5–15%", 110, 370, 200, INK, 'bod:700-normal', ca, 0.9 + 0.1 * ease(ca), 'l')
            X = K.gauge(im, 120, 960, 560, 5, 15, 25, t, a + 0.3, ca, 34)
            for v, lab in ((0, "0%"), (15, "15%")):
                text(im, lab, X(v), 650, 92, (90, 84, 76), 'sans:SemiBold', ca, 1, 'c' if v == 15 else 'l')
            pk = P(t, t_peak - 0.05, 0.35)
            if pk > 0:
                dd = ImageDraw.Draw(im, 'RGBA'); dd.line([(X(20), 510), (X(20), 610)], fill=AMBER_D + (int(255 * pk),), width=10)
                text(im, "Uptake peak: 20%", 110, 760, 96, AMBER_D, 'bod:700-normal', pk, 1, 'l')
                text(im, "(lab)", 1000, 760, 92, (110, 100, 90), 'sans:SemiBold', pk, 1, 'r')
            K.tile(im, A, 275, 1180, 360, t, a + 0.35, wmax=440)
            K.tile(im, B, 805, 1180, 360, t, a + 0.55, wmax=440)
            K.pill(im, "15%", 275, 945, 92, TEAL, WHITE, P(t, a + 0.8, 0.3), 'sans:Bold', 0.35)
            K.pill(im, "20%", 805, 945, 92, AMBER_D, WHITE, P(t, a + 1.0, 0.3), 'sans:Bold', 0.35)
        elif i == 5:                                                   # ---- the proof: grades over a real application photo
            a, b = cuts[5]
            rows = [('B', "Sun damage", "3 trials · 5–10%", s7), ('B', "Dark spots", "1 trial · 16 people", s8)]
            ga = P(t, a + 0.1, 0.35)
            nrow = max(1, sum(1 for r in rows if t >= r[3] - 0.05)); cb = 340 + 250 * nrow + 120
            K.glass(im, (50, 130, 1030, cb), 'dark', ga, 44)
            text(im, "THE PROOF", 100, 195, 92, TEAL_L, 'sans:Bold', ga, 1, 'l')
            for j, (g, h1, h2, t0) in enumerate(rows):
                if t < t0 - 0.05: continue
                y = 345 + 250 * j
                K.chip(im, g, 150, y + 10, 104, t, t0)
                text(im, h1, 230, y, 96, WHITE, 'bod:700-normal', P(t, t0, 0.35), 1, 'l')
                text(im, h2, 100, y + 105, 92, AMBER, 'sans:SemiBold', P(t, t0 + 0.4, 0.35), 1, 'l')
            text(im, "B: some human data", 80, cb - 75, 92, (200, 232, 210), 'sans:SemiBold', P(t, a + 1.4, 0.3), 1, 'l')
            K.tile(im, A, 275, 1180, 340, t, a - 0.6, wmax=420)
            K.tile(im, B, 805, 1180, 340, t, a - 0.6, wmax=420)
        elif i == 6:                                                   # ---- best formula
            a, b = cuts[6]
            K.headline(im, "Tested on skin:", 200, t, a - 0.3, 132)
            K.pill(im, "BEST FORMULA", 540, 370, 92, AMBER_D, WHITE, P(t, a + 0.15, 0.3), 'sans:Bold', 0.4)
            K.tile(im, A, 540, 760, 500, t, a - 0.6)
            ka = P(t, a + 0.9, 0.35)
            K.glass(im, (40, 1100, 1040, 1440), 'dark', ka, 40)
            text(im, "15% C + E + ferulic", 540, 1170, 92, AMBER, 'sans:SemiBold', ka)
            text(im, "Murray 2008: tested", 540, 1270, 92, WHITE, 'sans:SemiBold', P(t, t_hum - 0.1, 0.3))
            text(im, "on human skin vs UV", 540, 1370, 92, (224, 214, 198), 'sans:Medium', P(t, t_hum - 0.1, 0.3))
            K.chip(im, 'B', 985, 1100, 100, t, t_hum)
        elif i == 7:                                                   # ---- best value
            a, b = cuts[7]
            K.headline(im, "Same 3 actives:", 200, t, a - 0.3, 132)
            K.pill(im, "BEST VALUE", 540, 370, 92, TEAL, WHITE, P(t, a + 0.1, 0.3), 'sans:Bold', 0.5)
            K.tile(im, B, 540, 790, 520, t, a - 0.6)
            ka = P(t, a + 0.45, 0.35)
            K.glass(im, (60, 1180, 1020, 1440), 'dark', ka, 40)
            text(im, "$0.93 vs $6.17/ml", 540, 1245, 92, AMBER, 'sans:Bold', ka)
            nk = t >= t_nost - 0.05
            text(im, "No study on this one" if nk else "20% vitamin C", 540, 1360, 92, WHITE if nk else (224, 214, 198), 'sans:SemiBold', ka)
        else:                                                          # ---- YOUR TAKEAWAY (cream) + both bottles, staged beats
            a, b = cuts[8]
            ka = P(t, a, 0.4)
            K.glass(im, (60, 120, 1020, 1030), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 110, 200, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 100, 310 + j * 110, 96, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
            text(im, "Trials: 5–15%", 110, 650, 100, TEAL, 'bod:700-normal', P(t, a + 1.2, 0.35), 1, 'l')
            text(im, "Save this.", 110, 760, 92, AMBER_D, 'sans:SemiBold', P(t, a + 2.2, 0.35), 1, 'l')
            qa_ = P(t, tl.word(r"comment", a + 2.6, a + 3.2) - 0.1, 0.35)
            text(im, "Which one is yours?", 110, 865, 92, INK, 'sans:SemiBold', qa_, 1, 'l')
            text(im, "Comment it.", 110, 965, 92, (110, 100, 90), 'sans:Medium', qa_, 1, 'l')
            K.tile(im, A, 300, 1240, 250, t, a + 0.3, wmax=360)
            K.tile(im, B, 780, 1240, 250, t, a + 0.45, wmax=360)
            alt = int((t - a - 1.0) / 0.7) % 2 if t > a + 1.0 else -1
            if alt >= 0:
                cx = 300 if alt == 0 else 780
                K.ring(im, cx, 1240, 165, 190, t, a + 1.0 + 0.7 * int((t - a - 1.0) / 0.7), d=0.3, double=False, pulse=False,
                       col=AMBER if alt == 0 else TEAL_L)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
