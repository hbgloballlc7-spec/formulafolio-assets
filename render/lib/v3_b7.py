"""Layout B, variant B7 'the receipt, rebuilt' (dark), Dec 26 2026.

The B1 grammar of v3_bader_receipt (Dec 4, our best TikTok % viewed with the vitamin C tier): the luxury product stands
big beside an animated thermal receipt of its OWN ingredient list, printed line by line on the spoken words; a hard cut
to the cheaper product with its own receipt; a question card. Rebuilt at the 14-item gate: every string >= 92 px,
claim stake on screen from frame 0, a full-frame turn (8-16 s) on the hunted line, a fairness tally, a save card with
the stake's answer, and a loop.

Shots: frame 0 = both photo cards staggered + brand labels + prices + the stake; 0.6 s punch-in on A's printed label;
A's price sticker on the spoken price; pull back on the next beat; hard cut to B on its spoken brand word, B's price,
then a pill on the cold open's last fact. Act A: header (brand + THE RECEIPT), A's card on the right (pulses and shifts
on each printed row), the receipt prints rows {num, name | val, hl}; collapsed rows ('02–09') are dotted leaders.
Turn: A's card left, the line before (dim) and the hunted line (giant 'No. n' + name + 'OF N LINES'), slammed on the
spoken number. Act B: same receipt grammar for B (2-line rows allowed), then the per-ml multiple stamp. Fair: both
cards with every hunted-ingredient line as pills (all drawn at their final state, #14). Question, save card, loop.

spec: a/b {slug, brand, short, price, size, per, total, price_word, close [x, y]} (b also name_word),
stake [l1, l2], a_rows/b_rows [{s, word? | dt, num, name? (None = collapsed), name2?, val?, hl teal|ox, bold?}],
turn {word, hit_word, big, of, head, head2, prev}, fair {title, a [..], a_extra, b [..], b_extra, word},
question 'l1|l2', save_q, end_facts [[a1, a2], [b1, b2]], ratio_line, caveat, cta_lines, q_card, cold_pill, credit."""
import math
from PIL import Image, ImageDraw


