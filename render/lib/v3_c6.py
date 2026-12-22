"""Layout C, variant C6 'ceramide ladder' (label X-ray family), Dec 21 2026.

Luxury A vs budget B that make the SAME on-pack claim (e.g. '3 ceramides'). Cold open on cream: both photo cards big,
brand + price under each and the stake from frame 0; punch-in on A's jar + price sticker on its spoken price, then A's
own label line; hard cut to B + price, then B's label line. Act 1: both label lines stacked, ringed, giant '3 = 3'.
Act 2/3: each brand's whole ingredient list as a vertical LADDER (one rung per line); the claimed lines light on the
spoken numbers with big callouts. Turn (#12): both ladders at the edges, the same names joined by rungs, giant 'n'
+ 'OF B's N LINES / ARE ON BOTH'. Act 4: what each adds, lit on the ladders. End: question card, then a save card
(price + size, the claim's line numbers, the match line, question, caveat, Weekly Edit line); last 0.5 s = frame 0.

spec: a/b {slug, label {slug}, brand, brand_lines, price, size, total, hits [line numbers], hit_words [regex per hit],
hit_names [names], price_word, name_word?, adds {word, name, lines [line numbers], tag}, short}, shared [[a_line, b_line]...],
stake [l1, l2], claim_title, claim_big, s_say, s_b, s_a, s_turn, s_add, q_s, turn {big, l1, l2, word, same}, question,
save_q, match_line, caveat, cta_lines, credit, q_card."""
import math
from PIL import Image, ImageDraw


