"""Layout A, variant A8 'double strand' (Dec 28 2026): A grammar (icon vs drugstore, dark, hard number at frame 0)
with a new composition built around a DNA-ladder motif.

Cold open: stake (multiple + line claim, >= 96 px) over two overlapping studio cards with brand + price pills;
punch-in on A at its spoken price (sticker), hard cut to B at its name (sticker on its price), both side by side + a
size stamp. Hero A / hero B: card left, a graduated measuring vial right that fills to the size on the size word.
Per-ml: two vertical columns rise from the product cards (values only once settled) + ratio stamp.
Strands: one twisting ladder per list (one rung per ingredient line, rung count = list length); the rungs light
down to the shared ingredient's line on the spoken words, and a callout shows 'No. n / NAME' (final values at once).
Turn (#12): a label close-up (one claim line, full width) + giant stated % + 'A PRINTS NO %'. What A adds (line
tiles lit), what B adds (rows), each with the other side's same check. Question, save card (question on it, caveat,
CTA); the last 0.5 s returns to frame 0 (loop).

spec: a/b {slug, brand, name, price, size, ml, per, per_txt, total, hit, price_word, name_word, size_word, col},
stake [l1, l2], cold_stamp, per_title, ratio, strand {title, name, word_a, word_b, gap}, turn {crop, big, l1, l2, word},
adds_a {title, big, tiles [line numbers], other}, adds_b {title, rows [[label, name, word]], other},
question 'l1|l2', save_rows {a, b}, save_top, save_q, caveat, cta_lines, credit, q_card."""
import math
from PIL import Image, ImageDraw


