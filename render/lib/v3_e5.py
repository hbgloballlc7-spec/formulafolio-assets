"""Layout E, variant E5 'percent pour' (tier/price family, dark + gold), Dec 25 2026.

Luxury A vs budget B where each brand STATES the active's percent: the cheaper one states more. Cold open: both
studio photo cards staggered and overlapping (#1) with the bold claim '$13 STATES 10%. / $39 STATES 5%.' from frame 0;
punch-in on A + price sticker on its spoken price; hard cut to B + its sticker; both cards + 'READ THE %' stamp.
Act 1: A's stated % as a typeset quote beside its card; a 10-cell dose meter whose cells light all at once on the
spoken number (no partial counts, #14); 'LINE n OF N' tab. Act 2: B the same, A's meter row stays dim above it.
Turn (#12): giant '2x' / 'THE STATED %' / 'AT 1/3 THE PRICE' over both cards. Act 3: what A adds (brand photo of the
tint + its list lines lit on the spoken words, 'GOLD TINT' stamp) and B's fairness row. Act 4: per-ml bars (values
only once full) + ratio stamp. End: question card (highlight cycle), save card (question, caveat, CTA); the last
0.5 s returns to frame 0 (loop).

spec: a/b {slug, brand, short, price, size, pct, line, total, per, per_txt, price_word, name_word?, pct_word, quote [l1, l2, l3]},
a.drip (slug of A's brand photo for act 3), stake [l1, l2], s_a, s_b, s_turn, s_adds, s_per, q_s, q_card,
turn {big, l1, l2, word}, adds {title, rows [[no, name, word]], tint {text, word}, fair}, per {title, sub, word, ratio, save},
question 'l1|l2', ends {a: [..], b: [..]}, save_rows {a, b}, save_q, caveat, cta_lines, credit."""
from PIL import Image, ImageDraw

GOLD = (226, 186, 96); GOLD_D = (128, 92, 26); NIGHT = (24, 20, 14); CB = (46, 112, 150); CELL0 = (52, 50, 46)


