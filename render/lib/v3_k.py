"""Layout K 'What $X Buys' (Dec 28 2026, new layout): one icon jar at its sticker price vs the stack of drugstore
units the same money buys. Dark.

Cold open: the stake (claim, >= 96 px) over the icon jar (left) and a fan of N foil units (right) from frame 0, brand +
price pills under them; punch-in on A at its spoken price (sticker: price + size), hard cut to B at its name (sticker on
its price). Act 1 'the stack': A on a plinth with its price; B units drop in one at a time on the right, a big 'x n'
shows the units landed so far (true at every instant), then '= $total' once the last lands. Act 2 'volume': two
measuring columns (A's volume vs N x B's volume) filled to scale, values shown only once settled, packshots at the base.
Act 3 per-unit bars + ratio stamp. Turn (#12): 'n OF m' + the shared line numbers as chips (drawn final at once).
What A adds / what B adds (rows lit on the words, '<other>: NONE' for fairness). Question card, save card (question on
it, caveat, CTA); the last 0.5 s returns to frame 0 (loop).

spec: a/b {slug, brand, name, price, size, ml, per, per_txt, price_word, name_word}, n_units, total_txt, stake [l1, l2, l3],
stack_title, vol_title, vol_word, per_title, per_unit ('ML'), ratio, turn {big, l1, l2, chips [...]},
adds_a {title, rows [[label, name, word]]}, adds_b {...}, question 'l1|l2', save_rows {a, b}, save_top, save_q, caveat,
cta_lines, credit, q_card."""
import math
from PIL import Image, ImageDraw


