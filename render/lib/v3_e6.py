"""Layout E, variant E6 'tier ladder' (E1 vitamin C tier grammar rebuilt at the 14-item gate, dark), Dec 27 2026.

Four real packshots of one category. Cold open: the priciest and the cheapest staggered + overlapping with brand/price
pills and the bold claim (ratio per unit + tension) from frame 0; punch-in on the priciest + price sticker, ratio stamp;
hard cut to the cheapest + sticker. Acts: one hero cut per product (cheapest first): brand title, big packshot left,
the label's stated % slams on the spoken number, then the product drops into its row of the tier board on the right
(BUDGET / MID / SPLURGE by price per unit; only landed items are drawn). Tie beat: the two middle products side by
side with their per-unit pills. Turn (#12): the priciest drops into SPLURGE, then all four in a row ordered by stated %
with '% pills' and 'THE $X ONE / STATES THE LEAST'. Adds: what the priciest lists on top (chips lit on the spoken
words). End: question card (highlight cycle), save card (2x2 grid: per-unit + stated %, question, caveat, CTA); the
last 0.5 s returns to frame 0 (loop).

spec: items [{slug, brand, short, price, size, pct, pct_txt, per_txt, tier, s, pct_word, col?}] cheapest first (last = priciest),
stake [l1, l2], cold {a_word, b_word, ratio_word, a_pill, b_pill, a_sticker, b_sticker, ratio_stamp, both_stamp},
tiers [3 labels], tie {s, head, sub, word, stamp}, turn {s, word, l1, l2}, adds {s, title, chips [[big, small, word|null]]},
q_s, q_card, question 'l1|l2', q_caveat, save_title, save_q, cta_lines, credit."""
from PIL import Image, ImageDraw

GOLD = (226, 186, 96); GOLD_D = (128, 92, 26); NIGHT = (16, 18, 22); CB = (46, 112, 150); MIDC = (150, 84, 40)
DIM = (200, 196, 186); ROWBG = (34, 36, 40); ROWHOT = (58, 52, 40)