def layout_A8(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # renderer helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; ST = spec['strand']; TU = spec['turn']
    XA, XB = spec['adds_a'], spec['adds_b']
    s1, s2, s3, s4, s5, s6, s7, s8, t_q = (S(i) for i in range(1, 10))
    CA, CB = tuple(A.get('col', TEAL)), tuple(B.get('col', OX))
    DIM = (196, 196, 188); PANEL = (28, 31, 36); NAVY = (20, 26, 38)
    t_ap = max(0.55, tl.word(A['price_word'], 0.2, 0.7, before=s1))
    t_bw = max(t_ap + 0.5, tl.word(B['name_word'], t_ap + 0.2, t_ap + 0.8, before=s1))
    t_bp = max(t_bw + 0.3, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.5, before=s1))
    t_both = min(s1 - 0.3, max(t_bp + 0.8, s1 - 0.6))
    t_asz = max(s1 + 0.2, tl.word(A.get('size_word', r'^eight|^18'), s1 + 0.1, s1 + 0.5, before=s2))
    t_bsz = max(s2 + 0.2, tl.word(B.get('size_word', r'^thirty|^30'), s2 + 0.1, s2 + 0.5, before=s3))
    t_pa = max(s3 + 0.4, tl.word(r'^\$?6|^six', s3, s3 + 0.5, before=s4))
    t_pb = max(t_pa + 0.9, tl.word(r'^\$?0?\.?8|^eighty|^87', t_pa + 0.8, t_pa + 1.6, before=s4))
    t_rat = max(t_pb + 0.5, s4 - 0.9)
    t_ha = max(s4 + 0.4, tl.word(ST.get('word_a', r'^nine|^9'), s4 + 0.4, s4 + 1.2, before=s5))   # A's hit line spoken
    t_hb = max(s5 + 0.3, tl.word(ST.get('word_b', r'^eight|^8'), s5 + 0.3, s5 + 0.8, before=s6))  # B's hit line spoken
    t_gap = min(s6 - 0.25, t_hb + 0.6)
    t_big = max(s6 + 0.2, tl.word(TU.get('word', r'^prints'), s6 + 0.3, s6 + 0.7, before=s7))
    t_tiles = s7 + 0.35
    t_xa_big = max(s7 + 0.3, tl.word(r'^nine|^9', s7 + 0.2, s7 + 0.5, before=s8))
    t_xb = []
    for j, r in enumerate(XB['rows']):
        prev = t_xb[-1] if t_xb else s8
        t_xb.append(max(prev + 0.4, tl.word(r[2], prev + 0.1, prev + 0.7, before=t_q) - 0.2))
    t_save = t_q + spec.get('q_card', 1.3)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_ap, 'slam', 0.8), (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8), (t_both, 'slam', 0.7),
                     (s1 - 0.05, 'whoosh', 1.0), (t_asz, 'pop', 0.8), (s2 - 0.05, 'whoosh', 1.0), (t_bsz, 'pop', 0.8),
                     (s3 - 0.05, 'whoosh', 1.0), (t_pa, 'tick', 0.7), (t_pb, 'tick', 0.7), (t_rat, 'slam', 0.9),
                     (s4 - 0.05, 'whoosh', 1.0), (t_ha, 'slam', 0.9), (s5 - 0.05, 'whoosh', 0.7), (t_hb, 'slam', 0.9), (t_gap, 'pop', 0.8),
                     (s6 - 0.05, 'whoosh', 1.0), (t_big, 'slam', 1.0), (s7 - 0.05, 'whoosh', 1.0), (t_xa_big, 'slam', 0.8),
                     (s8 - 0.05, 'whoosh', 1.0), *((x_, 'pop', 0.9) for x_ in t_xb), (t_q - 0.05, 'whoosh', 1.0), (t_q + 0.2, 'slam', 0.8),
                     (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)

    def stake(im, n=2):
        L = spec['stake']
        text(im, L[0], W / 2, 100, max(96, fit(L[0], 140, 1010)), WHITE)
        if n > 1:
            for j, ln in enumerate(L[1:]):
                text(im, ln, W / 2, 232 + 112 * j, max(96, fit(ln, 104, 1010, 'sans:Bold')), AMBER, 'sans:Bold')

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap else 2 if t < t_bw else 3 if t < t_both else 4)
        if shot == 1:                                     # frame 0: stake + two big overlapping cards + pills under them
            z = 1 + 0.03 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            place(im, B['slug'], 875, 690, fh(B['slug'], 420, 770) * z * e, rot=3)
            place(im, A['slug'], 355, 775, fh(A['slug'], 630, 920) * z * e, rot=-3)
            stake(im)
            _pill_in(im, f"{A['brand']} {A['price']}", 330, 1195, 92, CA)
            _pill_in(im, f"{B['brand']} {B['price']}", 750, 1305, 92, CB)
        elif shot == 2:                                   # punch-in on A + price sticker
            lt_ = t - t_ap
            place(im, A['slug'], W / 2, 760, fh(A['slug'], 900, 860) * (1.0 + 0.05 * lt_), rot=-1)
            stake(im, 1)
            sticker(im, f"{A['price']} · {A['size']}", W / 2, 1260, 120, t, t_ap, CA, rot=-4)
        elif shot == 3:                                   # hard cut to B + its sticker
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 720, fh(B['slug'], 900, 940) * (1.0 + 0.05 * lt_), rot=1)
            text(im, B['brand'], W / 2, 130, fit(B['brand'], 150, 1000), WHITE)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1260, 120, t, t_bp, CB, rot=4)
            else: text(im, B['size'], W / 2, 1260, 120, WHITE)
        else:                                             # both side by side + size stamp
            lt_ = t - t_both
            for k, pr in enumerate((A, B)):
                cx = 280 + 520 * k
                place(im, pr['slug'], cx, 720, fh(pr['slug'], 480, 640) * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
                text(im, pr['price'], cx, 1110, 120, AMBER if k == 0 else WHITE)
            stake(im, 1)
            stamp(im, spec.get('cold_stamp', ''), W / 2, 1255, 100, t, t_both, OX, rot=-3)

    def vial(im, cx, top, bot, frac, col, a=1.0):
        d = ImageDraw.Draw(im); w = 170
        d.rounded_rectangle((cx - w / 2, top, cx + w / 2, bot), radius=40, outline=WHITE + (int(220 * a),), width=6)
        lv = bot - 12 - (bot - top - 24) * frac
        if frac > 0: d.rounded_rectangle((cx - w / 2 + 12, lv, cx + w / 2 - 12, bot - 12), radius=30, fill=col + (int(255 * a),))
        for i in range(1, 6):                             # graduation ticks (no numbers: the size word carries the value)
            y = bot - 12 - (bot - top - 24) * i / 6
            d.line([(cx + w / 2 - 50, y), (cx + w / 2 - 8, y)], fill=WHITE + (int(160 * a),), width=4)

    def hero(im, t, pr, t0, t_sz, side, col):
        lt_ = t - t0
        x = 360 + side * 700 * (1 - ease(clamp(lt_ / 0.35)))
        place(im, pr['slug'], x, 780, fh(pr['slug'], 600, 860) * (1 + 0.05 * lt_), rot=-side * 1.5)
        text(im, pr['brand'], W / 2, 120, fit(pr['brand'], 140, 1000), WHITE)
        text(im, pr['name'], W / 2, 245, max(92, fit(pr['name'], 96, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        fr = pr['ml'] / max(A['ml'], B['ml']) * ease(clamp((t - t_sz) / 0.5)) if t >= t_sz else 0
        vial(im, 860, 420, 1130, fr, col)
        if t >= t_sz + 0.5: slam(im, pr['size'], 860, 1240, 120, AMBER, t, t_sz + 0.5)
        sticker(im, pr['price'], 360, 1240, 120, t, t0 + 0.25, col, rot=4 * side)

    def per(im, t):
        t0 = s3; lt_ = t - t0
        pt = spec.get('per_title', 'PRICE PER ML')
        text(im, pt, W / 2, 115, max(96, fit(pt, 116, 1000)), WHITE)
        mx = max(A['per'], B['per']); d = ImageDraw.Draw(im)
        for k, (pr, col, ts) in enumerate(((A, CA, t_pa), (B, CB, t_pb))):
            cx = 300 + 480 * k; base = 900
            place(im, pr['slug'], cx, 1135, fh(pr['slug'], 320, 420) * (1 + 0.03 * lt_), rot=(-2 if k == 0 else 2))
            ts = s3 + 0.1 if k == 0 else ts
            gr = ease(clamp((t - ts + 0.3) / 0.45)) if t >= ts - 0.3 else 0
            hcol = max(30, 560 * pr['per'] / mx) * gr
            d.rounded_rectangle((cx - 110, base - 560, cx + 110, base), radius=30, outline=(70, 74, 80, 255), width=4)
            if hcol > 4: d.rounded_rectangle((cx - 110, base - hcol, cx + 110, base), radius=30, fill=col + (255,))
            if gr >= 1: text(im, f"{pr['per_txt']}/ML", cx, base - hcol - 80, 104, AMBER, a=P(t, ts + 0.15, 0.15))
        if t >= t_rat: stamp(im, spec['ratio'], 740, 560, 104, t, t_rat, AMBER_D, rot=-4)

    def ladder(im, cx, n, hit, lit_to, col, phase, top=720, bot=1120):
        """one twisting ladder: n rungs (one per ingredient line), rungs 1..lit_to lit, the hit rung glows"""
        d = ImageDraw.Draw(im); amp = 130
        ys = [top + (bot - top) * i / (n - 1) for i in range(n)]
        for side in (0, 1):                               # the two backbones
            pts = [(cx + amp * math.sin(phase + i * 0.42 + side * math.pi), y) for i, y in enumerate(ys)]
            d.line(pts, fill=(120, 126, 132, 255), width=6, joint='curve')
        for i, y in enumerate(ys):
            x1 = cx + amp * math.sin(phase + i * 0.42); x2 = cx + amp * math.sin(phase + i * 0.42 + math.pi)
            on = i + 1 <= lit_to; is_hit = (i + 1 == hit and lit_to >= hit)
            c = (AMBER if is_hit else col) if on else (60, 64, 70)
            d.line([(x1, y), (x2, y)], fill=c + (255,), width=16 if is_hit else 8)
            if is_hit:
                d.ellipse((cx - 30, y - 30, cx + 30, y + 30), fill=AMBER + (255,))
        return ys[hit - 1]

    def strands(im, t):
        lt_ = t - s4; ph = lt_ * 1.6; d = ImageDraw.Draw(im)
        if t >= t_gap: slam(im, ST['gap'], W / 2, 105, max(96, fit(ST['gap'], 120, 1000)), AMBER, t, t_gap)
        else: text(im, ST['title'], W / 2, 105, max(96, fit(ST['title'], 120, 1000)), WHITE)
        ys = []
        for k, (pr, col, th) in enumerate(((A, CA, t_ha), (B, CB, t_hb))):
            cx = 280 + 520 * k
            place(im, pr['slug'], cx, 335, fh(pr['slug'], 320, 330) * (1 + 0.03 * lt_), rot=(-2 if k == 0 else 2))
            text(im, pr['brand'], cx, 545, max(92, fit(pr['brand'], 92, 500, 'sans:Bold')), WHITE, 'sans:Bold')
            text(im, f"{pr['total']} LINES", cx, 635, max(92, fit(f"{pr['total']} LINES", 92, 500, 'sans:Bold')), DIM, 'sans:Bold')
            lit = pr['hit'] if t >= th else 0
            ys.append(ladder(im, cx, pr['total'], pr['hit'], lit, col, ph + k))
            if t >= th:                               # callout under the ladder: final values only
                slam(im, f"LINE {pr["hit"]}", cx, 1230, 120, AMBER, t, th)
        if t >= t_gap:                                # connector between the two hit rungs
            p = P(t, t_gap, 0.3)
            d.line([(280, ys[0]), (280 + 520 * p, ys[0] + (ys[1] - ys[0]) * p)], fill=AMBER + (255,), width=10)

    def turn(im, t):
        lt_ = t - s6
        text(im, TU['l1'], W / 2, 105, max(96, fit(TU['l1'], 116, 1000)), WHITE)
        cs = TU['crop']                                   # label close-up: one claim line at full width
        place(im, cs, W / 2, 300, fh(cs, 1000, 240) * (1 + 0.03 * lt_), rot=0)
        if t >= t_big:
            place(im, B['slug'], 250, 720, fh(B['slug'], 320, 560) * (1 + 0.04 * lt_), rot=2)
            slam(im, TU['big'], 700, 700, 300, AMBER, t, t_big)
            place(im, A['slug'], 250, 1170, fh(A['slug'], 300, 300), rot=-2)
            slam(im, TU['l2'], 700, 1170, max(96, fit(TU['l2'], 100, 640, 'sans:Bold')), WHITE, t, t_big + 0.15, 'sans:Bold')
        else:
            place(im, B['slug'], W / 2, 860, fh(B['slug'], 440, 760) * (1 + 0.06 * lt_), rot=2)

    def adds_a(im, t):
        lt_ = t - s7; d = ImageDraw.Draw(im)
        slam(im, XA['title'], W / 2, 110, fit(XA['title'], 124, 1000), WHITE, t, s7)
        place(im, A['slug'], W / 2, 420, fh(A['slug'], 460, 440) * (1 + 0.04 * lt_), rot=-2)
        if t >= t_xa_big: slam(im, XA['big'], W / 2, 750, max(96, fit(XA['big'], 130, 1000)), AMBER, t, t_xa_big)
        tiles = XA['tiles']; per_row = 5; tw, th, gp = 180, 150, 16
        x0 = (W - (per_row * tw + (per_row - 1) * gp)) / 2
        for i, n in enumerate(tiles):
            r_, c_ = divmod(i, per_row); x = x0 + c_ * (tw + gp); y = 860 + r_ * (th + gp)
            on = t >= t_tiles
            pulse = on and int(max(0, t - t_tiles - 0.4) / 0.5) % len(tiles) == i
            d.rounded_rectangle((x, y, x + tw, y + th), radius=20, fill=((AMBER_D if pulse else CA) if on else (52, 56, 60)) + (255,),
                                outline=(AMBER if on else (80, 84, 86)) + (255,), width=5)
            text(im, f"{n}", x + tw / 2, y + th / 2, 96, WHITE, 'sans:Bold')
        if t >= t_xa_big + 0.4:
            _pill(im, XA['other'], W / 2, 1270, 96, CB, a=P(t, t_xa_big + 0.4, 0.2))

    def adds_b(im, t):
        lt_ = t - s8; d = ImageDraw.Draw(im)
        slam(im, XB['title'], W / 2, 110, fit(XB['title'], 124, 1000), WHITE, t, s8)
        place(im, B['slug'], W / 2, 430, fh(B['slug'], 400, 540) * (1 + 0.04 * lt_), rot=2)
        for j, ((lab, name, _), tt) in enumerate(zip(XB['rows'], t_xb)):
            y = 840 + j * 235; hot = t >= tt
            d.rounded_rectangle((36, y - 115, W - 36, y + 115), radius=28, fill=(CB if hot else (38, 42, 46)) + (255,),
                                outline=(AMBER if hot else (80, 84, 86)) + (255,), width=5)
            text(im, lab, W / 2, y - 52, max(92, fit(lab, 92, 960, 'sans:Bold')), AMBER if hot else DIM, 'sans:Bold')
            if hot: slam(im, name, W / 2, y + 50, max(96, fit(name, 108, 960)), WHITE, t, tt)
            else: text(im, '?', W / 2, y + 50, 110, DIM)
        if t >= t_xb[-1] + 0.35:
            _pill(im, XB['other'], W / 2, 1300, 96, CA, a=P(t, t_xb[-1] + 0.35, 0.2))

    def question(im, t):
        t0 = t_q; hl = int(max(0, t - t0 - 0.4) / 0.7) % 2 if t >= t0 + 0.4 else -1
        y = 130
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 132, 1000), WHITE, t, t0 + 0.05 * k); y += 150
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 280 + 520 * k; on = hl == k
            place(im, pr['slug'], cx, 760, fh(pr['slug'], 460, 560) * (1.07 if on else 1.0) * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=(-2 if k == 0 else 2))
            text(im, pr['price'], cx, 1130, 124 if on else 112, AMBER if on else WHITE)
            _pill(im, f"{pr['per_txt']}/ML", cx, 1265, 92, col)

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        if t >= t0 + 1.5: stamp(im, spec.get('save_top', spec['ratio']), W / 2, 110, 104, t, t0 + 1.5, AMBER_D, rot=-3)
        else: slam(im, spec.get('save_top', spec['ratio']), W / 2, 110, fit(spec.get('save_top', spec['ratio']), 120, 1000), AMBER, t, t0)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 200, W - 30, 1000), radius=28, fill=NAVY + (255,), outline=AMBER + (255,), width=4)
        for k, (pr, col, y, rows_) in enumerate(((A, CA, 400, spec['save_rows']['a']), (B, CB, 800, spec['save_rows']['b']))):
            on = hl == k
            place(im, pr['slug'], 200, y, fh(pr['slug'], 320, 370) * (1.06 if on else 1.0), rot=-2)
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
        elif t >= s8: adds_b(im, t)
        elif t >= s7 + 0.25: adds_a(im, t)
        elif t >= s6: turn(im, t)
        elif t >= s4: strands(im, t)
        elif t >= s3: per(im, t)
        elif t >= s2: hero(im, t, B, s2, t_bsz, 1, CB)
        elif t >= s1: hero(im, t, A, s1, t_asz, -1, CA)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
