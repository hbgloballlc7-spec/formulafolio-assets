"""Layout A, variant A7 'flip the jars' (Dec 26 2026): the La Mer vs Nivea pt 2 grammar (A1, our breakout: dark, hard
number at frame 0) rebuilt for the 14-item gate.

Icon A vs drugstore B. Cold open: the stake (multiple + shared-line claim) at >= 96 px from frame 0, both packshots
staggered/overlapping with brand + price; punch-in on A at its spoken price (sticker), hard cut to B at its name
(sticker on its price), both side by side + a size stamp. Hero A (size ringed, price sticker), hero B (same).
Per-ounce bar race (values show once the bars land) + ratio stamp. Flip: both packs squash-turn, then the two lists'
first lines fill a two-column table on the spoken words with '=' between matches. Turn (#12): giant 'n OF m' + B's
whole list as numbered tiles with the shared lines lit (drawn final at once, #14). What A adds (rows lit on the
words, 'B: NEITHER' for fairness), what B adds (same treatment). Question card (highlight cycle), save card (question
on it, caveat, CTA); the last 0.5 s returns to frame 0 (loop).

spec: a/b {slug, brand, name, price, size, per, per_txt, total, price_word, name_word, size_word}, stake [l1, l2, l3],
cold_stamp, per_title, ratio, flip_title, rows [{n, l, r, eq, word}], turn {big, l1, l2, shared [B line numbers]},
adds_a {title, rows [[label, name, word]], jar}, adds_b {title, rows}, question 'l1|l2', save_rows {a, b}, save_top,
save_q, caveat, cta_lines, credit, q_card."""
import math
from PIL import Image, ImageDraw


