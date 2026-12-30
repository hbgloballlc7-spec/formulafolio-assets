"""Layout S6C 'Ingredient myths in 20 seconds', V4b real-photo look, built for the 28-item gate
(Dec 30 2026 rebuild for the HA myth: TWO products, 13 compositions each held <= ~1.8 s; the old Dec 29 S6C is in
tools-tmp/dec30/v3_s6c.py.ha_bak). Dec 29 notes follow (strategist review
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



def layout_S6C(spec, tl, G):
    """comps: hook A/B, lineup A-hero / B-hero, dose glass / 1000x / skin / no-study, trials / +15% / verdict,
    takeaway (2 stagings). Spec keys: photos {hook, lineup, dose, proof, takeaway}; a/b {slug, brand, product, pct};
    hook [2 lines], hook_tag, kicker; dose {title, grade, big [2], facts [[ln, hot]], turn [2]}; proof {title, pop,
    rows [[l, r]], big, big_sub [lines], stamp [2]}; takeaway [lines], take_sub."""
    G2 = dict(G); G2['pack'] = _cropper(G['pack'])
    K = v4b.Kit(G2); text = K.text; S = tl.s; end = tl.end; W_ = tl.word
    ph = spec['photos']; A, B = spec['a'], spec['b']; D, PF = spec['dose'], spec['proof']
    s1, s2, s3, s4 = (S(i) for i in range(1, 5))
    s4 = max(s4, end - 2.95)
    t_tag = W_(r"test", 0.9, 1.3, before=s1)
    t_b = W_(r"or[eé]al", s1 + 1.2, s1 + 1.7, before=s2) + 0.08
    tl.cap_at[B['brand'].split()[0] + ','] = t_b          # #14 (rescue 2026-12-30 §2.1): the caption switches with the card
    t_gram = W_(r"gram|^1$|^one", s2 + 0.5, s2 + 0.9, before=s3)
    t_lit = W_(r"liter|litre", t_gram + 0.4, t_gram + 0.9, before=s3)
    t_skin = W_(r"skin", t_lit + 0.6, t_lit + 1.3, before=s3) - 0.1
    t_no = W_(r"^no$", t_skin + 0.5, t_skin + 1.0, before=s3) - 0.1
    t_15 = W_(r"15|fifteen", s3 + 1.0, s3 + 1.4, before=s4) - 0.1
    t_plain = W_(r"plain", t_15 + 0.9, t_15 + 1.5, before=s4) + 0.15
    # composition boundaries (each <= ~1.8 s)
    c_hookB = min(1.0, s1 - 0.6)
    c_mid2 = min(t_lit - 0.3, s2 + 1.75)
    bounds = [0, c_hookB, s1, t_b, s2, c_mid2, t_skin, t_no, s3, t_15, t_plain, s4, s4 + 1.4, end]
    for t in bounds[1:-1]: tl.fx(t - 0.1, 'whoosh', 0.55)
    tl.fx(t_tag, 'slam', 0.55); tl.fx(t_no, 'slam', 0.6); tl.fx(t_15, 'slam', 0.6); tl.fx(s4 + 0.15, 'ding', 0.6)
    tl.fx(s1 + 0.1, 'tick', 0.6); tl.fx(t_b + 0.1, 'tick', 0.6)

    def sh(k, f, f2, z0, z1, br=1.0): return Shot(ph[k], f, f2, z0, z1, bright=br)
    hm = spec.get('hook_move', ((0.4, 0.6), (0.4, 0.56)))
    SH = [sh('hook', hm[0], hm[1], 1.32, 1.37, 1.15), sh('hook', (0.62, 0.42), (0.6, 0.45), 1.55, 1.6, 1.15),
          sh('lineup', (0.5, 0.3), (0.5, 0.32), 1.3, 1.36), sh('lineup', (0.6, 0.55), (0.58, 0.52), 1.5, 1.56),
          sh('dose', (0.5, 0.5), (0.52, 0.48), 1.0, 1.05, 1.22), sh('dose', (0.45, 0.6), (0.46, 0.58), 1.22, 1.28, 1.22),
          sh('lineup', (0.35, 0.35), (0.37, 0.38), 1.35, 1.42), sh('dose', (0.58, 0.4), (0.57, 0.41), 1.3, 1.35, 1.22),
          sh('proof', (0.45, 0.45), (0.47, 0.43), 1.08, 1.14, 1.08), sh('dose', (0.5, 0.7), (0.5, 0.68), 1.15, 1.2, 1.12),
          sh('proof', (0.6, 0.35), (0.58, 0.37), 1.55, 1.6, 1.08), sh('dose', (0.5, 0.45), (0.5, 0.47), 1.0, 1.04, 1.1),
          sh('takeaway', (0.35, 0.55), (0.37, 0.55), 1.45, 1.5, 1.15)]

    def mid(j):
        a, b = bounds[j], bounds[j + 1]
        if str(j) in spec.get('mid_at', {}): return a + spec['mid_at'][str(j)]   # per-composition push time (motion fix)
        return a + (b - a) * 0.5 - 0.1 if b - a > 1.0 else None

    def comp(t):
        for j in range(len(bounds) - 1):
            if t < bounds[j + 1]: return j
        return len(bounds) - 2

    def base(j, t):
        a, b = bounds[j], bounds[j + 1]; u = clamp((t - a) / max(0.01, b - a))
        z = punch(t, [mid(j)], 0.13) if mid(j) else 1.0          # mid-composition push (#27: a change in every 1.2 s)
        dk = spec.get('hook_dark', 0.62) if j < 2 else (0.4 if j in (4, 5, 7, 9, 11) else 0.62)
        im = K.base(SH[j], u, t, top=spec.get('hook_top', 640) if j < 2 else 640, bot=560, extra=z, dark=dk)
        if j + 1 < len(SH) and t > b - 0.12:              # hard-ish cut: opaque new frame within 0.12 s
            im = Image.blend(im, K.base(SH[j + 1], 0.0, t, top=640, bot=560), inout((t - (b - 0.12)) / 0.12))
        return im

    def tiles(im, t, ya, yb, ha, hb, xa=285, xb=795, wa=400, wb=400, pills=False):
        ra = K.tile(im, A, xa, ya, ha, t, -9, bsize=54 if ha >= 480 else 44, wmin=wa, pmax=wa - 20, pad=0.05)
        rb = K.tile(im, B, xb, yb, hb, t, -9, bsize=54 if hb >= 480 else 44, wmin=wb, pmax=wb - 20, pad=0.05)
        if pills:
            K.pill(im, A['pct'], xa, ra[1] - 6, 100, OX, WHITE, 1, 'bod:700-normal', 0.35)
            K.pill(im, B['pct'], xb, rb[1] - 6, 100, TEAL, WHITE, 1, 'bod:700-normal', 0.35)
        return ra, rb

    def f(t):
        j = comp(t); im = base(j, t); a = bounds[j]
        if j <= 1:                                         # ---- frame 0: the claim + both compared packshots
            y0 = 175 if j == 0 else 150
            if j == 0 and spec.get('kicker'): K.pill(im, spec['kicker'], W / 2, 120, 92, TEAL, WHITE, 1, 'sans:Bold', 0.4); y0 = 255
            for k, ln in enumerate(spec['hook']):
                hs = spec.get('hook_size', 120); y = y0 + k * 128
                shd = _shadow(G['_txt'], ln, hs); im.alpha_composite(shd, (int(W / 2 - shd.width / 2), int(y - shd.height / 2)))
                text(im, ln, W / 2, y, hs, WHITE if k < len(spec['hook']) - 1 else GOLD, 'bod:700-normal', 1)
            ty = y0 + len(spec['hook']) * 128 + 2
            if j == 1: K.pill(im, spec['hook_tag'], W / 2, ty, 96, OX, WHITE, P(t, t_tag - 0.05, 0.12), 'sans:Bold', 0.35)
            if j == 0: tiles(im, t, 1080, 1080, 660, 660, 278, 802, 470, 470)
            else: tiles(im, t, 1030, 1110, 680, 540, 300, 805, 500, 400)
        elif j <= 3:                                       # ---- lineup: the stated %, one hero per brand
            hero, oth = (A, B) if j == 2 else (B, A)
            hx, ox = (370, 850) if j == 2 else (710, 230)
            K.headline(im, "Stated HA on the label:", 150, t, a - 0.5, 92, WHITE, font='sans:Bold')
            text(im, hero['pct'], 540, 340, 210, GOLD, 'bod:700-normal', 1, 0.9 + 0.1 * back(P(t, a, 0.25)))
            text(im, hero['brand'], 540, 500, 96, WHITE, 'sans:Bold', 1)
            K.tile(im, hero, hx, 1060, 640, t, -9, bsize=56, wmin=440, pmax=420, pad=0.05)
            K.tile(im, oth, ox, 1200, 400, t, -9, bsize=44, wmin=300, pmax=290, pad=0.05)
        elif j <= 7:                                       # ---- dose: in a glass vs in skin
            if j == 4:
                K.glass(im, (50, 110, 1030, 760), 'cream', 1, 44)
                text(im, D['title'], 100, 195, 92, TEAL, 'sans:Bold', 1, 1, 'l'); K.chip(im, D['grade'], 960, 195, 110, t, a)
                text(im, D['big'][0], 100, 340, 128, INK, 'bod:700-normal', 1, 1, 'l')
                text(im, D['big'][1], 100, 480, 128, OX, 'bod:700-normal', 1, 1, 'l')
                text(im, "of water", 100, 615, 96, INK, 'sans:SemiBold', 1, 1, 'l')
                tiles(im, t, 1140, 1140, 560, 560, 285, 795, 400, 400)
            elif j == 5:
                tiles(im, t, 520, 520, 600, 520, 300, 800, 430, 360)
                K.glass(im, (50, 900, 1030, 1430), 'dark', 1, 44)
                text(im, "= 1000x", 540, 1020, 160, GOLD, 'bod:700-normal', 1, 0.92 + 0.08 * back(P(t, a, 0.25)))
                text(im, "its weight", 540, 1170, 112, WHITE, 'bod:700-normal', 1)
                text(im, "chemistry, in water", 540, 1305, 92, (224, 214, 198), 'sans:SemiBold', 1)
            elif j == 6:
                K.glass(im, (50, 110, 1030, 560), 'dark', 1, 44)
                text(im, D['turn'][0], 100, 220, 128, GOLD, 'bod:700-normal', 1, 1, 'l')
                text(im, D['turn'][1], 100, 365, 100, WHITE, 'bod:700-normal', 1, 1, 'l')
                text(im, D['turn'][2], 100, 480, 100, WHITE, 'bod:700-normal', 1, 1, 'l')
                tiles(im, t, 1050, 1050, 620, 620, 285, 795, 420, 420)
            else:
                K.tile(im, A, 300, 1080, 640, t, -9, bsize=54, wmin=420, pmax=400, pad=0.05)
                K.tile(im, B, 790, 1180, 480, t, -9, bsize=48, wmin=340, pmax=320, pad=0.05)
                K.glass(im, (50, 110, 1030, 690), 'cream', 1, 44)
                for k, ln in enumerate(spec['nostudy']):
                    text(im, ln, 540, 215 + k * 112 + (12 if k else 0), 124 if k == 0 else 96, OX if k == 0 else (INK if k == 1 else TEAL), 'bod:700-normal', 1,
                         0.92 + 0.08 * back(P(t, a, 0.25)) if k == 0 else 1)
                K.chip(im, D['grade'], 960, 190, 100, t, a)
        elif j <= 10:                                      # ---- what trials measured
            if j == 8:
                K.glass(im, (50, 110, 1030, 830), 'dark', 1, 44)
                text(im, PF['title'], 100, 195, 92, TEAL_L, 'sans:Bold', 1, 1, 'l'); K.chip(im, 'B', 960, 195, 100, t, a)
                for k, ln in enumerate(PF['lines']):
                    text(im, ln, 100, 320 + k * 106, 104 if k == 0 else 96, AMBER if k == 0 else WHITE, 'bod:700-normal' if k == 0 else 'sans:SemiBold', 1, 1, 'l')
                for k, ln in enumerate(PF['payoff']):
                    text(im, ln, 100, 650 + k * 100, 96, GOLD, 'sans:Bold', P(t, a + spec.get('payoff_at', 0.45), 0.15), 1, 'l')
                if t < a + spec.get('swap8', 99): tiles(im, t, 1175, 1175, 520, 520, 285, 795, 390, 390)
                else: tiles(im, t, 1150, 1210, 580, 460, 795, 285, 420, 360)    # re-stage: the pair swaps sides (#27)
            elif j == 9:
                K.glass(im, (50, 110, 1030, 900), 'cream', 1, 44)
                text(im, PF['big'], 540, 290, 230, TEAL, 'bod:700-normal', 1, 0.9 + 0.1 * back(P(t, a, 0.25)))
                K.chip(im, 'B', 960, 195, 100, t, a)
                for k, ln in enumerate(PF['big_sub']):
                    text(im, ln, 540, 500 + k * 105, 96 if k < 2 else 92, INK if k < 2 else (110, 100, 90), 'sans:SemiBold', 1)
                if t < (mid(j) or 99):
                    K.tile(im, B, 300, 1225, 460, t, -9, bsize=46, wmin=340, pmax=320, pad=0.05)
                    K.tile(im, A, 790, 1210, 500, t, -9, bsize=50, wmin=380, pmax=360, pad=0.05)
                else:                                      # re-stage: the pair swaps sides and sizes
                    K.tile(im, A, 290, 1200, 520, t, -9, bsize=50, wmin=390, pmax=370, pad=0.05)
                    K.tile(im, B, 800, 1240, 440, t, -9, bsize=46, wmin=330, pmax=310, pad=0.05)
            else:
                for k, ln in enumerate(PF['stamp']):
                    shd = _shadow(G['_txt'], ln, 130 if k == 0 else 110); y = 230 + k * 140
                    im.alpha_composite(shd, (int(W / 2 - shd.width / 2), int(y - shd.height / 2)))
                    text(im, ln, W / 2, y, 130 if k == 0 else 110, GOLD if k == 0 else WHITE, 'bod:700-normal', 1, 0.92 + 0.08 * back(P(t, a + 0.1 * k, 0.25)))
                tiles(im, t, 1060, 1060, 680, 680, 285, 795, 460, 460)
        else:                                              # ---- YOUR TAKEAWAY (<= 3 s), two stagings
            s4a = bounds[11]
            subs = spec['take_sub'] if isinstance(spec['take_sub'], list) else [spec['take_sub']]
            ex = 92 * (len(subs) - 1)                      # a 2-line evidence label grows the card (rescue 2026-12-30 §2.1)
            K.glass(im, (40, 100, 1040, 955 + ex), 'cream', 1, 44)
            text(im, "YOUR TAKEAWAY", 90, 180, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            for k, ln in enumerate(spec['takeaway']):
                text(im, ln, 90, 300 + k * 104, 96, INK, 'bod:700-normal', 1, 1, 'l')
            for k, ln in enumerate(subs):
                text(im, ln, 90, 600 + 92 * k, spec.get('take_sub_size', 92), TEAL, 'sans:Bold', 1, 1, 'l')
            if spec.get('take_chip'): K.chip(im, spec['take_chip'], 950, 600 + ex, 100, t, s4a)   # evidence grade on the save card
            text(im, "Save this.", 90, 697 + ex, 92, AMBER_D, 'sans:SemiBold', P(t, s4a + 0.3, 0.12), 1, 'l')
            text(im, "Comment a product,", 90, 793 + ex, 92, INK, 'sans:SemiBold', P(t, s4a + 0.3, 0.12), 1, 'l')
            text(im, "we'll decode it.", 90, 887 + ex, 92, INK, 'sans:SemiBold', P(t, s4a + 0.3, 0.12), 1, 'l')
            dy = ex * 0.55
            if j == 11: tiles(im, t, 1255 + dy, 1255 + dy, 420, 420, 285, 795, 360, 360)
            else:
                K.tile(im, A, 330, 1250 + dy, 460 - ex * 0.15, t, -9, bsize=48, wmin=380, pmax=360, pad=0.05)
                K.tile(im, B, 800, 1270 + dy, 400, t, -9, bsize=44, wmin=320, pmax=300, pad=0.05)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
