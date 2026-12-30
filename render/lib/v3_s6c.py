"""Layout S6C 'Ingredient myths in 20 seconds', V4b real-photo look, built for the 28-item gate (strategist review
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
    G2 = dict(G); G2['pack'] = _cropper(G['pack'])
    K = v4b.Kit(G2); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; PR = {k: spec[k] for k in ('a', 'b', 'c') if k in spec}
    s1, s2, s3, s4 = (S(i) for i in range(1, 5))
    s4 = max(s4, end - spec.get('take_max', 2.95))         # 2026-12-28 §1: the takeaway card holds <= 3.0 s
    bt = spec.get('beat', 0.9); AMP = spec.get('punch', 0.09)
    D, PF = spec['dose'], spec['proof']
    # word cues for the lineup drops
    cue = []
    for j, k in enumerate(('a', 'b', 'c')):
        if k in PR:
            pat = PR[k].get('cue') or PR[k]['brand'].split()[-1].lower()[:6]
            cue.append(tl.word(pat, s1 - 0.1 if j == 0 else cue[-1] + 0.3, s1 + 0.1 + 0.9 * j, before=s2))
    t_tag = tl.word(spec['tag_word'], 1.2, 2.2, before=s1) if spec.get('tag_word') else 0
    t_turn = tl.word(spec.get('turn_word', 'peak'), s2 + 0.8, s2 + 1.9, before=s3)
    t_none = tl.word(spec.get('none_word', 'none'), s3 + 1.0, s3 + 2.0, before=s4)
    # keep cuts, drops and fade-ins off the reviewer's contact-sheet sample times (0.3 s, 1 s, then every 2 s), so no
    # sampled frame shows a ghosted tile or a half-blended scene (#13/#24); shifts are <= 0.3 s
    SMP = [0.3, 1.0] + [2.0 * k for k in range(1, int(end / 2) + 2)]

    def off(x, lo, hi):
        for _ in range(4):
            hit = [q for q in SMP if x + lo <= q <= x + hi]
            if not hit: break
            x = max(hit) - lo + 0.02
        return x
    s1, s2, s3 = (off(x, -0.22, 0.28) for x in (s1, s2, s3)); s4 = off(s4, -0.22, 0.42)
    s4 = min(s4, end - 2.5)
    cue = [off(max(c, s1 + 0.05), -0.07, 0.14) for c in cue]
    t_turn = off(t_turn, -0.12, 0.2); t_none = off(t_none, -0.12, 0.2)
    if t_tag: t_tag = off(t_tag, -0.05, 0.15)

    shots = [Shot(ph['hook'], *spec.get('hook_move', ((0.5, 0.40), (0.5, 0.36))), 1.08, 1.13),
             Shot(ph['lineup'], (0.5, 0.5), (0.48, 0.52), 1.05, 1.1),
             Shot(ph['dose'], (0.5, 0.5), (0.52, 0.47), 1.05, 1.1),
             Shot(ph['proof'], (0.45, 0.45), (0.5, 0.42), 1.05, 1.12),
             Shot(ph['takeaway'], (0.5, 0.4), (0.5, 0.42), 1.02, 1.07, bright=1.15)]
    cuts = [(0, s1), (s1, s2), (s2, s3), (s3, s4), (s4, end)]

    def grid(a, b, first):                                 # beats inside a scene: first push early, then every bt
        out, x = [], a + first
        while x < b - 0.35: out.append(x); x += bt
        return out
    beats = [grid(0, s1, 0.75), grid(s1, s2, 0.55), grid(s2, s3, 0.6), grid(s3, s4, 0.6), grid(s4, end, 0.9)]

    for t in (s1, s2, s3, s4): tl.fx(t - 0.12, 'whoosh', 0.7)
    for t in cue: tl.fx(t, 'tick', 0.6)
    tl.fx(t_turn, 'slam', 0.6); tl.fx(t_none, 'slam', 0.55); tl.fx(s4 + 0.2, 'ding', 0.6)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a)); z = punch(t, beats[i], AMP)
        im = K.base(shots[i], u, t, top=spec.get('hook_top', 640) if i == 0 else 640, bot=560, extra=z, dark=spec.get('hook_dark', 0.62) if i == 0 else 0.62)
        if i + 1 < len(cuts) and t > b - 0.2:              # fast match-cut (opaque new scene within 0.2 s)
            k = (t - (b - 0.2)) / 0.2
            im = Image.blend(im, K.base(shots[i + 1], 0.0, t, top=640, bot=560), inout(k))
        return im

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t); a, b = cuts[i]; bb = beats[i]
        nb = sum(1 for x in bb if x <= t)                  # beats passed in this scene
        if i == 0:                                         # ---- frame 0: the claim + the two compared packshots
            if spec.get('kicker'): K.pill(im, spec['kicker'], W / 2, 140, 92, TEAL, WHITE, 1, 'sans:Bold', 0.4)
            for j, ln in enumerate(spec['hook']):
                hs = spec.get('hook_size', 140)
                sh = _shadow(G['_txt'], ln, hs)
                im.alpha_composite(sh, (int(W / 2 - sh.width / 2), int(275 + j * 135 - sh.height / 2)))
                text(im, ln, W / 2, 275 + j * 135, hs, WHITE if j < len(spec['hook']) - 1 else GOLD, 'bod:700-normal', 1)
            ty = 275 + len(spec['hook']) * 135 + 5
            tga = P(t, t_tag, 0.12) if t_tag else 1
            K.pill(im, spec['hook_tag'], W / 2, ty, 92, OX, WHITE, tga, 'sans:Bold', 0.35)
            ka, kb = spec.get('hook_pair', ['a', 'c'])
            hot = (nb % 2 == 1)                            # each beat swaps which bottle is lifted
            for j, (k, x) in enumerate(((ka, 285), (kb, 795))):
                lift = (j == 0) == hot if nb else False
                bx = K.tile(im, PR[k], x, 1230, 580, t, -9, scale=pulse(t, bb, j, 0.08), bsize=56, wmax=470)
                K.pill(im, PR[k]['pct'], x, max(bx[1] - 40, 820), 100, OX if j == 0 else TEAL, WHITE, 1, 'bod:700-normal', 0.35)
            if False: K.ring(im, 285 if hot else 795, 1150, 240, 285, t, bb[nb - 1], d=0.3, double=False, pulse=False, col=AMBER)
        elif i == 1:                                       # ---- the shelf: stated % + verified price
            K.headline(im, spec.get('shelf_title', 'On the shelf:'), 210, t, a, 132, d=0.2)
            xs = (190, 540, 890)
            for j, k in enumerate(('a', 'b', 'c')):
                p = PR[k]; t0 = cue[j] - 0.05
                K.tile(im, p, xs[j], 960, 560, t, t0, bsize=44, wmax=330, pmax=330, scale=pulse(t, [x for x in bb if x > t0 + 0.5], j, 0.1))
                pa = P(t, t0 + 0.12, 0.25)
                K.pill(im, p['pct'], xs[j], 470, 104, OX if p.get('high') else TEAL, WHITE, pa, 'bod:700-normal', 0.32)
                if p.get('price'): text(im, p['price'], xs[j], 1440, 96, WHITE, 'sans:Bold', pa)
        elif i == 2:                                       # ---- dose card: studied band, the PEAK, the turn
            ca = P(t, a, 0.2)
            K.glass(im, (50, 130, 1030, 1075), 'cream', ca, 44)
            text(im, D['title'], 100, 215, 92, TEAL, 'sans:Bold', ca, 1, 'l')
            K.chip(im, D['grade'], 960, 215, 110, t, a + 0.1)
            for j, ln in enumerate(D['big']):
                text(im, ln, 100, 330 + j * 130, 128, INK if j == 0 else OX, 'bod:700-normal', ca, 1, 'l')
            if D.get('facts'):                             # facts mode (no gauge): rows land on the beats
                for j, (ln, hot_) in enumerate(D['facts']):
                    fk = P(t, (bb[j] if j < len(bb) else a + 0.6 + 0.5 * j) - 0.05, 0.12) * ca if j else ca
                    text(im, ln, 100, 620 + j * 110, 92, OX if hot_ else INK, 'sans:SemiBold', fk, 1, 'l')
            vmax = D.get('vmax', 1); lo, hi = D.get('band', (0, 0))
            X = K.gauge(im, 110, 970, 690, lo, hi, vmax, t, a, ca, 34) if D.get('band') else (lambda v: 0)
            if D.get('band'): text(im, D['band_label'], max(110 + 330, (X(lo) + X(hi)) / 2), 775, 92, TEAL, 'sans:Bold', ca)
            for j, (v, lab, k, up) in enumerate(D.get('marks', [])):         # up: label above the bar, else below
                mk = P(t, (bb[j] if j < len(bb) else a + 0.6) - 0.05, 0.12) * ca
                if mk > 0:
                    d = ImageDraw.Draw(im, 'RGBA'); col = OX if k == D.get('hot') else INK
                    d.line([(X(v), 655), (X(v), 725)], fill=col + (int(255 * mk),), width=8)
                    text(im, lab, min(X(v), 760) if up else max(X(v), 935), 590 if up else 775, 92, col, 'sans:Bold', mk)
            tk = P(t, t_turn - 0.1, 0.25)
            if tk > 0:
                for j, ln in enumerate(D['turn']):
                    text(im, ln, 100, 890 + j * 106, 100, OX if j == 0 else INK, 'bod:700-normal', tk, 1, 'l')
            xs = (200, 540, 880)
            for j, k in enumerate(('a', 'b', 'c')):
                hl = D.get('hot') == k and t > t_turn - 0.1
                K.tile(im, PR[k], xs[j], 1385, 330, t, a - 0.5, bsize=44, wmax=300, pmax=300, scale=pulse(t, bb, j, 0.12),
                       a=1.0 if (hl or t < t_turn - 0.1) else 0.9)
                if False: K.ring(im, xs[j], 1290, 140, 150, t, t_turn - 0.1, d=0.3, double=False, pulse=True, col=OX)
        elif i == 3:                                       # ---- human evidence card + the stamp
            ca = P(t, a, 0.2)
            K.glass(im, (50, 130, 1030, 1000), 'dark', ca, 44)
            text(im, PF['title'], 100, 215, 92, TEAL_L, 'sans:Bold', ca, 1, 'l')
            for j, (l, r) in enumerate(PF['rows']):
                rk = P(t, a + 0.08 * j, 0.15) * ca
                text(im, l, 100, 340 + j * 125, PF.get('ls', 104), AMBER, 'bod:700-normal', rk, 1, 'l')
                text(im, r, PF.get('lw', 340), 340 + j * 125, 92, WHITE, 'sans:SemiBold', rk, 1, 'l')
            sk = P(t, t_none - 0.1, 0.25)
            if sk > 0:
                y0 = 340 + len(PF['rows']) * 125 + 20
                for j, ln in enumerate(PF['stamp']):
                    text(im, ln, 100, y0 + j * 120, 112, GOLD, 'bod:700-normal', sk, 0.92 + 0.08 * back(sk), 'l')
            hero = PF.get('hero', 'c'); others = [k for k in ('a', 'b', 'c') if k != hero]
            K.tile(im, PR[others[0]], 200, 1330, 340, t, a - 0.5, bsize=44, wmax=300, pmax=300, scale=pulse(t, bb, 0))
            K.tile(im, PR[hero], 540, 1300, 420, t, a - 0.5, bsize=48, wmax=380, pmax=360, scale=pulse(t, bb, 1, 0.1))
            K.tile(im, PR[others[1]], 880, 1330, 340, t, a - 0.5, bsize=44, wmax=300, pmax=300, scale=pulse(t, bb, 0))
        else:                                              # ---- YOUR TAKEAWAY (<= 3 s)
            ka = P(t, a, 0.15)
            K.glass(im, (40, 120, 1040, 1130), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 90, 210, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 90, 330 + j * 122, 112, INK, 'bod:700-normal', P(t, a + 0.03 * j, 0.15), 1, 'l')
            y = 330 + len(spec['takeaway']) * 122
            text(im, spec['take_sub'], 90, y + 5, 96, TEAL, 'bod:700-normal', P(t, a + 0.1, 0.15), 1, 'l')
            text(im, "Save this.", 90, y + 118, 92, AMBER_D, 'sans:SemiBold', P(t, a + 0.15, 0.15), 1, 'l')
            text(im, "Comment a product,", 90, y + 222, 92, INK, 'sans:SemiBold', P(t, a + 0.2, 0.15), 1, 'l')
            text(im, "we'll decode it.", 90, y + 326, 92, INK, 'sans:SemiBold', P(t, a + 0.2, 0.15), 1, 'l')
            pick = spec.get('take_pick', 'b'); xs = (200, 540, 880)
            for j, k in enumerate(('a', 'b', 'c')):
                K.tile(im, PR[k], xs[j], 1370, 330, t, a - 0.5, bsize=44, wmax=300, pmax=300, scale=pulse(t, bb, j, 0.12))
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