def layout_A7(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # renderer helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU = spec['turn']; XA, XB = spec['adds_a'], spec['adds_b']
    s1, s2, s3, s4, s5, s6, s7, s8, t_q = (S(i) for i in range(1, 10))
    CA, CB = OX, TEAL; DIM = (196, 196, 188); PANEL = (30, 33, 36)
    t_ap = max(0.55, tl.word(A['price_word'], 0.2, 0.7, before=s1))
    t_bw = max(t_ap + 0.5, tl.word(B['name_word'], t_ap + 0.2, t_ap + 0.8, before=s1))
    t_bp = max(t_bw + 0.3, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.5, before=s1))
    t_both = min(s1 - 0.3, max(t_bp + 0.8, s1 - 0.6))
    t_asz = max(s1 + 0.2, tl.word(A.get('size_word', r'^one'), s1 + 0.1, s1 + 0.5, before=s2))
    t_bsz = max(s2 + 0.2, tl.word(B.get('size_word', r'^16'), s2 + 0.1, s2 + 0.5, before=s3))
    t_flip = s5
    rows = spec['rows']; t_row = []
    for j, r in enumerate(rows):
        prev = t_row[-1] if t_row else s5
        tt = tl.word(r['word'], prev + 0.1, prev + 0.6, before=s6) if r.get('word') else prev + 0.6
        t_row.append(max(prev + 0.35, tt))
    t_same = min(s6 - 0.2, t_row[-1] + 0.6)
    t_big = s6 + 0.05
    t_xa = []
    for j, r in enumerate(XA['rows']):
        prev = t_xa[-1] if t_xa else s7
        t_xa.append(max(prev + 0.4, tl.word(r[2], prev + 0.1, prev + 0.7, before=s8) - 0.2))
    t_xb = []
    for j, r in enumerate(XB['rows']):
        prev = t_xb[-1] if t_xb else s8
        t_xb.append(max(prev + 0.4, tl.word(r[2], prev + 0.1, prev + 0.7, before=t_q) - 0.2))
    t_save = t_q + spec.get('q_card', 1.3)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_ap, 'slam', 0.8), (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8), (t_both, 'slam', 0.7),
                     (s1 - 0.05, 'whoosh', 1.0), (t_asz, 'pop', 0.8), (s1 + 0.6, 'slam', 0.7), (s2 - 0.05, 'whoosh', 1.0), (t_bsz, 'pop', 0.8),
                     (s2 + 0.5, 'slam', 0.7), (s3 - 0.05, 'whoosh', 1.0), (s3 + 0.3, 'tick', 0.7), (s3 + 0.55, 'tick', 0.7),
                     (s4 - 0.05, 'whoosh', 1.0), (s4 + 0.05, 'slam', 0.8), (s5 - 0.05, 'whoosh', 0.8),
                     *((x_, 'pop', 0.9) for x_ in t_row), (t_same, 'slam', 0.8), (s6 - 0.05, 'whoosh', 1.0), (t_big, 'slam', 1.0),
                     (s7 - 0.05, 'whoosh', 1.0), *((x_, 'pop', 0.9) for x_ in t_xa), (s8 - 0.05, 'whoosh', 1.0),
                     *((x_, 'pop', 0.9) for x_ in t_xb), (t_q - 0.05, 'whoosh', 1.0), (t_q + 0.2, 'slam', 0.8),
                     (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    t_rat = s3 + 1.25
    t_pa = max(s3 + 0.6, tl.word(r'^22|^twenty', s3, s3 + 0.6, before=s4))
    t_pb = max(t_pa + 0.9, tl.word(r'^\$?1|^dollar|^a$', t_pa + 0.8, t_pa + 1.6, before=s4))
    tl.fx(t_pb, 'pop', 0.8)
    tl.fx(t_rat, 'slam', 0.9)

    def stake(im, n=3):
        L = spec['stake']
        text(im, L[0], W / 2, 110, max(96, fit(L[0], 132, 1010)), WHITE)
        if n > 1:
            for j, ln in enumerate(L[1:]):
                text(im, ln, W / 2, 245 + 112 * j, max(96, fit(ln, 104, 1010, 'sans:Bold')), AMBER, 'sans:Bold')

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap else 2 if t < t_bw else 3 if t < t_both else 4)
        if shot == 1:                                     # frame 0: stake + staggered overlapping packs + labels
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            place(im, A['slug'], 360, 760, fh(A['slug'], 640, 560) * z * e, rot=-3)
            place(im, B['slug'], 810, 900, fh(B['slug'], 420, 720) * z * e, rot=3)
            stake(im)
            _pill_in(im, f"{A['brand']} {A['price']}", 330, 1090, 96, CA)
            _pill_in(im, f"{B['brand']} {B['price']}", 720, 1290, 96, CB)
        elif shot == 2:                                   # punch-in on A + price sticker
            lt_ = t - t_ap
            place(im, A['slug'], W / 2, 780, fh(A['slug'], 1040, 820) * (1.0 + 0.05 * lt_), rot=-1)
            stake(im, 1)
            sticker(im, f"{A['price']} · {A['size']}", W / 2, 1250, 120, t, t_ap, CA, rot=-4)
        elif shot == 3:                                   # hard cut to B + its sticker
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 720, fh(B['slug'], 900, 900) * (1.0 + 0.05 * lt_), rot=1)
            text(im, B['brand'], W / 2, 140, fit(B['brand'], 150, 1000), WHITE)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1250, 120, t, t_bp, CB, rot=4)
            else: text(im, B['size'], W / 2, 1250, 120, WHITE)
        else:                                             # both side by side + size stamp
            lt_ = t - t_both
            for k, pr in enumerate((A, B)):
                cx = 280 + 520 * k
                place(im, pr['slug'], cx, 720, fh(pr['slug'], 500, 640) * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
                text(im, pr['price'], cx, 1120, 120, AMBER if k == 0 else WHITE)
            stake(im, 1)
            stamp(im, spec.get('cold_stamp', ''), W / 2, 1250, 100, t, t_both, OX, rot=-3)

    def hero(im, t, pr, t0, t_sz, side, col):
        lt_ = t - t0
        x = W / 2 + side * 700 * (1 - ease(clamp(lt_ / 0.35)))
        place(im, pr['slug'], x, 780, fh(pr['slug'], 880, 700) * (1 + 0.05 * lt_), rot=-side * 1.5)
        text(im, pr['brand'], W / 2, 120, fit(pr['brand'], 140, 1000), WHITE)
        text(im, pr['name'], W / 2, 245, max(92, fit(pr['name'], 96, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        sz = pr['size']; slam(im, sz, W / 2, 1240, 150, AMBER, t, t_sz)
        if t >= t_sz:
            sw = bod(150, '700-normal').getlength(sz)
            ring(im, (W / 2 - sw / 2, 1175, W / 2 + sw / 2, 1305), t, t_sz + 0.25, AMBER_D, 10)
        sticker(im, pr['price'], W / 2 - side * 300, 560, 120, t, t0 + 0.25, col, rot=7 * side)

    def per(im, t):
        t0 = s3; lt_ = t - t0
        text(im, spec.get('per_title', 'PRICE PER OUNCE'), W / 2, 120, max(96, fit(spec.get('per_title', 'PRICE PER OUNCE'), 112, 1000)), WHITE)
        mx = max(A['per'], B['per']); d = ImageDraw.Draw(im)
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            y = 470 + k * 420; ts = t0 + 0.15 + 0.25 * k
            place(im, pr['slug'], 175, y, fh(pr['slug'], 290, 330) * (1 + 0.03 * lt_), rot=(-2 if k == 0 else 2))
            text(im, pr['brand'], 360, y - 120, max(92, fit(pr['brand'], 96, 680, 'sans:Bold')), WHITE, 'sans:Bold', anchor='l')
            gr = ease(clamp((t - ts) / 0.45)) if t >= ts else 0
            wbar = max(24, 680 * pr['per'] / mx) * gr
            if wbar > 4: d.rounded_rectangle((360, y - 40, 360 + wbar, y + 40), radius=36, fill=col + (255,))
            if gr >= 1: text(im, f"{pr['per_txt']}/OZ", 360, y + 120, 104, AMBER, anchor='l', a=P(t, ts + 0.45, 0.15))
            spk = t_pa if k == 0 else t_pb
            if gr >= 1 and spk <= t < spk + 0.9:          # the row whose price is being spoken flashes
                d.rounded_rectangle((20, y - 205, W - 20, y + 195), radius=30, outline=AMBER + (255,), width=8)
        if t >= t_rat: stamp(im, spec['ratio'], W / 2, 1200, 120, t, t_rat, AMBER_D, rot=-4)

    def flip(im, t):                                      # both packs squash-turn
        t0 = s4; p = clamp((t - t0) / 0.7); sq = abs(math.cos(p * math.pi))
        for k, pr in enumerate((A, B)):
            s_ = _scaled(pr['slug'], int(fh(pr['slug'], 460, 700)) // 4 * 4)
            s_ = s_.resize((max(1, int(s_.width * max(0.6, sq))), s_.height), Image.BILINEAR)
            _paste(im, s_, int(280 + k * 520 - s_.width / 2), int(780 - s_.height / 2))
            text(im, pr['brand'], 280 + k * 520, 1240, max(92, fit(pr['brand'], 100, 480, 'sans:Bold')), WHITE, 'sans:Bold')
        slam(im, spec.get('flip_title', 'FLIP TO THE LISTS'), W / 2, 160, fit(spec.get('flip_title', 'FLIP TO THE LISTS'), 120, 1000), WHITE, t, t0)

    def table(im, t):                                     # first lines, two columns, filled on the spoken words
        lt_ = t - s5; d = ImageDraw.Draw(im)
        evts = [x for x in t_row if t >= x]; last = evts[-1] if evts else None
        for k, pr in enumerate((A, B)):
            cx = 280 + 520 * k
            pop = 0.06 * (1 - P(t, last, 0.3)) if last else 0
            place(im, pr['slug'], cx, 330, fh(pr['slug'], 400, 340) * (1 + 0.02 * lt_ + pop), rot=(-2 if k == 0 else 2))
            text(im, pr['brand'], cx, 570, max(92, fit(pr['brand'], 100, 480, 'sans:Bold')), AMBER, 'sans:Bold')
        d.rounded_rectangle((24, 650, W - 24, 650 + 230 * len(rows) + 50), radius=28, fill=PANEL + (255,))
        for j, (r, tt) in enumerate(zip(rows, t_row)):
            y = 790 + j * 230
            if t < tt - 0.02:
                for k in range(2):
                    d.rounded_rectangle((44 + 516 * k, y - 85, 44 + 516 * k + 476, y + 85), radius=24, outline=(80, 84, 86, 255), width=4)
                    text(im, r['n'], 282 + 516 * k, y, 92, (90, 94, 96), 'sans:Bold')
                continue
            p = P(t, tt, 0.25); hot = r.get('eq')
            for k, nm in enumerate((r['l'], r['r'])):
                x0 = 44 + 516 * k
                d.rounded_rectangle((x0, y - 85, x0 + 476, y + 85), radius=24,
                                    fill=((AMBER if hot else (52, 56, 60)) if p >= 1 else (52, 56, 60)) + (255,), outline=WHITE + (int(200 * p),), width=3)
                lines = nm.split('|')
                for i, ln in enumerate(lines):
                    yy = y + (i - (len(lines) - 1) / 2) * 92
                    text(im, ln, x0 + 238, yy, max(92, fit(ln, 100, 440, 'sans:Bold')), INK if (hot and p >= 1) else WHITE, 'sans:Bold', a=p)
            if hot and p >= 1: text(im, '=', W / 2, y, 120, WHITE, 'bod:700-normal')
        if t >= t_same:
            _pill(im, 'SAME No. 1 + No. 2', W / 2, 1240, 96, OX, a=P(t, t_same, 0.2))

    def turn(im, t):
        lt_ = t - s6
        slam(im, TU['big'], W / 2, 250, 290, AMBER, t, t_big)
        text(im, TU['l1'], W / 2, 470, max(96, fit(TU['l1'], 110, 1000, 'sans:Bold')), WHITE, 'sans:Bold', a=P(t, t_big + 0.1, 0.2))
        text(im, TU['l2'], W / 2, 590, max(96, fit(TU['l2'], 110, 1000, 'sans:Bold')), WHITE, 'sans:Bold', a=P(t, t_big + 0.2, 0.2))
        d = ImageDraw.Draw(im); sh = set(TU['shared']); n = B['total']; per_row = 8; tw, th, gap = 122, 120, 8
        x0 = (W - (per_row * tw + (per_row - 1) * gap)) / 2
        for i in range(n):
            r_, c_ = divmod(i, per_row); x = x0 + c_ * (tw + gap); y = 690 + r_ * (th + gap)
            on = (i + 1) in sh
            pulse = on and t >= t_big + 0.5 and int((t - t_big - 0.5) / 0.5) % 2 == 0
            d.rounded_rectangle((x - (6 if pulse else 0), y - (6 if pulse else 0), x + tw + (6 if pulse else 0), y + th + (6 if pulse else 0)), radius=16,
                                fill=((AMBER_D if pulse else CB) if on else (52, 56, 60)) + (255,),
                                outline=(AMBER if on else (80, 84, 86)) + (255,), width=6 if on else 2)
            text(im, str(i + 1), x + tw / 2, y + th / 2, 92, WHITE if on else (150, 152, 150), 'sans:Bold')
        place(im, B['slug'], 300, 1180, fh(B['slug'], 300, 420) * (1 + 0.04 * lt_), rot=2)
        place(im, A['slug'], 780, 1200, fh(A['slug'], 400, 330) * (1 + 0.04 * lt_), rot=-2)

    def adds(im, t, pr, X, tx, other, col, oc):
        lt_ = t - (s7 if pr is A else s8); d = ImageDraw.Draw(im)
        slam(im, X['title'], W / 2, 110, fit(X['title'], 124, 1000), WHITE, t, s7 if pr is A else s8)
        place(im, pr['slug'], W / 2, 420, fh(pr['slug'], 560, 420) * (1 + 0.04 * lt_), rot=(-2 if pr is A else 2))
        for j, ((lab, name, _), tt) in enumerate(zip(X['rows'], tx)):
            y = 780 + j * 245; hot = t >= tt
            d.rounded_rectangle((36, y - 115, W - 36, y + 115), radius=28, fill=(col if hot else (38, 42, 46)) + (255,),
                                outline=(AMBER if hot else (80, 84, 86)) + (255,), width=5)
            text(im, lab, W / 2, y - 52, max(92, fit(lab, 92, 960, 'sans:Bold')), AMBER if hot else DIM, 'sans:Bold')
            if hot: slam(im, name, W / 2, y + 50, max(96, fit(name, 108, 960)), WHITE, t, tt)
            else: text(im, '?', W / 2, y + 50, 110, DIM)
        if t >= tx[-1] + 0.35:                            # fairness: the other list, same check
            _pill(im, f"{other['brand']}: NEITHER", W / 2, 1230, 96, oc, a=P(t, tx[-1] + 0.35, 0.2))
        elif X.get('jar') and t >= tx[0] + 0.3:
            _pill(im, X['jar'], W / 2, 1230, 96, (70, 74, 78), a=P(t, tx[0] + 0.3, 0.2))

    def question(im, t):
        t0 = t_q; hl = int(max(0, t - t0 - 0.4) / 0.7) % 2 if t >= t0 + 0.4 else -1
        y = 130
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 132, 1000), WHITE, t, t0 + 0.05 * k); y += 150
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 280 + 520 * k; on = hl == k
            place(im, pr['slug'], cx, 760, fh(pr['slug'], 480, 560) * (1.07 if on else 1.0) * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=(-2 if k == 0 else 2))
            text(im, pr['price'], cx, 1130, 124 if on else 112, AMBER if on else WHITE)
            _pill(im, f"{pr['per_txt']}/OZ", cx, 1260, 92, col)

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        slam(im, spec.get('save_top', spec['ratio']), W / 2, 110, fit(spec.get('save_top', spec['ratio']), 120, 1000), AMBER, t, t0)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 200, W - 30, 1000), radius=28, fill=(26, 29, 32, 255), outline=AMBER + (255,), width=4)
        for k, (pr, col, y, rows_) in enumerate(((A, CA, 400, spec['save_rows']['a']), (B, CB, 800, spec['save_rows']['b']))):
            on = hl == k
            place(im, pr['slug'], 190, y, fh(pr['slug'], 300, 330) * (1.06 if on else 1.0), rot=-2)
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
        elif t >= s8: adds(im, t, B, XB, t_xb, A, CB, CA)
        elif t >= s7: adds(im, t, A, XA, t_xa, B, CA, CB)
        elif t >= s6: turn(im, t)
        elif t >= s5: table(im, t)
        elif t >= s4: flip(im, t)
        elif t >= s3: per(im, t)
        elif t >= s2: hero(im, t, B, s2, t_bsz, 1, CB)
        elif t >= s1: hero(im, t, A, s1, t_asz, -1, CA)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
