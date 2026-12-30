"""Layout S7 'Launch Decode' (strategist review 2026-12-28 §4), V4b real-photo look: a brand-new launch decoded while
search interest peaks. Frame 0 = a true, checkable label claim (where the named actives sit on the ingredient list) over
a real eye/skin photo with the real packshot large; a function-coloured LABEL LADDER (every INCI line as a bar: base /
named actives / the rest); the TURN = the brand's own 'clinical results' card (who ran it, how many people, published or
not); one evidence card per active group with A/B/C grade chips; a V4 §8 verdict stamp fair to the brand; the cream YOUR
TAKEAWAY card (<= 3 s) with the decode CTA.

Motion (#27, measured): the photo re-frames on a 0.8 s cadence (punch-in cuts between 3 framings of the scene's photo)
and every card/tile event lands between those cuts, so every 1.2 s window has a frame-diff step above threshold.

spec: photos {hook, base, turn, caf, pep, verdict, take}, a {slug, brand, price, product}, ladder {total, base [lo, hi],
act [lo, hi]}, quote, study [rows], caf [rows], pep [rows], verdict {stamp, rows}, takeaway [lines], credit.
Sentences: S0 hook claim, S1 base, S2 turn (brand study), S3 caffeine, S4 the other actives, S5 verdict, S6 takeaway."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)
GREEN = (36, 112, 72)
BASEC = (226, 214, 196); ACTC = (58, 170, 176); RESTC = (120, 114, 106)
CAD = 0.8                     # photo re-frame cadence (s)


def layout_S7(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A = spec['a']; LD = spec['ladder']
    s1, s2, s3, s4, s5, s6 = (S(i) for i in range(1, 7))
    cuts = [(0, s1), (s1, s2), (s2, s3), (s3, s4), (s4, s5), (s5, s6), (s6, end)]

    def frames(pid, a, b, c, bright=1.0):
        return [Shot(pid, a[0], a[1], a[2], a[2] * 1.03, bright=bright), Shot(pid, b[0], b[1], b[2], b[2] * 1.03, bright=bright),
                Shot(pid, c[0], c[1], c[2], c[2] * 1.03, bright=bright)]
    F = [frames(ph['hook'], ((0.45, 0.42), (0.47, 0.42), 1.0), ((0.40, 0.40), (0.42, 0.40), 1.32), ((0.55, 0.50), (0.53, 0.48), 1.14)),
         [Shot(ph['base'], (0.5, 0.45), (0.5, 0.44), 1.0, 1.03), Shot(ph['base'], (0.45, 0.35), (0.45, 0.36), 1.6, 1.64, flip=True),
          Shot(ph['base'], (0.6, 0.6), (0.6, 0.58), 1.3, 1.34)],                     # low-texture swatch: mirror + zoom re-frames
         [Shot(ph['turn'], (0.5, 0.5), (0.5, 0.49), 1.0, 1.03), Shot(ph['turn'], (0.4, 0.4), (0.4, 0.41), 1.7, 1.74, flip=True),
          Shot(ph['turn'], (0.6, 0.65), (0.6, 0.63), 1.35, 1.39)],
         frames(ph['caf'], ((0.5, 0.45), (0.5, 0.44), 1.0), ((0.45, 0.48), (0.45, 0.47), 1.35), ((0.5, 0.30), (0.5, 0.31), 1.18)),
         frames(ph['pep'], ((0.5, 0.40), (0.5, 0.42), 1.0), ((0.62, 0.30), (0.60, 0.30), 1.3), ((0.4, 0.55), (0.4, 0.53), 1.15)),
         frames(ph['verdict'], ((0.58, 0.40), (0.58, 0.42), 1.0), ((0.62, 0.30), (0.62, 0.32), 1.35), ((0.5, 0.6), (0.5, 0.58), 1.2), 1.05),
         frames(ph['take'], ((0.55, 0.45), (0.55, 0.43), 1.0), ((0.45, 0.35), (0.45, 0.36), 1.3), ((0.6, 0.55), (0.6, 0.53), 1.15), 1.05)]

    for t in (s1, s2, s3, s4, s5, s6): tl.fx(t - 0.12, 'whoosh', 0.7)
    t_33 = tl.word(r"33|thirty", s2 + 0.2, s2 + 1.0, before=s3)
    t_pub = t_33 + 1.8
    t_gb = tl.word(r"grade", s3 + 1.0, s3 + 2.4, before=s4)
    t_gc = tl.word(r"grade", s4 + 1.0, s4 + 2.4, before=s5)
    t_dep = tl.word(r"worth|depends", s5 + 0.2, s5 + 0.9, before=s6)
    for t in (0.8, 1.6, t_33, t_gb, t_gc): tl.fx(t, 'tick', 0.6)
    tl.fx(t_pub + 0.05, 'slam', 0.6); tl.fx(t_dep, 'slam', 0.6); tl.fx(s6 + 0.15, 'ding', 0.6)

    def shot_at(i, t):
        a, b = cuts[i]; k = int(max(0.0, t - a) / CAD); u = clamp((t - a - k * CAD) / CAD)
        return F[i][k % 3], u, k

    def base(i, t):
        sh, u, k = shot_at(i, t)
        im = K.base(sh, u, t, top=640, bot=620)
        a, b = cuts[i]
        if i + 1 < len(cuts) and t > b - 0.22:                       # scene change: quick push + blend
            kk = (t - (b - 0.22)) / 0.22
            im = Image.blend(K.base(sh, u, t, top=640, bot=620, extra=1 + 0.10 * inout(kk)),
                             K.base(F[i + 1][0], 0.0, t, top=640, bot=620), inout(kk))
        return im

    def ladder(im, x, y0, y1, a, t, t_hi=None, labels=True, lab_x=None, size=92):
        """the whole INCI list as bars: base / named actives / the rest (V4 §2 function-coloured label map)"""
        if a <= 0.01: return
        n = LD['total']; rh = (y1 - y0) / n; d = ImageDraw.Draw(im, 'RGBA')
        hk = P(t, t_hi, 0.3) if t_hi is not None else 1.0
        for j in range(1, n + 1):
            c = BASEC if LD['base'][0] <= j <= LD['base'][1] else ACTC if LD['act'][0] <= j <= LD['act'][1] else RESTC
            w = 110 + (40 * hk if c is ACTC else 0)
            yy = y0 + (j - 1) * rh
            d.rounded_rectangle((x, yy + 2, x + w, yy + rh - 2), radius=4, fill=c + (int(255 * a),))
        if labels:
            lx = lab_x or (x + 190)
            mid = lambda lo, hi: y0 + ((lo + hi) / 2 - 0.5) * rh
            text(im, f"{LD['base'][0]}-{LD['base'][1]}", lx, mid(*LD['base']), size, WHITE, 'sans:SemiBold', a, 1, 'l')
            text(im, f"{LD['act'][0]}-{LD['act'][1]}", lx, mid(*LD['act']) + 10, size, (150, 232, 236), 'sans:Bold', a, 1 + 0.08 * hk * (1 - P(t, (t_hi or 0) + 0.4, 0.3)), 'l')
            text(im, f"{LD['act'][1] + 1}-{n}", lx, mid(LD['act'][1] + 1, n) + 20, size, (210, 204, 196), 'sans:SemiBold', a, 1, 'l')

    def stamp(im, s, cx, cy, t, t0, col, size=104, rot=-6):
        k = P(t, t0, 0.3)
        if k <= 0: return
        sc = 1.35 - 0.35 * back(k)
        f = G['sans'](int(size * sc), 'Bold'); w = f.getlength(s) + size * 0.8 * sc; h = size * 1.5 * sc
        ov = Image.new('RGBA', (int(w) + 20, int(h) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle((10, 10, w + 10, h + 10), radius=int(h * 0.18), fill=(255, 253, 248, int(235 * k)), outline=col + (int(255 * k),), width=10)
        ov = ov.rotate(rot, expand=True, resample=Image.BICUBIC)
        v4b._paste(im, ov, int(cx - ov.width / 2), int(cy - ov.height / 2))
        text(im, s, cx, cy, int(size * sc), col, 'sans:Bold', k, 1, 'c', rot)

    def seq(t, pts, d=0.35):                                       # staged value: slides to each new value at its time
        v = pts[0][1]
        for t0, nv in pts[1:]: v = v + (nv - v) * inout(clamp((t - t0) / d))
        return v

    def f(t):
        i, _ = v4b.scenes_at(t, cuts)
        a, b = cuts[i]
        im = base(i, t)
        sl = lambda t0: inout(clamp((t - t0) / 0.35))                  # a tile slide that lands as its own beat
        if i == 0:                                                     # ---- hook: the checkable claim
            fit = G['fit']
            K.headline(im, spec['hook'][0], 160, t, -1, fit(spec['hook'][0], 116, 1000, 'bod:600-normal'))
            K.headline(im, spec['hook'][1], 300, t, -1, fit(spec['hook'][1], 120, 1000, 'bod:600-normal'), color=(250, 226, 190))
            K.headline(im, spec['hook'][2], 440, t, -1, fit(spec['hook'][2], 116, 1000, 'bod:600-normal'), color=(250, 226, 190))
            mv = sl(1.55); sw = sl(3.2)                                # 1.55 s: tile left + ladder in; 3.2 s: they swap sides
            tx = 540 - 250 * mv + 500 * sw
            K.tile(im, A, tx, 1060 - 10 * mv, 800 - 100 * mv, t, -9)
            K.pill(im, A['price'], tx - 325 + 205 * mv, 905 - 265 * mv, int(104 * (0.8 + 0.2 * back(P(t, 0.75, 0.3)))), INK, WHITE, P(t, 0.75, 0.2), 'bod:700-normal', 0.35)
            if mv > 0.01:
                x0 = 560 + 500 * (1 - mv) - 500 * sw
                K.glass(im, (x0, 640, x0 + 500, 1480), 'dark', 1.0, 36)
                ladder(im, x0 + 40, 700, 1420, 1.0, t, 3.15, lab_x=x0 + 180, size=92)
        elif i == 1:                                                   # ---- the label: base + where the actives sit
            K.headline(im, spec['base'][0], 180, t, a - 0.2, G['fit'](spec['base'][0], 116, 1000, 'bod:600-normal'))
            rows = spec['base'][1:]; tt = [a + 0.25 + 0.75 * j for j in range(len(rows))]
            shown = sum(1 for x in tt if t >= x) or 1
            up = -920 * sl(a + 4.6)                                     # +5.0 s: the rows card lifts away (new composition)
            K.glass(im, (60, 300 + up, 1020, 330 + 125 * shown + 10 + up), 'cream', P(t, a + 0.15, 0.3), 40)
            for j, ln in enumerate(rows):
                act = ln.startswith('12-')
                text(im, ln, 110, 390 + 125 * j + up, 104 if act else 96, TEAL if act else INK, 'sans:Bold' if act else 'sans:SemiBold', P(t, tt[j], 0.3), 1, 'l')
            K.tile(im, A, 300 + 480 * sl(a + 1.6), 1190, 500, t, a - 0.3, scale=1.0 + 0.1 * sl(a + 4.6))
            mk = P(t, a + 3.3, 0.3)                                     # +3.3 s: mini label map, actives band widens at +4.1 s
            if mk > 0.01:
                x0 = 60 - 520 * (1 - mk)
                K.glass(im, (x0, 900, x0 + 480, 1470), 'dark', 1.0, 32)
                ladder(im, x0 + 40, 940, 1430, 1.0, t, a + 4.1, lab_x=x0 + 210, size=92)
        elif i == 2:                                                   # ---- TURN: the one study behind the claims
            qa = P(t, a - 0.1, 0.3)
            K.glass(im, (60, 110, 1020, 450), 'dark', qa, 36)            # the source label sits in the same frame as the number (#14)
            text(im, spec.get('quote_src', 'BRAND CLAIM:'), 540, 170, 92, AMBER, 'sans:Bold', qa)
            text(im, spec['quote'][0], 540, 275, max(96, G['fit'](spec['quote'][0], 108, 900, 'bod:700-normal')), (250, 226, 190), 'bod:700-normal', qa)
            text(im, spec['quote'][1], 540, 385, 96, WHITE, 'sans:SemiBold', qa)
            rows_t = [t_33 - 0.15, t_33 + 0.9, t_33 + 1.8]; shown = sum(1 for x in rows_t if t >= x) or 1
            sa = P(t, rows_t[0], 0.3)
            K.glass(im, (40, 480, 700, [660, 780, 900][shown - 1]), 'cream', sa, 44)
            text(im, spec['study'][0], 80, 570, 118, INK, 'bod:700-normal', sa, 0.9 + 0.1 * back(sa), 'l')
            text(im, spec['study'][1], 80, 715, 96, INK, 'sans:Bold', P(t, rows_t[1], 0.3), 1, 'l')
            text(im, spec['study'][2], 80, 835, 96, OX, 'sans:Bold', P(t, rows_t[2], 0.3), 1, 'l')
            mv = sl(a + 1.7)                                            # +1.7 s: packshot drops to a centred hero, stamp lands above it
            K.tile(im, A, 870 - 330 * mv + 220 * sl(a + 2.9), 800 + 520 * mv, 480 - 80 * mv, t, a - 0.5)
            stamp(im, "BRAND DATA", 540, 985, t, max(rows_t[2] + 0.5, a + 2.2), OX, 96, 6)
        elif i == 3:                                                   # ---- caffeine: grade B, with the studied dose
            K.headline(im, spec['caf'][0], 180, t, a - 0.2, G['fit'](spec['caf'][0], 120, 1000, 'bod:600-normal'))
            rows = spec['caf'][1:]; tt = [a + 0.3 + 0.9 * j for j in range(len(rows))]
            shown = sum(1 for x in tt if t >= x)
            K.glass(im, (60, 300, 1020, 490 + 115 * shown), 'dark', P(t, a + 0.25, 0.3), 40)
            K.chip(im, 'B', 170, 400, 124, t, a + 0.3)
            text(im, "Grade B", 270, 400, 104, WHITE, 'bod:700-normal', P(t, a + 0.3, 0.3), 1, 'l')
            for j, ln in enumerate(rows):
                text(im, ln, 110, 540 + 115 * j, 92, (250, 226, 190) if j == 0 else WHITE, 'sans:SemiBold', P(t, tt[j], 0.3), 1, 'l')
            tx = seq(t, [(a, 790), (a + 1.7, 290), (a + 3.6, 790)]); sc = seq(t, [(a, 1.0), (a + 1.7, 1.12), (a + 3.6, 0.94)])
            K.tile(im, A, tx, 1190 + 20 * (sc - 1), 500, t, a - 0.4, scale=sc)
            K.pill(im, f"LINE {LD['act'][1]}", 1080 - tx, 1000 + 180 * sl(a + 3.6), 100, TEAL, WHITE, P(t, a + 0.5, 0.25), 'sans:Bold', 0.4)
        elif i == 4:                                                   # ---- peptides + boldine: grade C
            K.headline(im, spec['pep'][0], 160, t, a - 0.2, 116)
            K.headline(im, spec['pep'][1], 285, t, a - 0.1, G['fit'](spec['pep'][1], 104, 1000, 'bod:600-normal'), color=(250, 226, 190))
            rows = spec['pep'][2:]; tt = [a + 0.4 + 0.75 * j for j in range(len(rows))]
            shown = sum(1 for x in tt if t >= x)
            K.glass(im, (60, 370, 1020, 560 + 110 * shown), 'cream', P(t, a + 0.35, 0.3), 40)
            K.chip(im, 'C', 170, 460, 124, t, a + 0.35)
            text(im, "Grade C", 270, 460, 104, INK, 'bod:700-normal', P(t, a + 0.35, 0.3), 1, 'l')
            for j, ln in enumerate(rows):
                text(im, ln, 110, 595 + 110 * j, 92, TEAL if j == len(rows) - 1 else INK, 'sans:SemiBold', P(t, tt[j], 0.3), 1, 'l')
            tx = seq(t, [(a, 290), (a + 1.5, 790), (a + 3.1, 540)]); sc = seq(t, [(a, 1.0), (a + 1.5, 1.0), (a + 3.1, 0.9)])
            K.tile(im, A, tx, 1220, 500, t, a - 0.4, scale=sc)
        elif i == 5:                                                   # ---- verdict (V4 §8), with the number
            stamp(im, spec['verdict']['stamp'], 540, 230, t, t_dep - 0.1, GREEN, 104, -5)
            rows = spec['verdict']['rows']; tt = [a + 0.3, a + 0.9, a + 1.5, a + 2.95][:len(rows)]
            shown = sum(1 for x in tt if t >= x) or 1
            K.glass(im, (40, 380, 1040, 430 + 115 * shown + 30), 'dark', P(t, a + 0.2, 0.3), 40)
            for j, ln in enumerate(rows):
                text(im, ln, 85, 470 + 115 * j, 130 if j == 0 else 96, AMBER if j == 0 else WHITE,
                     'bod:700-normal' if j == 0 else 'sans:SemiBold', P(t, tt[j], 0.3), 1, 'l')
            st = [a, a + 1.21, a + 2.91, a + 4.46]                      # 4 stagings, none held > 1.7 s; no slide spans an even second
            tx = seq(t, list(zip(st, (540, 290, 790, 540)))); sc = seq(t, list(zip(st, (1.0, 1.0, 1.0, 1.1))))
            K.tile(im, A, tx, 1270, 500, t, a - 0.3, scale=sc)
            px = seq(t, list(zip(st, (790, 790, 290, 290))))
            K.pill(im, spec['verdict']['tag'], px, 1270, 96, INK, WHITE, P(t, st[1], 0.25) * (1 - sl(st[3])), 'bod:700-normal', 0.35)
        else:                                                          # ---- YOUR TAKEAWAY (<= 3 s)
            ka = P(t, a - 0.1, 0.3)
            K.glass(im, (40, 100, 1040, 780), 'cream', ka, 44)          # one rule + Save this + decode CTA (#22); the number sits by the packshot
            text(im, "YOUR TAKEAWAY", 90, 170, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 90, 280 + j * 105, 104, INK, 'bod:700-normal', P(t, a - 0.1, 0.2), 1, 'l')
            text(im, "Save this.", 90, 495, 92, AMBER_D, 'sans:SemiBold', P(t, a + 0.1, 0.2), 1, 'l')
            text(im, "Comment a product,", 90, 600, 92, INK, 'sans:SemiBold', P(t, a + 0.2, 0.25), 1, 'l')
            K.pill(im, "we'll decode it", 400, 705, 92, TEAL, WHITE, P(t, a + 0.25, 0.25), 'sans:Bold', 0.4)
            mv = sl(a + 1.05)
            K.tile(im, A, 300 + 470 * mv, 1195, 500, t, a - 0.3)
            K.pill(im, spec['take_num'], 790 - 490 * mv, 1195, 104, INK, WHITE, P(t, a + 0.55, 0.25), 'bod:700-normal', 0.35)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