def layout_B7(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU, FA = spec['turn'], spec['fair']
    s1, s2, s3, s4, s5, s6 = (S(i) for i in range(1, 7))
    CA, CB, DIM, PAPER = OX, TEAL, (200, 200, 192), (250, 247, 238)
    HL = {'teal': ((206, 232, 228), TEAL), 'ox': ((246, 216, 206), OX)}

    # ---------------------------------------------------------------- cold-open beats (on the spoken words)
    t_pa = 0.6
    t_ap = max(t_pa + 0.25, tl.word(A['price_word'], 0.4, 1.4, before=s1))
    t_fr = max(t_ap + 0.5, tl.word(r'^fragr', t_ap + 0.1, t_ap + 0.7, before=s1))
    t_bw = max(t_fr + 0.5, tl.word(B.get('name_word', r'^beauty'), t_fr + 0.2, t_fr + 1.2, before=s1))
    t_bp = max(t_bw + 0.3, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.8, before=s1 + 0.2))
    t_no = max(t_bp + 0.3, min(s1 - 0.1, tl.word(r'^none', t_bp, t_bp + 0.5, before=s1 + 0.2)))

    def row_times(rows):
        out = []
        for it in rows:
            if it.get('word'): x = tl.word(it['word'], S(it['s']), S(it['s']) + it.get('dt', 0.6), before=S(it['s'] + 1))
            else: x = S(it['s']) + it.get('dt', 0.2)
            if out: x = max(x, out[-1] + 0.25)
            out.append(x)
        return out
    AT, BT = row_times(spec['a_rows']), row_times(spec['b_rows'])
    t_tw = max(AT[-1] + 0.5, tl.word(TU['word'], AT[-1] + 0.2, AT[-1] + 0.9, before=s4))
    t_hit = max(t_tw + 0.4, tl.word(TU['hit_word'], t_tw + 0.1, t_tw + 0.7, before=s4))
    t_x = min(s5 - 0.3, BT[min(2, len(BT) - 1)] + 0.1)                               # B act: per-ml multiple stamp
    t_ret = max(s5 + 0.6, tl.word(FA.get('word', r'retinol'), s5 + 0.3, s5 + 1.5, before=s6))
    t_q = s6; t_save = t_q + spec.get('q_card', 1.4); loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_pa, 'whoosh', 0.6), (t_ap, 'slam', 0.8), (t_fr, 'whoosh', 0.5), (t_bw, 'slam', 0.8),
                     (t_bp, 'pop', 0.8), (t_no, 'pop', 0.8), (s1 - 0.05, 'whoosh', 1.0), (t_tw - 0.05, 'whoosh', 1.0), (t_hit, 'slam', 1.0),
                     (s4 - 0.05, 'whoosh', 1.0), (t_x, 'slam', 0.9), (s5 - 0.05, 'whoosh', 0.9), (t_ret, 'pop', 0.8),
                     (t_q - 0.05, 'whoosh', 1.0), (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for x in AT + BT: tl.fx(x, 'print', 0.9)

    # ---------------------------------------------------------------- pieces
    def stake(im, a=1.0):
        l1, l2 = spec['stake']
        ImageDraw.Draw(im).rectangle((0, 0, W, 268), fill=INK + (int(230 * a),))
        text(im, l1, W / 2, 98, max(92, fit(l1, 104, 1010)), WHITE, a=a)
        text(im, l2, W / 2, 210, max(92, fit(l2, 96, 1010, 'sans:Bold')), AMBER, 'sans:Bold', a=a)

    def closeup(im, pr, t, t0, cz, hh0):
        hh = hh0 * (1.0 + 0.05 * (t - t0)); pk = pack(pr['slug']); ww = hh * pk.width / pk.height
        place(im, pr['slug'], W / 2 + (0.5 - cz[0]) * ww, 860 + (0.5 - cz[1]) * hh, hh, shadow=False)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_pa else 2 if t < t_bw else 3)
        if shot == 1:                                   # frame 0: both cards staggered, brand labels, prices, the stake
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            place(im, A['slug'], 290, 830, 1000 * z * e, rot=-2)
            place(im, B['slug'], 800, 975, 780 * z * e, rot=3)
            _pill(im, A['brand'], 340, 345, 92, INK)
            _pill(im, 'BEAUTY OF', 800, 470, 92, INK); _pill(im, 'JOSEON', 800, 575, 92, INK)
            sticker(im, A['price'], 190, 1180, 120, t, -1, CA, rot=-6)
            sticker(im, B['price'], 960, 1330, 120, t, -1, CB, rot=5)
            stake(im)
        elif shot == 2:                                 # punch-in on A's printed label; price on the spoken price; pull back
            if t < t_fr: closeup(im, A, t, t_pa, A.get('close', [0.5, 0.47]), fh(A['slug'], 2600, 2300))
            else: place(im, A['slug'], W / 2, 800, fh(A['slug'], 700, 960) * (1.02 + 0.04 * (t - t_fr)), rot=-1)
            stake(im)
            if t >= t_ap: sticker(im, f"{A['price']} · {A['size']}", W / 2, 1290, 104, t, t_ap, CA, rot=-3)
            else: text(im, A['brand'], W / 2, 1290, 104, WHITE)
        else:                                           # hard cut: B alone, its price, then the cold open's last fact
            ImageDraw.Draw(im).rectangle((0, 0, W, H), fill=(14, 46, 43, 150))
            place(im, B['slug'], W / 2, 740, fh(B['slug'], 760, 860) * (1.03 + 0.05 * (t - t_bw)), rot=1)
            stake(im)
            if t >= t_no: _pill(im, spec.get('cold_pill', 'NO FRAGRANCE LISTED'), W / 2, 1290, 92, CB, a=P(t, t_no, 0.15))
            elif t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1290, 104, t, t_bp, CB, rot=3)
            else: _pill(im, B['short'], W / 2, 1290, 92, INK)

    def receipt(im, rows, times, t, x0, y0, w, lh=122):
        """thermal paper: rows printed so far; the newest row bumps in; collapsed rows are dotted leaders"""
        shown = [k for k, x in enumerate(times) if t >= x]
        if not shown: return
        heights = [lh * (2 if rows[k].get('name2') else 1) for k in shown]
        n = len(shown); feed = ease(clamp((t - times[shown[-1]]) / 0.25))
        ph = int(36 + sum(heights) - heights[-1] * (1 - feed))
        paper = Image.new('RGBA', (w, ph + 22), (0, 0, 0, 0)); pd = ImageDraw.Draw(paper)
        pd.rectangle((0, 0, w, ph), fill=PAPER + (255,))
        for xx in range(0, w, 30): pd.polygon([(xx, ph), (xx + 15, ph + 18), (xx + 30, ph)], fill=PAPER + (255,))
        y = 18
        for j, k in enumerate(shown):
            it = rows[k]; hh = heights[j]; newest = j == n - 1
            fe = ease(clamp((t - times[k]) / 0.22)); a = fe if newest else 1.0
            sc = (1 + 0.1 * (1 - fe)) if newest else 1.0
            hl = HL.get(it.get('hl'))
            if hl: pd.rounded_rectangle((8, y + 6, w - 8, y + hh - 6), radius=14, fill=hl[0] + (255,))
            col = hl[1] if hl else INK; cy = y + lh / 2
            if it.get('name', 1) is None:               # collapsed lines of the same list
                text(paper, it['num'], 26, cy, 92, MUTED, 'sans:Bold', anchor='l', a=a)
                lw = sans(92, 'Bold').getlength(it['num']) + 50
                for xx in range(int(lw), w - 40, 26): pd.ellipse((xx, cy - 4, xx + 8, cy + 4), fill=(150, 146, 136, int(255 * a)))
            elif it.get('val'):
                text(paper, it['num'], 26, cy, 92, col, 'sans:Bold', anchor='l', a=a, scale=sc)
                text(paper, it['val'], w - 26, cy, 92, col, 'sans:Bold', anchor='r', a=a, scale=sc)
            else:
                lab = (it['num'] + ' ' if it['num'] else '') + it['name']
                text(paper, lab, 26, cy, 92, col, 'sans:Bold', anchor='l', a=a, scale=sc)
                if it.get('name2'):
                    nw = sans(92, 'Bold').getlength(it['num'] + ' ') if it['num'] else 0
                    text(paper, it['name2'], 26 + nw, cy + lh, 92, col, 'sans:Bold', anchor='l', a=a, scale=sc)
            y += hh
        _paste(im, paper, x0, y0)
        ImageDraw.Draw(im).rounded_rectangle((x0 - 14, y0 - 22, x0 + w + 14, y0 + 8), radius=12, fill=(60, 60, 58, 255))

    def act(im, t, pr, rows, times, t0, sub_col):
        d = ImageDraw.Draw(im); d.rectangle((0, 50, W, 290), fill=INK + (255,))
        text(im, pr['brand'], 30, 130, max(92, fit(pr['brand'], 110, 1010)), WHITE, anchor='l')
        text(im, 'THE RECEIPT', 30, 240, 92, sub_col, 'sans:Bold', anchor='l')
        n = sum(1 for x in times if t >= x); last = max([x for x in times if t >= x] or [t0])
        h = fh(pr['slug'], 278, 560) * (1 + 0.025 * (t - t0)) * (1 + 0.07 * (1 - P(t, last, 0.3)) * (n > 0))
        place(im, pr['slug'], 938 + 6 * ((n % 2) * 2 - 1), 760 + 10 * (n % 3), h, rot=(1.5 if n % 2 else -1.5))
        receipt(im, rows, times, t, 12, 360, 780, lh=128)

    def turn(im, t):
        lt_ = t - t_tw; on = t >= t_hit
        text(im, TU['head2'] if on else TU['head'], W / 2, 140, max(92, fit(TU['head2'] if on else TU['head'], 120, 1010)), AMBER if on else WHITE)
        ImageDraw.Draw(im).rounded_rectangle((40, 245, W - 40, 365), radius=20, fill=(246, 216, 206, 255))
        text(im, TU['prev'], W / 2, 305, max(92, fit(TU['prev'], 96, 960, 'sans:Bold')), OX, 'sans:Bold')
        place(im, A['slug'], 250, 860, fh(A['slug'], 440, 900) * (1 + 0.04 * lt_), rot=-2)
        if not on:                                       # scan line down the bottle while the line is hunted
            y = 440 + 820 * ease(clamp(lt_ / max(0.2, t_hit - t_tw)))
            ImageDraw.Draw(im).rectangle((30, y - 4, 500, y + 4), fill=AMBER + (255,))
            text(im, '?', 800, 820, 300, DIM)
        else:
            slam(im, TU['big'], 800, 720, 170, AMBER, t, t_hit)
            text(im, 'GINSENG', 800, 920, 110, WHITE, 'sans:Bold', a=P(t, t_hit + 0.05, 0.15))
            text(im, TU['of'], 800, 1050, 92, AMBER, 'sans:Bold', a=P(t, t_hit + 0.15, 0.15))

    def act_b_extra(im, t):
        if t >= t_x: stamp(im, spec.get('ratio_line', '7.6x PER ML'), W / 2, 1270, 104, t, t_x, AMBER_D, rot=-4)

    def fair(im, t):
        lt_ = t - s5
        text(im, FA['title'], W / 2, 120, max(92, fit(FA['title'], 110, 1010)), WHITE)
        for k, (pr, nums, col, y0) in enumerate(((A, FA['a'], CA, 520), (B, FA['b'], CB, 1110))):
            place(im, pr['slug'], 140, y0, fh(pr['slug'], 250, 400) * (1 + 0.03 * lt_) * (1 + 0.05 * (1 - P(t, s5, 0.25))), rot=(-3 if k == 0 else 3))
            per_row = 3; xs = [400 + 215 * (j % per_row) for j in range(len(nums))]
            for j, nn in enumerate(nums):
                yy = y0 - 120 + 150 * (j // per_row)
                _pill(im, nn, xs[j] + 60, yy, 96, col, a=P(t, s5 + 0.05 + 0.06 * j, 0.15))
            if k == 0: text(im, FA.get('a_of', 'OF 60 LINES'), 660, y0 + 170, 92, WHITE, 'sans:Bold', a=P(t, s5 + 0.2, 0.15))
            ex = FA['a_extra'] if k == 0 else FA['b_extra']
            if k == 1 or t >= t_ret:
                text(im, ex, 1050 if k == 0 else 660, y0 + 285 if k == 0 else y0 + 60, max(92, fit(ex, 96, 700, 'sans:Bold')), AMBER if k == 0 else WHITE, 'sans:Bold',
                     a=P(t, t_ret if k == 0 else s5 + 0.2, 0.15), scale=(1 + 0.12 * (1 - P(t, t_ret, 0.3))) if k == 0 else 1.0, anchor=('r' if k == 0 else 'c'))

    def question(im, t):
        t0 = t_q; y = 120
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, max(92, fit(ln.strip(), 110, 1010)), WHITE, t, t0 + 0.05 * k); y += 130
        hl = int(max(0, t - t0 - 0.35) / 0.5) % 2 if t >= t0 + 0.35 else -1
        for k, (pr, col, ln) in enumerate(((A, CA, spec['end_lines'][0]), (B, CB, spec['end_lines'][1]))):
            cx = 275 + 530 * k; on = hl == k
            place(im, pr['slug'], cx, 700, fh(pr['slug'], 420, 520) * (1 + 0.06 * (1 - P(t, t0, 0.25))) * (1.08 if on else 1.0), rot=(-2 if k == 0 else 2))
            _pill(im, pr['price'], cx, 1060, 104, col, a=P(t, t0 + 0.05, 0.15))
            text(im, ln, cx, 1205, 96, AMBER if on else WHITE, 'sans:Bold', a=P(t, t0 + 0.1, 0.15))

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        qq = spec.get('save_q', 'Pay $215 or $17?')
        text(im, qq, W / 2, 110, max(92, fit(qq, 110, 1010)), AMBER)
        d = ImageDraw.Draw(im); d.rounded_rectangle((24, 210, W - 24, 1150), radius=28, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        for k, (pr, col, y) in enumerate(((A, CA, 445), (B, CB, 915))):
            on = hl == k
            place(im, pr['slug'], 150, y, fh(pr['slug'], 220, 380) * (1 + 0.06 * (1 - P(t, t0, 0.2))) * (1.06 if on else 1.0), rot=-2)
            hd = f"{pr['price']} · {pr['size']}"
            text(im, hd, 650, y - 135, max(92, fit(hd, 110, 760)), AMBER if on else WHITE)
            for j, ln in enumerate(spec['end_facts'][k]):
                text(im, ln, 650, y + 5 + 105 * j, max(92, fit(ln, 96, 780, 'sans:Bold')), WHITE, 'sans:Bold')
        d.line([(70, 680), (W - 70, 680)], fill=(90, 90, 86, 255), width=3)
        rl = spec.get('ratio_line', '7.6x PER ML')
        text(im, rl, W / 2, 1250, max(92, fit(rl, 110, 1000)), AMBER, a=P(t, t0 + 0.9, 0.2), scale=1 + 0.15 * (1 - P(t, t0 + 0.9, 0.3)))
        cv = spec.get('caveat', "A list isn't an amount.")
        text(im, cv, W / 2, 1370, max(92, fit(cv, 96, 1010, 'sans:Bold')), DIM, 'sans:Bold')
        for k, ln in enumerate(spec.get('cta_lines') or CTA_LINES):
            if t >= t0 + 1.8: rise(im, ln, W / 2, 1490 + 104 * k, max(92, fit(ln, 96, 1010, 'sans:Bold')), AMBER, t, t0 + 1.8 + 0.12 * k, 'sans:Bold')

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1)
        elif t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s5: fair(im, t)
        elif t >= s4: act(im, t, B, spec['b_rows'], BT, s4, (120, 200, 190)); act_b_extra(im, t)
        elif t >= t_tw: turn(im, t)
        elif t >= s1: act(im, t, A, spec['a_rows'], AT, s1, AMBER)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
