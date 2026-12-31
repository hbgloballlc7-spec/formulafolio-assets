"""Layout S6G (Dec 31 2026, retinol vs retinal myth): S6F machinery (hard cuts 0.7-1.7 s, photo punches, tile steps) with a
retinoid-specific turn: a conversion-chain card (retinol -> retinal -> retinoic acid, labelled MECHANISM), a step counter
per form, the brand's own strength ranking, and a 2-row trial card (each trial vs a plain base) + a "neither compared
the two" card. All copy is spec-driven (spec `chain`, `turn`, `proof`, `end_picks`)."""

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



def layout_S6G(spec, tl, G):
    G2 = dict(G); G2['pack'] = _cropper(G['pack'])
    K = v4b.Kit(G2); text = K.text; S = tl.s; end = tl.end; Wd = tl.word
    ph = spec['photos']; PR = {k: spec[k] for k in ('a', 'b', 'c')}
    s1, s2, s3, s4, s5 = (S(i) for i in range(1, 6))
    t_sg = Wd(r"^one|^1", s1 + 0.4, s1 + 1.0, before=s2)
    t_elf = Wd(r"retin", t_sg + 0.5, t_sg + 1.2, before=s2)
    t_two = Wd(r"^two|^2", s2 + 0.3, s2 + 0.8, before=s3)
    t_one = Wd(r"^retinal", s2 + 1.2, s2 + 1.9, before=s3)
    t_05 = Wd(r"^0?\.05|^\.05|zero", s4 + 0.8, s4 + 1.2, before=s5)
    t_beat = Wd(r"^beat|^each", s4 + 1.8, s4 + 2.4, before=s5)
    t_trial = Wd(r"neither", s4 + 2.8, s4 + 3.4, before=s5)
    take = min(max(s5, end - spec.get('take_max', 2.95)), end - 2.5)
    CH, TU, PF = spec['chain'], spec['turn'], spec['proof']
    # (start, name, photo, focus, zoom)
    hk = [(0.0, 'H1', 'hook', (0.5, 0.40), 1.08), (0.7, 'H2', 'hook', (0.40, 0.32), 1.55), (1.45, 'H3', 'hook', (0.58, 0.55), 1.3)]
    for q, x in enumerate(np.arange(2.35, s1 - 0.5, 0.9)):   # long spoken open: keep cutting every 0.9 s (H1/H2/H3 cycle, new crops)
        hk.append((float(x), ('H1', 'H2', 'H3')[q % 3] + 'x', 'hook', ((0.45, 0.6), (0.6, 0.35), (0.35, 0.45))[q % 3], (1.2, 1.4, 1.5)[q % 3]))
    C = hk + [
         (s1, 'S1', 'lineup', (0.35, 0.5), 1.3), (t_sg - 0.05, 'S2', 'lineup', (0.62, 0.42), 1.55), (t_elf - 0.05, 'S3', 'lineup', (0.5, 0.62), 1.2),
         (max(t_elf + 0.75, s2 - 0.75), 'S4', 'lineup', (0.5, 0.5), 1.04),
         (s2, 'D0', 'dose', (0.45, 0.55), 1.3), (max(t_two - 0.1, s2 + 0.7), 'D1', 'dose', (0.5, 0.5), 1.05), (max(t_one - 0.08, t_two + 0.7), 'D2', 'dose', (0.62, 0.38), 1.5),
         (s3, 'T1', 'proof', (0.40, 0.5), 1.25),
         (max(s4, s3 + 1.0), 'P1', 'dose', (0.55, 0.40), 1.35), (max(s4 + 0.9, t_beat - 0.1), 'P1s', 'hook', (0.5, 0.72), 1.6),
         (max(t_beat + 0.7, t_trial - 0.1), 'P1b', 'proof', (0.62, 0.35), 1.5),
         (take, 'K1', 'takeaway', (0.5, 0.40), 1.02), (take + spec.get('k1_len', 1.2), 'K2', 'lineup', (0.45, 0.55), 1.4)]
    C = [c for c in C if not (c[1] == 'S4' and s2 - c[0] < 0.6)]
    C = sorted(C, key=lambda c: c[0])
    starts = [c[0] for c in C] + [end + 1]
    shots = [Shot(ph[c[2]], c[3], (c[3][0] + 0.015, c[3][1] - 0.01), c[4], c[4] * 1.04, bright=1.12 if c[2] == 'hook' else 1.0) for c in C]
    for c in C[1:]: tl.fx(c[0] - 0.08, 'whoosh' if c[1][0] != C[C.index(c) - 1][1][0] else 'tick', 0.6)
    tl.fx(t_one, 'slam', 0.6); tl.fx(t_trial, 'slam', 0.55); tl.fx(take + 0.1, 'ding', 0.6)

    def ci(t):
        for j in range(len(C)):
            if t < starts[j + 1]: return j
        return len(C) - 1

    def tile(k, x, cy, h, w, sc=1.0, bs=44, damp=False): return K.tile(IM[0], PR[k], x, cy, h, 99, -9, bsize=bs, wmax=w, pmax=w, scale=sc * (1 + (SC[0] - 1) * (0.25 if damp else 1)))
    IM = [None]; SC = [1.0]

    def row3(cy, h, w, pills=False, ky=None):
        for j, (k, x, dy) in enumerate((('a', 200, 0), ('b', 540, -24), ('c', 880, 22))):
            bx = tile(k, x, cy + dy, h, w if k != 'b' else w - 20, 1.0, 44 if k != 'b' else 38, True)
            y = (ky or bx[3] - dy) + 80
            if pills: K.pill(IM[0], PR[k]['pct'], x, y, 96, OX if PR[k].get('high') else TEAL, WHITE, 1, 'bod:700-normal', 0.45)

    def hero(k, side, cy=930, h=700, w=540, small=True, sh=300, sw=300):
        hx = 320 if side == 'l' else 760
        bx = tile(k, hx, cy, h, w, 1.0, 60)
        if small:
            ox = 845 if side == 'l' else 235
            ot = [q for q in ('a', 'b', 'c') if q != k]
            tile(ot[0], ox, cy - 240, sh, sw, 1.0, 50); tile(ot[1], ox, cy + 240, sh, sw, 1.0, 50)
        return bx

    def card(y1, tone='dark', y0=130): K.glass(IM[0], (50, y0, 1030, y1), tone, 1.0, 44)

    def chain(hot=None):                                  # retinol -> retinal -> retinoic acid as three lines; the hot form + its step count
        for q, ln in enumerate(CH['lines']):
            col = (TEAL if q == 0 else OX) if hot == q else INK
            text(IM[0], ln, 100, 330 + q * 112, 98, col, 'bod:700-normal', 1, 1, 'l')
        if hot is not None:
            K.pill(IM[0], CH['steps'][hot], 540, 855, 96, TEAL if hot == 0 else OX, WHITE, 1, 'sans:Bold', 0.35)
        K.pill(IM[0], "MECHANISM", 400, 700, 92, INK, WHITE, 1, 'sans:Bold', 0.35)

    def f(t):
        j = ci(t); a = starts[j]; b = starts[j + 1]; nm = C[j][1]
        u = clamp((t - a) / max(0.01, min(b, end) - a))
        mid = a + (min(b, end) - a) / 2
        lng = min(b, end) - a > 1.05 and t > mid
        z = 1.0 + 0.08 * inout((t - mid) / 0.2) if lng else 1.0
        SC[0] = 1.0 + 0.07 * inout((t - mid) / 0.2) if lng else 1.0
        im = K.base(shots[j], u, t, top=spec.get('hook_top', 640) if nm[0] == 'H' else 640, bot=560, extra=z,
                    dark=spec.get('hook_dark', 0.62) if nm[0] == 'H' else 0.62)
        IM[0] = im
        if nm[0] == 'H':                                   # ---- claim + all three products
            hs = spec.get('hook_size', 104); lh = spec.get('hook_lh', 118)
            for q, ln in enumerate(spec['hook']):
                shd = _shadow(G['_txt'], ln, hs)
                im.alpha_composite(shd, (int(W / 2 - shd.width / 2), int(190 + q * lh - shd.height / 2)))
                text(im, ln, W / 2, 190 + q * lh, hs, WHITE if q < len(spec['hook']) - 1 else GOLD, 'bod:700-normal', 1)
            K.pill(im, spec['hook_tag'], W / 2, 190 + len(spec['hook']) * lh + 10, 92, OX, WHITE, 1, 'sans:Bold', 0.35)
            hy = spec.get('hook_row_y', 975)
            if nm in ('H1', 'H1x'): row3(hy, 700, 345, pills=True)
            elif nm in ('H2', 'H2x'):
                hero('a', 'l', cy=hy + 15, h=640, w=520, sh=280, sw=300)
                K.pill(im, PR['a']['pct'], 330, hy + 500, 104, TEAL, WHITE, 1, 'bod:700-normal', 0.32)
            else:
                hero('c', 'r', cy=hy + 15, h=640, w=520, sh=280, sw=300)
                K.pill(im, PR['c']['pct'], 760, hy + 500, 104, OX, WHITE, 1, 'bod:700-normal', 0.32)
        elif nm in ('S1', 'S2', 'S3'):                     # ---- one product at a time: form + stated % + size
            k = {'S1': 'a', 'S2': 'b', 'S3': 'c'}[nm]; side = 'l' if nm != 'S2' else 'r'
            hero(k, side, cy=900, h=760, w=560, small=False)
            tx = 845 if side == 'l' else 235
            K.glass(im, (tx - 215, 560, tx + 215, 1180), 'dark', 1.0, 40)
            text(im, PR[k]['form'], tx, 660, 92, (224, 214, 198), 'sans:Bold', 1)
            text(im, PR[k]['num'], tx, 810, 150, GOLD if PR[k].get('high') else TEAL_L, 'bod:700-normal', 1)
            text(im, PR[k].get('size', ''), tx, 1010, 92, WHITE, 'sans:SemiBold', 1)
        elif nm == 'S4':
            K.headline(im, spec.get('shelf_title', 'Labels say:'), 230, t, a - 1, 124)
            row3(880, 640, 340, pills=True)
        elif nm in ('D0', 'D1', 'D2'):                     # ---- the conversion chain (mechanism)
            card(790, 'cream'); text(im, CH['title'], 100, 215, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            if nm == 'D0':
                chain(); row3(1170, 520, 320, pills=True)
            elif nm == 'D1':
                chain(0); tile('a', 320, 1280, 480, 440, 1.0, 54); tile('b', 800, 1290, 400, 360, 1.0, 50)
            else:
                chain(1); tile('c', 320, 1280, 500, 460, 1.0, 56); tile('a', 820, 1290, 380, 360, 1.0, 50)
        elif nm == 'T1':
            card(700); text(im, TU['t1'][0], 100, 250, 128, GOLD, 'bod:700-normal', 1, 1, 'l')
            text(im, TU['t1'][1], 100, 380, 128, WHITE, 'bod:700-normal', 1, 1, 'l')
            text(im, TU['t1'][2], 100, 540, 92, (224, 214, 198), 'sans:SemiBold', 1, 1, 'l')
            tile('a', 320, 1140, 480, 460, 1.0, 54); tile('c', 800, 1150, 440, 420, 1.0, 50)
        elif nm == 'T2':
            card(760, 'cream'); text(im, TU['t2_title'], 100, 215, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            text(im, TU['t2'][0], 100, 360, 116, INK, 'bod:700-normal', 1, 1, 'l')
            text(im, TU['t2'][1], 100, 480, 116, OX, 'bod:700-normal', 1, 1, 'l')
            text(im, TU['t2'][2], 100, 630, 92, INK, 'sans:SemiBold', 1, 1, 'l')
            tile('c', 720, 1170, 560, 500, 1.0, 56); tile('a', 245, 1190, 400, 380, 1.0, 50)
        elif nm in ('P1', 'P1s'):                         # ---- 2 trials, each vs a plain base; row 2 lands on "0.05"
            card(720); text(im, PF['title'], 100, 215, 92, TEAL_L, 'sans:Bold', 1, 1, 'l'); K.chip(im, PF['grade'], 960, 215, 110)
            for q, ln in enumerate(PF['rows']):
                text(im, ln, 100, 350 + q * 125, 112, AMBER, 'bod:700-normal', 1, 1, 'l')
            if nm == 'P1': text(im, PF.get('rows_pre', ''), 100, 620, 92, (224, 214, 198), 'sans:SemiBold', 1, 1, 'l')
            if nm == 'P1s':
                text(im, PF['rows_sub'], 100, 620, 92, WHITE, 'sans:SemiBold', 1, 1, 'l')
                tile('c', 300, 1170, 500, 460, 1.0, 56); tile('a', 790, 1190, 440, 420, 1.0, 50)
            elif t < t_05 - 0.1:
                tile('a', 330, 1180, 470, 460, 1.0, 56); tile('c', 810, 1200, 420, 400, 1.0, 50)
            else:                                          # a tile step mid-card (#27): retinal steps up as its row lands
                tile('a', 300, 1230, 400, 380, 1.0, 50); tile('c', 770, 1160, 540, 480, 1.0, 56)
        elif nm == 'P1b':
            card(640, 'cream'); text(im, PF['h2h_title'], 100, 215, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            text(im, PF['h2h'][0], 100, 370, 124, OX, 'bod:700-normal', 1, 1, 'l')
            text(im, PF['h2h'][1], 100, 500, 104, INK, 'bod:700-normal', 1, 1, 'l')
            tile('b', 300, 1100, 460, 420, 1.0, 54); tile('c', 790, 1100, 460, 420, 1.0, 54)
        elif nm in ('P2', 'P2b'):
            if nm == 'P2':
                card(700); text(im, PF['stamp'][0], 100, 250, 124, GOLD, 'bod:700-normal', 1, 1, 'l')
                text(im, PF['stamp'][1], 100, 380, 124, WHITE, 'bod:700-normal', 1, 1, 'l')
                text(im, PF['stamp'][2], 100, 540, 92, (224, 214, 198), 'sans:SemiBold', 1, 1, 'l')
                tile('c', 330, 1140, 520, 480, 1.0, 56); tile('a', 820, 1170, 380, 400, 1.0, 50)
            else:
                K.glass(im, (50, 900, 1030, 1430), 'dark', 1.0, 44)
                text(im, PF['bridge'][0], 540, 1010, 104, WHITE, 'bod:700-normal', 1)
                text(im, PF['bridge'][1], 540, 1140, 124, GOLD, 'bod:700-normal', 1)
                if t > mid: text(im, PF['bridge'][2], 540, 1290, 92, (224, 214, 198), 'sans:SemiBold', 1)
                for k in ('a', 'b', 'c'): tile(k, {'a': 190, 'b': 540, 'c': 890}[k], 520 + {'a': 0, 'b': -24, 'c': 22}[k], 560, 320 if k != 'b' else 300, 1.0, 48, True)
        elif nm == 'K1':                                   # ---- YOUR TAKEAWAY: the rule (<= 2 lines) + Save this
            ts_ = spec.get('take_size', 96)
            K.glass(im, (40, 120, 1040, 660), 'cream', 1.0, 44)
            text(im, "YOUR TAKEAWAY", 90, 205, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            if spec.get('take_chip'): K.chip(im, spec['take_chip'], 975, 205, 84, t, a)
            for q, ln in enumerate(spec['takeaway']): text(im, ln, 90, 330 + q * 112, ts_, INK, 'bod:700-normal', 1, 1, 'l')
            text(im, "Save this.", 90, 330 + len(spec['takeaway']) * 112 + 5, 92, AMBER_D, 'sans:SemiBold', 1, 1, 'l')
            st = 1.0 + 0.08 * inout((t - a - 0.9) / 0.2)
            tile('c', 300, 1090, 600 * st, 470, 1.0, 56); tile('a', 790, 1110, 540 * st, 440, 1.0, 52)
        else:                                              # ---- K2: ONE end card, both picks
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
                K.glass(im, (150, 1500, 930, 1740), 'dark', P(t, ca, 0.15), 36)
                text(im, "Comment a product,", 540, 1575, 92, WHITE, 'sans:Bold', P(t, ca, 0.15), 1)
                text(im, "we'll decode it.", 540, 1675, 92, WHITE, 'sans:Bold', P(t, ca, 0.15), 1)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
