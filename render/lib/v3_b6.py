"""Layout B, variant B6 'label receipt' (receipt family, dark), Dec 21 2026.

Luxury A vs budget B. The stake is a price difference ('$105 vs $13 / WHAT DOES +$92 ADD?') and the ending answers it
with what each label lists that the other doesn't. Cold open: both packs giant, brand + price under each, the stake on
top from frame 0; punch-in on A's lid at 0.6 s with a price sticker on the spoken price; hard cut to B, its price, then a
close-up of B's printed front. The difference receipt: A's price, minus B's, = the difference, printed on the words.
Act A: A's receipt (collapsed 'No. 1-12' row, then the named rows print, the hunted row lit on its word) with a big
counter beside A's pack. Act B: B's receipt, its named rows lit on their words. Turn (#12): 'NIACINAMIDE ON THE $105
LIST?' + A's whole label as a barcode scanned left to right, a giant '0' on the spoken zero; then the same check the
other way for B (fairness). Match tally (only A / only B / both), then the question card and the save card (question,
both packs, price + size, two facts each, the match line, caveat, Weekly Edit line, highlight cycle); the last 0.5 s
returns to frame 0 (loop).

spec: a/b {slug, brand, brand_lines, short, price, size, total, price_word, close [x, y], rows [[No. or 'a-b', name or
null], ...], hits {No.: regex}} (A: count_rows [first, last], count_label, hit, hit_word, hit_name), stake [l1, l2], s_q,
s_a, s_b, s_turn, s_turn2, s_match, q_s, diff_word, label_word, turn/turn2 {name, sub, word}, match {n, word, a_only,
b_only}, question 'l1|l2', save_q, end_facts [[a1, a2], [b1, b2]], match_line, caveat, cta_lines, q_card, credit."""
import math
from PIL import Image, ImageDraw


