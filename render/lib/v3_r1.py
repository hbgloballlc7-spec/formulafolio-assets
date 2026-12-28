"""Layout R1 'Want this?' (V4b result-first, directive 2026-12-28-v4b §8): open on the RESULT the viewer wants on a real
face photo (circled), work back to the ingredient (annotated real macro skin, molecule accent card), the dose that was
studied (frosted cream gauge over a real shelf photo), the evidence grades (frosted glass over a real application photo),
then products ranked for that goal: 'Best formula' and 'Best value' (V4 §8), and the cream YOUR TAKEAWAY card (§7).

Every scene is a real Pexels photo with a Ken Burns move (v4b.Shot); packshots on white studio tiles.

spec: photos {hook, macro, shelf, apply, cerave, formula, value} = Pexels ids, hook_focus, a/b/c {slug, brand, price},
takeaway [lines], credit. Sentences (S0..S10): hook, brands, what it is, mechanism, turn (studied dose), grade A, grade B,
CeraVe, best formula, best value, takeaway."""
import json, math, os
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE


def _mol(path):
    d = json.load(open(path)); at = d['atoms']; bonds = d.get('bonds', [])
    return at, bonds


def layout_R1(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B, C = spec['a'], spec['b'], spec['c']
    s1, s2, s3, s4, s5, s6, s7, s8, s9, s10 = (S(i) for i in range(1, 11))
    t_pc = min(0.7, tl.word(r"paula", 0.3, s1, before=s2)); t_to = tl.word(r"ordinary", t_pc + 0.3, t_pc + 1.6, before=s2)
    t_both = tl.word(r"^both", t_to + 0.3, t_to + 1.2, before=s2)
    t_none = tl.word(r"^none", s4 + 0.5, s4 + 2.2, before=s5)
    t_cer = tl.word(r"ceramide", s3 + 0.5, s3 + 2.0, before=s4)
    t_nag = tl.word(r"acetyl", s8 + 0.5, s8 + 1.8, before=s9)

    hook = Shot(ph['hook'], tuple(spec.get('hook_focus', (0.45, 0.66))), (0.47, 0.66), 1.36, 1.43, bright=1.22)
    macro = Shot(ph['macro'], (0.5, 0.45), (0.52, 0.52), 1.12, 1.04)
    shelf = Shot(ph['shelf'], (0.5, 0.5), (0.56, 0.5), 1.0, 1.05)
    apply_ = Shot(ph['apply'], (0.30, 0.70), (0.36, 0.64), 1.5, 1.6)
    cer = Shot(ph['cerave'], (0.5, 0.55), (0.5, 0.5), 1.04, 1.0)
    form = Shot(ph['formula'], (0.5, 0.4), (0.5, 0.36), 1.0, 1.05)
    val = Shot(ph['value'], (0.5, 0.45), (0.5, 0.5), 1.06, 1.01)
    take = Shot(ph['takeaway'], (0.5, 0.5), (0.48, 0.47), 1.0, 1.04)
    cuts = [(0, s2), (s2, s4), (s4, s5), (s5, s7), (s7, s8), (s8, s9), (s9, s10), (s10, end)]
    shots = [hook, macro, shelf, apply_, cer, form, val, take]
    at, bonds = _mol(spec['molecule'])

    for t in (s1, t_pc, t_to, t_both, s2, s3, t_cer, s4, t_none, s5, s6, s7, s8, t_nag, s9, s10):
        tl.fx(t, 'tick', 0.6)
    for t in (s2, s4, s5, s7, s8, s9, s10): tl.fx(t - 0.12, 'whoosh', 0.7)
    tl.fx(s4 + 0.2, 'slam', 0.6); tl.fx(s8 + 0.1, 'pop', 0.8); tl.fx(s10 + 0.2, 'ding', 0.6)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        im = K.base(shots[i], u, t, top=620, bot=640)
        # match cut: the last 0.3 s of a scene pushes in and dissolves into the next scene's first frame
        if i + 1 < len(cuts) and t > b - 0.3:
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
            p0, p1 = pt(at[bd['a'] if 'a' in bd else bd[0]]), pt(at[bd['b'] if 'b' in bd else bd[1]])
            d.line([p0, p1], fill=(252, 246, 236, int(230 * a)), width=5)
            if (bd.get('order', 1) if isinstance(bd, dict) else (bd[2] if len(bd) > 2 else 1)) == 2:
                dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * 9, dx / L * 9
                d.line([(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny)], fill=(252, 246, 236, int(160 * a)), width=3)
        for p in at:
            if p['el'] in ('N', 'O'):
                x, y = pt(p); r = 13; col = TEAL_L if p['el'] == 'N' else AMBER
                d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * a),))

    def price_tag(im, s, cx, cy, hot, a=1.0):
        sc = 1 + 0.12 * math.sin(math.pi * clamp((hot) / 0.5)) if 0 < hot < 0.5 else 1
        K.pill(im, s, cx, cy, int(130 * sc), INK, WHITE, a, 'bod:700-normal', 0.35)

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                     # ---- hook: the result, circled, + both bottles
            u0 = clamp(t / max(0.01, s2))
            cx, cy = hook.point(u0, 0.50, 0.54)
            K.ring(im, cx, cy, 240, 150, t, 0.0, d=0.9)
            K.glow(im, cx, cy, 260, 0.55 * P(t, 0.8, 0.4) * (0.75 + 0.25 * math.sin(t * 3)))
            K.headline(im, "Want these", 190, t, -1, 150)
            K.headline(im, "to fade?", 345, t, -1, 150)
            ha = 1.0
            hotA = t_pc - 0.05 <= t < t_to - 0.05; hotB = t_to - 0.05 <= t < t_both - 0.05
            sA = 1 + 0.07 * P(t, t_pc - 0.05, 0.25) * (1 - P(t, t_to - 0.05, 0.25))
            sB = 1 + 0.07 * P(t, t_to - 0.05, 0.25) * (1 - P(t, t_both - 0.05, 0.25))
            ta = K.tile(im, A, 270, 1215, 420, t, -9, a=0.72 if hotB else 1.0, scale=sA)
            tb = K.tile(im, B, 810, 1215, 420, t, -9, a=0.72 if hotA else 1.0, scale=sB)
            price_tag(im, A['price'], 270, 870, t - t_pc)
            price_tag(im, B['price'], 810, 870, t - t_to)
            K.pill(im, "vs", 540, 1130, 92, (40, 34, 30), WHITE, 1.0, 'sans:Bold', 0.45)
            K.glow(im, cx, cy, 300, 0.5 * P(t, t_both - 0.05, 0.3))
            bs = 1 + 0.1 * math.sin(math.pi * clamp((t - t_both) / 0.5)) if t_both < t < t_both + 0.5 else 1
            K.pill(im, "both 10%", 540, 505, int(96 * bs), TEAL, WHITE, 1.0, 'sans:Bold', 0.35)
        elif i == 1:                                                   # ---- the ingredient, on real skin
            a, b = cuts[1]
            K.headline(im, "Vitamin B3.", 225, t, a, 132, x=300, anchor='l')
            ma = P(t, a + 0.2, 0.4)
            K.glass(im, (70, 120, 270, 320), 'dark', ma, 32); molecule(im, 75, 125, 190, ma)
            # depth slice: surface hairline + a teal 'living layer' band, particle travels down into it
            ys, yb = 680, 800; k = P(t, a + 0.4, 0.6)
            if k > 0:
                ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
                d.rectangle((0, ys, int(W * k), yb), fill=TEAL + (70,))
                d.line([(0, ys), (W * k, ys)], fill=(252, 246, 236, 220), width=3); d.line([(0, yb), (W * k, yb)], fill=(252, 246, 236, 150), width=2)
                im.alpha_composite(ov)
            pk = clamp((t - a - 0.9) / 1.2)
            if pk > 0:
                py = 470 + (745 - 470) * inout(pk); K.glow(im, 380, py, 70, 1.0); ImageDraw.Draw(im, 'RGBA').ellipse((368, py - 12, 392, py + 12), fill=(255, 240, 210, 255))
            # callout 1: where it works
            ca = P(t, a + 1.0, 0.35) * (1 - P(t, t_cer - 0.3, 0.25))
            if ca > 0:
                K.glass(im, (50, 380, 750, 610), 'dark', ca, 36)
                text(im, "Top living", 80, 445, 92, WHITE, 'sans:SemiBold', ca, 1, 'l')
                text(im, "layer of skin", 80, 550, 92, AMBER, 'sans:SemiBold', ca, 1, 'l')
                K.line(im, (380, 610), (380, 740), t, a + 1.2, 0.35, ca)
            # callout 2 + 3: what it does there (mechanisms, both cited in the description)
            c2 = P(t, s3 - 0.05, 0.35)
            if c2 > 0:
                K.glass(im, (50, 850, 750, 1070), 'dark', c2, 36)
                text(im, "Slows pigment", 80, 912, 92, WHITE, 'sans:SemiBold', c2, 1, 'l')
                text(im, "moving up", 80, 1012, 92, AMBER, 'sans:SemiBold', c2, 1, 'l')
                K.line(im, (300, 850), (300, 800), t, s3, 0.3, c2)
            c3 = P(t, t_cer - 0.1, 0.35)
            if c3 > 0:
                K.glass(im, (50, 380, 750, 610), 'dark', c3, 36)
                text(im, "Helps make", 80, 445, 92, WHITE, 'sans:SemiBold', c3, 1, 'l')
                text(im, "ceramides", 80, 550, 92, AMBER, 'sans:SemiBold', c3, 1, 'l')
                K.line(im, (380, 610), (380, 740), t, t_cer, 0.3, c3)
            K.tile(im, B, 915, 860, 390, t, a - 0.6)
        elif i == 2:                                                   # ---- TURN: the studied dose (cream gauge)
            a, b = cuts[2]
            ca = P(t, a, 0.35)
            K.glass(im, (60, 150, 1020, 1020), 'cream', ca, 44)
            text(im, "STUDIES USED", 110, 250, 92, TEAL, 'sans:Bold', ca, 1, 'l')
            text(im, "2–5%", 110, 420, 230, INK, 'bod:700-normal', ca, 0.9 + 0.1 * ease(ca), 'l')
            X = K.gauge(im, 120, 960, 640, 2, 5, 10, t, a + 0.3, ca, 34)
            for v, lab in ((0, "0%"), (5, "5%"), (10, "10%")):
                text(im, lab, X(v), 730, 92, (90, 84, 76), 'sans:SemiBold', ca, 1, 'c' if v == 5 else ('l' if v == 0 else 'r'))
            ImageDraw.Draw(im, 'RGBA').line([(X(10) - 3, 600), (X(10) - 3, 680)], fill=INK + (int(255 * ca),), width=8)
            nk = P(t, t_none - 0.05, 0.35)
            if nk > 0:
                text(im, "10% beats 5%?", 110, 860, 100, INK, 'bod:700-normal', nk, 1, 'l')
                text(im, "None we found.", 110, 965, 92, (166, 50, 44), 'sans:Bold', nk, 1, 'l')
            K.tile(im, A, 270, 1265, 300, t, a + 0.35)
            K.tile(im, B, 810, 1265, 300, t, a + 0.55)
            K.pill(im, "10%", 540, 1200, 92, TEAL, WHITE, P(t, a + 0.8, 0.3), 'sans:Bold', 0.35)
        elif i == 3:                                                   # ---- evidence grades on glass + both bottles (both 10%)
            a, b = cuts[3]
            t_ga = tl.word(r"^grade", s5 + 0.8, s5 + 2.2, before=s6)
            t_oil = tl.word(r"^oil", s6 + 0.5, s6 + 1.2, before=s7)
            rows = [('A', "Dark spots", "Hakozaki 2002 · 5%", s5), ('B', "Water loss", "Soma 2005 · 2%", s6), ('B', "Less oil", "Draelos 2006 · 2%", t_oil)]
            n = sum(1 for r in rows if t >= r[3] - 0.05)
            ga = P(t, a + 0.1, 0.35)
            K.glass(im, (60, 130, 1020, 890), 'dark', ga, 44)
            text(im, "THE PROOF", 100, 195, 92, TEAL_L, 'sans:Bold', ga, 1, 'l')
            for j, (g, h1, h2, t0) in enumerate(rows):
                if t < t0 - 0.05: continue
                y = 340 + 195 * j
                K.chip(im, g, 150, y + 10, 104, t, t0)
                text(im, h1, 230, y, 100, WHITE, 'bod:700-normal', P(t, t0, 0.35), 1, 'l')
                text(im, h2, 100, y + 100, 92, AMBER if j == 0 else (224, 214, 198), 'sans:SemiBold', P(t, t0 + 0.4, 0.35), 1, 'l')
            if n == 1 and t >= t_ga - 0.05:              # what grade A means (directive V4 §2.4)
                text(im, "A = several trials", 100, 580, 92, (200, 232, 210), 'sans:SemiBold', P(t, t_ga - 0.05, 0.3), 1, 'l')
            K.tile(im, A, 270, 1175, 390, t, a - 0.6, pmax=300)
            K.tile(im, B, 810, 1175, 390, t, a - 0.6, pmax=300)
            K.pill(im, "10%", 540, 1100, 92, TEAL, WHITE, ga, 'sans:Bold', 0.3)
        elif i == 4:                                                   # ---- CeraVe: % not listed
            a, b = cuts[4]
            K.headline(im, C.get('name', C['brand']), 215, t, a, 140)
            K.tile(im, C, 540, 740, 680, t, a - 0.6)
            ka = P(t, a + 0.5, 0.35)
            K.glass(im, (90, 1230, 990, 1460), 'cream', ka, 40)
            text(im, "Niacinamide: line 4", 540, 1290, 92, INK, 'sans:SemiBold', ka)
            text(im, "% not listed", 540, 1398, 100, (166, 50, 44), 'bod:700-normal', ka)
        elif i == 5:                                                   # ---- best formula
            a, b = cuts[5]
            K.headline(im, "For dark spots:", 200, t, a - 0.3, 132)
            K.pill(im, "BEST FORMULA", 540, 370, 92, AMBER_D, WHITE, P(t, a + 0.15, 0.3), 'sans:Bold', 0.4)
            K.tile(im, A, 540, 800, 500, t, a - 0.6)
            ka = P(t, t_nag - 0.1, 0.35)
            K.glass(im, (40, 1170, 1040, 1470), 'dark', ka, 40)
            text(im, "+ acetyl glucosamine", 540, 1225, 92, AMBER, 'sans:SemiBold', ka)
            text(im, "Kimball 2010: the pair", 540, 1320, 92, WHITE, 'sans:SemiBold', ka)
            text(im, "not this exact bottle", 540, 1415, 92, (224, 214, 198), 'sans:Medium', ka)
            K.pill(im, "INCI line 3", 845, 470, 92, AMBER_D, WHITE, P(t, t_nag + 1.3, 0.3), 'sans:Bold', 0.3)
        elif i == 6:                                                   # ---- best value
            a, b = cuts[6]
            K.headline(im, "For the dose:", 200, t, a - 0.3, 132)
            K.pill(im, "BEST VALUE", 540, 370, 92, TEAL, WHITE, P(t, a + 0.1, 0.3), 'sans:Bold', 0.5)
            K.tile(im, B, 540, 830, 540, t, a - 0.6)
            ka = P(t, a + 0.45, 0.35)
            K.glass(im, (60, 1235, 1020, 1465), 'dark', ka, 40)
            text(im, "Same 10% dose", 540, 1290, 92, WHITE, 'sans:SemiBold', ka)
            pm = t >= a + 2.0
            text(im, "$0.20 vs $2.65/ml" if pm else f"{B['price']} vs {A['price']}", 540, 1398, 92 if pm else 104, AMBER,
                 'sans:Bold' if pm else 'bod:700-normal', ka)
        else:                                                          # ---- YOUR TAKEAWAY (cream) + both bottles
            a, b = cuts[7]
            ka = P(t, a, 0.4)
            K.glass(im, (60, 120, 1020, 1095), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 110, 200, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 100, 310 + j * 110, 96, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
            sa = P(t, a + 0.7, 0.35)
            text(im, "Studied: 2–5%", 110, 745, 100, TEAL, 'bod:700-normal', sa, 1, 'l')
            text(im, "Save this.", 110, 855, 92, AMBER_D, 'sans:SemiBold', sa, 1, 'l')
            qa_ = P(t, tl.word(r"comment", a + 1.0, a + 2.2) - 0.1, 0.35)
            text(im, "Which one is yours?", 110, 950, 92, INK, 'sans:SemiBold', qa_, 1, 'l')
            text(im, "Comment it.", 110, 1040, 92, (110, 100, 90), 'sans:Medium', qa_, 1, 'l')
            K.tile(im, A, 300, 1310, 220, t, a + 0.3)
            K.tile(im, B, 780, 1310, 220, t, a + 0.45)
            alt = int((t - a - 1.0) / 0.7) % 2 if t > a + 1.0 else -1     # end card keeps moving: the rings alternate
            if alt >= 0:
                cx = 300 if alt == 0 else 780
                K.ring(im, cx, 1310, 165, 190, t, a + 1.0 + 0.7 * int((t - a - 1.0) / 0.7), d=0.3, double=False, pulse=False,
                       col=AMBER if alt == 0 else TEAL_L)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
