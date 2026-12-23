"""Layout C, variant C7 'index card' (label X-ray family, C4 label-barcode part 2), Dec 23 2026.

A luxury product whose WHOLE ingredient list is very short vs a drugstore one in the same category and size.
Dark. Cold open: both studio photo cards staggered/overlapping (>= 1/3 of frame 0), the bold claim on top, brand +
price under each; punch-in on A + price sticker, A's label close-up; hard cut to B + price, B's label close-up.
Act 1: A's whole list typeset on an ivory INDEX CARD (one row per line, all rows at once, a scan bar walks it).
Act 2: B's whole list as a numbered GRID of cells (one per line, all at once, scan sweep).
Turn (#12): giant 'n OF N' + 'A's lines are on B's list'. Act 3: the shared names as tiles, each with its line No. on
both lists (one pill per brand). Act 4: A's index card with only-A rows lit; B's grid with only-B cells lit and the
named one called out. Per-oz towers + ratio. End: question card, then a save card (prices, list lengths, shared
count, ratio, question, caveat, CTA). Last 0.5 s = frame 0 (loop).

spec: a {slug, brand, brand_lines, price, size, total, rows [{name, b_line|null}], price_word, name_word, close [fx0, fy0,
fx1, fy1], only_title, only_words [regex per only-row group], tag}, b {slug, brand, price, size, total, price_word,
name_word, close, add {line, name, word}, rest_word, only_title, tag}, stake [l1, l2], s_a, s_b, s_turn, s_names,
s_aadd, s_badd, s_per, q_s, turn {big, l1, l2, word}, name_words [regex per shared row], per {title, ratio, word,
sub}, question, save_title [2 lines], save_q, caveat, cta_lines, credit, col_a, col_b, q_card."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw


def layout_C7(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU = spec['turn']
    s_a, s_b, s_t, s_n, s_xa, s_xb, s_p, t_q = (S(spec[k]) for k in ('s_a', 's_b', 's_turn', 's_names', 's_aadd', 's_badd', 's_per', 'q_s'))
    t_aw = max(0.45, tl.word(A.get('name_word', r'^sturm'), 0.2, 0.6, before=S(1)))           # A's brand word: punch-in
    t_ap = max(t_aw + 0.5, tl.word(A['price_word'], t_aw + 0.2, t_aw + 1.0, before=S(1)))
    t_al = t_ap + 0.6                                                                       # A's label close-up
    t_bw = max(t_al + 0.4, tl.word(B.get('name_word', r'^neutro'), S(1) - 0.1, S(1), before=s_a))
    t_bp = max(t_bw + 0.4, tl.word(B['price_word'], t_bw + 0.2, t_bw + 0.8, before=s_a))
    t_bl = min(t_bp + 0.6, s_a - 0.3)
    t_big = max(s_t + 0.02, tl.word(TU.get('word', r'^four|^4'), s_t, s_t + 0.1, before=s_n))
    t_on = max(t_big + 0.6, tl.word(TU.get('word2', r'^list'), t_big + 0.4, t_big + 1.3, before=s_n))
    nm = []; prev = s_n
    for pat in spec['name_words']:
        x = max(prev + 0.3 if nm else s_n + 0.05, tl.word(pat, prev - 0.05, prev + 0.5, before=s_xa)); nm.append(x); prev = x
    t_xa1 = max(s_xa + 0.3, tl.word(A['only_words'][0], s_xa + 0.1, s_xa + 0.6, before=s_xb))
    t_xa2 = max(t_xa1 + 0.6, tl.word(A['only_words'][1], t_xa1 + 0.2, t_xa1 + 1.0, before=s_xb))
    t_xb1 = max(s_xb + 0.3, tl.word(B['add']['word'], s_xb + 0.1, s_xb + 0.7, before=s_p))
    t_xb2 = max(t_xb1 + 0.6, tl.word(B.get('rest_word', r'^twenty'), t_xb1 + 0.2, t_xb1 + 1.0, before=s_p))
    t_rat = max(s_p + 0.6, tl.word(spec['per'].get('word', r'^ten|^10'), s_p + 0.3, s_p + 1.2, before=t_q))
    t_save = t_q + spec.get('q_card', 1.3)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_aw, 'whoosh', 0.6), (t_ap, 'slam', 0.8), (t_al, 'pop', 0.7), (t_bw, 'whoosh', 0.8),
                     (t_bp, 'slam', 0.8), (t_bl, 'pop', 0.7), (s_a - 0.05, 'whoosh', 0.9), (s_b - 0.05, 'whoosh', 0.9),
                     (t_big, 'slam', 1.0), (t_on, 'pop', 0.8), (s_xa - 0.05, 'whoosh', 0.9), (t_xa1, 'pop', 0.8), (t_xa2, 'pop', 0.7),
                     (s_xb - 0.05, 'whoosh', 0.9), (t_xb1, 'pop', 0.8), (t_xb2, 'pop', 0.8), (s_p - 0.05, 'whoosh', 1.0),
                     (t_rat, 'slam', 1.0), (t_q - 0.05, 'whoosh', 1.0), (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for x in nm: tl.fx(x, 'tick', 0.9)
    for j in range(6): tl.fx(s_a + 0.1 + 0.12 * j, 'tick', 0.3); tl.fx(s_b + 0.1 + 0.08 * j, 'tick', 0.3)
    CA, CB = tuple(spec.get('col_a', (92, 98, 116))), tuple(spec.get('col_b', (0, 110, 180)))
    DIM, CELL, PAPER = (150, 150, 144), (46, 48, 50), (250, 247, 240)
    shared = [r for r in A['rows'] if r.get('b_line')]
    a_only = [i + 1 for i, r in enumerate(A['rows']) if not r.get('b_line')]
    b_hit = {r['b_line'] for r in shared}

    @lru_cache(None)
    def _close(slug, fr, w):
        p = pack(slug); box = (int(p.width * fr[0]), int(p.height * fr[1]), int(p.width * fr[2]), int(p.height * fr[3]))
        c = p.crop(box).convert('RGBA'); c = c.resize((w, max(1, int(c.height * w / c.width))), Image.LANCZOS)
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), radius=34, fill=255)
        c.putalpha(m); return c

    def closeup(im, slug, fr, cx, cy, w):
        c = _close(slug, tuple(fr), int(w) // 4 * 4)
        _paste(im, c, int(cx - c.width / 2), int(cy - c.height / 2))

    def stake(im, t):
        ImageDraw.Draw(im).rectangle((0, 0, W, 290), fill=INK + (235,))
        text(im, spec['stake'][0], W / 2, 92, max(100, fit(spec['stake'][0], 120, 1010)), WHITE)
        text(im, spec['stake'][1], W / 2, 210, max(100, fit(spec['stake'][1], 116, 1010)), AMBER)

    # ------------------------------------------------------------ cold open
    def frame0(im, t):
        z = 1 + 0.025 * t; e = 1 + 0.07 * (1 - P(t, 0, 0.3))
        place(im, B['slug'], 765, 745, fh(B['slug'], 600, 800) * z * e, rot=4)
        place(im, A['slug'], 320, 720, fh(A['slug'], 600, 840) * z * e, rot=-4)
        stake(im, t)
        s2 = spec['stake2']                              # the claim's second half: B's brand + price, then the tension
        text(im, s2[0], W / 2, 1270, max(92, fit(s2[0], 96, 1030, 'sans:Bold')), WHITE, 'sans:Bold')
        text(im, s2[1], W / 2, 1385, max(100, fit(s2[1], 108, 1030, 'sans:Bold')), AMBER, 'sans:Bold')

    def cold(im, t):
        if t < t_aw: frame0(im, t); return
        if t < t_bw:                                     # A: punch-in, price sticker, then the label close-up
            lt_ = t - t_aw
            if t < t_al:
                place(im, A['slug'], W / 2, 830, fh(A['slug'], 900, 960) * (1.0 + 0.04 * lt_) * (1 + 0.08 * (1 - P(t, t_aw, 0.25))), rot=-2)
                if t >= t_ap: sticker(im, f"{A['price']} · {A['tag']}", W / 2, 1400, 112, t, t_ap, CA, rot=-4)
            else:
                closeup(im, A['slug'], A['close'], W / 2, 860, 1000 * (1 + 0.03 * (t - t_al)))
                sticker(im, f"{A['price']} · {A['tag']}", W / 2, 1400, 112, t, t_al, CA, rot=3)
            stake(im, t); return
        lt_ = t - t_bw                                   # hard cut: B, price sticker, label close-up
        if t < t_bl:
            place(im, B['slug'], W / 2, 830, fh(B['slug'], 900, 960) * (1.0 + 0.04 * lt_) * (1 + 0.08 * (1 - P(t, t_bw, 0.25))), rot=2)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['tag']}", W / 2, 1400, 112, t, t_bp, CB, rot=4)
            else: text(im, B['brand'], W / 2, 1405, 100, WHITE, 'sans:Bold')
        else:
            closeup(im, B['slug'], B['close'], W / 2, 860, 1000 * (1 + 0.03 * (t - t_bl)))
            sticker(im, f"{B['price']} · {B['tag']}", W / 2, 1400, 112, t, t_bl, CB, rot=-3)
        stake(im, t)

    # ------------------------------------------------------------ A's whole list: the index card
    RY0, RS = 562, 118

    def head(im, pr, t, t0, l1, l2, right=False):
        """packshot card (>= 180 px wide, #13) + a 2-line headline beside it"""
        hh = 440; w_ = hh * pack(pr['slug']).width / pack(pr['slug']).height
        cx = (W - 30 - w_ / 2) if right else (30 + w_ / 2)
        place(im, pr['slug'], cx, 238, hh * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=(3 if right else -3))
        tx = (W - 40 - w_) / 2 if right else (40 + w_ + W) / 2
        mw = W - w_ - 70
        for j, ln in enumerate(l1.split('|')):
            slam(im, ln, tx, 95 + 100 * j, max(92, fit(ln, 96, mw, 'sans:Bold')), WHITE, t, t0 + 0.06 * j, 'sans:Bold')
        slam(im, l2, tx, 330, max(110, fit(l2, 140, mw)), AMBER, t, t0 + 0.12)

    def card(im, t, lit=None, col=AMBER, scan=None, a=1.0):
        d = ImageDraw.Draw(im); n = A['total']
        d.rounded_rectangle((24, RY0 - 90, W - 24, RY0 + RS * (n - 1) + 80), radius=30, fill=PAPER + (255,), outline=(214, 206, 190, 255), width=3)
        for i, r in enumerate(A['rows']):
            y = RY0 + RS * i; ln = i + 1; c = (lit or {}).get(ln)
            if c: d.rounded_rectangle((40, y - 54, W - 40, y + 54), radius=18, fill=c + (255,))
            elif scan is not None and int(scan) % n == i: d.rounded_rectangle((40, y - 54, W - 40, y + 54), radius=18, fill=(236, 222, 196, 255))
            if i: d.line([(150, y - RS / 2), (W - 60, y - RS / 2)], fill=(222, 214, 198, 255), width=2)
            fg = WHITE if c else INK
            text(im, str(ln), 100, y, 90, AMBER_D if not c else WHITE)
            text(im, r['name'], 160, y, 90, fg, 'sans:SemiBold', anchor='l')

    def act_a(im, t):
        head(im, A, t, s_a, A['list_title'], f"{A['total']} LINES")
        card(im, t, scan=(t - s_a) / 0.22)

    # ------------------------------------------------------------ B's whole list: the cell grid
    GC, GW, GH, GX0, GY0 = 5, 196, 132, 50, 500

    def cell_xy(ln):
        i = ln - 1; return GX0 + (i % GC) * (GW + 5) + GW / 2, GY0 + (i // GC) * (GH + 6) + GH / 2

    def grid(im, t, lit=None, outline=None, scan=None, big=None):
        d = ImageDraw.Draw(im)
        for ln in range(1, B['total'] + 1):
            cx, cy = cell_xy(ln); c = (lit or {}).get(ln)
            fill = c if c else ((70, 72, 74) if scan is not None and int(scan) % B['total'] == ln - 1 else CELL)
            d.rounded_rectangle((cx - GW / 2, cy - GH / 2, cx + GW / 2, cy + GH / 2), radius=18, fill=fill + (255,),
                                outline=((outline or {}).get(ln, fill)) + (255,), width=7 if ln in (outline or {}) else 1)
            text(im, str(ln), cx, cy, 92, WHITE if c else (200, 200, 194))

    def act_b(im, t):
        head(im, B, t, s_b, B['list_title'], f"{B['total']} LINES", right=True)
        grid(im, t, scan=(t - s_b) / 0.06)

    # ------------------------------------------------------------ turn
    def both_heads(im, t, t0, x=170, h=380, y=230):
        for k, (pr, cx) in enumerate(((A, x), (B, W - x))):
            place(im, pr['slug'], cx, y, h * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=(-3 if k == 0 else 3))

    def act_turn(im, t):
        both_heads(im, t, s_t)
        slam(im, TU['big'], W / 2, 690, fit(TU['big'], 300, 1000), AMBER, t, t_big)
        for j, ln in enumerate(TU['l1'].split('|')):
            slam(im, ln, W / 2, 930 + 112 * j, fit(ln, 100, 1000, 'sans:Bold'), WHITE, t, t_big + 0.15 + 0.08 * j, 'sans:Bold')
        if t >= t_on:
            ImageDraw.Draw(im).rounded_rectangle((60, 1190, W - 60, 1420), radius=30, fill=(34, 36, 38, 255), outline=AMBER + (255,), width=5)
            for j, ln in enumerate(TU['l2'].split('|')):
                slam(im, ln, W / 2, 1250 + 110 * j, fit(ln, 96, 920, 'sans:Bold'), AMBER, t, t_on + 0.08 * j, 'sans:Bold')

    def act_names(im, t):                               # the shared names: one tile each, line No. on both lists
        both_heads(im, t, s_n, 230, 400, 225)
        nt = spec.get('names_title', 'ON BOTH LISTS')
        slam(im, nt, W / 2, 478, fit(nt, 100, 1000, 'sans:Bold'), AMBER, t, s_n, 'sans:Bold')
        d = ImageDraw.Draw(im)
        for j, (r, tt) in enumerate(zip(shared, nm)):
            y = 668 + 226 * j
            if t < tt:
                d.rounded_rectangle((40, y - 108, W - 40, y + 112), radius=24, outline=(70, 72, 74, 255), width=3)
                continue
            p = P(t, tt, 0.22)
            d.rounded_rectangle((40, y - 108, W - 40, y + 112), radius=24, fill=(32, 34, 36, 255), outline=AMBER + (int(255 * p),), width=4)
            text(im, r['name'], W / 2, y - 50, fit(r['name'], 90, 980, 'sans:SemiBold'), WHITE, 'sans:SemiBold', scale=1 + 0.12 * (1 - p))
            ai = A['rows'].index(r) + 1
            _pill(im, f"No. {ai}", 230, y + 52, 90, CA, a=p)
            _pill(im, f"No. {r['b_line']}", W - 230, y + 52, 90, CB, a=p)
            d.line([(370, y + 52), (W - 370, y + 52)], fill=AMBER + (int(200 * p),), width=4)

    def act_aadd(im, t):                                # A's card again: the lines only A lists
        head(im, A, t, s_xa, A['only_title'], A.get('only_big', f"{len(a_only)} LINES"))
        lit = {}
        for k, ln in enumerate(a_only):
            if t >= (t_xa1 if k < 2 else t_xa2): lit[ln] = CA
        for r_i, r in enumerate(A['rows']):
            if r.get('b_line') and t >= t_xa1: lit.setdefault(r_i + 1, None)
        card(im, t, {k: v for k, v in lit.items() if v})

    def act_badd(im, t):                                # B's grid again: the 23 lines only B lists, one called out
        head(im, B, t, s_xb, B['only_title'], f"{B['total'] - len(shared)} LINES" if t >= t_xb2 else B['add']['name'].upper(), right=True)
        ad = B['add']['line']
        lit = {ad: CB} if t >= t_xb1 else {}
        if t >= t_xb2: lit = {ln: CB for ln in range(1, B['total'] + 1) if ln not in b_hit}
        grid(im, t, lit, {ln: AMBER for ln in b_hit})
        if t >= t_xb1 and t < t_xb2 + 0.9:
            cx, cy = cell_xy(ad); p = P(t, t_xb1, 0.25)
            ImageDraw.Draw(im).rounded_rectangle((cx - GW / 2 - 14 * p, cy - GH / 2 - 14 * p, cx + GW / 2 + 14 * p, cy + GH / 2 + 14 * p), radius=22, outline=WHITE + (255,), width=8)
        if t >= t_xb2:
            _pill(im, spec.get('both_tag', 'AMBER = ON BOTH'), W / 2, 1408, 90, (60, 50, 30), AMBER, a=P(t, t_xb2 + 0.2, 0.2))

    # ------------------------------------------------------------ per oz towers
    def act_per(im, t):
        PR = spec['per']
        slam(im, PR['title'], W / 2, 115, fit(PR['title'], 110, 1000), WHITE, t, s_p)
        rise(im, PR['sub'], W / 2, 235, fit(PR['sub'], 90, 1000, 'sans:Bold'), DIM, t, s_p + 0.1, 'sans:Bold')
        base = 1440; top = 470; ha = base - top; hb = max(70, ha * PR['b_val'] / PR['a_val'])
        d = ImageDraw.Draw(im)
        for k, (pr, col, cx, hgt) in enumerate(((A, CA, 290, ha), (B, CB, 790, hb))):
            sh = 0.5 + 0.5 * math.sin((t - s_p) * 5 + k)
            d.rounded_rectangle((cx - 170, base - hgt, cx + 170, base), radius=22, fill=col + (255,))
            d.rectangle((cx - 160, base - hgt + 12, cx - 140, base - 12), fill=(255, 255, 255, int(50 + 70 * sh)))
            text(im, pr['price'], cx, base - hgt - 70, fit(pr['price'], 120, 330), AMBER if k else WHITE)
        place(im, A['slug'], 290, 1000, 400 * (1 + 0.03 * (t - s_p)), rot=-2)
        place(im, B['slug'], 790, 960, 400 * (1 + 0.03 * (t - s_p)), rot=2)
        if t >= t_rat:
            ImageDraw.Draw(im).rounded_rectangle((520, 415, 1060, 735), radius=30, fill=INK + (240,), outline=AMBER + (255,), width=6)
            slam(im, PR['ratio'], 790, 535, fit(PR['ratio'], 190, 500), AMBER, t, t_rat)
            slam(im, PR.get('ratio_sub', 'THE PRICE'), 790, 662, max(92, fit(PR.get('ratio_sub', 'THE PRICE'), 96, 510, 'sans:Bold')), WHITE, t, t_rat + 0.12, 'sans:Bold')

    # ------------------------------------------------------------ end cards
    def question(im, t):
        y = 130
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 120, 1000), WHITE, t, t_q + 0.05 * k); y += 135
        hl = int(max(0, t - t_q - 0.4) / 0.6) % 2 if t >= t_q + 0.4 else -1
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 280 + 520 * k; on = hl == k
            place(im, pr['slug'], cx, 780, fh(pr['slug'], 470, 720) * (1 + 0.06 * (1 - P(t, t_q, 0.25))) * (1.06 if on else 1.0), rot=(-3 if k == 0 else 3))
            _pill(im, pr['price'], cx, 1215, 100, col if not on else AMBER_D, a=P(t, t_q + 0.05, 0.15))
            text(im, f"{pr['total']} LINES", cx, 1360, 90, AMBER if on else WHITE, 'sans:Bold')

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        for j, ln in enumerate(spec['save_title']):
            fnt = 'bod:700-normal' if j == 0 else 'sans:Bold'
            slam(im, ln, W / 2, 70 + 98 * j, max(92, fit(ln, 100, 1010, fnt)), AMBER if j == 0 else WHITE, t, t0 + 0.1 * j, fnt)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 330, W - 30, 1110), radius=28, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        for k, (pr, y) in enumerate(((A, 522), (B, 916))):
            on = hl == k
            place(im, pr['slug'], 180, y, 360 * (1 + 0.05 * (1 - P(t, t0, 0.2))) * (1.05 if on else 1.0), rot=-2)
            l1 = f"{pr['price']} · {pr['tag']}"
            text(im, l1, 650, y - 65, max(100, fit(l1, 104, 700)), AMBER if on else WHITE)
            text(im, f"{pr['total']} LINES", 650, y + 65, 96, WHITE, 'sans:Bold')
        d.line([(70, 718), (W - 70, 718)], fill=(90, 90, 86, 255), width=3)
        rl = spec['per']['save']
        text(im, rl, W / 2, 1185, max(100, fit(rl, 108, 1000)), AMBER)
        for k, qq in enumerate(spec.get('save_q', 'Which would|you pick?').split('|')):
            text(im, qq, W / 2, 1295 + 100 * k, max(96, fit(qq, 100, 1000)), WHITE)
        cv = spec.get('caveat', "A list isn't an amount.")
        text(im, cv, W / 2, 1500, max(92, fit(cv, 92, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        cta_block(im, 1648, t, t0 + 0.2, True, spec.get('cta_lines') or CTA_LINES, 92)

    def f(t):
        if t >= loop_t:
            im = bg(t, True); frame0(im, 0.0); footer(im, spec['credit'], True); return im
        im = bg(t, True)
        if t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s_p: act_per(im, t)
        elif t >= s_xb: act_badd(im, t)
        elif t >= s_xa: act_aadd(im, t)
        elif t >= s_n: act_names(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_b: act_b(im, t)
        elif t >= s_a: act_a(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
