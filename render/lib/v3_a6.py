"""Layout A, variant A6 'water line' (VS-duel family, dark sea; the La Mer winner grammar), Dec 24 2026.

Luxury A vs budget B: where each brand's own ingredient list puts WATER. Cold open: both studio photo cards staggered
and overlapping (#1), brand + price under each, the stake 'WATER IS LINE 25 / ON THE $390 JAR' from frame 0 and a
cyan water line drifting across; punch-in on A + price sticker on its spoken price; hard cut to B + its sticker; both
cards with a 'FLIP BOTH LISTS' stamp. Act 1: B's line 1-3 (water lit). Act 2: A's line 1-4 (seaweed, then the base
lines lit on the spoken words). Act 3 (depth): two depth gauges (one tick per label line); B's water sits at line 1
from the start; A's water marker sinks to its line and its number shows only once it lands (#14). Turn (#12): giant
'24' + 'LINES ABOVE / THE WATER' over A's card with the water line under it. Act 4: what B lists high (named lines,
lit on the words) + A's line 1 for fairness. Act 5: per-oz tubes that fill like water; values show once full; ratio
stamp. End: question card (highlight cycle), then the save card (question on it, caveat, CTA); the last 0.5 s returns
to frame 0 (loop).

spec: a/b {slug, brand, price, size, per, per_txt, total, water (line), top [[no, name, word], ...], price_word,
name_word, short}, stake [l1, l2], s_b, s_a, s_a2, s_depth, s_turn, s_adds, s_per, q_s, q_card, depth {word, num_word},
turn {big, l1, l2}, adds {title, rows [[label, name, word]], fair}, per {title, sub, word, ratio}, question 'l1|l2',
save_rows {a, b}, save_q, caveat, cta_lines, credit."""
import math
import numpy as np
from PIL import Image, ImageDraw

CYAN = (96, 204, 224); SEA = (10, 38, 56); CA = (34, 96, 108)