def layout_K(spec, tl, G):
    g = globals()
    for k, v in G.items():
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU = spec['turn']; XA, XB = spec['adds_a'], spec['adds_b']
    s1, s2, s3, s4, s5, s6, s7, t_q = (S(i) for i in range(1, 9))
    N = spec['n_units']
    CA, CB = TEAL, OX; DIM = (196, 196, 188); PANEL = (30, 33, 36)
    t_ap = max(0.55, min(0.85, tl.word(A['price_word'], 0.2, 0.85, before=s1)))
    t_ap2 = t_ap + 0.75
    t_bw = max(t_ap2 + 0.4, s1)
    t_bp = max(t_bw + 0.35, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.6, before=s2))
    t_drop = [s2 + 0.15 + 0.28 * i for i in range(N)]
    t_tot = t_drop[-1] + 0.4
    t_vol = max(s3 + 0.1, tl.word(spec.get('vol_word', r'^five|^500'), s3, s3 + 0.3, before=s4))
    t_volb = t_vol + 0.55
    t_rat = max(s4 + 0.9, tl.word(r'^eleven|^11', s4, s4 + 0.9, before=s5))
    t_big = s5 + 0.05
    t_xa = []
    for j, r in enumerate(XA['rows']):
        prev = t_xa[-1] if t_xa else s6
        t_xa.append(max(prev + 0.4, tl.word(r[2], prev + 0.1, prev + 0.7, before=s7) - 0.2))
    t_xb = []
    for j, r in enumerate(XB['rows']):
        prev = t_xb[-1] if t_xb else s7
        t_xb.append(max(prev + 0.4, tl.word(r[2], prev + 0.1, prev + 0.7, before=t_q) - 0.2))
    t_save = t_q + spec.get('q_card', 1.3)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_ap, 'slam', 0.8), (t_ap2, 'whoosh', 0.7), (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8),
                     (s2 - 0.05, 'whoosh', 1.0), *((x_, 'pop', 0.9) for x_ in t_drop), (t_tot, 'slam', 0.9),
                     (s3 - 0.05, 'whoosh', 1.0), (t_vol, 'tick', 0.8), (t_volb, 'slam', 0.8),
                     (s4 - 0.05, 'whoosh', 1.0), (s4 + 0.3, 'tick', 0.7), (s4 + 0.55, 'tick', 0.7), (t_rat, 'slam', 0.9),
                     (s5 - 0.05, 'whoosh', 1.0), (t_big, 'slam', 1.0),
                     (s6 - 0.05, 'whoosh', 1.0), *((x_, 'pop', 0.9) for x_ in t_xa), (s7 - 0.05, 'whoosh', 1.0),
                     *((x_, 'pop', 0.9) for x_ in t_xb), (t_q - 0.05, 'whoosh', 1.0), (t_q + 0.2, 'slam', 0.8),
                     (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)

    def pill(im, s, cx, cy, col, a=1.0, size=96, maxw=1000):
        while size > 92 and sans(size, 'Bold').getlength(s) + size > maxw: size -= 2
        _pill_in(im, s, cx, cy, size, col, a=a)

    def stake(im, n=3):
        L = spec['stake']
        text(im, L[0], W / 2, 115, max(96, fit(L[0], 136, 1010)), WHITE)
        if n > 1:
            for j, ln in enumerate(L[1:]):
                text(im, ln, W / 2, 250 + 112 * j, max(96, fit(ln, 106, 1010, 'sans:Bold')), AMBER, 'sans:Bold')

    def fan(im, t, cx, cy, h, spread=96, z=1.0, n=None):
        n = N if n is None else n
        for i in range(n):
            off = i - (N - 1) / 2
            place(im, B['slug'], cx + off * spread, cy + abs(off) * 14, h * z, rot=-off * 7)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap else 2 if t < t_ap2 else 4 if t < t_bw else 3)
        if shot == 1:                                     # frame 0: stake + jar + fan of N units + pills
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            place(im, A['slug'], 300, 880, fh(A['slug'], 460, 460) * z * e, rot=-3)
            fan(im, t, 780, 860, 880 * e, 76, z)
            stake(im)
            pill(im, f"{A['brand']} {A['price']}", 300, 1310, CA, maxw=620)
            pill(im, f"{N} x {B['price']}", 780, 1430, CB, maxw=620)
        elif shot == 2:                                   # punch-in on A + price sticker
            lt_ = t - t_ap
            place(im, A['slug'], W / 2, 790, fh(A['slug'], 980, 760) * (1.0 + 0.05 * lt_), rot=-1)
            stake(im, 1)
            sticker(im, f"{A['price']} · {A['size']}", W / 2, 1250, 120, t, t_ap, CA, rot=-4)
        elif shot == 4:                                   # A slides left, its size slams on the right
            lt_ = t - t_ap2
            place(im, A['slug'], 280, 760, fh(A['slug'], 470, 600) * (1.0 + 0.04 * lt_), rot=-2)
            stake(im, 1)
            slam(im, A['size'], 800, 680, 140, AMBER, t, t_ap2 + 0.1)
            slam(im, '1 JAR', 800, 850, 120, WHITE, t, t_ap2 + 0.25)
            pill(im, f"{A['brand']} {A['price']}", W / 2, 1200, CA, maxw=700)
        else:                                             # hard cut to one B unit + its sticker
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 740, 900 * (1.0 + 0.05 * lt_), rot=2)
            text(im, B['brand'], W / 2, 140, fit(B['brand'], 150, 1000), WHITE)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1250, 120, t, t_bp, CB, rot=4)
            else: text(im, B['size'], W / 2, 1250, 120, WHITE)

    def stack(im, t):                                     # act 1: what the same money buys
        lt_ = t - s2; d = ImageDraw.Draw(im)
        slam(im, spec.get('stack_title', f"WHAT {A['price']} BUYS"), W / 2, 115, fit(spec.get('stack_title', f"WHAT {A['price']} BUYS"), 130, 1000), WHITE, t, s2)
        place(im, A['slug'], 230, 640, fh(A['slug'], 390, 390) * (1 + 0.03 * lt_), rot=-2)
        text(im, A['price'], 230, 930, 120, AMBER)
        text(im, '1 JAR', 230, 1050, max(92, fit('1 JAR', 100, 360, 'sans:Bold')), WHITE, 'sans:Bold')
        landed = sum(1 for x in t_drop if t >= x)                # = tubes drawn (falling ones included)
        for i, x in enumerate(t_drop):
            if t < x: continue
            p = clamp((t - x) / 0.2); yy = 820 - 520 * (1 - ease(p))
            off = i - (N - 1) / 2
            place(im, B['slug'], 760 + off * 84, yy + abs(off) * 10, 640, rot=-off * 5)
        if landed:
            n_txt = f"x {landed}"
            text(im, n_txt, 760, 1250 if t >= t_tot else 1180, 150, AMBER if landed == N else WHITE) if t < t_tot else None
        if t >= t_tot:
            pill(im, spec['total_txt'], W / 2, 1270, CB, a=P(t, t_tot, 0.2))

    def volume(im, t):                                    # act 2: two measuring columns to scale
        lt_ = t - s3; d = ImageDraw.Draw(im)
        slam(im, spec['vol_title'], W / 2, 115, fit(spec['vol_title'], 130, 1000), WHITE, t, s3)
        top, base = 300, 1000; Hc = base - top; vmax = max(A['ml'], B['ml'] * N)
        for k, (pr, ml, col, cx) in enumerate(((A, A['ml'], CA, 290), (B, B['ml'] * N, CB, 790))):
            ts = t_vol if k == 0 else t_volb
            d.rounded_rectangle((cx - 130, top, cx + 130, base), radius=26, outline=(90, 96, 100, 255), width=5)
            for j in range(1, 10):                         # tick marks every 10%
                yy = base - Hc * j / 10; d.line([(cx - 130, yy), (cx - 100, yy)], fill=(90, 96, 100, 255), width=3)
            gr = ease(clamp((t - ts) / 0.4)) if t >= ts else 0
            hh = max(10, Hc * ml / vmax) * gr
            if hh > 4: d.rounded_rectangle((cx - 124, base - hh, cx + 124, base - 6), radius=20, fill=col + (255,))
            if gr >= 1:
                lab = f"{int(ml)} ML"
                text(im, lab, cx, base - hh - 70 if hh < Hc - 140 else top + 70, 110, AMBER if k else WHITE, a=P(t, ts + 0.4, 0.15))
        place(im, A['slug'], 290, 1170, fh(A['slug'], 300, 300) * (1 + 0.03 * lt_), rot=-2)
        fan(im, t, 790, 1170, 330, 52, 1 + 0.03 * lt_)

    def per(im, t):                                       # act 3: per-unit bars + ratio
        t0 = s4; lt_ = t - t0
        pt = spec.get('per_title', 'PRICE PER ML')
        text(im, pt, W / 2, 120, max(96, fit(pt, 112, 1000)), WHITE)
        mx = max(A['per'], B['per']); d = ImageDraw.Draw(im)
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            y = 470 + k * 400; ts = t0 + 0.15 + 0.25 * k
            if k == 0: place(im, pr['slug'], 175, y, fh(pr['slug'], 290, 330) * (1 + 0.03 * lt_), rot=-2)
            else: place(im, pr['slug'], 180, y, 330 * (1 + 0.03 * lt_), rot=90, shadow=False)
            text(im, pr['brand'], 360, y - 120, max(92, fit(pr['brand'], 96, 680, 'sans:Bold')), WHITE, 'sans:Bold', anchor='l')
            gr = ease(clamp((t - ts) / 0.45)) if t >= ts else 0
            wbar = max(24, 680 * pr['per'] / mx) * gr
            if wbar > 4: d.rounded_rectangle((360, y - 40, 360 + wbar, y + 40), radius=36, fill=col + (255,))
            if gr >= 1: text(im, pr['per_txt'], 360, y + 120, 104, AMBER, anchor='l', a=P(t, ts + 0.45, 0.15))
        if t >= t_rat: stamp(im, spec['ratio'], W / 2, 1220, 120, t, t_rat, AMBER_D, rot=-4)

    def turn(im, t):
        lt_ = t - s5; d = ImageDraw.Draw(im)
        slam(im, TU['big'], W / 2, 220, 260, AMBER, t, t_big)
        text(im, TU['l1'], W / 2, 420, max(96, fit(TU['l1'], 110, 1000, 'sans:Bold')), WHITE, 'sans:Bold', a=P(t, t_big + 0.1, 0.2))
        text(im, TU['l2'], W / 2, 535, max(96, fit(TU['l2'], 110, 1000, 'sans:Bold')), WHITE, 'sans:Bold', a=P(t, t_big + 0.2, 0.2))
        chips = TU['chips']; per_row = 4; cw, ch, gap = 232, 130, 16
        x0 = (W - (per_row * cw + (per_row - 1) * gap)) / 2
        for i, c in enumerate(chips):
            r_, c_ = divmod(i, per_row); x = x0 + c_ * (cw + gap); y = 640 + r_ * (ch + gap)
            pulse = t >= t_big + 0.5 and int((t - t_big - 0.5) / 0.45) % len(chips) == i
            e = 6 if pulse else 0
            d.rounded_rectangle((x - e, y - e, x + cw + e, y + ch + e), radius=20, fill=CA + (255,),
                                outline=AMBER + (255,), width=5)
            text(im, c, x + cw / 2, y + ch / 2, 92, WHITE, 'sans:Bold')
        place(im, A['slug'], 300, 1150, fh(A['slug'], 330, 300) * (1 + 0.04 * lt_), rot=-2)
        place(im, B['slug'], 760, 1150, 560 * (1 + 0.04 * lt_), rot=90, shadow=False)

    def adds(im, t, pr, X, tx, other, col, oc):
        t0 = s6 if pr is A else s7; lt_ = t - t0; d = ImageDraw.Draw(im)
        slam(im, X['title'], W / 2, 110, fit(X['title'], 124, 1000), WHITE, t, t0)
        if pr is A: place(im, pr['slug'], W / 2, 380, fh(pr['slug'], 400, 300) * (1 + 0.04 * lt_), rot=-2)
        else: place(im, pr['slug'], W / 2, 380, 640 * (1 + 0.04 * lt_), rot=90, shadow=False)
        rows = X['rows']; step = 225 if len(rows) > 2 else 245; y0 = 660
        for j, ((lab, name, _), tt) in enumerate(zip(rows, tx)):
            y = y0 + j * step; hot = t >= tt
            d.rounded_rectangle((36, y - 105, W - 36, y + 105), radius=28, fill=(col if hot else (38, 42, 46)) + (255,),
                                outline=(AMBER if hot else (80, 84, 86)) + (255,), width=5)
            text(im, lab, W / 2, y - 48, max(92, fit(lab, 92, 960, 'sans:Bold')), AMBER if hot else DIM, 'sans:Bold')
            if hot: slam(im, name, W / 2, y + 46, max(96, fit(name, 104, 960)), WHITE, t, tt)
            else: text(im, '?', W / 2, y + 46, 104, DIM)
        yp = y0 + len(rows) * step - 20
        if t >= tx[-1] + 0.35:                            # fairness: the other list, same check
            pill(im, f"{other['brand']}: NONE", W / 2, yp, oc, a=P(t, tx[-1] + 0.35, 0.2))

    def question(im, t):
        t0 = t_q; hl = int(max(0, t - t0 - 0.4) / 0.7) % 2 if t >= t0 + 0.4 else -1
        y = 130
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 132, 1000), WHITE, t, t0 + 0.05 * k); y += 150
        on = hl == 0
        place(im, A['slug'], 290, 760, fh(A['slug'], 420, 420) * (1.07 if on else 1.0) * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=-2)
        fan(im, t, 790, 770, 560 * (1.07 if hl == 1 else 1.0), 62)
        text(im, A['price'], 290, 1110, 124 if on else 112, AMBER if on else WHITE)
        text(im, f"{N} x {B['price']}", 790, 1110, max(96, fit(f"{N} x {B['price']}", 124 if hl == 1 else 112, 500)), AMBER if hl == 1 else WHITE)
        pill(im, A['per_txt'], 290, 1250, CA, maxw=500)
        pill(im, B['per_txt'], 790, 1250, CB, maxw=500)

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        slam(im, spec.get('save_top', spec['ratio']), W / 2, 110, fit(spec.get('save_top', spec['ratio']), 120, 1000), AMBER, t, t0)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 200, W - 30, 1000), radius=28, fill=(26, 29, 32, 255), outline=AMBER + (255,), width=4)
        for k, (pr, col, y, rows_) in enumerate(((A, CA, 400, spec['save_rows']['a']), (B, CB, 800, spec['save_rows']['b']))):
            on = hl == k
            if k == 0: place(im, pr['slug'], 200, y, fh(pr['slug'], 300, 300) * (1.06 if on else 1.0), rot=-2)
            else: fan(im, t, 200, y + 10, 330 * (1.06 if on else 1.0), 40)
            for j, ln in enumerate(rows_):
                text(im, ln, 690, y - 70 + 125 * j, max(92, fit(ln, 108 if j == 0 else 96, 600, 'bod:700-normal' if j == 0 else 'sans:Bold')),
                     (AMBER if on else WHITE) if j == 0 else DIM, 'bod:700-normal' if j == 0 else 'sans:Bold')
        d.line([(80, 600), (W - 80, 600)], fill=(90, 96, 100, 255), width=3)
        qq = spec.get('save_q', spec['question']).split('|')
        for j, ln in enumerate(qq): text(im, ln, W / 2, 1090 + 110 * j, max(92, fit(ln, 104, 1000)), WHITE)
        cv = spec.get('caveat', "A list isn't an amount.")
        text(im, cv, W / 2, 1090 + 110 * len(qq) + 20, max(92, fit(cv, 92, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        cta_block(im, 1610, t, t0 + 0.2, lines=tuple(spec.get('cta_lines', CTA_LINES)))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1)
        elif t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s7: adds(im, t, B, XB, t_xb, A, CB, CA)
        elif t >= s6: adds(im, t, A, XA, t_xa, B, CA, CB)
        elif t >= s5: turn(im, t)
        elif t >= s4: per(im, t)
        elif t >= s3: volume(im, t)
        elif t >= s2: stack(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