def layout_B6(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU, T2, MA = spec['turn'], spec['turn2'], spec['match']
    s_q, s_a, s_b, s_t, s_t2, s_m, t_q = (S(spec[k]) for k in ('s_q', 's_a', 's_b', 's_turn', 's_turn2', 's_match', 'q_s'))
    t_pa = 0.6                                                     # punch-in on A (0.3 s and 1.0 s frames differ)
    t_ap = max(t_pa + 0.25, tl.word(A['price_word'], 0.5, 1.4, before=s_q))
    t_bw = max(t_ap + 0.45, tl.word(B.get('name_word', r'^elf'), t_ap + 0.2, t_ap + 0.8, before=s_q))
    t_bp = max(t_bw + 0.3, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.5, before=s_q + 0.2))
    t_bc = min(t_bp + 0.6, s_q - 0.25)                             # B's printed front, close
    t_r1, t_r2 = s_q + 0.05, s_q + 0.35
    t_df = max(t_r2 + 0.3, tl.word(spec.get('diff_word', r'92|^ninety'), s_q, t_r2 + 0.3, before=s_a))
    t_lb = max(t_df + 0.45, tl.word(spec.get('label_word', r'^extra'), t_df + 0.2, t_df + 0.6, before=s_a))
    t_ah = max(s_a + 1.2, tl.word(A['hit_word'], s_a + 0.6, s_a + 1.6, before=s_b))
    b_seven = None
    b_hits = {int(k): max(s_b + 0.3, tl.word(v, s_b + 0.2, s_b + 0.6, before=s_t)) for k, v in B['hits'].items()}
    t_z1 = max(s_t + 0.9, tl.word(TU['word'], s_t + 0.5, s_t + 1.4, before=s_t2))
    t_z2 = max(s_t2 + 0.6, tl.word(T2['word'], s_t2 + 0.3, s_t2 + 0.9, before=s_m))
    t_mn = max(s_m + 0.05, tl.word(MA['word'], s_m, s_m + 0.2, before=t_q))
    t_save = t_q + spec.get('q_card', 1.1); loop_t = end - 0.5
    CA, CB, DIM, PAPER = OX, TEAL, (200, 200, 192), (250, 247, 238)
    for x, k, gn in ((0.0, 'slam', 0.9), (t_pa, 'whoosh', 0.6), (t_ap, 'slam', 0.8), (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8),
                     (t_bc, 'whoosh', 0.5), (s_q - 0.05, 'whoosh', 1.0), (t_r1, 'print', 0.9), (t_r2, 'print', 0.9), (t_df, 'slam', 0.9),
                     (t_lb, 'pop', 0.9), (s_a - 0.05, 'whoosh', 1.0), (t_ah, 'slam', 0.9), (s_b - 0.05, 'whoosh', 1.0),
                     (s_t - 0.05, 'whoosh', 1.0), (t_z1, 'slam', 1.0), (s_t2 - 0.05, 'whoosh', 1.0), (t_z2, 'slam', 1.0),
                     (s_m - 0.05, 'whoosh', 0.9), (t_mn + 0.1, 'slam', 0.9), (t_q - 0.05, 'whoosh', 1.0), (t_save, 'whoosh', 0.8),
                     (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for v in b_hits.values(): tl.fx(v, 'pop', 0.8)

    # ---------------------------------------------------------------- receipt rows: when each row prints
    def a_times():
        rows = A['rows']; n = len(rows); t0 = s_a + 0.15; t1 = t_ah - 0.15
        out = [t0]
        for k in range(1, n - 1): out.append(t0 + 0.2 + (t1 - t0 - 0.2) * (k - 1) / max(1, n - 3))
        out.append(t_ah); return out

    def b_times():
        rows = B['rows']; out = []; last = s_b + 0.1
        for k, (num, name) in enumerate(rows):
            if isinstance(num, int) and num in b_hits: x = b_hits[num] + (0.25 if (k > 0 and rows[k - 1][0] in b_hits and b_hits[rows[k - 1][0]] == b_hits[num]) else 0)
            else:
                nxt = next((b_hits[r[0]] for r in rows[k + 1:] if isinstance(r[0], int) and r[0] in b_hits), last + 0.4)
                x = max(last + 0.05, nxt - 0.3)
            out.append(x); last = x
        return out
    AT, BT = a_times(), b_times()
    t_b7 = max(min(b_hits.values()) + 0.3, tl.word(B.get('num_word', r'^7|^seven'), min(b_hits.values()) + 0.2, min(b_hits.values()) + 0.9, before=s_t))
    t_pep = max(t_b7 + 0.5, min([v for k, v in b_hits.items() if v > min(b_hits.values()) + 0.1] or [s_t]))
    tl.fx(t_b7, 'slam', 0.8)

    def receipt(im, pr, times, t, x0, y0, w, vis=6, rh=104, col=CA, hot=()):
        """thermal paper: rows printed so far, last `vis` visible, newest row bumps; hot rows highlighted"""
        n = sum(1 for x in times if t >= x)
        if n <= 0: return 0
        rows = list(range(max(0, n - vis), n)); ph = len(rows) * rh + 36
        paper = Image.new('RGBA', (w, ph + 22), (0, 0, 0, 0)); pd = ImageDraw.Draw(paper)
        pd.rectangle((0, 0, w, ph), fill=PAPER + (255,))
        for xx in range(0, w, 30): pd.polygon([(xx, ph), (xx + 15, ph + 18), (xx + 30, ph)], fill=PAPER + (255,))
        for j, k in enumerate(rows):
            num, name = pr['rows'][k]; y = 18 + j * rh + rh / 2; newest = k == n - 1
            fe = ease(clamp((t - times[k]) / 0.22))
            is_hot = isinstance(num, int) and num in hot
            if is_hot: pd.rounded_rectangle((8, y - rh / 2 + 6, w - 8, y + rh / 2 - 6), radius=14, fill=col + (255,))
            tc = WHITE if is_hot else INK
            a = fe if newest else (1.0 if is_hot else 0.62)
            lab = f"{num:02d}" if isinstance(num, int) else f"No. {num}"
            if name is None:
                text(paper, lab, 24, y, 112, MUTED, 'sans:Bold', anchor='l', a=a)
                lw = sans(112, 'Bold').getlength(lab) + 60
                for xx in range(int(lw), w - 40, 26): pd.ellipse((xx, y - 4, xx + 8, y + 4), fill=(150, 146, 136, int(255 * a)))
            else:
                text(paper, lab, 24, y, 112, tc, 'sans:Bold', anchor='l', a=a)
                text(paper, name, 196, y, 112, tc, 'sans:Bold', anchor='l', a=a, scale=(1 + 0.1 * (1 - fe)) if newest else 1.0)
        _paste(im, paper, x0, y0)
        ImageDraw.Draw(im).rounded_rectangle((x0 - 14, y0 - 22, x0 + w + 14, y0 + 8), radius=12, fill=(60, 60, 58, 255))
        return n

    def header(im, l1, l2, a=1.0):
        text(im, l1, W / 2, 110, fit(l1, 130, 1000), WHITE, a=a)
        text(im, l2, W / 2, 238, fit(l2, 100, 1000, 'sans:Bold'), AMBER, 'sans:Bold', a=a)

    def closeup(im, pr, t, t0, cz, hh0):
        hh = hh0 * (1.0 + 0.05 * (t - t0)); pk = pack(pr['slug']); ww = hh * pk.width / pk.height
        place(im, pr['slug'], W / 2 + (0.5 - cz[0]) * ww, 900 + (0.5 - cz[1]) * hh, hh, shadow=False)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_pa else 2 if t < t_bw else 3 if t < s_q else 4)
        if shot == 1:                                   # frame 0: both packs big, brand + price under each, the stake
            z = 1 + 0.03 * t; e = 1 + 0.06 * (1 - P(t, 0, 0.3))
            # the packs overlap (A's lid stays clear) so together they fill > 1/3 of the frame
            place(im, A['slug'], 355, 650, 610 * z * e, rot=-2)
            place(im, B['slug'], 760, 810, 540 * z * e, rot=3)
            for k, pr in enumerate((A, B)):
                cx = (300, 840)[k]
                for j, ln in enumerate(pr['brand_lines']):
                    text(im, ln, cx, 1170 + 100 * j, fit(ln, 100, (600, 420)[k], 'sans:Bold'), WHITE, 'sans:Bold')
                text(im, pr['price'], cx, 1385, 150, AMBER if k == 0 else WHITE)
            ImageDraw.Draw(im).ellipse((870 - 62, 380 - 62, 870 + 62, 380 + 62), fill=INK + (255,), outline=AMBER + (255,), width=5)
            text(im, 'vs', 870, 372, 100, AMBER, 'bod:600-italic')
            header(im, *spec['stake'])
        elif shot == 2:                                 # punch-in on A's lid; price sticker on the spoken price
            if t < t_ap: closeup(im, A, t, t_pa, A.get('close', [0.5, 0.3]), fh(A['slug'], 2100, 2400))
            else: place(im, A['slug'], W / 2, 800, fh(A['slug'], 1000, 900) * (1.04 + 0.05 * (t - t_ap)), rot=-1)
            ImageDraw.Draw(im).rectangle((0, 0, W, 320), fill=INK + (225,))
            ImageDraw.Draw(im).rectangle((0, 1270, W, 1460), fill=INK + (200,))
            header(im, *spec['stake'])
            if t >= t_ap: sticker(im, f"{A['price']} · {A['size']}", W / 2, 1360, 120, t, t_ap, CA, rot=-4)
            else: text(im, A['name'], W / 2, 1360, fit(A['name'], 110, 1000), WHITE)
        elif shot == 3:                                 # hard cut: B alone, then its printed front close
            ImageDraw.Draw(im).rectangle((0, 0, W, H), fill=(14, 46, 43, 150))
            if t >= t_bc: closeup(im, B, t, t_bc, B.get('close', [0.62, 0.66]), fh(B['slug'], 2000, 2300))
            else: place(im, B['slug'], W / 2, 860, fh(B['slug'], 820, 900) * (1.03 + 0.06 * (t - t_bw)), rot=1)
            ImageDraw.Draw(im).rectangle((0, 0, W, 320), fill=INK + (225,))
            ImageDraw.Draw(im).rectangle((0, 1270, W, 1460), fill=INK + (200,))
            header(im, *spec['stake'])
            if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1360, 120, t, t_bp, CB, rot=4)
            else: text(im, B['name'], W / 2, 1360, fit(B['name'], 110, 1000), WHITE)

    def diff(im, t):                                    # the difference receipt
        lt_ = t - s_q
        text(im, 'THE DIFFERENCE', W / 2, 110, fit('THE DIFFERENCE', 120, 1000), WHITE)
        for k, pr in enumerate((A, B)):
            place(im, pr['slug'], 250 + 580 * k, 400, fh(pr['slug'], 340, 300) * (1 + 0.03 * lt_), rot=(-3 if k == 0 else 3))
        x0, w, y0 = 40, W - 80, 640
        up = ease(clamp(lt_ / 0.3)); yy = y0 + 500 * (1 - up)
        d = ImageDraw.Draw(im); ph = 680
        d.rectangle((x0, yy, x0 + w, yy + ph), fill=PAPER + (255,))
        for xx in range(x0, x0 + w, 30): d.polygon([(xx, yy + ph), (xx + 15, yy + ph + 18), (xx + 30, yy + ph)], fill=PAPER + (255,))
        rows = ((t_r1, A['short'], A['price'], INK), (t_r2, B['short'], '− ' + B['price'], INK))
        for j, (tt, l, r, c) in enumerate(rows):
            if t < tt: continue
            a = P(t, tt, 0.2); y = yy + 90 + 130 * j
            text(im, l, x0 + 40, y, fit(l, 104, 640, 'sans:Bold'), c, 'sans:Bold', anchor='l', a=a)
            text(im, r, x0 + w - 40, y, 96, c, anchor='r', a=a)
        if t >= t_r2 + 0.15:
            for xx in range(x0 + 40, x0 + w - 40, 28): d.rectangle((xx, yy + 300, xx + 14, yy + 306), fill=(120, 116, 108, 255))
        if t >= t_df:
            text(im, spec.get('diff_txt', '= +$92'), W / 2, yy + 420, 170, CA, scale=1 + 0.25 * (1 - P(t, t_df, 0.25)))
        if t >= t_lb:
            _pill(im, "WHAT'S EXTRA?", W / 2, yy + 580, 96, OX, a=P(t, t_lb, 0.18))

    def act_a(im, t):
        lt_ = t - s_a; hot = t >= t_ah
        hd = A['hit_name'] if hot else A['short']
        slam(im, hd, W / 2, 120, fit(hd, 130, 1000), AMBER if hot else WHITE, t, t_ah if hot else -1)
        place(im, A['slug'], 230, 480, fh(A['slug'], 380, 380) * (1 + 0.03 * lt_) * (1 + 0.06 * (1 - P(t, AT[min(len(AT) - 1, sum(1 for x in AT if t >= x)) - 1] if t >= AT[0] else s_a, 0.25))), rot=-2)
        c0, c1 = A['count_rows']; shown = [r[0] for r, x in zip(A['rows'], AT) if t >= x + 0.12 and isinstance(r[0], int) and c0 <= r[0] <= c1]
        if hot:
            stamp(im, f"No. {A['hit']}", 750, 400, 130, t, t_ah, OX, rot=-5)
            text(im, f"OF {A['total']}", 750, 580, 100, WHITE, 'sans:Bold', a=P(t, t_ah + 0.15, 0.2))
        else:
            text(im, A['count_label'], 750, 285, fit(A['count_label'], 100, 640, 'sans:Bold'), DIM, 'sans:Bold')
            # #14: the count is the final value from its first frame (never a running tally)
            text(im, f"{c1 - c0 + 1}", 750, 462, 200, WHITE, scale=1 + 0.12 * (1 - P(t, s_a + 0.1, 0.25)))
            text(im, f"LINES {c0}–{c1}", 750, 600, 100, AMBER, 'sans:Bold', a=P(t, s_a + 0.15, 0.2))
        receipt(im, A, AT, t, 30, 760, W - 60, vis=4, rh=136, col=CA, hot=(A['hit'],) if hot else ())

    def act_b(im, t):
        lt_ = t - s_b
        lit = [k for k, v in b_hits.items() if t >= v]
        peps = sorted(k for k in lit if k != min(b_hits))
        hd = (f"+ {len(peps)} PEPTIDES" if peps else B['hit_name']) if lit else B['short']
        slam(im, hd, W / 2, 120, fit(hd, 130, 1000), AMBER if lit else WHITE, t, max([b_hits[k] for k in lit], default=-1))
        t_last = max([b_hits[k] for k in lit], default=s_b)
        place(im, B['slug'], W - 250, 480, fh(B['slug'], 380, 380) * (1 + 0.03 * lt_) * (1 + 0.06 * (1 - P(t, t_last, 0.25))), rot=2)
        if lit:
            first = min(lit)
            if peps: stamp(im, "No. " + " · ".join(str(k) for k in peps), 310, 450, 110, t, b_hits[peps[0]], CB, rot=-4)
            elif t >= t_b7: stamp(im, f"No. {first}", 310, 450, 130, t, t_b7, CB, rot=4)
            else: text(im, "LINE ?", 310, 450, 110, DIM, 'sans:Bold')
        else:
            text(im, f"{B['total']} LINES", 310, 450, 110, WHITE)
        receipt(im, B, BT, t, 30, 760, W - 60, vis=4, rh=136, col=CB, hot=tuple(lit))
        if t_b7 <= t < t_pep:                            # the jar's own front says it: close crop under the receipt
            pk = pack(B['slug']); bx = B.get('front_box', [0.42, 0.75, 0.99, 0.905])
            cr = pk.crop((int(pk.width * bx[0]), int(pk.height * bx[1]), int(pk.width * bx[2]), int(pk.height * bx[3])))
            ww = 960 * (1 + 0.04 * (t - t_b7)); hh = ww * cr.height / cr.width; cr = cr.resize((int(ww), int(hh)), Image.BILINEAR)
            m = Image.new('L', cr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cr.width - 1, cr.height - 1), radius=26, fill=255)
            c2 = Image.new('RGBA', cr.size, (0, 0, 0, 0)); c2.paste(cr, (0, 0), m)
            a = P(t, t_b7, 0.2); y = 1330
            if a < 1: c2.putalpha(c2.split()[3].point(lambda v: int(v * a)))
            _paste(im, c2, int(W / 2 - cr.width / 2), int(y - cr.height / 2 + 40 * (1 - a)))
            ImageDraw.Draw(im).rounded_rectangle((W / 2 - cr.width / 2, y - cr.height / 2, W / 2 + cr.width / 2, y + cr.height / 2), radius=26, outline=AMBER + (255,), width=5)
            _pill(im, 'ON ITS OWN FRONT', W / 2, y - cr.height / 2 - 20, 92, CB)

    def turn(im, t, pr, tu, t0, tz, col):
        lt_ = t - t0
        _pill(im, tu['name'], W / 2, 120, 104, col)
        text(im, tu['sub'], W / 2, 270, fit(tu['sub'], 104, 1000, 'sans:Bold'), WHITE, 'sans:Bold')
        on = t >= tz
        place(im, pr['slug'], 270 if on else W / 2, 640, fh(pr['slug'], 460 if not on else 420, 420) * (1 + 0.04 * lt_), rot=(-3 if on else 0))
        if on:
            slam(im, '0', 770, 620, 400, col, t, tz)
        else:                                           # scanning
            text(im, 'SCANNING', W / 2, 960, 100, DIM, 'sans:Bold', a=0.6 + 0.4 * math.sin(t * 12) ** 2)
        _barcode(im, 60, 1080, W - 120, 220, pr['total'], t, t0 - 1.0, t0 - 0.9, {}, dim_upto=pr['total'])   # whole label at once (#14)
        k = int(pr['total'] * ease(clamp((t - t0 - 0.1) / max(0.01, tz - 0.2 - t0)))) if t < tz else pr['total']
        if t < tz and k > 0:
            x = 60 + (W - 120) * k / pr['total']; ImageDraw.Draw(im).rectangle((x - 3, 1050, x + 3, 1330), fill=AMBER + (255,))
        lab = f"OF {pr['total']} LINES" if on else f"{pr['total']} LINES"   # #14: no running line counter
        text(im, lab, W / 2, 1400, 100, AMBER if on else WHITE, 'sans:Bold')

    def match(im, t):
        lt_ = t - s_m
        text(im, 'THE TALLY', W / 2, 110, fit('THE TALLY', 120, 1000), WHITE)
        rows = ((f"ONLY ON {A['price']}", MA['a_only'], CA), (f"ONLY ON {B['price']}", MA['b_only'], CB), ('ON BOTH', MA['n'], AMBER_D))
        d = ImageDraw.Draw(im); x0, w, y0 = 40, W - 80, 260
        d.rectangle((x0, y0, x0 + w, y0 + 700), fill=PAPER + (255,))
        for xx in range(x0, x0 + w, 30): d.polygon([(xx, y0 + 700), (xx + 15, y0 + 718), (xx + 30, y0 + 700)], fill=PAPER + (255,))
        for j, (l, v, c) in enumerate(rows):
            tt = s_m + 0.05 + 0.12 * j if j < 2 else t_mn; y = y0 + 130 + 210 * j
            if t < tt: continue
            if j == 2: d.rounded_rectangle((x0 + 16, y - 80, x0 + w - 16, y + 80), radius=16, fill=(246, 222, 190, 255))
            text(im, l, x0 + 40, y, fit(l, 104, 700, 'sans:Bold'), c, 'sans:Bold', anchor='l', a=P(t, tt, 0.15))
            text(im, f"{v}", x0 + w - 40, y, 120, c, anchor='r', scale=1 + 0.2 * (1 - P(t, tt, 0.25)))
        for k, pr in enumerate((A, B)):
            place(im, pr['slug'], 270 + 540 * k, 1290, fh(pr['slug'], 340, 300) * (1 + 0.03 * lt_), rot=(-3 if k == 0 else 3))
        if t >= t_mn + 0.3: stamp(im, f"{MA['n']} MATCH", W / 2, 1075, 104, t, t_mn + 0.3, AMBER_D, rot=-4)

    def question(im, t):
        t0 = t_q; y = 110
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 120, 1000), WHITE, t, t0 + 0.05 * k); y += 135
        hl = int(max(0, t - t0 - 0.35) / 0.5) % 2 if t >= t0 + 0.35 else -1
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 275 + 530 * k; on = hl == k
            place(im, pr['slug'], cx, 720, fh(pr['slug'], 460, 500) * (1 + 0.06 * (1 - P(t, t0, 0.25))) * (1.08 if on else 1.0), rot=(-2 if k == 0 else 2))
            _pill(im, pr['price'], cx, 1080, 104, col, a=P(t, t0 + 0.05, 0.15))
            text(im, f"{pr['total']} LINES", cx, 1250, 100, AMBER if on else WHITE, 'sans:Bold', a=P(t, t0 + 0.1, 0.15))

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        qq = spec.get('save_q', 'Which would you pay for?')
        text(im, qq, W / 2, 110, fit(qq, 110, 1000), AMBER)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 210, W - 30, 1170), radius=28, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        for k, (pr, col, y) in enumerate(((A, CA, 450), (B, CB, 930))):
            on = hl == k
            place(im, pr['slug'], 170, y, fh(pr['slug'], 250, 300) * (1 + 0.06 * (1 - P(t, t0, 0.2))) * (1.06 if on else 1.0), rot=-2)
            hd = f"{pr['price']} · {pr['size']}"
            text(im, hd, 690, y - 125, fit(hd, 110, 680), AMBER if on else WHITE)
            for j, ln in enumerate(spec['end_facts'][k]):
                text(im, ln, 680, y + 5 + 100 * j, fit(ln, 96, 740, 'sans:Bold'), WHITE, 'sans:Bold')
        d.line([(80, 690), (W - 80, 690)], fill=(90, 90, 86, 255), width=3)
        ml = spec.get('match_line', '10 NAMES MATCH')
        text(im, ml, W / 2, 1265, fit(ml, 110, 980), AMBER)
        cv = spec.get('caveat', "A list isn't an amount.")
        text(im, cv, W / 2, 1385, fit(cv, 96, 1000, 'sans:Bold'), DIM, 'sans:Bold')
        for k, ln in enumerate(spec.get('cta_lines') or CTA_LINES):
            text(im, ln, W / 2, 1500 + 100 * k, fit(ln, 96, 1000, 'sans:Bold'), AMBER, 'sans:Bold')

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s_m: match(im, t)
        elif t >= s_t2: turn(im, t, B, T2, s_t2, t_z2, CB)
        elif t >= s_t: turn(im, t, A, TU, s_t, t_z1, CA)
        elif t >= s_b: act_b(im, t)
        elif t >= s_a: act_a(im, t)
        elif t >= s_q: diff(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
