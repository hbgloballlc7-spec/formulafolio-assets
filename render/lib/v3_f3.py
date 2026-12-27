"""Layout F, variant F3 'Hang Tags' (price-guess family, deep marine navy), Dec 27 2026 (proven F grammar, new composition).

Two real products, each wearing a hanging price tag turned to its blank side ('$ ?'). Which one is $X?
Cold open: both packs overlapping and big under the bold claim from frame 0, punch-in on A's printed front at 0.6 s,
hard cut to B on its spoken name, then both side by side with their tags swinging. Three clues: the products sit in
a top band, each whole ingredient list hangs as a tick tape down its own frame edge (A left, B right; one tick per
line, so the tape length is the list length) and the named line lights on the spoken word; an evidence card below
carries the rows (one-line 'same line' rows with number badges, or two-line rows: name, then A's value | B's value).
Clue 3 is the turn: its values slam in big (>= 150 px) and a bracket marks the word on A's front. Reveal: the tags
flip round to price + size on the spoken names. Per ml: A's column is a stack of B-sized blocks (one block = B's
price per ml), the per-ml prices show only once each stack has landed, the multiple is stamped on the spoken number.
End: the question over a save card (both packs, price + size, two fact rows, multiple pill, CTA), highlight
alternating every 0.7 s; the last 0.5 s returns to frame 0 (loop).

spec: a/b {slug, name, price, size, v_ml, ml_txt, total, close [x, y], name_word?, word_box? [x0, y0, x1, y1] (fractions
of the pack)}, stake [l1, l2, l3], guess, price_word, claim_word, clues [{s, title, kind same|rows, rows [[name, a_val,
b_val, word, [a_line, b_line]]], verdict?, verdict_word?, turn?}], reveal {s, words [a, b]}, perml {s, word, mult,
blocks}, q_s, question 'l1|l2', end_facts [[label, value] for A, for B], mult_line, cta_lines, credit."""
import math
from PIL import Image, ImageDraw

NAVY = (10, 24, 41); NAVY2 = (17, 38, 60); SEA = (104, 186, 196); PINK = (222, 84, 158); FOAM = (236, 244, 245)