def layout_E5(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # renderer helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU, AD, PE = spec['turn'], spec['adds'], spec['per']
    s_a, s_b, s_t, s_x, s_p, t_q = (S(spec[k]) for k in ('s_a', 's_b', 's_turn', 's_adds', 's_per', 'q_s'))
    t_ap = max(0.6, tl.word(A['price_word'], 0.3, 1.0, before=S(1)))
    t_an = min(t_ap - 0.15, max(0.55, tl.word(A.get('name_word', r'^b-?gol|^goldi'), 0.3, 0.8, before=t_ap)))   # punch-in on A's name
    t_az = t_ap + 0.8                                                                                         # 2nd punch: the label
    t_bw = max(t_ap + 0.5, tl.word(B.get('name_word', r'^ink'), t_ap + 0.2, t_ap + 0.9, before=s_a))
    t_bp = max(t_bw + 0.35, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.6, before=s_a))
    t_flip = t_bp + 0.75 if t_bp + 0.75 < s_a - 0.35 else None
    t_aq = s_a + 0.25
    t_apct = max(t_aq + 0.3, tl.word(A['pct_word'], s_a + 0.3, s_a + 1.0, before=s_b))
    t_aline = t_apct + 0.75
    t_bq = s_b + 0.2
    t_bpct = max(t_bq + 0.3, tl.word(B['pct_word'], s_b + 0.2, s_b + 0.6, before=s_t))
    t_bline = t_bpct + 0.6
    t_big = s_t + 0.05
    t_third = max(t_big + 0.6, tl.word(TU.get('word', r'^third|1/3'), t_big + 0.4, t_big + 1.3, before=s_x))
    t_xr = []
    for j, row in enumerate(AD['rows']):
        prev = t_xr[-1] if t_xr else s_x + 0.2
        t_xr.append(max(prev + 0.45, tl.word(row[2], prev + 0.1, prev + 0.7, before=s_p)))
    t_tint = max(t_xr[-1] + 0.45, tl.word(AD['tint'].get('word', r'^tint|^gold'), t_xr[-1] + 0.2, t_xr[-1] + 0.8, before=s_p))
    t_fair = min(t_xr[-1] + 0.5, t_tint - 0.2)
    t_r = max(s_p + 1.1, tl.word(PE.get('word', r'^three|^3'), s_p + 0.5, s_p + 1.4, before=t_q))
    t_save = t_q + spec.get('q_card', 1.4)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_ap, 'slam', 0.8), (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8),
                     *(((t_flip, 'slam', 0.8),) if t_flip else ()), (s_a - 0.05, 'whoosh', 1.0), (t_aq, 'pop', 0.7),
                     (t_apct, 'slam', 1.0), (t_aline, 'pop', 0.7), (s_b - 0.05, 'whoosh', 1.0), (t_bq, 'pop', 0.7),
                     (t_bpct, 'slam', 1.0), (t_bline, 'pop', 0.7), (s_t - 0.05, 'whoosh', 1.0), (t_big, 'slam', 1.0),
                     (t_third, 'slam', 0.9), (s_x - 0.05, 'whoosh', 1.0), *((x_, 'pop', 0.9) for x_ in t_xr), (t_tint, 'slam', 0.9),
                     (t_fair, 'pop', 0.7), (s_p - 0.05, 'whoosh', 1.0), (t_r, 'slam', 0.9), (t_q - 0.05, 'whoosh', 1.0),
                     (t_q + 0.2, 'slam', 0.8), (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    DIM = (200, 196, 186)

    def night(im, a=1.0):                 # warm-black tint over the dark grain
        im.alpha_composite(Image.new('RGBA', im.size, NIGHT + (int(140 * a),)))

    def stake(im):
        text(im, spec['stake'][0], W / 2, 105, max(96, fit(spec['stake'][0], 124, 1010)), WHITE)
        text(im, spec['stake'][1], W / 2, 235, max(96, fit(spec['stake'][1], 124, 1010)), GOLD)

    def meter(im, cx0, y, pct, lit, col, label, a=1.0, hot=False):
        """10-cell dose meter (1 cell = 1%); lit cells are drawn at their final count (never mid-count)"""
        d = ImageDraw.Draw(im); x0, cw, gap, hh = cx0 + 25, 72, 8, 104
        for i in range(10):
            c = (col if (lit and i < pct) else CELL0)
            d.rounded_rectangle((x0 + i * (cw + gap), y - hh / 2, x0 + i * (cw + gap) + cw, y + hh / 2), radius=14, fill=c + (int(255 * a),),
                                outline=((255, 240, 200) if (hot and lit and i < pct) else (90, 86, 80)) + (int(255 * a),), width=3)
        text(im, label, x0 - 110, y, 104, (GOLD if col == GOLD else WHITE) if lit else DIM, 'sans:Bold', a=a)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_an else 2 if t < t_bw else 3 if (t_flip is None or t < t_flip) else 4)
        night(im)
        if shot == 1:                                     # frame 0: staggered overlapping cards + claim
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            place(im, A['slug'], 355, 700, 800 * z * e, rot=-3)
            place(im, B['slug'], 735, 1000, 760 * z * e, rot=3)
            stake(im)
            text(im, A['short'], 870, 400, max(92, fit(A['short'], 104, 360, 'sans:Bold')), WHITE, 'sans:Bold')
            text(im, A['price'], 870, 520, 124, GOLD)
            text(im, B['short'], 195, 1150, max(92, fit(B['short'], 104, 360, 'sans:Bold')), WHITE, 'sans:Bold')
            text(im, B['price'], 195, 1270, 124, WHITE)
        elif shot == 2:                                   # punch-in on A + price sticker
            lt_ = t - t_an
            if t < t_az: place(im, A['slug'], W / 2, 790, 880 * (1 + 0.05 * lt_), rot=-1)
            else: place(im, A['slug'], W / 2, 640, 1400 * (1 + 0.04 * (t - t_az)), rot=-1)    # punch: the '5% Niacinamide' label line
            ImageDraw.Draw(im).rectangle((0, 0, W, 320), fill=INK + (225,))
            stake(im)
            if t >= t_ap: sticker(im, f"{A['price']} · {A['size']}", W / 2, 1270, 110, t, t_ap, GOLD_D, rot=-4)
        elif shot == 3:                                   # hard cut to B + its sticker
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 740, 820 * (1.02 + 0.05 * lt_), rot=1)
            text(im, B['brand'], W / 2, 140, max(96, fit(B['brand'], 124, 1000)), WHITE)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1270, 110, t, t_bp, CB, rot=4)
        else:                                             # both cards + stamp
            lt_ = t - t_flip
            for k, pr in enumerate((A, B)):
                cx = 280 + 520 * k
                place(im, pr['slug'], cx, 700, 600 * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
                text(im, pr['price'], cx, 1075, 112, GOLD if k == 0 else WHITE)
            stake(im)
            stamp(im, spec.get('flip', 'READ THE %'), W / 2, 1240, 104, t, t_flip, OX, rot=-3)

    def quote(im, t, t0, lines, cx, x0, x1, y0, col, hot_t):
        d = ImageDraw.Draw(im); p = P(t, t0, 0.25)
        d.rounded_rectangle((x0, y0, x1, y0 + 500), radius=30, fill=(34, 30, 24, int(255 * p)), outline=col + (int(255 * p),), width=5)
        text(im, lines[0], cx, y0 + 80, max(92, fit(lines[0], 96, x1 - x0 - 30, 'sans:Bold')), DIM, 'sans:Bold', a=p)
        if t >= hot_t: slam(im, lines[1], cx, y0 + 290, max(160, fit(lines[1], 250, x1 - x0 - 50)), col, t, hot_t)
        else: text(im, '?', cx, y0 + 290, 220, (90, 86, 80), a=p)
        if t >= hot_t + 0.1: slam(im, lines[2], W / 2, y0 + 610, max(96, fit(lines[2], 124, 1000)), WHITE, t, hot_t + 0.1)

    def line_tab(im, t, t0, pr, cx, cy, col):
        if t >= t0: _pill(im, f"LINE {pr['line']} OF {pr['total']}", cx, cy, 92, col, a=P(t, t0, 0.2))

    def act_a(im, t):
        lt_ = t - s_a; night(im)
        text(im, A['stated'][0], W / 2, 105, max(96, fit(A['stated'][0], 120, 1000)), WHITE)
        text(im, A['stated'][1], W / 2, 228, 96, DIM, 'sans:Bold')
        place(im, A['slug'], 250, 590, 540 * (1 + 0.04 * lt_), rot=-2)
        if t >= t_aq: quote(im, t, t_aq, A['quote'], 770, 500, 1044, 330, GOLD, t_apct)
        line_tab(im, t, t_aline, A, W / 2, 1075, GOLD_D)
        meter(im, 215, 1230, A['pct'], t >= t_apct, GOLD, f"{A['pct']}%" if t >= t_apct else '?', hot=True)

    def act_b(im, t):
        lt_ = t - s_b; night(im)
        text(im, B['stated'][0], W / 2, 105, max(96, fit(B['stated'][0], 120, 1000)), WHITE)
        text(im, B['stated'][1], W / 2, 228, 96, DIM, 'sans:Bold')
        place(im, B['slug'], 830, 590, 540 * (1 + 0.04 * lt_), rot=2)
        if t >= t_bq: quote(im, t, t_bq, B['quote'], 310, 36, 580, 330, (120, 196, 236), t_bpct)
        line_tab(im, t, t_bline, B, W / 2, 1075, CB)
        meter(im, 215, 1195, A['pct'], True, GOLD, f"{A['pct']}%", a=0.75)
        meter(im, 215, 1320, B['pct'], t >= t_bpct, (120, 196, 236), f"{B['pct']}%" if t >= t_bpct else '?', hot=True)

    def act_turn(im, t):
        lt_ = t - s_t; night(im)
        slam(im, TU['big'], W / 2, 300, 340, GOLD, t, t_big)
        slam(im, TU['l1'], W / 2, 545, max(96, fit(TU['l1'], 124, 1000)), WHITE, t, t_big + 0.15)
        for k, pr in enumerate((A, B)):
            cx = 280 + 520 * k; on = k == 1; tp = t_big + 0.45 + 0.35 * k
            place(im, pr['slug'], cx, 905, (560 if (on and t >= t_third) else 520) * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
            if t >= tp: _pill(im, f"{pr['pct']}% · {pr['price']}", cx, 1225, 92, CB if on else GOLD_D, a=P(t, tp, 0.2))
        if t >= t_third: slam(im, TU['l2'], W / 2, 1345, max(96, fit(TU['l2'], 116, 1010)), GOLD, t, t_third)

    def act_adds(im, t):
        lt_ = t - s_x; night(im)
        text(im, AD['title'], W / 2, 105, max(96, fit(AD['title'], 120, 1000)), WHITE)
        place(im, A['drip'], W / 2, 545, 640 * (1 + 0.04 * lt_), rot=-1)
        if t >= t_tint: stamp(im, AD['tint']['text'], W / 2, 800, 116, t, t_tint, GOLD_D, rot=-4)
        d = ImageDraw.Draw(im)
        for j, ((no, name, _), tt) in enumerate(zip(AD['rows'], t_xr)):
            y = 1000 + j * 155; hot = t >= tt
            d.rounded_rectangle((36, y - 68, W - 36, y + 68), radius=24, fill=(GOLD_D if hot else (44, 40, 34)) + (255,),
                                outline=(GOLD if hot else (90, 86, 80)) + (255,), width=4)
            text(im, no, 185, y, max(92, fit(no, 96, 270, 'sans:Bold')), WHITE if hot else DIM, 'sans:Bold')
            d.line([(345, y - 46), (345, y + 46)], fill=(255, 240, 200, 160) if hot else (90, 86, 80, 255), width=3)
            if hot: text(im, name, 380, y, max(92, fit(name, 100, 640, 'sans:Bold')), WHITE, 'sans:Bold', anchor='l')
            else: text(im, '?', 600, y, 100, DIM)
        if t >= t_fair:                                   # fairness: B's own list, same check
            p = P(t, t_fair, 0.25); y = 1305
            d.rounded_rectangle((36, y - 70, W - 36, y + 70), radius=24, fill=CB + (int(255 * p),))
            text(im, AD['fair'], W / 2, y, max(92, fit(AD['fair'], 100, 980, 'sans:Bold')), WHITE, 'sans:Bold', a=p)

    def act_per(im, t):
        lt_ = t - s_p; night(im)
        text(im, PE['title'], W / 2, 105, 124, WHITE)
        text(im, PE['sub'], W / 2, 225, max(96, fit(PE['sub'], 100, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        d = ImageDraw.Draw(im); mx = max(A['per'], B['per']); x0, x1 = 420, 1040
        g0 = s_p + 0.2; gr = ease(clamp((t - g0) / 0.7)) if t >= g0 else 0       # both bars grow together
        for k, (pr, y, col) in enumerate(((A, 560, GOLD_D), (B, 980, CB))):
            place(im, pr['slug'], 205, y + 40, 440 * (1 + 0.03 * lt_), rot=(-2 if k == 0 else 2))
            ww = max(24, (x1 - x0) * pr['per'] / mx * gr)
            d.rounded_rectangle((x0, y + 10, x0 + ww, y + 150), radius=24, fill=col + (255,), outline=(GOLD if k == 0 else (150, 210, 240)) + (255,), width=4)
            if gr >= 1:
                lab = f"{pr['per_txt']}/ML"
                text(im, lab, x0, y - 75, max(92, fit(lab, 110, 640)), WHITE, anchor='l', a=P(t, g0 + 0.7, 0.2))
        if t >= t_r: stamp(im, PE['ratio'], W / 2, 1260, 116, t, t_r, OX, rot=-4)

    def question(im, t):
        t0 = t_q; night(im); hl = int(max(0, t - t0 - 0.4) / 0.7) % 2 if t >= t0 + 0.4 else -1
        y = 110
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, max(96, fit(ln.strip(), 120, 1000)), GOLD if k == 0 else WHITE, t, t0 + 0.05 * k); y += 128
        for k, (pr, col) in enumerate(((A, GOLD_D), (B, CB))):
            cx = 280 + 520 * k; on = hl == k
            place(im, pr['slug'], cx, 760, 500 * (1.07 if on else 1.0) * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=(-2 if k == 0 else 2))
            for j, ln in enumerate(spec['ends']['ab'[k]]):
                text(im, ln, cx, 1100 + 110 * j, max(92, fit(ln, 108 if on else 100, 480, 'sans:Bold')), (GOLD if on else WHITE) if j == 0 else DIM, 'sans:Bold')
            _pill(im, f"{pr['per_txt']}/ML", cx + (-14 if k == 0 else 14), 1350, 92, col)

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        night(im, 0.6)
        if t < t0 + 1.2: text(im, 'SAVE THIS', W / 2, 105, 116, GOLD)
        else: slam(im, PE['save'], W / 2, 105, max(96, fit(PE['save'], 116, 1000)), GOLD, t, t0 + 1.2)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 200, W - 30, 1000), radius=28, fill=(34, 30, 24, 255), outline=GOLD + (255,), width=4)
        for k, (pr, y, rows_) in enumerate(((A, 400, spec['save_rows']['a']), (B, 800, spec['save_rows']['b']))):
            on = hl == k
            place(im, pr['slug'], 150, y, 320 * (1.06 if on else 1.0), rot=-2)
            for j, ln in enumerate(rows_):
                text(im, ln, 650, y - 62 + 124 * j, max(92, fit(ln, 108 if j == 0 else 100, 740, 'bod:700-normal' if j == 0 else 'sans:Bold')),
                     (GOLD if on else WHITE) if j == 0 else WHITE, 'bod:700-normal' if j == 0 else 'sans:Bold')
        d.line([(80, 600), (W - 80, 600)], fill=(96, 90, 80, 255), width=3)
        qq = spec.get('save_q', 'Which would|you pay for?').split('|')
        for j, ln in enumerate(qq): text(im, ln, W / 2, 1150 + 120 * j, max(96, fit(ln, 116, 1000)), WHITE)
        cv = spec.get('caveat')
        if cv: text(im, cv, W / 2, 1150 + 120 * len(qq), max(92, fit(cv, 92, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        cta_block(im, 1610, t, t0 + 0.2, lines=tuple(spec.get('cta_lines', CTA_LINES)))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s_p: act_per(im, t)
        elif t >= s_x: act_adds(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_b: act_b(im, t)
        elif t >= s_a: act_a(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
