"""Layout D, variant D3 'depth gauge' (fine-print family, dark), Dec 24 2026.

Two products named after one ingredient (e.g. two 'collagen' masks). Where does that ingredient sit on each brand's own
ingredient list, and what sits near the top instead? Dark. Cold open: both studio photo cards staggered/overlapping
(>= 1/3 of frame 0), the bold claim on top, brand + price under each; on the first spoken name-word an amber tag pops
on each pack; punch-in on A + price sticker + A's label close-up; hard cut to B + price + B's label close-up.
Act A: A's whole list as a DEPTH GAUGE (one bar per line, all bars at once, a sonar sweep), the named ingredient's
tag flies from the pack down to its line, 'LINE n' lands only once it has landed, then 'OF N'.
Act B: the same check for B, mirrored. Turn (#12): both gauges side by side; the other ingredient's lines light
(teal), a bracket from it down to the named ingredient on BOTH gauges, giant 'n LINES' between them.
End: question card (both packs, price pills, both line numbers), then a save card (question on it, caveat, CTA);
the last 0.5 s returns to frame 0 (loop).

spec: a/b {slug, brand, price, tag, total, hit, hit_word, total_word, other, other_word, name_word, price_word,
close [fx0, fy0, fx1, fy1], quote, label_xy [fx, fy] (where the tag starts on the pack), sticker2 (optional)},
name ('COLLAGEN'), other_name ('NIACINAMIDE'), stake [l1, l2], stake2 [a line, b line], s_a, s_b, s_turn, s_gap,
q_s, gap {n, word, l1, l2}, question, save_title, save_q, caveat, cta_lines, credit, col_a, col_b, q_card."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw


def layout_D3(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; GP = spec['gap']
    s_a, s_b, s_t, s_g, t_q = (S(spec[k]) for k in ('s_a', 's_b', 's_turn', 's_gap', 'q_s'))
    NAME, OTHER = spec.get('name', 'COLLAGEN'), spec.get('other_name', 'NIACINAMIDE')
    t_nw = max(0.55, tl.word(spec.get('name_word0', r'^collag'), 0.2, 0.6, before=S(1) - 0.5))   # tags pop on the packs
    t_aw = max(t_nw + 0.5, tl.word(A.get('name_word', r'^bio'), t_nw + 0.2, t_nw + 0.6, before=s_a))
    t_ap = max(t_aw + 0.35, tl.word(A['price_word'], t_aw + 0.1, t_aw + 0.6, before=s_a))
    t_al = t_ap + 0.55
    t_bw = max(t_al + 0.4, tl.word(B.get('name_word', r'^medi'), t_ap + 0.2, t_al + 0.4, before=s_a))
    t_bp = max(t_bw + 0.35, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.6, before=s_a))
    t_bl = min(t_bp + 0.55, s_a - 0.3)
    t_ah = max(s_a + 0.9, tl.word(A['hit_word'], s_a + 0.4, s_a + 1.2, before=s_b))
    t_at = max(t_ah + 0.45, tl.word(A['total_word'], t_ah + 0.2, t_ah + 0.8, before=s_b))
    t_bh = max(s_b + 0.6, tl.word(B['hit_word'], s_b + 0.2, s_b + 0.9, before=s_t))
    t_bt = max(t_bh + 0.45, tl.word(B['total_word'], t_bh + 0.2, t_bh + 0.8, before=s_t))
    t_o1 = max(s_t + 0.3, tl.word(A['other_word'], s_t + 0.1, s_t + 0.6, before=s_g))
    t_o2 = max(t_o1 + 0.35, tl.word(B['other_word'], t_o1 + 0.1, t_o1 + 0.6, before=s_g))
    t_on = max(s_g + 0.05, tl.word(spec.get('other_name_word', r'^niacin'), s_g, s_g + 0.3, before=t_q))
    t_bo = max(t_on + 0.5, tl.word(spec.get('both_word', r'^both'), t_on + 0.2, t_on + 0.9, before=t_q))
    t_gn = max(t_bo + 0.4, tl.word(GP.get('word', r'^twenty|^20'), t_bo + 0.1, t_bo + 0.8, before=t_q))
    t_save = t_q + spec.get('q_card', 1.1)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_nw, 'pop', 0.8), (t_aw, 'whoosh', 0.7), (t_ap, 'slam', 0.8), (t_al, 'pop', 0.7),
                     (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8), (t_bl, 'pop', 0.7), (s_a - 0.05, 'whoosh', 0.9),
                     (t_ah - 0.35, 'whoosh', 0.6), (t_ah, 'slam', 1.0), (t_at, 'pop', 0.8), (s_b - 0.05, 'whoosh', 0.9),
                     (t_bh - 0.35, 'whoosh', 0.6), (t_bh, 'slam', 1.0), (t_bt, 'pop', 0.8), (s_t - 0.05, 'whoosh', 1.0),
                     (t_o1, 'pop', 0.9), (t_o2, 'pop', 0.9), (t_on, 'slam', 0.9), (t_bo, 'pop', 0.8), (t_gn, 'slam', 1.0),
                     (t_q - 0.05, 'whoosh', 1.0), (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for j in range(5): tl.fx(s_a + 0.1 + 0.12 * j, 'tick', 0.3); tl.fx(s_b + 0.1 + 0.12 * j, 'tick', 0.3)
    CA, CB = tuple(spec.get('col_a', (188, 96, 104))), tuple(spec.get('col_b', (150, 88, 70)))
    TEAL2 = tuple(spec.get('col_other', (40, 150, 140)))
    DIM, BAR, BAR2 = (150, 150, 144), (54, 56, 60), (78, 80, 86)

    @lru_cache(None)
    def _close(slug, fr, w):
        p = pack(slug); box = (int(p.width * fr[0]), int(p.height * fr[1]), int(p.width * fr[2]), int(p.height * fr[3]))
        c = p.crop(box).convert('RGBA'); c = c.resize((w, max(1, int(c.height * w / c.width))), Image.LANCZOS)
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), radius=34, fill=255)
        c.putalpha(m); return c

    def closeup(im, slug, fr, cx, cy, w):
        c = _close(slug, tuple(fr), int(w) // 4 * 4)
        _paste(im, c, int(cx - c.width / 2), int(cy - c.height / 2)); return c.height

    def stake(im, t):
        ImageDraw.Draw(im).rectangle((0, 0, W, 290), fill=INK + (235,))
        text(im, spec['stake'][0], W / 2, 92, max(100, fit(spec['stake'][0], 116, 1010)), WHITE)
        text(im, spec['stake'][1], W / 2, 210, max(100, fit(spec['stake'][1], 116, 1010)), AMBER)

    def tag(im, cx, cy, a=1.0, scale=1.0, col=AMBER, fg=INK, s=None):
        _pill(im, s or NAME, cx, cy, int(92 * scale), col, fg, a=a)

    # ------------------------------------------------------------ cold open
    POS0 = {'a': (330, 700, 640, -4), 'b': (780, 760, 700, 4)}

    def frame0(im, t):
        z = 1 + 0.025 * t; e = 1 + 0.07 * (1 - P(t, 0, 0.3))
        for k, pr in (('b', B), ('a', A)):
            cx, cy, hh, rot = POS0[k]
            place(im, pr['slug'], cx, cy, fh(pr['slug'], 700 if k == 'a' else 470, hh) * z * e, rot=rot)
        if t >= t_nw:                                   # the name on each front, as a tag
            p = P(t, t_nw, 0.22)
            tag(im, 300, 455, a=p, scale=1 + 0.25 * (1 - p))
            tag(im, 800, 1010, a=p, scale=1 + 0.25 * (1 - p))
        stake(im, t)
        for pr, cx in ((A, 290), (B, 800)):
            text(im, pr['brand'], cx, 1225, 92, WHITE, 'sans:Bold')
            text(im, pr['price'], cx, 1335, 120, AMBER)

    def cold(im, t):
        if t < t_aw: frame0(im, t); return
        if t < t_bw:                                     # A: punch-in, price sticker, then the label close-up
            lt_ = t - t_aw
            if t < t_al:
                place(im, A['slug'], W / 2, 790, fh(A['slug'], 880, 880) * (1.0 + 0.04 * lt_) * (1 + 0.08 * (1 - P(t, t_aw, 0.25))), rot=-2)
                if t >= t_ap: sticker(im, f"{A['price']} · {A['tag']}", W / 2, 1350, 112, t, t_ap, CA, rot=-4)
                else: text(im, A['brand'], W / 2, 1355, 110, WHITE, 'sans:Bold')
            else:
                h = closeup(im, A['slug'], A['close'], W / 2, 760, 1000 * (1 + 0.03 * (t - t_al)))
                rise(im, A['quote'], W / 2, 760 + h / 2 + 90, max(100, fit(A['quote'], 110, 1000)), AMBER, t, t_al)
                sticker(im, f"{A['price']} · {A['tag']}", W / 2, 1360, 104, t, t_al, CA, rot=3)
            stake(im, t); return
        lt_ = t - t_bw                                   # hard cut: B, price sticker, label close-up
        if t < t_bl:
            place(im, B['slug'], W / 2, 790, fh(B['slug'], 880, 880) * (1.0 + 0.04 * lt_) * (1 + 0.08 * (1 - P(t, t_bw, 0.25))), rot=2)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['tag']}", W / 2, 1350, 112, t, t_bp, CB, rot=4)
            else: text(im, B['brand'], W / 2, 1355, 110, WHITE, 'sans:Bold')
        else:
            h = closeup(im, B['slug'], B['close'], W / 2, 760, 1000 * (1 + 0.03 * (t - t_bl)))
            rise(im, B['quote'], W / 2, 760 + h / 2 + 90, max(100, fit(B['quote'], 110, 1000)), AMBER, t, t_bl)
            sticker(im, f"{B['price']} · {B['tag']}", W / 2, 1360, 104, t, t_bl, CB, rot=-3)
        stake(im, t)

    # ------------------------------------------------------------ the depth gauge
    def gauge(im, pr, x0, x1, y0, y1, t, t_in, lit=None, sweep=None):
        """one bar per ingredient line, line 1 at the top; lit {line: colour}; sweep = a sonar band index"""
        d = ImageDraw.Draw(im); n = pr['total']; rh = (y1 - y0) / n
        d.rounded_rectangle((x0 - 16, y0 - 16, x1 + 16, y1 + 16), radius=22, outline=(90, 92, 96, 255), width=3, fill=(26, 28, 31, 255))
        a = P(t, t_in, 0.25)
        for i in range(n):
            ln = i + 1; yy = y0 + rh * i; c = (lit or {}).get(ln)
            if c is None:
                c = BAR2 if (sweep is not None and abs(sweep - i) < 1.5) else BAR
            wv = (x1 - x0) * (0.55 + 0.45 * a)
            d.rounded_rectangle((x0, yy + rh * 0.14, x0 + wv, yy + rh * 0.86), radius=max(2, int(rh * 0.25)), fill=c + (255,))
        return lambda ln: y0 + rh * (ln - 0.5)

    def head(im, l1, l2, t, t0):
        slam(im, l1, W / 2, 95, max(100, fit(l1, 104, 1010, 'sans:Bold')), WHITE, t, t0, 'sans:Bold')
        slam(im, l2, W / 2, 215, max(110, fit(l2, 130, 1010)), AMBER, t, t0 + 0.1)

    def act_one(im, t, pr, t0, t_hit, t_tot, right, col):
        """pr's whole list as a gauge; the name tag flies from the pack to its line; LINE n, then OF N"""
        head(im, pr['list_title'], f"{pr['total']} LINES", t, t0)
        gx0, gx1 = (80, 470) if right else (610, 1000)
        rowy = gauge(im, pr, gx0, gx1, 360, 1420, t, t0, {pr['hit']: col} if t >= t_hit else {},
                     sweep=((t - t0) / 0.9) * pr['total'] if t < t0 + 0.9 else None)
        pcx = 790 if right else 290
        hh = 470 if not right else 460
        pcy = 590 if not right else 560
        place(im, pr['slug'], pcx, pcy, fh(pr['slug'], 440, hh) * (1 + 0.04 * (t - t0)) * (1 + 0.06 * (1 - P(t, t0, 0.25))), rot=(3 if right else -3))
        yh = rowy(pr['hit'])
        lx0, ly0 = pcx + (pr['label_xy'][0] - 0.5) * 300, pcy + (pr['label_xy'][1] - 0.5) * 300
        bx = pcx
        up = yh > 1150                                  # deep line: the readout stacks above it (captions live below 1480)
        yt, yl, yo = (yh - 360, yh - 235, yh - 105) if up else (yh - 115, yh + 10, yh + 140)
        if t < t_hit - 0.35:
            tag(im, lx0, ly0, a=P(t, t0 + 0.2, 0.2))
        elif t < t_hit:                                  # the tag dives down to its line (no number while moving)
            p = ease(clamp((t - (t_hit - 0.35)) / 0.35))
            x = lx0 + (bx - lx0) * p; y = ly0 + (yt - ly0) * p - 120 * math.sin(math.pi * p)
            tag(im, x, y)
        else:
            d = ImageDraw.Draw(im)
            gx = gx0 - 18 if not right else gx1 + 18
            p = P(t, t_hit, 0.2)
            ex = bx + (200 if not right else -200)
            d.line([(gx, yh), (ex, yh)], fill=col + (int(255 * p),), width=6)
            if up: d.line([(ex, yh), (ex, yo + 60)], fill=col + (int(255 * p),), width=6)
            d.ellipse((gx - 12, yh - 12, gx + 12, yh + 12), fill=col + (255,))
            tag(im, bx, yt, col=col, fg=WHITE, a=p)
            slam(im, f"LINE {pr['hit']}", bx, yl, 130, WHITE, t, t_hit)
            if t >= t_tot:
                slam(im, f"OF {pr['total']}", bx, yo, 110, AMBER, t, t_tot)
                if pr.get('sticker2'): sticker(im, pr['sticker2'], bx, yo + 118, 92, t, t_tot + 0.3, OX, rot=-5)

    # ------------------------------------------------------------ turn: both lists as horizontal gauges, the gap
    HX0, HX1 = 60, 1020
    HA, HB = (930, 1050), (1245, 1365)                    # bar bands (y) for A and B

    def hgauge(im, pr, y0, y1, t, t_in, lit):
        d = ImageDraw.Draw(im); n = pr['total']; cw = (HX1 - HX0) / n
        d.rounded_rectangle((HX0 - 14, y0 - 14, HX1 + 14, y1 + 14), radius=20, outline=(90, 92, 96, 255), width=3, fill=(26, 28, 31, 255))
        a = P(t, t_in, 0.3)
        for i in range(n):
            ln = i + 1; c = lit.get(ln, BAR); hh = (y1 - y0) * (0.5 + 0.5 * a)
            d.rounded_rectangle((HX0 + cw * i + cw * 0.14, y1 - hh, HX0 + cw * (i + 0.86), y1), radius=max(2, int(cw * 0.25)), fill=c + (255,))
        return lambda ln: HX0 + cw * (ln - 0.5)

    def act_turn(im, t):
        t0 = s_t; both = t >= s_g
        place(im, A['slug'], 170, 250, fh(A['slug'], 270, 260) * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=-3)
        place(im, B['slug'], 920, 250, fh(B['slug'], 300, 310) * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=3)
        la = {A['hit']: CA}; lb = {B['hit']: CB}
        if t >= t_o1: la[A['other']] = TEAL2
        if t >= t_o2: lb[B['other']] = TEAL2
        d = ImageDraw.Draw(im)
        for pr, (y0, y1), lit, tt, col in ((A, HA, la, t_o1, CA), (B, HB, lb, t_o2, CB)):
            text(im, f"{pr['brand']} · {pr['total']} LINES", W / 2, y0 - 55, 92, WHITE, 'sans:Bold')
            xx = hgauge(im, pr, y0, y1, t, t0, lit)
            text(im, str(pr['hit']), xx(pr['hit']), y1 + 58, 92, AMBER)
            if t >= tt: slam(im, str(pr['other']), xx(pr['other']), y1 + 58, 92, TEAL2, t, tt)
            if t >= t_gn:                                 # bracket under the bars: other -> hit
                p = P(t, t_gn, 0.35); xa, xb = xx(pr['other']), xx(pr['hit']); xm = xa + (xb - xa) * p
                yb = y1 + 26
                d.line([(xa + 40, yb), (xm - 40 if p >= 1 else xm, yb)], fill=AMBER + (255,), width=8)
        if not both:                                     # 'LINES 4 + 5' between the packs
            slam(im, 'LINES', W / 2, 180, 104, WHITE, t, t0, 'sans:Bold')
            if t >= t_o1: slam(im, f"{A['other']} + {B['other']}" if t >= t_o2 else f"{A['other']} +", W / 2, 320, 150, TEAL2, t, t_o1)
            text(im, f"{NAME}: {A['hit']} + {B['hit']}", W / 2, 520, max(96, fit(f"{NAME}: {A['hit']} + {B['hit']}", 110, 1000, 'sans:Bold')), AMBER, 'sans:Bold')
            text(im, "WHAT'S HIGHER UP?", W / 2, 650, max(96, fit("WHAT'S HIGHER UP?", 104, 1000, 'sans:Bold')), WHITE, 'sans:Bold')
            return
        _pill(im, OTHER, W / 2, 465, 100, TEAL2, a=P(t, t_on, 0.2))
        if t < t_gn:
            if t >= t_bo: rise(im, spec.get('both_line', 'ON BOTH LISTS'), W / 2, 640, 110, WHITE, t, t_bo, 'sans:Bold')
        else:
            slam(im, GP['l1'], W / 2, 600, 150, AMBER, t, t_gn)
            slam(im, GP['l2'], W / 2, 728, 104, WHITE, t, t_gn + 0.12, 'sans:Bold')

    # ------------------------------------------------------------ end cards
    def question(im, t):
        y = 120
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 116, 1010), WHITE, t, t_q + 0.05 * k); y += 130
        hl = int(max(0, t - t_q - 0.4) / 0.6) % 2 if t >= t_q + 0.4 else -1
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 280 + 520 * k; on = hl == k
            place(im, pr['slug'], cx, 740, fh(pr['slug'], 470, 600) * (1 + 0.06 * (1 - P(t, t_q, 0.25))) * (1.06 if on else 1.0), rot=(-3 if k == 0 else 3))
            _pill(im, pr['price'], cx, 1150, 100, col if not on else AMBER_D, a=P(t, t_q + 0.05, 0.15))
            text(im, pr['brand'], cx, 1300, 92, AMBER if on else WHITE, 'sans:Bold')

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        for j, ln in enumerate(spec['save_title']):
            fnt = 'bod:700-normal' if j == 0 else 'sans:Bold'
            slam(im, ln, W / 2, 70 + 100 * j, max(96, fit(ln, 110, 1010, fnt)), AMBER if j == 0 else WHITE, t, t0 + 0.1 * j, fnt)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 290, W - 30, 1110), radius=28, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        for k, (pr, y) in enumerate(((A, 495), (B, 900))):
            on = hl == k
            place(im, pr['slug'], 170, y, fh(pr['slug'], 250, 330) * (1 + 0.05 * (1 - P(t, t0, 0.2))) * (1.05 if on else 1.0), rot=-2)
            l1 = f"{pr['brand']} {pr['price']}"
            text(im, l1, 670, y - 115, max(96, fit(l1, 104, 720)), AMBER if on else WHITE)
            text(im, f"{OTHER} {pr['other']}", 670, y, 94, TEAL2, 'sans:Bold')
            text(im, f"{NAME} {pr['hit']}", 670, y + 110, 104, WHITE, 'sans:Bold')
        d.line([(70, 698), (W - 70, 698)], fill=(90, 90, 86, 255), width=3)
        for k, qq in enumerate(spec.get('save_q', 'Which would|you pick?').split('|')):
            text(im, qq, W / 2, 1195 + 105 * k, max(100, fit(qq, 110, 1010)), WHITE)
        cv = spec.get('caveat', "List order isn't amount.")
        text(im, cv, W / 2, 1410, max(92, fit(cv, 96, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        cta_block(im, 1585, t, t0 + 0.2, True, spec.get('cta_lines') or CTA_LINES, 92)

    def f(t):
        if t >= loop_t:
            im = bg(t, True); frame0(im, 0.0); footer(im, spec['credit'], True); return im
        im = bg(t, True)
        if t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_b: act_one(im, t, B, s_b, t_bh, t_bt, True, CB)
        elif t >= s_a: act_one(im, t, A, s_a, t_ah, t_at, False, CA)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
