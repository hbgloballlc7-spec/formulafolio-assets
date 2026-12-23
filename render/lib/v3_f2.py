"""Layout F, variant F2 'The Lineup' (price-guess family, dark), Dec 23 2026 (directive 2026-12-21 §4: Price Guess pt 2).

Two real products stand on a lineup wall (ruled height lines, a spotlight that moves between them). Which one is $X?
Cold open: both packs big with the bold claim on top from frame 0 ('ONE IS $315.' / 'ONE LISTS 5 CERAMIDES.'),
punch-in on A at 0.6 s, hard cut to B on its spoken name, then both on the wall with blank price placards ('$ ?') while
the spotlight alternates. Three clues: a scoreboard under the lineup ([A value] [INGREDIENT] [B value]), one row per
spoken word, the same check on both lists; clue 2 adds each list as a height ruler on the wall (every line at once, the
named line lit); clue 3 is the turn (a giant '0' under A). Reveal: the placards flip to price + size on the spoken
names. Per ml: each product next to a height bar on the wall, the multiple stamped on the spoken number. End: the
question on top of a save card (both packs, price + size, two facts each, the multiple, caveat, CTA), highlight
alternating every 0.7 s; the last 0.5 s returns to frame 0 (loop).

spec: a/b {slug, name, price, size, v_ml, ml_txt, total, close [x, y], hit_line}, stake [l1, l2], price_word, claim_word,
clues [{s, title, rows [[name, a_val, b_val, word]], verdict?, verdict_word?, ruler?, turn?}], reveal {s, words [a, b]},
perml {s, word, mult}, q_s, question 'l1|l2', end_facts [[a1, a2], [b1, b2]], mult_line, caveat, cta_lines, credit."""
import math
from PIL import Image, ImageDraw