def layout_C6(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU = spec['turn']
    s_say, s_b, s_a, s_t, s_x, t_q = (S(spec[k]) for k in ('s_say', 's_b', 's_a', 's_turn', 's_add', 'q_s'))
    t_ap = max(0.55, tl.word(A['price_word'], 0.3, 0.9, before=S(1)))
    t_bw = max(t_ap + 0.55, tl.word(B.get('name_word', r'^cera'), t_ap + 0.2, t_ap + 1.0, before=s_say))
    t_bp = max(t_bw + 0.3, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.5, before=s_say))
    t_al = t_ap + 0.7                                   # A's own label line
    t_bl = min(t_bp + 0.65, s_say - 0.25)               # B's own label line
    t_3 = max(s_say + 0.4, tl.word(spec.get('claim_word', r'^three|^3'), s_say + 0.2, s_say + 0.7, before=s_b))

    def hits(pr, s0, s1):
        out, prev = [], s0 + 0.25
        for k, pat in enumerate(pr['hit_words']):
            x = max(prev + 0.25, tl.word(pat, prev - 0.1, prev + 0.4, before=s1)); out.append(x); prev = x
        return out
    hb, ha = hits(B, s_b, s_a), hits(A, s_a, s_t)
    t_same = s_t + 0.05
    t_big = max(t_same + 0.7, tl.word(TU.get('word', r'^sixteen|^16'), s_t + 0.4, s_t + 1.2, before=s_x))
    t_on = max(t_big + 0.4, tl.word(TU.get('word2', r'^match'), t_big + 0.2, t_big + 1.2, before=s_x))
    t_xa = max(s_x + 0.3, tl.word(A['adds']['word'], s_x + 0.2, s_x + 0.7, before=t_q))
    t_xb = max(t_xa + 0.7, tl.word(B['adds']['word'], t_xa + 0.4, t_xa + 1.4, before=t_q))
    t_save = t_q + spec.get('q_card', 1.3)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_ap, 'whoosh', 0.6), (t_ap + 0.05, 'slam', 0.8), (t_al, 'pop', 0.7), (t_bw, 'whoosh', 0.8),
                     (t_bp, 'slam', 0.8), (t_bl, 'pop', 0.7), (s_say - 0.05, 'whoosh', 0.9), (t_3, 'slam', 1.0),
                     (s_b - 0.05, 'whoosh', 1.0), (s_a - 0.05, 'whoosh', 1.0), (t_same, 'slam', 0.9), (t_big, 'slam', 1.0),
                     (t_on, 'pop', 0.8), (s_x - 0.05, 'whoosh', 1.0), (t_xa, 'pop', 0.9), (t_xb, 'pop', 0.9),
                     (t_q - 0.05, 'whoosh', 1.0), (t_q + 0.2, 'slam', 0.9), (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for x in hb + ha: tl.fx(x, 'tick', 0.8)
    for j in range(6): tl.fx(s_b + 0.05 + 0.1 * j, 'tick', 0.35); tl.fx(s_a + 0.05 + 0.1 * j, 'tick', 0.35)
    CA, CB = tuple(spec.get('col_a', (112, 84, 156))), tuple(spec.get('col_b', (22, 96, 168)))
    DIM, RUNG = (196, 194, 186), (78, 80, 80)

    # ------------------------------------------------------------ cold open (cream)
    def heads(im, t, top=True):
        text(im, spec['stake'][0], W / 2, 120, fit(spec['stake'][0], 140, 1000), INK)
        text(im, spec['stake'][1], W / 2, 252, fit(spec['stake'][1], 108, 1064, 'sans:Bold'), OX, 'sans:Bold')

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap else 2 if t < t_bw else 3)
        if shot == 1:                                   # frame 0: both jars, brand + price under each, the stake on top
            z = 1 + 0.03 * t; e = 1 + 0.06 * (1 - P(t, 0, 0.3)); heads(im, t)
            for k, pr in enumerate((A, B)):
                cx = 330 + 440 * k; cy = 650 + 90 * k
                place(im, pr['slug'], cx, cy, fh(pr['slug'], 620, 700) * z * e, rot=(-2 if k == 0 else 2))
            for k, pr in enumerate((A, B)):
                cx = 275 + 530 * k
                bl = pr.get('brand_lines') or [pr['brand']]
                for j, ln in enumerate(bl):
                    text(im, ln, cx, 1150 + 96 * j - 48 * (len(bl) - 1), fit(ln, 96, 500, 'sans:Bold'), INK, 'sans:Bold')
                text(im, pr['price'], cx, 1350, fit(pr['price'], 150, 500), CA if k == 0 else CB)
        elif shot == 2:                                 # A big, price sticker; then A's own label line
            lt_ = t - t_ap
            if t < t_al:
                place(im, A['slug'], W / 2, 820, fh(A['slug'], 1000, 1000) * (1.0 + 0.05 * lt_), rot=-1)
                sticker(im, f"{A['price']} · {A['size']}", W / 2, 1390, 110, t, t_ap, CA, rot=-4)
            else:
                hh = fh(A['slug'], 1000, 1000) * (1.45 + 0.05 * (t - t_al)); place(im, A['slug'], W / 2 + 60, 820 - 0.12 * hh, hh, rot=1, shadow=False)
                ImageDraw.Draw(im).rectangle((0, 0, W, 330), fill=CREAM + (235,))
                sticker(im, f"{A['price']} · {A['size']}", W / 2, 1390, 110, t, t_al, CA, rot=3)
            heads(im, t)
        else:                                           # hard cut: B big + price; then B's own label line
            lt_ = t - t_bw
            if t < t_bl:
                place(im, B['slug'], W / 2, 860, fh(B['slug'], 900, 860) * (1.0 + 0.05 * lt_), rot=1)
                if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1390, 110, t, t_bp, CB, rot=4)
                else: text(im, B['brand'], W / 2, 1390, 120, CB)
            else:
                hh = fh(B['slug'], 1000, 1000) * (1.45 + 0.05 * (t - t_bl)); place(im, B['slug'], W / 2 - 40, 820 - 0.05 * hh, hh, rot=-1, shadow=False)
                ImageDraw.Draw(im).rectangle((0, 0, W, 330), fill=CREAM + (235,))
                sticker(im, f"{B['price']} · {B['size']}", W / 2, 1390, 110, t, t_bl, CB, rot=-3)
            heads(im, t)

    t_sw = t_3; t_eq = max(t_3 + 0.6, min(s_b - 0.5, t_3 + 0.7))

    def act_say(im, t):                                 # A's claim line, then B's, full width; then both jars + 3 = 3
        slam(im, spec.get('claim_title', 'BOTH JARS SAY'), W / 2, 110, 110, INK, t, s_say)
        if t < t_eq:
            k = 0 if t < t_sw else 1; pr, col, t0 = ((A, CA, s_say), (B, CB, t_sw))[k]; lt_ = t - t0
            sl = 1 - ease(clamp(lt_ / 0.25))
            place(im, pr['label']['slug'], W / 2 + (1 if k else -1) * 900 * sl, 560, fh(pr['label']['slug'], 1050, 420) * (1 + 0.04 * lt_), rot=(-1 if k == 0 else 1))
            for j, q in enumerate(pr['label']['quote'].split('|')):
                rise(im, q, W / 2, 860 + 115 * j, fit(q, 112, 1010, 'sans:Bold'), col, t, t0 + 0.1 + 0.06 * j, 'sans:Bold')
            _pill(im, pr.get('short', pr['brand']), W / 2, 1150 + 115 * (len(pr['label']['quote'].split('|')) - 2), 96, col, a=P(t, t0 + 0.15, 0.2))
            if k == 1: _pill(im, '= ' + A['label'].get('short_q', 'SAME CLAIM'), W / 2, 1300, 92, INK, a=P(t, t0 + 0.3, 0.2))
        else:
            lt_ = t - t_eq
            for k, pr in enumerate((A, B)):
                cx = 290 + 500 * k
                place(im, pr['slug'], cx, 520, fh(pr['slug'], 470, 480) * (1 + 0.04 * lt_) * (1 + 0.06 * (1 - P(t, t_eq + 0.05 * k, 0.25))), rot=(-3 if k == 0 else 3))
                bl = pr.get('brand_lines') or [pr['brand']]
                for j, ln in enumerate(bl):
                    text(im, ln, cx, 830 + 92 * j - 46 * (len(bl) - 1), fit(ln, 96, 480, 'sans:Bold'), CA if k == 0 else CB, 'sans:Bold', a=P(t, t_eq, 0.15))
            ImageDraw.Draw(im).rounded_rectangle((W / 2 - 360, 950, W / 2 + 360, 1190), radius=34, fill=INK + (245,), outline=AMBER + (255,), width=6)
            slam(im, spec.get('claim_big', '3 = 3'), W / 2, 1070, 190, AMBER, t, t_eq)
            rise(im, spec.get('claim_sub', 'CERAMIDES'), W / 2, 1300, 110, INK, t, t_eq + 0.15, 'sans:Bold')

    # ------------------------------------------------------------ ladders (dark)
    Y0, Y1 = 400, 1440
    RH = (Y1 - Y0) / max(A['total'], B['total'])
    def rung_y(ln): return Y0 + (ln - 0.5) * RH

    def ladder(im, pr, x0, x1, t, t0, lit, a=1.0, head=True, col=AMBER):
        """one rung per label line, drawn top-down from t0; lit {line: color}"""
        d = ImageDraw.Draw(im); n = pr['total']; k = n if t >= t0 else 0          # whole ladder at once (#14: no partial state)
        for i in range(k):
            ln = i + 1; c = lit.get(ln); y = rung_y(ln)
            if c: d.rounded_rectangle((x0 - 8, y - RH / 2 + 2, x1 + 8, y + RH / 2 - 2), radius=6, fill=c + (int(255 * a),))
            else: d.rectangle((x0, y - RH / 2 + 5, x1, y + RH / 2 - 5), fill=RUNG + (int(255 * a),))
        d.line([(x0 - 14, Y0 - 6), (x0 - 14, Y0 + n * RH)], fill=DIM + (int(200 * a),), width=4)
        d.line([(x1 + 14, Y0 - 6), (x1 + 14, Y0 + n * RH)], fill=DIM + (int(200 * a),), width=4)
        if head:
            # the real jar stays the star (#13: >= 180 px wide in every frame): ~300 px, clamped inside the frame
            cx_ = min(max((x0 + x1) / 2, 195), W - 195)
            place(im, pr['slug'], cx_, Y0 - 152, fh(pr['slug'], 380, 290), a=a, shadow=False)

    def act_list(im, t, pr, s0, ts, side, col):
        """one brand's ladder (left or right), the claimed lines light on the spoken numbers, with big callouts"""
        lt_ = t - s0; left = side == 'l'
        x0, x1 = (60, 220) if left else (860, 1020)
        lit = {ln: col for ln, tt in zip(pr['hits'], ts) if t >= tt}
        ladder(im, pr, x0, x1, t, s0, lit)
        cx = 650 if left else 430; bl = pr.get('brand_lines') or [pr['brand']]
        for j, ln in enumerate(bl):
            text(im, ln, cx, 110 + 100 * j, fit(ln, 100, 600, 'sans:Bold'), WHITE, 'sans:Bold')
        hd = f"{pr['total']} LINES"
        slam(im, hd, cx, 110 + 100 * len(bl) + 15, 110, AMBER, t, s0 + 0.15)
        d = ImageDraw.Draw(im)
        if t < ts[0]:
            yy = Y0 + (pr['total'] * RH) * (((t - s0) / 0.9) % 1.0)
            d.rectangle((x0 - 30, yy - 5, x1 + 30, yy + 5), fill=AMBER + (230,))
            slam(im, spec.get('find', 'FIND THE 3'), cx, 720, fit(spec.get('find', 'FIND THE 3'), 110, 620), WHITE, t, s0 + 0.08)
            slam(im, spec.get('find2', 'CERAMIDES'), cx, 850, fit(spec.get('find2', 'CERAMIDES'), 110, 620, 'sans:Bold'), AMBER, t, s0 + 0.2, 'sans:Bold')
        for j, (ln, tt, nm) in enumerate(zip(pr['hits'], ts, pr['hit_names'])):
            if t < tt: continue
            yc = 560 + 250 * j + 60 * (len(pr.get('brand_lines') or [1]) - 1); p = P(t, tt, 0.25); ry = rung_y(ln)
            ex = x1 + 20 if left else x0 - 20; bx = 330 if left else 750
            d.line([(ex, ry), (ex + (bx - ex) * p, ry + (yc - ry) * p)], fill=col + (255,), width=5)
            text(im, f"No. {ln}", (bx + 20) if left else (bx - 20), yc - 50 + 60 * (len(pr.get('brand_lines') or [1]) - 1), 120, AMBER, anchor='l' if left else 'r', scale=1 + 0.15 * (1 - P(t, tt, 0.25)))
            text(im, nm, (bx + 20) if left else (bx - 20), yc + 55 + 60 * (len(pr.get('brand_lines') or [1]) - 1), fit(nm, 100, 700, 'sans:Bold'), WHITE, 'sans:Bold', anchor='l' if left else 'r', a=p)

    XA, XB = (880, 1010), (70, 200)                      # turn/adds: B's ladder left, A's ladder right

    def both(im, t, lit_a, lit_b, links, p_link, head=True):
        ladder(im, B, XB[0], XB[1], t, -9, lit_b, head=head); ladder(im, A, XA[0], XA[1], t, -9, lit_a, head=head)
        if links:
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            for lb, la in links:
                yb, ya = rung_y(lb), rung_y(la); p = p_link
                d.line([(XB[1] + 16, yb), (XB[1] + 16 + (XA[0] - 16 - XB[1] - 16) * p, yb + (ya - yb) * p)], fill=AMBER + (150,), width=4)
            im.alpha_composite(ov)

    def act_turn(im, t):
        lt_ = t - s_t
        cer = [x for x in spec['shared'] if x[0] in B['hits']]
        if t < t_big:
            both(im, t, {la: AMBER for lb, la in cer}, {lb: AMBER for lb, la in cer}, cer, P(t, t_same, 0.4))
            ImageDraw.Draw(im).rounded_rectangle((285, 600, 795, 1000), radius=30, fill=INK + (235,), outline=AMBER + (255,), width=5)
            slam(im, TU.get('same', 'SAME 3'), W / 2, 730, fit(TU.get('same', 'SAME 3'), 150, 460), AMBER, t, t_same)
            slam(im, TU.get('same2', 'NAMES'), W / 2, 880, fit(TU.get('same2', 'NAMES'), 110, 460), WHITE, t, t_same + 0.15)
        else:
            sh = spec['shared']
            both(im, t, {la: AMBER for lb, la in sh}, {lb: AMBER for lb, la in sh}, sh, P(t, t_big, 0.5))
            ImageDraw.Draw(im).rounded_rectangle((220, 400, 860, 1330), radius=34, fill=INK + (240,), outline=OX + (255,), width=6)
            slam(im, TU['big'], W / 2, 610, 330, OX, t, t_big)
            slam(im, TU['l1'], W / 2, 850, fit(TU['l1'], 110, 610), WHITE, t, t_big + 0.1)
            slam(im, TU.get('l1b', ''), W / 2, 965, fit(TU.get('l1b', ''), 110, 610), WHITE, t, t_big + 0.2)
            if t >= t_on:
                for j, ln in enumerate(TU['l2'].split('|')):
                    slam(im, ln, W / 2, 1100 + 110 * j, fit(ln, 110, 610, 'sans:Bold'), AMBER, t, t_on + 0.08 * j, 'sans:Bold')

    def act_add(im, t):
        lt_ = t - s_x
        la = {ln: CA for ln in A['adds']['lines']} if t >= t_xa else {}
        lb = {ln: CB for ln in B['adds']['lines']} if t >= t_xb else {}
        both(im, t, la, lb, [], 0)
        d = ImageDraw.Draw(im)
        for k, (pr, tt, col, yc, x_l) in enumerate(((A, t_xa, CA, 600, XA[0] - 20), (B, t_xb, CB, 1180, XB[1] + 20))):
            hot = t >= tt
            box = (215, yc - 220, 865, yc + 220) if k == 0 else (110, yc - 220, 970, yc + 220)
            if not hot:                                  # the real jar waits in its slot (no '?' placeholder box)
                place(im, pr['slug'], W / 2, yc, fh(pr['slug'], 560, 420) * (1 + 0.03 * (t - s_x)), rot=(-2 if k == 0 else 2))
                continue
            d.rounded_rectangle(box, radius=28, fill=(col if hot else (40, 42, 44)) + (255,), outline=(AMBER if hot else (90, 90, 86)) + (255,), width=5)
            hd = pr['adds'].get('head', f"{pr['price']} ADDS")
            text(im, hd, W / 2, yc - 145, fit(hd, 100, box[2] - box[0] - 60, 'sans:Bold'), AMBER if hot else DIM, 'sans:Bold')
            if hot:
                nl = pr['adds']['name']
                for j, ln in enumerate(nl):
                    slam(im, ln, W / 2, yc - 5 + 100 * j - 50 * (len(nl) - 1), fit(ln, 104, box[2] - box[0] - 50), WHITE, t, tt + 0.05 * j)
                lines = pr['adds']['lines']; ym = sum(rung_y(x) for x in lines) / len(lines)
                p = P(t, tt, 0.3); ex = box[2] if k == 0 else box[0]
                d.line([(ex, yc), (ex + (x_l - ex) * p, yc + (ym - yc) * p)], fill=col + (255,), width=6)
                _pill(im, pr['adds']['tag'], W / 2, yc + 158, 92, INK, a=P(t, tt + 0.15, 0.2))
            else:
                text(im, '?', W / 2, yc + 40, 150, DIM)

    def question(im, t):                                # end card 1 (cream): question, both jars, price + claim lines
        t0 = t_q; y = 130
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 120, 1000), INK, t, t0 + 0.05 * k); y += 135
        hl = int(max(0, t - t0 - 0.4) / 0.6) % 2 if t >= t0 + 0.4 else -1
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 275 + 530 * k; on = hl == k
            place(im, pr['slug'], cx, 760, fh(pr['slug'], 470, 520) * (1 + 0.06 * (1 - P(t, t0, 0.25))) * (1.06 if on else 1.0), rot=(-2 if k == 0 else 2))
            _pill(im, pr['price'], cx, 1110, 100, col, a=P(t, t0 + 0.05, 0.15))
        _pill(im, spec.get('save_mid', 'SAME 3 CERAMIDES'), W / 2, 1270, 96, OX, a=P(t, t0 + 0.2, 0.15))

    def save(im, t):                                    # end card 2 (dark): the save card
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        for j, ln in enumerate(spec['match_line'].split('|')):
            slam(im, ln, W / 2, 80 + 105 * j, fit(ln, 104, 1000, 'sans:Bold' if j else 'bod:700-normal'), AMBER if j == 0 else WHITE, t, t0 + 0.1 * j, 'sans:Bold' if j else 'bod:700-normal')
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 270, W - 30, 1170), radius=28, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        text(im, spec.get('save_head', 'THE 3 CERAMIDES'), W / 2, 340, 92, DIM, 'sans:Bold')
        for k, (pr, col, y) in enumerate(((A, CA, 545), (B, CB, 880))):
            on = hl == k
            place(im, pr['slug'], 190, y, fh(pr['slug'], 260, 260) * (1 + 0.06 * (1 - P(t, t0, 0.2))) * (1.06 if on else 1.0), rot=-2)
            l1 = f"{pr['price']} · {pr['size']}"
            text(im, l1, 680, y - 75, fit(l1, 104, 680), AMBER if on else WHITE)
            l2 = pr['save_line']
            text(im, l2, 690, y + 60, fit(l2, 104, 730, 'sans:Bold'), WHITE, 'sans:Bold')
        d.line([(80, 712), (W - 80, 712)], fill=(90, 90, 86, 255), width=3)
        sl = spec.get('save_mid2', 'SAME 3 NAMES')
        text(im, sl, W / 2, 1090, fit(sl, 110, 980), AMBER)
        for k, qq in enumerate(spec.get('save_q', 'Which jar|would you pick?').split('|')):
            text(im, qq, W / 2, 1260 + 108 * k, fit(qq, 104, 1000), WHITE)
        cv = spec.get('caveat', "A list isn't an amount.")
        text(im, cv, W / 2, 1475, fit(cv, 92, 1000, 'sans:Bold'), DIM, 'sans:Bold')
        for k, ln in enumerate(spec.get('cta_lines') or CTA_LINES):
            text(im, ln, W / 2, 1570 + 95 * k, fit(ln, 92, 1000, 'sans:Bold'), AMBER, 'sans:Bold')

    def f(t):
        if t >= loop_t:
            im = bg(t, False); cold(im, 0.0, 1); footer(im, spec['credit'], False); return im
        if t >= t_save: im = bg(t, True); save(im, t); dk = True
        elif t >= t_q: im = bg(t, False); question(im, t); dk = False
        elif t >= s_x: im = bg(t, True); act_add(im, t); dk = True
        elif t >= s_t: im = bg(t, True); act_turn(im, t); dk = True
        elif t >= s_a: im = bg(t, True); act_list(im, t, A, s_a, ha, 'r', CA); dk = True
        elif t >= s_b: im = bg(t, True); act_list(im, t, B, s_b, hb, 'l', CB); dk = True
        elif t >= s_say: im = bg(t, False); act_say(im, t); dk = False
        else: im = bg(t, False); cold(im, t); dk = False
        footer(im, spec['credit'], dk); return im
    return f
