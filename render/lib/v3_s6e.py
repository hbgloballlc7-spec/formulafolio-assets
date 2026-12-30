"""Layout S6E (Dec 30 2026 vitamin C rebuild of S6C): every composition is a hard cut held 0.7-1.7 s (strategist review
2026-12-28 §1, reviewer #27 by eye), all three brands in frame 0. Based on: Layout S6C 'Ingredient myths in 20 seconds', V4b real-photo look, built for the 28-item gate (strategist review
2026-12-28 §1-§2): frame 0 is a TRUE, CHECKABLE CLAIM in >= 96 px glyph type over a real face photo with the two
compared packshots filling ~1/3 of the frame; then the shelf lineup (stated % + verified price), the dose/evidence card
(gauge with the studied band + a PEAK/limit marker, the TURN), the human-evidence card (rows + a stamp), and a <= 3 s
cream YOUR TAKEAWAY card with "Comment a product" inside 1 s. Every scene steps on ~0.9 s beats (photo punch-in/out +
an element landing), so the machine motion audit (#27) sees a change in every 1.2 s window.

spec: photos {hook, lineup, dose, proof, takeaway}; products a/b/c {slug, brand, product, pct, price?}; `hook` [2-3
lines], `hook_tag`; `dose` {title, big [2 lines], grade, vmax, band [lo, hi], band_label, marks [[v, label, product key]],
peak {v, label}, turn [2 lines]}; `proof` {title, rows [[left, right]], stamp [2 lines], hero (product key)};
`takeaway` [lines], `take_sub`; `hook_pair` [2 product keys shown at frame 0]; `beat` (s, default 0.9).
Sentences: claim, lineup, dose turn, human evidence, takeaway (5)."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE

OX = (166, 50, 44)
GOLD = (250, 226, 190)


def _cropper(pack):
    @lru_cache(None)
    def crop(slug):
        p = pack(slug).convert('RGBA'); a = np.asarray(p)
        ink = (a[..., 3] > 20) & (a[..., :3].min(axis=2) < 236)        # white studio backgrounds are not product
        ys, xs = np.where(ink)
        if len(xs) == 0: return p
        pad = int(0.03 * max(p.size))
        box = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(p.width, xs.max() + pad), min(p.height, ys.max() + pad))
        q = p.crop(box)
        if (a[..., 3] > 20).all():                                     # opaque white photo: knock the white out to alpha
            b = np.asarray(q).copy(); wh = b[..., :3].min(axis=2) >= 246
            b[..., 3] = np.where(wh, 0, 255).astype(np.uint8); q = Image.fromarray(b)
        return q
    return crop


@lru_cache(None)
def _shadow_img(key):
    txt, ln, hs = key
    from PIL import ImageFilter
    t = txt(ln, 'bod:700-normal', hs, (10, 8, 6))
    pad = 30; c = Image.new('RGBA', (t.width + 2 * pad, t.height + 2 * pad), (0, 0, 0, 0)); c.alpha_composite(t, (pad, pad))
    c = c.filter(ImageFilter.GaussianBlur(14)); c.putalpha(c.split()[3].point(lambda v: min(255, int(v * 1.6))))
    return c


def _shadow(txt, ln, hs): return _shadow_img((txt, ln, hs))


def punch(t, beats, amp=0.06, d=0.24):
    """photo zoom steps on the beats: 1.0 <-> 1+amp, eased over d s (a visible push every beat)"""
    k = sum(1 for b in beats if b <= t)
    if k == 0: return 1.0
    lv = lambda n: 1.0 + amp * (n % 2)
    u = inout((t - beats[k - 1]) / d)
    return lv(k - 1) + (lv(k) - lv(k - 1)) * u


def pulse(t, beats, j, amp=0.12, d=0.2):
    """tile scale on the beats: tiles alternate 1.0 / 1+amp (tile j is opposite to tile j+1), eased over d s"""
    k = sum(1 for b in beats if b <= t)
    if k == 0: return 1.0
    lv = lambda n: 1.0 + amp * ((n + j) % 2)
    return lv(k - 1) + (lv(k) - lv(k - 1)) * inout((t - beats[k - 1]) / d)



def layout_S6E(spec, tl, G):
    G2 = dict(G); G2['pack'] = _cropper(G['pack'])
    K = v4b.Kit(G2); text = K.text; S = tl.s; end = tl.end; Wd = tl.word
    ph = spec['photos']; PR = {k: spec[k] for k in ('a', 'b', 'c')}
    s1, s2, s3, s4, s5 = (S(i) for i in range(1, 6))
    t_tim = Wd(r"timeless", s1 + 0.6, s1 + 1.2, before=s2)
    t_skin = Wd(r"skin", t_tim + 0.5, t_tim + 1.0, before=s2)
    t_peak = Wd(r"peak", s2 + 0.8, s2 + 1.7, before=s3)
    t_did = Wd(r"^did", s3 + 0.5, s3 + 0.9, before=s4)
    t_five = Wd(r"^5|^five", s4 + 0.6, s4 + 0.9, before=s5)
    t_found = Wd(r"found|^we", s4 + 2.0, s4 + 2.5, before=s5)
    take = min(max(s5, end - spec.get('take_max', 2.95)), end - 2.5)
    D, PF = spec['dose'], spec['proof']
    # (start, name, photo, focus, zoom)
    C = [(0.0, 'H1', 'hook', (0.5, 0.40), 1.08), (0.7, 'H2', 'hook', (0.40, 0.32), 1.55), (1.45, 'H3', 'hook', (0.58, 0.55), 1.3),
         (s1, 'S1', 'lineup', (0.35, 0.5), 1.3), (t_tim - 0.05, 'S2', 'lineup', (0.62, 0.42), 1.55), (t_skin - 0.05, 'S3', 'lineup', (0.5, 0.62), 1.2),
         (max(t_skin + 0.75, s2 - 0.75), 'S4', 'lineup', (0.5, 0.5), 1.04),
         (s2, 'D1', 'dose', (0.5, 0.5), 1.05), (min(t_peak - 0.08, s2 + 1.1), 'D2', 'dose', (0.62, 0.38), 1.5),
         (s3, 'T1', 'proof', (0.40, 0.5), 1.25), (max(t_did + 0.3, s3 + 1.1), 'T2', 'dose', (0.35, 0.62), 1.35),
         (s4, 'P1', 'proof', (0.45, 0.45), 1.05), (min(t_five + 0.1, s4 + 1.0), 'P1b', 'proof', (0.62, 0.35), 1.5),
         (t_found - 0.1, 'P2', 'hook', (0.5, 0.72), 1.6), (0.0, 'P2b', 'proof', (0.3, 0.62), 1.3),
         (take, 'K1', 'takeaway', (0.5, 0.40), 1.02), (take + spec.get('k1_len', 1.2), 'K2', 'lineup', (0.45, 0.55), 1.4)]
    C[14] = ((C[13][0] + take) / 2, ) + C[14][1:]
    C = sorted(C, key=lambda c: c[0])
    starts = [c[0] for c in C] + [end + 1]
    shots = [Shot(ph[c[2]], c[3], (c[3][0] + 0.015, c[3][1] - 0.01), c[4], c[4] * 1.04, bright=1.12 if c[2] == 'hook' else 1.0) for c in C]
    for c in C[1:]: tl.fx(c[0] - 0.08, 'whoosh' if c[1][0] != C[C.index(c) - 1][1][0] else 'tick', 0.6)
    tl.fx(t_peak, 'slam', 0.6); tl.fx(t_found, 'slam', 0.55); tl.fx(take + 0.1, 'ding', 0.6)

    def ci(t):
        for j in range(len(C)):
            if t < starts[j + 1]: return j
        return len(C) - 1

    def tile(k, x, cy, h, w, sc=1.0, bs=44, damp=False): return K.tile(IM[0], PR[k], x, cy, h, 99, -9, bsize=bs, wmax=w, pmax=w, scale=sc * (1 + (SC[0] - 1) * (0.25 if damp else 1)))
    IM = [None]; SC = [1.0]

    def row3(cy, h, w, pills=False, prices=False, hot=None, ky=None):
        for j, (k, x, dy) in enumerate((('a', 172, 0), ('b', 518, -24), ('c', 862, 22))):
            bx = tile(k, x, cy + dy, h, w if k != 'b' else w - 20, 1.0, 48, True)
            y = (ky or bx[3] - dy) + 80
            if pills: K.pill(IM[0], PR[k]['pct'], x, y, 96, OX if PR[k].get('high') else TEAL, WHITE, 1, 'bod:700-normal', 0.32)
            if prices: text(IM[0], PR[k]['price'], x, y + (118 if pills else 0), 92, WHITE, 'sans:Bold', 1)

    def hero(k, side, cy=930, h=700, w=540, small=True, sh=300, sw=300):
        hx = 320 if side == 'l' else 760
        bx = tile(k, hx, cy, h, w, 1.0, 60)
        if small:
            ox = 845 if side == 'l' else 235
            ot = [q for q in ('a', 'b', 'c') if q != k]
            tile(ot[0], ox, cy - 240, sh, sw, 1.0, 50); tile(ot[1], ox, cy + 240, sh, sw, 1.0, 50)
        return bx

    def card(y1, tone='dark', y0=130): K.glass(IM[0], (50, y0, 1030, y1), tone, 1.0, 44)

    def bar(y, marks, peak=False):                        # strength bar 0-30 % with the three products marked
        d = ImageDraw.Draw(IM[0], 'RGBA'); x0, x1 = 110, 970; X = lambda v: x0 + (x1 - x0) * v / 30
        d.rounded_rectangle((x0, y - 16, x1, y + 16), radius=16, fill=(218, 208, 192, 255))
        if peak:
            d.rounded_rectangle((X(19.6), y - 34, X(20.4), y + 34), radius=6, fill=OX + (255,))
            text(IM[0], "PEAK 20%", X(20), y - 92, 92, OX, 'sans:Bold', 1)
        for v, lab, up in marks:
            d.line([(X(v), y - 24), (X(v), y + 24)], fill=INK + (255,), width=8)
            text(IM[0], lab, X(v) + (40 if v == 23 else -40 if v == 15 else 0), y - 92 if up else y + 88, 92, INK, 'sans:Bold', 1)

    def f(t):
        j = ci(t); a = starts[j]; b = starts[j + 1]; nm = C[j][1]
        u = clamp((t - a) / max(0.01, min(b, end) - a))
        mid = a + (min(b, end) - a) / 2
        lng = min(b, end) - a > 1.05 and t > mid           # long comps get a mid beat: photo push + tiles step up
        z = 1.0 + 0.08 * inout((t - mid) / 0.2) if lng else 1.0
        SC[0] = 1.0 + 0.07 * inout((t - mid) / 0.2) if lng else 1.0
        if nm == 'K2' and not spec.get('end_picks'):     # end card: a beat at +0.4 s (chip + packshot step + photo push), then mid
            e = inout((t - a - 0.4) / 0.2) if t > a + 0.4 else 0.0
            z = z * (1.0 + 0.10 * e); SC[0] = SC[0] * (1.0 + 0.10 * e)
        im = K.base(shots[j], u, t, top=spec.get('hook_top', 640) if nm[0] == 'H' else 640, bot=560, extra=z,
                    dark=spec.get('hook_dark', 0.62) if nm[0] == 'H' else 0.62)
        IM[0] = im
        if nm[0] == 'H':                                   # ---- claim + all three brands
            for q, ln in enumerate(spec['hook']):
                hs = spec.get('hook_size', 104)
                shd = _shadow(G['_txt'], ln, hs)
                im.alpha_composite(shd, (int(W / 2 - shd.width / 2), int(190 + q * 118 - shd.height / 2)))
                text(im, ln, W / 2, 190 + q * 118, hs, WHITE if q < len(spec['hook']) - 1 else GOLD, 'bod:700-normal', 1)
            K.pill(im, spec['hook_tag'], W / 2, 190 + len(spec['hook']) * 118 + 10, 92, OX, WHITE, 1, 'sans:Bold', 0.35)
            if nm == 'H1': row3(955, 620, 340, pills=True)
            elif nm == 'H2':
                hero('a', 'l', cy=990, h=640, w=520, sh=280, sw=300)
                K.pill(im, PR['a']['pct'], 330, 1445, 104, OX, WHITE, 1, 'bod:700-normal', 0.32)
            else:
                hero('c', 'r', cy=990, h=640, w=520, sh=280, sw=300)
        elif nm in ('S1', 'S2', 'S3'):                     # ---- one brand at a time: stated % + verified price
            k = {'S1': 'a', 'S2': 'b', 'S3': 'c'}[nm]; side = 'l' if nm != 'S2' else 'r'
            hero(k, side, cy=900, h=760, w=560, small=False)
            tx = 860 if side == 'l' else 220
            K.glass(im, (tx - 190, 560, tx + 190, 1180), 'dark', 1.0, 40)
            text(im, PR[k]['pct'], tx, 720, 150, GOLD if PR[k].get('high') else TEAL_L, 'bod:700-normal', 1)
            text(im, PR[k]['price'], tx, 900, 104, WHITE, 'sans:Bold', 1)
            text(im, PR[k].get('size', ''), tx, 1040, 92, (224, 214, 198), 'sans:SemiBold', 1)
        elif nm == 'S4':
            K.headline(im, spec.get('shelf_title', 'Label says:'), 230, t, a - 1, 124)
            row3(880, 640, 340, pills=True, prices=True)
        elif nm == 'D1':
            card(860, 'cream'); text(im, D['title'], 100, 215, 92, TEAL, 'sans:Bold', 1, 1, 'l'); K.chip(im, D['grade'], 960, 215, 110)
            text(im, "Skin uptake", 100, 345, 124, INK, 'bod:700-normal', 1, 1, 'l')
            text(im, "vs. strength", 100, 470, 124, INK, 'bod:700-normal', 1, 1, 'l')
            bar(700, [(15, "15%", 0), (20, "20%", 1), (23, "23%", 0)])
            tile('c', 290, 1210, 420, 420, 1.0, 50); tile('a', 790, 1210, 420, 420, 1.0, 50)
        elif nm == 'D2':
            card(880, 'cream'); text(im, D['title'], 100, 215, 92, TEAL, 'sans:Bold', 1, 1, 'l'); K.chip(im, D['grade'], 960, 215, 110)
            for q, ln in enumerate(D['big']): text(im, ln, 100, 345 + q * 125, 124, INK if q == 0 else OX, 'bod:700-normal', 1, 1, 'l')
            bar(720, [(15, "15%", 0), (23, "23%", 0)], peak=True)
            tile('b', 320, 1190, 480, 460, 1.0, 56); tile('a', 820, 1210, 380, 360, 1.0, 50)
        elif nm == 'T1':
            card(820); K.chip(im, D['grade'], 960, 215, 110)
            text(im, "SAME LAB TEST", 100, 215, 92, TEAL_L, 'sans:Bold', 1, 1, 'l')
            text(im, "25% and 30%:", 100, 360, 128, GOLD, 'bod:700-normal', 1, 1, 'l')
            text(im, "no better.", 100, 490, 128, WHITE, 'bod:700-normal', 1, 1, 'l')
            text(im, "(peak was 20%)", 100, 640, 92, (224, 214, 198), 'sans:SemiBold', 1, 1, 'l')
            tile('a', 320, 1180, 460, 440, 1.0, 54); tile('b', 800, 1190, 400, 400, 1.0, 50)
        elif nm == 'T2':
            card(700); text(im, "23% sits", 100, 250, 128, WHITE, 'bod:700-normal', 1, 1, 'l')
            text(im, "past the peak.", 100, 380, 128, GOLD, 'bod:700-normal', 1, 1, 'l')
            text(im, "23% wasn't tested", 100, 540, 92, (224, 214, 198), 'sans:SemiBold', 1, 1, 'l')
            tile('a', 720, 1140, 520, 480, 1.0, 56); tile('b', 245, 1170, 400, 380, 1.0, 50)
        elif nm == 'P1':
            card(830); text(im, PF['title'], 100, 215, 92, TEAL_L, 'sans:Bold', 1, 1, 'l')
            for q, (l, r) in enumerate(PF['rows']):
                text(im, l, 100, 340 + q * 125, 104, AMBER, 'bod:700-normal', 1, 1, 'l')
                text(im, r, PF.get('lw', 355), 340 + q * 125, 92, WHITE, 'sans:SemiBold', 1, 1, 'l')
            tile('c', 330, 1180, 470, 460, 1.0, 56); tile('b', 810, 1200, 400, 380, 1.0, 50)
        elif nm == 'P1b':
            card(640, 'cream'); text(im, "HUMAN TRIALS:", 540, 215, 92, TEAL, 'sans:Bold', 1)
            text(im, "5–15%", 540, 410, 200, OX, 'bod:700-normal', 1)
            row3(1080, 560, 340, pills=True)
        elif nm in ('P2', 'P2b'):
            if nm == 'P2':
                card(700); text(im, PF['stamp'][0], 100, 250, 124, GOLD, 'bod:700-normal', 1, 1, 'l')
                text(im, PF['stamp'][1], 100, 380, 124, WHITE, 'bod:700-normal', 1, 1, 'l')
                text(im, "(PubMed search)", 100, 540, 92, (224, 214, 198), 'sans:SemiBold', 1, 1, 'l')
                tile('a', 330, 1140, 520, 480, 1.0, 56); tile('c', 820, 1170, 380, 400, 1.0, 50)
            else:
                K.glass(im, (50, 900, 1030, 1430), 'dark', 1.0, 44)
                text(im, "Trials above 20%:", 540, 1010, 104, WHITE, 'bod:700-normal', 1)
                text(im, "none found", 540, 1140, 124, GOLD, 'bod:700-normal', 1)
                if t > mid: text(im, "Human trials: 5–15%", 540, 1290, 92, (224, 214, 198), 'sans:SemiBold', 1)
                for q, (k, x) in enumerate((('a', 180), ('b', 540), ('c', 895))): tile(k, {'a': 172, 'b': 518, 'c': 862}[k], 520 + {'a': 0, 'b': -24, 'c': 22}[k], 560, 320 if k != 'b' else 300, 1.0, 48, True)
        elif nm == 'K1' and spec.get('end_picks'):       # ---- YOUR TAKEAWAY, rescue 2026-12-30 §2.2: the rule (<= 2 lines) + Save this
            ts_ = spec.get('take_size', 96)
            K.glass(im, (40, 120, 1040, 660), 'cream', 1.0, 44)
            text(im, "YOUR TAKEAWAY", 90, 205, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            if spec.get('take_chip'): K.chip(im, spec['take_chip'], 975, 205, 84, t, a)
            for q, ln in enumerate(spec['takeaway']): text(im, ln, 90, 330 + q * 112, ts_, INK, 'bod:700-normal', 1, 1, 'l')
            text(im, "Save this.", 90, 330 + len(spec['takeaway']) * 112 + 5, 92, AMBER_D, 'sans:SemiBold', 1, 1, 'l')
            st = 1.0 + 0.08 * inout((t - a - 0.9) / 0.2)    # a step on the tiles mid-card (#27)
            tile('c', 300, 1090, 600 * st, 470, 1.0, 56); tile('a', 790, 1110, 540 * st, 440, 1.0, 52)
        elif nm == 'K2' and spec.get('end_picks'):       # ---- ONE end card: both picks side by side, held (reviewer round 2 #10)
            K.glass(im, (40, 110, 1040, 850), 'cream', 1.0, 44)
            for q, pk in enumerate(spec['end_picks']):
                y0 = 190 + q * 360
                text(im, pk['title'], 90, y0, 92, TEAL, 'sans:Bold', 1, 1, 'l')
                if pk.get('chip'): K.chip(im, pk['chip'], 975, y0, 84, t, a)
                text(im, pk['lines'][0][0], 90, y0 + 108, 96, INK, 'bod:700-normal', 1, 1, 'l')
                text(im, pk['lines'][1][0], 90, y0 + 210, 92, {'ink': INK, 'ox': OX, 'teal': TEAL}[pk['lines'][1][1]], 'sans:SemiBold', 1, 1, 'l')
            st = 1.0 + 0.08 * inout((t - a - 2.0) / 0.2)
            pc = 1.0 + 0.06 * inout((t - a - 0.5) / 0.2) - 0.06 * inout((t - a - 1.4) / 0.2)
            yk = 1190 if t < a + 1.0 else 1150
            tile(spec['end_picks'][0]['key'], 290, yk, 400 * st * pc, 400, 1.0, 54)
            tile(spec['end_picks'][1]['key'], 790, yk, 400 * st / pc, 400, 1.0, 54)
            ca = a + spec.get('cta_at', 1.0)
            if t > ca:
                text(im, "Comment a product,", 540, 1575, 92, WHITE, 'sans:Bold', P(t, ca, 0.15), 1)
                text(im, "we'll decode it.", 540, 1675, 92, WHITE, 'sans:Bold', P(t, ca, 0.15), 1)
        elif nm == 'K1':                                   # ---- YOUR TAKEAWAY (part 1 of <= 3 s)
            K.glass(im, (40, 120, 1040, 1110), 'cream', 1.0, 44)
            text(im, "YOUR TAKEAWAY", 90, 205, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            for q, ln in enumerate(spec['takeaway']): text(im, ln, 90, 320 + q * 112, 104, INK, 'bod:700-normal', 1, 1, 'l')
            y = 320 + len(spec['takeaway']) * 112
            text(im, spec['take_sub'], 90, y + 5, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            text(im, "Save this.", 90, y + 112, 92, AMBER_D, 'sans:SemiBold', 1, 1, 'l')
            text(im, "Comment a product,", 90, y + 212, 92, INK, 'sans:SemiBold', 1, 1, 'l')
            text(im, "we'll decode it.", 90, y + 306, 92, INK, 'sans:SemiBold', 1, 1, 'l')
            tile('b', 330, 1310, 300, 330, 1.0, 50); tile('a', 760, 1310, 300, 330, 1.0, 50)
        else:                                              # ---- K2: the concrete pick (part 2)
            K.glass(im, (40, 120, 1040, 760), 'cream', 1.0, 44)
            pl = spec.get('take_pick_line', ["AT THE 20% PEAK", "Timeless, $27.95"])
            text(im, pl[0], 540, 205, 92, TEAL, 'sans:Bold', 1)
            text(im, pl[1], 540, 335, 112, INK, 'bod:700-normal', 1)
            text(im, "Save this.", 540, 465, 92, AMBER_D, 'sans:SemiBold', 1)
            text(im, "Comment a product,", 540, 570, 92, INK, 'sans:SemiBold', 1)
            text(im, "we'll decode it.", 540, 670, 92, INK, 'sans:SemiBold', 1)
            pk = spec.get('take_pick', 'b'); tile(pk, 330, 1170, 500, 480, 1.0, 60)
            if t > a + 0.4: K.pill(im, PR[pk]['pct'] + " · " + PR[pk].get('size', ''), 790, 1000, 96, TEAL, WHITE, 1, 'bod:700-normal', 0.32)
            if t > a + 0.4: K.pill(im, PR[pk]['price'], 790, 1200, 104, AMBER_D, WHITE, 1, 'bod:700-normal', 0.32)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