def layout_F3(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; cl = spec['clues']
    CA, CB = SEA, PINK
    t_pa = 0.6
    t_bw = max(t_pa + 0.35, tl.word(B.get('name_word', r'^by'), 0.6, 1.4, before=S(1)) - 0.03)
    t_hang = max(t_bw + 0.6, tl.word(spec.get('price_word', r'150|fifty'), t_bw + 0.2, 2.6, before=S(1)) - 0.03)
    t_three = max(t_hang + 0.5, tl.word(spec.get('claim_word', r'^three|^3|^first'), t_hang + 0.3, 4.2, before=S(1)))
    t_both = tl.word(r'^both', t_hang + 0.3, t_three - 0.2, before=S(1))
    t_both = t_both - 0.03 if t_both < t_three - 0.25 else (t_hang + t_three) / 2
    for c in cl:
        c['t0'] = S(c['s']) - 0.05
        nxt = S(c['s'] + 1)
        c['tw'] = []
        for k, r in enumerate(c['rows']):
            lo = c['t0'] + 0.3 if k == 0 else c['tw'][-1] + 0.25
            c['tw'].append(max(lo, tl.word(r[3], lo, lo + 0.9, before=nxt) - 0.03) if r[3] else c['t0'] + 0.15 + 0.3 * k)
        if c.get('verdict'):
            c['tv'] = max(c['tw'][-1] + 0.4, tl.word(c.get('verdict_word', r'^both'), c['tw'][-1], c['tw'][-1] + 1.2, before=nxt) - 0.03)
    rv = spec['reveal']; t_rv = S(rv['s']) - 0.05
    t_ra = max(t_rv + 0.3, tl.word(rv['words'][0], t_rv + 0.2, t_rv + 1.0, before=S(rv['s'] + 1)) - 0.03)
    t_rb = max(t_ra + 0.6, tl.word(rv['words'][1], t_ra + 0.4, t_ra + 1.4, before=S(rv['s'] + 1)) - 0.03)
    pm = spec['perml']; t_pm = S(pm['s']) - 0.05
    t_mult = max(t_pm + 0.75, tl.word(pm.get('word', r'^ten|^10'), t_pm + 0.4, t_pm + 1.4, before=S(pm['s'] + 1)) - 0.03)
    t_q = S(spec['q_s']) - 0.3; loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_pa, 'whoosh', 0.6), (t_bw, 'whoosh', 0.8), (t_hang, 'slam', 1.0), (t_both, 'pop', 0.7), (t_three, 'pop', 0.8),
                     (t_rv, 'whoosh', 1.0), (t_ra, 'print', 1.0), (t_ra + 0.3, 'ding', 0.5), (t_rb, 'print', 1.0), (t_rb + 0.3, 'ding', 0.5),
                     (t_pm, 'whoosh', 1.0), (t_mult, 'slam', 1.0), (t_q, 'whoosh', 1.0), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for c in cl:
        tl.fx(c['t0'], 'whoosh', 0.8)
        for x in c['tw']: tl.fx(x, 'slam' if c.get('turn') else 'pop', 0.8)
        if c.get('tv'): tl.fx(c['tv'], 'slam', 0.8)

    # ---------------------------------------------------------------- marine backdrop
    def backdrop(t):
        im = bg(t, True)
        ov = Image.new('RGBA', (W, H), NAVY + (205,)); im.alpha_composite(ov)
        gl = _glow(1000, SEA)
        _paste(im, gl, int(W / 2 - 500 + 240 * math.sin(t * 0.43)), int(760 - 500 + 180 * math.cos(t * 0.31)))
        d = ImageDraw.Draw(im)                          # slow caustic lines (moving water light)
        for k in range(5):
            y = 300 + 260 * k + 30 * math.sin(t * 0.8 + k)
            d.line([(0, y), (W, y + 60 * math.sin(t * 0.5 + k * 1.3))], fill=SEA + (22,), width=3)
        return im

    # ---------------------------------------------------------------- hang tags
    def tag_img(lines, col, w=330):
        h = 60 + sum(int(z * 1.18) for _, z, _f in lines) + 20
        im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        c = 46                                          # clipped top corners, a punched hole, a coloured rim
        pts = [(4 + c, 4), (w + 4 - c, 4), (w + 4, 4 + c), (w + 4, h + 4), (4, h + 4), (4, 4 + c)]
        d.polygon(pts, fill=FOAM + (255,)); d.line(pts + [pts[0]], fill=col + (255,), width=8)
        d.ellipse((w / 2 + 4 - 15, 22, w / 2 + 4 + 15, 52), fill=NAVY + (255,))
        y = 70
        for s, z, fnt in lines:
            hh = int(z * 1.18)
            f = bod(z, '700-normal') if fnt == 'bod' else sans(z, 'Bold')
            while f.getlength(s) > w - 30 and z > 60: z -= 4; f = bod(z, '700-normal') if fnt == 'bod' else sans(z, 'Bold')
            d.text((w / 2 + 4, y + hh / 2), s, font=f, fill=(NAVY if fnt == 'bod' else (60, 70, 80)) + (255,), anchor='mm'); y += hh
        return im, (w / 2 + 4, 37)

    def hang(im, ax, ay, lines, col, swing=0.0, flip=1.0, w=330, drop=60):
        """tag on a string from (ax, ay); swing in degrees; flip squashes it horizontally (0 = edge-on)"""
        tg, (hx, hy) = tag_img(tuple(lines), col, w)
        sc = max(0.04, abs(flip))
        if sc < 1:
            nw = max(2, int(tg.width * sc)); tg = tg.resize((nw, tg.height), Image.BILINEAR); hx = hx * sc
        cx, cy = tg.width / 2, tg.height / 2; vx, vy = hx - cx, hy - cy
        r = tg.rotate(swing, expand=True, resample=Image.BICUBIC)
        a = math.radians(swing); ca, sa = math.cos(a), math.sin(a)
        nhx = r.width / 2 + vx * ca + vy * sa; nhy = r.height / 2 - vx * sa + vy * ca
        px, py = ax - math.sin(a) * drop, ay + math.cos(a) * drop
        ImageDraw.Draw(im).line([(ax, ay), (px, py)], fill=(220, 225, 228, 255), width=5)
        _paste(im, r, int(px - nhx), int(py - nhy))

    BLANK = (('$ ?', 120, 'bod'),)

    def header(im, l1, *rest, t=0.0, bump=-1):
        sc = 1 + 0.12 * (1 - P(t, bump, 0.25)) if bump >= 0 and t >= bump else 1.0
        text(im, l1, W / 2, 92, fit(l1, 132, 1000), AMBER)
        for k, ln in enumerate(rest):
            text(im, ln, W / 2, 206 + 104 * k, fit(ln, 100, 1010), WHITE, scale=sc)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_pa else 2 if t < t_bw else 3 if t < t_hang else 4)
        if shot == 1:                                   # frame 0: both packs big, overlapping, the claim on top
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            place(im, B['slug'], 820, 880, 940 * z * e, rot=2)
            place(im, A['slug'], 420, 1190, 440 * z * e, rot=-2)
            hang(im, 160, 420, BLANK, CA, swing=8 * math.sin(t * 5), w=250)
            header(im, *spec['stake'])
        elif shot == 2:                                 # punch-in on A's printed front
            hh = fh(A['slug'], 2300, 1400) * (1 + 0.05 * (t - t_pa)); pk = pack(A['slug']); ww = hh * pk.width / pk.height
            cz = A.get('close', [0.5, 0.6])
            place(im, A['slug'], W / 2 + (0.5 - cz[0]) * ww, 900 + (0.5 - cz[1]) * hh, hh, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 370), fill=NAVY + (235,))
            ImageDraw.Draw(im).rectangle((0, 1300, W, 1470), fill=NAVY + (215,))
            header(im, *spec['stake'])
            text(im, A['name'], W / 2, 1385, 112, WHITE)
        elif shot == 3:                                 # hard cut: B alone, close on its printed front
            hh = fh(B['slug'], 1700, 1900) * (1 + 0.05 * (t - t_bw)); pk = pack(B['slug']); ww = hh * pk.width / pk.height
            cz = B.get('close', [0.5, 0.5])
            ImageDraw.Draw(im).rectangle((0, 0, W, H), fill=(60, 20, 48, 120))
            place(im, B['slug'], W / 2 + (0.5 - cz[0]) * ww, 880 + (0.5 - cz[1]) * hh, hh, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 370), fill=NAVY + (235,))
            ImageDraw.Draw(im).rectangle((0, 1300, W, 1470), fill=NAVY + (215,))
            header(im, *spec['stake'])
            text(im, B['name'], W / 2, 1385, 112, WHITE)
        else:                                           # the hang: both packs, blank tags swinging (which?)
            lt_ = t - t_hang; land = 1 + 0.06 * (1 - P(t, t_hang, 0.25))
            hot = int(max(0, lt_ - 0.3) / 0.45) % 2 if lt_ >= 0.3 else -1
            if t < t_both:
                place(im, A['slug'], 330, 1010, 440 * land * (1.06 if hot == 0 else 1.0) * (1 + 0.02 * lt_), rot=-2)
                place(im, B['slug'], 840, 880, 860 * land * (1.05 if hot == 1 else 1.0) * (1 + 0.02 * lt_), rot=2)
            else:                                       # punch-in two-shot on 'both'
                l2 = 1 + 0.05 * (1 - P(t, t_both, 0.2)); u = t - t_both
                place(im, A['slug'], 310, 1080, 520 * l2 * (1 + 0.02 * u), rot=-1)
                place(im, B['slug'], 870, 920, 1000 * l2 * (1 + 0.02 * u), rot=1)
            hang(im, 230, 420, BLANK, CA, swing=14 * math.sin(lt_ * 4.2) * math.exp(-0.25 * lt_) + 3, w=280, drop=70)
            hang(im, 560, 420, BLANK, CB, swing=-14 * math.sin(lt_ * 4.2 + 1.1) * math.exp(-0.25 * lt_) - 3, w=280, drop=70)
            if t < t_both: sticker(im, spec.get('guess', '$150 = ?'), W / 2, 1330, 104, t, t_hang, OX, rot=-5)
            else: sticker(im, spec.get('guess', '$150 = ?'), W / 2 - 150, 1405, 104, t, t_both, OX, rot=5, s0=1.4)
            for j in range(3):                          # 'the same 3': three line chips drop in on the spoken number
                tj = t_three + 0.1 * j
                if t >= tj: badge(im, str(j + 1), 170 + 150 * j, 770 - 60 * (1 - P(t, tj, 0.2)), AMBER, P(t, tj, 0.15), 0.95)
            header(im, *spec['stake'], t=t, bump=t_three)

    # ---------------------------------------------------------------- clues: product band, tick tapes, evidence card
    XA, XB = 330, 820
    CY0, CY1 = 880, 1352

    def tape(im, x, n, lit, col, t, t0, y0=330, step=22, side=1):
        """one tick per list line, line 1 at the top; the tape length is the list length"""
        d = ImageDraw.Draw(im); a = P(t, t0, 0.25)
        for k in range(n):
            y = y0 + k * step; hot = (k + 1) in lit
            w = 62 if hot else 26
            x0, x1 = (x, x + w) if side > 0 else (x - w, x)
            d.rounded_rectangle((x0, y, x1, y + 10), radius=4, fill=((col if hot else (120, 140, 156)) + (int(255 * a),)))

    def badge(im, s, cx, cy, col, a=1.0, sc=1.0):
        r = int(62 * sc); d = ImageDraw.Draw(im)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (int(255 * a),))
        text(im, s, cx, cy - 4, int(100 * sc), NAVY, a=a)

    def clue(im, t, k):
        c = cl[k]; lt_ = t - c['t0']
        post = []
        text(im, f"CLUE {k + 1} OF {len(cl)}", W / 2, 92, 92, AMBER, 'sans:Bold')
        if c.get('tv') and t >= c['tv']: slam(im, c['verdict'], W / 2, 214, fit(c['verdict'], 124, 980), AMBER, t, c['tv'])
        else: slam(im, c['title'], W / 2, 214, fit(c['title'], 124, 980), WHITE, t, c['t0'])
        lit = [j for j, x in enumerate(c['tw']) if t >= x]
        hotp = None
        if lit and c.get('kind') == 'rows':
            r = c['rows'][lit[-1]]
            hotp = 0 if r[4][0] else (1 if r[4][1] else None)
        sz = 1 + 0.02 * lt_
        place(im, A['slug'], XA, 640, 300 * sz * (1.06 if hotp == 0 else 1.0), rot=-2)
        place(im, B['slug'], XB, 590, 590 * sz * (1.05 if hotp == 1 else 1.0), rot=2)
        la = [x for j in lit for x in ([c['rows'][j][4][0]] if c['rows'][j][4][0] else [])]
        lb = [x for j in lit for x in ([c['rows'][j][4][1]] if c['rows'][j][4][1] else [])]
        tape(im, 14, A['total'], la, CA, t, c['t0'] + 0.05, y0=330, step=13, side=1)
        tape(im, W - 14, B['total'], lb, CB, t, c['t0'] + 0.05, y0=330, step=13, side=-1)
        if c.get('turn') and lit and A.get('word_box'):   # the word on A's front: a bracket (never a ring over the print)
            pk = pack(A['slug']); hh = 300 * sz; ww = hh * pk.width / pk.height; bx = A['word_box']
            x0, y0 = XA - ww / 2 + bx[0] * ww, 640 - hh / 2 + bx[1] * hh; x1, y1 = XA - ww / 2 + bx[2] * ww, 640 - hh / 2 + bx[3] * hh
            a = P(t, c['tw'][0], 0.2); d = ImageDraw.Draw(im)
            for (p0, p1) in (((x0 - 14, y0 - 14), (x0 - 14, y1 + 14)), ((x0 - 14, y0 - 14), (x0 + 30, y0 - 14)), ((x0 - 14, y1 + 14), (x0 + 30, y1 + 14)),
                             ((x1 + 14, y0 - 14), (x1 + 14, y1 + 14)), ((x1 + 14, y0 - 14), (x1 - 30, y0 - 14)), ((x1 + 14, y1 + 14), (x1 - 30, y1 + 14))):
                d.line([p0, p1], fill=AMBER + (int(255 * a),), width=9)
        if c.get('turn') and c.get('stamp') and t >= c['tw'][0] + 0.45:   # the turn, said in one line >= 96 px
            post.append(lambda: stamp(im, c['stamp'], 450, 815, 104, t, c['tw'][0] + 0.45, OX, rot=-4))
        # evidence card
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((20, CY0, W - 20, CY1), radius=30, fill=FOAM + (250,), outline=AMBER + (255,), width=5)
        if c.get('kind') == 'same':                     # one-line rows: [n] NAME [n]
            n = len(c['rows']); rh = (CY1 - CY0 - 40) / n
            for j, r in enumerate(c['rows']):
                y = CY0 + 20 + rh * (j + 0.5)
                if t < c['tw'][j]:
                    text(im, r[0], W / 2, y, max(92, fit(r[0], 100, 740)), (150, 160, 170), a=P(t, c['t0'] + 0.1, 0.2)); continue
                a = P(t, c['tw'][j], 0.18); pop = 1 + 0.25 * (1 - P(t, c['tw'][j], 0.25))
                if c.get('tv') and t >= c['tv']:
                    d.rounded_rectangle((36, y - rh / 2 + 6, W - 36, y + rh / 2 - 6), radius=20, fill=(190, 232, 226, 255))
                elif lit and j == lit[-1]:
                    d.rounded_rectangle((36, y - rh / 2 + 6, W - 36, y + rh / 2 - 6), radius=20, fill=(255, 226, 170, int(255 * a)))
                badge(im, r[1], 96, y, CA, a, pop * 0.92)
                badge(im, r[2], W - 96, y, CB, a, pop * 0.92)
                text(im, r[0], W / 2, y, max(92, fit(r[0], 100, 740)), NAVY, a=a)
        else:                                           # two-line rows: name, then A's value | B's value
            n = len(c['rows']); rh = (CY1 - CY0 - 30) / n
            big = c.get('turn')
            for j, r in enumerate(c['rows']):
                y = CY0 + 15 + rh * j
                if t < c['tw'][j]:
                    text(im, r[0], W / 2, y + 52, 96, (150, 160, 170), 'sans:Bold', a=P(t, c['t0'] + 0.1, 0.2)); continue
                a = P(t, c['tw'][j], 0.18); hot = lit and j == lit[-1]
                if hot: d.rounded_rectangle((52, y + 8, W - 52, y + rh - 8), radius=20, fill=(255, 226, 170, int(255 * a)))
                text(im, r[0], W / 2, y + 52, 96, NAVY, 'sans:Bold', a=a)
                vz = 130 if big and r[1] and r[1].startswith('No.') else 104
                wz = 130 if big and r[2] and r[2].startswith('No.') else 104
                text(im, r[1], 275, y + 160, fit(r[1], vz, 470), (24, 104, 118), a=a, scale=1 + 0.25 * (1 - P(t, c['tw'][j], 0.25)))
                text(im, r[2], W - 275, y + 160, fit(r[2], wz, 470), (176, 40, 116), a=a, scale=1 + 0.25 * (1 - P(t, c['tw'][j] + 0.08, 0.25)))
        for fn in post: fn()

    # ---------------------------------------------------------------- reveal: the tags flip round
    def flipv(t, t0):
        if t < t0: return 1.0, False
        p = clamp((t - t0) / 0.3)
        return (1 - 2 * p, False) if p < 0.5 else (2 * p - 1, True)

    def reveal(im, t):
        lt_ = t - t_rv
        text(im, spec.get('reveal_title', 'THE ANSWER'), W / 2, 130, 140, WHITE, scale=1 + 0.08 * (1 - P(t, t_rv, 0.25)))
        hot = 0 if t < t_rb else 1
        place(im, A['slug'], 330, 1020, 470 * (1 + 0.02 * lt_) * (1.05 if hot == 0 and t >= t_ra else 1.0), rot=-2)
        place(im, B['slug'], 880, 880, 880 * (1 + 0.02 * lt_) * (1.05 if hot == 1 else 1.0), rot=2)
        for k, (pr, col, tf, ax) in enumerate(((A, CA, t_ra, 200), (B, CB, t_rb, 565))):
            sc, new = flipv(t, tf)
            sw = (4 if k == 0 else -4) + 6 * math.sin(lt_ * 3 + k) * math.exp(-0.4 * max(0, t - tf))
            if new: hang(im, ax, 290, ((pr['price'], 128, 'bod'), (pr['size'], 92, 'sans')), col, sw, sc, w=345, drop=50)
            else: hang(im, ax, 290, BLANK, col, sw, sc, w=300, drop=50)

    # ---------------------------------------------------------------- per ml: block stacks (one block = B's per ml)
    def perml(im, t):
        """two rows: A + a row of nb blocks, B + one block (each block = B's price per ml); values only once landed"""
        lt_ = t - t_pm
        text(im, 'PER ML', W / 2, 120, 140, WHITE, scale=1 + 0.08 * (1 - P(t, t_pm, 0.25)))
        nb = pm.get('blocks', 10); bw, gap, bh, x0 = 60, 4, 120, 404
        place(im, A['slug'], 205, 560, 220 * (1 + 0.02 * lt_), rot=-2)
        place(im, B['slug'], 205, 1110, 520 * (1 + 0.02 * lt_), rot=2)
        d = ImageDraw.Draw(im)
        for k in range(nb):                             # A: nb blocks slide in one after another
            tk = t_pm + 0.1 + 0.05 * k
            if t < tk: continue
            p = ease(clamp((t - tk) / 0.15)); x = x0 + k * (bw + gap) + (1 - p) * 140
            d.rounded_rectangle((x, 560 - bh / 2, x + bw, 560 + bh / 2), radius=10, fill=CA + (int(255 * p),))
        land_a = t_pm + 0.1 + 0.05 * nb
        if t >= t_pm + 0.15:
            p = ease(clamp((t - t_pm - 0.15) / 0.15)); x = x0 + (1 - p) * 140
            d.rounded_rectangle((x, 1110 - bh / 2, x + bw, 1110 + bh / 2), radius=10, fill=CB + (int(255 * p),))
        if t >= land_a + 0.1: text(im, A['ml_txt'] + ' / ML', 720, 410, 104, WHITE, a=P(t, land_a + 0.1, 0.2))
        if t >= t_pm + 0.35: text(im, B['ml_txt'] + ' / ML', 760, 1110, 104, WHITE, a=P(t, t_pm + 0.35, 0.2))
        if t >= t_mult: stamp(im, pm['mult'], W / 2, 835, 120, t, t_mult, OX, rot=-4)
        elif t >= land_a: text(im, '?', W / 2, 835, 180, (180, 200, 210), a=0.55 + 0.45 * math.sin(t * 8), scale=1 + 0.15 * math.sin(t * 8))

    # ---------------------------------------------------------------- end: question on the save card
    def end_card(im, t):
        t0 = t_q; hl = int((t - t0 - 0.45) / 0.7) % 2 if t >= t0 + 0.45 else -1
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, 80 + 104 * k, fit(ln.strip(), 112, 1010), AMBER if k == 0 else WHITE, t, t0 + 0.06 * k)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 340, W - 30, 1440), radius=28, fill=NAVY2 + (255,), outline=SEA + (255,), width=4)
        t2 = t0 + 1.6                                   # phase 2: push in + the per-ml facts replace the label facts
        if t >= t2: hl = int((t - t2) / 0.7) % 2
        pop = (1 + 0.06 * (1 - P(t, t0, 0.2))) * (1.06 if t >= t2 else 1.0) * (1 + 0.04 * (1 - P(t, t2, 0.2)) if t >= t2 else 1)
        place(im, A['slug'], 325, 700, 330 * pop * (1.08 if hl == 0 else 1.0), rot=-2)
        place(im, B['slug'], 800, 690, 640 * pop * (1.06 if hl == 1 else 1.0), rot=2)
        for k, (pr, x) in enumerate(((A, 300), (B, 800))):
            on = hl == k
            text(im, pr['price'], x, 1075, 124, AMBER if on else WHITE)
            text(im, pr['size'], x, 1170, 92, WHITE, 'sans:Bold')
        facts = spec['end_facts'] if t < t2 else [[A['ml_txt'], '/ ML'], [B['ml_txt'], '/ ML']]
        for k, (fx, col) in enumerate(((facts[0], CA), (facts[1], CB))):
            s_ = f"{fx[0]} {fx[1]}"; y = 1268 + 104 * k     # A's fact under A (left), B's under B (right)
            ImageDraw.Draw(im).rounded_rectangle((52, y - 44, 64, y + 44) if k == 0 else (W - 64, y - 44, W - 52, y + 44), radius=5, fill=col + (255,))
            text(im, s_, 84 if k == 0 else W - 84, y, 92, col if hl == k else WHITE, 'sans:Bold', anchor='l' if k == 0 else 'r')
        _pill(im, spec.get('mult_line', '10x PER ML'), W / 2, 1512, 96, OX if hl != 1 else TEAL)
        if t >= t0 + 0.12:                              # CTA lands whole (no fade: the 20 s frame must not show it ghosted)
            for i, ln in enumerate(spec.get('cta_lines') or CTA_LINES):
                text(im, ln, W / 2, 1682 + (i - 0.5) * 92 * 1.12, max(88, fit(ln, 92, 1000, 'sans:Bold')), AMBER, 'sans:Bold', scale=1 + 0.1 * (1 - P(t, t0 + 0.12 + 0.06 * i, 0.2)))

    def f(t):
        im = backdrop(t)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_q: end_card(im, t)
        elif t >= t_pm: perml(im, t)
        elif t >= t_rv: reveal(im, t)
        elif t >= cl[0]['t0']: clue(im, t, max(i for i, c in enumerate(cl) if t >= c['t0']))
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
