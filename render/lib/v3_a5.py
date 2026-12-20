"""Layout A, variant A5 'line two' (VS-duel family, dark; the La Mer winner grammar), Dec 20 2026.

Luxury A vs budget B in the SAME size. Cold open: two tinted half-panels, each pack big with brand + price from frame 0
and the stake; punch-in on A's label + price sticker on its spoken price; hard cut to B + price; side by side with a
size bracket on each pack and the 'SAME SERUM?' stamp. Act 1 (line 2): each label's line 1 (shared) and line 2 (split)
as big tiles, lit on the spoken words, a '≠' between them. Act 2 (match count): both whole labels as barcodes, the
shared lines light amber and connector lines join the same name on both labels; the count shows once settled.
Turn (#12): giant 'n' + 'OF N LINES / DON'T MATCH'. Act 3: what each adds that the other's list lacks. Act 4:
horizontal per-oz bars on the spoken prices + the ratio stamp. End: question card (both packs, line 2 each, highlight
cycle), then a save card (per oz, the match line, caveat, Weekly Edit line); last 0.5 s returns to frame 0 (loop).

spec: a/b {slug, brand, price, size, per, per_txt, total, line2 [lines], l2_short, l2_word, price_word, name_word?,
shared [line numbers, same order on both], adds {word, name, lines}}, stake [l1, l2], s_q, s_line, s_count, s_turn,
s_extra, s_per, q_s, match_word, turn {big, l1, l2, word}, per {title, sub, a_word, b_word, ratio}, question 'l1|l2',
match_line, caveat, cta_lines, credit, a_close [x, y] (punch-in centre as a fraction of the pack)."""
import math
from PIL import Image, ImageDraw