def layout_A6(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # renderer helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; TU, AD, PE, DP = spec['turn'], spec['adds'], spec['per'], spec['depth']
    s_b, s_a, s_a2, s_d, s_t, s_x, s_p, t_q = (S(spec[k]) for k in ('s_b', 's_a', 's_a2', 's_depth', 's_turn', 's_adds', 's_per', 'q_s'))
    CB = OX
    t_ap = max(0.5, tl.word(A['price_word'], 0.25, 0.75, before=S(1)))
    t_bw = max(t_ap + 0.5, tl.word(B.get('name_word', r'^olay'), t_ap + 0.2, t_ap + 0.9, before=s_b))
    t_bp = max(t_bw + 0.3, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.5, before=s_b))
    t_flip = max(t_bp + 0.7, min(s_b - 0.5, t_bp + 1.0))
    t_bwat = max(s_b + 0.3, tl.word(r'^water', s_b + 0.2, s_b + 1.2, before=s_a))
    t_atop = [max(s_a + 0.3, tl.word(B_w, s_a + 0.1, s_a + 0.8, before=s_d)) for B_w in [A['top'][0][2]]]
    t_arow = [t_atop[0]]
    for j, (_, _, w) in enumerate(A['top'][1:]):
        prev = t_arow[-1]
        t_arow.append(max(prev + 0.35, tl.word(w, max(s_a2, prev + 0.1), max(s_a2, prev) + 0.6, before=s_d)))
    t_dw = max(s_d + 0.15, tl.word(DP.get('word', r'^water'), s_d, s_d + 0.4, before=s_t))
    t_dn = max(t_dw + 0.5, tl.word(DP.get('num_word', r'^25|^twenty'), t_dw + 0.3, t_dw + 0.9, before=s_t))
    t_land = t_dn + 0.45
    t_big = s_t + 0.05
    t_xr = []
    for j, row in enumerate(AD['rows']):
        prev = t_xr[-1] if t_xr else s_x
        t_xr.append(max(prev + 0.5, tl.word(row[2], prev + 0.1, prev + 0.8, before=s_p)))
    t_r = max(s_p + 1.0, tl.word(PE.get('word', r'^nine|^9'), s_p + 0.4, s_p + 1.4, before=t_q))
    t_save = t_q + spec.get('q_card', 1.3)
    loop_t = end - 0.5
    for x, k, gn in ((0.0, 'slam', 0.9), (t_ap, 'slam', 0.8), (t_bw, 'whoosh', 0.8), (t_bp, 'slam', 0.8), (t_flip, 'slam', 0.8),
                     (s_b - 0.05, 'whoosh', 1.0), (t_bwat, 'pop', 0.9), (s_a - 0.05, 'whoosh', 1.0), (t_arow[0], 'pop', 0.9),
                     *((x_, 'pop', 0.7) for x_ in t_arow[1:]), (s_d - 0.05, 'whoosh', 1.0), (t_dw, 'pop', 0.8), (t_land, 'slam', 1.0),
                     (s_t - 0.05, 'whoosh', 1.0), (t_big, 'slam', 1.0), (s_x - 0.05, 'whoosh', 1.0), *((x_, 'pop', 0.9) for x_ in t_xr),
                     (s_p - 0.05, 'whoosh', 1.0), (t_r, 'slam', 0.9), (t_q - 0.05, 'whoosh', 1.0), (t_q + 0.2, 'slam', 0.8),
                     (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)):
        tl.fx(x, k, gn)
    for j in range(6): tl.fx(t_dw + 0.1 + (t_dn - t_dw) * j / 6, 'tick', 0.35)
    DIM = (196, 200, 200)

    def sea(im, a=1.0):                   # deep-sea tint over the dark grain
        ov = Image.new('RGBA', im.size, SEA + (int(150 * a),)); im.alpha_composite(ov)

    def wave(im, y, t, a=1.0, x0=0, x1=W, amp=9, fill=46, width=6, col=CYAN):
        xs = np.linspace(x0, x1, 60); ys = y + amp * np.sin(xs / 70.0 + t * 3.1)
        pts = list(zip(xs.tolist(), ys.tolist()))
        if fill:
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).polygon(pts + [(x1, H - 260), (x0, H - 260)], fill=col + (int(fill * a),))
            im.alpha_composite(ov)
        ImageDraw.Draw(im).line(pts, fill=col + (int(255 * a),), width=width, joint='curve')

    def stake(im, t, top=True):
        text(im, spec['stake'][0], W / 2, 105, max(96, fit(spec['stake'][0], 124, 1010)), WHITE)
        text(im, spec['stake'][1], W / 2, 228, max(92, fit(spec['stake'][1], 100, 1010, 'sans:Bold')), CYAN, 'sans:Bold')

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap else 2 if t < t_bw else 3 if t < t_flip else 4)
        sea(im)
        if shot == 1:                                     # frame 0: staggered overlapping cards, stake, labels
            z = 1 + 0.035 * t; e = 1 + 0.05 * (1 - P(t, 0, 0.3))
            wave(im, 1330 - 40 * t, t, fill=30)
            place(im, A['slug'], 370, 690, 600 * z * e, rot=-3)
            place(im, B['slug'], 720, 1090, 580 * z * e, rot=3)
            stake(im, t)
            text(im, A['short'], 880, 590, max(92, fit(A['short'], 96, 360, 'sans:Bold')), WHITE, 'sans:Bold')
            text(im, A['price'], 880, 715, 124, AMBER)
            text(im, B['short'], 220, 1170, max(92, fit(B['short'], 104, 380, 'sans:Bold')), WHITE, 'sans:Bold')
            text(im, B['price'], 220, 1295, max(92, fit(B['price'], 112, 370)), WHITE)
        elif shot == 2:                                   # punch-in on A + price sticker
            lt_ = t - t_ap
            place(im, A['slug'], W / 2, 820, 1020 * (1 + 0.05 * lt_), rot=-1, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 320), fill=INK + (225,))
            stake(im, t)
            sticker(im, f"{A['price']} · {A['size']}", W / 2, 1390, 110, t, t_ap, CA, rot=-4)
        elif shot == 3:                                   # hard cut to B + its sticker
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 800, 940 * (1.02 + 0.05 * lt_), rot=1)
            text(im, B['brand'], W / 2, 140, fit(B['brand'], 130, 1000), WHITE)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1390, 110, t, t_bp, CB, rot=4)
            else: text(im, B['size'], W / 2, 1390, 110, WHITE)
        else:                                             # both cards, water line, stamp
            lt_ = t - t_flip
            wave(im, 1180, t, fill=40)
            for k, pr in enumerate((A, B)):
                cx = 275 + 530 * k
                place(im, pr['slug'], cx, 760, 470 * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
                text(im, pr['price'], cx, 1100, 104, AMBER if k == 0 else WHITE, a=1.0)
            text(im, spec['stake'][0], W / 2, 105, max(96, fit(spec['stake'][0], 124, 1010)), WHITE)
            stamp(im, spec.get('flip', 'FLIP BOTH LISTS'), W / 2, 1330, 100, t, t_flip, OX, rot=-3)

    def rows(im, t, pr, col, items, times, x0, y0, step, lit_idx):
        d = ImageDraw.Draw(im)
        for j, ((no, name, _), tt) in enumerate(zip(items, times)):
            if t < tt - 0.02: continue
            y = y0 + j * step; p = P(t, tt, 0.25); hot = j in lit_idx
            d.rounded_rectangle((x0 - 40 * (1 - p), y - step * 0.42, W - 36, y + step * 0.42), radius=26,
                                fill=((CYAN if name.upper() == 'WATER' else col) if hot else (38, 46, 52)) + (int(255 * p),))
            text(im, f"{no}", x0 + 70, y, 96, INK if (hot and name.upper() == 'WATER') else WHITE, 'sans:Bold', a=p)
            nm = name.upper(); sz = max(92, fit(nm, 100, W - 36 - x0 - 170, 'sans:Bold'))
            text(im, nm, x0 + 150, y, sz, INK if (hot and name.upper() == 'WATER') else WHITE, 'sans:Bold', a=p, anchor='l')

    def act_b(im, t):                                     # B's top lines, water lit
        lt_ = t - s_b; sea(im)
        slam(im, f"{B['short']}'S LIST", W / 2, 110, fit(f"{B['short']}'S LIST", 124, 1000), WHITE, t, s_b)
        text(im, 'LINES 1-3', W / 2, 232, 92, DIM, 'sans:Bold')
        place(im, B['slug'], W / 2, 600, 540 * (1 + 0.04 * lt_), rot=2)
        tt = [s_b + 0.25, s_b + 0.6, s_b + 0.95]
        rows(im, t, B, CB, B['top'][:3], tt, 60, 1010, 165, {0} if t >= t_bwat else set())
        if t >= t_bwat: wave(im, 1010 + 84, t, fill=0, width=6, x0=60, x1=W - 36)

    def act_a(im, t):                                     # A's top lines
        lt_ = t - s_a; sea(im)
        slam(im, f"{A['short']}'S LIST", W / 2, 110, fit(f"{A['short']}'S LIST", 124, 1000), WHITE, t, s_a)
        text(im, f"LINES 1-{len(A['top'])}", W / 2, 232, 92, DIM, 'sans:Bold')
        place(im, A['slug'], 250, 560, 440 * (1 + 0.04 * lt_), rot=-2)
        if t < t_arow[0]:
            ImageDraw.Draw(im).rounded_rectangle((500, 400, W - 36, 720), radius=28, fill=(38, 46, 52, 255), outline=(80, 84, 86, 255), width=5)
            text(im, 'No. 1', 770, 470, 96, DIM, 'sans:Bold'); text(im, '?', 770, 610, 150, DIM)
        else:                                             # line 1 tile beside the jar
            p = P(t, t_arow[0], 0.25)
            ImageDraw.Draw(im).rounded_rectangle((500, 400, W - 36, 720), radius=28, fill=CA + (int(255 * p),), outline=AMBER + (int(255 * p),), width=5)
            text(im, 'No. 1', 770, 470, 96, AMBER, 'sans:Bold', a=p)
            nm = A['top'][0][1].upper().split(' ', 1)
            for j, ln in enumerate(nm):
                text(im, ln, 770, 575 + 95 * j, max(92, fit(ln, 104, 520)), WHITE, a=p)
        rows(im, t, A, CA, A['top'][1:], t_arow[1:], 60, 920, 170, set(range(len(A['top']))))

    def gauge(im, t, cx, y0, y1, n, water, col, t_drop0=None, t_drop1=None, label_t=None):
        d = ImageDraw.Draw(im); step = (y1 - y0) / n
        if t_drop0 is None: lvl = water
        else: lvl = 1 + (water - 1) * ease(clamp((t - t_drop0) / max(0.01, t_drop1 - t_drop0))) if t >= t_drop0 else 0
        for i in range(n):
            y = y0 + i * step; ln = i + 1; above = lvl and ln < int(round(lvl))
            c = (120, 124, 126) if not above else AMBER
            d.rectangle((cx - 120, y + 1, cx + 120, y + step - 2), fill=c + (255,))
        if lvl:
            yy = y0 + (lvl - 1) * step + step / 2
            wave(im, yy, t, x0=cx - 175, x1=cx + 175, amp=5, fill=0, width=8)
            d.rectangle((cx - 124, yy - step / 2 - 2, cx + 124, yy + step / 2 + 2), fill=CYAN + (255,))
            if label_t is not None and t >= label_t:
                _pill(im, f"No. {water}", cx, max(y0 + 60, yy - 90) if water > 5 else yy + 95, 92, (12, 90, 110), a=P(t, label_t, 0.2))
        text(im, f"{n} LINES", cx, y1 + 70, 92, DIM, 'sans:Bold')

    def act_depth(im, t):
        lt_ = t - s_d; sea(im)
        slam(im, 'WHERE IS WATER?' if t < t_land else 'WATER: LINE 25', W / 2, 105, fit('WHERE IS WATER?', 118, 1000), WHITE, t, s_d if t < t_land else t_land)
        for k, (pr, cx) in enumerate(((A, 290), (B, 790))):
            place(im, pr['slug'], cx, 375, 270 * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
            text(im, pr['short'], cx, 565, 96, WHITE, 'sans:Bold')
        gauge(im, t, 290, 640, 1360, A['total'], A['water'], CA, t_dw + 0.1, t_land, t_land)
        gauge(im, t, 790, 640, 640 + 720 * B['total'] / A['total'], B['total'], B['water'], CB, None, None, s_d + 0.1)

    def act_turn(im, t):
        lt_ = t - s_t; sea(im)
        slam(im, TU['big'], W / 2, 310, 360, AMBER, t, t_big)
        slam(im, TU['l1'], W / 2, 560, fit(TU['l1'], 120, 1000), WHITE, t, t_big + 0.15)
        slam(im, TU['l2'], W / 2, 690, fit(TU['l2'], 120, 1000, 'sans:Bold'), CYAN, t, t_big + 0.3, 'sans:Bold')
        rise_ = ease(clamp(lt_ / 1.4))
        place(im, A['slug'], W / 2, 1110 - 30 * rise_, 520 * (1 + 0.05 * lt_), rot=-2)
        wave(im, 1290, t, fill=70, amp=12)
        if t >= t_big + 0.6: _pill(im, f"WATER No. {A['water']} OF {A['total']}", W / 2, 1395, 92, (12, 90, 110), a=P(t, t_big + 0.6, 0.2))

    def act_adds(im, t):
        lt_ = t - s_x; sea(im)
        slam(im, AD['title'], W / 2, 110, fit(AD['title'], 120, 1000), WHITE, t, s_x)
        place(im, B['slug'], W / 2, 450, 380 * (1 + 0.04 * lt_), rot=2)
        d = ImageDraw.Draw(im)
        for j, ((lab, name, _), tt) in enumerate(zip(AD['rows'], t_xr)):
            y = 770 + j * 255; hot = t >= tt
            d.rounded_rectangle((36, y - 120, W - 36, y + 120), radius=28, fill=(CB if hot else (38, 46, 52)) + (255,),
                                outline=(AMBER if hot else (80, 84, 86)) + (255,), width=5)
            text(im, lab, W / 2, y - 55, max(92, fit(lab, 92, 900, 'sans:Bold')), AMBER if hot else DIM, 'sans:Bold')
            if hot: slam(im, name, W / 2, y + 52, max(92, fit(name, 106, 960)), WHITE, t, tt)
            else: text(im, '?', W / 2, y + 52, 110, DIM)
        if t >= t_xr[-1] + 0.4:                           # fairness: A's own line 1, same treatment
            p = P(t, t_xr[-1] + 0.4, 0.25)
            d.rounded_rectangle((36, 1205, W - 36, 1445), radius=28, fill=CA + (int(255 * p),))
            text(im, AD['fair'][0], W / 2, 1268, max(92, fit(AD['fair'][0], 96, 960, 'sans:Bold')), AMBER, 'sans:Bold', a=p)
            text(im, AD['fair'][1], W / 2, 1378, max(92, fit(AD['fair'][1], 104, 960)), WHITE, a=p)

    def act_per(im, t):
        lt_ = t - s_p; sea(im)
        text(im, PE['title'], W / 2, 105, 124, WHITE)
        text(im, PE['sub'], W / 2, 228, max(92, fit(PE['sub'], 100, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        d = ImageDraw.Draw(im); mx = max(A['per'], B['per']); top, bot = 560, 1330
        for k, (pr, cx, col) in enumerate(((A, 300, CA), (B, 780, CB))):
            place(im, pr['slug'], cx, 420, 250 * (1 + 0.03 * lt_), rot=(-2 if k == 0 else 2))
            g0 = s_p + 0.15 + 0.25 * k; gr = ease(clamp((t - g0) / 0.7)) if t >= g0 else 0
            d.rounded_rectangle((cx - 150, top, cx + 150, bot), radius=36, outline=(150, 160, 164, 255), width=5)
            hh = (bot - top - 16) * pr['per'] / mx * gr
            if hh > 4:
                d.rounded_rectangle((cx - 142, bot - 8 - hh, cx + 142, bot - 8), radius=30, fill=col + (255,))
                wave(im, bot - 8 - hh, t, x0=cx - 140, x1=cx + 140, amp=5, fill=0, width=6)
            if gr >= 1:
                lab = f"{pr['per_txt']}/OZ"
                text(im, lab, cx, (bot - 8 - hh) - 70 if hh < 400 else (bot - 8 - hh) + 80, max(92, fit(lab, 100, 460)), WHITE,
                     a=P(t, g0 + 0.7, 0.2))
        if t >= t_r: stamp(im, PE['ratio'], W / 2, 1400, 110, t, t_r, AMBER_D, rot=-4)

    def question(im, t):
        t0 = t_q; sea(im); hl = int(max(0, t - t0 - 0.4) / 0.7) % 2 if t >= t0 + 0.4 else -1
        y = 110
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 120, 1000), WHITE, t, t0 + 0.05 * k); y += 135
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 275 + 530 * k; on = hl == k
            place(im, pr['slug'], cx, 700, 470 * (1.07 if on else 1.0) * (1 + 0.05 * (1 - P(t, t0, 0.25))), rot=(-2 if k == 0 else 2))
            text(im, 'WATER', cx, 1020, 92, DIM, 'sans:Bold')
            text(im, f"No. {pr['water']}", cx, 1140, 124 if on else 116, CYAN)
            _pill(im, f"{pr['per_txt']}/OZ", cx, 1300, 92, col)

    def save(im, t):
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.7) % 2
        sea(im, 0.6)
        if t < t0 + 1.2: text(im, 'SAVE THIS', W / 2, 105, 110, AMBER)
        else: slam(im, PE['save'], W / 2, 105, fit(PE['save'], 116, 1000), AMBER, t, t0 + 1.2)
        d = ImageDraw.Draw(im); d.rounded_rectangle((30, 200, W - 30, 1000), radius=28, fill=(22, 30, 36, 255), outline=CYAN + (255,), width=4)
        for k, (pr, col, y, rows_) in enumerate(((A, CA, 400, spec['save_rows']['a']), (B, CB, 800, spec['save_rows']['b']))):
            on = hl == k
            place(im, pr['slug'], 175, y, 300 * (1.06 if on else 1.0), rot=-2)
            for j, ln in enumerate(rows_):
                text(im, ln, 680, y - 75 + 120 * j, max(92, fit(ln, 104 if j == 0 else 96, 640, 'bod:700-normal' if j == 0 else 'sans:Bold')),
                     (AMBER if on else WHITE) if j == 0 else (CYAN if 'WATER' in ln else WHITE), 'bod:700-normal' if j == 0 else 'sans:Bold')
        d.line([(80, 600), (W - 80, 600)], fill=(90, 96, 100, 255), width=3)
        qq = spec.get('save_q', 'Which would|you pay for?').split('|')
        for j, ln in enumerate(qq): text(im, ln, W / 2, 1090 + 110 * j, max(92, fit(ln, 104, 1000)), WHITE)
        cv = spec.get('caveat', "List order isn't amount.")
        text(im, cv, W / 2, 1090 + 110 * len(qq) + 20, max(92, fit(cv, 92, 1000, 'sans:Bold')), DIM, 'sans:Bold')
        cta_block(im, 1610, t, t0 + 0.2, lines=tuple(spec.get('cta_lines', CTA_LINES)))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= s_p: act_per(im, t)
        elif t >= s_x: act_adds(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_d: act_depth(im, t)
        elif t >= s_a: act_a(im, t)
        elif t >= s_b: act_b(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f