def layout_F2(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; cl = spec['clues']
    CA, CB, DIM, WALL = OX, TEAL, (200, 200, 192), (34, 36, 39)
    t_pa = 0.6
    t_bw = max(t_pa + 0.35, tl.word(B.get('name_word', r'^van'), 0.8, 1.2, before=S(1)) - 0.03)
    t_wall = max(t_bw + 0.6, tl.word(spec.get('price_word', r'315|^three'), t_bw + 0.3, 2.3, before=S(1)) - 0.03)
    t_five = max(t_wall + 0.5, tl.word(spec.get('claim_word', r'^five|^5'), t_wall + 0.4, 3.6, before=S(1)))
    for c in cl:
        c['t0'] = S(c['s']) - 0.05
        nxt = S(c['s'] + 1)
        c['tw'] = []
        for k, r in enumerate(c['rows']):
            lo = c['t0'] + 0.3 if k == 0 else c['tw'][-1] + 0.2
            c['tw'].append(max(lo, tl.word(r[3], lo, lo + 0.6, before=nxt) - 0.03) if len(r) > 3 and r[3] else c['t0'] + 0.15)
        if c.get('verdict'):
            c['tv'] = max(c['tw'][-1] + 0.35, tl.word(c.get('verdict_word', r'^top'), c['tw'][-1], c['tw'][-1] + 0.5, before=nxt) - 0.03)
    rv = spec['reveal']; t_rv = S(rv['s']) - 0.05
    t_ra = max(t_rv + 0.3, tl.word(rv['words'][0], t_rv + 0.2, t_rv + 0.6, before=S(rv['s'] + 1)) - 0.03)
    t_rb = max(t_ra + 0.6, tl.word(rv['words'][1], t_ra + 0.4, t_ra + 1.2, before=S(rv['s'] + 1)) - 0.03)
    pm = spec['perml']; t_pm = S(pm['s']) - 0.05
    t_mult = max(t_pm + 0.6, tl.word(pm.get('word', r'^29|^twenty'), t_pm + 0.4, t_pm + 0.9, before=S(pm['s'] + 1)) - 0.03)
    t_q = S(spec['q_s']) - 0.05; loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_pa, 'whoosh', 0.6), (t_bw, 'whoosh', 0.8), (t_wall, 'slam', 1.0), (t_five, 'pop', 0.8),
                     (t_rv, 'whoosh', 1.0), (t_ra, 'print', 1.0), (t_ra + 0.3, 'ding', 0.5), (t_rb, 'print', 1.0), (t_rb + 0.3, 'ding', 0.5),
                     (t_pm, 'whoosh', 1.0), (t_mult, 'slam', 1.0), (t_q, 'whoosh', 1.0), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for c in cl:
        tl.fx(c['t0'], 'whoosh', 0.8)
        for x in c['tw']: tl.fx(x, 'slam' if c.get('turn') else 'pop', 0.8)
        if c.get('tv'): tl.fx(c['tv'], 'slam', 0.8)

    # ---------------------------------------------------------------- the lineup wall
    def wall(im, y0=340, y1=1080, a=1.0):
        d = ImageDraw.Draw(im)
        d.rectangle((0, y0, W, y1), fill=WALL + (int(255 * a),))
        for y in range(y0 + 60, y1, 90): d.line([(0, y), (W, y)], fill=(70, 72, 76, int(255 * a)), width=3)
        d.line([(0, y0), (W, y0)], fill=AMBER + (int(255 * a),), width=5)
        d.rectangle((0, y1, W, y1 + 14), fill=(18, 18, 20, int(255 * a)))

    def spot(im, cx, y0=340, y1=1080, a=0.5, w0=160, w1=420):
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).polygon([(cx - w0 / 2, y0), (cx + w0 / 2, y0), (cx + w1 / 2, y1), (cx - w1 / 2, y1)], fill=(255, 240, 210, int(60 * a)))
        im.alpha_composite(ov)

    def placard(im, cx, cy, lines, col, flip=1.0, w=440):
        """lineup board: dark slate, amber rim; flip squashes it vertically (0 = edge-on)"""
        h = 70 + sum(int(z * 1.15) for _, z in lines)
        sh = max(0.04, abs(flip)); bd = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(bd)
        d.rounded_rectangle((4, 4, w + 4, h + 4), radius=18, fill=(12, 12, 14, 255), outline=col + (255,), width=6)
        y = 4 + 35
        for s, z in lines:
            hh = int(z * 1.15); d.text(((w + 8) / 2, y + hh / 2), s, font=(bod(z, '700-normal')), fill=(WHITE if z < 110 else AMBER) + (255,), anchor='mm'); y += hh
        if sh < 1: bd = bd.resize((bd.width, max(2, int(bd.height * sh))), Image.BILINEAR)
        _paste(im, bd, int(cx - bd.width / 2), int(cy - bd.height / 2))

    def flipv(t, t0):
        """placard flip: 1 -> 0 (old face) then 0 -> 1 (new face); returns (scale, new_face)"""
        if t < t0: return 1.0, False
        p = clamp((t - t0) / 0.3)
        return (1 - 2 * p, False) if p < 0.5 else (2 * p - 1, True)

    def header(im, l1, *rest, t=0.0, bump=-1):
        sc = 1 + 0.12 * (1 - P(t, bump, 0.25)) if bump >= 0 and t >= bump else 1.0
        text(im, l1, W / 2, 92, fit(l1, 132, 1000), AMBER)
        for k, ln in enumerate(rest):
            text(im, ln, W / 2, 210 + 104 * k, fit(ln, 100, 1010), WHITE, scale=sc)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_pa else 2 if t < t_bw else 3 if t < t_wall else 4)
        if shot == 1:                                   # frame 0: both packs big + names + the claim
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            place(im, A['slug'], 320, 860, 940 * z * e, rot=-2)
            place(im, B['slug'], 790, 880, 860 * z * e, rot=3)
            text(im, A['name'], 250, 1375, 104, WHITE, stroke=3)
            text(im, B['name'], 765, 1440, fit(B['name'], 104, 610), WHITE, stroke=3)
            header(im, *spec['stake'])
        elif shot == 2:                                 # punch-in on A's printed front
            hh = fh(A['slug'], 2400, 2150) * (1 + 0.05 * (t - t_pa)); pk = pack(A['slug']); ww = hh * pk.width / pk.height
            cz = A.get('close', [0.5, 0.62])
            place(im, A['slug'], W / 2 + (0.5 - cz[0]) * ww, 860 + (0.5 - cz[1]) * hh, hh, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 370), fill=INK + (230,))
            ImageDraw.Draw(im).rectangle((0, 1350, W, 1470), fill=INK + (200,))
            header(im, *spec['stake'])
            text(im, A['name'], W / 2, 1410, 104, WHITE)
        elif shot == 3:                                 # hard cut: B alone, close on its printed front
            hh = fh(B['slug'], 1500, 1500) * (1 + 0.05 * (t - t_bw)); pk = pack(B['slug']); ww = hh * pk.width / pk.height
            cz = B.get('close', [0.5, 0.42])
            ImageDraw.Draw(im).rectangle((0, 0, W, H), fill=(14, 46, 43, 150))
            place(im, B['slug'], W / 2 + (0.5 - cz[0]) * ww, 900 + (0.5 - cz[1]) * hh, hh, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 370), fill=INK + (230,))
            ImageDraw.Draw(im).rectangle((0, 1350, W, 1470), fill=INK + (200,))
            header(im, *spec['stake'])
            text(im, B['name'], W / 2, 1410, 104, WHITE)
        else:                                           # the lineup: blank placards, spotlight alternates (which?)
            wall(im, 380, 1200)
            lt_ = t - t_wall; hot = int(max(0, lt_ - 0.3) / 0.45) % 2 if lt_ >= 0.3 else -1
            if hot >= 0: spot(im, (270, 800)[hot])
            land = 1 + 0.06 * (1 - P(t, t_wall, 0.25))
            place(im, A['slug'], 270, 800, 800 * land * (1.05 if hot == 0 else 1.0) * (1 + 0.02 * lt_), rot=-1)
            place(im, B['slug'], 800, 840, 700 * land * (1.05 if hot == 1 else 1.0) * (1 + 0.02 * lt_), rot=1)
            for k, (pr, col) in enumerate(((A, CA), (B, CB))):
                placard(im, (270, 800)[k], 1300, [('$ ?', 120)], col, w=380)
            sticker(im, spec.get('guess', '$315 = ?'), W / 2, 720, 104, t, t_wall, OX, rot=-6)
            header(im, *spec['stake'], t=t, bump=t_five)

    # ---------------------------------------------------------------- clues: lineup + scoreboard
    XA, XM, XB = 140, 530, 945
    VA, VB = 175, 905

    def ruler(im, x, n, lit, col, t, t0, y_floor=1050, step=19):
        d = ImageDraw.Draw(im); a = P(t, t0, 0.25)
        for k in range(n):                              # line 1 at the top, the list hangs from its first line
            y = y_floor - (n - k) * step
            hot = k + 1 == lit
            w = 120 if hot else 70
            d.rounded_rectangle((x - w / 2, y, x + w / 2, y + 9), radius=4, fill=((col if hot else (150, 150, 144)) + (int(255 * a),)))
        return y_floor - n * step

    def clue(im, t, k):
        c = cl[k]; lt_ = t - c['t0']
        text(im, f"CLUE {k + 1} OF {len(cl)}", W / 2, 92, 92, AMBER, 'sans:Bold')
        slam(im, c['title'], W / 2, 222, fit(c['title'], 124, 1000), WHITE, t, c['t0'])
        wall(im)
        lit = [j for j, x in enumerate(c['tw']) if t >= x]
        pulse = None
        if lit:
            j = lit[-1]; r = c['rows'][j]
            pulse = 0 if (t - c['tw'][j]) < 0.45 else 1
            spot(im, (XA, XB)[pulse], a=0.45)
        sz = 1 + 0.02 * lt_
        place(im, A['slug'], XA, 640, 740 * sz * (1.05 if pulse == 0 else 1.0), rot=-1)
        place(im, B['slug'], XB, 700, 600 * sz * (1.05 if pulse == 1 else 1.0), rot=1)
        if c.get('ruler'):                              # each whole list as a height ruler, the named line lit
            ra, rb = c['ruler']
            ta = ruler(im, 420, A['total'], ra, CA, t, c['t0'] + 0.1, y_floor=1010, step=18)
            tb = ruler(im, 640, B['total'], rb, CB, t, c['t0'] + 0.1, y_floor=1010, step=18)
        if c.get('turn') and lit:                       # the turn: a giant 0 on A's side of the wall
            j0 = c['tw'][0]
            slam(im, c['rows'][0][1], XM, 600, 330, CA, t, j0)
            text(im, c['rows'][0][0], XM, 870, fit(c['rows'][0][0], 104, 580), WHITE, a=P(t, j0 + 0.1, 0.2))
        # scoreboard rows
        d = ImageDraw.Draw(im)
        d.rectangle((0, 1030, W, 1470), fill=(22, 23, 25, 255))
        for j, r in enumerate(c['rows']):
            y = 1090 + 205 * j                          # two-line row: ingredient name, then A's value | B's value
            if t < c['tw'][j]: continue
            a = P(t, c['tw'][j], 0.18); hot = j == (lit[-1] if lit else -1)
            if hot: d.rounded_rectangle((20, y - 50, W - 20, y + 160), radius=16, fill=(48, 44, 36, int(255 * a)))
            text(im, r[0], W / 2, y, fit(r[0], 96, 900, 'sans:Bold'), AMBER if hot else WHITE, 'sans:Bold', a=a)
            text(im, r[1], VA, y + 98, fit(r[1], 110, 330), WHITE, a=a, scale=1 + 0.25 * (1 - P(t, c['tw'][j], 0.25)))
            text(im, r[2], VB, y + 98, fit(r[2], 110, 330), WHITE, a=a, scale=1 + 0.25 * (1 - P(t, c['tw'][j] + 0.08, 0.25)))
            for xx, col in ((VA, CA), (VB, CB)): d.rounded_rectangle((xx - 120, y + 150, xx + 120, y + 158), radius=4, fill=col + (int(255 * a),))
        if c.get('tv') and t >= c['tv']:
            stamp(im, c['verdict'], XM, 640, 96, t, c['tv'], AMBER_D, rot=-5)

    # ---------------------------------------------------------------- reveal: the placards flip
    def reveal(im, t):
        lt_ = t - t_rv
        text(im, spec.get('reveal_title', 'THE ANSWER'), W / 2, 150, 140, WHITE, scale=1 + 0.08 * (1 - P(t, t_rv, 0.25)))
        wall(im, 330, 1200)
        hot = 0 if t < t_rb else 1
        spot(im, (290, 800)[hot], 330, 1200, a=0.7, w1=520)
        place(im, A['slug'], 290, 770, 1000 * (1 + 0.02 * lt_) * (1.04 if hot == 0 and t >= t_ra else 1.0), rot=-1)
        place(im, B['slug'], 800, 800, 840 * (1 + 0.02 * lt_) * (1.04 if hot == 1 else 1.0), rot=1)
        for k, (pr, col, tf) in enumerate(((A, CA, t_ra), (B, CB, t_rb))):
            sc, new = flipv(t, tf)
            if new: placard(im, (290, 800)[k], 1330, [(pr['price'], 130), (pr['size'], 96)], col, sc, w=470)
            else: placard(im, (290, 800)[k], 1330, [('$ ?', 120)], col, sc, w=380)

    # ---------------------------------------------------------------- per ml: height bars on the wall
    def perml(im, t):
        lt_ = t - t_pm
        text(im, 'PER ML', W / 2, 140, 140, WHITE, scale=1 + 0.08 * (1 - P(t, t_pm, 0.25)))
        wall(im, 330, 1330)
        vmax = max(A['v_ml'], B['v_ml']); hmax = 700; floor = 1320
        for k, (pr, col, xp, xb) in enumerate(((A, CA, 150, 390), (B, CB, 700, 960))):
            place(im, pr['slug'], xp, 910, (820 if k == 0 else 700) * (1 + 0.02 * lt_), rot=(-1 if k == 0 else 1))
            hb = max(14, hmax * pr['v_ml'] / vmax * ease(clamp((t - t_pm - 0.1 * k) / 0.35)))
            d = ImageDraw.Draw(im); d.rounded_rectangle((xb - 70, floor - hb, xb + 70, floor), radius=14, fill=col + (255,))
            top = floor - hmax * pr['v_ml'] / vmax
            text(im, pr['ml_txt'], xb if k == 0 else xb - 30, top - 75, 110, WHITE, a=P(t, t_pm + 0.1 * k, 0.2))
        if t < t_mult: text(im, '?', 760, 450, 180, DIM, a=0.55 + 0.45 * math.sin(t * 8), scale=1 + 0.15 * math.sin(t * 8))
        else: stamp(im, pm['mult'], 760, 450, 150, t, t_mult, OX, rot=-5)

    # ---------------------------------------------------------------- end: question on the save card
    def end_card(im, t):
        t0 = t_q; hl = int((t - t0 - 0.45) / 0.7) % 2 if t >= t0 + 0.45 else -1   # 20 s frame: none lit; 22 s: one pack lit
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, 80 + 104 * k, fit(ln.strip(), 112, 1010), AMBER if k == 0 else WHITE, t, t0 + 0.06 * k)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 340, W - 30, 1470), radius=28, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        pop = 1 + 0.06 * (1 - P(t, t0, 0.2))
        for k, (pr, col, x, h0) in enumerate(((A, CA, 280, 650), (B, CB, 790, 600))):
            on = hl == k                                    # the packshots are the star: side by side, big
            place(im, pr['slug'], x, 715, h0 * pop * (1.08 if on else 1.0), rot=(-2 if k == 0 else 2))
            text(im, pr['price'], x, 1110, 124, AMBER if on else WHITE)
            text(im, pr['size'], x, 1205, 92, WHITE, 'sans:Bold')
        d.line([(80, 1255), (W - 80, 1255)], fill=(90, 90, 86, 255), width=3)
        for j, (lab, va, vb) in enumerate(spec.get('end_rows', [])):
            y = 1312 + 108 * j
            text(im, lab, W / 2, y, 92, DIM, 'sans:Bold')
            text(im, va, 140, y, 110, CA if hl == 0 else WHITE)
            text(im, vb, W - 140, y, 110, CB if hl == 1 else WHITE)
        ml = spec.get('mult_line', '29.5x PER ML')
        _pill(im, ml, W / 2, 1522, 96, OX if hl != 1 else TEAL)
        cta_block(im, 1660, t, t0 + 0.2, True, spec.get('cta_lines') or CTA_LINES)

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_q: end_card(im, t)
        elif t >= t_pm: perml(im, t)
        elif t >= t_rv: reveal(im, t)
        elif t >= cl[0]['t0']: clue(im, t, max(i for i, c in enumerate(cl) if t >= c['t0']))
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
