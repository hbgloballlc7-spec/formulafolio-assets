"""Layout J 'Family Tree' (new layout, dark ink + gold), Dec 25 2026. Two brands from the same parent company:
how much of the cheap one's ingredient list is on the dear one's, checked both ways, and what the price gap is per oz.

Cold open (frame 0): both real bottles big side by side under a gold tree line, the bold claim on top
('SAME PARENT.' / '8 SHARED LINES'), brand + price plaques under each (#1, #11). Punch-in on A at its spoken price
(sticker), hard cut to B at its name (sticker on its price). Act 1 (parent): gold 'L'ORÉAL GROUPE' node, the branch lines
draw down to the two division pills and both bottles. Act 2: B's whole list as numbered chips (one chip per line, built
fast; the count shows only once every chip is in). Act 3: the shared chips turn gold at once on the spoken number (the
count line appears with them), then a callout on one shared name with its line number on each list. Act 4 (turn, #12):
A's own line N (giant 'No. N') and its name, then a band: not on B's list. Act 5 (fairness): the same beat mirrored for
B's own line. Act 6: price bars (sticker multiple stamped), then the bars morph to per-oz (values only once settled) and
the real per-oz multiple is stamped. End: question card (highlight cycle), save card (both bottles, per-oz, line
counts, shared count, question, caveat, CTA); the last 0.5 s returns to frame 0 (loop).

spec: a/b {slug, brand, plate, price, size, per_txt, per, total, price_word, name_word?, div, sticker, col [r,g,b]},
stake [l1, l2], parent {node, sub, word, comp_word}, list {title, sub, n_word, shared [line nos of B], s_shared,
shared_word, head [l1, l2], call {name, word, a_no, b_no}}, turn_a {head, no, rows [..], word, x_word, band [l1, l2]},
turn_b {...same}, per {s, title0, title1, sub, six_word, one_word, stamp0, stamp1}, q_s, question 'l1|l2',
save_rows {a: [..], b: [..]}, save_head, save_q, caveat, cta_lines, credit, s_parent, s_list, s_turn_a, s_turn_b."""
import math
from PIL import Image, ImageDraw

GOLD = (226, 186, 96); GOLD_D = (150, 112, 40); DIM = (196, 196, 190); SLATE = (40, 44, 50)