def layout_E6(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # renderer helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; IT = spec['items']; A = IT[-1]; B = IT[0]; C = spec['cold']
    TI, TU, AD = spec['tie'], spec['turn'], spec['adds']
    tier_cols = (CB, MIDC, GOLD_D)
    s1 = S(IT[0]['s']); s_tie = S(TI['s']); s_turn = S(TU['s']); s_add = S(AD['s']); t_q = S(spec['q_s'])
    # ---- cold open beats
    t_p = 0.7                                                                          # punch-in on A (1.0 s frame differs from 0.3 s)
    t_ratio = max(t_p + 0.35, tl.word(C.get('ratio_word', r'^twenty|^22'), 0.4, t_p + 0.4, before=s1))
    t_b = max(t_ratio + 0.5, tl.word(C.get('b_word', r'^ordinary'), t_ratio + 0.1, t_ratio + 0.7, before=s1))
    t_both = t_b + 0.8 if t_b + 0.8 < s1 - 0.3 else None
    # ---- per-item acts (all but the priciest get a full act before the tie; the priciest's act is the turn)
    acts = []
    for it in IT:
        s0 = S(it['s']); nxt = [S(x['s']) for x in IT if S(x['s']) > s0] + [s_tie, s_turn, s_add, t_q]
        s_end = min(x for x in nxt if x > s0)
        tp = max(s0 + 0.3, tl.word(it['pct_word'], s0 + 0.15, s0 + 0.5, before=s_end))
        acts.append(dict(it=it, s=s0, e=s_end, t_pct=tp, t_drop=min(tp + 0.55, s_end - 0.15)))
    t_tie = max(s_tie + 0.6, tl.word(TI.get('word', r'^forty|^47'), s_tie + 0.3, s_tie + 0.9, before=s_turn))
    aA = acts[-1]
    t_turn = max(aA['t_drop'] + 0.3, tl.word(TU.get('word', r'^lowest|^least'), aA['t_pct'] + 0.3, aA['t_pct'] + 0.8, before=s_add))
    t_chips = []
    for j, ch in enumerate(AD['chips']):
        prev = t_chips[-1] if t_chips else s_add
        t_chips.append(s_add + 0.05 if not ch[2] else max(prev + 0.4, tl.word(ch[2], prev + 0.1, prev + 0.6, before=t_q)))
    t_save = t_q + spec.get('q_card', 1.4)
    loop_t = end - 0.5
    fx = [(0.0, 'slam', 0.9), (t_p, 'whoosh', 0.8), (t_p + 0.05, 'slam', 0.8), (t_ratio, 'slam', 1.0), (t_b, 'whoosh', 0.8),
          (t_b + 0.1, 'slam', 0.8), *(((t_both, 'slam', 0.8),) if t_both else ())]
    for a in acts:
        fx += [(a['s'] - 0.05, 'whoosh', 1.0), (a['t_pct'], 'slam', 1.0), (a['t_drop'], 'pop', 0.8)]
    fx += [(s_tie - 0.05, 'whoosh', 1.0), (t_tie, 'slam', 0.9), (t_turn, 'slam', 1.0), (s_add - 0.05, 'whoosh', 1.0),
           *((x, 'pop', 0.9) for x in t_chips[1:]), (t_q - 0.05, 'whoosh', 1.0), (t_q + 0.2, 'slam', 0.8),
           (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)]
    for x, k, gn in fx: tl.fx(x, k, gn)

    def night(im, a=1.0):
        im.alpha_composite(Image.new('RGBA', im.size, NIGHT + (int(150 * a),)))

    def stake(im):
        text(im, spec['stake'][0], W / 2, 108, max(96, fit(spec['stake'][0], 132, 1010)), GOLD)
        text(im, spec['stake'][1], W / 2, 238, max(96, fit(spec['stake'][1], 116, 1010)), WHITE)

    def pill2(im, s, cy, col, a=1.0):
        _pill_in(im, s, W / 2, cy, 92, col, a=a)

    # ------------------------------------------------------------------ cold open
    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_p else 2 if t < t_b else 3 if (t_both is None or t < t_both) else 4)
        night(im)
        if shot == 1:                                     # frame 0: priciest + cheapest staggered, claim, brand pills
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            place(im, A['slug'], 300, 735, 880 * z * e, rot=-3)
            place(im, B['slug'], 790, 765, 780 * z * e, rot=3)
            stake(im)
            pill2(im, C['a_pill'], 1225, GOLD_D)
            pill2(im, C['b_pill'], 1345, CB)
        elif shot == 2:                                   # punch-in on A + sticker, ratio stamp on the spoken number
            lt_ = t - t_p
            place(im, A['slug'], W / 2, 800, 1120 * (1 + 0.05 * lt_), rot=-1)
            ImageDraw.Draw(im).rectangle((0, 0, W, 320), fill=INK + (225,))
            stake(im)
            sticker(im, C['a_sticker'], W / 2, 1060, 110, t, t_p + 0.05, GOLD_D, rot=-4)
            if t >= t_ratio: stamp(im, C['ratio_stamp'], W / 2, 1250, 120, t, t_ratio, OX, rot=-3)
        elif shot == 3:                                   # hard cut to B + sticker
            lt_ = t - t_b
            place(im, B['slug'], W / 2, 760, 940 * (1.02 + 0.05 * lt_), rot=1)
            text(im, B['brand'], W / 2, 140, max(96, fit(B['brand'], 124, 1000)), WHITE)
            if t >= t_b + 0.1: sticker(im, C['b_sticker'], W / 2, 1270, 110, t, t_b + 0.1, CB, rot=4)
        else:                                             # both + stamp
            lt_ = t - t_both
            for k, pr in enumerate((A, B)):
                cx = 280 + 520 * k
                place(im, pr['slug'], cx, 720, 700 * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
                text(im, pr['price'], cx, 1135, 112, GOLD if k == 0 else WHITE)
            stake(im)
            stamp(im, C['both_stamp'], W / 2, 1275, 104, t, t_both, OX, rot=-3)

    # ------------------------------------------------------------------ tier board (right column)
    def board(im, t, hot_i=None, landed=None):
        d = ImageDraw.Draw(im); x0, x1 = 560, 1050
        for r, lab in enumerate(spec['tiers']):
            y0 = 335 + r * 335; y1 = y0 + 315
            members = [a for a in acts if a['it']['tier'] == r and a['t_drop'] <= t and (landed is None or a['it']['slug'] in landed)]
            hot = hot_i is not None and acts[hot_i]['it']['tier'] == r and acts[hot_i]['t_drop'] <= t
            d.rounded_rectangle((x0, y0, x1, y1), radius=26, fill=(ROWHOT if hot else ROWBG) + (255,),
                                outline=(tier_cols[r] if not hot else GOLD) + (255,), width=6 if hot else 3)
            text(im, lab, (x0 + x1) / 2, y0 + 62, max(92, fit(lab, 96, 460, 'sans:Bold')), WHITE if (hot or members) else DIM, 'sans:Bold')
            n = len(members)
            for j, a in enumerate(members):
                cx = (x0 + x1) / 2 + (j - (n - 1) / 2) * 180
                pop = 1 + 0.12 * (1 - P(t, a['t_drop'], 0.25))
                place(im, a['it']['slug'], cx, y0 + 210, 178 * pop, rot=0)

    def act(im, t, i):
        a = acts[i]; it = a['it']; lt_ = t - a['s']; night(im)
        text(im, it['brand'], W / 2, 105, max(96, fit(it['brand'], 124, 1010)), WHITE)
        text(im, f"{it['price']} · {it['size']}", W / 2, 228, 96, DIM, 'sans:Bold')
        h0 = it.get('hero_h', 960)
        place(im, it['slug'], 285, 790, h0 * (1.0 + 0.05 * lt_) * (1 + 0.06 * (1 - P(t, a['s'], 0.3))), rot=-1)
        if t >= a['t_pct']: stamp(im, it['pct_txt'], 285, 1060, 132, t, a['t_pct'], it.get('col') and tuple(it['col']) or OX, rot=-5)
        if t >= a['s'] + 0.25: _pill_in(im, f"{it['per_txt']}/OZ", 285, 1290, 92, tier_cols[it['tier']], a=P(t, a['s'] + 0.25, 0.2))
        board(im, t, hot_i=i)

    def tie(im, t):
        lt_ = t - s_tie; night(im)
        text(im, TI['head'], W / 2, 105, max(96, fit(TI['head'], 124, 1010)), GOLD)
        text(im, TI['sub'], W / 2, 228, max(96, fit(TI['sub'], 104, 1010, 'sans:Bold')), WHITE, 'sans:Bold')
        mids = [a for a in acts if a['it']['tier'] == 1]
        for k, a in enumerate(mids):
            cx = 280 + 520 * k
            place(im, a['it']['slug'], cx, 700, 820 * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
            _pill(im, a['it']['per_txt'], cx, 1170, 96, MIDC, a=P(t, s_tie + 0.15 + 0.2 * k, 0.2))
        if t >= t_tie: stamp(im, TI['stamp'], W / 2, 1300, 104, t, t_tie, OX, rot=-3)

    def turn_row(im, t):
        lt_ = t - t_turn; night(im)
        slam(im, TU['l1'], W / 2, 108, max(96, fit(TU['l1'], 132, 1010)), GOLD, t, t_turn)
        slam(im, TU['l2'], W / 2, 240, max(96, fit(TU['l2'], 116, 1010)), WHITE, t, t_turn + 0.12)
        order = sorted(IT, key=lambda x: -x['pct'])
        hs = 600; ws = [pack(x['slug']).width * hs / pack(x['slug']).height for x in order]
        gap = (1040 - sum(ws)) / 3; x = 20
        for k, (it, w_) in enumerate(zip(order, ws)):
            cx = x + w_ / 2; x += w_ + gap; on = it is A
            place(im, it['slug'], cx, 740 + (0 if on else 40), hs * ((1.08 + 0.04 * lt_) if on else (0.9 + 0.02 * lt_)), rot=0, a=1.0 if on else 0.85)
            _pill_in(im, it['pct_txt'], cx, 1130 + (115 if k % 2 else 0), 92, OX if on else (70, 72, 76))
        if t >= t_turn + 0.5:
            ring(im, (W - ws[-1] - 70, 400, W - 6, 1090), t, t_turn + 0.5, GOLD, 8)

    def adds(im, t):
        lt_ = t - s_add; night(im)
        text(im, AD['title'], W / 2, 105, max(96, fit(AD['title'], 124, 1010)), WHITE)
        place(im, A['slug'], 248, 760, 820 * (1 + 0.04 * lt_), rot=-1)
        d = ImageDraw.Draw(im)
        for j, ((big, small, _), tc) in enumerate(zip(AD['chips'], t_chips)):
            y = 420 + j * 330; hot = t >= tc
            d.rounded_rectangle((498, y - 140, 1068, y + 140), radius=26, fill=(GOLD_D if hot else ROWBG) + (255,),
                                outline=(GOLD if hot else (90, 86, 80)) + (255,), width=4)
            if hot:
                text(im, big, 783, y - 50, max(110, fit(big, 140, 500)), WHITE, scale=1 + 0.15 * (1 - P(t, tc, 0.2)))
                text(im, small, 783, y + 75, max(92, fit(small, 92, 540, 'sans:Bold')), (255, 236, 200), 'sans:Bold')
            else: text(im, '?', 783, y, 130, DIM)

    def question(im, t):
        t0 = t_q; night(im); hl = int(max(0, t - t0 - 0.4) / 0.7) % 2 if t >= t0 + 0.4 else -1
        y = 110
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, max(96, fit(ln.strip(), 124, 1010)), GOLD if k == 0 else WHITE, t, t0 + 0.05 * k); y += 130
        for k, (pr, col) in enumerate(((A, GOLD_D), (B, CB))):
            cx = 280 + 520 * k; on = hl == k
            place(im, pr['slug'], cx, 740, 720 * (1.07 if on else 1.0) * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=(-2 if k == 0 else 2))
            _pill(im, f"{pr['per_txt']}/OZ", cx, 1180, 92 if not on else 96, col)
        cv = spec.get('q_caveat')
        if cv: text(im, cv, W / 2, 1310, max(92, fit(cv, 92, 1000, 'sans:Bold')), DIM, 'sans:Bold')

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.6) % 4
        night(im, 0.7)
        if t < t0 + 1.0: text(im, 'SAVE THIS', W / 2, 105, 116, GOLD)
        else: slam(im, spec['save_title'], W / 2, 105, max(96, fit(spec['save_title'], 116, 1010)), GOLD, t, t0 + 1.0)
        d = ImageDraw.Draw(im); d.rounded_rectangle((24, 195, W - 24, 1085), radius=28, fill=(30, 32, 36, 255), outline=GOLD + (255,), width=4)
        for k, it in enumerate(IT):
            cx0 = 24 + (k % 2) * 516; cy = 418 + (k // 2) * 444; on = hl == k
            if on: d.rounded_rectangle((cx0 + 10, cy - 212, cx0 + 506, cy + 212), radius=22, fill=(74, 58, 26, 255), outline=GOLD + (255,), width=4)
        d.line([(W / 2, 225), (W / 2, 1055)], fill=(80, 80, 84, 255), width=3); d.line([(60, 640), (W - 60, 640)], fill=(80, 80, 84, 255), width=3)
        for k, it in enumerate(IT):
            cx0 = 24 + (k % 2) * 516; cy = 418 + (k // 2) * 444; on = hl == k
            sh_ = it.get('save_h', 400); place(im, it['slug'], cx0 + 12 + fh(it['slug'], 400, sh_) * pack(it['slug']).width / pack(it['slug']).height / 2, cy, sh_ * (1.04 if on else 1.0), rot=0)
            text(im, f"{it['per_txt']}", cx0 + 364, cy - 62, max(92, fit(it['per_txt'], 104, 300)), GOLD if on else WHITE)
            text(im, it['pct_txt'], cx0 + 364, cy + 62, max(92, fit(it['pct_txt'], 96, 300, 'sans:Bold')), DIM, 'sans:Bold')
        text(im, spec.get('save_unit', 'PER OZ · STATED %'), W / 2, 1160, max(92, fit(spec.get('save_unit', 'PER OZ · STATED %'), 92, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        qq = spec.get('save_q', 'Worth it|to you?').split('|')
        for j, ln in enumerate(qq): text(im, ln, W / 2, 1280 + 112 * j, max(96, fit(ln, 108, 1000)), WHITE)
        cta_block(im, 1610, t, t0 + 0.2, lines=tuple(spec.get('cta_lines', CTA_LINES)))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s_add: adds(im, t)
        elif t >= t_turn: turn_row(im, t)
        elif t >= aA['s']: act(im, t, len(acts) - 1)
        elif t >= s_tie: tie(im, t)
        elif t >= s1:
            i = max(j for j, a in enumerate(acts[:-1]) if a['s'] <= t); act(im, t, i)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