def layout_A5(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers (text, place, fit ...) at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU, PE = spec['turn'], spec['per']
    s_q, s_ln, s_c, s_t, s_x, s_p, t_q = (S(spec[k]) for k in ('s_q', 's_line', 's_count', 's_turn', 's_extra', 's_per', 'q_s'))
    t_ap = max(0.55, tl.word(A['price_word'], 0.3, 0.85, before=S(1)))
    t_bw = max(t_ap + 0.45, tl.word(B.get('name_word', r'^cera'), t_ap + 0.2, t_ap + 0.9, before=s_q))
    t_bp = max(t_bw + 0.3, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.5, before=s_q))
    t_la = max(s_ln + 0.35, tl.word(A['l2_word'], s_ln + 0.2, s_ln + 0.7, before=s_c))
    t_lb = max(t_la + 0.45, tl.word(B['l2_word'], t_la + 0.2, t_la + 0.8, before=s_c))
    t_ne = min(t_lb + 0.55, s_c - 0.15)
    t_f0, t_f1 = s_c + 0.1, s_c + 0.8
    t_m = max(t_f1 + 0.1, tl.word(spec.get('match_word', r'^eight|^8'), s_c + 0.4, t_f1 + 0.2, before=s_t))
    t_big = s_t + 0.05
    t_dn = max(t_big + 0.35, tl.word(TU.get('word', r'^don'), s_t + 0.1, t_big + 0.5, before=s_x))
    t_xa = max(s_x + 0.3, tl.word(A['adds']['word'], s_x + 0.2, s_x + 0.6, before=s_p))
    t_xb = max(t_xa + 0.6, tl.word(B['adds']['word'], t_xa + 0.3, t_xa + 1.0, before=s_p))
    t_pa = max(s_p + 0.3, tl.word(PE.get('a_word', r'^seventy'), s_p + 0.2, s_p + 0.8, before=t_q))
    t_pb = max(t_pa + 0.6, tl.word(PE.get('b_word', r'^seventeen'), t_pa + 0.3, t_pa + 1.0, before=t_q + 0.3))
    t_save = t_q + spec.get('q_card', 0.0)                # the save card carries the question (reviewer #9: hold >= 2 s)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_ap, 'whoosh', 0.6), (t_ap + 0.05, 'slam', 0.8), (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8),
                     (s_q, 'whoosh', 0.7), (s_q + 0.35, 'slam', 0.8), (s_ln - 0.05, 'whoosh', 1.0), (t_la, 'slam', 0.9), (t_lb, 'slam', 0.9),
                     (t_ne, 'pop', 0.8), (s_c - 0.05, 'whoosh', 1.0), (t_m, 'slam', 1.0), (s_t - 0.05, 'whoosh', 1.0), (t_big, 'slam', 1.0),
                     (t_dn, 'slam', 0.8), (s_x - 0.05, 'whoosh', 1.0), (t_xa, 'pop', 0.9), (t_xb, 'pop', 0.9), (s_p - 0.05, 'whoosh', 1.0),
                     (t_pa, 'pop', 0.8), (t_pb, 'pop', 0.8), (t_pb + 0.5, 'slam', 0.8), (t_q - 0.05, 'whoosh', 1.0), (t_q + 0.2, 'slam', 0.9),
                     (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for j in range(8): tl.fx(t_f0 + (t_f1 - t_f0) * j / 8, 'tick', 0.4)
    CA, CB, DIM = OX, TEAL, (200, 200, 192)
    TINT = ((62, 26, 22), (14, 46, 43))

    def panels(im, a=1.0):
        d = ImageDraw.Draw(im)
        for k in (0, 1):
            d.rectangle((k * W / 2, 0, (k + 1) * W / 2, H), fill=TINT[k] + (int(200 * a),))
        d.line([(W / 2, 330), (W / 2, 1470)], fill=AMBER + (int(160 * a),), width=3)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap else 2 if t < t_bw else 3 if t < s_q else 4)
        if shot == 1:                                   # frame 0: two half-panels, both packs big, brand + price under each
            panels(im); z = 1 + 0.03 * t; e = 1 + 0.06 * (1 - P(t, 0, 0.3))
            text(im, spec['stake'][0], W / 2, 110, fit(spec['stake'][0], 130, 1000), WHITE)
            text(im, spec['stake'][1], W / 2, 235, fit(spec['stake'][1], 100, 1000, 'sans:Bold'), AMBER, 'sans:Bold')
            for k, pr in enumerate((A, B)):
                cx = 270 + 540 * k
                place(im, pr['slug'], cx, 735, fh(pr['slug'], 470, 740) * z * e, rot=(-2 if k == 0 else 2))
                bl = pr.get('brand_lines') or [pr['brand']]
                for j, ln in enumerate(bl):
                    text(im, ln, cx, 1215 - 50 * (len(bl) - 1) + 95 * j, fit(ln, 96, 500, 'sans:Bold'), WHITE, 'sans:Bold')
                text(im, pr['price'], cx, 1395, fit(pr['price'], 150, 500), AMBER if k == 0 else WHITE)
            ImageDraw.Draw(im).ellipse((W / 2 - 66, 694, W / 2 + 66, 826), fill=INK + (255,), outline=AMBER + (255,), width=5)
            text(im, 'vs', W / 2, 756, 104, AMBER, 'bod:600-italic')
        elif shot == 2:                                 # punch-in on A's label; price sticker on the spoken price
            lt_ = t - t_ap; two = t >= t_ap + 0.75; cz = spec.get('a_close2', [0.5, 0.4]) if two else spec.get('a_close', [0.5, 0.55])
            hh = fh(A['slug'], 2000, 2400) * (1.0 + 0.05 * lt_) * (1.35 if two else 1.0); ww = hh * pack(A['slug']).width / pack(A['slug']).height
            place(im, A['slug'], W / 2 + (0.5 - cz[0]) * ww, 860 + (0.5 - cz[1]) * hh, hh, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 330), fill=INK + (230,))
            text(im, spec['stake'][0], W / 2, 110, fit(spec['stake'][0], 130, 1000), WHITE)
            text(im, spec['stake'][1], W / 2, 235, fit(spec['stake'][1], 100, 1000, 'sans:Bold'), AMBER, 'sans:Bold')
            sticker(im, f"{A['price']} · {A['size']}", W / 2, 1380, 110, t, t_ap if not two else t_ap + 0.75, CA, rot=-4 if not two else 3)
        elif shot == 3:                                 # hard cut: B alone, big
            lt_ = t - t_bw; panels(im, 0.0)
            ImageDraw.Draw(im).rectangle((0, 0, W, H), fill=TINT[1] + (150,))
            if t >= t_bp + 0.7:                         # second beat: close-up on B's label
                cz = spec.get('b_close', [0.5, 0.62]); hh = fh(B['slug'], 2000, 2300) * (1.0 + 0.05 * (t - t_bp))
                ww = hh * pack(B['slug']).width / pack(B['slug']).height
                place(im, B['slug'], W / 2 + (0.5 - cz[0]) * ww, 860 + (0.5 - cz[1]) * hh, hh, shadow=False)
                ImageDraw.Draw(im).rectangle((0, 0, W, 270), fill=INK + (220,))
            else:
                place(im, B['slug'], W / 2, 800, fh(B['slug'], 700, 1000) * (1.03 + 0.06 * lt_), rot=1)
            text(im, B['brand'], W / 2, 150, fit(B['brand'], 130, 1000), WHITE)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1380, 110, t, t_bp if t < t_bp + 0.7 else t_bp + 0.7, CB, rot=4 if t < t_bp + 0.7 else -3)
            else: text(im, B['size'], W / 2, 1380, 110, WHITE)
        else:                                           # side by side, a size bracket on each, then the question stamp
            lt_ = t - s_q; panels(im)
            text(im, spec['stake'][0], W / 2, 110, fit(spec['stake'][0], 130, 1000), WHITE)
            d = ImageDraw.Draw(im)
            for k, pr in enumerate((A, B)):
                cx = 250 + 580 * k; h = fh(pr['slug'], 430, 760) * (1 + 0.04 * lt_)
                place(im, pr['slug'], cx, 800, h, rot=0)
                p = P(t, s_q + 0.05 + 0.1 * k, 0.3); bx = cx + (250 if k == 0 else -250); y0, y1 = 800 - h / 2, 800 - h / 2 + h * p
                d.line([(bx, y0), (bx, y1)], fill=AMBER + (255,), width=6)
                d.line([(bx - 22, y0), (bx + 22, y0)], fill=AMBER + (255,), width=6)
                if p >= 1: d.line([(bx - 22, y1), (bx + 22, y1)], fill=AMBER + (255,), width=6)
                text(im, pr['size'], cx, 1270, 96, AMBER, 'sans:Bold', a=P(t, s_q + 0.2, 0.2))
                text(im, pr['price'], cx, 1390, 100, AMBER if k == 0 else WHITE, a=P(t, s_q, 0.2))
            stamp(im, spec['stake'][1], W / 2, 250, 104, t, s_q + 0.3, OX, rot=-3)

    def act_line(im, t):
        lt_ = t - s_ln
        slam(im, 'LINE 2', W / 2, 110, 130, WHITE, t, s_ln)
        d = ImageDraw.Draw(im)
        for k, (pr, tt, col, y0, y1) in enumerate(((A, t_la, CA, 200, 820), (B, t_lb, CB, 900, 1440))):
            sl = 1 - ease(clamp((t - s_ln - 0.08 * k) / 0.3))
            hot = t >= tt; bump = 1 + 0.06 * (1 - P(t, tt, 0.3)) if hot else 1
            place(im, pr['slug'], 160 - 400 * sl, (y0 + y1) / 2, fh(pr['slug'], 260, y1 - y0 - 60) * (1 + 0.03 * lt_) * bump, rot=-2)
            x0, x1 = 320 + 600 * sl, W - 30 + 600 * sl
            d.rounded_rectangle((x0, y0 + 10, x1, y1 - 10), radius=28, fill=(col if hot else (40, 42, 44)) + (255,),
                                outline=(AMBER if hot else (90, 90, 86)) + (255,), width=5)
            hd = f"{pr.get('short', pr['brand'])} · No. 2"
            text(im, hd, (x0 + x1) / 2, y0 + 95, fit(hd, 96, x1 - x0 - 40, 'sans:Bold'), AMBER if hot else DIM, 'sans:Bold')
            if hot:
                n = len(pr['line2']); zz = 120 if n > 1 else 112; top = y0 + 95 + (y1 - y0 - 95) / 2 - (n - 1) * zz * 0.55
                for j, ln in enumerate(pr['line2']):
                    slam(im, ln, (x0 + x1) / 2, top + j * zz * 1.1, fit(ln, zz, x1 - x0 - 50), WHITE, t, tt + 0.05 * j)
            else:
                text(im, '?', (x0 + x1) / 2, (y0 + y1) / 2 + 40, 200, DIM)
        if t >= t_ne:
            ImageDraw.Draw(im).ellipse((W / 2 + 90 - 80, 860 - 80, W / 2 + 90 + 80, 860 + 80), fill=INK + (255,), outline=AMBER + (255,), width=6)
            slam(im, '≠', W / 2 + 90, 852, 150, AMBER, t, t_ne, 'sans:Bold')

    ROWS = ((A, 330, CA), (B, 1080, CB))
    def bar_x(pr, ln):
        cw = 760 / pr['total']; return 270 + (ln - 0.5) * cw

    def act_count(im, t):
        lt_ = t - s_c; on = t >= t_m
        ttl = f"{A['total']} LINES EACH"; slam(im, ttl, W / 2, 110, fit(ttl, 120, 1000), WHITE, t, s_c)
        d = ImageDraw.Draw(im)
        for pr, y0, col in ROWS:
            place(im, pr['slug'], 135, y0 + 115, fh(pr['slug'], 190, 300) * (1 + 0.04 * lt_), rot=-3, shadow=False)
            text(im, pr['brand'], 270, y0 - 60, 92, WHITE, 'sans:Bold', anchor='l')
            lit = {ln: (AMBER, 0.35 * P(t, t_m, 0.3)) for ln in pr['shared']} if on else {}
            _barcode(im, 270, y0 + 40, 760, 200, pr['total'], t, t_f0, t_f1, lit)
        if on:
            p = P(t, t_m + 0.1, 0.4)
            for la, lb in zip(A['shared'], B['shared']):        # the same name on both labels, joined
                xa, xb = bar_x(A, la), bar_x(B, lb); ya, yb = ROWS[0][1] + 245, ROWS[1][1] + 20
                d.line([(xa, ya), (xa + (xb - xa) * p, ya + (yb - ya) * p)], fill=AMBER + (220,), width=4)
            if t >= t_m + 0.45:
                ImageDraw.Draw(im).rounded_rectangle((W / 2 - 300, 720, W / 2 + 300, 880), radius=30, fill=INK + (240,), outline=AMBER + (255,), width=5)
                slam(im, '8 MATCH' if len(A['shared']) == 8 else f"{len(A['shared'])} MATCH", W / 2, 798, 120, AMBER, t, t_m + 0.45)
        if t >= t_f1: text(im, f"{A['total']} LINES · {B['total']} LINES", W / 2, 1420, fit(f"{A['total']} LINES · {B['total']} LINES", 92, 1000, 'sans:Bold'), DIM, 'sans:Bold', a=P(t, t_f1, 0.2))

    def act_turn(im, t):
        lt_ = t - s_t; sep = ease(clamp(lt_ / 1.2))
        slam(im, TU['big'], W / 2, 330, 380, OX, t, t_big)
        slam(im, TU['l1'], W / 2, 610, fit(TU['l1'], 120, 1000), WHITE, t, t_big)
        if t >= t_dn: slam(im, TU['l2'], W / 2, 760, fit(TU['l2'], 120, 1000, 'sans:Bold'), AMBER, t, t_dn, 'sans:Bold')
        for k, pr in enumerate((A, B)):
            cx = W / 2 + (-1 if k == 0 else 1) * (170 + 110 * sep)
            place(im, pr['slug'], cx, 1170, fh(pr['slug'], 380, 520) * (1 + 0.03 * lt_), rot=(-4 - 3 * sep if k == 0 else 4 + 3 * sep))
        _pill(im, f"{len(A['shared'])} MATCH", W / 2, 1400, 92, (60, 60, 58), a=P(t, t_dn + 0.2, 0.2))

    def act_extra(im, t):
        lt_ = t - s_x
        slam(im, 'WHAT EACH ADDS', W / 2, 110, fit('WHAT EACH ADDS', 120, 1000), WHITE, t, s_x)
        for k, (pr, tt, col, y) in enumerate(((A, t_xa, CA, 500), (B, t_xb, CB, 1130))):
            hot = t >= tt
            place(im, pr['slug'], 200, y, fh(pr['slug'], 300, 500) * (1 + 0.03 * lt_) * ((1 + 0.08 * (1 - P(t, tt, 0.3))) if hot else 0.96), rot=-3)
            hd = f"{pr.get('short', pr['brand'])} ADDS"; text(im, hd, 690, y - 150, fit(hd, 96, 680, 'sans:Bold'), DIM, 'sans:Bold')
            if hot:
                slam(im, pr['adds']['name'], 690, y, fit(pr['adds']['name'], 130, 680), AMBER, t, tt)
                _pill(im, pr['adds']['lines'], 690, y + 160, 100, col, a=P(t, tt + 0.15, 0.2))
            else:
                text(im, '?', 690, y, 150, DIM)

    def act_per(im, t):
        text(im, PE.get('title', 'PER OUNCE'), W / 2, 110, 130, WHITE)
        text(im, PE.get('sub', 'BOTH 1.7 OZ'), W / 2, 235, fit(PE.get('sub', ''), 104, 1000, 'sans:Bold'), DIM, 'sans:Bold')
        d = ImageDraw.Draw(im); mx = max(A['per'], B['per'])
        for k, (pr, tt, col, y) in enumerate(((A, t_pa, CA, 560), (B, t_pb, CB, 1000))):
            h = fh(pr['slug'], 200, 280); place(im, pr['slug'], 130, y, h, shadow=False)
            g0 = s_p + 0.05 + 0.2 * k; gr = 0.3 + 0.7 * ease(clamp((t - g0) / 0.45)) if t >= g0 - 0.3 else 0
            wb = max(20, 760 * pr['per'] / mx * gr)
            d.rounded_rectangle((260, y - 60, 260 + wb, y + 60), radius=30, fill=col + (255,))
            text(im, pr['brand'], 260, y - 125, fit(pr['brand'], 92, 760, 'sans:Bold'), WHITE, 'sans:Bold', anchor='l')
            if gr >= 1 and t >= tt:
                lab = f"{pr['per_txt']}/OZ"; z = 112
                if wb > 560: text(im, lab, 260 + wb - 30, y, z, WHITE, anchor='r', scale=1 + 0.15 * (1 - P(t, tt + 0.2, 0.25)))
                else: text(im, lab, 260 + wb + 30, y, z, WHITE, anchor='l', scale=1 + 0.15 * (1 - P(t, tt + 0.2, 0.25)))
        if t >= t_pb + 0.5: stamp(im, PE['ratio'], W / 2, 1300, 110, t, t_pb + 0.5, AMBER_D, rot=-4)

    def question(im, t):                                # end card 1: question + both packs + line 2 each, highlight cycle
        t0 = t_q; y = 110; panels(im, 0.8)
        ImageDraw.Draw(im).rectangle((0, 0, W, 330), fill=INK + (235,))
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 120, 1000), WHITE, t, t0 + 0.05 * k); y += 135
        hl = int(max(0, t - t0 - 0.5) / 0.7) % 2 if t >= t0 + 0.5 else -1
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 270 + 540 * k; on = hl == k
            place(im, pr['slug'], cx, 760, fh(pr['slug'], 420, 640) * (1 + 0.06 * (1 - P(t, t0, 0.25))) * (1.07 if on else 1.0), rot=(-2 if k == 0 else 2))
            _pill(im, pr['price'], cx, 1150, 96, col, a=P(t, t0 + 0.05, 0.15))
            _pill(im, pr['l2_short'], W / 2, 1290 + 135 * k, 96 if not on else 104, col, a=P(t, t0 + 0.1 + 0.1 * k, 0.15))

    def save(im, t):                                    # end card 2: the save card
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        if t < t0 + 1.4: text(im, 'SAVE THIS', W / 2, 105, 110, AMBER)
        else: slam(im, PE['ratio'], W / 2, 105, fit(PE['ratio'], 120, 1000), AMBER, t, t0 + 1.4)
        text(im, 'PER OZ · LINE 2', W / 2, 275, 92, DIM, 'sans:Bold')
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 200, W - 30, 1160), radius=28, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        for k, (pr, col, y) in enumerate(((A, CA, 470), (B, CB, 840))):
            on = hl == k
            place(im, pr['slug'], 170, y, fh(pr['slug'], 220, 360) * (1 + 0.06 * (1 - P(t, t0, 0.2))) * (1.06 if on else 1.0), rot=-2)
            text(im, f"{pr['per_txt']}/OZ", 650, y - 70, fit(f"{pr['per_txt']}/OZ", 120, 740), AMBER if on else WHITE)
            text(im, pr['l2_short'], 650, y + 70, fit(pr['l2_short'], 96, 740, 'sans:Bold'), WHITE, 'sans:Bold')
        d.line([(80, 655), (W - 80, 655)], fill=(90, 90, 86, 255), width=3)
        ml = spec.get('match_line', '8 OF 43 LINES MATCH')
        text(im, ml, W / 2, 1065, fit(ml, 110, 980), AMBER)
        qq = spec.get('save_q', 'Which would you pick?')
        text(im, qq, W / 2, 1255, fit(qq, 100, 1000), WHITE)
        cv = spec.get('caveat', "A list isn't an amount.")
        text(im, cv, W / 2, 1365, fit(cv, 92, 1000, 'sans:Bold'), DIM, 'sans:Bold')
        for k, ln in enumerate(spec.get('cta_lines', ['Full cheat sheet:', 'The Weekly Edit (free)'])):
            text(im, ln, W / 2, 1465 + 95 * k, fit(ln, 92, 1000, 'sans:Bold'), AMBER, 'sans:Bold')

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s_p: act_per(im, t)
        elif t >= s_x: act_extra(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_c: act_count(im, t)
        elif t >= s_ln: act_line(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