def layout_J(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # renderer helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; PA, LI, TA, TB, PE = spec['parent'], spec['list'], spec['turn_a'], spec['turn_b'], spec['per']
    CA, CB = tuple(A['col']), tuple(B['col'])
    s_par, s_li, s_sh, s_ta, s_tb, s_pe, t_q = (S(spec[k]) for k in ('s_parent', 's_list', 's_shared', 's_turn_a', 's_turn_b', 's_per', 'q_s'))
    s_li = S(LI.get('s', spec['s_list']))
    t_ap = max(0.55, tl.word(A['price_word'], 0.3, 0.9, before=s_par))
    t_bw = max(t_ap + 0.5, tl.word(B.get('name_word', r'oreal|^l.or|^lor'), t_ap + 0.2, t_ap + 0.9, before=s_par) - 0.03)
    t_bp = max(t_bw + 0.35, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.6, before=s_par) - 0.03)
    t_line = max(s_par + 0.3, tl.word(PA.get('word', r'^parent'), s_par + 0.1, s_par + 0.5, before=s_li) - 0.03)
    t_comp = max(t_line + 0.35, tl.word(PA.get('comp_word', r'^compan'), t_line + 0.1, t_line + 0.5, before=s_li) - 0.03)
    nB = B['total']; t_chip0 = s_li + 0.15; t_chipN = t_chip0 + 0.085 * (nB - 1)
    t_n = max(t_chipN + 0.25, tl.word(LI.get('n_word', r'^13|^thirteen'), s_li + 0.4, s_li + 1.5, before=s_sh) - 0.03)
    t_8 = max(s_sh + 0.05, tl.word(LI.get('shared_word', r'^8|^eight'), s_sh, s_sh + 0.4, before=s_ta) - 0.03)
    CL = LI['call']
    t_call = max(t_8 + 0.8, tl.word(CL.get('word', r'^hep|^heap'), t_8 + 0.3, t_8 + 1.4, before=s_ta) - 0.03)

    def beats(T, s0, s1):
        t_no = s0 + 0.12                                 # the numeral lands on the cut (the header already names the line)
        t_nm = max(t_no + 0.45, tl.word(T['word'], t_no + 0.1, t_no + 0.9, before=s1) - 0.03)
        t_x = max(t_nm + 0.6, tl.word(T.get('x_word', r"^isn"), t_nm + 0.2, t_nm + 1.4, before=s1) - 0.03)
        return t_no, t_nm, min(t_x, t_nm + 0.6, s1 - 0.5)
    ta_no, ta_nm, ta_x = beats(TA, s_ta, s_tb)
    tb_no, tb_nm, tb_x = beats(TB, s_tb, s_pe)
    t_six = max(s_pe + 0.6, tl.word(PE.get('six_word', r'^six|^6'), s_pe + 0.3, s_pe + 1.6, before=t_q) - 0.03)
    t_mo = max(t_six + 0.45, tl.word(PE.get('morph_word', r'^price'), t_six + 0.2, t_six + 1.2, before=t_q) - 0.03)
    t_one = t_mo                                     # bars morph to per-oz on 'price.', settle in 0.4 s
    t_morph1 = max(t_mo + 0.45, min(t_q - 0.6, tl.word(PE.get('one_word', r'^one|^1'), t_mo + 0.2, t_mo + 1.4, before=t_q) - 0.03))
    t_save = t_q + spec.get('q_card', 1.1)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_ap, 'slam', 0.8), (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8),
                     (s_par - 0.05, 'whoosh', 1.0), (t_line, 'pop', 0.8), (t_comp, 'pop', 0.8), (s_li - 0.05, 'whoosh', 1.0),
                     (t_n, 'slam', 0.8), (t_8, 'slam', 1.0), (t_call, 'pop', 0.9), (s_ta - 0.05, 'whoosh', 1.0), (ta_no, 'slam', 1.0),
                     (ta_nm, 'pop', 0.8), (ta_x, 'slam', 1.0), (s_tb - 0.05, 'whoosh', 1.0), (tb_no, 'slam', 0.9), (tb_nm, 'pop', 0.8),
                     (tb_x, 'slam', 0.9), (s_pe - 0.05, 'whoosh', 1.0), (t_six, 'slam', 0.9), (t_one, 'whoosh', 0.8), (t_morph1, 'slam', 1.0),
                     (t_q - 0.05, 'whoosh', 1.0), (t_q + 0.2, 'slam', 0.8), (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for j in range(nB): tl.fx(t_chip0 + 0.085 * j, 'tick', 0.3)

    def gline(im, pts, p=1.0, width=8):
        """gold tree line drawn along pts with progress p"""
        if p <= 0: return
        segs = list(zip(pts[:-1], pts[1:])); L = [math.dist(a, b) for a, b in segs]; tot = sum(L) * p
        d = ImageDraw.Draw(im)
        for (a, b), l in zip(segs, L):
            if tot <= 0: break
            q = min(1, tot / l); d.line([a, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], fill=GOLD + (255,), width=width)
            tot -= l

    def tree(im, y0, y1, xa=290, xb=790, p=1.0):
        gline(im, [(540, y0), (540, (y0 + y1) / 2), (xa, (y0 + y1) / 2), (xa, y1)], p)
        gline(im, [(540, y0), (540, (y0 + y1) / 2), (xb, (y0 + y1) / 2), (xb, y1)], p)

    def plaque(im, rows, cx, cy, col, a=1.0, w=480):
        """brand + price plaque: rows [(text, size, font, color)], rounded slate panel with a coloured rule"""
        h = sum(r[1] * 1.12 for r in rows) + 40
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=24, fill=(24, 26, 30, int(235 * a)), outline=col + (int(255 * a),), width=6)
        im.alpha_composite(ov)
        y = cy - h / 2 + 20
        for s, sz, fn, c in rows:
            text(im, s, cx, y + sz * 0.56, max(92, fit(s, sz, w - 40, fn)), c, fn, a=a); y += sz * 1.12

    def stake(im):
        text(im, spec['stake'][0], W / 2, 100, max(96, fit(spec['stake'][0], 124, 1010)), WHITE)
        text(im, spec['stake'][1], W / 2, 222, max(96, fit(spec['stake'][1], 104, 1010, 'sans:Bold')), GOLD, 'sans:Bold')

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap else 2 if t < t_bw else 3)
        if shot == 1:
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            stake(im); tree(im, 290, 340)
            place(im, A['slug'], 290, 820, 1040 * z * e)
            place(im, B['slug'], 790, 820, 1040 * z * e)
            for pr, cx, col in ((A, 280, CA), (B, 800, CB)):
                plaque(im, [(pr['plate'], 92, 'sans:Bold', WHITE), (pr['price'], 116, 'bod:700-normal', GOLD)], cx, 1330, col, w=500)
        elif shot == 2:                                   # punch-in on A + price sticker
            lt_ = t - t_ap
            place(im, A['slug'], W / 2, 830, 1160 * (1 + 0.05 * lt_))
            text(im, A['brand'], W / 2, 130, max(96, fit(A['brand'], 140, 1000)), WHITE)
            sticker(im, A['sticker'], W / 2, 1330, 110, t, t_ap, CA, rot=-4)
        else:                                             # hard cut to B + its sticker on the spoken price
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 830, 1160 * (1.02 + 0.05 * lt_))
            text(im, B['brand'], W / 2, 130, max(96, fit(B['brand'], 140, 1000)), WHITE)
            if t >= t_bp: sticker(im, B['sticker'], W / 2, 1330, 110, t, t_bp, CB, rot=4)
            else: text(im, B['size'], W / 2, 1330, 110, WHITE)

    def act_parent(im, t):
        lt_ = t - s_par
        d = ImageDraw.Draw(im); p0 = P(t, s_par, 0.25); sc = 1.25 - 0.25 * ease_back(clamp(lt_ / 0.3))
        w = 900 * sc; d.rounded_rectangle((540 - w / 2, 150 - 95 * sc, 540 + w / 2, 150 + 95 * sc), radius=30, fill=GOLD + (int(255 * p0),))
        text(im, PA['node'], W / 2, 150, max(96, fit(PA['node'], 116, 840)), INK, a=p0, scale=sc)
        if t >= t_comp: rise(im, PA['sub'], W / 2, 330, max(96, fit(PA['sub'], 100, 1000, 'sans:Bold')), WHITE, t, t_comp, 'sans:Bold')
        tree(im, 400, 520, p=ease(clamp((t - t_line) / 0.45)) if t >= t_line else 0)
        for pr, cx, col, k in ((A, 290, CA, 0), (B, 790, CB, 1)):
            place(im, pr['slug'], cx, 1010, 760 * (1 + 0.04 * lt_), a=1.0)
            if t >= t_line + 0.3 + 0.1 * k: rise(im, pr['div'], cx if k == 0 else 780, 575, 92, GOLD, t, t_line + 0.3 + 0.1 * k, 'sans:Bold', d=0.2)

    CH, GAP = 132, 14

    def chips(im, t, lit=None, hot=None, y0=420):
        """B's list as numbered chips, 7 on the first row, the rest under it"""
        n = nB; per_row = 7
        for i in range(n):
            ti = t_chip0 + 0.085 * i
            r, c = divmod(i, per_row); cnt = min(per_row, n - r * per_row)
            x = W / 2 + (c - (cnt - 1) / 2) * (CH + GAP); y = y0 + r * (CH + GAP)
            if t < ti:                                    # empty slot: the list's true length shows from the first frame
                ImageDraw.Draw(im).rounded_rectangle((x - CH / 2, y - CH / 2, x + CH / 2, y + CH / 2), radius=22, fill=(30, 32, 36, 255), outline=(110, 112, 116, 255), width=5)
                text(im, str(i + 1), x, y, 92, (150, 150, 146), 'sans:Bold'); continue
            p = P(t, ti, 0.18); s = CH * (0.85 + 0.15 * ease_back(p))
            on = lit is not None and (i + 1) in lit
            fill = (GOLD if on else ((70, 72, 76) if lit is not None else CB)) + (int(255 * min(1, p * 1.5)),)
            if hot == i + 1: s *= 1.0 + 0.12 * (0.5 + 0.5 * math.sin((t - t_call) * 9))
            ImageDraw.Draw(im).rounded_rectangle((x - s / 2, y - s / 2, x + s / 2, y + s / 2), radius=22, fill=fill,
                                                 outline=(WHITE if hot == i + 1 else fill[:3]) + (255,), width=6)
            text(im, str(i + 1), x, y, 92, INK if on else WHITE, 'sans:Bold', a=min(1, p * 1.5))

    def act_list(im, t):
        lt_ = t - s_li
        text(im, LI['title'], W / 2, 110, max(96, fit(LI['title'], 124, 1000)), WHITE)
        if False: slam(im, LI['sub'], W / 2, 240, max(96, fit(LI['sub'], 104, 1000, 'sans:Bold')), GOLD, t, t_n, 'sans:Bold')
        else: text(im, LI.get('sub0', 'ITS INGREDIENT LIST'), W / 2, 240, max(92, fit(LI.get('sub0', 'ITS INGREDIENT LIST'), 96, 1000, 'sans:Bold')), DIM, 'sans:Bold') if t < t_chip0 + 0.3 else \
            slam(im, LI['sub'], W / 2, 240, max(96, fit(LI['sub'], 104, 1000, 'sans:Bold')), GOLD, t, t_chip0 + 0.3, 'sans:Bold')
        chips(im, t)
        place(im, B['slug'], W / 2, 1080, 700 * (1 + 0.05 * lt_))

    def act_shared(im, t):
        if t < t_8: return act_list(im, t)
        lt_ = t - t_8
        slam(im, LI['head'][0], W / 2, 110, max(96, fit(LI['head'][0], 124, 1000)), GOLD, t, t_8)
        slam(im, LI['head'][1], W / 2, 240, max(96, fit(LI['head'][1], 100, 1000, 'sans:Bold')), WHITE, t, t_8 + 0.1, 'sans:Bold')
        chips(im, t, set(LI['shared']), CL['b_no'] if t >= t_call else None)
        sl = ease(clamp(lt_ / 0.4))
        place(im, A['slug'], 290 - 300 * (1 - sl), 1125, 710 * (1 + 0.03 * lt_), a=sl)
        place(im, B['slug'], 540 + 250 * sl, 1125, 710 * (1 + 0.03 * lt_))
        if t >= t_call:                                   # one shared name with its line on each list
            slam(im, CL['name'], W / 2, 712, max(96, fit(CL['name'], 120, 1000)), GOLD, t, t_call)
            p = P(t, t_call + 0.15, 0.2)
            _pill(im, f"No. {CL['a_no']}", 290, 1420, 92, CA, a=p); _pill(im, f"No. {CL['b_no']}", 790, 1420, 92, CB, a=p)

    def act_turn(im, t, T, pr, other, col, ocol, t_no, t_nm, t_x, s0, left):
        lt_ = t - s0
        slam(im, T['head'], W / 2, 110, max(96, fit(T['head'], 120, 1010)), WHITE, t, s0)
        bx, cx = (270, 750) if left else (810, 330)
        place(im, pr['slug'], bx, 760, 760 * (1 + 0.05 * lt_))
        if t >= t_no: slam(im, f"No. {T['no']}", cx, 480, 210, GOLD, t, t_no)
        if t >= t_nm:
            for j, row in enumerate(T['rows']):
                rise(im, row, cx, 690 + 112 * j, max(92, fit(row, 104, 500)), WHITE, t, t_nm + 0.08 * j)
        if t >= t_x:                                      # the band: not on the other list
            p = ease(clamp((t - t_x) / 0.25)); d = ImageDraw.Draw(im)
            x0 = -W * (1 - p) if left else W * (1 - p)
            d.rectangle((x0, 1190, x0 + W, 1430), fill=OX + (240,))
            text(im, T['band'][0], W / 2 + x0, 1255, max(92, fit(T['band'][0], 96, 1000, 'sans:Bold')), WHITE, 'sans:Bold')
            text(im, T['band'][1], W / 2 + x0, 1365, max(96, fit(T['band'][1], 104, 1000)), WHITE)

    def act_per(im, t):
        lt_ = t - s_pe
        m = 0 if t < t_one else ease(clamp((t - t_one) / 0.4))
        settled = t < t_one or t >= t_one + 0.4
        text(im, PE['title1'] if t >= t_one else PE['title0'], W / 2, 110, 124, WHITE)
        text(im, PE['sub'], W / 2, 235, max(92, fit(PE['sub'], 100, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        d = ImageDraw.Draw(im); top, bot = 640, 1400
        va = [A['price_v'], A['per']]; vb = [B['price_v'], B['per']]
        mx0, mx1 = max(va[0], vb[0]), max(va[1], vb[1])
        for k, (pr, v, cxp, cxb, col) in enumerate(((A, va, 170, 410, CA), (B, vb, 670, 910, CB))):
            place(im, pr['slug'], cxp, 1080, 640 * (1 + 0.03 * lt_))
            f0 = v[0] / mx0; f1 = v[1] / mx1; f = f0 + (f1 - f0) * m
            g0 = s_pe + 0.15 + 0.2 * k; gr = ease(clamp((t - g0) / 0.5)) if t >= g0 else 0
            hh = (bot - top) * f * gr
            d.rounded_rectangle((cxb - 85, top - 6, cxb + 85, bot), radius=24, outline=(120, 124, 128, 255), width=4)
            if hh > 4: d.rounded_rectangle((cxb - 78, bot - hh, cxb + 78, bot - 4), radius=20, fill=col + (255,))
            if settled and gr >= 1:
                lab = pr['price'] if t < t_one else pr['per_txt']
                yv = bot - hh - 70 if hh < (bot - top) - 140 else bot - hh + 80
                rise(im, lab, cxb, yv, max(92, fit(lab, 100, 330 if k == 0 else 300)), WHITE, t, max(g0 + 0.5, t_one + 0.4 if t >= t_one else 0), d=0.2)
        if t_six <= t < t_one: stamp(im, PE['stamp0'], W / 2, 450, 110, t, t_six, GOLD_D, rot=-4)
        if t >= t_morph1: stamp(im, PE['stamp1'], W / 2, 450, 110, t, t_morph1, OX, rot=-4)

    def question(im, t):
        t0 = t_q; hl = int(max(0, t - t0 - 0.4) / 0.7) % 2 if t >= t0 + 0.4 else -1
        y = 110
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, max(96, fit(ln.strip(), 120, 1000)), WHITE, t, t0 + 0.05 * k); y += 135
        text(im, PE['stamp1'], W / 2, 375, 100, GOLD, 'sans:Bold')
        tree(im, 440, 490)
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 290 + 500 * k; on = hl == k
            place(im, pr['slug'], cx, 900, 800 * (1.06 if on else 1.0) * (1 + 0.05 * (1 - P(t, t0, 0.25))))
            lab = f"{pr['per_txt']}/OZ"
            text(im, lab, cx, 1395, max(92, fit(lab, 100, 470, 'sans:Bold')), GOLD if on else WHITE, 'sans:Bold')

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        if t < t0 + 1.0: text(im, 'SAVE THIS', W / 2, 100, 116, GOLD)
        else: slam(im, spec['save_head'], W / 2, 100, max(96, fit(spec['save_head'], 116, 1000)), GOLD, t, t0 + 1.0)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 190, W - 30, 1135), radius=28, fill=(22, 24, 28, 255), outline=GOLD + (255,), width=4)
        for k, (pr, col, cx, rows_) in enumerate(((A, CA, 280, spec['save_rows']['a']), (B, CB, 800, spec['save_rows']['b']))):
            on = hl == k
            place(im, pr['slug'], cx, 565, 720 * (1.04 if on else 1.0))
            for j, ln in enumerate(rows_):
                fn = 'bod:700-normal' if j == 0 else 'sans:Bold'
                text(im, ln, cx, 980 + 100 * j, max(92, fit(ln, 100 if j == 0 else 92, 480, fn)), (GOLD if on else WHITE) if j == 0 else WHITE, fn)
        qq = spec.get('save_q', 'Which would|you pay for?').split('|')
        for j, ln in enumerate(qq): text(im, ln, W / 2, 1215 + 104 * j, max(96, fit(ln, 104, 1000)), WHITE)
        cv = spec.get('caveat', "List order isn't amount.")
        text(im, cv, W / 2, 1215 + 104 * len(qq) + 8, max(92, fit(cv, 92, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        cta_block(im, 1625, t, t0 - 0.05, lines=tuple(spec.get('cta_lines', CTA_LINES)))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s_pe: act_per(im, t)
        elif t >= s_tb: act_turn(im, t, TB, B, A, CB, CA, tb_no, tb_nm, tb_x, s_tb, False)
        elif t >= s_ta: act_turn(im, t, TA, A, B, CA, CB, ta_no, ta_nm, ta_x, s_ta, True)
        elif t >= s_sh: act_shared(im, t)
        elif t >= s_li: act_list(im, t)
        elif t >= s_par: act_parent(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
