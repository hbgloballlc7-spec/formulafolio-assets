"""The Formula Folio V3 Short renderer (directive 2026-12-03): the real product is the star.

Real packshots captured from the retailer/brand page (render/products/<slug>/, see capture.py), six layouts
(A VS Duel, B Receipt, C Ingredient X-ray, D Fine-print zoom, E Tier list, F Price Guess), kinetic Bodoni/Inter type in the
cream/ink/amber palette, something moving every <=1.5 s, synthesized SFX (sfx.py), burned captions snapped to the
script. No stock photos; no AI clips.

  python v3.py --spec spec.json --voice narration.m4a --out short.mp4 [--sheet contact.jpg]

spec: {layout, sents:[...], products:{key: slug}, ...layout data}. Sentence starts come from the narration's word
timestamps (faster-whisper), so scene changes land on the words."""
import json, math, os, re, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import KIT, FONTS, bod, sans, clamp, ease
import sfx

W, H, FPS = 1080, 1920, 30
PRODUCTS = os.path.join(KIT, 'products')
CREAM = (245, 239, 228); INK = (17, 19, 21); PAPERW = (252, 250, 245)
AMBER = (230, 170, 98); AMBER_D = (168, 100, 26); OX = (166, 50, 44); TEAL = (31, 107, 100)
MUTED = (110, 112, 106); RULE = (214, 206, 190); WHITE = (255, 255, 252)
CAP_TOP = 1480          # captions live in 1480-1680; layout content stays above, footer below


def ease_back(x, s=1.7):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2


def P(t, t0, d=0.35): return ease(clamp((t - t0) / d))


# ------------------------------------------------------------------ products
@lru_cache(None)
def meta(slug): return json.load(open(os.path.join(PRODUCTS, slug, 'meta.json')))


@lru_cache(None)
def pack(slug, maxh=1500):
    """RGBA cut-out of the real packshot. Transparent PNGs are used as-is; on a plain light background the
    background is flood-filled away from the corners; a lifestyle photo (busy background) stays a rounded card."""
    im = Image.open(os.path.join(PRODUCTS, slug, 'packshot.png')).convert('RGBA')
    tr = meta(slug).get('trim')                    # [l, t, r, b] fractions: cut a retailer letterbox bar
    if tr: im = im.crop((int(im.width * tr[0]), int(im.height * tr[1]), int(im.width * (1 - tr[2])), int(im.height * (1 - tr[3]))))
    a = np.array(im)
    if meta(slug).get('card'):                     # real studio photo kept whole (its own background + shadow): rounded card
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=int(im.width * 0.045), fill=255)
        im.putalpha(m); out = im
    elif a[..., 3].min() < 250:                      # already transparent
        ac = meta(slug).get('alpha_cut')            # drop a baked-in soft shadow (semi-transparent grey)
        if ac: a[..., 3] = np.where(a[..., 3] < ac, 0, 255).astype(np.uint8); im = Image.fromarray(a)
        out = im
    else:
        import cv2
        rgb = np.ascontiguousarray(a[..., :3]); h, w = rgb.shape[:2]
        corners = [rgb[2, 2], rgb[2, w - 3], rgb[h - 3, 2], rgb[h - 3, w - 3]]
        if meta(slug).get('cut') == 'grabcut':      # white pack on white: GrabCut inside the non-white bbox
            nz = np.where((rgb < 245).any(2)); y0, y1, x0, x1 = nz[0].min(), nz[0].max(), nz[1].min(), nz[1].max()
            m = np.zeros((h, w), np.uint8); bgd = np.zeros((1, 65)); fgd = np.zeros((1, 65))
            cv2.grabCut(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), m, (max(0, x0 - 3), max(0, y0 - 3), x1 - x0 + 6, y1 - y0 + 6), bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
            fg = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(fg); fg = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
            cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); fill = np.zeros_like(fg); cv2.drawContours(fill, cnts, -1, 255, -1)
            a[..., 3] = cv2.GaussianBlur(cv2.erode(fill, np.ones((3, 3), np.uint8)), (5, 5), 0); out = Image.fromarray(a)
        elif min(int(c.min()) for c in corners) >= 225 and max(int(c.max()) - int(c.min()) for c in corners) < 24:
            mask = np.zeros((h + 2, w + 2), np.uint8)
            for (x, y) in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
                tol = meta(slug).get('bg_tol', 3); cv2.floodFill(rgb.copy(), mask, (x, y), (0, 0, 0), (tol,) * 3, (tol,) * 3, cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8) | 4)
            bg = mask[1:-1, 1:-1] > 0
            alpha = np.where(bg, 0, 255).astype(np.uint8)
            alpha = cv2.GaussianBlur(cv2.erode(alpha, np.ones((3, 3), np.uint8)), (5, 5), 0)
            a[..., 3] = alpha; out = Image.fromarray(a)
        else:                                       # lifestyle photo: rounded card
            m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=int(im.width * 0.05), fill=255)
            im.putalpha(m); out = im
    bb = out.getbbox(); out = out.crop(bb) if bb else out
    sd = meta(slug).get('shade')                   # [bottom, edges]: soft studio shading for a flat hand-cut packshot
    if sd:
        arr = np.array(out).astype(np.float32); hh, ww = arr.shape[:2]
        yy = np.linspace(0, 1, hh)[:, None]; xx = np.linspace(-1, 1, ww)[None, :]
        fct = 1 - sd[0] * np.clip((yy - 0.5) / 0.5, 0, 1) ** 1.4 - sd[1] * np.abs(xx) ** 3
        arr[..., :3] *= np.clip(fct, 0.25, 1)[..., None]; out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    if out.height > maxh: out = out.resize((int(out.width * maxh / out.height), maxh), Image.LANCZOS)
    return out


@lru_cache(256)
def _scaled(slug, h):
    p = pack(slug); return p.resize((max(1, int(p.width * h / p.height)), h), Image.BILINEAR)


@lru_cache(None)
def _shadow(slug, h):
    s = _scaled(slug, h); a = s.split()[3].point(lambda v: int(v * 0.55))
    sh = Image.new('RGBA', s.size, (0, 0, 0, 0)); sh.putalpha(a)
    pad = 60; big = Image.new('RGBA', (s.width + 2 * pad, s.height + 2 * pad), (0, 0, 0, 0)); big.paste(sh, (pad, pad))
    return big.filter(ImageFilter.GaussianBlur(26))


def place(im, slug, cx, cy, h, a=1.0, rot=0.0, shadow=True):
    """Paste the packshot centred at (cx, cy), height h (quantised to 4 px so the scale cache stays small)."""
    if a <= 0.01 or h < 8: return
    h = int(h) // 4 * 4
    s = _scaled(slug, h)
    if shadow:
        sh = _shadow(slug, h)
        if a < 1: sh = sh.copy(); sh.putalpha(sh.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(sh, (int(cx - sh.width / 2 + 10), int(cy - sh.height / 2 + 28))) if _inside(im, sh, cx, cy) else None
    if rot: s = s.rotate(rot, expand=True, resample=Image.BICUBIC)
    if a < 1: s = s.copy(); s.putalpha(s.split()[3].point(lambda v: int(v * a)))
    _paste(im, s, int(cx - s.width / 2), int(cy - s.height / 2))


def _inside(im, s, cx, cy): return True


def fh(slug, maxw, maxh):
    """height that fits the packshot inside maxw x maxh"""
    p = pack(slug); return min(maxh, maxw * p.height / p.width)


def _paste(im, s, x, y):
    """alpha_composite that tolerates off-canvas positions."""
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(im.width, x + s.width), min(im.height, y + s.height)
    if x1 <= x0 or y1 <= y0: return
    im.alpha_composite(s.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))


@lru_cache(None)
def listing_crop(slug, box, w):
    """crop (in the 2x listing screenshot's pixels) of the real retailer page, scaled to width w, rounded corners."""
    im = Image.open(os.path.join(PRODUCTS, slug, 'listing.png')).convert('RGBA').crop(box)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=22, fill=255)
    im.putalpha(m); return im


# ------------------------------------------------------------------ type
@lru_cache(512)
def _txt(s, font_key, size, color, stroke=0):
    f = bod(size, font_key[4:]) if font_key.startswith('bod:') else sans(size, font_key[5:])
    bb = f.getbbox(s, stroke_width=stroke); pad = 8 + stroke
    im = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), s, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=INK + (255,) if stroke else None)
    return im


def text(im, s, cx, cy, size, color=INK, font='bod:700-normal', a=1.0, scale=1.0, anchor='c', rot=0, stroke=0):
    """Kinetic-friendly text: rendered once, scaled/rotated/faded per frame. anchor c | l | r (x), y is the centre."""
    if a <= 0.01 or not s: return 0
    t = _txt(s, font, size, color, stroke)
    if scale != 1: t = t.resize((max(1, int(t.width * scale)), max(1, int(t.height * scale))), Image.BILINEAR)
    if rot: t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    if a < 1: t = t.copy(); t.putalpha(t.split()[3].point(lambda v: int(v * a)))
    x = cx - t.width / 2 if anchor == 'c' else (cx if anchor == 'l' else cx - t.width)
    _paste(im, t, int(x), int(cy - t.height / 2))
    return t.width


def fit(s, size, maxw, font='bod:700-normal'):
    f = (lambda z: bod(z, font[4:])) if font.startswith('bod:') else (lambda z: sans(z, font[5:]))
    while size > 20 and f(size).getlength(s) > maxw: size -= 2
    return size


def slam(im, s, cx, cy, size, color, t, t0, font='bod:700-normal', rot=0, stroke=0):
    """scale 1.7 -> 1 with overshoot, fade in over 0.22 s"""
    if t < t0: return
    p = clamp((t - t0) / 0.24)
    text(im, s, cx, cy, size, color, font, a=min(1, p * 1.6), scale=1.7 - 0.7 * ease_back(p), rot=rot, stroke=stroke)


def rise(im, s, cx, cy, size, color, t, t0, font='bod:700-normal', anchor='c', d=0.35):
    if t < t0: return
    p = P(t, t0, d); text(im, s, cx, cy + 40 * (1 - p), size, color, font, a=p, anchor=anchor)


def sticker(im, s, cx, cy, size, t, t0, bg=OX, fg=WHITE, rot=-7, s0=1.8):
    """price tag that slams in: rounded pill, rotated"""
    if t < t0: return
    p = clamp((t - t0) / 0.24); sc = s0 - (s0 - 1) * ease_back(p)
    while size > 40 and bod(size, '700-normal').getlength(s) + size > 1000: size -= 2
    f = bod(size, '700-normal'); w = int(f.getlength(s)) + size; h = int(size * 1.45)
    cx = min(max(cx, w / 2 + 30), W - w / 2 - 30)
    tag = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
    d.rounded_rectangle((10, 10, w + 10, h + 10), radius=h // 2, fill=bg + (255,))
    d.text((w / 2 + 10, h / 2 + 10), s, font=f, fill=fg + (255,), anchor='mm')
    tag = tag.resize((max(1, int(tag.width * sc)), max(1, int(tag.height * sc))), Image.BILINEAR).rotate(rot, expand=True, resample=Image.BICUBIC)
    if p < 1: tag.putalpha(tag.split()[3].point(lambda v: int(v * min(1, p * 1.6))))
    _paste(im, tag, int(cx - tag.width / 2), int(cy - tag.height / 2))


def stamp(im, s, cx, cy, size, t, t0, color=OX, rot=-6):
    if t < t0: return
    p = clamp((t - t0) / 0.3); sc = 1.9 - 0.9 * ease(p)
    while size > 40 and bod(size, '700-normal').getlength(s) + 90 > 960: size -= 2
    f = bod(size, '700-normal'); bb = f.getbbox(s); w, h = bb[2] - bb[0] + 70, bb[3] - bb[1] + 60
    st = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    d.rounded_rectangle((8, 8, w + 8, h + 8), radius=16, outline=color + (255,), width=9, fill=CREAM + (235,))
    d.text((w / 2 + 8, h / 2 + 8), s, font=f, fill=color + (255,), anchor='mm')
    st = st.resize((int(st.width * sc), int(st.height * sc)), Image.BILINEAR).rotate(rot, expand=True, resample=Image.BICUBIC)
    st.putalpha(st.split()[3].point(lambda v: int(v * min(1, p * 2))))
    _paste(im, st, int(cx - st.width / 2), int(cy - st.height / 2))


def counter(t, t0, d, v0, v1): return v0 + (v1 - v0) * ease(clamp((t - t0) / d))


def ring(im, box, t, t0, color=AMBER, width=10, d=0.45):
    """hand-drawn style circle that draws itself around box"""
    if t < t0: return
    p = clamp((t - t0) / d); x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 26, (y1 - y0) / 2 + 22
    n = int(80 * p) + 2; pts = []
    for i in range(n):
        th = -2.2 + 2 * math.pi * 1.08 * i / 80
        wob = 1 + 0.03 * math.sin(i * 0.7)
        pts.append((cx + rx * wob * math.cos(th), cy + ry * wob * math.sin(th)))
    ImageDraw.Draw(im).line(pts, fill=color + (255,), width=width, joint='curve')


def marker(im, box, t, t0, color=AMBER, d=0.4, alpha=110):
    """highlighter sweep left -> right"""
    if t < t0: return
    p = ease(clamp((t - t0) / d)); x0, y0, x1, y1 = box
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((x0 - 10, y0, x0 - 10 + (x1 - x0 + 20) * p, y1), radius=10, fill=color + (alpha,))
    im.alpha_composite(ov)


# ------------------------------------------------------------------ backgrounds
@lru_cache(None)
def _glow(r=900, col=AMBER):
    g = np.linspace(-1, 1, r); xx, yy = np.meshgrid(g, g); d = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2), 0, 1) ** 2.2
    a = (d * 110).astype(np.uint8); im = Image.new('RGBA', (r, r), col + (0,)); im.putalpha(Image.fromarray(a)); return im


@lru_cache(None)
def _grain():
    rng = np.random.default_rng(3); n = (rng.standard_normal((H + 64, W + 64)) * 7).astype(np.int16); return n


def bg(t, dark=True):
    base = np.empty((H, W, 3), np.int16); base[:] = INK if dark else CREAM
    k = int(t * 2) % 8 * 8; g = _grain()[k:k + H, k:k + W] // 2
    base += g[..., None] if dark else (g[..., None] // 2)
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    gl = _glow(1100, AMBER if dark else (255, 255, 255))
    _paste(im, gl, int(W / 2 - 550 + 260 * math.sin(t * 0.5)), int(620 - 550 + 200 * math.cos(t * 0.37)))
    return im


def footer(im, credit, dark=False):
    col = (150, 150, 144) if dark else MUTED
    text(im, credit, W / 2, H - 120, fit(credit, 34, 1020, 'sans:Medium'), col, 'sans:Medium')
    text(im, "Education, not medical advice · AI narration (Deanne)", W / 2, H - 70, 32, col, 'sans:Regular')


def tile_label(im, s, cx, cy, size, color=INK, font='sans:Bold', a=1.0):
    """V4b §10 brand plate under a packshot tile: BRAND (Inter Bold caps, >= 44 px, >= 60 px on hero/verdict tiles) and the
    product name (<= 30 px). The size audit checks these against the §10 rule instead of the 64 px glyph floor."""
    return text(im, s, cx, cy, size, color, font, a)


def brandbar(im, dark):
    """brand lives in the end card + footer; content frames stay clean (reviewer: small kicker text)"""
    return


# ------------------------------------------------------------------ timeline helpers
class TL:
    """sentence starts S, word times, voice end; SFX events collected while building"""
    def __init__(self, S, words, end):
        self.S, self.words, self.end = S, words, end; self.ev = []
        self.cap_at = {}        # caption chunk text -> start time: a layout pins a caption switch to its card cut (#14, Dec 30)

    def s(self, i): return self.S[i] if i < len(self.S) else self.end

    def word(self, pat, after=0.0, default=None, before=1e9):
        for w in self.words:
            if after - 0.05 <= w[0] < before and re.search(pat, w[2], re.I): return w[0]
        return default if default is not None else after

    def fx(self, t, kind, g=1.0): self.ev.append((max(0, t), kind, g)); return t


# ============================================================ layout A: VS duel
def layout_A(spec, tl):
    if spec.get('variant') == 'A3': return layout_A3(spec, tl)
    if spec.get('variant') == 'A4': return layout_A4(spec, tl)
    if spec.get('variant') == 'A5':                  # Dec 20: 'line two' (kit/lib/v3_a5.py)
        from v3_a5 import layout_A5; return layout_A5(spec, tl, globals())
    if spec.get('variant') == 'A6':                  # Dec 24: 'water line' (kit/lib/v3_a6.py)
        from v3_a6 import layout_A6; return layout_A6(spec, tl, globals())
    if spec.get('variant') == 'A7':                  # Dec 26: 'flip the jars' (A1 grammar rebuilt, kit/lib/v3_a7.py)
        from v3_a7 import layout_A7; return layout_A7(spec, tl, globals())
    if spec.get('variant') == 'A8':                  # Dec 28: 'double strand' (A grammar, DNA-ladder lists, kit/lib/v3_a8.py)
        from v3_a8 import layout_A8; return layout_A8(spec, tl, globals())
    L, R = spec['left'], spec['right']; S = tl.s; end = tl.end
    # SFX plan
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.35, 'pop', 0.7); _tn = tl.word(r'^nivea', 0.3, 1.3, before=S(1)); tl.fx(_tn, 'slam', 0.8); tl.fx(_tn + 0.9, 'pop', 0.8)
    tl.fx(S(1) - 0.05, 'whoosh'); tl.fx(S(1) + 0.9, 'slam', 0.8)
    tl.fx(S(2) - 0.05, 'whoosh'); tl.fx(S(2) + 1.0, 'slam', 0.8); tl.fx(S(1) + 1.7, 'pop', 0.6); tl.fx(S(2) + 1.7, 'pop', 0.6); tl.fx(S(2) + 2.3, 'slam', 0.6)
    tl.fx(S(3) - 0.05, 'whoosh'); tl.fx(S(3) + 0.25, 'tick'); tl.fx(S(3) + 0.6, 'tick'); tl.fx(S(3) + 1.6, 'slam', 0.7)
    tl.fx(S(4) - 0.05, 'whoosh')
    rows = spec['rows']                         # [[left, right], ...] row 0 = the different first ingredient
    lt = [S(4) + 0.5] + [S(5) + (S(6) - S(5)) * (0.3 + 0.2 * k) for k in range(len(rows) - 1)]
    rt = [S(4) + 0.5] + [S(6) + (S(7) - S(6)) * (0.3 + 0.2 * k) for k in range(len(rows) - 1)]
    for x in lt[1:] + rt[1:]: tl.fx(x, 'tick', 0.8)
    tl.fx(S(7) + 0.1, 'slam', 0.9); tl.fx(S(8) - 0.05, 'whoosh'); tl.fx(S(8) + 0.8, 'slam', 0.7)
    tl.fx(S(9) - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)

    def cards(t):
        """PDRN-style section: flip, one full-frame card per product (position on its own label), the split, the
        research card. spec.cards: [{s, side: L|R, kicker, big, sub, chip}], spec.split {s, l, r, stamp}, spec.research {s, title, lines, cite}"""
        if t < S(5):                                   # flip: both bottles squash-turn
            t0 = S(4); im = bg(t, False); p = clamp((t - t0) / 0.6); sq = abs(math.cos(p * math.pi))
            for k, P_ in enumerate((L, R)):
                s_ = _scaled(P_['slug'], int(fh(P_['slug'], 420, 760)) // 4 * 4)
                s_ = s_.resize((max(1, int(s_.width * max(0.08, sq))), s_.height), Image.BILINEAR)
                _paste(im, s_, int(290 + k * 500 - s_.width / 2), int(820 - s_.height / 2))
            slam(im, spec.get('flip_title', 'FLIP THE JARS'), W / 2, 200, 100, INK, t, t0)
            footer(im, spec['credit'], False); return im
        for c in spec['cards']:
            if S(c['s']) <= t < S(c['s'] + 1):
                t0 = S(c['s']); P_ = L if c['side'] == 'L' else R; im = bg(t, True); lt_ = t - t0
                place(im, P_['slug'], 290, 820, fh(P_['slug'], 480, 1000) * (1 + 0.04 * lt_))
                text(im, P_['brand'], W / 2, 150, fit(P_['brand'], 120, 1000), WHITE)
                rise(im, c['kicker'], 790, 470, fit(c['kicker'], 72, 540, 'sans:Bold'), AMBER, t, t0 + 0.1, 'sans:Bold')
                slam(im, c['big'], 790, 700, 260, OX if c['side'] == 'L' else TEAL, t, t0 + 0.25)
                rise(im, c['sub'], 790, 900, 84, WHITE, t, t0 + 0.5, 'sans:Bold')
                sticker(im, c['chip'], 790, 1180, 72, t, t0 + 1.1, AMBER_D, rot=-4)
                footer(im, spec['credit'], True); return im
        sp_ = spec['split']
        if S(sp_['s']) <= t < S(sp_['s'] + 1):
            t0 = S(sp_['s']); im = bg(t, False)
            for k, (P_, v) in enumerate(((L, sp_['l']), (R, sp_['r']))):
                place(im, P_['slug'], 290 + k * 500, 640, fh(P_['slug'], 420, 640))
                slam(im, v, 290 + k * 500, 1080, 150, OX if k == 0 else TEAL, t, t0 + 0.15 + 0.35 * k)
            text(im, sp_['label'], W / 2, 220, 72, INK, 'sans:Bold')
            stamp(im, sp_['stamp'], W / 2, 1320, 80, t, t0 + 1.0, OX, rot=-4)
            footer(im, spec['credit'], False); return im
        rs = spec['research']; t0 = S(rs['s']); im = bg(t, True)
        slam(im, rs['title'], W / 2, 220, 100, AMBER, t, t0)
        y = 480
        for k, ln in enumerate(rs['lines']):
            rise(im, ln, W / 2, y, fit(ln, 84, 1000, 'sans:Bold'), WHITE, t, t0 + 0.4 + 0.5 * k, 'sans:Bold'); y += 120
        ImageDraw.Draw(im).rounded_rectangle((80, y + 40, W - 80, y + 260), radius=26, fill=PAPERW + (int(255 * P(t, t0 + 1.4, 0.2)),))
        for k, ln in enumerate(rs['cite']):
            text(im, ln, W / 2, y + 100 + k * 84, fit(ln, 64, 860, 'sans:SemiBold'), INK, 'sans:SemiBold', a=P(t, t0 + 1.4, 0.2))
        footer(im, spec['credit'], True); return im

    def f(t):
        if t < S(1):                                     # ---- cold open: both brands + prices from frame 0, a beat every ~1 s
            im = bg(t, True); z = 1 + 0.05 * t
            tn = tl.word(r'^nivea', 0.3, 1.3, before=S(1))               # when "Nivea" is spoken the camera punches to Nivea
            pn = ease(clamp((t - tn) / 0.3))
            hL = fh(L['slug'], 420, 520) * z * (1 + 0.04 * (1 - P(t, 0, 0.3)))
            hR = fh(R['slug'], 420, 520) * z * (1 + 0.12 * pn)
            place(im, L['slug'], 280, 830, hL * (1 - 0.1 * pn), rot=2)
            place(im, R['slug'], 790, 830, hR, rot=-2)
            text(im, L['brand'], W / 2, 250, fit(L['brand'], 190, 1000), WHITE, scale=1 + 0.06 * (1 - P(t, 0, 0.3)), a=1 - 0.3 * pn)
            sticker(im, L['price'], W / 2, 410, 92, t, -1, OX)
            text(im, R['brand'], W / 2, 1270, fit(R['brand'], 190, 1000), WHITE, scale=(1 + 0.12 * (1 - P(t, tn, 0.3))) if t >= tn else 1)
            sticker(im, R['price'], W / 2, 1420, 92 if t < tn else 104, t, -1 if t < tn else tn, TEAL, rot=6)
            if t >= 0.35: ImageDraw.Draw(im).ellipse((W / 2 - 78, 752, W / 2 + 78, 908), fill=INK + (255,), outline=AMBER + (255,), width=5)
            slam(im, 'vs', W / 2, 822, 120, AMBER, t, 0.35, 'bod:600-italic')
            if t > tn + 0.9: stamp(im, spec.get('cold_stamp', 'SAME BASE?'), W / 2, 1110, 76, t, tn + 0.9, AMBER, rot=-5)
            footer(im, spec['credit'], True); return im
        if t < S(3):                                     # ---- hero, one product each
            k = 0 if t < S(2) else 1; P_ = L if k == 0 else R; t0 = S(1) if k == 0 else S(2)
            im = bg(t, False); brandbar(im, False); lt_ = t - t0; side = -1 if k == 0 else 1
            x = W / 2 + side * 700 * (1 - ease(clamp(lt_ / 0.4)))
            place(im, P_['slug'], x, 790, fh(P_['slug'], 860, 680) * (1 + 0.05 * lt_))
            nm_ = P_.get('short_name', P_['name']).upper(); rise(im, nm_, W / 2, 200, fit(nm_, 72, 1000, 'sans:Bold'), INK, t, t0 + 0.1, 'sans:Bold')
            text(im, P_['size'], W / 2, 310, 110, INK, a=P(t, t0 + 0.15))
            sw = bod(110, '700-normal').getlength(P_['size'])
            ring(im, (W / 2 - sw / 2, 250, W / 2 + sw / 2, 370), t, t0 + 1.7, AMBER_D, 9)
            if P_.get('note'): sticker(im, P_['note'], W / 2 - side * 230, 1360, 72, t, t0 + 2.3, INK, rot=4 * side)
            sticker(im, P_['price_full'], W / 2 + side * 250, 1260, 120, t, t0 + 0.9, OX if k == 0 else TEAL, rot=-7 * side)
            if P_.get('proof') and spec.get('show_proof'):
                pr = listing_crop(P_['slug'], tuple(P_['proof']), 720); a = P(t, t0 + 1.3, 0.3)
                if a > 0: _paste(im, pr, int(W / 2 - pr.width / 2), int(1270 + 60 * (1 - a)))
            footer(im, P_['credit_hero'], False); return im
        if t < S(4):                                     # ---- per-ounce bar race
            t0 = S(3); im = bg(t, True); brandbar(im, True)
            rise(im, spec.get('per_title', 'PRICE PER OUNCE'), W / 2, 240, 72, AMBER, t, t0, 'sans:Bold')
            mx = L['per']
            for k, P_ in enumerate((L, R)):
                y = 560 + k * 420; ts = t0 + 0.05 + 0.12 * k
                place(im, P_['slug'], 150, y, fh(P_['slug'], 230, 230), a=P(t, ts - 0.1, 0.2))
                text(im, P_['brand'], 300, y - 95, 64, WHITE, anchor='l', a=P(t, ts - 0.1, 0.2))
                frac = counter(t, ts, 0.3, 0, P_['per'] / mx); wbar = max(10, 720 * frac)
                ImageDraw.Draw(im).rounded_rectangle((300, y - 30, 300 + wbar, y + 50), radius=36, fill=(OX if k == 0 else TEAL) + (255,))
                text(im, P_['per_fmt'].format(counter(t, ts, 0.3, 0, P_['per'])), 300, y + 130, 96, AMBER, anchor='l', a=P(t, ts, 0.2))
            stamp(im, spec['ratio'], W / 2, 1330, 110, t, t0 + 1.6, AMBER, rot=-5)
            footer(im, spec['credit'], True); return im
        if spec.get('mode') == 'cards' and S(4) <= t < S(9):
            return cards(t)
        if t < S(8):                                     # ---- flip the jars: jars full colour on top, table on a solid panel
            t0 = S(4); im = bg(t, True)
            evts = sorted([x for k in range(len(rows)) for x in (lt[k], rt[k]) if t >= x]); step = len(evts); last = evts[-1] if evts else None
            for k_, P_ in enumerate((L, R)):
                place(im, P_['slug'], 270 + k_ * 540, 400, fh(P_['slug'], 400, 330) * (1 + 0.025 * step + (0.06 * (1 - P(t, last, 0.3)) if last else 0)))
            slam(im, spec.get('flip_title', 'FLIP THE JARS'), W / 2, 120, 96, WHITE, t, t0)
            text(im, L['brand'], 270, 620, fit(L['brand'], 72, 420), AMBER); text(im, R['brand'], 810, 620, fit(R['brand'], 72, 420), AMBER)
            d = ImageDraw.Draw(im); d.rounded_rectangle((30, 690, W - 30, 1460), radius=28, fill=(30, 33, 36, 255))
            for k, row in enumerate(rows):
                if isinstance(row, dict): lv, rv, num, same, eq = row['l'], row['r'], row.get('n', f"#{k + 1}"), row.get('hl', False), row.get('eq', False)
                else: (lv, rv), num, same, eq = row, f"#{k + 1}", k > 0, k > 0
                y = 780 + k * 165
                if t >= min(lt[k], rt[k]) - 0.05: text(im, num, W / 2, y, 64, (200, 196, 186), 'sans:Bold', a=P(t, min(lt[k], rt[k])))
                for side, v, ts in ((-1, lv, lt[k]), (1, rv, rt[k])):
                    if t < ts: continue
                    cx = W / 2 + side * 285; is_cur = last is not None and abs(ts - last) < 1e-6 and t < S(7)
                    first = k == 0 and not isinstance(row, dict)
                    hl = (same and t >= S(7)) or first
                    fill = (246, 224, 192) if not first else (252, 250, 245)
                    sc = (1 + 0.15 * (1 - P(t, ts, 0.3))) if is_cur else 1
                    x = cx + side * 260 * (1 - ease(clamp((t - ts) / 0.25)))
                    d.rounded_rectangle((x - 205 * sc, y - 62 * sc, x + 205 * sc, y + 62 * sc), radius=22,
                                        fill=(AMBER if hl and not first else fill) + (255,), outline=(OX if first else INK) + (255,), width=5 if first else 2)
                    text(im, v, x, y, fit(v, 72, 380, 'sans:Bold'), OX if first else INK, 'sans:Bold', scale=sc)
                if eq and t >= S(7):
                    p = clamp((t - S(7) - 0.1 * k) / 0.3)
                    if p > 0: text(im, '=', W / 2, y + 2, 96, AMBER, 'bod:700-normal', a=p, scale=1.4 - 0.4 * p)
            if t >= S(7): stamp(im, spec['same_stamp'], W / 2, 1405, 72, t, S(7) + 0.1, OX, rot=-3)
            footer(im, spec['credit'], True); return im
        if t < S(9):                                     # ---- what the money buys
            t0 = S(8); im = bg(t, True); brandbar(im, True)
            place(im, L['slug'], W / 2, 800, fh(L['slug'], 900, 760) * (1 + 0.08 * (t - t0)))
            rise(im, spec['buys_kicker'], W / 2, 260, 72, AMBER, t, t0, 'sans:Bold')
            sticker(im, spec['buys'], W / 2, 1330, 92, t, t0 + 0.8, OX, rot=-4)
            footer(im, spec['credit'], True); return im
        t0 = S(9); im = bg(t, False); brandbar(im, False)        # ---- question
        pk = int(max(0, t - t0 - 0.6) / 0.7) % 2
        place(im, L['slug'], 290, 1060, fh(L['slug'], 480, 600) * (1.08 if pk == 0 else 0.94))
        place(im, R['slug'], 780, 1060, fh(R['slug'], 440, 600) * (1.08 if pk == 1 else 0.94))
        words = spec['question'].split(); n = len(words)
        lines = _wrap_words(words, 118, 960)
        y = 280; i = 0
        for ln in lines:
            text(im, ' '.join(ln), W / 2, y, 118, INK, a=min(1, max(0, (t - t0 - 0.12 * i) / 0.2))) ; y += 140; i += len(ln)
        rise(im, 'Tell me in the comments ↓', W / 2, 1380, 76, OX, t, t0 + 1.0, 'sans:Bold')
        footer(im, spec['credit'], False); return im
    return f



# ============================================================ layout A, variant A3: 'No. 1 match' (light, gauges)
def layout_A3(spec, tl):
    """A3 'No. 1 match' (VS family, cream). Cold open: both studio cards + both brand/price stickers + the stake from
    frame 0; punch-in on A at its price, a label close-up, hard cut to B at its name, side by side on B's price.
    Act 1: the shared label line 1 as a full-width banner, connectors drawn from both cards, 'No. 1' check pills.
    Act 2: two fill gauges, each brand's own stated % (number shown only once the fill settles), 'BRAND SAYS' tags.
    Act 3: B's whole label as a list, the shared rows teal, B's extra row amber on its spoken word.
    Act 4: per-ml bars (values only once settled) + ratio stamp. End: save card (both cards, per-ml pills, line 1,
    the stated %s, caveat, alternating highlight); the last 0.5 s returns to frame 0 so a replay loops.
    spec: stake [l1, l2], a/b {slug, brand, price, size, per, per_txt, pct, pct_txt, pct_word, says}, line1 [l1, l2],
    b_rows [{name, hl: teal|amber|None, word?}], s_line, s_ga, s_gb, s_extra, s_per, q_s, question 'l1|l2', ratio,
    caveat [..], credit, price_a_word, b_word, price_b_word, line1_word, per_a_word, per_b_word, extra_title, alias"""
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; t_q = S(spec['q_s'])
    t_ap = tl.word(spec.get('price_a_word', r'^\$?99|^ninety'), 0.2, 0.7, before=S(1))
    t_bw = tl.word(spec.get('b_word', r'^cos|^c\b|^kos'), t_ap + 0.25, t_ap + 0.7, before=S(1))
    t_pb = max(t_bw + 0.45, tl.word(spec.get('price_b_word', r'^\$?24|^twenty'), t_bw + 0.2, t_bw + 0.7, before=S(1)))
    s1, s2, s3, s4, s5 = (S(spec[k]) for k in ('s_line', 's_ga', 's_gb', 's_extra', 's_per'))
    t_l1 = max(s1 + 0.45, tl.word(spec.get('line1_word', r'^gala|^galac'), s1 + 0.2, s1 + 1.0, before=s2) - 0.05)
    t_con = t_l1 + 0.55; t_chk = (t_con + 0.45, t_con + 0.75); t_alias = min(s2 - 0.45, t_chk[1] + 0.6)
    t_fa = s2 + 0.15; t_fb = s3 + 0.15; FILL = 0.8
    t_na = max(t_fa + FILL + 0.05, tl.word(A.get('pct_word', r'^90|^ninety'), s2, t_fa + FILL + 0.05, before=s3))
    t_nb = max(t_fb + FILL + 0.05, tl.word(B.get('pct_word', r'^95|^ninety'), s3, t_fb + FILL + 0.05, before=s4))
    rows = spec['b_rows']; nr = len(rows)
    t_rows = [s4 + 0.15 + 0.06 * k for k in range(nr)]
    ex = [k for k, r in enumerate(rows) if r.get('hl') == 'amber']
    t_ex = {k: max(s4 + 0.5, tl.word(rows[k].get('word', r'^niac'), s4, s4 + 1.0, before=s5) - 0.05) for k in ex}
    t_sh = max(list(t_ex.values()) + [s4 + 0.5]) + 0.55
    t_pa = tl.word(spec.get('per_a_word', r'^dollar|^\$?1|^one'), s5 + 0.2, s5 + 0.9, before=t_q)
    t_pbw = tl.word(spec.get('per_b_word', r'^24|^twenty|^\$?0?\.24'), t_pa + 0.4, t_pa + 1.1, before=t_q + 0.3)
    loop_t = end - 0.5
    tl.fx(0.0, 'slam', 0.9); tl.fx(t_ap, 'pop', 0.7); tl.fx((t_ap + t_bw) / 2, 'whoosh', 0.6); tl.fx(t_bw, 'slam', 0.8); tl.fx(t_pb, 'slam', 0.9)
    tl.fx(s1 - 0.05, 'whoosh'); tl.fx(t_l1, 'slam', 0.8); tl.fx(t_con, 'whoosh', 0.5); tl.fx(t_chk[0], 'pop', 0.8); tl.fx(t_chk[1], 'pop', 0.8); tl.fx(t_alias, 'pop', 0.6)
    tl.fx(s2 - 0.05, 'whoosh')
    for j in range(6): tl.fx(t_fa + FILL * j / 6, 'tick', 0.4); tl.fx(t_fb + FILL * j / 6, 'tick', 0.4)
    tl.fx(t_na, 'slam', 0.8); tl.fx(t_nb, 'slam', 0.8); tl.fx(s4 - 0.05, 'whoosh')
    for x in t_rows: tl.fx(x, 'print', 0.5)
    for k in ex: tl.fx(t_ex[k], 'pop', 0.9)
    tl.fx(t_sh, 'slam', 0.7); tl.fx(s5 - 0.05, 'whoosh'); tl.fx(t_pa, 'pop', 0.8); tl.fx(t_pbw, 'pop', 0.8)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 0.3, 'slam', 0.9); tl.fx(loop_t, 'whoosh', 0.6)
    CA, CB = OX, TEAL

    def tags(im, t, ya, yb, xa, xb, size=84, t0=-1):
        sticker(im, f"{A['brand']} {A['price']}", xa, ya, size, t, t0, CA, rot=-4)
        sticker(im, f"{B['brand']} {B['price']}", xb, yb, size, t, t0, CB, rot=4)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap - 0.05 else 4 if t < t_bw else 2 if t < t_pb else 3)
        t_mid = (t_ap + t_bw) / 2
        text(im, spec['stake'][0], W / 2, 140, fit(spec['stake'][0], 150, 1000), INK)
        if shot == 1:                                   # frame 0: A tall left, B right, both brand+price tags
            z = 1 + 0.05 * t
            place(im, B['slug'], 790, 860, fh(B['slug'], 420, 700) * z, rot=3)
            place(im, A['slug'], 300, 830, fh(A['slug'], 440, 880) * z, rot=-2)
            tags(im, t, 1290, 1410, 300, 790)
        elif shot == 4 and t < t_mid:                   # punch-in on A as its price is spoken
            lt_ = t - t_ap
            place(im, A['slug'], W / 2, 860, fh(A['slug'], 640, 1020) * (1.0 + 0.07 * lt_), rot=-1)
            sticker(im, f"{A['brand']} {A['price']} · {A['size']}", W / 2, 1420, 92, t, t_ap - 0.05, CA, rot=-4)
        elif shot == 4:                                 # label close-up of A
            lt_ = t - t_mid
            place(im, A['slug'], W / 2, 1060, fh(A['slug'], 1500, 1900) * (1.0 + 0.05 * lt_), rot=2, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 300), fill=CREAM + (235,))
            text(im, spec['stake'][0], W / 2, 140, fit(spec['stake'][0], 150, 1000), INK)
            stamp(im, spec.get('cold_close', 'LINE 1?'), W / 2, 1420, 100, t, t_mid, OX, rot=-4)
        elif shot == 2:                                 # hard cut: B alone, big
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 860, fh(B['slug'], 640, 1000) * (1.03 + 0.05 * lt_), rot=1)
            sticker(im, f"{B['brand']} {B['price']} · {B['size']}", W / 2, 1420, 92, t, t_bw, CB, rot=4)
        else:                                           # side by side + the stake stamp
            lt_ = t - t_pb
            for k, pr in enumerate((A, B)):
                place(im, pr['slug'], 285 + 510 * k, 820, fh(pr['slug'], 440, 800) * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
            tags(im, t, 1290, 1410, 285, 795, 84, t_pb)
        if shot in (1, 2) or (shot == 4 and t < t_mid):
            text(im, spec['stake'][1], W / 2, 290, fit(spec['stake'][1], 96, 1000, 'sans:Bold'), OX, 'sans:Bold')
        elif shot == 3: stamp(im, spec['stake'][1], W / 2, 300, 96, t, t_pb + 0.15, OX, rot=-3)

    def act_line(im, t):
        """line 1 of both labels: banner + connectors + No. 1 checks"""
        slam(im, spec.get('line_title', 'LINE 1 ON BOTH LABELS'), W / 2, 110, fit(spec.get('line_title', 'LINE 1 ON BOTH LABELS'), 84, 1000, 'sans:Bold'), INK, t, s1 + 0.05, 'sans:Bold')
        ys = 540; lt_ = t - s1; t_tag = s1 + 0.55
        for k, pr in enumerate((A, B)):
            sl = ease(clamp((t - s1 - 0.08 * k) / 0.35)); x = 270 + 540 * k + (-1 if k == 0 else 1) * 400 * (1 - sl)
            hz = 1 + 0.07 * (1 - P(t, t_tag + 0.15 * k, 0.3)) if t >= t_tag + 0.15 * k else 1
            place(im, pr['slug'], x, ys, fh(pr['slug'], 360, 600) * (1 + 0.03 * lt_) * hz, rot=(-2 if k == 0 else 2))
            if t_tag + 0.15 * k <= t < t_l1: sticker(im, f"{pr['brand']} LINE 1", 270 + 540 * k, 880, 64, t, t_tag + 0.15 * k, CA if k == 0 else CB, rot=(-4 if k == 0 else 4))
        d = ImageDraw.Draw(im); by0, by1 = 960, 1240
        if t >= t_con:
            p = ease(clamp((t - t_con) / 0.4))
            for k in range(2):
                x0 = 270 + 540 * k; y0 = ys + 300; x1 = W / 2 + (-260 if k == 0 else 260); y1 = by0
                d.line([(x0, y0), (x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)], fill=(CA if k == 0 else CB) + (255,), width=10)
        if t >= t_l1:
            p = P(t, t_l1, 0.3); sc = 1 + 0.12 * (1 - p)
            d.rounded_rectangle((40, by0, W - 40, by1), radius=28, fill=PAPERW + (255,), outline=INK + (255,), width=5)
            _pill(im, 'No. 1', 160, by0, 64, INK, a=p)
            for j, ln in enumerate(spec['line1']):
                text(im, ln, W / 2, by0 + 95 + 100 * j, fit(ln, 84, 940, 'sans:Bold'), INK, 'sans:Bold', a=p, scale=sc)
        for k, pr in enumerate((A, B)):
            tc = t_chk[k]
            if t >= tc:
                pp = P(t, tc, 0.3); cx = 270 + 540 * k + 25; lab = f"{pr['brand']}: No. 1"; pw = sans(64, 'Bold').getlength(lab) + 64
                _pill(im, lab, cx, 1330, 64, CA if k == 0 else CB, a=pp)
                _check(im, cx - pw / 2 - 38, 1330, 24, (CA if k == 0 else CB), pp)
        if spec.get('alias') and t >= t_alias:
            rise(im, spec['alias'], W / 2, 1430, fit(spec['alias'], 64, 1000, 'sans:Bold'), INK, t, t_alias, 'sans:Bold')

    GY0, GY1, GW = 680, 1340, 230
    def act_gauge(im, t):
        """each brand's own stated % as a fill gauge; the number appears only once the fill has settled"""
        ttl = spec.get('gauge_title', 'WHAT EACH BRAND SAYS'); text(im, ttl, W / 2, 110, fit(ttl, 84, 1000, 'sans:Bold'), INK, 'sans:Bold')
        sub = spec.get('gauge_sub', 'LINE 1, % OF THE BOTTLE'); text(im, sub, W / 2, 205, fit(sub, 64, 1000, 'sans:Bold'), MUTED, 'sans:Bold')
        d = ImageDraw.Draw(im)
        for k, (pr, tf, tn, col) in enumerate(((A, t_fa, t_na, CA), (B, t_fb, t_nb, CB))):
            cx = 285 + 510 * k; hot = (k == 0 and t < s3) or (k == 1 and t >= s3)
            place(im, pr['slug'], cx - 150, 1040, fh(pr['slug'], 170, 420) * (1.08 if hot else 0.96), rot=(-3 if k == 0 else 3))
            x0, x1 = cx - GW / 2 + 60, cx + GW / 2 + 60
            d.rounded_rectangle((x0, GY0, x1, GY1), radius=40, fill=(236, 230, 218, 255), outline=INK + (255,), width=5)
            for q in (0.5, 0.9, 1.0):
                yq = GY1 - (GY1 - GY0) * q; d.line([(x0 - 22, yq), (x0, yq)], fill=INK + (255,), width=4)
            g = ease(clamp((t - tf) / FILL)) if t >= tf else 0
            if g > 0:
                top = GY1 - (GY1 - GY0) * pr['pct'] / 100 * g
                d.rounded_rectangle((x0 + 12, top, x1 - 12, GY1 - 12), radius=30, fill=col + (255,))
                wv = 6 * math.sin(t * 9 + k); d.line([(x0 + 18, top + wv), (x1 - 18, top - wv)], fill=WHITE + (160,), width=6)
            if t >= tn:
                p = P(t, tn, 0.25); text(im, pr['pct_txt'], cx + 50, GY0 - 230, 150, col, scale=1 + 0.18 * (1 - p))
                _pill(im, pr.get('says', 'BRAND SAYS'), cx + 50, GY0 - 85, 64, INK, a=p)
            text(im, pr['brand'], cx + 60, GY1 + 60, fit(pr['brand'], 72, 420, 'sans:Bold'), INK, 'sans:Bold')

    LY0, LH = 380, 80
    def act_list(im, t):
        """B's whole label: shared rows teal, B's extra row amber on its spoken word"""
        ttl = spec.get('extra_title', f"{B['brand']}: WHOLE LABEL"); text(im, ttl, W / 2, 100, fit(ttl, 84, 1000, 'sans:Bold'), INK, 'sans:Bold')
        place(im, B['slug'], 900, 245, fh(B['slug'], 140, 230) * (1 + 0.08 * (1 - P(t, s4, 0.3))), rot=3, shadow=False)
        n = sum(1 for x in t_rows if t >= x)
        text(im, f"{n} LINES", 330, 240, 100, CB)
        d = ImageDraw.Draw(im); y = LY0
        for k, r in enumerate(rows):
            if t < t_rows[k]: break
            hl = r.get('hl'); on = hl == 'teal' or (hl == 'amber' and t >= t_ex[k]); col = CB if hl == 'teal' else AMBER_D
            lines_ = r['name'].split('|'); h = LH * len(lines_); fill = (col + (255,)) if on else (PAPERW + (255,))
            sc = 1 + 0.06 * (1 - P(t, t_ex[k], 0.3)) if hl == 'amber' and t >= t_ex[k] else 1
            d.rounded_rectangle((40, y + 4, W - 40, y + h - 4), radius=18, fill=fill, outline=RULE + (255,), width=2)
            text(im, f"{k + 1}", 95, y + h / 2, 64, WHITE if on else MUTED, 'sans:Bold')
            for j, ln in enumerate(lines_):
                text(im, ln, 150, y + LH / 2 + LH * j, fit(ln, 64, 640 if hl else 860, 'sans:Bold'), WHITE if on else INK, 'sans:Bold', anchor='l', scale=sc)
            if hl == 'teal' and t >= t_sh: text(im, spec.get('both_tag', 'ALSO SK-II'), W - 70, y + h / 2, 64, WHITE, 'sans:Bold', anchor='r', a=P(t, t_sh, 0.25))
            if hl == 'amber' and t >= t_ex[k]: text(im, spec.get('extra_tag', 'NOT SK-II'), W - 70, y + h / 2, 64, WHITE, 'sans:Bold', anchor='r', a=P(t, t_ex[k], 0.25))
            y += h

    def act_per(im, t):
        ttl = spec.get('per_title', 'PER ML'); text(im, ttl, W / 2, 130, 130, INK)
        mx = max(A['per'], B['per']); d = ImageDraw.Draw(im)
        for k, (pr, tt, col) in enumerate(((A, t_pa, CA), (B, t_pbw, CB))):
            y = 600 + 480 * k; g = ease(clamp((t - (tt - 0.35)) / 0.5)) if t >= s5 + 0.1 else 0
            place(im, pr['slug'], 150, y, fh(pr['slug'], 200, 340) * (1 + 0.08 * (1 - P(t, tt, 0.3))), rot=(-2 if k == 0 else 2))
            text(im, f"{pr['brand']} · {pr['size']}", 290, y - 120, fit(f"{pr['brand']} · {pr['size']}", 64, 760, 'sans:Bold'), INK, 'sans:Bold', anchor='l')
            wbar = max(24, 740 * pr['per'] / mx * g)
            d.rounded_rectangle((290, y - 60, 290 + wbar, y + 60), radius=44, fill=col + (255,))
            if t >= tt + 0.2: text(im, pr['per_txt'], 290, y + 130, 96, col, anchor='l', scale=1 + 0.15 * (1 - P(t, tt + 0.2, 0.25)))
        if t >= t_pbw + 0.4: stamp(im, spec['ratio'], W / 2, 1420, 90, t, t_pbw + 0.4, OX, rot=-3)

    def endcard(im, t):
        t0 = t_q; y = 120
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 110, 1000), INK, t, t0 + 0.1 * k); y += 120
        hot = int(max(0, t - t0 - 0.9) / 0.5) % 2 if t >= t0 + 0.9 else -1
        for k, pr in enumerate((A, B)):
            cx = 285 + 510 * k
            place(im, pr['slug'], cx, 560, fh(pr['slug'], 300, 400) * (1 + 0.08 * (1 - P(t, t0, 0.3))) * (1.06 if hot == k else 1.0), rot=(-2 if k == 0 else 2))
            _pill(im, pr['per_txt'], cx, 800, 72 if hot == k else 64, CA if k == 0 else CB, a=P(t, t0 + 0.2 + 0.1 * k, 0.25))
        d = ImageDraw.Draw(im); top = 890
        d.rounded_rectangle((30, top, W - 30, top + 560), radius=26, fill=PAPERW + (255,), outline=INK + (255,), width=4)
        text(im, spec.get('end_title', 'LINE 1 ON BOTH LABELS'), W / 2, top + 60, fit(spec.get('end_title', 'LINE 1 ON BOTH LABELS'), 72, 960, 'sans:Bold'), TEAL, 'sans:Bold', a=P(t, t0 + 0.3, 0.25))
        hl = int(max(0, t - t0 - 0.9) / 0.5) % 3 if t >= t0 + 0.9 else -1
        for j, ln in enumerate(spec['line1']):
            text(im, ln, W / 2, top + 150 + 84 * j, fit(ln, 72, 960, 'sans:Bold'), TEAL if hl == 0 else INK, 'sans:Bold', a=P(t, t0 + 0.4, 0.25))
        yp = top + 150 + 84 * len(spec['line1']) + 30
        text(im, spec.get('says_title', 'BRAND SAYS'), W / 2, yp, 64, MUTED, 'sans:Bold', a=P(t, t0 + 0.5, 0.25))
        for k, pr in enumerate((A, B)):
            _pill(im, f"{pr['brand']} {pr['pct_txt']}", 285 + 510 * k, yp + 95, 64, (CA if k == 0 else CB) if hl == k + 1 else (120, 116, 108), a=P(t, t0 + 0.6 + 0.1 * k, 0.25))
        for k, ln in enumerate(spec.get('caveat', [])):
            rise(im, ln, W / 2, top + 600 + 76 * k, 64, INK, t, t0 + 0.7 + 0.15 * k, 'sans:Bold')

    def f(t):
        im = bg(t, False)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], False); return im
        if t >= t_q: endcard(im, t)
        elif t >= s5: act_per(im, t)
        elif t >= s4: act_list(im, t)
        elif t >= s2: act_gauge(im, t)
        elif t >= s1: act_line(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], False); return im
    return f


def _wrap_words(words, size, maxw, font='bod:700-normal'):
    f = bod(size, font[4:]); lines, cur = [], []
    for w in words:
        if w == '|': lines.append(cur); cur = []; continue
        if cur and f.getlength(' '.join(cur + [w])) > maxw: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines


# ============================================================ layout B: receipt
def layout_B(spec, tl):
    """Animated receipt on the left 62%, the real product big on the right the whole time. spec.lines:
    [{s, word?|dt, label, value?, hl?, ring?, rule?, bold?}], spec.side {s, slug, brand, price, chip},
    spec.label_ring {s, box:[x0,y0,x1,y1] as fractions of the packshot} rings a word printed on the real pack."""
    if spec.get('variant') == 'B3': return layout_B3(spec, tl)
    if spec.get('variant') == 'B4': return layout_B4(spec, tl)
    if spec.get('variant') == 'B5': return layout_B5(spec, tl)
    if spec.get('variant') == 'B6':                  # Dec 21: 'label receipt' (kit/lib/v3_b6.py)
        from v3_b6 import layout_B6; return layout_B6(spec, tl, globals())
    if spec.get('variant') == 'B7':                  # Dec 26: B1 receipt grammar at the 14-item gate (kit/lib/v3_b7.py)
        from v3_b7 import layout_B7; return layout_B7(spec, tl, globals())
    S = tl.s; end = tl.end; hero = spec['hero']; side = spec.get('side'); cs = spec['cold_side']
    items = []
    for it in spec['lines']:
        at = it.get('word') and tl.word(it['word'], S(it['s']), S(it['s']) + it.get('dt', 0.6), before=S(it['s'] + 1)) or (S(it['s']) + it.get('dt', 0.2))
        items.append(dict(it, at=at))
    t_o = tl.word(spec.get('cold_side_word', r'^ordinary'), 0.5, 2.2, before=S(1)); t_r = tl.word(r'receipt', 0.5, S(1) - 0.5, before=S(1))
    cold_end = min(t_r + 0.15, S(1))
    if spec.get('variant') == 'B2':
        t_o = max(1.4, t_o - 0.35)                                       # picture leads the word slightly (captions do too)
        cold_end = min(cold_end, tl.word(r"^here", t_o + 0.8, cold_end, before=S(1)) - 0.1)   # empty receipt slides up on "Here's"
        t_e = tl.word(r'^18|^eighteen', t_o + 0.3, t_o + 1.2, before=cold_end)                   # CeraVe: hard cut to the label on the price
        tl.fx(t_e, 'slam', 0.7)
    lr = spec.get('label_ring'); qt = S(len(tl.S) - 1) + 1.3
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.6, 'pop', 0.7); tl.fx(0.8, 'pop', 0.7); tl.fx(1.6, 'whoosh', 0.5); tl.fx(t_o, 'slam', 0.8); tl.fx(cold_end, 'whoosh')
    for it in items: tl.fx(it['at'], 'print', 0.9)
    for it in items:
        if it.get('ring'): tl.fx(it['at'] + 0.35, 'pop', 0.7)
    if side: tl.fx(S(side['s']) - 0.05, 'whoosh'); tl.fx(S(side['s']) + 0.8, 'slam', 0.7)
    if lr: tl.fx(S(lr['s']) + 0.2, 'whoosh', 0.6); tl.fx(S(lr['s']) + 0.7, 'pop', 0.8)
    tl.fx(qt, 'slam', 0.9); tl.fx(qt + 1.6, 'slam', 0.8); tl.fx(1.15, 'whoosh', 0.8); tl.fx(end - 0.2, 'ding', 0.6)
    LH = 92; TOP = 330; RBOT = 1330
    MIR = spec.get('variant') == 'B2'                     # B2: product left, receipt right
    X0, X1 = (456, 1056) if MIR else (24, 760)
    mx = (lambda x: 228 + (x - 880) * 0.4) if MIR else (lambda x: x)   # B2: the product owns a 0-456 column
    HW = lambda sl, h: fh(sl, 420 if MIR else 600, h)     # wide jars fit by width too

    def hero_at(t):
        """big product on the right; pushes in on the printed label during label_ring"""
        cx, cy, h = mx(880), 760 if MIR else 860, HW(hero['slug'], 1040)
        if lr and S(lr['s']) <= t < S(lr['s'] + 1):
            p = ease(clamp((t - S(lr['s'])) / 0.5)); fy = (lr['box'][1] + lr['box'][3]) / 2 - 0.5
            h = h * (1 + 0.21 * p); cy = 860 + 40 * p; cx = mx(925)
        return cx, cy, h

    def qcard(im, t):                                      # ---- question card: solid panel, both real products
        a = P(t, qt, 0.25)
        im.alpha_composite(Image.new('RGBA', im.size, INK + (int(255 * a),)))
        y = 250
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 100, 980)):
            slam(im, ' '.join(ln), W / 2, y, 100, WHITE, t, qt + 0.12 * k); y += 118
        if MIR:                                            # B2: bigger end-card products
            place(im, hero['slug'], 330, 1080, fh(hero['slug'], 560, 700) * a); place(im, cs['slug'], 820, 1060, fh(cs['slug'], 400, 620) * a)
        else:
            place(im, hero['slug'], 320, 1110, fh(hero['slug'], 520, 640) * a); place(im, cs['slug'], 790, 1150, fh(cs['slug'], 380, 480) * a)
        sticker(im, hero['price'], 330 if MIR else 320, 1440, 88, t, qt + 0.3, OX, rot=-4)
        sticker(im, cs['price'], 820 if MIR else 790, 1440, 88, t, qt + 0.45, TEAL, rot=4)
        if t >= qt + 1.6 and spec.get('end_stamp', 'TFC8® = ?'): sticker(im, spec.get('end_stamp', 'TFC8® = ?'), W / 2, 700, 84, t, qt + 1.6, OX, rot=-4)

    def paper_rows(rows, t, width, LH_, max_h, dim=False):
        """receipt paper with the printed rows (feed animation, scroll, highlight), newest row scaled up"""
        shown = [it for it in rows if t >= it['at']]
        n = len(shown); last = shown[-1]['at'] if shown else t; feed = ease(clamp((t - last) / 0.25))
        cur_h = max(60, 40 + n * LH_ + 40 - LH_ * (1 - feed)) if shown else 60
        over = max(0, cur_h - max_h); scroll = math.ceil(over / LH_) * LH_ if over > 0 else 0
        paper = Image.new('RGBA', (width, int(min(cur_h, max_h)) + 30), (0, 0, 0, 0)); pd = ImageDraw.Draw(paper)
        ph_ = paper.height - 30
        pd.rectangle((0, 0, paper.width, ph_), fill=PAPERW + (255,))
        for xx in range(0, paper.width, 30): pd.polygon([(xx, ph_), (xx + 15, ph_ + 18), (xx + 30, ph_)], fill=PAPERW + (255,))
        for k, it in enumerate(shown):
            y = 40 + k * LH_ + LH_ / 2 - scroll
            if y - LH_ / 2 < 0 or y > ph_ + LH_: continue
            newest = k == n - 1; la = feed if newest else (0.5 if dim and not it.get('hl') and not it.get('bold') else 1.0)
            col = (TEAL if it.get('teal') else OX) if it.get('hl') else INK
            if it.get('hl'): pd.rounded_rectangle((12, y - 40, paper.width - 12, y + 40), radius=14, fill=((206, 232, 228, 255) if it.get('teal') else (246, 224, 192, 255)))
            size = it.get('size', 64); fnt = 'sans:Bold' if it.get('bold') else 'sans:SemiBold'
            sc = 1 + 0.12 * (1 - P(t, it['at'] + 0.1, 0.35)) if newest else 1.0   # the current line pops, then settles
            vw = sans(size, 'Bold').getlength(it.get('value', '')) + 40 if it.get('value') else 0
            text(paper, it['label'], 26, y, fit(it['label'], size, paper.width - 52 - vw, fnt), col, fnt, anchor='l', a=la, scale=sc)
            if it.get('value'): text(paper, it['value'], paper.width - 26, y, size, col, 'sans:Bold', anchor='r', a=la, scale=sc)
            if newest and dim:                              # scan bar sweeps the row as it prints
                x = paper.width * ease(clamp((t - it['at']) / 0.45))
                if 14 < x < paper.width - 2: pd.rectangle((12, y + 34, x, y + 40), fill=AMBER + (255,))
        return paper

    def header(im, brand, sub_col, pill, pill_col, t, t0):
        ImageDraw.Draw(im).rectangle((0, 60, W, 270), fill=INK + (255,))
        text(im, brand, W / 2, 125, fit(brand, 96, 1000, 'bod:700-normal'), WHITE)
        text(im, 'THE RECEIPT', 40, 222, 64, sub_col, 'sans:Bold', anchor='l')
        sticker(im, pill, 805, 222, 64, t, t0, pill_col, rot=-3)

    side_rows = []
    if MIR and side:
        for it in side.get('lines', []):
            at = it.get('word') and tl.word(it['word'], S(side['s']), S(side['s']) + it.get('dt', 0.3), before=qt) or (S(side['s']) + it.get('dt', 0.3))
            side_rows.append(dict(it, at=at))
            tl.fx(at, 'print', 0.9)

    def f_b2(t):
        """B2 (vertical): the real jar big across the top third, full-width receipt below; the cheaper product
        gets its own short receipt when it is priced. Framing shifts on every printed line."""
        im = bg(t, True)
        if t >= qt:
            qcard(im, t); footer(im, spec['credit'], True); return im
        sideon = side and t >= S(side['s']) - 0.05
        if not sideon:
            shown = [it for it in items if t >= it['at']]; n = len(shown)
            lastl = shown[-1]['at'] if shown else cold_end; prevx = 1 if (n - 1) % 2 else -1; curx = 1 if n % 2 else -1
            px = ease(clamp((t - lastl) / 0.4))
            cx = W / 2 + 60 * (prevx + (curx - prevx) * px)
            h = fh(hero['slug'], 700, 540) * (1 + 0.012 * max(0, t - cold_end)) * (1 + 0.08 * (1 - P(t, lastl, 0.3)) * (n > 0))
            rot_ = 2.0 * (prevx + (curx - prevx) * px)
            bz = None
            for z_ in spec.get('b2_zoom', []):
                z0 = tl.word(z_['word'], S(z_.get('s', 0)), 1e9, before=S(side['s']) if side else qt) - 0.15
                z1 = tl.word(z_['until'], z0 + 0.5, 1e9, before=1e9) - 0.15 if z_.get('until') else 1e9
                if z0 <= t < z1: bz, tz = z_, z0 + 0.15
            if bz:                    # tight crop of the printed lid, slow push
                ph = pack(hero['slug']); cw = ph.width * bz['w'] * (1 - 0.05 * (t - tz)); chh = cw * 560 / 1000
                x0 = ph.width * bz['c'][0] - cw / 2; y0 = ph.height * bz['c'][1] - chh / 2
                crop = ph.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((1000, 560), Image.BILINEAR)
                mk = Image.new('L', crop.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 999, 559), radius=28, fill=255); crop.putalpha(mk)
                _paste(im, crop, 40, 300)
                if bz.get('label'): sticker(im, bz['label'], W / 2, 800, 64, t, tz + 0.2, OX, rot=-3)
            else:
                place(im, hero['slug'], cx, 590, h, rot=rot_)
            header(im, hero['brand'], AMBER, hero['price'] + ' · ' + hero.get('size', ''), OX, t, cold_end + 0.2)
            paper = paper_rows(items, t, 1000, 84, 1490 - 900, dim=True)
            _paste(im, paper, 40, 900)
            ImageDraw.Draw(im).rounded_rectangle((26, 876, W - 26, 908), radius=12, fill=(48, 50, 52, 255))
        else:
            ts = S(side['s']); p = ease(clamp((t - ts) / 0.35))
            if p < 1: place(im, hero['slug'], W / 2 + 700 * p, 590, fh(hero['slug'], 760, 540), a=1 - p)
            srows = [it for it in side_rows if t >= it['at']]; ns = len(srows); ls_ = srows[-1]['at'] if srows else ts
            bh = fh(side['slug'], 520, 560) * (1 + 0.02 * max(0, t - ts - 0.35)) * (1 + 0.08 * (1 - P(t, ls_, 0.3)) * (ns > 0))
            place(im, side['slug'], -400 + (W / 2 + 400 + 50 * ((ns % 2) * 2 - 1) * (ns > 0)) * p, 590, bh, rot=(-2 if ns % 2 else 2) * p)
            header(im, side['brand'], (120, 200, 190), side['price'] + ' · ' + side.get('size', cs.get('size', '')), TEAL, t, ts + 0.2)
            paper = paper_rows(side_rows, t, 1000, 84, 340, dim=True)
            _paste(im, paper, 40, 900)
            ImageDraw.Draw(im).rounded_rectangle((26, 876, W - 26, 908), radius=12, fill=(48, 50, 52, 255))
            tg = side.get('gap_at') and tl.word(side['gap_at'], ts, ts + 1.2, before=qt) or ts + 1.2
            if t > tg:
                pa = P(t, tg, 0.25); dd = ImageDraw.Draw(im)
                dd.rounded_rectangle((40, 1270, W - 40, 1490), radius=24, fill=PAPERW + (int(250 * pa),))
                for k, ln in enumerate(side.get('gap', [])):
                    text(im, ln, W / 2, 1330 + k * 100, fit(ln, 64, 960, 'sans:Bold'), TEAL if k == 0 else OX, 'sans:Bold', a=pa,
                         scale=1 + 0.1 * (1 - P(t, tg + 0.15 * k, 0.3)))
        footer(im, spec['credit'], True); return im

    def f(t):
        if spec.get('loop') and t >= end - 0.5: return f(0.95)      # loop: the last 0.5 s is the frame-0 composition
        if 1.15 <= t < min(t_o, cold_end):                 # ---- cut 2: tight on the Bader label
            im = bg(t, True); lt_ = t - 1.15
            place(im, hero['slug'], W / 2, 980 - 30 * lt_, fh(hero['slug'], 900, 1500) * (1 + 0.04 * lt_), shadow=False)
            sticker(im, hero['price'] + (' · ' + hero['size'] if hero.get('size') else ''), W / 2, 260, 110, t, 1.15, OX, rot=-4)
            footer(im, spec['credit'], True); return im
        if t_o <= t < cold_end and t_o > 1.3:              # ---- cut 3: tight on The Ordinary
            im = bg(t, True); lt_ = t - t_o
            if MIR and t >= t_e:                         # second shot: tight on the label (name + 12 FL OZ)
                place(im, cs['slug'], W / 2, 990, fh(cs['slug'], 800, 1000) * (1.3 + 0.04 * (t - t_e)), shadow=False)
            else:
                place(im, cs['slug'], W / 2, 860 if MIR else 900, fh(cs['slug'], 800, 900 if MIR else 1000) * (1 + 0.05 * lt_), shadow=False)
            text(im, cs['brand'], W / 2, 170, fit(cs['brand'], 110, 1000), WHITE)
            sticker(im, cs['price'] + (' · ' + cs['size'] if cs.get('size') else ''), W / 2, 1380, 110, t, t_o, TEAL, rot=4)
            footer(im, spec['credit'], True); return im
        if MIR and t < 1.15:                                # ---- B2 cold open: the jar alone, $48 lands on the word
            im = bg(t, True); z = 1 + 0.05 * t; t48 = tl.word(r'^48|^forty', 0.4, 0.8, before=1.15) - 0.1
            place(im, hero['slug'], W / 2, 900, fh(hero['slug'], 900, 1000) * z * (1 + 0.06 * (1 - P(t, t48, 0.25)) * (t >= t48)))
            text(im, hero['brand'], W / 2, 170, fit(hero['brand'], 150, 1000), WHITE)
            if t >= t48: sticker(im, hero['price'] + ' · ' + hero.get('size', ''), W / 2, 1420, 104, t, t48, OX, rot=-5)
            footer(im, spec['credit'], True); return im
        if t < cold_end:                                   # ---- cold open: both real products + prices
            im = bg(t, True); z = 1 + 0.04 * t; po = ease(clamp((t - t_o) / 0.3))
            punch = 1 + 0.08 * (1 - P(t, 0.8, 0.25)) * (t >= 0.8)
            pin = P(t, 0.5, 0.3) if MIR else 1.0            # B2: jar alone and big, then CeraVe drops in
            place(im, hero['slug'], 360 - 40 * po + 60 * (1 - pin), 900 - 40 * (1 - pin), fh(hero['slug'], 560, 1000) * z * punch * (1 - 0.12 * po) * (1 + 0.2 * (1 - pin)))
            place(im, cs['slug'], 810 + 70 * (1 - pin), 1010 + 60 * (1 - pin), fh(cs['slug'], 380, 560) * z * (1 + 0.25 * po) * (1 - 0.15 * (1 - pin)), rot=-4 - 6 * (1 - pin))
            if 1.6 <= t < 2.3:                               # specular sweep over the jar
                x = 140 + 500 * (t - 1.6) / 0.7; ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
                ImageDraw.Draw(ov).polygon([(x, 380), (x + 60, 380), (x - 60, 1420), (x - 120, 1420)], fill=(255, 255, 255, 60)); im.alpha_composite(ov)
            text(im, hero['brand'], W / 2, 170, fit(hero['brand'], 150, 1000), WHITE, a=1 - 0.3 * po)
            sticker(im, hero['price'], 360, 320, 104 if t < 0.8 else 116, t, -1 if t < 0.8 else 0.8, OX, rot=-6)
            ImageDraw.Draw(im).rounded_rectangle((580, 545, 1040, 655), radius=30, fill=INK + (235,))
            text(im, cs['brand'], 810, 600, fit(cs['brand'], 72 if t < t_o else 80, 430, 'sans:Bold'), WHITE, 'sans:Bold')
            sticker(im, cs['price'], 810, 1340 if MIR else 700, 88, t, (-1 if (MIR or spec.get('cs_price_at0')) else 0.6) if t < t_o else t_o, TEAL, rot=6)
            if spec.get('cold_stake'):                     # the stake the ending resolves (gate #11)
                text(im, spec['cold_stake'], W / 2, 1420, fit(spec['cold_stake'], 92, 1000, 'sans:Bold'), AMBER, 'sans:Bold', scale=1 + 0.12 * (1 - P(t, 0.8, 0.3)) * (t >= 0.8))
            footer(im, spec['credit'], True); return im
        for cut in spec.get('cuts', []):                 # full-frame real-product close-ups that break up the receipt
            c0 = S(cut['s']) + cut.get('dt', 0.0)
            if c0 <= t < c0 + cut.get('len', 1.4):
                im = bg(t, True); lt_ = t - c0; sl = cut['slug']
                if cut.get('macro'):                    # macro crop of the printed label
                    ph = _scaled(sl, 2400); bx = cut['macro']
                    x0 = bx[0] * ph.width; y0 = bx[1] * ph.height; x1 = bx[2] * ph.width; y1 = bx[3] * ph.height
                    cw = (x1 - x0) * (1.25 - 0.08 * lt_); chh = cw * 1100 / 1000; cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2
                    crop = ph.crop((int(cxm - cw / 2), int(cym - chh / 2), int(cxm + cw / 2), int(cym + chh / 2))).resize((1000, 1100), Image.BILINEAR)
                    _paste(im, crop, 40, 200)
                    ring(im, (40 + (x0 - (cxm - cw / 2)) * 1000 / cw, 200 + (y0 - (cym - chh / 2)) * 1100 / chh,
                              40 + (x1 - (cxm - cw / 2)) * 1000 / cw, 200 + (y1 - (cym - chh / 2)) * 1100 / chh), t, c0 + 0.2, AMBER, 12)
                else:
                    place(im, sl, W / 2, 760, fh(sl, 800, 1100) * (1.06 - 0.05 * ease(clamp(lt_ / 0.5))))
                if cut.get('label'): sticker(im, cut['label'], W / 2, 1400, 72, t, c0 + 0.3, TEAL if cut.get('color') == 'teal' else OX, rot=-3)
                footer(im, spec['credit'], True); return im
        if MIR: return f_b2(t)
        im = bg(t, True)
        # the real product stays big on the right (or the cheaper one while it's priced)
        sideon = side and S(side['s']) <= t < S(side['s'] + 1)
        cx, cy, h = hero_at(t)
        lastl = max([it['at'] for it in items if t >= it['at']] or [-9]); nlines = len([1 for it in items if t >= it['at']])
        h *= 1 + 0.07 * (1 - P(t, lastl, 0.3)) + 0.025 * (nlines % 3); cx += 18 * ((nlines % 2) * 2 - 1)
        if sideon:
            ts = S(side['s']); p = ease(clamp((t - ts) / 0.35))
            place(im, hero['slug'], cx + (400 if not MIR else -400) * p, cy, h, a=1 - p)
            place(im, side['slug'], mx(880 + 300 * (1 - p)) if not MIR else 228 - 300 * (1 - p), 900, fh(side['slug'], 380, 760))
            if t > ts + 1.2:
                pa = P(t, ts + 1.2, 0.25); dd = ImageDraw.Draw(im)
                dd.rounded_rectangle((40, 1250, W - 40, 1460), radius=24, fill=PAPERW + (int(250 * pa),))
                for k, ln in enumerate(side.get('gap', [])):
                    text(im, ln, W / 2, 1305 + k * 100, fit(ln, 64, 960, 'sans:Bold'), TEAL if k == 0 else OX, 'sans:Bold', a=pa)
        else:
            place(im, hero['slug'], cx, cy, h)
            if MIR:                                       # B2: running price under the product fills the lower column
                sticker(im, hero['price'] + ' · ' + hero.get('size', ''), 228, cy + h / 2 + 110, 64, t, cold_end + 0.2, OX, rot=-3)
            if lr and S(lr['s']) <= t < S(lr['s'] + 1):
                ph = _scaled(hero['slug'], int(h) // 4 * 4); bx = lr['box']
                x0 = cx - ph.width / 2 + bx[0] * ph.width; x1 = cx - ph.width / 2 + bx[2] * ph.width
                y0 = cy - ph.height / 2 + bx[1] * ph.height; y1 = cy - ph.height / 2 + bx[3] * ph.height
                ring(im, (x0, y0, x1, y1), t, S(lr['s']) + 0.6, AMBER, 11)
        ImageDraw.Draw(im).rectangle((X0 - 24, 60, X1 + 20, 280) if MIR else (0, 60, X1 + 20, 280), fill=INK + (255,))
        text(im, hero['brand'], X0 + 4, 130, fit(hero['brand'], 80, X1 - X0, 'bod:700-normal'), WHITE, anchor='l')
        text(im, 'THE RECEIPT', X0 + 4, 225, 72, AMBER, 'sans:Bold', anchor='l')
        shown = [it for it in items if t >= it['at']]
        n = len(shown); last = shown[-1]['at'] if shown else t; feed = ease(clamp((t - last) / 0.25))
        cur_h = max(60, 40 + n * LH + 40 - LH * (1 - feed)) if shown else 60
        max_h = RBOT - TOP; over = max(0, cur_h - max_h); scroll = math.ceil(over / LH) * LH if over > 0 else 0
        paper = Image.new('RGBA', (X1 - X0, int(min(cur_h, max_h)) + 30), (0, 0, 0, 0)); pd = ImageDraw.Draw(paper)
        ph_ = paper.height - 30
        pd.rectangle((0, 0, paper.width, ph_), fill=PAPERW + (255,))
        for xx in range(0, paper.width, 30): pd.polygon([(xx, ph_), (xx + 15, ph_ + 18), (xx + 30, ph_)], fill=PAPERW + (255,))
        for k, it in enumerate(shown):
            y = 40 + k * LH + LH / 2 - scroll
            if y - LH / 2 < 0 or y > ph_ + LH: continue      # never show a row cut in half
            la = feed if k == n - 1 else 1.0; col = OX if it.get('hl') else INK
            if it.get('rule'): pd.line((24, y, paper.width - 24, y), fill=RULE + (255,), width=4); continue
            if it.get('hl'): pd.rounded_rectangle((12, y - 42, paper.width - 12, y + 42), radius=14, fill=(246, 224, 192, 255))
            size = it.get('size', 64); fnt = 'sans:Bold' if it.get('bold') else 'sans:SemiBold'
            vw = sans(size, 'Bold').getlength(it.get('value', '')) + 40 if it.get('value') else 0
            text(paper, it['label'], 26, y, fit(it['label'], size, paper.width - 52 - vw, fnt), col, fnt, anchor='l', a=la)
            if it.get('value'): text(paper, it['value'], paper.width - 26, y, size, col, 'sans:Bold', anchor='r', a=la)
            if it.get('ring'):
                lw = sans(size, 'SemiBold').getlength(it['label'])
                ring(paper, (26, y - 36, 26 + lw, y + 36), t, it['at'] + 0.35, OX, 9)
        _paste(im, paper, X0, TOP)
        ImageDraw.Draw(im).rounded_rectangle((X0 - 14, TOP - 24, X1 + 14, TOP + 8), radius=12, fill=(48, 50, 52, 255))
        for c in spec.get('chips', []):                     # e.g. "POSITION ≠ POTENCY" while a line is on screen
            if S(c['s']) + c.get('dt', 1.0) <= t < S(c['s'] + 1): sticker(im, c['text'], W / 2, 1410, 64, t, S(c['s']) + c.get('dt', 1.0), AMBER_D, rot=-3)
        if t >= qt:                                        # ---- question card: solid panel, both real products
            a = P(t, qt, 0.25)
            im.alpha_composite(Image.new('RGBA', im.size, INK + (int(255 * a),)))
            y = 250
            for k, ln in enumerate(_wrap_words(spec['question'].split(), 100, 980)):
                slam(im, ' '.join(ln), W / 2, y, 100, WHITE, t, qt + 0.12 * k); y += 118
            place(im, hero['slug'], 320, 1110, fh(hero['slug'], 520, 640) * a); place(im, cs['slug'], 790, 1150, fh(cs['slug'], 380, 480) * a)
            sticker(im, hero['price'], 320, 1440, 88, t, qt + 0.3, OX, rot=-4)
            sticker(im, cs['price'], 790, 1440, 88, t, qt + 0.45, TEAL, rot=4)
            if t >= qt + 1.6 and spec.get('end_stamp', 'TFC8® = ?'): sticker(im, spec.get('end_stamp', 'TFC8® = ?'), W / 2, 700, 84, t, qt + 1.6, OX, rot=-4)
            for k, ln in enumerate(spec.get('end_caveat', [])):      # fairness line on the end card (>= 64 px)
                rise(im, ln, W / 2, 1580 + 84 * k, 66, WHITE, t, qt + 0.8 + 0.15 * k, 'sans:Bold')
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout B, variant B3: the line hunt (cream, two receipts)
def layout_B5(spec, tl):
    """B5 'twin receipts' (dark). Cold open: both real products stacked large + both prices + a small stake strip;
    hard cut to each product on its spoken brand word. Then one receipt per product (card top, rows print on the
    words, a label close-up rings the one-line claim on the real pack), then both receipts side by side and a
    'difference' total stamp on the spoken multiple. End: question, both products large, small caveat chip; the
    last 0.5 s returns to the frame-0 composition (loop).
    spec: stake, prods [{slug, tight?, brand, price, size, per_txt, rows [{label, value, word?, hl?}], macro [x0,y0,x1,y1],
    macro_word, macro_label, s_rx}] (A = pricier), brand_words [re, re], s_both, total {word, text}, q_s, question, caveat"""
    S = tl.s; end = tl.end; A, B = spec['prods']; t_q = S(spec['q_s']); loop_t = end - 0.5
    t_b = tl.word(spec['brand_words'][1], 0.6, 1.5, before=S(1)) - 0.05          # cut to B on its brand word
    t_ap = tl.word(spec.get('price_a_word', r'^\$?72|^seventy'), 0.2, 0.8, before=t_b)
    t_r = tl.word(r'^here', t_b + 0.6, S(1) - 0.6, before=S(1)) - 0.05            # 'Here's the receipt': both again
    for pr in (A, B):
        s0 = S(pr['s_rx']); s1 = S(pr.get('s_end', pr['s_rx'] + 1)); at = []; last = s0 - 0.05
        for k, r in enumerate(pr['rows']):
            x = tl.word(r['word'], last + 0.05, -1, before=s1) if r.get('word') else -1
            at.append(x if x > 0 else (s0 + 0.1 + 0.45 * k)); last = at[-1]
        pr['at'] = at
        mw = tl.word(pr['macro_word'], s0 + 0.3, -1, before=s1 + 0.2)
        pr['m0'] = (mw if mw > 0 else s1 - 1.4) - 0.05; pr['m1'] = min(s1 - 0.05, pr['m0'] + 1.3)
    t_both = S(spec['s_both']); t_tot = tl.word(spec['total']['word'], t_both + 0.3, t_both + 1.6, before=t_q) - 0.05
    tl.fx(0.0, 'slam', 0.9); tl.fx(t_ap, 'pop', 0.8); tl.fx(t_b, 'slam', 0.9); tl.fx(t_r, 'whoosh', 0.7)
    for pr in (A, B):
        tl.fx(S(pr['s_rx']) - 0.05, 'whoosh')
        for x in pr['at']: tl.fx(x, 'print', 0.9)
        tl.fx(pr['m0'], 'whoosh', 0.7); tl.fx(pr['m0'] + 0.3, 'pop', 0.8)
    tl.fx(t_both - 0.05, 'whoosh'); tl.fx(t_tot, 'slam', 0.9); tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 0.5, 'pop', 0.8)
    tl.fx(loop_t, 'whoosh', 0.6); tl.fx(end - 0.2, 'ding', 0.6)
    tight = lambda pr: pr.get('tight', pr['slug'])
    up = lambda pr: pr.get('upright', tight(pr))

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_b else 2 if t < t_r else 3)
        if shot == 2:                                      # B fills the frame on its name
            lt_ = t - t_b
            place(im, tight(B), W / 2, 820, fh(tight(B), 900, 1120) * (1.02 + 0.04 * lt_))
            text(im, B['brand'], W / 2, 150, fit(B['brand'], 120, 1000), WHITE)
            sticker(im, f"{B['price']} · {B['size']}", W / 2, 1430, 104, t, t_b, TEAL, rot=4)
            return
        z = 1 + 0.03 * (t if shot == 1 else t - t_r)
        pu = 1 + 0.08 * (1 - P(t, t_ap, 0.3)) * (t >= t_ap) if shot == 1 else 1 + 0.06 * (1 - P(t, t_r, 0.3))
        hop = P(t, 0.5, 0.3) if shot == 1 else 1.0
        place(im, up(A), 360, 820, fh(up(A), 640, 900) * z * pu, rot=-1)
        place(im, tight(B), 860 - 30 * hop, 1020 + 30 * (1 - hop), fh(tight(B), 380, 660) * z * (1 + 0.05 * hop), rot=3 - 5 * hop)
        h1 = f"{A['brand']} {A['price']}"; h2 = f"{B['brand']} {B['price']}"
        text(im, h1, W / 2, 110, fit(h1, 88, 1000), WHITE, scale=pu)
        text(im, h2, W / 2, 215, fit(h2, 88, 1000), (120, 200, 190))
        _pill(im, spec['stake'], W / 2, 1400, 72, OX)

    RX, RW, LH = 40, 1000, 112
    def receipt(im, pr, t, x0, w, top, rows_at, size=76, val=True):
        n = sum(1 for x in rows_at if t >= x)
        if n == 0: return 0
        pd = ImageDraw.Draw(im); h = 40 + max(1, n) * LH + 20
        pd.rectangle((x0, top, x0 + w, top + h), fill=PAPERW + (255,))
        for xx in range(int(x0), int(x0 + w), 30): pd.polygon([(xx, top + h), (xx + 15, top + h + 18), (xx + 30, top + h)], fill=PAPERW + (255,))
        pd.rounded_rectangle((x0 - 14, top - 24, x0 + w + 14, top + 8), radius=12, fill=(48, 50, 52, 255))
        for k in range(n):
            r = pr['rows'][k]; y = top + 40 + k * LH + LH / 2; fd = P(t, rows_at[k], 0.22)
            if r.get('hl'): pd.rounded_rectangle((x0 + 10, y - 50, x0 + w - 10, y + 50), radius=14, fill=(246, 224, 192, 255))
            col = OX if r.get('hl') else INK; sc = 1 + 0.12 * (1 - P(t, rows_at[k] + 0.05, 0.3))
            vw = sans(size, 'Bold').getlength(r['value']) + 50
            text(im, r['label'], x0 + 26, y, fit(r['label'], size, w - 52 - vw, 'sans:Bold'), col, 'sans:Bold', anchor='l', a=fd, scale=sc)
            text(im, r['value'], x0 + w - 26, y, size, col, 'sans:Bold', anchor='r', a=fd, scale=sc)
            if k == n - 1:
                x = w * ease(clamp((t - rows_at[k]) / 0.45))
                if 14 < x < w - 2: pd.rectangle((x0 + 12, y + 40, x0 + x, y + 46), fill=AMBER + (255,))
        return n

    def macro(im, pr, t):
        ph = _scaled(up(pr), 2400); bx = pr['macro']; lt_ = t - pr['m0']
        x0 = bx[0] * ph.width; y0 = bx[1] * ph.height; x1 = bx[2] * ph.width; y1 = bx[3] * ph.height
        cw = (x1 - x0) * (1.35 - 0.08 * lt_); chh = cw * 1100 / 1000; cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2
        crop = ph.crop((int(cxm - cw / 2), int(cym - chh / 2), int(cxm + cw / 2), int(cym + chh / 2))).resize((1000, 1100), Image.BILINEAR)
        mk = Image.new('L', crop.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, 999, 1099), radius=28, fill=255); crop.putalpha(mk)
        _paste(im, crop, 40, 170)
        bx_ = (40 + (x0 - (cxm - cw / 2)) * 1000 / cw, 170 + (y0 - (cym - chh / 2)) * 1100 / chh,
               40 + (x1 - (cxm - cw / 2)) * 1000 / cw, 170 + (y1 - (cym - chh / 2)) * 1100 / chh)
        pp = P(t, pr['m0'] + 0.2, 0.3)                    # crisp editorial outline, drawn open -> closed
        if pp > 0:
            cxb, cyb = (bx_[0] + bx_[2]) / 2, (bx_[1] + bx_[3]) / 2; hw, hh = (bx_[2] - bx_[0]) / 2 * (0.6 + 0.4 * pp) + 16, (bx_[3] - bx_[1]) / 2 + 12
            ImageDraw.Draw(im).rounded_rectangle((cxb - hw, cyb - hh, cxb + hw, cyb + hh), radius=12, outline=AMBER + (255,), width=7)
        sticker(im, pr['macro_label'], W / 2, 1380, 72, t, pr['m0'] + 0.3, OX if pr is A else TEAL, rot=-3)

    def act(im, pr, t):
        if pr['m0'] <= t < pr['m1']: macro(im, pr, t); return
        s0 = S(pr['s_rx']); pin = P(t, s0 - 0.25, 0.3); last = max([x for x in pr['at'] if t >= x] or [s0])
        ImageDraw.Draw(im).rectangle((0, 60, W, 250), fill=(0, 0, 0, 255))
        text(im, pr['brand'], W / 2, 120, fit(pr['brand'], 100, 1000), WHITE)
        text(im, 'THE RECEIPT', W / 2, 205, 76, AMBER if pr is A else (120, 200, 190), 'sans:Bold')
        h = fh(tight(pr), 640, 540) * (1 + 0.02 * (t - s0)) * (1 + 0.06 * (1 - P(t, last, 0.3)))
        n = sum(1 for x in pr['at'] if t >= x)
        place(im, tight(pr), W / 2 + (60 if n % 2 else -60) * ease(clamp((t - last) / 0.4)) + 700 * (1 - pin), 540, h, rot=(2 if n % 2 else -2))
        receipt(im, pr, t, RX, RW, 860, pr['at'])

    def both(im, t):
        ImageDraw.Draw(im).rectangle((0, 60, W, 250), fill=(0, 0, 0, 255))
        text(im, spec.get('both_title', 'SAME 30 ML, TWO RECEIPTS'), W / 2, 155, fit(spec.get('both_title', ''), 84, 1000), WHITE)
        for k, pr in enumerate((A, B)):
            cx = 280 + 520 * k; pin = P(t, t_both + 0.1 * k, 0.3)
            place(im, tight(pr), cx, 470, fh(tight(pr), 440, 360) * (0.8 + 0.2 * pin) * (1.05 if (int((t - t_both) / 0.6) % 2 == k) else 1.0), rot=(-2 if k == 0 else 2))
            pd = ImageDraw.Draw(im); x0 = cx - 240; top = 720
            pd.rectangle((x0, top, x0 + 480, top + 420), fill=PAPERW + (255,)); pd.rounded_rectangle((x0 - 10, top - 22, x0 + 490, top + 6), radius=10, fill=(48, 50, 52, 255))
            for xx in range(x0, x0 + 480, 30): pd.polygon([(xx, top + 420), (xx + 15, top + 438), (xx + 30, top + 420)], fill=PAPERW + (255,))
            col = OX if k == 0 else TEAL
            text(im, pr['size'].upper(), cx, top + 70, 64, INK, 'sans:Bold', a=pin)
            text(im, pr['price'], cx, top + 170, 96, col, a=pin)
            text(im, pr['per_txt'], cx, top + 275, 72, col, 'sans:Bold', a=P(t, t_both + 0.35 + 0.15 * k, 0.25))
            text(im, '1 LINE', cx, top + 365, 64, INK, 'sans:Bold', a=P(t, t_both + 0.6 + 0.15 * k, 0.25))
        if t >= t_tot: stamp(im, spec['total']['text'], W / 2, 1300, 92, t, t_tot, OX, rot=-3)

    def endcard(im, t):
        t0 = t_q; y = 170
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 100, 1000), WHITE, t, t0 + 0.1 * k); y += 114
        hot = int(max(0, t - t0 - 0.8) / 0.5) % 2 if t >= t0 + 0.8 else -1
        for k, pr in enumerate((A, B)):
            cx = 290 + 500 * k
            place(im, up(pr), cx, 820, fh(up(pr), 470, 620) * (1 + 0.08 * (1 - P(t, t0, 0.3))) * (1.06 if hot == k else 1.0), rot=(-2 if k == 0 else 2))
            sticker(im, f"{pr['per_txt']}", cx, 1200, 76 if hot == k else 68, t, t0 + 0.25 + 0.1 * k, OX if k == 0 else TEAL, rot=(-4 if k == 0 else 4))
        if spec.get('end_stamp') and t >= t0 + 0.9: sticker(im, spec['end_stamp'], W / 2, 1360, 72, t, t0 + 0.9, OX, rot=-3)
        if spec.get('caveat'): _pill(im, spec['caveat'], W / 2, 1520, 64, (60, 62, 64), a=P(t, t0 + 0.6, 0.25))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.95, 1)
        elif t >= t_q: endcard(im, t)
        elif t >= t_both: both(im, t)
        elif t >= S(B['s_rx']): act(im, B, t)
        elif t >= S(A['s_rx']): act(im, A, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f


def layout_B3(spec, tl):
    """Cream page. A stake cold open (both real products + '$19 vs $24 / FIND THE COLLAGEN'), then each product gets
    its own receipt: the photo card owns the top, a big line counter (the receipt spine) tracks the label position,
    the first lines print on the spoken words, then the receipt fast-scrolls to the hunted ingredient and lands on
    the spoken number (stamp 'No. N of M'). A position ladder puts both labels side by side; end card = question.
    spec: stake [l1, l2], prods [{slug, brand, price, size, rows [display names, label order], hit, total, also,
          s_list, s_hit, words [regex per spoken row], land_word, side L|R}], ladder {s, header, marks}, q_s, question."""
    S = tl.s; end = tl.end; A, B = spec['prods']; t_q = S(spec['q_s']); ld = spec['ladder']
    t_b = tl.word(spec.get('b_word', r'^medicube'), 0.4, 1.2, before=S(1))
    t_c = tl.word(spec.get('c_word', r'collagen'), t_b + 0.3, S(1) - 0.7, before=S(1))       # stake stamp
    t_3 = min(t_c, tl.word(spec.get('shot3_word', r'^collagen'), t_b + 0.5, t_c, before=t_c) - 0.05)   # cut to the pair
    for pr in (A, B):
        s0, s1 = S(pr['s_list']), S(pr['s_list'] + 1); at = [s0 - 0.02]
        for k, w in enumerate(pr['words'][1:]):
            at.append(tl.word(w, at[-1] + 0.1, -1.0, before=s1) if w else -1.0)
        for k in range(len(at) - 1, 0, -1):                 # unspoken row: 0.3 s before the next one
            if at[k] < 0: at[k] = (at[k + 1] - 0.3) if k + 1 < len(at) else s1 - 0.4
        pr['at'] = at
        pr['t_s'] = S(pr['s_hit']) + 0.05
        pr['t_land'] = max(pr['t_s'] + 0.7, tl.word(pr['land_word'], pr['t_s'] + 0.4, pr['t_s'] + 1.1, before=S(pr['s_hit'] + 1)) - 0.05)
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.45, 'pop', 0.7); tl.fx(t_b, 'slam', 0.8); tl.fx(t_3, 'whoosh', 0.8); tl.fx(t_c, 'slam', 0.9)
    for pr in (A, B):
        tl.fx(S(pr['s_list']) - 0.05, 'whoosh')
        for x in pr['at']: tl.fx(x, 'print', 0.9)
        for k in range(8): tl.fx(pr['t_s'] + (pr['t_land'] - pr['t_s']) * k / 8, 'tick', 0.45)
        tl.fx(pr['t_land'], 'slam', 0.9)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 0.6, 'pop', 0.8); tl.fx(t_q + 1.1, 'pop', 0.8); tl.fx(t_q + 1.7, 'slam', 0.8); tl.fx(end - 0.2, 'ding', 0.6)
    RH = 100; RX = 40; RW = W - 80; RTOP = 910; RVIS = 5

    def receipt(im, pr, t):
        """rows printed so far (spoken rows on their words, then the fast scroll to the hit), last RVIS visible"""
        n_sp = len(pr['words']); hit = pr['hit']
        if t < pr['t_s']: n = sum(1 for x in pr['at'] if t >= x); prog = None
        else:
            prog = ease(clamp((t - pr['t_s']) / (pr['t_land'] - pr['t_s']))); n = min(hit, n_sp + int(round((hit - n_sp) * prog)))
        if n <= 0: return 0, prog
        last_at = pr['at'][n - 1] if n <= n_sp and t < pr['t_s'] else (pr['t_land'] if n == hit else t)
        feed = ease(clamp((t - last_at) / 0.25)) if (n <= n_sp and t < pr['t_s']) else 1.0   # the hit row lands at full strength
        rows = list(range(max(0, n - RVIS), n)); off = 0.0      # whole-row steps: a row is never cut in half
        ph = len(rows) * RH + 40
        paper = Image.new('RGBA', (RW, ph + 24), (0, 0, 0, 0)); pd = ImageDraw.Draw(paper)
        pd.rectangle((0, 0, RW, ph), fill=PAPERW + (255,))
        for xx in range(0, RW, 30): pd.polygon([(xx, ph), (xx + 15, ph + 18), (xx + 30, ph)], fill=PAPERW + (255,))
        for j, k in enumerate(rows):
            y = 20 + j * RH + RH / 2 - off; newest = k == n - 1
            name = pr['rows'][k]; num = k + 1
            is_hit = num == hit; is_also = num in [int(x) for x in pr.get('also', {})]
            scrolling = prog is not None and n < hit
            if is_hit: pd.rounded_rectangle((10, y - 46, RW - 10, y + 46), radius=14, fill=(246, 214, 200, 255))
            elif is_also: pd.rounded_rectangle((10, y - 46, RW - 10, y + 46), radius=14, fill=(206, 232, 228, 255))
            col = OX if is_hit else (TEAL if is_also else (INK if not scrolling else (90, 92, 88)))
            a = (feed if newest else 1.0) * (1.0 if (newest or is_also or is_hit or not (prog is None)) else 0.55 if j < len(rows) - 3 else 0.8)
            sc = (1 + 0.12 * (1 - feed)) if newest and not scrolling else 1.0
            text(paper, f"{num:02d}", 30, y, 68, col, 'sans:Bold', anchor='l', a=a)
            text(paper, name, 150, y, fit(name, 68, RW - 190, 'sans:SemiBold'), col, 'sans:Bold' if (is_hit or is_also) else 'sans:SemiBold', anchor='l', a=a, scale=sc)
            if newest and not scrolling:
                x = RW * ease(clamp((t - last_at) / 0.45))
                if 14 < x < RW - 2: pd.rectangle((12, y + 38, x, y + 44), fill=AMBER + (255,))
        _paste(im, paper, RX, RTOP)
        ImageDraw.Draw(im).rounded_rectangle((RX - 14, RTOP - 24, RX + RW + 14, RTOP + 8), radius=12, fill=INK + (255,))
        return n, prog

    def act(im, pr, t):
        """one product's receipt: card top (alternating side), counter = the receipt spine"""
        t0 = S(pr['s_list']); L_ = pr['side'] == 'L'
        n, prog = receipt(im, pr, t)
        shown = [x for x in pr['at'] if t >= x]; lastl = shown[-1] if shown else t0
        hop = len(shown) % 2
        ccx = 290 if L_ else W - 290; tcx = W - 260 if L_ else 260
        pin = ease(clamp((t - t0 + 0.3) / 0.35))           # the card is already settled ~0.05 s after the cut
        sl = pr['slug']; h = fh(sl, 540, 560) * (1 + 0.02 * (t - t0)) * (1 + 0.06 * (1 - P(t, lastl, 0.3)))
        if pr['t_s'] <= t: h *= 1 - 0.06 * ease(clamp((t - pr['t_s']) / 0.4))
        place(im, sl, ccx + (-1 if L_ else 1) * 650 * (1 - pin) + (12 if hop else -12), 590, h, rot=(1.5 if hop else -1.5))
        text(im, pr['brand'], W / 2, 150, fit(pr['brand'], 130, 1000), INK)
        _pill(im, f"{pr['price']} · {pr['size']}", tcx, 360, 64, OX if L_ else TEAL, a=pin)
        if prog is not None and n < pr['hit']:
            text(im, 'SCANNING', tcx, 560, 72, MUTED, 'sans:Bold'); text(im, '↓', tcx, 680, 110, MUTED, 'sans:Bold', scale=1 + 0.2 * math.sin(t * 20))
        elif n >= pr['hit']:
            text(im, 'COLLAGEN', tcx, 480, fit('COLLAGEN', 72, 470, 'sans:Bold'), OX, 'sans:Bold')
            stamp(im, f"No. {pr['hit']}", tcx, 620, 120, t, pr['t_land'] - 0.2, OX, rot=-5)
            text(im, f"of {pr['total']}", tcx, 770, 72, OX, 'sans:Bold', a=P(t, pr['t_land'] + 0.2, 0.2))
        else:
            nn = max(1, sum(1 for x in pr['at'] if t >= x + 0.12))      # steps only once its row has printed
            text(im, 'LINE', tcx, 450, 72, MUTED, 'sans:Bold')
            text(im, f"{nn}", tcx, 570, 170, INK, scale=1 + 0.15 * (1 - P(t, lastl + 0.12, 0.3)))
            text(im, f"OF {pr['total']}", tcx, 690, 76, INK, 'sans:Bold')
            _pill(im, 'COLLAGEN: ?', tcx, 810, 64, OX)

    def endcard(im, t):
        """question on top, then both labels on one scale (one step per list position): rail length = list length,
        dots at the niacinamide and collagen positions, the ingredient name between the rails at that height, the
        position pills outside; the highlight alternates every 0.5 s"""
        t0 = t_q; MX = max(A['total'], B['total']); y = 150
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 88, 1000)):
            slam(im, ' '.join(ln), W / 2, y, 88, INK, t, t0 + 0.1 * k); y += 100
        top, bot = 800, 1430; yp = lambda pos: top + (bot - top) * (pos - 1) / (MX - 1)
        XS = (270, 810)
        hot = int(max(0, t - t0 - 1.9) / 0.5) % 2 if t >= t0 + 1.9 else -1
        for k, pr in enumerate((A, B)):
            cx = XS[k]
            place(im, pr['slug'], cx, 530, fh(pr['slug'], 400, 330) * (1 + 0.08 * (1 - P(t, t0, 0.3))) * (1.07 if hot == k else 1.0))
            yb = top + (yp(pr['total']) - top) * ease(clamp((t - t0) / 0.35))
            ImageDraw.Draw(im).rounded_rectangle((cx - 11, top, cx + 11, max(top + 20, yb)), radius=11, fill=(120, 112, 98, 255))
            text(im, f"{pr['total']} LINES", cx, 742, 72, INK, 'sans:Bold', a=P(t, t0 + 0.15, 0.2))
        for (key, lab, colr, dt) in (('also', 'NIACINAMIDE', TEAL, 0.25), ('hit', 'COLLAGEN', OX, 0.6)):
            ys = []
            for k, pr in enumerate((A, B)):
                pos = int(list(pr['also'])[0]) if key == 'also' else pr['hit']; cx = XS[k]
                pp = P(t, t0 + dt + 0.15 * k, 0.25)
                if pp <= 0: continue
                yy = yp(pos); ys.append(yy); r = 26 * (1 + 0.4 * (1 - pp)) * ((1.35 + 0.15 * math.sin(t * 9)) if hot == k and colr == OX else 1)
                ImageDraw.Draw(im).ellipse((cx - r, yy - r, cx + r, yy + r), fill=colr + (255,))
                _pill(im, f"No. {pos}", cx + (-125 if k == 0 else 125), yy, 64, colr, a=pp)
            if ys: text(im, lab, W / 2, sum(ys) / len(ys), 64, colr, 'sans:Bold', a=P(t, t0 + dt, 0.25))
        if t >= t0 + 1.7: stamp(im, ld['stamp'], W / 2, 1060, 76, t, t0 + 1.7, OX, rot=-4)
        if ld.get('caveat') and t >= t0 + 1.2:            # fairness line on screen (order = amount, not effect)
            for k, ln in enumerate(ld['caveat']):
                rise(im, ln, W / 2, 1490 + 82 * k, max(64, fit(ln, 66, 1000, 'sans:Bold')), INK, t, t0 + 1.2 + 0.15 * k, 'sans:Bold')

    def f(t):
        im = bg(t, False)
        if t >= t_q:
            endcard(im, t); footer(im, spec['credit'], False); return im
        if t < S(1):                                       # ---- stake cold open: hard cuts, products huge
            hdr = lambda: (text(im, spec['stake'][0], W / 2, 150, fit(spec['stake'][0], 150, 1000), INK),
                           text(im, spec['stake'][1], W / 2, 290, fit(spec['stake'][1], 80, 1000, 'sans:Bold'), OX, 'sans:Bold') if t < t_c else
                           stamp(im, spec['stake'][1], W / 2, 290, 84, t, t_c, OX, rot=-3))
            if t < t_b:                                    # shot 1: both, Biodance leading (big), Medicube behind
                z = 1 + 0.04 * t; pu = 1 + 0.07 * (1 - P(t, 0, 0.3))
                place(im, B['slug'], 800, 1090, fh(B['slug'], 520, 640) * z, rot=3)
                place(im, A['slug'], 330, 790, fh(A['slug'], 640, 600) * z * pu, rot=-2)
                text(im, A['brand'], 330, 440, fit(A['brand'], 88, 560), INK)
                text(im, B['brand'], 860, 715, fit(B['brand'], 80, 380), INK)
                sticker(im, A['price'] + ' · ' + A['size'], 330, 1140, 72, t, -1, OX, rot=-5)
                t19 = tl.word(r'^19|^nineteen', 0.3, 0.8, before=t_b)
                if t >= t19: sticker(im, B['price'], 860, 720, 92, t, t19 + 0.35, TEAL, rot=6)
            elif t < t_3:                                  # shot 2: hard cut, Medicube fills the frame
                lt_ = t - t_b
                place(im, B['slug'], W / 2, 900, fh(B['slug'], 820, 800) * (1.04 + 0.04 * lt_), shadow=False)
                text(im, B['brand'], W / 2, 430, fit(B['brand'], 110, 1000), INK)
                sticker(im, B['price'] + ' · ' + B['size'], W / 2, 1390, 96, t, t_b, TEAL, rot=4)
            else:                                          # shot 3: side by side, the hunt is on
                lt_ = t - t_3
                for k, pr in enumerate((A, B)):
                    cx = 280 + 520 * k; h = fh(pr['slug'], 500, 640) * (1 + 0.05 * lt_)
                    place(im, pr['slug'], cx, 830, h, rot=(-2 if k == 0 else 2))
                    sticker(im, pr['price'], cx, 830 + h / 2 + 30, 92, t, t_3 + 0.1 * k, OX if k == 0 else TEAL, rot=-5 if k == 0 else 5)
                    text(im, pr['brand'], cx, 830 - h / 2 - 60, fit(pr['brand'], 80, 480), INK)
            hdr()
            footer(im, spec['credit'], False); return im
        if t < S(B['s_list']): act(im, A, t)
        else: act(im, B, t)
        footer(im, spec['credit'], False); return im
    return f


def _check(im, cx, cy, r, col, p=1.0, width=12):
    """hand-drawn check mark (the fonts have no check glyph), drawn over p 0..1"""
    if p <= 0: return
    a = (cx - r, cy); b = (cx - r * 0.3, cy + r * 0.7); c = (cx + r, cy - r * 0.8)
    d = ImageDraw.Draw(im)
    if p < 0.4: q = p / 0.4; d.line([a, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], fill=col + (255,), width=width); return
    q = (p - 0.4) / 0.6; d.line([a, b, (b[0] + (c[0] - b[0]) * q, b[1] + (c[1] - b[1]) * q)], fill=col + (255,), width=width, joint='curve')


def _cross(im, cx, cy, r, col, p=1.0, width=12):
    if p <= 0: return
    d = ImageDraw.Draw(im); q1 = clamp(p / 0.5); q2 = clamp((p - 0.5) / 0.5)
    d.line([(cx - r, cy - r), (cx - r + 2 * r * q1, cy - r + 2 * r * q1)], fill=col + (255,), width=width)
    if q2 > 0: d.line([(cx + r, cy - r), (cx + r - 2 * r * q2, cy - r + 2 * r * q2)], fill=col + (255,), width=width)


def layout_B4(spec, tl):
    """B4 'label match' (receipt family, cream page). Cold open: both real jars + both prices + the stake ('$390 vs
    $10.49 / SAME BASE?'), hard cut on each brand word. Act 1: the short label (B) prints as a receipt; each spoken
    ingredient gets a drawn check and the long label's line number (the MATCH counter = receipt spine); the misses get
    crossed. Act 2: the long label (A) scrolls from its No. 1 (what B lacks) to its last line, shared lines flashing.
    Act 3: per-unit bars (values only once settled). End: question, both jars, per-unit pills, the shared list, the
    caveat, alternating highlight; the last 0.5 s cuts back to the frame-0 composition so a replay loops.
    spec: stake [l1, l2], a {slug, brand, price, size, per, total, first, rows_hit {line: name}}, b {slug, brand, price,
    size, per, rows [{name, a_line|null, word}]}, s_b, s_match, s_all, s_miss, s_a, s_per, q_s, question, unit,
    ratio, caveat [lines], end_title, b_word, price_b_word, a_first_word, credit"""
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; t_q = S(spec['q_s'])
    t_bw = tl.word(spec.get('b_word', r'^aquaphor'), 0.5, 1.1, before=S(1))           # brand word B: hard cut
    t_pb = tl.word(spec.get('price_b_word', r'^\$?10|^ten'), t_bw + 0.2, t_bw + 0.6, before=S(1))   # its price: side by side
    t_pb = max(t_pb, t_bw + 0.45)
    rows = B['rows']; nr = len(rows)
    s1, s2 = S(spec['s_b']), S(spec['s_b'] + 1)
    t_print = [s1 + 0.15 + (min(s2, s1 + 1.6) - s1 - 0.3) * k / max(1, nr - 1) for k in range(nr)]
    sm0, sm1 = S(spec['s_match']), S(spec['s_match'] + 1); hit_t = {}; last = sm0 - 0.12
    for k, r in enumerate(rows):
        if r.get('a_line'):
            x = tl.word(r['word'], last + 0.08, -1.0, before=sm1 + 0.3)
            hit_t[k] = x if x > 0 else None; last = max(last, x if x > 0 else last)
    ks = [k for k in hit_t]                                   # unheard words: spread inside the sentence
    for j, k in enumerate(ks):
        if hit_t[k] is None: hit_t[k] = sm0 + (sm1 - sm0) * (j + 0.5) / len(ks)
    for j in range(1, len(ks)): hit_t[ks[j]] = max(hit_t[ks[j]], hit_t[ks[j - 1]] + 0.25)
    t_all = S(spec['s_all']); t_miss = S(spec['s_miss']); t_a = S(spec['s_a']); t_per = S(spec['s_per'])
    miss = [k for k, r in enumerate(rows) if not r.get('a_line')]
    miss_t = {k: t_miss + 0.1 + 0.45 * j for j, k in enumerate(miss)}
    for j, k in enumerate(miss):
        w = rows[k].get('word')
        if w: miss_t[k] = max(t_miss + 0.05, tl.word(w, t_miss - 0.1, miss_t[k], before=t_a) - 0.05)
    t_alg = tl.word(spec.get('a_first_word', r'^alga'), t_a, t_a + 0.4, before=S(spec['s_a'] + 1)) - 0.05
    t_scan = max(t_alg + 0.9, tl.word(spec.get('a_more_word', r'more'), t_alg + 0.3, t_alg + 1.4, before=t_per) - 0.9)
    t_land = max(t_scan + 0.8, t_per - 0.35)
    t_pa = tl.word(spec.get('per_a_word', r'^\$?195|^one|^hundred'), t_per + 0.2, t_per + 0.8, before=t_q)
    t_pbw = tl.word(spec.get('per_b_word', r'^\$?3|^three'), t_pa + 0.3, t_pa + 1.0, before=t_q + 0.3)
    loop_t = end - 0.5
    t_ap = tl.word(spec.get('price_a_word', r'^\$?390|^three'), 0.2, 0.75, before=t_bw)
    # SFX
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.5, 'pop', 0.7); tl.fx(t_bw, 'slam', 0.8); tl.fx(t_pb, 'whoosh', 0.7); tl.fx(t_pb + 0.25, 'slam', 0.9)
    tl.fx(s1 - 0.05, 'whoosh')
    for x in t_print: tl.fx(x, 'print', 0.8)
    for k in ks: tl.fx(hit_t[k], 'pop', 0.8)
    tl.fx(t_all + 0.1, 'slam', 0.9)
    for k in miss: tl.fx(miss_t[k], 'tick', 0.9)
    tl.fx(t_a - 0.05, 'whoosh'); tl.fx(t_alg, 'slam', 0.8)
    for j in range(8): tl.fx(t_scan + (t_land - t_scan) * j / 8, 'tick', 0.45)
    tl.fx(t_land, 'slam', 0.8); tl.fx(t_per - 0.05, 'whoosh'); tl.fx(t_pa, 'pop', 0.8); tl.fx(t_pbw, 'pop', 0.8)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 0.3, 'slam', 0.9); tl.fx(loop_t, 'whoosh', 0.6)

    def cold(im, t, shot=None):
        """frame-0 stake: both jars big, both prices, the gap word; hard cuts on brand B and on its price"""
        shot = shot or (1 if t < t_bw else 2 if t < t_pb else 3)
        if shot == 1:
            z = 1 + 0.05 * t; pu = 1 + 0.07 * (1 - P(t, 0, 0.3)) + 0.08 * (1 - P(t, t_ap, 0.35)) * (t >= t_ap)
            lift = -40 * (1 - P(t, t_ap, 0.35)) * (t >= t_ap)
            place(im, B['slug'], 800, 1150, fh(B['slug'], 540, 420) * z, rot=3)
            place(im, A['slug'], 350, 760 + lift, fh(A['slug'], 680, 660) * z * pu, rot=-2)
            sticker(im, f"{A['price']} · {A['size']}", 250, 1140, 76, t, -1, OX, rot=-5)
            sticker(im, f"{B['price']} · {B['size']}", 800, 1430, 76, t, 0.45 if t < 2 else -1, TEAL, rot=5)
        elif shot == 2:
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 860, fh(B['slug'], 980, 760) * (1.03 + 0.05 * lt_), rot=1)
            text(im, B['brand'], W / 2, 450, fit(B['brand'], 130, 1000), INK)
            sticker(im, f"{B['price']} · {B['size']}", W / 2, 1300, 100, t, t_bw, TEAL, rot=4)
        else:
            lt_ = t - t_pb
            for k, pr in enumerate((A, B)):
                cx = 285 + 510 * k; h = fh(pr['slug'], 480, 560) * (1 + 0.05 * lt_)
                place(im, pr['slug'], cx, 830, h, rot=(-2 if k == 0 else 2))
                sticker(im, pr['price'], cx, 830 + h / 2 + 70, 100, t, t_pb + 0.08 * k, OX if k == 0 else TEAL, rot=-5 if k == 0 else 5)
                text(im, pr['size'], cx, 830 + h / 2 + 190, 72, INK, 'sans:Bold')
        text(im, spec['stake'][0], W / 2, 150, fit(spec['stake'][0], 150, 1000), INK)
        if shot == 3: stamp(im, spec['stake'][1], W / 2, 300, 96, t, t_pb + 0.15, OX, rot=-3)
        else: text(im, spec['stake'][1], W / 2, 300, fit(spec['stake'][1], 92, 1000, 'sans:Bold'), OX, 'sans:Bold')

    RX, RW, RT, RH = 40, 1000, 560, 100
    def act_b(im, t):
        """B's whole label as a receipt; checks + A's line numbers on the spoken words; misses crossed"""
        text(im, spec.get('b_title', f"{B['brand']}'S LABEL"), W / 2, 140, fit(spec.get('b_title', ''), 100, 1000), INK)
        pin = P(t, s1 - 0.3, 0.35)
        place(im, B['slug'], 265, 330, fh(B['slug'], 360, 230) * (1 + 0.02 * (t - s1)), rot=-2 * pin + (1 - pin) * -8)
        _pill(im, f"{B['price']} · {B['size']}", 265, 480, 64, TEAL, a=pin)
        n_ok = sum(1 for k in ks if t >= hit_t[k] + 0.12)
        hot = t >= sm0 - 0.1
        lab = 'ON LA MER’S LIST' if hot else 'LINES'
        text(im, spec.get('spine_label', lab) if hot else 'LINES', 760, 290, fit(spec.get('spine_label', lab), 66, 600, 'sans:Bold') if hot else 66, MUTED if not hot else TEAL, 'sans:Bold')
        val = (f"{n_ok} OF {nr}" if hot else f"{sum(1 for x in t_print if t >= x + 0.1)}")
        bump = 1 + 0.18 * (1 - P(t, max([hit_t[k] + 0.12 for k in ks if t >= hit_t[k] + 0.12] or [0]), 0.3))
        text(im, val, 760, 410, 120, TEAL if hot else INK, scale=bump if hot else 1.0)
        pd = ImageDraw.Draw(im)
        n = sum(1 for x in t_print if t >= x)
        ph = RH * nr + 150
        pd.rectangle((RX, RT - 20, RX + RW, RT - 20 + ph), fill=PAPERW + (255,))
        for xx in range(RX, RX + RW, 30): pd.polygon([(xx, RT - 20 + ph), (xx + 15, RT - 2 + ph), (xx + 30, RT - 20 + ph)], fill=PAPERW + (255,))
        pd.rounded_rectangle((RX - 14, RT - 44, RX + RW + 14, RT - 12), radius=12, fill=INK + (255,))
        if t >= sm0 - 0.1: text(im, spec.get('col_head', 'LA MER LINE'), RX + RW - 20, RT + 36, 64, TEAL, 'sans:Bold', anchor='r', a=P(t, sm0 - 0.1, 0.25))
        y0 = RT + 126 + (0 if t >= sm0 - 0.1 else -50)
        for k in range(n):
            r = rows[k]; y = y0 + k * RH; feed = P(t, t_print[k], 0.2)
            ok = k in hit_t and t >= hit_t[k]; bad = k in miss_t and t >= miss_t[k]
            if ok: pd.rounded_rectangle((RX + 10, y - 50, RX + RW - 10, y + 50), radius=14, fill=(206, 232, 228, 255))
            if bad: pd.rounded_rectangle((RX + 10, y - 50, RX + RW - 10, y + 50), radius=14, fill=(246, 214, 200, 255))
            col = TEAL if ok else (OX if bad else INK)
            text(im, f"{k + 1}", RX + 40, y, 66, col, 'sans:Bold', a=feed)
            nm = r['name']; nw = text(im, nm, RX + 110, y, fit(nm, 66, 600, 'sans:Bold'), col, 'sans:Bold', anchor='l', a=feed)
            if ok:
                pp = P(t, hit_t[k], 0.3)
                _check(im, RX + RW - 195, y, 26, TEAL, pp)
                _pill(im, f"{r['a_line']}", RX + RW - 80 + 60 * (1 - pp), y, 64, TEAL, a=pp)
            if bad:
                pp = P(t, miss_t[k], 0.3)
                _cross(im, RX + RW - 195, y, 22, OX, pp)
                text(im, spec.get('miss_word', '—'), RX + RW - 80, y, 64, OX, 'sans:Bold', a=pp)
                if pp > 0: pd.line((RX + 110, y + 4, RX + 110 + max(0, nw - 16) * pp, y + 4), fill=OX + (255,), width=6)
        if t >= t_all + 0.1 and t < t_miss + 0.35:
            stamp(im, spec.get('all_stamp', '5 OF 7 ON BOTH'), W / 2, RT + 126 + nr * RH + 50, 76, t, t_all + 0.1, TEAL, rot=-3)

    def act_a(im, t):
        """A's long label: No. 1 (B doesn't list it) big, then a whole-row scroll to the last line, shared lines teal"""
        text(im, spec.get('a_title', f"{A['brand']}'S LABEL"), W / 2, 140, fit(spec.get('a_title', ''), 100, 1000), INK)
        pin = P(t, t_a - 0.3, 0.35)
        place(im, A['slug'], 250, 420, fh(A['slug'], 380, 380) * (1 + 0.025 * (t - t_a)) * (1 + 0.06 * (1 - P(t, t_alg, 0.3))), rot=-2 + 8 * (1 - pin))
        _pill(im, f"{A['price']} · {A['size']}", 250, 650, 64, OX, a=pin)
        tot = A['total']
        if t < t_scan:
            text(im, 'LINE', 790, 300, 72, MUTED, 'sans:Bold'); text(im, '1', 790, 430, 170, OX, scale=1 + 0.15 * (1 - P(t, t_alg, 0.3)))
            text(im, f"OF {tot}", 790, 560, 76, INK, 'sans:Bold')
            pa = P(t, t_alg + 0.15, 0.25)
            text(im, 'NOT IN', 790, 640, 64, OX, 'sans:Bold', a=pa); text(im, 'AQUAPHOR', 790, 705, 64, OX, 'sans:Bold', a=pa)
        elif t < t_land:
            text(im, 'SCANNING', 790, 400, 72, MUTED, 'sans:Bold'); text(im, '↓', 790, 520, 110, MUTED, 'sans:Bold', scale=1 + 0.2 * math.sin(t * 20))
        else:
            text(im, f"{tot}", 790, 360, 170, INK, scale=1 + 0.15 * (1 - P(t, t_land, 0.3)))
            text(im, 'LINES', 790, 490, 76, INK, 'sans:Bold')
            _pill(im, spec.get('a_extra', ''), 790, 600, 64, OX, a=P(t, t_land + 0.15, 0.25))
        prog = ease(clamp((t - t_scan) / (t_land - t_scan))) if t >= t_scan else 0.0
        n = max(6, int(round(6 + (tot - 6) * prog)))
        VIS = 6; rws = list(range(max(1, n - VIS + 1), n + 1))
        pd = ImageDraw.Draw(im); top = 790
        pd.rectangle((RX, top - 20, RX + RW, top + VIS * RH + 20), fill=PAPERW + (255,))
        pd.rounded_rectangle((RX - 14, top - 44, RX + RW + 14, top - 12), radius=12, fill=INK + (255,))
        names = A['lines']
        for j, num in enumerate(rws):
            y = top + 50 + j * RH; nm = names[num - 1]
            shared = str(num) in A['rows_hit']; first = num == 1
            if first: pd.rounded_rectangle((RX + 10, y - 50, RX + RW - 10, y + 50), radius=14, fill=(250, 226, 190, 255))
            elif shared: pd.rounded_rectangle((RX + 10, y - 50, RX + RW - 10, y + 50), radius=14, fill=(206, 232, 228, 255))
            col = AMBER_D if first else (TEAL if shared else (INK if prog in (0.0, 1.0) else (90, 92, 88)))
            text(im, f"{num:02d}", RX + 22, y, 64, col, 'sans:Bold', anchor='l')
            text(im, nm, RX + 132, y, fit(nm, 64, RW - 145, 'sans:Bold' if (first or shared) else 'sans:SemiBold'), col, 'sans:Bold' if (first or shared) else 'sans:SemiBold', anchor='l')
        if t < t_scan and t >= t_alg:
            pass

    def act_per(im, t):
        text(im, spec.get('per_title', 'PER OUNCE'), W / 2, 170, 120, INK)
        mx = max(A['per'], B['per']); BW = 960
        for k, (pr, tt, col) in enumerate(((A, t_pa, OX), (B, t_pbw, TEAL))):
            y = 520 + 470 * k; g = ease(clamp((t - (t_per + 0.15 + 0.25 * k)) / 0.5))
            place(im, pr['slug'], 220, y - 60, fh(pr['slug'], 300, 230) * (1 + 0.05 * (1 - P(t, tt, 0.3))), rot=(-2 if k == 0 else 2))
            text(im, pr['brand'], 420, y - 120, fit(pr['brand'], 80, 600), INK, anchor='l')
            _bar(im, 60, y + 110, max(24, BW * pr['per'] / mx * g), 70, col)
            tv = min(tt, t_per + 0.15 + 0.25 * k + 0.3)
            if t >= tv:
                text(im, pr['per_txt'], 420, y - 10, 96, col, 'sans:Bold', anchor='l', scale=1 + 0.15 * (1 - P(t, tv, 0.25)))
        if t >= t_pbw + 0.35: stamp(im, spec['ratio'], W / 2, 1330, 84, t, t_pbw + 0.35, OX, rot=-3)

    def endcard(im, t):
        t0 = t_q; y = 140
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 100, 1000), INK, t, t0 + 0.1 * k); y += 112
        hot = int(max(0, t - t0 - 0.9) / 0.5) % 2 if t >= t0 + 0.9 else -1
        for k, pr in enumerate((A, B)):
            cx = 285 + 510 * k
            place(im, pr['slug'], cx, 545, fh(pr['slug'], 420, 300) * (1 + 0.08 * (1 - P(t, t0, 0.3))) * (1.06 if hot == k else 1.0), rot=(-2 if k == 0 else 2))
            _pill(im, pr['per_txt'], cx, 755, 72 if hot == k else 64, OX if k == 0 else TEAL, a=P(t, t0 + 0.2 + 0.1 * k, 0.25))
        pd = ImageDraw.Draw(im); top = 850
        pd.rounded_rectangle((60, top, W - 60, top + 600), radius=26, fill=PAPERW + (255,), outline=RULE + (255,), width=4)
        text(im, spec.get('end_title', 'ON BOTH LABELS'), W / 2, top + 60, 72, TEAL, 'sans:Bold', a=P(t, t0 + 0.3, 0.25))
        sh = spec['shared']; hl = int(max(0, t - t0 - 0.9) / 0.5) % len(sh) if t >= t0 + 0.9 else -1
        for j, nm in enumerate(sh):
            cx = W / 2; yy = top + 155 + j * 96
            pp = P(t, t0 + 0.4 + 0.08 * j, 0.25)
            _pill(im, nm, cx, yy, 64, TEAL if hl == j else (120, 112, 98), a=pp)
        for k, ln in enumerate(spec.get('caveat', [])):
            rise(im, ln, W / 2, 1520 + 84 * k, 66, INK, t, t0 + 0.6 + 0.15 * k, 'sans:Bold')

    def f(t):
        im = bg(t, False)
        if t >= loop_t:                                    # loop: back to the frame-0 composition
            cold(im, 0.9, 1); footer(im, spec['credit'], False); return im
        if t >= t_q: endcard(im, t)
        elif t >= t_per: act_per(im, t)
        elif t >= t_a: act_a(im, t)
        elif t >= s1: act_b(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], False); return im
    return f


# ============================================================ layout C: ingredient X-ray
def layout_C(spec, tl):
    if spec.get('variant') == 'C3': return layout_C3(spec, tl)
    if spec.get('variant') == 'C5': return layout_C5(spec, tl)
    if spec.get('variant') == 'C4': return layout_C4(spec, tl)
    if spec.get('variant') == 'C6':                  # Dec 21: 'ceramide ladder' (kit/lib/v3_c6.py)
        from v3_c6 import layout_C6; return layout_C6(spec, tl, globals())
    if spec.get('variant') == 'C7':                  # Dec 23: 'index card' (kit/lib/v3_c7.py)
        from v3_c7 import layout_C7; return layout_C7(spec, tl, globals())
    S = tl.s; end = tl.end; L, R = dict(spec['left']), dict(spec['right'])
    L['hit_t'] = tl.word(L.get('hit_word', r'^10\b|^ten'), S(3), S(3) + 1.0, before=S(4))
    R['hit_t'] = tl.word(R.get('hit_word', r'^4\b|^four'), S(4) + R.get('hit_after', 1.5), S(4) + 3.0, before=S(5))
    C2 = spec.get('variant') == 'C2'                      # C2: cream page, list panel on top, the real product big below it
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.35, 'pop', 0.7); tl.fx(S(1) + 0.2, 'whoosh', 1.0)
    tl.fx(S(2) - 0.05, 'whoosh')
    for k in range(L['hit'] - 1): tl.fx(S(2) + (S(3) - S(2)) * 0.9 * k / (L['hit'] - 1), 'tick', 0.7)
    tl.fx(S(4) - 0.05, 'whoosh')
    for k in range(R['hit'] - 1): tl.fx(S(4) + 0.3 + 0.45 * k, 'tick', 0.7)
    tl.fx(R['hit_t'] + 0.5, 'slam', 0.9); tl.fx(L['hit_t'] + 0.5, 'slam', 0.9)
    tl.fx(S(5) - 0.05, 'whoosh'); tl.fx(S(5) + 0.2, 'pop'); tl.fx(S(5) + 0.6, 'pop')
    tl.fx(S(7) - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)

    def ilist(im, t, P_, t0, t1, side_x, title_col):
        """the real product at full size on top (pushing in a step per row); the real INCI list on a solid panel below,
        a 5-row window that scrolls as rows are spoken, the current row big, read rows in cream."""
        items = P_['ingredients'][:P_['hit'] + (0 if C2 else 2)]; n = P_['hit']; hit_t = P_['hit_t']
        times = []
        for k in range(len(items)):
            if k < n - 1: times.append(t0 + 0.2 + (hit_t - 0.5 - t0 - 0.2) * k / max(1, n - 2))
            elif k == n - 1: times.append(hit_t)
            else: times.append(hit_t + 0.6 + 0.3 * (k - n))
        for k, rw in enumerate(P_.get('row_words', [])[:n - 1]):   # rows land on the spoken word
            times[k] = tl.word(rw, t0 - 0.1, times[k], before=hit_t)
        shown = [k for k in range(len(items)) if t >= times[k]]; cur = shown[-1] if shown else -1; step = len(shown)
        hc = INK if C2 else WHITE
        if not C2: place(im, P_['slug'], W / 2 + (1 if step % 2 else -1) * 30, 530, fh(P_['slug'], 600, 400) * (1 + 0.03 * step))
        text(im, P_['brand'].upper(), W / 2, 80, fit(P_['brand'].upper(), 84, 1000), hc)
        tg = P_.get('tag', P_['price']).split(' · ', 1)
        text(im, tg[0], W / 2, 160, fit(tg[0], 76 if C2 else 64, 1000, 'sans:Bold'), hc, 'sans:Bold')
        if len(tg) > 1: text(im, tg[1], W / 2, 240, 76 if C2 else 64, AMBER_D if C2 else AMBER, 'sans:Bold')
        py0, py1, RH = (290, 900, 116) if C2 else (880, 1470, 112)
        if C2:                                           # the panel grows with the rows; the product fills what's left
            nwin = min(5, max(1, step)); grow = ease(clamp((t - (times[cur] if cur >= 0 else t0)) / 0.25)) if cur >= 0 else 1
            py1 = py0 + 40 + int((nwin - 1 + grow) * RH) + 20
            fy0 = py1 + 40; ph_ = min(760, 1480 - fy0)
            place(im, P_['slug'], W / 2 + (1 if step % 2 else -1) * 30, fy0 + ph_ / 2, fh(P_['slug'], 760, ph_) * (1 + 0.04 * (1 - P(t, times[cur] if cur >= 0 else t0, 0.3))), rot=(2 if step % 2 else -2))
        ImageDraw.Draw(im).rounded_rectangle((30, py0, W - 30, py1), radius=28, fill=(28, 31, 34, 250))
        win = shown[-5:]
        for j, k in enumerate(win):
            y = py0 + 60 + j * RH; is_hit = k == n - 1; is_cur = k == cur
            nm = P_.get('short', {}).get(str(k + 1), items[k])
            sc = 1 + 0.12 * (1 - P(t, times[k], 0.3)) if is_cur else 1
            is_also = (k + 1) in P_.get('also', [])
            if is_hit: ImageDraw.Draw(im).rounded_rectangle((50, y - 50, W - 50, y + 50), radius=16, fill=(246, 224, 192, 255))
            elif is_also: ImageDraw.Draw(im).rounded_rectangle((50, y - 50, W - 50, y + 50), radius=16, outline=AMBER + (255,), width=5)
            elif is_cur: ImageDraw.Draw(im).rectangle((50, y + 44, 50 + (W - 100) * ease(clamp((t - times[k]) / 0.3)), y + 49), fill=AMBER + (255,))
            col = OX if is_hit else ((255, 255, 252) if is_cur else (214, 208, 196))
            RS = 80 if C2 else 72
            text(im, f"{k + 1}", 140, y, RS, OX if is_hit else AMBER, 'bod:700-normal', anchor='r', scale=sc)
            text(im, nm, 180, y, fit(nm, RS, (860 if C2 else 700) if is_hit else 860, 'bod:700-normal'), INK if is_hit else col, 'bod:700-normal', anchor='l', scale=sc)
            if is_hit and not C2: stamp(im, f"#{n}", 960, y, 84, t, times[k] + 0.3, OX, rot=-6)

    t_o = tl.word(r'^the$|^ordinary', 1.2, 2.4, before=S(1)); tl.fx(t_o, 'slam', 0.8); tl.fx(t_o + 1.1, 'whoosh', 0.7); tl.fx(1.15, 'slam', 0.7)
    t_sh = S(5) + spec.get('share_delay', 0.0); t_pm = S(6) + 0.1
    tl.fx(t_pm - 0.05, 'whoosh'); tl.fx(t_pm + 0.1, 'tick'); tl.fx(t_pm + 0.35, 'tick'); tl.fx(S(7) + 0.6, 'slam', 0.7)

    def f(t):
        if 1.15 <= t < t_o:                                  # ---- cut 2: tight on Protini
            im = bg(t, True); lt_ = t - 1.15
            place(im, L['slug'], W / 2, 900, fh(L['slug'], 1000, 1100) * (1 + 0.05 * lt_), shadow=False)
            sticker(im, L['price'] + ' · ' + L.get('size', '50 ML'), W / 2, 260, 110, t, 1.15, OX, rot=-4)
            footer(im, spec['credit'], True); return im
        if t_o <= t < min(t_o + 1.1, S(1) - 0.6):            # ---- cut 3: tight on The Ordinary
            im = bg(t, True); lt_ = t - t_o
            place(im, R['slug'], W / 2, 860, fh(R['slug'], 900, 1150) * (1 + 0.05 * lt_), shadow=False)
            sticker(im, R['price'] + ' · ' + R.get('size', '30 ML'), W / 2, 1400, 110, t, t_o, TEAL, rot=4)
            footer(im, spec['credit'], True); return im
        if t < S(1):                                         # ---- cold open / back to both: prices from frame 0
            im = bg(t, True); z = 1 + 0.05 * t; po = 0
            pl = 0.1 * (1 - P(t, 1.0, 0.3)) if t >= 1.0 else 0
            place(im, L['slug'], 290, 790, fh(L['slug'], 470, 560 if C2 else 460) * z * (1 + pl))
            place(im, R['slug'], 810, 800, fh(R['slug'], 420 if C2 else 360, 560 if C2 else 540) * z, rot=-3)
            text(im, L['brand'].upper(), W / 2, 200, fit(L['brand'].upper(), 130, 1000), WHITE, scale=1 + 0.06 * (1 - P(t, 0, 0.3)), a=1 - 0.3 * po)
            t53 = tl.word(L.get('price_word', r'^\$?\d'), 0.3, 0.8, before=t_o) if C2 else 99
            sticker(im, L['price'], 280, 350, 84 if t < t53 else 104, t, -1 if t < t53 else t53, OX, rot=-6)
            text(im, R['brand'].upper(), W / 2, 1290, fit(R['brand'].upper(), 130, 1000), WHITE, scale=(1 + 0.1 * (1 - P(t, t_o, 0.3))) if t >= t_o else 1)
            sticker(im, R['price'], 800, 1430, 84 if t < t_o else 96, t, -1 if t < t_o else t_o, TEAL, rot=6)
            if t >= 0.35: ImageDraw.Draw(im).ellipse((620 - 70, 980 - 70, 620 + 70, 980 + 70), fill=INK + (255,), outline=AMBER + (255,), width=5)
            slam(im, 'vs', 620, 970, 106, AMBER, t, 0.35, 'bod:600-italic')
            if C2:                                       # C2: a stamp lands on the spoken ingredient, then the question replaces it
                tn = tl.word(spec.get('cold_word', r'^niacin'), 0.2, 0.8, before=t_o)
                if tn <= t < t_o + 0.9: stamp(im, spec.get('cold_stamp', '10%'), W / 2, 1150, 72, t, tn, OX, rot=-3)
                if t >= t_o + 0.9: stamp(im, spec.get('cold_q', 'PEPTIDES?'), W / 2, 1150, 72, t, t_o + 0.9, AMBER, rot=-3)
            elif t > t_o + 0.9: stamp(im, spec.get('cold_q', 'PEPTIDES?'), W / 2, 1120, 72, t, t_o + 0.9, AMBER, rot=-3)
            footer(im, spec['credit'], True); return im
        if t < S(2):                                         # ---- x-ray sweep
            t0 = S(1); im = bg(t, True)
            place(im, L['slug'], 290, 790, fh(L['slug'], 460, 560)); place(im, R['slug'], 800, 800, fh(R['slug'], 380, 600))
            p = clamp((t - t0 - 0.1) / 1.0); x = -60 + (W + 120) * ease(p)
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            for g_, al in ((16, 40), (9, 90), (3, 255)): d.rectangle((x - g_, 300, x + g_, 1300), fill=AMBER + (al,))
            im.alpha_composite(ov)
            slam(im, 'X-RAY THE LABELS', W / 2, 200, 100, AMBER, t, t0)
            xq = spec.get('xray_q', 'WHERE ARE THE PEPTIDES?'); text(im, xq, W / 2, 1380, fit(xq, 84, 1000), WHITE, a=P(t, t0 + 0.6))
            footer(im, spec['credit'], True); return im
        if t < S(4):                                         # ---- left list
            im = bg(t, not C2); ilist(im, t, L, S(2), S(3), 0, INK)
            footer(im, spec['credit'], False); return im
        if t < t_sh:                                         # ---- right list, Protini's #10 stays pinned as proof
            im = bg(t, not C2); ilist(im, t, R, S(4), S(4) + 1.2, 1000, INK)
            if spec.get('pin', 1): sticker(im, spec.get('pin', f"PROTINI'S 1ST PEPTIDE: #{L['hit']}"), W / 2, 800, 64, t, S(4) + 0.2, OX, rot=-2)
            footer(im, spec['credit'], False); return im
        t_ord = t_pm if spec.get('no_card') else tl.word(spec.get('card_word', r'^order|^but'), t_sh + 0.6, t_sh + 1.4, before=S(6))
        if C2 and t_sh <= t < t_ord:                         # ---- C2: each product with its own No. 2 / No. 4 rows
            t0 = t_sh; im = bg(t, True)
            text(im, spec.get('share_title', ''), W / 2, 150, fit(spec.get('share_title', ''), 110, 1000), CREAM, scale=1 + 0.1 * (1 - P(t, t0, 0.25)))
            rise(im, spec.get('share_sub', ''), W / 2, 265, fit(spec.get('share_sub', ''), 84, 1000, 'sans:Bold'), AMBER, t, t0 + 0.25, 'sans:Bold', d=0.2)
            for k, (P_, rows) in enumerate(zip((L, R), spec['share_rows'])):
                yc = 640 + k * 540; ts = t0 + 0.05 * k - 0.1
                place(im, P_['slug'], 220, yc, fh(P_['slug'], 380, 480) * (1 + 0.03 * (t - t0)), rot=-2 if k == 0 else 2)
                d = ImageDraw.Draw(im); d.rounded_rectangle((430, yc - 200, W - 40, yc + 200), radius=24, fill=(28, 31, 34, 250))
                text(im, P_['brand'].upper(), 460, yc - 140, fit(P_['brand'].upper(), 64, 560, 'sans:Bold'), (200, 196, 186), 'sans:Bold', anchor='l')
                for j, (num, nm) in enumerate(rows):
                    y = yc - 30 + j * 130; tr = ts + 0.1 * j
                    if t < tr: continue
                    if j == 1: d.rounded_rectangle((445, y - 55, W - 55, y + 55), radius=16, fill=(246, 224, 192, 255))
                    text(im, f'#{num}', 470, y, 84, OX if j == 1 else AMBER, 'bod:700-normal', anchor='l', scale=1 + 0.12 * (1 - P(t, tr, 0.3)))
                    text(im, nm, 600, y, fit(nm, 76, 420, 'bod:700-normal'), INK if j == 1 else WHITE, 'bod:700-normal', anchor='l')
            footer(im, spec['credit'], True); return im
        if t_sh <= t < t_ord:                                # ---- shared peptides: linked, each lights up in turn
            t0 = t_sh; im = bg(t, True)
            sht = spec.get('share_title', 'THEY SHARE 2'); slam(im, sht, W / 2, 170, fit(sht, 110, 1000), AMBER, t, t0)
            if C2: place(im, L['slug'], 270 + 15 * (t - t0), 460, fh(L['slug'], 420, 400) * (1 + 0.02 * (t - t0)), rot=-3); place(im, R['slug'], 810 - 15 * (t - t0), 460, fh(R['slug'], 420, 400) * (1 + 0.02 * (t - t0)), rot=3)
            else: place(im, L['slug'], 250, 470, fh(L['slug'], 360, 320)); place(im, R['slug'], 830, 470, fh(R['slug'], 300, 340))
            shs = spec.get('share_sub', f"1ST PEPTIDE: #{L['hit']} vs #{R['hit']}"); text(im, shs, W / 2, 720, fit(shs, 80 if C2 else 72, 1000, 'sans:Bold'), WHITE, 'sans:Bold')
            d = ImageDraw.Draw(im); on = int(max(0, t - t0 - 0.6) / 0.5) % 2
            for k, sh in enumerate(spec['shared']):
                ts = t0 + 0.1 + 0.3 * k; y = 940 + k * 250
                if t < ts - 0.1: continue
                a = P(t, ts - 0.1, 0.2); lit = t >= t0 + 0.6 and on == k
                if lit: d.rounded_rectangle((40, y - 110, W - 40, y + 90), radius=22, fill=AMBER + (70,))
                text(im, f"#{sh['l']}", 130, y + 30, 96, AMBER if C2 else OX, a=a); text(im, f"#{sh['r']}", 950, y + 30, 96, CREAM if C2 else TEAL, a=a)
                p = ease(clamp((t - ts) / 0.35)); d.line((230, y + 30, 230 + 620 * p, y + 30), fill=AMBER + (255,), width=10 if lit else 6)
                text(im, sh['name'], W / 2, y - 50, fit(sh['name'], 80 if C2 else 72, 1000, 'sans:Bold'), WHITE, 'sans:Bold', a=a, scale=1.06 if lit else 1)
            footer(im, spec['credit'], True); return im
        if t < t_pm:                                         # ---- "order isn't strength" card
            t0 = t_ord; im = bg(t, False)
            c1, c2, c3 = spec.get('card', ['ORDER', "ISN'T STRENGTH", 'Peptides work in tiny amounts'])
            slam(im, c1, W / 2, 420, fit(c1, 170, 1000), INK, t, t0); slam(im, c2, W / 2, 600, fit(c2, 110, 1000), OX, t, t0 + 0.2)
            rise(im, c3, W / 2, 820, fit(c3, 72, 1000, 'sans:Bold'), INK, t, t0 + 0.5, 'sans:Bold')
            place(im, L['slug'], 300, 1170, fh(L['slug'], 380, 360)); place(im, R['slug'], 790, 1170, fh(R['slug'], 300, 380))
            footer(im, spec['credit'], False); return im
        if t < S(7):                                         # ---- per ml (beat 1), different formats (beat 2), the ratio (beat 3)
            t0 = t_pm; lt_ = t - t0
            if C2 and lt_ >= 1.5:                            # C2: per ml, then the ratio as a solid hero numeral
                im = bg(t, True)
                slam(im, spec.get('ratio_big', '2×'), W / 2, 430, 300, AMBER, t, t0 + 1.5)
                rise(im, 'THE PRICE PER ML', W / 2, 650, 84, WHITE, t, t0 + 1.65, 'sans:Bold')
                if spec.get('ratio_tag'): rise(im, spec['ratio_tag'], W / 2, 770, fit(spec['ratio_tag'], 76, 1000, 'sans:Bold'), AMBER, t, t0 + 1.8, 'sans:Bold')
                place(im, L['slug'], 290, 1170, fh(L['slug'], 440, 520) * (1 + 0.03 * (lt_ - 1.5)), rot=-3); place(im, R['slug'], 790, 1170, fh(R['slug'], 440, 520) * (1 + 0.03 * (lt_ - 1.5)), rot=3)
            elif lt_ < 1.4 or (C2 and lt_ < 1.5):
                im = bg(t, False); slam(im, 'PER ML', W / 2, 200, 110, INK, t, t0)
                for k, P_ in enumerate((L, R)):
                    cx = 290 + k * 500; ts = t0 + 0.05 + 0.15 * k
                    place(im, P_['slug'], cx, 640, fh(P_['slug'], 440, 560))
                    text(im, P_['per_fmt'].format(counter(t, ts, 0.18, 0, P_['per'])), cx, 1100, 96, OX if k == 0 else TEAL, 'sans:Bold', a=P(t, ts, 0.1))
            elif lt_ < 2.8:
                ft = spec.get('fmt_title', 'DIFFERENT FORMATS'); im = bg(t, True); slam(im, ft, W / 2, 220, fit(ft, 100, 1000), AMBER, t, t0 + 1.4)
                for k, P_ in enumerate((L, R)):
                    cx = 290 + k * 500; place(im, P_['slug'], cx, 700, fh(P_['slug'], 440, 600) * (1 + 0.04 * (lt_ - 1.4)))
                    text(im, P_['form'].upper(), cx, 1130, 96, WHITE)
            else:
                im = bg(t, False)
                slam(im, spec.get('ratio_big', '2×'), W / 2, 560, 300, OX, t, t0 + 2.8)
                rise(im, 'THE PRICE PER ML', W / 2, 820, 84, INK, t, t0 + 3.0, 'sans:Bold')
                place(im, L['slug'], 300, 1170, fh(L['slug'], 380, 360)); place(im, R['slug'], 790, 1170, fh(R['slug'], 300, 380))
            footer(im, spec['credit'], lt_ >= 1.4 and lt_ < 2.8); return im
        t0 = S(7); im = bg(t, True)                                  # ---- payoff + question
        for k, ln in enumerate(spec['payoff'].split('|')):
            slam(im, ln.strip(), W / 2, 180 + k * 100, fit(ln.strip(), 84, 1000, 'sans:Bold'), AMBER, t, t0 + 0.12 * k, 'sans:Bold')
        y = 470
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 112, 980)):
            slam(im, ' '.join(ln), W / 2, y, 112, WHITE, t, t0 + 0.3 + 0.15 * k); y += 132
        if C2:
            for k, P_ in enumerate((L, R)):
                cx = 290 + k * 500; place(im, P_['slug'], cx, 990, fh(P_['slug'], 420, 520), rot=-3 if k == 0 else 3)
                text(im, P_['per_fmt'].format(P_['per']), cx, 1320, 84, AMBER if k == 0 else CREAM, 'sans:Bold')
        else: place(im, L['slug'], 300, 1060, fh(L['slug'], 440, 460)); place(im, R['slug'], 800, 1070, fh(R['slug'], 360, 480))
        rise(im, 'Tell me below ↓', W / 2, 1430 if C2 else 1330, 76, AMBER, t, t0 + 1.2, 'sans:Bold')
        if spec.get('per_note'): text(im, spec['per_note'], W / 2, 1420, 64, (200, 196, 186), 'sans:Bold', a=P(t, t0 + 0.6))
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout C, variant C4: label barcode (short label vs long label, dark X-ray)
def layout_C4(spec, tl):
    """C4 'label barcode' (X-ray family, dark). Cold open: both real bottles + both prices + the stake, hard cut on
    brand B's word, then side by side. Act 1: A's whole (short) label as numbered X-ray tiles under its bottle; each
    spoken ingredient gets a check + B's line number; a related-form row gets an amber 'other form' tag. Act 2: B's
    long label as a barcode (one column per line, filling left to right), shared columns lit with their numbers, a line
    counter. Act 3: per-unit vertical columns (values only once settled) + ratio stamp. End: save card (both bottles,
    per-unit pills, the shared list, the related row, the caveat, alternating highlight); the last 0.5 s returns to
    frame 0 so a replay loops.
    spec: stake [l1, l2], a {slug, brand, price, size, per, per_txt, rows [{name, b_line|null, word, form?}]},
    b {slug, brand, price, size, per, per_txt, total, hits {line: 'teal'|'amber'}}, s_label, s_match, s_all, s_form,
    s_b, s_per, q_s, question, ratio, shared [..], form_line, caveat [..], credit, b_word, price_b_word, price_a_word"""
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; t_q = S(spec['q_s'])
    t_ap = tl.word(spec.get('price_a_word', r'^\$?95|^ninety'), 0.2, 0.8, before=S(1))
    t_bw = tl.word(spec.get('b_word', r'^the$|^ordinary'), t_ap + 0.2, t_ap + 0.7, before=S(1))
    t_pb = max(t_bw + 0.45, tl.word(spec.get('price_b_word', r'^\$?9|^nine'), t_bw + 0.2, t_bw + 0.7, before=S(1)))
    rows = A['rows']; nr = len(rows); s1 = S(spec['s_label']); s2 = S(spec['s_label'] + 1)
    t_print = [s1 + 0.2 + (min(s2, s1 + 1.6) - s1 - 0.35) * k / max(1, nr - 1) for k in range(nr)]
    sm0, sm1 = S(spec['s_match']), S(spec['s_match'] + 1); hit_t = {}; last = sm0 - 0.12
    for k, r in enumerate(rows):
        if r.get('b_line') and not r.get('form'):
            x = tl.word(r['word'], last + 0.08, -1.0, before=sm1 + 0.3); hit_t[k] = x if x > 0 else None; last = max(last, x if x > 0 else last)
    ks = list(hit_t)
    for j, k in enumerate(ks):
        if hit_t[k] is None: hit_t[k] = sm0 + (sm1 - sm0) * (j + 0.5) / len(ks)
    for j in range(1, len(ks)): hit_t[ks[j]] = max(hit_t[ks[j]], hit_t[ks[j - 1]] + 0.25)
    t_all = S(spec['s_all']); t_form = S(spec['s_form']); t_b = S(spec['s_b']); t_per = S(spec['s_per'])
    fk = [k for k, r in enumerate(rows) if r.get('form')]
    form_t = {k: max(t_form + 0.1, tl.word(rows[k].get('word', r'^panth'), t_form, t_form + 1.0, before=t_b) - 0.05) for k in fk}
    t_fill0 = t_b + 0.25; t_fill1 = max(t_fill0 + 0.8, tl.word(spec.get('total_word', r'^23|^twenty'), t_b + 0.4, t_b + 1.3, before=t_per) + 0.1)
    t_pa = tl.word(spec.get('per_a_word', r'^\$?3|^three'), t_per + 0.2, t_per + 0.9, before=t_q)
    t_pbw = tl.word(spec.get('per_b_word', r'^33|^thirty|^\$?0?\.33'), t_pa + 0.3, t_pa + 1.1, before=t_q + 0.3)
    loop_t = end - 0.5
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.45, 'pop', 0.7); tl.fx(t_bw, 'slam', 0.8); tl.fx(t_pb, 'whoosh', 0.7); tl.fx(t_pb + 0.2, 'slam', 0.9)
    tl.fx(s1 - 0.05, 'whoosh')
    for x in t_print: tl.fx(x, 'print', 0.8)
    for k in ks: tl.fx(hit_t[k], 'pop', 0.8)
    tl.fx(t_all + 0.1, 'slam', 0.9)
    for k in fk: tl.fx(form_t[k], 'pop', 0.9)
    tl.fx(t_b - 0.05, 'whoosh')
    for j in range(10): tl.fx(t_fill0 + (t_fill1 - t_fill0) * j / 10, 'tick', 0.45)
    tl.fx(t_fill1, 'slam', 0.8); tl.fx(t_per - 0.05, 'whoosh'); tl.fx(t_pa, 'pop', 0.8); tl.fx(t_pbw, 'pop', 0.8)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 0.3, 'slam', 0.9); tl.fx(loop_t, 'whoosh', 0.6)
    LIT = {'teal': TEAL, 'amber': AMBER}

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap - 0.05 else 4 if t < t_bw else 2 if t < t_pb else 3)
        t_mid = (t_ap + t_bw) / 2
        if shot == 4 and t < t_mid:                    # punch-in on A as its price is spoken
            lt_ = t - t_ap
            place(im, A['slug'], W / 2, 900, fh(A['slug'], 640, 1050) * (1.0 + 0.06 * lt_), rot=-1)
            sticker(im, f"{A['price']} · {A['size']}", W / 2, 1460, 104, t, t_ap - 0.05, OX, rot=-4)
        elif shot == 4:                                 # A's label close-up: the stake word lands on it
            lt_ = t - t_mid
            place(im, A['slug'], W / 2 + 30, 740, fh(A['slug'], 1150, 1650) * (1.0 + 0.04 * lt_), rot=2, shadow=False)
            stamp(im, spec.get('cold_close', '4 INGREDIENTS?'), W / 2, 1460, 100, t, t_mid, AMBER, rot=-4)
        elif shot == 1:                                   # A huge left, B tucked right: prices from frame 0
            z = 1 + 0.05 * t; pu = 1 + 0.08 * (1 - P(t, t_ap, 0.35)) * (t >= t_ap)
            place(im, B['slug'], 820, 930, fh(B['slug'], 380, 640) * z, rot=4)
            place(im, A['slug'], 360, 860, fh(A['slug'], 560, 900) * z * pu, rot=-2)
            sticker(im, f"{A['price']} · {A['size']}", 330, 1390, 84, t, -1, OX, rot=-5)
        elif shot == 2:                                 # hard cut: B alone, big
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 860, fh(B['slug'], 760, 900) * (1.03 + 0.05 * lt_), rot=1)
            sticker(im, f"{B['price']} · {B['size']}", W / 2, 1390, 100, t, t_bw, TEAL, rot=4)
        else:                                           # side by side
            lt_ = t - t_pb
            for k, pr in enumerate((A, B)):
                cx = 285 + 510 * k; h = fh(pr['slug'], 470, 760) * (1 + 0.05 * lt_)
                place(im, pr['slug'], cx, 800, h, rot=(-2 if k == 0 else 2))
                sticker(im, pr['price'], cx, 800 + h / 2 + 80, 100, t, t_pb + 0.08 * k, OX if k == 0 else TEAL, rot=-5 if k == 0 else 5)
        if shot == 4: ImageDraw.Draw(im).rectangle((0, 0, W, 360), fill=INK + (215,))
        text(im, spec['stake'][0], W / 2, 150, fit(spec['stake'][0], 150, 1000), WHITE)
        if shot == 4 and t >= (t_ap + t_bw) / 2: pass
        elif shot == 3: stamp(im, spec['stake'][1], W / 2, 300, 96, t, t_pb + 0.15, AMBER, rot=-3)
        else: text(im, spec['stake'][1], W / 2, 300, fit(spec['stake'][1], 92, 1000, 'sans:Bold'), AMBER, 'sans:Bold')

    TX, TW, TY, TH = 40, 1000, 590, 178
    def act_a(im, t):
        """A's whole label as X-ray tiles under the bottle; checks + B's line number on the spoken words"""
        ttl = spec.get('a_title', f"{A['brand']}: WHOLE LABEL"); text(im, ttl, W / 2, 100, fit(ttl, 92, 1000), WHITE)
        hot = t >= sm0 - 0.1
        place(im, A['slug'], 250, 370, fh(A['slug'], 300, 360) * (1 + 0.025 * (t - s1)), rot=-2)
        n_ok = sum(1 for k in ks if t >= hit_t[k] + 0.12)
        if not hot:
            text(im, f"{sum(1 for x in t_print if t >= x + 0.1)}", 760, 330, 200, AMBER, scale=1 + 0.15 * (1 - P(t, max([x + 0.1 for x in t_print if t >= x + 0.1] or [0]), 0.3)))
            text(im, 'ON THE LABEL', 760, 480, 72, WHITE, 'sans:Bold')
        else:
            lab = spec.get('spine_label', f"ON {B['brand']}'S LIST")
            text(im, f"{n_ok} OF {nr}", 760, 320, 150, TEAL if n_ok else WHITE, scale=1 + 0.18 * (1 - P(t, max([hit_t[k] + 0.12 for k in ks if t >= hit_t[k] + 0.12] or [0]), 0.3)))
            for j, ln in enumerate(_wrap_words(lab.split(), 68, 580)): text(im, ' '.join(ln), 750, 440 + 76 * j, 68, (200, 196, 186))
        d = ImageDraw.Draw(im)
        for k in range(nr):
            if t < t_print[k]: continue
            r = rows[k]; y = TY + 40 + k * TH + TH / 2 + 12; feed = P(t, t_print[k], 0.2)
            ok = k in hit_t and t >= hit_t[k]; fm = k in form_t and t >= form_t[k]
            fill = (22, 66, 62, 245) if ok else ((70, 52, 26, 245) if fm else (30, 33, 37, 245))
            d.rounded_rectangle((TX, y - TH / 2 + 10, TX + TW, y + TH / 2 - 10), radius=22, fill=fill, outline=(TEAL if ok else (AMBER if fm else (64, 66, 70))) + (255,), width=4)
            if t < t_print[k] + 0.25: d.rectangle((TX, y - 4, TX + TW * ease(clamp((t - t_print[k]) / 0.25)), y + 4), fill=AMBER + (160,))
            d.ellipse((TX + 25, y - 40, TX + 105, y + 40), fill=(AMBER if not ok else TEAL) + (255,))
            text(im, f"{k + 1}", TX + 65, y, 64, INK, 'sans:Bold', a=feed)
            nm = r['name']; text(im, nm, TX + 135, y, fit(nm, 68, 840, 'sans:Bold'), WHITE, 'sans:Bold', anchor='l', a=feed)
            if ok:
                pp = P(t, hit_t[k], 0.3); yt = y - TH / 2 + 10
                _pill(im, f"{spec.get('tab_word', 'No.')} {r['b_line']}", TX + TW - 150 + 60 * (1 - pp), yt, 64, TEAL, a=pp); _check(im, TX + TW - 330 + 60 * (1 - pp), yt, 24, (120, 220, 205), pp)
            if fm:
                pp = P(t, form_t[k], 0.3); _pill(im, f"{spec.get('tab_word', 'No.')} {r['b_line']}", TX + TW - 150 + 60 * (1 - pp), y - TH / 2 + 10, 64, AMBER_D, a=pp)
        yb = TY + 40 + nr * TH + 50
        if t_all + 0.1 <= t < t_form: stamp(im, spec.get('all_stamp', '3 OF 4 ON BOTH'), W / 2, yb, 76, t, t_all + 0.1, TEAL, rot=-3)
        if fk and t >= form_t[fk[0]]: stamp(im, spec.get('form_stamp', 'B5: OTHER FORM'), W / 2, yb, 76, t, form_t[fk[0]], AMBER_D, rot=3)

    BX0, BX1, BY0, BY1 = 60, 1020, 920, 1330
    def act_b(im, t):
        """B's long label as a barcode: one column per line, filling left to right; shared lines lit + numbered"""
        tot = B['total']; prog = ease(clamp((t - t_fill0) / (t_fill1 - t_fill0)))
        n = int(round(tot * prog)) if t >= t_fill0 else 0
        ttl = spec.get('b_title', f"{B['brand']}: WHOLE LABEL"); text(im, ttl, W / 2, 100, fit(ttl, 92, 1000), WHITE)
        place(im, B['slug'], 270, 480, fh(B['slug'], 340, 520) * (1 + 0.03 * (t - t_b)) * (1 + 0.06 * (1 - P(t, t_b, 0.3))), rot=2)
        text(im, f"{max(n, 0)}", 770, 360, 220, WHITE if t < t_fill1 else AMBER, scale=1 + 0.15 * (1 - P(t, t_fill1, 0.3)) if t >= t_fill1 else 1)
        text(im, 'LINES', 770, 510, 76, WHITE, 'sans:Bold')
        if t >= t_fill1 + 0.1: _pill(im, spec.get('b_extra', ''), 770, 610, 64, OX, a=P(t, t_fill1 + 0.2, 0.25))
        d = ImageDraw.Draw(im); pitch = (BX1 - BX0) / tot; cw = pitch * 0.7
        d.rounded_rectangle((BX0 - 24, BY0 - 210, BX1 + 24, BY1 + 30), radius=24, fill=(28, 31, 34, 250))
        for i in range(n):
            num = i + 1; x = BX0 + i * pitch + (pitch - cw) / 2; c = B['hits'].get(str(num))
            grow = ease(clamp((t - (t_fill0 + (t_fill1 - t_fill0) * i / tot)) / 0.15))
            top = BY1 - (BY1 - BY0) * grow
            d.rectangle((x, top, x + cw, BY1), fill=(LIT[c] if c else (96, 98, 100)) + (255,))
            if c and t >= t_fill1: text(im, f"{num}", x + cw / 2, BY0 - 55 - (80 if str(num - 1) in B['hits'] and (num - 1) % 2 == 1 else 0), 64, LIT[c], 'sans:Bold', a=P(t, t_fill1, 0.25))
        if t >= t_fill1 + 0.25:
            _pill(im, spec.get('legend', ['ON BOTH', 'B5 FORM'])[0], 330, 1430, 64, TEAL, a=P(t, t_fill1 + 0.25, 0.25))
            _pill(im, spec.get('legend', ['ON BOTH', 'B5 FORM'])[1], 750, 1430, 64, AMBER_D, a=P(t, t_fill1 + 0.35, 0.25))

    def act_per(im, t):
        text(im, spec.get('per_title', 'PER ML'), W / 2, 130, 120, WHITE)
        mx = max(A['per'], B['per']); base, HMAX = 1380, 640
        for k, (pr, tt, col) in enumerate(((A, t_pa, OX), (B, t_pbw, TEAL))):
            cx = 300 + 480 * k; g = ease(clamp((t - (tt - 0.35)) / 0.5)) if t >= t_per + 0.1 else 0
            place(im, pr['slug'], cx, 420, fh(pr['slug'], 300, 330) * (1 + 0.06 * (1 - P(t, tt, 0.3))), rot=(-2 if k == 0 else 2))
            h = max(24, HMAX * pr['per'] / mx * g); d = ImageDraw.Draw(im)
            d.rounded_rectangle((cx - 110, base - h, cx + 110, base), radius=22, fill=col + (255,))
            tv = tt + 0.2
            if t >= tv: text(im, pr['per_txt'], cx, base - h - 70, 88, WHITE, 'sans:Bold', scale=1 + 0.15 * (1 - P(t, tv, 0.25)))
        if t >= t_pbw + 0.35: stamp(im, spec['ratio'], W / 2, 1480, 84, t, t_pbw + 0.35, AMBER, rot=-3)

    def endcard(im, t):
        t0 = t_q; y = 130
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 100, 1000), WHITE, t, t0 + 0.1 * k); y += 112
        hot = int(max(0, t - t0 - 0.9) / 0.5) % 2 if t >= t0 + 0.9 else -1
        for k, pr in enumerate((A, B)):
            cx = 285 + 510 * k
            place(im, pr['slug'], cx, 520, fh(pr['slug'], 300, 330) * (1 + 0.08 * (1 - P(t, t0, 0.3))) * (1.06 if hot == k else 1.0), rot=(-2 if k == 0 else 2))
            _pill(im, pr['per_txt'], cx, 745, 72 if hot == k else 64, OX if k == 0 else TEAL, a=P(t, t0 + 0.2 + 0.1 * k, 0.25))
        d = ImageDraw.Draw(im); top = 830
        d.rounded_rectangle((30, top, W - 30, top + 720), radius=26, fill=(28, 31, 34, 250), outline=AMBER + (255,), width=4)
        text(im, spec.get('end_title', 'ON BOTH LABELS'), W / 2, top + 60, 72, (120, 220, 205), 'sans:Bold', a=P(t, t0 + 0.3, 0.25))
        sh = spec['shared']; hl = int(max(0, t - t0 - 0.9) / 0.5) % (len(sh) + 1) if t >= t0 + 0.9 else -1
        for j, nm in enumerate(sh):
            _pill(im, nm, W / 2, top + 160 + j * 96, 64, TEAL if hl == j else (70, 74, 78), a=P(t, t0 + 0.4 + 0.08 * j, 0.25))
        yf = top + 160 + len(sh) * 96 + 20
        text(im, spec.get('form_title', 'B5, TWO FORMS'), W / 2, yf, 64, AMBER, 'sans:Bold', a=P(t, t0 + 0.6, 0.25))
        for j, nm in enumerate(spec['form_line'].split(' vs ')):
            _pill(im, nm, W / 2, yf + 88 + 92 * j, 64, AMBER_D if hl == len(sh) else (70, 74, 78), a=P(t, t0 + 0.7 + 0.1 * j, 0.25))
        for k, ln in enumerate(spec.get('caveat', [])):
            rise(im, ln, W / 2, 1620 + 80 * k, 64, WHITE, t, t0 + 0.6 + 0.15 * k, 'sans:Bold')

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.9, 1); footer(im, spec['credit'], True); return im
        if t >= t_q: endcard(im, t)
        elif t >= t_per: act_per(im, t)
        elif t >= t_b: act_b(im, t)
        elif t >= s1: act_a(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout C, variant C3: set X-ray (holiday-set receipt)
def layout_C3(spec, tl):
    """Cream page. Is the gift set a deal? (1) stake cold open: the brand's own set photo fills the frame under
    '$44 SET. "$71 VALUE"?', the price sticker and a '?' stamp land on the spoken numbers, then the set fans out into
    its items. (2) one beat per item (cut on the spoken item word): its full-size studio card, the in-set amount, the
    brand's full-size price, and the value at that full-size rate landing on the spoken number; underneath, the receipt
    prints a row per item and a running-total bar (the receipt spine) grows past the $44 PAID mark toward the CLAIMED mark.
    (3) verdict: total vs paid vs claimed on one bar, the real % off stamped, the brand's % struck. End card: question.
    spec: set {slug, price, claimed, paid_v, claimed_v}, stake [l1, l2], fan_word, items [{slug, name, inset, full, value,
          v, s, word, num_word}], extra_rows [[name, value]], total {s, v, word_pct, word_not, pct, not_pct}, q_s, question,
          caveat [lines], credit."""
    S = tl.s; end = tl.end; st = spec['set']; its = spec['items']; tot = spec['total']; t_q = S(spec['q_s'])
    t_41 = tl.word(spec.get('price_word', r'^forty|^44'), 0.35, 0.65, before=S(1))
    t_71 = tl.word(spec.get('claim_word', r'^seventy|^71'), t_41 + 0.3, t_41 + 0.8, before=S(1))
    t_fan = S(1) - 0.05
    for it in its:
        it['t0'] = tl.word(it['word'], S(it['s']) - 0.1, S(it['s']), before=S(it['s'] + 1)) - 0.05
        it['tv'] = max(it['t0'] + 0.35, tl.word(it['num_word'], it['t0'] + 0.2, it['t0'] + 0.6, before=S(it['s'] + 1)) - 0.05)
    its[0]['t0'] = max(its[0]['t0'], t_fan + 0.6)
    t_tot = S(tot['s']) - 0.05
    t_pct = tl.word(tot.get('word_pct', r'^twenty'), t_tot + 0.4, t_tot + 0.9, before=t_q)
    t_not = tl.word(tot.get('word_not', r'^not$'), t_pct + 0.4, t_pct + 0.9, before=t_q)
    tl.fx(0.0, 'slam', 0.9); tl.fx(t_41, 'slam', 0.8); tl.fx(t_71, 'slam', 0.9); tl.fx(t_fan, 'whoosh', 0.9)
    for it in its: tl.fx(it['t0'], 'whoosh', 0.7); tl.fx(it['tv'], 'print', 0.9); tl.fx(it['tv'] + 0.25, 'ding', 0.35)
    tl.fx(t_tot, 'whoosh'); [tl.fx(t_tot + 0.1 + 0.08 * k, 'tick', 0.45) for k in range(7)]
    tl.fx(t_pct, 'slam', 1.0); tl.fx(t_not, 'slam', 0.8); tl.fx(t_q - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)
    VMAX = spec.get('vmax', 80.0); BX0, BX1 = 70, W - 70
    vx = lambda v: BX0 + (BX1 - BX0) * v / VMAX

    def running(t):
        v = 0.0
        for it in its:
            v += it['v'] * ease(clamp((t - it['tv']) / 0.35))
        return v

    def spine(im, t, y, v, big=False):
        """running-total bar with PAID / CLAIMED marks (the receipt spine)"""
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((BX0, y, BX1, y + 44), radius=22, fill=(226, 218, 204, 255))
        x = vx(v)
        if x > BX0 + 8: _bar(im, BX0, y, x - BX0, 44, TEAL)
        for val, lab, col, up in ((st['paid_v'], f"PAID {st['price']}", INK, True), (st['claimed_v'], f"CLAIMED {st['claimed']}", OX, False)):
            mx = vx(val); d.rectangle((mx - 4, y - 26, mx + 4, y + 70), fill=col + (255,))
            text(im, lab, min(max(mx, 290), W - 300), y - 70 if up else y + 118, 80, col, 'sans:Bold')

    def receipt(im, t, y0, rows, hi):
        RH = 98; ph = 36 + RH * max(1, len(rows))
        d = ImageDraw.Draw(im); d.rounded_rectangle((40, y0, W - 40, y0 + ph), radius=18, fill=PAPERW + (255,))
        for xx in range(40, W - 40, 30): d.polygon([(xx, y0 + ph), (xx + 15, y0 + ph + 16), (xx + 30, y0 + ph)], fill=PAPERW + (255,))
        for j, (nm, val, tr) in enumerate(rows):
            y = y0 + 20 + RH * j + RH / 2; a = ease(clamp((t - tr) / 0.2))
            if j == hi: d.rounded_rectangle((52, y - 46, W - 52, y + 46), radius=14, fill=(246, 224, 192, 255))
            col = OX if j == hi else INK
            text(im, nm, 72, y, 76, col, 'sans:Bold', anchor='l', a=a)
            text(im, val, W - 72, y, 80, col, 'sans:Bold', anchor='r', a=a, scale=1 + 0.15 * (1 - P(t, tr, 0.25)) if j == hi else 1)

    def rows_at(t, upto):
        out = []
        for it in its[:upto + 1]:
            if t >= it['tv']: out.append((it.get('row', it['name']), it['value'], it['tv']))
        return out

    def f(t):
        im = bg(t, False)
        if t >= t_q:                                       # ---- end card
            t0 = t_q; hot = int(max(0, t - t0 - 1.0) / 0.7) % 2 if t >= t0 + 1.0 else -1
            y = 170
            for k, ln in enumerate(spec['question'].split('|')):
                slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 110, 1000), INK, t, t0 + 0.12 * k); y += 130
            if t >= t0 + 1.5:                              # end card part 2: the four full sizes, each lit in turn
                t2 = t0 + 1.5; lit = int((t - t2) / 0.5) % len(its)
                for k, it in enumerate(its):
                    cx = 285 + 510 * (k % 2); cy = 520 + 480 * (k // 2); ts = t2 + 0.08 * k
                    place(im, it['slug'], cx, cy, fh(it['slug'], 420, 280) * (1.1 if k == lit else 1.0) * (1 + 0.1 * (1 - P(t, ts, 0.25))), rot=(-2 if k % 2 == 0 else 2))
                    text(im, it.get('row', it['name']), cx, cy + 185, 68, OX if k == lit else INK, 'sans:Bold')
                    _pill(im, it['value'], cx, cy + 265, 72, OX if k == lit else INK)
                _pill(im, f"WORTH ${tot['v']:.2f} · YOU PAY {st['price']}", W / 2, 1400, 72, TEAL, a=P(t, t2 + 0.3, 0.2))
                footer(im, spec['credit'], False); return im
            place(im, st['slug'], W / 2, 680, fh(st['slug'], 1000, 420) * (1 + 0.09 * (t - t0)), shadow=False)
            ph_ = int(max(0, t - t0 - 0.9) / 0.8) % 2 if t >= t0 + 0.9 else -1
            if ph_ == 1: _pill(im, f"{st['price']} PAID · ${tot['v']:.2f} REAL", W / 2, 990, 80, TEAL)
            else: _pill(im, tot['pct'] + ' OFF, NOT ' + tot['not_pct'], W / 2, 990, 80, OX, a=P(t, t0 + 0.3, 0.2))
            spine(im, t, 1180, tot['v'] * (0.92 + 0.08 * (0.5 + 0.5 * math.sin((t - t0) * 6))) if t >= t0 + 0.9 else tot['v'])
            for k, ln in enumerate(spec.get('caveat', [])):
                rise(im, ln, W / 2, 1390 + 86 * k, fit(ln, 76, 1000, 'sans:Bold'), INK, t, t0 + 0.6 + 0.12 * k, 'sans:Bold')
            footer(im, spec['credit'], False); return im
        if t < t_fan:                                      # ---- stake cold open: the set itself, huge
            z = 1 + 0.035 * t; pu = 1 + 0.06 * (1 - P(t, 0, 0.3)) + 0.05 * (1 - P(t, t_41, 0.25)) * (t >= t_41)
            punch = t < 0.6                                # frame 0: tight on the items (names readable); 0.6 s hard cut to the whole set
            sl0 = st.get('open_slug', st['slug'])
            if punch: place(im, sl0, W / 2 + 200, 860, 980 * (1 + 0.05 * t), shadow=False)
            else: place(im, sl0, W / 2, 800, fh(sl0, 1080, 700) * z * pu, shadow=False)
            _pill(im, spec.get('cold_pill', '4 ITEMS + A CASE'), W / 2, 1290 if t < 0.6 else 1420, 80, TEAL)
            text(im, spec['stake'][0], W / 2, 170, fit(spec['stake'][0], 150, 1000), INK, scale=1 + 0.08 * (1 - P(t, 0, 0.25)))
            text(im, spec['stake'][1], W / 2, 320, fit(spec['stake'][1], 96, 1000, 'sans:Bold'), OX, 'sans:Bold')
            if t >= t_41: sticker(im, st['price'], 260, 1240, 150, t, t_41, INK, rot=-6)
            if t >= t_71: stamp(im, st['claimed'] + ' ?', 790, 1250, 140, t, t_71, OX, rot=5)
            footer(im, spec['credit'], False); return im
        if t < its[0]['t0']:                               # ---- fan-out: the set opens into its items
            lt_ = t - t_fan; p = ease(clamp(lt_ / 0.45))
            slam(im, spec.get('fan_title', 'FULL-SIZE PRICES'), W / 2, 190, 110, INK, t, t_fan)
            rise(im, spec.get('fan_sub', "THE BRAND'S OWN, PER ML"), W / 2, 320, fit(spec.get('fan_sub', "THE BRAND'S OWN, PER ML"), 72, 1000, 'sans:Bold'), OX, t, t_fan + 0.15, 'sans:Bold')
            n = len(its)
            for k, it in enumerate(its):
                cx = W / 2 + ((k - (n - 1) / 2) * 250) * p
                place(im, it['slug'], cx, 800 + (40 if k % 2 else -40) * p, fh(it['slug'], 300, 600) * (1 + 0.04 * lt_), rot=(-3 if k % 2 else 3) * p)
            spine(im, t, 1300, 0)
            footer(im, spec['credit'], False); return im
        if t < t_tot:                                      # ---- one beat per item
            k = max(i for i, it in enumerate(its) if t >= it['t0'] or i == 0); it = its[k]; lt_ = t - it['t0']
            L_ = k % 2 == 0; ccx = 300 if L_ else W - 300; tcx = W - 270 if L_ else 270
            pin = 0.75 + 0.25 * ease(clamp(lt_ / 0.25)); pop = 1 + 0.06 * (1 - P(t, it['tv'], 0.3)) * (t >= it['tv'])
            text(im, it['name'], W / 2, 100, fit(it['name'], 96, 1000), INK, scale=1 + 0.06 * (1 - P(t, it['t0'], 0.25)))
            place(im, it['slug'], ccx + (-1 if L_ else 1) * 300 * (1 - pin), 440, fh(it['slug'], 520, 540) * (1 + 0.03 * lt_) * pop, rot=(-2 if L_ else 2))
            text(im, 'IN THE SET', tcx, 225, 72, TEAL, 'sans:Bold')
            _pill(im, it['inset'], tcx, 315, 80, TEAL)
            for j, ln in enumerate(it['full']):
                text(im, ln, tcx, 440 + 82 * j, fit(ln, 78, 460, 'sans:Bold'), INK, 'sans:Bold')
            if t >= it['tv']: stamp(im, '= ' + it['value'], tcx, 655, fit('= ' + it['value'], 108, 440), t, it['tv'], OX, rot=-4)
            receipt(im, t, 730, rows_at(t, k), k if t >= it['tv'] else -1)
            spine(im, t, 1290, running(t))
            footer(im, spec['credit'], False); return im
        t0 = t_tot; lt_ = t - t0                           # ---- verdict
        if t < t_pct:                                      # phase 1: the whole receipt, case at $0, total counting up
            text(im, 'THE RECEIPT', W / 2, 110, 110, INK, scale=1 + 0.08 * (1 - P(t, t0, 0.25)))
            rows = [(it.get('row', it['name']), it['value'], -1) for it in its] + [(n_, v_, t0 + 0.1) for n_, v_ in spec.get('extra_rows', [])]
            receipt(im, t, 220, rows, -1)
            yT = 220 + 36 + 98 * len(rows) + 60; v = counter(t, t0 + 0.1, 0.45, running(t0), tot['v'])
            ImageDraw.Draw(im).rounded_rectangle((40, yT - 60, W - 40, yT + 60), radius=18, fill=INK + (255,))
            text(im, 'TOTAL', 72, yT, 80, WHITE, 'sans:Bold', anchor='l'); text(im, f"${v:.2f}", W - 72, yT, 84, AMBER, 'sans:Bold', anchor='r')
            spine(im, t, yT + 190, v)
            footer(im, spec['credit'], False); return im
        place(im, st['slug'], W / 2, 330, fh(st['slug'], 900, 380) * (1 + 0.03 * lt_), shadow=False)
        v = counter(t, t0 + 0.05, 0.55, running(t0), tot['v'])
        text(im, 'REAL VALUE', W / 2, 610, 88, INK, 'sans:Bold')
        text(im, f"${v:.2f}", W / 2, 730, 150, TEAL, scale=1 + 0.1 * (1 - P(t, t0 + 0.6, 0.3)) * (t >= t0 + 0.6))
        spine(im, t, 990, v)
        if t >= t_pct: stamp(im, tot['pct'] + ' OFF', W / 2, 1230, 150, t, t_pct, OX, rot=-4)
        if t >= t_not:
            pp = P(t, t_not, 0.25); text(im, 'NOT ' + tot['not_pct'], W / 2, 1400, 96, MUTED, 'sans:Bold', a=pp)
            sw = 300 * ease(clamp((t - t_not - 0.15) / 0.25))
            if sw > 2: ImageDraw.Draw(im).rectangle((W / 2 - 150, 1396, W / 2 - 150 + sw, 1408), fill=OX + (255,))
        footer(im, spec['credit'], False); return im
    return f


# ============================================================ layout D: fine-print zoom
@lru_cache(None)
def claim_img(slug):
    m = meta(slug)['files']
    if m.get('claim_view_mobile'):                 # phone-width capture: the claim can be shown at >= ~60 px
        return Image.open(os.path.join(PRODUCTS, slug, m['claim_view_mobile'])).convert('RGB'), tuple(m['claim_box_mobile'])
    f = m.get('claim_view', 'listing.png')
    return Image.open(os.path.join(PRODUCTS, slug, f)).convert('RGB'), tuple(m.get('claim_box') or (0, 0, 10, 10))


def layout_D(spec, tl):
    """Fine print: each claim is quoted big (exact wording) over its real listing screenshot (dimmed, slow push toward
    the claim box, the box ringed); then a strike beat, the translation with a big number, the question.
    spec: cold {slugs, brands 'A|B', claim}, shots [{s, slug, brand, quote}], strike {s, word, sub, stamp},
    reveal {s, big, line, source}, q_s, question."""
    if spec.get('variant') == 'D2': return layout_D2(spec, tl)
    if spec.get('variant') == 'D3':                  # Dec 24: 'depth gauge' (kit/lib/v3_d3.py)
        from v3_d3 import layout_D3; return layout_D3(spec, tl, globals())
    S = tl.s; end = tl.end; cold = spec['cold']; shots = spec['shots']; st = spec['strike']; rv = spec['reveal']
    names = [tl.word('^' + re.escape(b.split()[0][:5]), 0.0, 0.6 * k, before=S(1)) for k, b in enumerate(spec['cold']['names'])]
    tl.fx(0.0, 'slam', 0.9)
    for k, x in enumerate(names[1:]): tl.fx(x, 'whoosh', 0.7)
    tl.fx(names[-1] + 0.9, 'slam', 0.8)
    for sh in shots: tl.fx(S(sh['s']) - 0.05, 'whoosh'); tl.fx(S(sh['s']) + 0.45, 'slam', 0.7); tl.fx(S(sh['s']) + 0.9, 'pop', 0.7)
    tl.fx(S(st['s']) - 0.05, 'whoosh'); tl.fx(S(st['s']) + 0.5, 'pop'); tl.fx(S(st['s']) + 0.8, 'pop'); tl.fx(S(st['s']) + 1.1, 'pop')
    t_fda = tl.word(r'^fda|standard', S(st['s']), S(st['s']) + 2.2, before=S(rv['s'])); tl.fx(t_fda, 'slam', 0.8)
    tl.fx(S(rv['s']) - 0.05, 'whoosh'); [tl.fx(S(rv['s']) + 0.2 + 0.2 * i, 'tick', 0.5) for i in range(8)]; tl.fx(S(rv['s']) + 1.9, 'slam', 0.8)
    tl.fx(S(spec['q_s']) - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)

    def row(im, t, y, hmax, a=1.0):
        n = len(cold['slugs'])
        for k, sl in enumerate(cold['slugs']):
            place(im, sl, 190 + k * 350, y, fh(sl, 300, hmax) * (1 + 0.03 * math.sin(t * 2 + k)), a=a)

    def f(t):
        if t < S(1):                                               # ---- cold open: all three, then a cut per name
            im = bg(t, True)
            cur = max([k for k, x in enumerate(names) if t >= x and k > 0] or [-1])
            if 0 < names[1] <= t < names[-1] + 0.85 and cur >= 1:
                sl = cold['slugs'][cur]; lt_ = t - names[cur]
                place(im, sl, W / 2, 900, fh(sl, 900, 1050) * (1 + 0.05 * lt_), shadow=False)
                text(im, spec['cold']['names'][cur].upper(), W / 2, 180, fit(spec['cold']['names'][cur].upper(), 140, 1000), WHITE)
            else:
                row(im, t, 860, 600)
                for k, ln in enumerate(cold['brands'].split('|')):
                    text(im, ln.strip(), W / 2, 150 + k * 120, fit(ln.strip(), 118, 1000), WHITE)
                if t >= names[-1] + 0.85: stamp(im, cold['claim'], W / 2, 1330, 104, t, names[-1] + 0.85, AMBER, rot=-5)
            footer(im, spec['credit'], True); return im
        if t < S(st['s']):                                         # ---- each claim: page -> push-in on the line -> split with the pack
            cur = [sh for sh in shots if S(sh['s']) <= t][-1]; ts = S(cur['s']); lt_ = t - ts
            img, box = claim_img(cur['slug']); box = tuple(cur.get('box', box)); bw = box[2] - box[0]
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            im = bg(t, True)
            text(im, cur['brand'], W / 2, 100, fit(cur['brand'], 96, 1000), WHITE)
            if lt_ < 1.5:                                          # page, pushing in until the claim line fills the width
                zp = 0.45 + 0.55 * ease(clamp((lt_ - 0.05) / 0.5)); cw = img.width + (bw * 1.04 - img.width) * zp; chh = cw * 820 / 1000
                x0 = min(max(0, cx - cw / 2), img.width - cw); y0 = min(max(0, cy - chh / 2), max(0, img.height - chh))
                page = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((1000, 820), Image.BILINEAR).convert('RGBA')
                sx = 1000 / cw; r = ((box[0] - x0) * sx, (box[1] - y0) * sx, (box[2] - x0) * sx, (box[3] - y0) * sx)
                marker(page, (r[0] - 4, r[1] - 4, r[2] + 4, r[3] + 4), t, ts + 0.2, AMBER, 0.4, 120)
                m = Image.new('L', page.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 999, 819), radius=26, fill=255); page.putalpha(m)
                _paste(im, page, 40, 200)
                y = 1110
            else:                                                  # split: the real pack over the claim line, full width
                place(im, cur['slug'], W / 2, 470, fh(cur['slug'], 600, 560) * (1 + 0.03 * (lt_ - 1.5)))
                bh = box[3] - box[1]; cw = bw * 1.06; chh = max(bh * 1.6, cw * 210 / 1000)
                x0 = min(max(0, cx - cw / 2), img.width - cw); y0 = min(max(0, cy - chh / 2), max(0, img.height - chh))
                strip = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((1000, int(1000 * chh / cw)), Image.BILINEAR).convert('RGBA')
                sx = 1000 / cw; r = ((box[0] - x0) * sx, (box[1] - y0) * sx, (box[2] - x0) * sx, (box[3] - y0) * sx)
                marker(strip, (r[0] - 3, r[1] - 3, r[2] + 3, r[3] + 3), t, ts + 1.5, AMBER, 0.01, 120)
                m = Image.new('L', strip.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, strip.width - 1, strip.height - 1), radius=20, fill=255); strip.putalpha(m)
                _paste(im, strip, 40, 820)
                y = 860 + strip.height + 90
            for k, ln in enumerate(_wrap_words(('“' + cur['quote'] + '”').split(), 88, 960)): text(im, ' '.join(ln), W / 2, y, 88, AMBER); y += 104
            text(im, cur['src'], W / 2, y + 10, fit(cur['src'], 72, 980, 'sans:SemiBold'), (230, 226, 216), 'sans:SemiBold')
            footer(im, spec['credit'], True); return im
        if st.get('bridge') and S(st['s'] + 1) <= t < t_fda:      # ---- "even if they did..." beat
            t0 = S(st['s'] + 1); im = bg(t, True)
            for k_, ln in enumerate(st['bridge'].split('|')):
                slam(im, ln.strip(), W / 2, 700 + k_ * 150, fit(ln.strip(), 130, 1000), WHITE if k_ == 0 else AMBER, t, t0 + 0.25 * k_)
            footer(im, spec['credit'], True); return im
        if t < t_fda:                                              # ---- all three pages searched: a zero lands under each
            t0 = S(st['s']); im = bg(t, True)
            text(im, 'ALL THREE PAGES', W / 2, 140, 96, WHITE)
            ImageDraw.Draw(im).rounded_rectangle((60, 260, W - 60, 520), radius=28, fill=PAPERW + (255,))
            text(im, st.get('search_label', 'Our search, Dec 3:'), 110, 330, 72, MUTED, 'sans:Bold', anchor='l')
            text(im, st['word'], 110, 440, fit(st['word'], 96, 860, 'sans:Bold'), INK, 'sans:Bold', anchor='l')
            for k, sh in enumerate(shots):
                cx = 190 + k * 350; tk = t0 + 0.4 + 0.45 * k
                hk = int((t - t0 - 1.8) / 0.7) % 3 if t >= t0 + 1.8 else -1
                place(im, sh['slug'], cx, 860, fh(sh['slug'], 300, 420) * (1.1 if (tk <= t < tk + 0.3) or hk == k else 1), a=1 if hk in (-1, k) else 0.5)
                slam(im, '0', cx, 1180, 170, OX, t, tk)
            rise(im, 'MATCHES', W / 2, 1360, 84, OX, t, t0 + 1.8, 'sans:Bold')
            footer(im, spec['credit'], True); return im
        if t < S(rv['s']):                                         # ---- the FDA line, its own card
            t0 = t_fda; im = bg(t, True)
            slam(im, 'FDA', W / 2, 420, 220, AMBER, t, t0)
            y = 700
            for k, ln in enumerate(_wrap_words(st['fda'].split(), 92, 960)):
                rise(im, ' '.join(ln), W / 2, y, 92, WHITE, t, t0 + 0.3 + 0.15 * k); y += 110
            rise(im, st['fda_src'], W / 2, y + 60, fit(st['fda_src'], 72, 980, 'sans:Bold'), (210, 206, 196), t, t0 + 0.8, 'sans:Bold')
            footer(im, spec['credit'], True); return im
        if t < S(spec['q_s']):                                     # ---- the number: a 100-dot grid fills to 83, then the citation
            t0 = S(rv['s']); im = bg(t, False); d = ImageDraw.Draw(im)
            v = counter(t, t0 + 0.1, 0.5, 0, rv['big']); half = t >= t0 + 2.4
            text(im, f"{v:.0f}%", W / 2, 230, 200, OX, scale=(1 + 0.1 * (1 - P(t, t0 + 2.4, 0.3))) if half else 1)
            sz = 54 if not half else 46; x0 = W / 2 - 4.5 * sz * 1.25; y0 = 400
            for i in range(100):
                r_, c_ = divmod(i, 10); x = x0 + c_ * sz * 1.25; y = y0 + r_ * sz * 1.25
                col = OX if i < round(v) else RULE
                d.ellipse((x - sz / 2.4, y - sz / 2.4, x + sz / 2.4, y + sz / 2.4), fill=col + (255,))
            y = 1080 if not half else 1020
            for ln in _wrap_words(rv['line'].split(), 72, 980):
                text(im, ' '.join(ln), W / 2, y, 72, INK, a=P(t, t0 + 0.6)); y += 86
            if half:                                     # cut: the citation card
                im = bg(t, True)
                text(im, f"{rv['big']}%", W / 2, 330, 260, OX)
                for k, ln in enumerate(_wrap_words(rv['line'].split(), 72, 980)): text(im, ' '.join(ln), W / 2, 580 + k * 86, 72, WHITE)
                ImageDraw.Draw(im).rounded_rectangle((80, 900, W - 80, 1260), radius=28, fill=PAPERW + (255,))
                for k, ln in enumerate(rv.get('cite', [rv['source']])):
                    text(im, ln, W / 2, 1000 + k * 110, fit(ln, 80 if k == 0 else 72, 860, 'sans:Bold'), INK, 'sans:Bold', a=P(t, t0 + 2.4 + 0.2 * k, 0.2))
            footer(im, spec['credit'], not half and False or half); return im
        t0 = S(spec['q_s'])
        ab = [tl.word(w_, t0 + (0.0 if k == 0 else ab_prev), t0 + 0.7 * (k + 1), before=end) for k, w_ in enumerate(spec.get('abc_words', []))] if False else None
        cuts = spec.get('abc_cuts')                                  # seconds into the question sentence
        if cuts and spec.get('abc') and t < t0 + cuts[-1] + 0.9:
            k = max([i for i, c in enumerate(cuts) if t >= t0 + c] or [0]); sl = cold['slugs'][k]
            im = bg(t, True); place(im, sl, W / 2, 760, fh(sl, 760, 900) * (1 + 0.04 * (t - t0 - cuts[k])))
            slam(im, 'ABC'[k], W / 2, 190, 160, AMBER, t, t0 + cuts[k])
            text(im, spec['abc'][k].upper(), W / 2, 1300, fit(spec['abc'][k].upper(), 96, 1000, 'sans:Bold'), WHITE, 'sans:Bold')
            footer(im, spec['credit'], True); return im
        im = bg(t, True)                                             # ---- question
        y = 260
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 112, 980)):
            slam(im, ' '.join(ln), W / 2, y, 112, WHITE, t, t0 + 0.15 * k); y += 132
        row(im, t, 700, 320)
        for k, lab in enumerate(spec.get('abc', [])):
            on = int(max(0, t - t0 - 0.9) / 0.9) % 3 == k and t > t0 + 0.9
            slam(im, 'ABC'[k], 190 + k * 350, 930, 130 if on else 100, AMBER if on else (200, 196, 186), t, t0 + 0.3 + 0.15 * k)
            rise(im, 'ABC'[k] + ' · ' + lab, W / 2, 1060 + k * 92, 72, AMBER if on else WHITE, t, t0 + 0.5 + 0.2 * k, 'sans:Bold')
        rise(im, 'Tell me below ↓', W / 2, 1380, 84, AMBER, t, t0 + 1.2, 'sans:Bold')
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout D, variant D2: fine print, two products, light page
def layout_D2(spec, tl):
    """D2 (Dec 6 2026): cream 'paper' composition, two products. cold {slugs, names, labels, prices, claim};
    shots [{s, slug, brand, quote, src, box}] (pack left + live page right, then the claim strip over the pack);
    fine {s, title, sub, vals [{v, n, note, col}], src, cues [regex per value]}; results {s, slug, crop, title, sub,
    rows [[label, value]], verdict, verdict_cue, cite [..]} on ink; q_s, question, abc."""
    S = tl.s; end = tl.end; cold = spec['cold']; shots = spec['shots']; fn = spec['fine']; rs = spec['results']
    sl = cold['slugs']; XS = [290, 790]
    t_b = tl.word('^' + re.escape(cold['names'][1].split()[0][:5]), 0.4, 1.2, before=S(1))
    t_a = min(0.55, t_b - 0.5)
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.15, 'pop', 0.6); tl.fx(t_a, 'whoosh', 0.7); tl.fx(t_b, 'whoosh', 0.7); tl.fx(t_b + 0.85, 'slam', 0.8)
    for sh in shots: tl.fx(S(sh['s']) - 0.05, 'whoosh'); tl.fx(S(sh['s']) + 0.5, 'tick', 0.6); tl.fx(S(sh['s']) + 1.4, 'slam', 0.7)
    t0f = S(fn['s']); tv = []
    for k, c in enumerate(fn.get('cues', [])):
        tv.append(tl.word(c, t0f + 0.3 + 0.4 * k, t0f + 1.0 + 1.3 * k, before=S(rs['s'])))
    while len(tv) < len(fn['vals']): tv.append(t0f + 1.0 + 1.3 * len(tv))
    th = [tl.word('^' + re.escape(n.split()[0][:5]), t0f - 0.1 + (tv[k - 1] - t0f + 0.2 if k else 0), tv[k] - 0.6, before=tv[k]) for k, n in enumerate(cold['names'])]
    tnote = [tl.word(v['note_cue'], t0f, tv[k] + 0.6, before=S(rs['s'])) if v.get('note_cue') else tv[k] + 0.6 for k, v in enumerate(fn['vals'])]
    tstrip = tv[0] + 0.8
    tl.fx(t0f - 0.05, 'whoosh'); [tl.fx(x, 'slam', 0.8) for x in tv]; [tl.fx(x, 'pop', 0.6) for x in th + tnote]; tl.fx(tstrip, 'whoosh', 0.6)
    t0r = S(rs['s']); nr = len(rs['cards'])
    tvd = tl.word(rs.get('verdict_cue', '^zero'), t0r + 0.8, t0r + 1.6, before=S(spec['q_s']))
    tvd = max(tvd - 0.2, t0r + 0.35 + 0.6 * nr)
    tl.fx(t0r - 0.05, 'whoosh'); [tl.fx(t0r + 0.35 + 0.6 * i, 'whoosh', 0.5) for i in range(nr)]; tl.fx(tvd + 0.3, 'slam', 0.9)
    tl.fx(S(spec['q_s']) - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)
    LIGHT = False

    def crop_page(slug, box, zp, w, h):
        img, _ = claim_img(slug); bw = box[2] - box[0]; cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        cw = img.width + (bw * 1.08 - img.width) * zp; chh = cw * h / w
        x0 = min(max(0, cx - cw / 2), img.width - cw); y0 = min(max(0, cy - chh / 2), max(0, img.height - chh))
        pg = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((w, h), Image.BILINEAR).convert('RGBA')
        sx = w / cw; r = ((box[0] - x0) * sx, (box[1] - y0) * sx, (box[2] - x0) * sx, (box[3] - y0) * sx)
        return pg, r

    def rounded(p, rad=24):
        m = Image.new('L', p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width - 1, p.height - 1), radius=rad, fill=255); p.putalpha(m); return p

    def page_bg(im, slug, box, t, t0, ytarget=560, dim=150, top=360, bot=1320, sharpband=True):
        img, _ = claim_img(slug); sc = (W - 80) / img.width * (1.0 + 0.05 * clamp((t - t0) / 2.5))
        pg = img.resize((int(img.width * sc), int(img.height * sc)), Image.BILINEAR).convert('RGBA')
        cy = (box[1] + box[3]) / 2 * sc; ytarget = top + min(cy, ytarget - top); y = int(ytarget - cy); x = int(W / 2 - pg.width / 2)
        card = Image.new('RGBA', (W - 80, bot - top), PAPERW + (255,)); _paste(card, pg, x - 40, y - top)
        sharp = card.copy(); card = card.filter(ImageFilter.GaussianBlur(4))
        card.alpha_composite(Image.new('RGBA', card.size, PAPERW + (dim,)))
        by0, by1 = int(y - top + box[1] * sc - 8), int(y - top + box[3] * sc + 8)
        if sharpband and by1 > 0: card.paste(sharp.crop((0, max(0, by0), card.width, by1)), (0, max(0, by0)))
        sh_ = Image.new('RGBA', (W, bot - top + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh_).rounded_rectangle((40, 30, W - 40, bot - top + 30), radius=26, fill=(0, 0, 0, 60))
        _paste(im, sh_.filter(ImageFilter.GaussianBlur(14)), 0, top - 20); _paste(im, rounded(card, 26), 40, top)
        return (x + box[0] * sc, y + box[1] * sc, x + box[2] * sc, y + box[3] * sc)

    def claim_strips(slug, box, skip=0, parts=2, maxw=1000):
        img, _ = claim_img(slug); x0, y0, x1, y1 = box
        a = np.array(img.convert('L').crop((x0, y0, x1, y1))) < 150; cols = a.any(0)
        def _gaps(th):
            g, run = [], 0
            for x, c in enumerate(cols):
                if not c: run += 1
                else:
                    if run >= th and x - run > 0: g.append(x - run // 2)
                    run = 0
            return g
        gaps = _gaps(18) if len(_gaps(18)) > skip else _gaps(9)
        xs = np.where(cols)[0]; left, right = (xs[0] if len(xs) else 0), (xs[-1] if len(xs) else x1 - x0)
        if skip and len(gaps) >= skip: left = gaps[skip - 1]; gaps = gaps[skip:]
        inner = [g for g in gaps if left < g < right]
        cuts = [left] + ([min(inner, key=lambda g: abs(g - (left + (right - left) * k / parts))) for k in range(1, parts)] if inner else []) + [right]
        out = []
        for q, (u, v) in enumerate(zip(cuts, cuts[1:])):
            c = img.crop((x0 + u - (10 if q == 0 else 0), y0 - 4, x0 + v + (10 if q == len(cuts) - 2 else 0), y1 + 4)); sc = min(3.0, maxw / c.width)
            out.append(c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS).convert('RGBA'))
        return out

    def f(t):
        if t < S(1):                                               # ---- cold open on cream: both packs, names, prices
            im = bg(t, False)
            solo = 0 if t_a <= t < t_b else (1 if t_b <= t < t_b + 0.85 else None)
            if solo is not None:
                s_ = sl[solo]; lt_ = t - (t_a if solo == 0 else t_b)
                place(im, s_, W / 2, 860, fh(s_, 820, 860) * (1 + 0.05 * lt_))
                text(im, cold['names'][solo].upper(), W / 2, 150, fit(cold['names'][solo].upper(), 130, 1000), INK)
                text(im, cold['labels'][solo], W / 2, 280, fit(cold['labels'][solo], 84, 1000, 'sans:Bold'), OX, 'sans:Bold')
                sticker(im, cold['prices'][solo], 840 if solo == 0 else 240, 1300, 110, t, (t_a if solo == 0 else t_b) + 0.1, OX if solo == 0 else TEAL, rot=-6 if solo == 0 else 6)
            else:
                text(im, cold['names'][0].upper(), W / 2, 130, fit(cold['names'][0].upper(), 124, 1000), INK)
                text(im, 'vs ' + cold['names'][1].upper(), W / 2, 260, fit('vs ' + cold['names'][1].upper(), 110, 1000), INK)
                for k in range(2):
                    place(im, sl[k], XS[k], 790, fh(sl[k], 500, 760) * (1 + 0.03 * math.sin(t * 2 + k)))
                    sticker(im, cold['prices'][k], XS[k], 1230, 104, t, 0.12 + 0.1 * k, OX if k == 0 else TEAL, rot=-6 if k == 0 else 6)
                    if cold.get('sizes'): text(im, cold['sizes'][k], XS[k], 1345, 64, INK, 'sans:SemiBold')
                if t >= t_b + 0.85: stamp(im, cold['claim'], W / 2, 1432, 76, t, t_b + 0.85, OX, rot=-1.5)
            footer(im, spec['credit'], False); return im
        if t < t0f:                                                # ---- each claim: live page full width -> pack + the quote big
            cur = [sh for sh in shots if S(sh['s']) <= t][-1]; ts_ = S(cur['s']); lt_ = t - ts_; box = tuple(cur['box'])
            im = bg(t, False)
            if lt_ < 1.4:
                r_ = page_bg(im, cur['slug'], box, t, ts_, 900, 90 if lt_ < 0.25 else 120, top=470)
                ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((r_[0] - 8, r_[1] - 6, r_[2] + 8, r_[3] + 6), radius=8, fill=AMBER + (150,), outline=OX + (255,), width=4); im.alpha_composite(ov)
                y = 230
                for k_, st_ in enumerate(claim_strips(cur['slug'], box, cur.get('skip', 0), maxw=920)):
                    tk_ = ts_ + 0.02 + 0.14 * k_
                    if t < tk_: continue
                    hl = Image.new('RGBA', st_.size, AMBER + (255,)); hl.alpha_composite(Image.fromarray(np.where(np.array(st_.convert('L'))[..., None] < 140, np.array(st_), [0, 0, 0, 0]).astype(np.uint8)))
                    p_ = P(t, tk_, 0.2); sh_ = Image.new('RGBA', (st_.width + 40, st_.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh_).rounded_rectangle((20, 24, st_.width + 20, st_.height + 24), radius=18, fill=(0, 0, 0, 60))
                    _paste(im, sh_.filter(ImageFilter.GaussianBlur(10)), int(50 + 60 * (1 - p_)), y - 20)
                    _paste(im, rounded(hl, 18), int(70 + 60 * (1 - p_)), y); y += st_.height + 24
                text(im, cur['brand'], W / 2, 110, fit(cur['brand'], 100, 1000), INK)
                sticker(im, cur['src'], W / 2, 1400, 80, t, ts_, bg=INK, fg=WHITE, rot=0, s0=1.0)
            else:
                text(im, cur['brand'], W / 2, 110, fit(cur['brand'], 100, 1000), INK)
                place(im, cur['slug'], 270, 820, fh(cur['slug'], 440, 900) * (1 + 0.03 * (lt_ - 1.4)))
                qz = 92; lines = _wrap_words(('“' + cur['quote'] + '”').split(), qz, 520)
                y = 820 - (len(lines) - 1) * (qz + 16) / 2
                for k_, ln in enumerate(lines): slam(im, ' '.join(ln), 790, y, qz, OX, t, ts_ + 1.4 + 0.12 * k_); y += qz + 16
                rise(im, cur['src'], W / 2, 1400, 80, MUTED, t, ts_ + 1.6, 'sans:Bold')
            footer(im, spec['credit'], False); return im
        t_hero = tl.word(fn.get('hero_cue', '^4$|^4\\.'), t0f + 0.5, tv[0] - 1.6, before=tv[0]) if fn.get('hero') else tv[0]
        if fn.get('hero') and t_hero <= t < tv[0]:                # ---- hero: the pad big, its acids as tags
            im = bg(t, True); lt_ = t - t_hero
            place(im, sl[0], W / 2, 820, fh(sl[0], 900, 800) * (1 + 0.05 * lt_))
            text(im, fn['hero']['title'], W / 2, 150, fit(fn['hero']['title'], 110, 1000), WHITE)
            sticker(im, fn['hero']['tags'][0], W / 2, 1290, 84, t, t_hero + 0.1, OX, rot=-3)
            footer(im, spec['credit'], True); return im
        if fn.get('proof_lines') and t0f <= t < tv[0]:            # ---- the acid line on the real page, big, with the pack
            im = bg(t, False); pl0 = fn['proof_lines'][-1]
            r_ = page_bg(im, pl0['slug'], pl0['box'], t, t0f, 1100, 110, top=480, sharpband=False)
            text(im, fn.get('proof_title', 'THE ACIDS'), W / 2, 120, fit(fn.get('proof_title', 'THE ACIDS'), 104, 1000), INK)
            y = 230; strips = []; tp_ = True
            for pl in fn['proof_lines']: strips += claim_strips(pl['slug'], pl['box'], pl.get('skip', 0), pl.get('parts', 1), maxw=900)
            for k_, st_ in enumerate(strips):
                tk_ = t0f + 0.1 + fn.get('proof_step', 0.5) * k_
                if t < tk_: continue
                hl_ = Image.new('RGBA', st_.size, (AMBER if k_ in fn.get('proof_hl', []) else PAPERW) + (255,))
                hl_.alpha_composite(Image.fromarray(np.where(np.array(st_.convert('L'))[..., None] < 140, np.array(st_), [0, 0, 0, 0]).astype(np.uint8))); st_ = hl_
                p_ = P(t, tk_, 0.2); _paste(im, rounded(st_, 18), int(80 + 40 * (1 - p_)), y); y += st_.height + 20
            place(im, sl[0], 950, 1250, fh(sl[0], 170, 170) * (1 + 0.03 * (t - t0f)))
            sticker(im, fn['proof_src'], W / 2, 1400, 80, t, t0f, bg=INK, fg=WHITE, rot=0, s0=1.0)
            footer(im, spec['credit'], False); return im
        if fn.get('hero2') and th[1] <= t < tv[1]:                 # ---- hero cut: the liquid, its one acid
            im = bg(t, True); lt_ = t - th[1]
            place(im, sl[1], W / 2, 800, fh(sl[1], 700, 900) * (1 + 0.05 * lt_))
            text(im, fn['hero2']['title'], W / 2, 150, fit(fn['hero2']['title'], 110, 1000), WHITE)
            sticker(im, fn['hero2']['tag'], W / 2, 1330, 84, t, th[1] + 0.2, TEAL, rot=3)
            footer(im, spec['credit'], True); return im
        if t < t0r:                                                # ---- the fine print, as a number duel
            im = bg(t, False); d = ImageDraw.Draw(im)
            slam(im, fn['title'], W / 2, 130, fit(fn['title'], 110, 1000), INK, t, t0f)
            rise(im, fn['sub'], W / 2, 250, fit(fn['sub'], 76, 1000, 'sans:Bold'), OX, t, tv[0], 'sans:Bold')
            mx = max(v['n'] for v in fn['vals'])
            for k, v in enumerate(fn['vals']):
                on = t >= tv[k]; col = tuple(v.get('col', OX if k == 0 else TEAL))
                sp = P(t, th[1], 0.4); xk = (W / 2 + (XS[0] - W / 2) * sp) if k == 0 else (XS[1] + 500 * (1 - sp))
                if k == 1 and t < th[1]: continue
                place(im, sl[k], xk, 600, fh(sl[k], 400, 460) * (1 + 0.04 * min(1.5, t - (tv[0] if k == 0 else th[1]))))
                if on:
                    slam(im, v['v'], xk, 970, 160, col, t, tv[k])
            if fn.get('label') and t >= tv[0]: rise(im, fn['label'], W / 2, 1120, 76, INK, t, tv[0] + 0.2, 'sans:Bold')
            if fn.get('label2') and t >= tv[0]: rise(im, fn['label2'], W / 2, 1205, 72, OX, t, tv[0] + 0.4, 'sans:Bold')
            tpre = tl.word(fn.get('pre_cue', '^two'), t0f, th[0] + 0.8, before=tv[0])
            if fn.get('pre') and tpre <= t < tv[0]: sticker(im, fn['pre'], W / 2, 980, 96, t, tpre, OX, rot=-3)
            if fn.get('after') and t >= tv[-1] + 0.7: stamp(im, fn['after'], W / 2, 1345, 80, t, tv[-1] + 0.7, TEAL, rot=-1.5)
            elif fn.get('proof') and tstrip <= t < tv[-1]:                 # the real page line, under the numbers
                pr = fn['proof']; img, _ = claim_img(pr['slug']); bx = pr['box']
                stp = img.crop(tuple(bx)).resize((1000, int(1000 * (bx[3] - bx[1]) / (bx[2] - bx[0]))), Image.BILINEAR).convert('RGBA')
                hb = pr.get('hl'); hb and marker(stp, (hb[0] * 1000 / (bx[2] - bx[0]), hb[1] * 1000 / (bx[2] - bx[0]), hb[2] * 1000 / (bx[2] - bx[0]), hb[3] * 1000 / (bx[2] - bx[0])), t, tstrip + 0.3, AMBER, 0.4, 130)
                stp = rounded(stp, 18); _paste(im, stp, 40, 1390 - stp.height // 2 + int(30 * (1 - P(t, tstrip, 0.3))))
            else:
                rise(im, fn['src'], W / 2, 1400, fit(fn['src'], 72, 1000, 'sans:Bold'), MUTED, t, t0f + 0.1, 'sans:Bold')
            footer(im, spec['credit'], False); return im
        if t < S(spec['q_s']):                                     # ---- evidence cards, one per brand, a big 0 each, then the verdict
            im = bg(t, False)
            slam(im, rs['title'], W / 2, 130, fit(rs['title'], 104, 1000), INK, t, t0r)
            for k, c in enumerate(rs['cards']):
                tk = t0r + 0.05 + 0.12 * k
                if t < tk: continue
                y0 = 250 + k * 470; p = P(t, tk, 0.25); x0 = int(40 + 120 * (1 - p) * (1 if k else -1))
                ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x0 + W - 80, y0 + 440), radius=24, fill=PAPERW + (255,), outline=RULE + (255,), width=3); im.alpha_composite(ov)
                place(im, c['slug'], x0 + 105, y0 + 220, fh(c['slug'], 160, 340), a=p)
                text(im, c['head'], x0 + 210, y0 + 90, fit(c['head'], 80, 560), INK, anchor='l', a=p)
                for j_, ln in enumerate(c['lines']): text(im, ln, x0 + 205, y0 + 250 + 92 * j_, 70, (60, 62, 58), 'sans:Bold', anchor='l', a=p)
                slam(im, '0', x0 + 900, y0 + 105, 190, OX, t, t0r + 0.35)
            if rs.get('note'): rise(im, rs['note'], W / 2, 1300, 84, INK, t, tvd + 0.3, 'sans:Bold')
            footer(im, spec['credit'], False); return im
        t0 = S(spec['q_s']); im = bg(t, False)                    # ---- question: 50/50 split, A cream | B ink
        on = (int(max(0, t - t0 - 1.0) / 0.7) % 2) if t > t0 + 1.0 else -1
        ink = Image.new('RGBA', (W // 2, H), INK + (255,)); _paste(im, ink, W // 2, 0)
        for k in range(2):
            cx = W / 4 + k * W / 2; sc_ = 1.12 if on == k else 0.95
            if on == k: ImageDraw.Draw(im).rectangle((k * W // 2 + 12, 392, (k + 1) * W // 2 - 12, 1468), outline=(OX if k == 0 else AMBER) + (255,), width=10)
            place(im, sl[k], cx, 740, fh(sl[k], 460, 540) * sc_, a=1 if on in (-1, k) else 0.55)
            lab = spec.get('ab_names', 'AB')[k]
            slam(im, lab, cx, 1110, fit(lab, 96, 500), (OX if k == 0 else AMBER), t, t0 + 0.3 + 0.15 * k)
            for j_, ln in enumerate(spec['abc'][k].split('|')):
                rise(im, ln.strip(), cx, 1220 + 84 * j_, fit(ln.strip(), 76, 500, 'sans:Bold'), INK if k == 0 else WHITE, t, t0 + 0.5 + 0.15 * k, 'sans:Bold')
        band = Image.new('RGBA', (W, 380), CREAM + (255,)); _paste(im, band, 0, 0); ImageDraw.Draw(im).line((0, 380, W, 380), fill=OX + (255,), width=6)
        y = 130; qz = spec.get('q_size', 112)
        for k, ln in enumerate(spec.get('q_lines', [spec['question']])):
            slam(im, ln, W / 2, y, fit(ln, qz, 1000), INK, t, t0 + 0.15 * k); y += qz + 30
        _paste(im, Image.new('RGBA', (W, H - 1480), CREAM + (255,)), 0, 1480)
        sticker(im, 'Tell me below', W / 2, 1420, 66, t, t0 + 1.0, bg=OX, fg=WHITE, rot=0, s0=1.2)
        footer(im, spec['credit'], False); return im
    return f


# ============================================================ layout E: tier list
TIERS = [('PAY FOR IT', TEAL), ('DEPENDS', AMBER_D), ('SKIP', OX)]


def layout_E(spec, tl):
    """Tier list. 4-6 real packshots, each gets a hero cut (brand huge, price + tag slam) then drops into its tier
    on the board (camera pushes toward it, it is ringed, earlier items dim a touch).
    spec: cold {title, sub, slugs?, beats? [{word, slug}], sub_word?}, header,
          items [{slug, brand, price, tier: 0|1|2, s, word?, dt?, tag?, note?, hero?}], q_s, question, credit.
    variant E2: cream spotlight + per-unit bar ladder (see layout_E2). variant E3: shade ladder (see layout_E3)."""
    if spec.get('variant') == 'E2': return layout_E2(spec, tl)
    if spec.get('variant') == 'E3': return layout_E3(spec, tl)
    if spec.get('variant') == 'E4': return layout_E4(spec, tl)
    if spec.get('variant') == 'E5':                  # Dec 25: 'percent pour' (kit/lib/v3_e5.py)
        from v3_e5 import layout_E5; return layout_E5(spec, tl, globals())
    if spec.get('variant') == 'E6':                  # Dec 27: 'tier ladder' (E1 grammar rebuilt, kit/lib/v3_e6.py)
        from v3_e6 import layout_E6; return layout_E6(spec, tl, globals())
    S = tl.s; end = tl.end; items = []
    for it in spec['items']:
        at = tl.word(it['word'], S(it['s'])) if it.get('word') else S(it['s']) + it.get('dt', 0.05)
        items.append(dict(it, at=at, drop=at + it.get('hero', 1.15)))
    cold = spec['cold']; TOP, TH = 330, 370
    TL_ = [(lab, TIERS[k][1]) for k, lab in enumerate(spec.get('tiers', [x[0] for x in TIERS]))]
    cslugs = cold.get('slugs') or [i['slug'] for i in spec['items']]
    beats = [(tl.word(bt['word'], 0.0, 0.5 * k, before=S(1)), bt['slug']) for k, bt in enumerate(cold.get('beats', []))]
    t_sub = tl.word(cold['sub_word'], beats[-1][0] + 0.3 if beats else 0.1, before=S(1)) if cold.get('sub_word') else 0.1
    tl.fx(0.0, 'slam', 0.9)
    for x, _ in beats[1:]: tl.fx(x, 'whoosh', 0.6)
    tl.fx(t_sub, 'slam', 0.8)
    for it in items:
        tl.fx(it['at'] - 0.03, 'whoosh', 0.7); tl.fx(it['at'] + 0.4, 'pop', 0.7)
        tl.fx(it['drop'], 'whoosh', 0.6); tl.fx(it['drop'] + 0.35, 'slam', 0.8)
    tl.fx(S(spec['q_s']) - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)

    LW = 370                                                       # tier label column: labels at 64 px
    def pos(it):
        k = it['tier']; row = [x['slug'] for x in items if x['tier'] == k]; j = row.index(it['slug'])
        y0 = TOP + k * (TH + 20); return LW + (W - 40 - LW) * (j + 0.5) / len(row), y0 + TH / 2

    def board(t, cur):
        im = bg(t, False); brandbar(im, False)
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        first = {k: min([i['drop'] for i in items if i['tier'] == k] or [1e9]) for k in range(len(TL_))}
        for k, (lab, col) in enumerate(TL_):
            if t < first[k]: continue
            y0 = TOP + k * (TH + 20); hot = cur is not None and cur['tier'] == k and t >= cur['drop']
            d.rounded_rectangle((40, y0, W - 40, y0 + TH), radius=24, fill=col + (70 if hot else 38,), outline=col + (255,), width=8 if hot else 4)
            d.rounded_rectangle((40, y0, LW, y0 + TH), radius=24, fill=col + (255,))
        im.alpha_composite(ov)
        for k, (lab, col) in enumerate(TL_):
            if t < first[k]: continue
            y0 = TOP + k * (TH + 20); ws = lab.split()
            for j, word in enumerate(ws):
                text(im, word, (40 + LW) / 2, y0 + TH / 2 + (j - (len(ws) - 1) / 2) * 76, fit(word, 64, LW - 70, 'sans:Bold'), WHITE, 'sans:Bold')
        for it in items:
            if t < it['drop']: continue
            cx, cy = pos(it); p = clamp((t - it['drop']) / 0.35); yy = cy - 700 * (1 - ease_back(p, 1.2))
            lift = 1 + 0.1 * P(t, it['drop'] + 0.35, 0.3) if it is cur else 1.0
            ph = fh(it['slug'], 210, 290) * lift
            place(im, it['slug'], cx, yy - 40, ph, a=min(1, p * 2), shadow=it is cur)
            if p >= 1: text(im, it['price'], cx, cy + 148, 64, INK, 'sans:Bold', a=P(t, it['drop'] + 0.35, 0.2))
        # camera: push toward the item that just landed
        if cur is not None and t >= cur['drop']:
            cx, cy = pos(cur); z = 1 + 0.045 * P(t, cur['drop'], 1.4)
            cw, ch = W / z, H / z; x0 = (W - cw) / 2; y0 = min(max(cy - ch / 2, 0), H - ch)
            im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
        if cur is not None and t >= cur['drop'] + 0.6 and cur.get('why'):
            sticker(im, cur['why'], W / 2, 190, 64, t, cur['drop'] + 0.6, bg=TL_[cur['tier']][1], rot=-2, s0=1.1)
        else:
            hd = spec['header'].split('|')
            for k, ln in enumerate(hd):
                text(im, ln.strip(), W / 2, 150 + k * 84 - (len(hd) - 1) * 20, fit(ln.strip(), 76, 960), INK)
        footer(im, spec['credit'], False); return im

    def hero(t, it):
        lt_ = t - it['at']; im = bg(t, True)
        sl = it['slug']; place(im, sl, W / 2, 860, fh(sl, 760, 860) * (1.0 + 0.06 * lt_))
        text(im, it['brand'], W / 2, 200, fit(it['brand'], 140, 1000), WHITE)
        if it.get('note'): rise(im, it['note'], W / 2, 330, fit(it['note'], 64, 1000, 'sans:Bold'), AMBER, t, it['at'] + 0.1, 'sans:Bold')
        sticker(im, it.get('tag') or it['price'], W / 2, 1360, 96, t, it['at'] + 0.4, bg=TL_[it['tier']][1], rot=-5)
        footer(im, spec['credit'], True); return im

    def f(t):
        if t < S(1):                                               # ---- cold open: the named products, a beat per name
            im = bg(t, True); n = len(cslugs); z = 1 + 0.04 * t
            on = max([k for k, (x, _) in enumerate(beats) if t >= x] or [-1])
            hot = beats[on][1] if on >= 0 and t < t_sub else None
            cols = min(3, n); rows = math.ceil(n / cols)
            for k, s_ in enumerate(cslugs):
                r, c = divmod(k, cols); cx = (c + 0.5) * W / cols; cy = 700 + r * 520
                g = 1.15 if s_ == hot else (0.92 if hot else 1.0)
                place(im, s_, cx, cy, fh(s_, W / cols - 90, 600) * z * g)
            for k, ln in enumerate(cold['title'].split('|')):
                text(im, ln.strip(), W / 2, 160 + k * 118, fit(ln.strip(), 112, 1000), WHITE)
            if hot:
                it = next((i for i in items if i['slug'] == hot), None); hk = cslugs.index(hot)
                hx = (hk % cols + 0.5) * W / cols
                hb = 700 + fh(hot, W / cols - 90, 600) * z * 1.15 / 2
                if it: slam(im, it['price'], hx, min(hb + 70, 1240), 96, AMBER, t, beats[on][0], 'sans:Bold')
            if t >= t_sub:
                for k, s_ in enumerate(cslugs):
                    it = next((i for i in items if i['slug'] == s_), None)
                    if it: rise(im, it['price'], (k % cols + 0.5) * W / cols, 1110, 88, AMBER, t, t_sub + 0.1 * k, 'sans:Bold')
            stamp(im, cold['sub'], W / 2, 1300, 84, t, 0.0 if t < t_sub else t_sub, AMBER, rot=-4)
            footer(im, spec['credit'], True); return im
        if t < S(spec['q_s']):
            cur = ([i for i in items if i['at'] <= t] or [None])[-1]
            if cur is not None and t < cur['drop']: return hero(t, cur)
            return board(t, cur)
        t0 = S(spec['q_s']); im = bg(t, True); brandbar(im, True)
        y = 330
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 112, 980)):
            slam(im, ' '.join(ln), W / 2, y, 112, WHITE, t, t0 + 0.15 * k); y += 132
        its = sorted(items, key=lambda i: i.get('per', 0)); n = len(its)
        for k, it in enumerate(its):
            ta = t0 + 0.1 * k; p = P(t, ta, 0.18)
            if p <= 0: continue
            cx = (k + 0.5) * W / n; big = 1.2 if k == n - 1 else 1.0
            place(im, it['slug'], cx, 1000 + 160 * (1 - p), fh(it['slug'], W / n - 20, 380) * big, a=p)
            if 'per' in it: text(im, '${:.2f}'.format(it['per']), cx, 1250, 64, AMBER if k == n - 1 else WHITE, 'sans:Bold', a=min(1, p * 2))
        rise(im, 'PER ML · Tell me below ↓', W / 2, 1380, 72, AMBER, t, t0 + 0.1 * n + 0.2, 'sans:Bold')
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout E, variant E2: spotlight + per-unit bar ladder
def _bar(im, x0, y0, w, h, col, a=1.0):
    if w < 2: return
    ov = Image.new('RGBA', (int(w) + 4, int(h) + 4), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((0, 0, int(w), int(h)), radius=int(h) // 2, fill=col + (int(255 * a),))
    _paste(im, ov, int(x0), int(y0))


def _pill(im, s, cx, cy, size, bgc, fg=WHITE, a=1.0, font='sans:Bold'):
    f = sans(size, font[5:]); w = int(f.getlength(s)) + size; h = int(size * 1.4)
    tag = Image.new('RGBA', (w + 4, h + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
    d.rounded_rectangle((2, 2, w + 2, h + 2), radius=h // 2, fill=bgc + (255,)); d.text((w / 2 + 2, h / 2 + 2), s, font=f, fill=fg + (255,), anchor='mm')
    if a < 1: tag.putalpha(tag.split()[3].point(lambda v: int(v * a)))
    _paste(im, tag, int(cx - tag.width / 2), int(cy - tag.height / 2))


def layout_E2(spec, tl):
    """Cream page, three acts. (1) cold open: one product at a time fills the frame as its brand is spoken (brand huge,
    price pill), then the trio lines up under a stamp. (2) ingredient match: the shared ingredient names slam in one
    at a time with each product's list position popping under its card. (3) spotlight + ladder: the spoken product
    owns the top half (card push-in, price pill) while its per-unit bar grows in a ranked ladder below with a ticking
    counter; a verdict beat puts two cards head to head with the gap stamped. End card: question + all three per-unit.
    spec: cold {beats [{word, slug, brand, price}], sub_word, sub, title}, match {s, header, rows [{word, name, pos[3]}]},
          items [{slug, brand, price, per, unit, s, word?}], verdict {s, a, b, gap, header}, q_s, question, end_tag, credit."""
    S = tl.s; end = tl.end; cold = spec['cold']; mt = spec['match']; vd = spec['verdict']
    order = [b['slug'] for b in cold['beats']]
    beats = [(0.0 if k == 0 else tl.word(b['word'], 0.2, 0.7 * k, before=S(1)), b) for k, b in enumerate(cold['beats'])]
    t_sub = tl.word(cold['sub_word'], beats[-1][0] + 0.3, before=S(1)) if cold.get('sub_word') else S(1) - 0.6
    rows = [(S(mt['s']) if k == 0 else tl.word(r['word'], S(mt['s']) + 0.4, S(mt['s']) + 1.2, before=S(mt['s'] + 1)), r) for k, r in enumerate(mt['rows'])]
    items = []
    for it in spec['items']:
        at = tl.word(it['word'], S(it['s']) - 0.1, S(it['s'])) if it.get('word') else S(it['s'])
        items.append(dict(it, at=at))
    t_v = S(vd['s']); t_q = S(spec['q_s'])
    pmax = max(i['per'] for i in items)
    tl.fx(0.0, 'slam', 0.9)
    for x, _ in beats[1:]: tl.fx(x - 0.03, 'whoosh', 0.7)
    tl.fx(t_sub, 'slam', 0.9)
    for x, _ in rows:
        tl.fx(x, 'whoosh', 0.6)
        for j in range(3): tl.fx(x + 0.35 + 0.15 * j, 'pop', 0.6)
    for it in items:
        tl.fx(it['at'] - 0.03, 'whoosh', 0.7); tl.fx(it['at'] + 0.35, 'pop', 0.8)
        for j in range(5): tl.fx(it['at'] + 0.7 + 0.1 * j, 'tick', 0.45)
    tl.fx(t_v, 'whoosh', 0.7); tl.fx(t_v + 0.45, 'slam', 0.9)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)
    brand = {i['slug']: i['brand'] for i in items}

    def card(im, slug, cx, cy, h, a=1.0, maxw=None):
        hh = fh(slug, maxw or 2000, h); place(im, slug, cx, cy, hh, a=a); return hh

    def ladder(im, t, hot=None, dim=None, y0=1060, only=None):
        """ranked per-unit bars: brand (64 px, wraps to 2 lines) | bar | value. A row appears as its item is spoken; the
        bar grows in 0.25 s and the value is printed final (no partial counter frames). Dimmed rows stay >= 4.5:1."""
        RH = 158; BX = 470; BW = 250; u0 = items[0]['unit']
        gmax = max(i['per'] for i in items if i['unit'] == u0)
        for k, it in enumerate(items):
            ta = it['at'] + 1.7
            if t < ta or (only and it['slug'] not in only): continue
            y = y0 + k * RH; p = P(t, ta, 0.25); dm = bool(dim and it['slug'] in dim)
            col = MUTED if dm else INK
            if hot == it['slug']:
                ov = Image.new('RGBA', (W - 60, RH - 10), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((0, 0, W - 61, RH - 11), radius=22, fill=AMBER + (70,))
                _paste(im, ov, 30, int(y - (RH - 10) / 2))
            odd_ = it['unit'] != u0
            if odd_: _bar(im, 40, y - RH / 2 - 3, W - 80, 6, RULE)       # set apart: no rank against the other unit
            else: text(im, str(sum(1 for i in items[:k + 1] if i['unit'] == u0)), 70, y, 80, AMBER_D)
            ws = it['brand'].split() if sans(72, 'Bold').getlength(it['brand']) > BX - 150 else [it['brand']]
            for q, ln in enumerate(ws):
                text(im, ln, 120, y + (q - (len(ws) - 1) / 2) * 70, 72, col, 'sans:Bold', anchor='l')
            if it['unit'] == u0:
                bw = BW * it['per'] / gmax * p
                _bar(im, BX, y - 28, bw, 56, OX if it['per'] == gmax else TEAL, a=0.45 if dm else 1.0)
            else:
                bw = 0; text(im, it.get('unit_note', ''), BX + 10, y, 72, MUTED, 'sans:SemiBold', a=min(1, p * 3), anchor='l')
                if it.get('unit_note'): bw = sans(72, 'SemiBold').getlength(it['unit_note']) + 10
            text(im, '${:.2f}{}'.format(it['per'], it['unit']), BX + bw + 20, y, 72, col, 'sans:Bold', a=min(1, p * 3), anchor='l')

    def f(t):
        im = bg(t, False)
        if t < S(1):                                                 # ---- act 1: cold open
            if t < t_sub:
                k = max(j for j, (x, _) in enumerate(beats) if t >= x or j == 0); x0, b = beats[k]
                z = (1 + 0.05 * (t - x0)) * (1 + 0.08 * (1 - P(t, x0, 0.18)) if k else 1)   # hard cut + punch-in
                card(im, b['slug'], W / 2, 810, 1160 * z, maxw=940)
                text(im, b['brand'], W / 2, 140, fit(b['brand'], 140, 960), INK)
                sticker(im, b['price'], W / 2 + 250, 1400, 96, t, x0 + (0.12 if k else 0.0), bg=TEAL, rot=-5)
                if cold.get('title') and k == 0: sticker(im, cold['title'], W / 2 - 200, 330, 72, t, 0.0, bg=OX, rot=-3, s0=1.0)
            else:
                for j, sl in enumerate(order):
                    p = P(t, t_sub + 0.06 * j, 0.3); cx = (j + 0.5) * W / 3
                    card(im, sl, cx, 740 + 120 * (1 - p), 640, a=p, maxw=340)
                    for q, ln in enumerate(brand[sl].split()):
                        text(im, ln, cx, 1120 + q * 76, 72, INK, 'sans:Bold', a=p)
                text(im, cold.get('title', ''), W / 2, 260, fit(cold.get('title', ''), 96, 980), INK)
                stamp(im, cold['sub'], W / 2, 1330, 80, t, t_sub + 0.15, OX, rot=-4)
            footer(im, spec['credit']); return im
        if t < (items[0]['at'] if items else t_v):                   # ---- act 2: ingredient match
            text(im, mt['header'], W / 2, 140, fit(mt['header'], 80, 1000, 'sans:Bold'), INK, 'sans:Bold')
            for j, sl in enumerate(order):
                cx = (j + 0.5) * W / 3; z = 1 + 0.04 * (t - S(1))
                card(im, sl, cx, 470, 470 * z, maxw=340)
            for k, (x, r) in enumerate(rows):
                if t < x: continue
                y = 850 + k * 290; lns = r['name'].split('|'); n = len(lns)
                for q, ln in enumerate(lns):                      # long names wrap ('|') instead of shrinking under 64 px
                    slam(im, ln, W / 2, y + (q - (n - 1) / 2) * 92, fit(ln, 84, 980), OX if k == 0 else TEAL, t, x)
                by = y + 120 + (n - 1) * 46
                for j, ps in enumerate(r['pos']):
                    cx = (j + 0.5) * W / 3; tp = x + 0.35 + 0.15 * j
                    if t >= tp: sticker(im, ps, cx, by, 72, t, tp, bg=OX if k == 0 else TEAL, rot=0, s0=1.5)
                marker(im, (60, by + 48, W - 60, by + 56), t, x + 0.4, AMBER, 0.6, 200)
            footer(im, spec['credit']); return im
        if t < t_v:                                                  # ---- act 3: spotlight + ladder
            cur = [i for i in items if i['at'] <= t][-1]; lt_ = t - cur['at']
            p = ease_back(clamp(lt_ / 0.32), 1.1); tb = cur['at'] + 1.25
            if t < tb or not cur.get('math'):
                cx = W / 2 + (1 - p) * 760
                card(im, cur['slug'], cx, 600, 700 * (1 + 0.05 * lt_), maxw=760)
                sticker(im, cur['price'], W / 2 + 300, 900, 80, t, cur['at'] + 0.35, bg=TEAL, rot=-6)
            else:
                q = P(t, tb, 0.3); cx = W / 2 - (W / 2 - 300) * q
                card(im, cur['slug'], cx, 600, (700 - 120 * q) * (1 + 0.05 * lt_), maxw=760 - 260 * q)
                for j, ln in enumerate(cur['math']):
                    slam(im, ln, 790, 430 + j * 150, fit(ln, 104 if j != 1 else 88, 520), (INK, MUTED, TEAL)[min(j, 2)], t, tb + 0.15 + 0.25 * j)
            text(im, cur['brand'], W / 2, 150, fit(cur['brand'], 120, 1000), INK)
            ladder(im, t, hot=cur['slug'])
            footer(im, spec['credit']); return im
        if t < t_q:                                                  # ---- verdict: head to head
            lt_ = t - t_v
            for j, sl in enumerate((vd['a'], vd['b'])):
                p = P(t, t_v + 0.08 * j, 0.32); cx = W / 2 + (-1 if j == 0 else 1) * (250 + (1 - p) * 90)
                hh = 440 * (1 + 0.04 * lt_); card(im, sl, cx, 300 + hh / 2, hh, a=p, maxw=420)
                ws = brand[sl].split() if sans(72, 'Bold').getlength(brand[sl]) > 440 else [brand[sl]]
                for q, ln in enumerate(ws): text(im, ln, cx, 790 + q * 74, 72, INK, 'sans:Bold', a=p)
            text(im, vd['header'], W / 2, 160, fit(vd['header'], 72, 980, 'sans:Bold'), INK, 'sans:Bold')
            if vd.get('note'): text(im, vd['note'], W / 2, 250, fit(vd['note'], 64, 980, 'sans:SemiBold'), MUTED, 'sans:SemiBold')
            stamp(im, vd['gap'], W / 2, 1010, 84, t, t_v + 0.45, OX, rot=-2)
            ladder(im, t, hot=vd['a'], y0=1180, only=(vd['a'], vd['b']))
            footer(im, spec['credit']); return im
        t0 = t_q; y = 230                                            # ---- end card
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 104, 980)):
            text(im, ' '.join(ln), W / 2, y, 104, INK, scale=1.0 + 0.25 * (1 - P(t, t0, 0.2))); y += 124
        hot = int((t - t0 - 0.3) / 0.55) if t >= t0 + 0.3 else -1; u0 = items[0]['unit']
        for j, it in enumerate(items):
            p = P(t, t0, 0.2); g = 1.12 if j == hot else 1.0; odd = it['unit'] != u0
            cx = (190, 520, 875)[j] if len(items) == 3 else (j + 0.5) * W / len(items)
            card(im, it['slug'], cx, 760 + 60 * (1 - p), 520 * g, maxw=310 * g)
            text(im, '${:.2f}{}'.format(it['per'], it['unit']), cx, 1110, 80 if j == hot else 72, (MUTED if odd else OX) if j == hot else (MUTED if odd else TEAL), 'sans:Bold')
            if odd:
                _bar(im, 700, 480, 6, 760, RULE)
                text(im, it.get('end_note', 'by ml'), cx, 1195, 72, MUTED, 'sans:SemiBold')
        rise(im, spec.get('end_tag', 'Tell me below ↓'), W / 2, 1340, 80, AMBER_D, t, t0 + 0.3 + 0.55 * len(items), 'sans:Bold')
        footer(im, spec['credit']); return im
    return f


# ============================================================ layout F: Price Guess (directive 2026-12-07 §3)
def layout_F(spec, tl):
    """Cream page. Two real products, same headline active; which one costs $X? (1) stake cold open: both brand
    studio cards fill the frame under 'SAME 10%. ONE IS $42.', each price tag covered by a redaction bar; the $42
    sticker swings between them. (2) three clues (cut on 'clue'): each adds a segment to the clue bar (the spine)
    and lands evidence under BOTH products on the spoken word (same test for both brands). (3) reveal: the redaction
    bars slide off on the spoken prices. (4) per-ml bars + the multiple. End card: the question, two compositions.
    spec: prods [{slug, name, price, v_ml, ml_txt, col}] (left, right), stake [l1, l2], guess_price, guess_word,
          clues [{s, title, word?, kind: same|rank|extras, ...}], reveal {s, words [w_left, w_right]},
          perml {s, word, mult}, q_s, question, credit."""
    if spec.get('variant') == 'F2':                  # Dec 23: 'the lineup' (kit/lib/v3_f2.py)
        from v3_f2 import layout_F2; return layout_F2(spec, tl, globals())
    if spec.get('variant') == 'F3':                  # Dec 27: 'hang tags' (kit/lib/v3_f3.py)
        from v3_f3 import layout_F3; return layout_F3(spec, tl, globals())
    S = tl.s; end = tl.end; t_q = S(spec['q_s']); cl = spec['clues']
    COLS = {'OX': OX, 'TEAL': TEAL, 'INK': INK, 'AMBER_D': AMBER_D}
    L, R = [dict(pr, col=COLS[pr.get('col', 'INK')]) for pr in spec['prods']]
    t_g = tl.word(spec.get('guess_word', r'^\$?42|^forty'), 0.4, 1.2, before=S(1))
    t_which = tl.word(r'^which', t_g + 0.3, t_g + 0.9, before=S(1) + 0.2)
    for c in cl:
        c['t0'] = S(c['s']) - 0.05
        c['tw'] = [tl.word(w, c['t0'] + 0.2, c['t0'] + 0.7 + 0.5 * k, before=S(c['s'] + 1)) - 0.05 for k, w in enumerate(c.get('words', []))]
    rv = spec['reveal']; t_rv = S(rv['s']) - 0.05
    t_rl = tl.word(rv['words'][0], t_rv, t_rv + 0.4, before=S(rv['s'] + 1)) - 0.05
    t_rr = max(t_rl + 0.5, tl.word(rv['words'][1], t_rl + 0.4, t_rl + 1.2, before=S(rv['s'] + 1)) - 0.05)
    pm = spec['perml']; t_pm = S(pm['s']) - 0.05; t_mult = tl.word(pm.get('word', r'^three|^3'), t_pm + 0.3, t_pm + 0.9, before=t_q) - 0.05
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.6, 'whoosh', 0.6); tl.fx(t_g, 'slam', 1.0); tl.fx(t_which, 'tick', 0.6)
    for c in cl:
        tl.fx(c['t0'], 'whoosh', 0.8)
        for x in c['tw']: tl.fx(x, 'slam', 0.7)
    tl.fx(t_rv, 'whoosh'); tl.fx(t_rl, 'print', 1.0); tl.fx(t_rl + 0.3, 'ding', 0.5); tl.fx(t_rr, 'print', 1.0); tl.fx(t_rr + 0.3, 'ding', 0.5)
    tl.fx(t_pm, 'whoosh'); [tl.fx(t_pm + 0.15 + 0.08 * k, 'tick', 0.4) for k in range(6)]; tl.fx(t_mult, 'slam', 1.0)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 1.5, 'whoosh', 0.6); tl.fx(end - 0.2, 'ding', 0.6)
    CX = (285, W - 285)

    def redact(im, cx, cy, t, p_off=0.0, price=None, col=OX, size=96):
        """price tag: the real price under a black redaction bar that slides off right as p_off goes 0 -> 1"""
        f = sans(size, 'Bold'); s = price or '$00.00'; w = int(f.getlength(s)) + size; h = int(size * 1.45)
        w = max(w, 380); x0, y0 = int(cx - w / 2), int(cy - h / 2)
        d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=h // 2, fill=(col if p_off > 0 else INK) + (255,))
        if p_off > 0: text(im, s, cx, cy, size, WHITE, 'sans:Bold', scale=1 + 0.18 * (1 - ease(clamp(p_off))))
        if p_off < 1:
            xo = 0; lift = int(160 * ease(clamp(p_off))); fade = 1 - ease(clamp(p_off))
            bar = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); bd = ImageDraw.Draw(bar)
            bd.rounded_rectangle((8, 8, w + 8, h + 8), radius=h // 2, fill=INK + (255,))
            for k in range(3): bd.rounded_rectangle((40 + k * (w - 60) // 3, h // 2 - 6, 40 + k * (w - 60) // 3 + (w - 60) // 3 - 24, h // 2 + 22), radius=12, fill=(60, 62, 64, 255))
            bd.text((w // 2 + 8, h // 2 + 8), '?', font=sans(size, 'Bold'), fill=AMBER + (255,), anchor='mm')
            bar = bar.rotate(-3 + 2 * math.sin(t * 5 + cx) - 14 * ease(clamp(p_off)), expand=True, resample=Image.BICUBIC)
            if fade < 1: bar.putalpha(bar.split()[3].point(lambda v: int(v * fade)))
            _paste(im, bar, int(cx - bar.width / 2 + xo), int(cy - bar.height / 2 - lift))

    def spine(im, t, y, n_done, cur=-1):
        """clue bar: one segment per clue, filled as each clue lands (the running ticker)"""
        n = len(cl); gw = (W - 140 - 20 * (n - 1)) / n; d = ImageDraw.Draw(im)
        for k in range(n):
            x0 = 70 + k * (gw + 20); d.rounded_rectangle((x0, y, x0 + gw, y + 30), radius=15, fill=(226, 218, 204, 255))
            if k < n_done or k == cur:
                fill = 1.0 if k < n_done else ease(clamp((t - cl[k]['t0']) / 0.5))
                _bar(im, x0, y, gw * fill, 30, TEAL if k != cur else OX)

    def cards(im, t, cy, h, pulse=None, lift=(0, 0)):
        for j, pr in enumerate((L, R)):
            z = 1.0 + (0.07 if pulse == j else 0.0)
            place(im, pr['slug'], CX[j], cy - lift[j], fh(pr['slug'], 470, h) * z, rot=(-2 if j == 0 else 2))

    def f(t):
        im = bg(t, False)
        if t >= t_q:                                         # ---- end card (two compositions)
            t0 = t_q
            for k, ln in enumerate(spec['question'].split('|')):
                slam(im, ln.strip(), W / 2, 170 + 135 * k, fit(ln.strip(), 112, 1000), INK, t, t0 + 0.12 * k)
            if t < t0 + 1.5:                                 # part 1: both products with their revealed prices, lit in turn
                hot = int(max(0, t - t0 - 0.3) / 0.7) % 2
                cards(im, t, 820, 760, pulse=hot)
                for j, pr in enumerate((L, R)): redact(im, CX[j], 1320, t, 1.0, pr['price'], pr['col'], 92)
            else:                                            # part 2: the per-ml split, halves alternate
                t2 = t0 + 1.5; hot = int((t - t2) / 0.7) % 2; d = ImageDraw.Draw(im)
                for j, pr in enumerate((L, R)):
                    x0 = 40 + j * 510; d.rounded_rectangle((x0, 470, x0 + 490, 1420), radius=28, fill=(pr['col'] if hot == j else (226, 218, 204)) + (255,))
                    fg = WHITE if hot == j else INK
                    place(im, pr['slug'], x0 + 245, 800, fh(pr['slug'], 360, 520) * (1.06 if hot == j else 1.0), shadow=False)
                    text(im, pr['ml_txt'], x0 + 245, 1170, fit(pr['ml_txt'], 92, 450, 'sans:Bold'), fg, 'sans:Bold')
                    text(im, 'PER ML', x0 + 245, 1290, 72, fg, 'sans:Bold')
            footer(im, spec['credit']); return im
        if t < S(1) - 0.05:                                  # ---- stake cold open
            text(im, spec['stake'][0], W / 2, 150, fit(spec['stake'][0], 140, 1000), INK, scale=1 + 0.08 * (1 - P(t, 0, 0.25)))
            text(im, spec['stake'][1], W / 2, 295, fit(spec['stake'][1], 100, 1000, 'sans:Bold'), OX, 'sans:Bold')
            t_b1 = tl.word(r'^choice', 0.3, 0.6, before=1.2); t_b2 = tl.word(r'^ordinary', t_b1 + 0.3, 1.1, before=2.0)
            t_same = tl.word(r'^same', t_b2 + 0.3, 2.1, before=S(1)) - 0.05
            if t < 0.6:                                      # frame 0: both labels big and readable, hard cut at 0.6 s
                for j, pr in enumerate((L, R)): place(im, pr['slug'], 272 + 536 * j, 900, fh(pr['slug'], 528, 1150) * (1 + 0.04 * t), shadow=False)
            elif t < t_same:                                 # each brand lands on its spoken name
                z = 1 + 0.03 * (t - 0.6); hot = 0 if t < t_b2 else 1
                cards(im, t, 860, 1000 * z, pulse=hot)
                ring(im, (CX[hot] - 240, 400, CX[hot] + 240, 1320), t, t_b1 if hot == 0 else t_b2, AMBER, 10, 0.3)
            else:
                z = 1 + 0.03 * (t - t_same); hot = int(max(0, t - t_which) / 0.45) % 2 if t >= t_which else -1
                cards(im, t, 800, 900 * z, pulse=hot if hot >= 0 else None)
                for j in range(2):
                    sticker(im, '10%', CX[j] + (-150 if j == 0 else 150), 470, 96, t, t_same + 0.12 * j, TEAL, rot=(-8 if j == 0 else 8))
                    redact(im, CX[j], 1360, t, size=92)
                if t >= t_g:                                 # the guess sticker swings between the two tags
                    sw = math.sin((t - t_g) * 4.2) if t >= t_g + 0.35 else 0.0
                    sticker(im, spec['guess_price'], W / 2 + 230 * sw, 1100, 130, t, t_g, OX, rot=-6 + 10 * sw)
                if hot >= 0: ring(im, (CX[hot] - 230, 380, CX[hot] + 230, 1220), t, t_which + 0.45 * int((t - t_which) / 0.45), AMBER, 10, 0.3)
            footer(im, spec['credit']); return im
        if t < t_rv:                                         # ---- the three clues
            k = max(i for i, c in enumerate(cl) if t >= c['t0'] or i == 0); c = cl[k]; lt_ = t - c['t0']
            text(im, f"CLUE {k + 1} OF {len(cl)}", W / 2, 95, 72, TEAL, 'sans:Bold')
            slam(im, c['title'], W / 2, 215, fit(c['title'], 120, 1000), INK, t, c['t0'])
            spine(im, t, 300, k, k)
            pulse = None
            if c['tw']: pulse = 0 if t < (c['tw'][1] if len(c['tw']) > 1 else 1e9) else 1
            cards(im, t, 680, 640 * (0.92 + 0.08 * ease(clamp(lt_ / 0.3))) * (1 + 0.02 * lt_), pulse=pulse if t >= c['tw'][0] else None)
            for j in range(2): redact(im, CX[j], 1060, t, size=72)
            kind = c['kind']
            if kind == 'same':                               # both get the same evidence pill, then a TIE stamp
                for j in range(2):
                    if t >= c['tw'][0] + 0.12 * j: sticker(im, c['value'], CX[j], 1230, 96, t, c['tw'][0] + 0.12 * j, TEAL, rot=(-4 if j == 0 else 4))
                if t >= c['tw'][0] + 0.5: stamp(im, c['verdict'], W / 2, 1390, 104, t, c['tw'][0] + 0.5, INK, rot=-3)
            elif kind == 'rank':                             # each brand's own list, top rows down to the active
                for j, pr in enumerate((L, R)):
                    tj = c['tw'][j] if j < len(c['tw']) else c['t0']
                    rows = c['rows'][j]; x0 = CX[j] - 235
                    for q, nm in enumerate(rows):
                        y = 1170 + 82 * q; a = ease(clamp((t - (c['t0'] + 0.1 + 0.08 * q)) / 0.2))
                        hit = q == len(rows) - 1
                        if hit and t >= tj: marker(im, (x0 - 4, y - 38, x0 + 474, y + 38), t, tj, AMBER, 0.3, 150)
                        text(im, f"{q + 1}  {nm}", x0, y, fit(f"{q + 1}  {nm}", 66, 470, 'sans:Bold'), OX if hit and t >= tj else INK, 'sans:Bold', a=a, anchor='l')
                    if t >= tj: stamp(im, f"No. {len(rows)}", CX[j], 720, 110, t, tj, OX, rot=(-6 if j == 0 else 6))
            elif kind == 'extras':                           # same check on both lists: is it there?
                for j, pr in enumerate((L, R)):
                    for q, (nm, has) in enumerate(c['checks'][j]):
                        tq = c['tw'][q] if q < len(c['tw']) else c['t0'] + 0.4 * (q + 1)
                        if t < tq: continue
                        y = 1200 + 115 * q; col = TEAL if has else MUTED
                        _pill(im, ('+ ' if has else 'NO ') + nm, CX[j], y, 66, col, a=P(t, tq, 0.2))
                if t >= c['t0'] + 0.1: text(im, c.get('note', "PER EACH BRAND'S FULL LIST"), W / 2, 1150 if t < (c['tw'][0] if c['tw'] else 0) else 1440, 64, MUTED, 'sans:Bold', a=P(t, c['t0'] + 0.1, 0.3))
            footer(im, spec['credit']); return im
        if t < t_pm:                                         # ---- reveal
            text(im, spec.get('reveal_title', 'THE ANSWER'), W / 2, 140, 130, INK, scale=1 + 0.08 * (1 - P(t, t_rv, 0.25)))
            spine(im, t, 260, len(cl))
            hot = 0 if t < t_rr else 1
            cards(im, t, 790, 900 * (1 + 0.025 * (t - t_rv)), pulse=hot if t >= t_rl else None)
            for j, (pr, tj) in enumerate(((L, t_rl), (R, t_rr))):
                redact(im, CX[j], 1360, t, clamp((t - tj) / 0.45) if t >= tj else 0.0, pr['price'], pr['col'], 96)
            footer(im, spec['credit']); return im
        lt_ = t - t_pm                                       # ---- per ml + the multiple
        text(im, 'PER ML', W / 2, 140, 130, INK, scale=1 + 0.08 * (1 - P(t, t_pm, 0.25)))
        vmax = max(L['v_ml'], R['v_ml'])
        for j, pr in enumerate((L, R)):
            y = 420 + 400 * j
            place(im, pr['slug'], 150, y + 50, fh(pr['slug'], 240, 360) * (1 + 0.03 * lt_), shadow=False)
            v = counter(t, t_pm + 0.1 + 0.15 * j, 0.6, 0, pr['v_ml'])
            _bar(im, 290, y - 10, 720 * v / vmax, 100, pr['col'])
            text(im, f"${v:.2f}", 310 + max(0, 720 * v / vmax - 260) if v / vmax > 0.45 else 320 + 720 * v / vmax, y + 40, 84, WHITE if v / vmax > 0.45 else pr['col'], 'sans:Bold', anchor='l')
            text(im, pr['name'], 290, y + 135, fit(pr['name'], 66, 720, 'sans:Bold'), INK, 'sans:Bold', anchor='l')
        if t < t_mult: text(im, '?', W / 2, 1220, 200, MUTED, a=0.55 + 0.45 * math.sin(t * 8), scale=1 + 0.15 * math.sin(t * 8))
        if t >= t_mult: stamp(im, pm['mult'], W / 2, 1220, 190, t, t_mult, OX, rot=-5)
        if t >= t_mult + 0.4: text(im, pm.get('sub', 'SAME 10%'), W / 2, 1420, 72, INK, 'sans:Bold', a=P(t, t_mult + 0.4, 0.25))
        footer(im, spec['credit']); return im
    return f


def layout_E3(spec, tl):
    """Cream page, "shade ladder" (Dec 11 2026). Two tinted products, how many shades does each brand sell?
    (1) stake cold open: both hero studio cards fill the frame under '$20 vs $40 / WHO HAS MORE SHADES?', price pills
    slam on the spoken prices, a shade-count scoreboard with '?' counters (the spine) appears on 'shades'. (2) same check
    for both labels: the shared filter names land under BOTH cards on the spoken word, then a SAME stamp. (3) brand B's
    range: its tint cards drop into a grid one per beat while its counter ticks. (4) brand A's range: every shade card
    cascades into a 5-column ladder with its shade code, the counter ticks to the total. (5) per-ml bars + the multiple.
    End card: part 1 the deepest shade on each list, part 2 the question + split halves that alternate.
    spec: prods [{key, name, hero, price, price_word, v_ml, ml_txt, col, shades [{slug, code}], count_label}] (A = the
          wide range, B = the short range), stake [l1, l2], shades_word, same {s, title, words[], pills[], verdict, note},
          rangeB {s, title, words[]?, extra}, rangeA {s, title, word?}, perml {s, word, mult, sub}, deep {title},
          q_s, question, credit."""
    S = tl.s; end = tl.end; t_q = S(spec['q_s'])
    COLS = {'OX': OX, 'TEAL': TEAL, 'INK': INK, 'AMBER_D': AMBER_D}
    A, B = [dict(pr, col=COLS[pr.get('col', 'INK')]) for pr in spec['prods']]
    nA, nB = len(A['shades']), len(B['shades'])
    t_pa = tl.word(A['price_word'], 0.3, 0.9, before=S(1))
    t_bb = tl.word(B.get('name_word', r'^super'), t_pa + 0.2, t_pa + 0.6, before=S(1))
    t_pb = tl.word(B['price_word'], t_bb + 0.1, t_bb + 0.5, before=S(1))
    t_sh = tl.word(spec.get('shades_word', r'^shade'), t_pb + 0.2, S(1) - 0.5, before=S(1) + 0.1) - 0.05
    sm = spec['same']; t_sm = S(sm['s']) - 0.05
    t_sw = [tl.word(w, t_sm + 0.2, t_sm + 0.6 + 0.6 * k, before=S(sm['s'] + 1)) - 0.05 for k, w in enumerate(sm['words'])]
    t_sv = t_sw[-1] + 0.55
    rb = spec['rangeB']; t_rb = S(rb['s']) - 0.05; t_rb1 = S(rb['s'] + 1) - 0.05
    tB = [t_rb + 0.25 + k * max(0.3, (t_rb1 - t_rb - 0.6) / nB) for k in range(nB)]
    ra = spec['rangeA']; t_ra = S(ra['s']) - 0.05; t_ra1 = S(ra['s'] + 1) - 0.05
    t_ra0 = tl.word(ra['word'], t_ra + 0.1, t_ra + 0.5, before=t_ra1) - 0.05 if ra.get('word') else t_ra + 0.3
    stepA = min(0.16, max(0.08, (t_ra1 - t_ra0 - 0.5) / nA))
    tA = [t_ra0 + k * stepA for k in range(nA)]
    pm = spec['perml']; t_pm = S(pm['s']) - 0.05; t_mult = tl.word(pm.get('word', r'^1|^one'), t_pm + 0.5, t_pm + 1.4, before=t_q) - 0.05
    tl.fx(0.0, 'slam', 0.9); tl.fx(t_pa, 'slam', 0.8); tl.fx(t_bb, 'whoosh', 0.6); tl.fx(t_pb, 'slam', 0.8); tl.fx(t_sh, 'tick', 0.7)
    tl.fx(t_sm, 'whoosh', 0.8); [tl.fx(x, 'pop', 0.7) for x in t_sw]; tl.fx(t_sv, 'slam', 0.8)
    tl.fx(t_rb, 'whoosh', 0.8); [tl.fx(x, 'pop', 0.6) for x in tB]
    tl.fx(t_ra, 'whoosh', 0.8); [tl.fx(x, 'tick', 0.45) for x in tA]; tl.fx(tA[-1] + 0.25, 'slam', 0.9)
    tl.fx(t_pm, 'whoosh'); [tl.fx(t_pm + 0.15 + 0.08 * k, 'tick', 0.4) for k in range(6)]; tl.fx(t_mult, 'slam', 1.0)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 1.5, 'whoosh', 0.6); tl.fx(end - 0.2, 'ding', 0.6)
    CX = (285, W - 285)

    def board(im, t, y, cA, cB, hot=None):
        """the spine: shade-count scoreboard, one full-width row per brand with a live counter ('?' until counted)"""
        d = ImageDraw.Draw(im)
        for j, (pr, c) in enumerate(((A, cA), (B, cB))):
            yy = y + 112 * j; on = hot == j
            d.rounded_rectangle((60, yy - 50, W - 60, yy + 50), radius=50, fill=(pr['col'] if on else (226, 218, 204)) + (255,))
            fg = WHITE if on else INK
            text(im, pr['name'], 100, yy, fit(pr['name'], 68, 760, 'sans:Bold'), fg, 'sans:Bold', anchor='l')
            s = '?' if c is None else str(int(c))
            text(im, s, W - 100, yy, 84, fg, 'sans:Bold', anchor='r', scale=1.0 + (0.12 * math.sin(t * 9) if c is None else 0))

    def heroes(im, t, cy, h, pulse=None):
        for j, pr in enumerate((A, B)):
            z = 1.0 + (0.12 if pulse == j else 0.0)
            place(im, pr['hero'], CX[j], cy - (30 if pulse == j else 0), fh(pr['hero'], 480, h) * z, rot=(-2 if j == 0 else 2))

    def f(t):
        im = bg(t, False)
        if t >= t_q:                                            # ---- end card, two compositions
            t0 = t_q
            if t < t0 + 1.5:                                    # part 1: the deepest shade on each list
                slam(im, spec['deep']['title'], W / 2, 150, fit(spec['deep']['title'], 110, 1000), INK, t, t0)
                hot = int(max(0, t - t0 - 0.3) / 0.7) % 2
                for j, pr in enumerate((A, B)):
                    dp = next((x for x in pr['shades'] if x['code'] == pr.get('deep')), pr['shades'][-1])
                    place(im, dp['slug'], CX[j], 760, fh(dp['slug'], 470, 900) * (1.07 if hot == j else 1.0), rot=(-2 if j == 0 else 2))
                    _pill(im, dp['code'], CX[j], 1330, fit(dp['code'], 96, 460, 'sans:Bold'), pr['col'])
            else:                                               # part 2: the question + split halves that alternate
                for k, ln in enumerate(spec['question'].split('|')):
                    slam(im, ln.strip(), W / 2, 170 + 135 * k, fit(ln.strip(), 112, 1000), INK, t, t0 + 1.5 + 0.12 * k)
                t2 = t0 + 1.5; hot = int((t - t2) / 0.7) % 2; d = ImageDraw.Draw(im)
                for j, pr in enumerate((A, B)):
                    x0 = 40 + j * 510; d.rounded_rectangle((x0, 470, x0 + 490, 1420), radius=28, fill=(pr['col'] if hot == j else (226, 218, 204)) + (255,))
                    fg = WHITE if hot == j else INK
                    place(im, pr['hero'], x0 + 245, 760, fh(pr['hero'], 380, 480) * (1.06 if hot == j else 1.0), shadow=False)
                    text(im, pr['count_label'], x0 + 245, 1095, fit(pr['count_label'], 92, 450, 'sans:Bold'), fg, 'sans:Bold')
                    text(im, pr['ml_txt'] + ' / ML', x0 + 245, 1250, fit(pr['ml_txt'] + ' / ML', 80, 450, 'sans:Bold'), fg, 'sans:Bold')
            footer(im, spec['credit']); return im
        if t < t_sm:                                            # ---- stake cold open
            text(im, spec['stake'][0], W / 2, 150, fit(spec['stake'][0], 140, 1000), INK, scale=1 + 0.08 * (1 - P(t, 0, 0.25)))
            text(im, spec['stake'][1], W / 2, 290, fit(spec['stake'][1], 92, 1000, 'sans:Bold'), OX, 'sans:Bold')
            if t < t_sh:                                        # brand names under the products until the scoreboard lands
                for j, pr in enumerate((A, B)):
                    for q, ln in enumerate(pr.get('label_lines', [pr['name']])):
                        text(im, ln, 272 + 536 * j, 1350 + 80 * q, fit(ln, 72, 500, 'sans:Bold'), pr['col'], 'sans:Bold')
            if t < 0.6:                                         # frame 0: both labels big, hard cut at 0.6 s
                for j, pr in enumerate((A, B)): place(im, pr['hero'], 272 + 536 * j, 830, fh(pr['hero'], 528, 960) * (1 + 0.04 * t), shadow=False)
            else:
                z = 1 + 0.03 * (t - 0.6)
                hot = 0 if t < t_bb else 1
                if t >= t_sh: hot = int((t - t_sh) / 0.45) % 2
                cy = 850 if t < t_sh else 830
                heroes(im, t, cy, (840 if t < t_sh else 720) * z, pulse=hot)
                ring(im, (CX[hot] - 240, cy - 470, CX[hot] + 240, cy + 450), t, (0.6 if hot == 0 else t_bb) if t < t_sh else t_sh + 0.45 * int((t - t_sh) / 0.45), AMBER, 10, 0.3)
                for j, (pr, tp) in enumerate(((A, t_pa), (B, t_pb))):
                    if t >= tp: sticker(im, pr['price'], CX[j] + (-120 if j == 0 else 120), 470, 110, t, tp, pr['col'], rot=(-8 if j == 0 else 8))
                if t >= t_sh: board(im, t, 1300, None, None, hot)
            footer(im, spec['credit']); return im
        if t < t_rb:                                            # ---- same check on both labels
            lt_ = t - t_sm
            slam(im, sm['title'], W / 2, 140, fit(sm['title'], 120, 1000), INK, t, t_sm)
            board(im, t, 262, None, None)
            heroes(im, t, 800, 540 * (0.92 + 0.08 * ease(clamp(lt_ / 0.3))) * (1 + 0.02 * lt_), pulse=(int(lt_ / 0.6) % 2))
            for q, (tw, nm) in enumerate(zip(t_sw, sm['pills'])):   # one shared row per filter, a check under each brand
                if t < tw: continue
                y = 1140 + 125 * q
                _pill(im, nm, W / 2, y, fit(nm, 72, 640, 'sans:Bold'), INK, a=P(t, tw, 0.2))
                for j in range(2):
                    if t >= tw + 0.12 * j:                     # drawn check badge (the fonts have no check glyph)
                        pz = ease_back(clamp((t - tw - 0.12 * j) / 0.25)); r = 46 * pz; cx = 95 if j == 0 else W - 95
                        if r > 4:
                            d = ImageDraw.Draw(im); d.ellipse((cx - r, y - r, cx + r, y + r), fill=TEAL + (255,))
                            d.line([(cx - 0.45 * r, y + 0.02 * r), (cx - 0.1 * r, y + 0.36 * r), (cx + 0.5 * r, y - 0.36 * r)], fill=WHITE + (255,), width=max(2, int(0.2 * r)), joint='curve')
            if t >= t_sv: stamp(im, sm['verdict'], W / 2, 1395, 96, t, t_sv, INK, rot=-3)
            footer(im, spec['credit']); return im
        if t < t_ra:                                            # ---- the short range: B's tints drop into a grid
            slam(im, rb['title'], W / 2, 140, fit(rb['title'], 120, 1000), INK, t, t_rb)
            nb = sum(1 for x in tB if t >= x)
            board(im, t, 262, None, min(nb, rb.get('count', nB)), hot=1)
            cols = 2 if nB <= 4 else 3; cw = (W - 120) / cols; rows = math.ceil(nB / cols); chh = min(520, (1420 - 450) / rows)
            for k, sh in enumerate(B['shades']):
                if t < tB[k]: continue
                p = ease_back(clamp((t - tB[k]) / 0.3))
                cx = 60 + cw * (k % cols) + cw / 2; cy = 450 + chh * (k // cols) + chh / 2 - 30
                place(im, sh['slug'], cx, cy, fh(sh['slug'], cw - 30, chh - 90) * (1 + 0.02 * (t - tB[k])) * (0.55 + 0.45 * p), a=min(1, p * 1.5))
                text(im, sh['code'], cx, cy + (chh - 90) / 2 + 34, fit(sh['code'], 76, cw - 10, 'sans:Bold'), INK, 'sans:Bold', a=min(1, p * 1.5))
            if rb.get('extra') and t >= tB[-1] + 0.3: sticker(im, rb['extra'], W / 2, 1400, 72, t, tB[-1] + 0.3, OX, rot=-3, s0=1.5)
            footer(im, spec['credit']); return im
        if t < t_pm:                                            # ---- the wide range: A's ladder cascades in
            slam(im, ra['title'], W / 2, 140, fit(ra['title'], 120, 1000), INK, t, t_ra)
            na = sum(1 for x in tA if t >= x)
            board(im, t, 262, na if t >= tA[0] else None, rb.get('count', nB), hot=0)
            cols = 5; cw = (W - 80) / cols; rows = math.ceil(nA / cols); chh = (1440 - 440) / rows
            for k, sh in enumerate(A['shades']):
                if t < tA[k]: continue
                p = ease_back(clamp((t - tA[k]) / 0.25))
                cx = 40 + cw * (k % cols) + cw / 2; cy = 440 + chh * (k // cols) + chh / 2 - 26
                hot = k == na - 1 and t < tA[-1] + 0.3
                place(im, sh['slug'], cx, cy, fh(sh['slug'], cw - 14, chh - 70) * (1.12 if hot else 1.0) * (0.55 + 0.45 * p), a=min(1, p * 1.6), shadow=False)
                text(im, sh['code'], cx, cy + (chh - 70) / 2 + 26, 72 if not hot else 80, OX if hot else INK, 'sans:Bold', a=min(1, p * 1.6))
            if t >= tA[-1] + 0.25: stamp(im, ra.get('stamp', f'{nA} SHADES'), W / 2, 925, 150, t, tA[-1] + 0.25, OX, rot=-5)
            footer(im, spec['credit']); return im
        lt_ = t - t_pm                                          # ---- per ml + the multiple
        text(im, 'PER ML', W / 2, 140, 130, INK, scale=1 + 0.08 * (1 - P(t, t_pm, 0.25)))
        vmax = max(A['v_ml'], B['v_ml'])
        for j, pr in enumerate((A, B)):
            y = 420 + 400 * j
            place(im, pr['hero'], 150, y + 50, fh(pr['hero'], 240, 360) * (1 + 0.03 * lt_), shadow=False)
            t_b = t_pm + 0.1 + 0.15 * j; v = counter(t, t_b, 0.6, 0, pr['v_ml']); bw = 440 * v / vmax
            _bar(im, 290, y - 10, bw, 100, pr['col'])
            if t >= t_b + 0.6:                                 # the price appears only once the bar has settled (no in-between values)
                slam(im, pr['ml_txt'], 290 + 440 * pr['v_ml'] / vmax + 30 + 120, y + 40, 92, pr['col'], t, t_b + 0.6, 'sans:Bold')
            text(im, pr['size_txt'], 290, y + 140, fit(pr['size_txt'], 76, 720, 'sans:Bold'), INK, 'sans:Bold', anchor='l')
        if t < t_mult: text(im, '?', W / 2, 1220, 200, MUTED, a=0.55 + 0.45 * math.sin(t * 8), scale=1 + 0.15 * math.sin(t * 8))
        if t >= t_mult: stamp(im, pm['mult'], W / 2, 1220, 190, t, t_mult, OX, rot=-5)
        if t >= t_mult + 0.4: text(im, pm.get('sub', ''), W / 2, 1420, 72, INK, 'sans:Bold', a=P(t, t_mult + 0.4, 0.25))
        footer(im, spec['credit']); return im
    return f


# ============================================================ layout E, variant E4: price elevator (dark)
CTA_LINES = ('Free per-ml cheat', 'sheet: link in bio')    # directive 2026-12-21 §7 (replaces 'Full cheat sheet: The Weekly Edit (free)')


def cta_line(im, cy, t, t0, dark=True, s=None):
    """Weekly Edit line on save cards (directive 2026-12-14 §7): text only, never over the products.
    One line shrinks to ~50 px and fails the #7 size audit: prefer cta_block()."""
    s = s or ' '.join(CTA_LINES)
    rise(im, s, W / 2, cy, fit(s, 64, 1000, 'sans:Bold'), AMBER if dark else AMBER_D, t, t0, 'sans:Bold')


def cta_block(im, cy, t, t0, dark=True, lines=CTA_LINES, size=92):
    """the save-card CTA on 2 lines at >= 92 px (glyph ~67 px, clears the 64 px audit floor); cy = centre of the block"""
    col = AMBER if dark else AMBER_D
    for i, s in enumerate(lines):
        rise(im, s, W / 2, cy + (i - (len(lines) - 1) / 2) * size * 1.12, max(88, fit(s, size, 1000, 'sans:Bold')), col, t, t0 + 0.08 * i, 'sans:Bold')


def _pill_in(im, s, cx, cy, size, bgc, fg=WHITE, a=1.0):
    w = sans(size, 'Bold').getlength(s) + size
    _pill(im, s, min(max(cx, w / 2 + 30), W - w / 2 - 30), cy, size, bgc, fg, a)


def layout_E4(spec, tl):
    """E4 'price elevator' (tier-list family, dark). Same stated % on several labels, very different prices.
    Cold open: the dearest (A) and the cheapest (B) product cards with both prices and the stake from frame 0;
    punch-in on A at its price, hard cut to B at its name, side by side with a '1%' stamp on each.
    Act 1 (elevator): one rail per product; each card rides up its rail to a height set by its price (the price
    shows only once the card has settled) and gets its label stamp (SAYS 1% teal / NO % amber) on its spoken word.
    Act 2 (turn, #12): A high-left, B low-right, a diagonal, a giant multiple (>= 96 px) + its sub-line.
    Act 3: per-ml columns grown on the spoken per-ml prices (values only once settled).
    End: save card (all cards, per-ml pills, stamps, fact lines, caveat, Weekly Edit line, highlight cycle); the
    last 0.5 s returns to frame 0 so a replay loops.
    spec: stake [l1, l2], prods [{slug, brand, price, p, per, per_txt, says, says_col teal|amber, word, price_word,
    s, stamp_word?}], a, b (indexes), s_turn, s_per, q_s, turn {big, sub, word}, per_title, per_a_word, per_b_word,
    question 'l1|l2', end_title, end_lines [..], caveat [..], cta?, cold_stamp, credit, rail_title"""
    S = tl.s; end = tl.end; PR = spec['prods']; A, B = PR[spec['a']], PR[spec['b']]; n = len(PR)
    t_q = S(spec['q_s']); s_turn, s_per = S(spec['s_turn']), S(spec['s_per']); s_el = min(S(p['s']) for p in PR if p['s'] > 0)
    t_ap = tl.word(A['price_word'], 0.3, 0.8, before=s_el)
    t_bw = max(t_ap + 0.45, S(B['cold_s']) if B.get('cold_s') else tl.word(B['word'], t_ap + 0.2, t_ap + 0.8, before=s_el))
    t_bp = max(t_bw + 0.4, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.6, before=s_el))
    t_st = max(t_bp + 0.45, S(spec['cold_stamp_s']) if spec.get('cold_stamp_s') else tl.word(spec.get('cold_stamp_word', r'^1$|^one|^1%|percent'), t_bp + 0.2, t_bp + 0.7, before=s_el))
    RISE = 0.55
    for p in PR:                                          # when each card starts up its rail + when its stamp lands
        if p['s'] == 0: p['_up'] = s_el - 0.05 + 0.12 * PR.index(p) / n
        else: p['_up'] = max(S(p['s']) + 0.1, tl.word(p['price_word'], S(p['s']) + 0.2, S(p['s']) + 0.6, before=min([S(q['s']) for q in PR if q['s'] > p['s']] + [s_turn])) - 0.25)
        sw = p.get('stamp_word'); nxt = min([S(q['s']) for q in PR if q['s'] > p['s']] + [s_turn])
        p['_stamp'] = max(p['_up'] + RISE + 0.1, tl.word(sw, p['_up'], p['_up'] + RISE + 0.3, before=nxt) if sw and p['s'] > 0 else p['_up'] + RISE + 0.15)
    t_big = max(s_turn + 0.2, tl.word(spec['turn'].get('word', r'^10|^ten|^times'), s_turn + 0.2, s_turn + 0.9, before=s_per) - 0.05)
    t_pa = s_per + 0.1                                   # A's per-ml price opens the sentence
    t_pb = max(t_pa + 0.6, tl.word(spec.get('per_b_word', r'^\$?0?\.?33|^thirty'), t_pa + 0.4, t_pa + 1.0, before=t_q + 0.3))
    loop_t = end - 0.5
    tl.fx(0.0, 'slam', 0.9); tl.fx(t_ap, 'pop', 0.7); tl.fx(t_bw, 'whoosh', 0.7); tl.fx(t_bp, 'slam', 0.8); tl.fx(t_st, 'slam', 0.9)
    for p in PR:
        tl.fx(p['_up'], 'whoosh', 0.5)
        for j in range(4): tl.fx(p['_up'] + RISE * j / 4, 'tick', 0.35)
        tl.fx(p['_stamp'], 'pop', 0.8)
    tl.fx(s_turn - 0.05, 'whoosh'); tl.fx(t_big, 'slam', 1.0); tl.fx(s_per - 0.05, 'whoosh'); tl.fx(t_pa, 'pop', 0.8); tl.fx(t_pb, 'pop', 0.8)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 0.3, 'slam', 0.9); tl.fx(loop_t, 'whoosh', 0.6)
    SC = {'teal': TEAL, 'amber': AMBER_D}

    def stake(im, t, big=True):
        text(im, spec['stake'][0], W / 2, 125, fit(spec['stake'][0], 150, 1000), WHITE)
        text(im, spec['stake'][1], W / 2, 250, fit(spec['stake'][1], 96, 1000, 'sans:Bold'), AMBER, 'sans:Bold')

    def cold(im, t, shot=None):
        t_mid = (t_ap + t_bw) / 2
        shot = shot or (1 if t < t_ap - 0.05 else 2 if t < t_mid else 5 if t < t_bw else 3 if t < t_st else 4)
        if shot != 5: stake(im, t)
        if shot == 1:                                   # frame 0: A tall left, B right, brand + big price under each
            z = 1 + 0.04 * t
            place(im, A['slug'], 290, 715, fh(A['slug'], 480, 790) * z, rot=-2)
            place(im, B['slug'], 790, 730, fh(B['slug'], 480, 760) * z, rot=2)
            for k, pr in enumerate((A, B)):
                cx = 290 + 500 * k
                text(im, pr['brand'], cx, 1160, fit(pr['brand'], 84, 450, 'sans:Bold'), WHITE, 'sans:Bold')
                text(im, pr['price'], cx, 1270, 120, OX if k == 0 else TEAL)
            if spec.get('cold_extra'):
                text(im, spec['cold_extra'], W / 2, 1400, fit(spec['cold_extra'], 72, 1020, 'sans:Bold'), AMBER, 'sans:Bold')
        elif shot == 2:                                 # punch-in on A as its price is spoken
            lt_ = t - t_ap
            place(im, A['slug'], W / 2, 860, fh(A['slug'], 640, 1000) * (1.0 + 0.08 * lt_), rot=-1)
            sticker(im, f"{A['price']} · {A['size'].upper()}", W / 2, 1400, 110, t, t_ap - 0.3, OX, rot=-4)
        elif shot == 5:                                 # label close-up of A: its own '1%' line
            lt_ = t - t_mid; cz = spec.get('close', [0.5, 0.36])
            hh = fh(A['slug'], 2600, 3300) * (1.0 + 0.05 * lt_); ww = hh * pack(A['slug']).width / pack(A['slug']).height
            place(im, A['slug'], W / 2 + (0.5 - cz[0]) * ww, 860 + (0.5 - cz[1]) * hh, hh, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 330), fill=INK + (235,)); ImageDraw.Draw(im).rectangle((0, H - 160, W, H), fill=INK + (235,)); stake(im, t)
            stamp(im, spec.get('close_stamp', 'ON THE TUBE: 1%'), W / 2, 1400, 90, t, t_mid, OX, rot=-4)
        elif shot == 3:                                 # hard cut: B alone, big
            lt_ = t - t_bw
            place(im, B['slug'], W / 2, 860, fh(B['slug'], 640, 1000) * (1.03 + 0.06 * lt_), rot=1)
            if t >= t_bp: sticker(im, f"{B['brand']} {B['price']} · {B['size']}", W / 2, 1420, 88, t, t_bp, TEAL, rot=4)
            else: text(im, B['brand'], W / 2, 1420, fit(B['brand'], 110, 1000), WHITE)
        else:                                           # side by side, a stamp on each
            lt_ = t - t_st
            for k, pr in enumerate((A, B)):
                cx = 285 + 510 * k
                place(im, pr['slug'], cx, 820, fh(pr['slug'], 420, 760) * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
                stamp(im, spec.get('cold_stamp', 'SAYS 1%'), cx, 1300, 84, t, t_st + 0.12 * k, TEAL, rot=(-5 if k == 0 else 5))
                text(im, pr['price'], cx, 1430, 84, OX if k == 0 else TEAL, 'sans:Bold', a=P(t, t_st, 0.2))

    X0, XS, FLOOR, TOP_Y = 150, (W - 300) / (n - 1) if n > 1 else 0, 1300, 640
    pmax = max(p['p'] for p in PR)
    def col_x(k): return X0 + XS * k
    def fl_y(p): return FLOOR - (FLOOR - TOP_Y) * p['p'] / pmax

    def act_elev(im, t):
        ttl = spec.get('rail_title', 'SAME 30 ML · PRICE')
        text(im, ttl, W / 2, 110, fit(ttl, 84, 1000, 'sans:Bold'), WHITE, 'sans:Bold')
        d = ImageDraw.Draw(im)
        cur = max([p for p in PR if t >= p['_up']] or [None], key=lambda p: p['_up'] if p else 0)
        ent = max([p for p in PR if p['s'] > 0 and t >= S(p['s'])] or [None], key=lambda p: p['s'] if p else 0)
        if ent is None:
            sub = spec.get('rail_sub', 'HEIGHT = PRICE'); text(im, sub, W / 2, 205, fit(sub, 64, 1000, 'sans:Bold'), (170, 170, 162), 'sans:Bold')
        else:
            sub = f"{ent['brand']} · {ent['price']}"
            slam(im, sub, W / 2, 210, fit(sub, 84, 1000, 'sans:Bold'), SC.get(ent.get('says_col', 'teal'), TEAL), t, S(ent['s']), 'sans:Bold')
        for k, p in enumerate(PR):
            x = col_x(k); d.line([(x, 300), (x, FLOOR + 40)], fill=(80, 80, 76, 255), width=4)
        for k, p in enumerate(PR):
            x = col_x(k); g = ease(clamp((t - p['_up']) / RISE)) if t >= p['_up'] else 0
            if t < p['_up'] and p['s'] > 0:                # waiting at the floor until its price is spoken
                h = fh(p['slug'], 200, 260); place(im, p['slug'], x, FLOOR + 60 - h / 2, h, a=0.55, shadow=False); continue
            yf = FLOOR + 60 - (FLOOR + 60 - fl_y(p)) * g
            col = SC.get(p.get('says_col', 'teal'), TEAL)
            d.line([(x - 110, yf), (x + 110, yf)], fill=col + (255,), width=8)
            hot = p is cur and t < p['_stamp'] + 0.8
            h = fh(p['slug'], 236, 330) * (1.08 if hot else 1.0)
            place(im, p['slug'], x, yf - h / 2 - 8, h, shadow=hot)
            if g >= 1: text(im, p['price'], x, yf + 52, fit(p['price'], 72, 240, 'sans:Bold'), WHITE, 'sans:Bold', scale=1 + 0.15 * (1 - P(t, p['_up'] + RISE, 0.25)))
            if t >= p['_stamp']:
                pp = P(t, p['_stamp'], 0.25)
                _pill(im, p['says'], x, yf - h - 12, 76 if pp >= 1 else int(76 * (1.3 - 0.3 * pp)), col, a=min(1, pp * 2))

    def act_turn(im, t):
        lt_ = t - s_turn; t_ml = tl.word(spec['turn'].get('ml_word', r'^30|^thirty'), s_turn, s_turn + 0.4, before=t_big)
        place(im, A['slug'], 260, 600, fh(A['slug'], 400, 640) * (1 + 0.04 * lt_), rot=-3)
        place(im, B['slug'], 800, 1130, fh(B['slug'], 360, 480) * (1 + 0.04 * lt_), rot=3)
        _pill_in(im, A['price'], 260, 975, 84, OX, a=P(t, s_turn, 0.2))
        _pill_in(im, B['price'], 560, 1180, 84, TEAL, a=P(t, s_turn + 0.1, 0.2))
        stamp(im, '1% · 30 ML', 300, 420, 64, t, t_ml, TEAL, rot=-6); stamp(im, '1% · 30 ML', 820, 925, 64, t, t_ml + 0.15, TEAL, rot=5)
        kk = spec['turn'].get('kicker', 'SAME 1% · SAME 30 ML')
        slam(im, kk, W / 2, 130, fit(kk, 84, 1000, 'sans:Bold'), WHITE, t, s_turn, 'sans:Bold')
        slam(im, spec['turn']['big'], 760, 560, 300, AMBER, t, t_big)
        if t >= t_big + 0.25: rise(im, spec['turn']['sub'], 760, 740, fit(spec['turn']['sub'], 110, 560, 'sans:Bold'), WHITE, t, t_big + 0.25, 'sans:Bold')

    def act_per(im, t):
        ttl = spec.get('per_title', 'PER ML'); text(im, ttl, W / 2, 130, 130, WHITE)
        mx = max(p['per'] for p in PR); d = ImageDraw.Draw(im); base = 1150
        order = sorted(range(n), key=lambda k: -PR[k]['per'])
        for j, k in enumerate(order):
            p = PR[k]; x = col_x(j); tt = t_pa if k == spec['a'] else t_pb if k == spec['b'] else (t_pa + t_pb) / 2
            g = ease(clamp((t - (tt - 0.3)) / 0.5)) if t >= s_per + 0.05 else 0
            hb = max(16, 700 * p['per'] / mx * g); col = SC.get(p.get('says_col', 'teal'), TEAL) if k not in (spec['a'],) else OX
            d.rounded_rectangle((x - 80, base - hb, x + 80, base), radius=22, fill=col + (255,))
            if g >= 1: text(im, p['per_txt'], x, base - hb - 60, fit(p['per_txt'], 72, 240, 'sans:Bold'), WHITE, 'sans:Bold', scale=1 + 0.15 * (1 - P(t, tt + 0.2, 0.25)))
            h = fh(p['slug'], 220, 280); place(im, p['slug'], x, base + 30 + h / 2, h, shadow=False)
        if t >= t_pb + 0.45: stamp(im, spec['ratio'], 700, 330, 84, t, t_pb + 0.45, OX, rot=-3)

    def endcard(im, t):
        t0 = t_q; y = 120
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 110, 1000), WHITE, t, t0 + 0.05 * k); y += 120
        hot = int(max(0, t - t0 - 0.5) / 0.5) % n if t >= t0 + 0.5 else -1
        order = sorted(range(n), key=lambda k: -PR[k]['per'])
        for j, k in enumerate(order):                     # the whole card is built within 0.3 s, then held
            p = PR[k]; x = col_x(j); col = SC.get(p.get('says_col', 'teal'), TEAL)
            h = fh(p['slug'], 210, 260) * (1 + 0.08 * (1 - P(t, t0, 0.2))) * (1.08 if hot == j else 1.0)
            place(im, p['slug'], x, 505, h, rot=0)
            text(im, p['per_txt'], x, 712, 76, OX if hot == j else WHITE, 'sans:Bold', a=P(t, t0 + 0.05 + 0.03 * j, 0.15), scale=1.1 if hot == j else 1.0)
            _pill(im, p.get('says_short', p['says']), x, 820, 72, col, a=P(t, t0 + 0.08 + 0.03 * j, 0.15))
        d = ImageDraw.Draw(im); top = 900
        d.rounded_rectangle((30, top, W - 30, top + 580), radius=26, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        et = spec.get('end_title', 'PER ML · SAME 30 ML')
        text(im, et, W / 2, top + 75, fit(et, 104, 960), AMBER, a=P(t, t0 + 0.1, 0.15))
        hl = int(max(0, t - t0 - 0.5) / 0.5) % 2 if t >= t0 + 0.5 else -1
        for k, ln in enumerate(spec.get('end_lines', [])):
            text(im, ln, W / 2, top + 185 + 84 * k, fit(ln, 72, 960, 'sans:Bold'), (AMBER if hl == k else WHITE), 'sans:Bold', a=P(t, t0 + 0.15, 0.15))
        yc = top + 185 + 84 * len(spec.get('end_lines', []))
        for k, ln in enumerate(spec.get('caveat', [])):
            text(im, ln, W / 2, yc + 80 * k, fit(ln, 72, 960, 'sans:Bold'), (200, 200, 192), 'sans:Bold', a=P(t, t0 + 0.2, 0.15))
        yl = yc + 80 * len(spec.get('caveat', [])) + 10
        for k, ln in enumerate(spec.get('cta_lines', ['Full cheat sheet:', 'The Weekly Edit (free)'])):
            text(im, ln, W / 2, yl + 76 * k, fit(ln, 72, 960, 'sans:Bold'), AMBER, 'sans:Bold', a=P(t, t0 + 0.25, 0.15))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_q: endcard(im, t)
        elif t >= s_per: act_per(im, t)
        elif t >= s_turn: act_turn(im, t)
        elif t >= s_el: act_elev(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout G: 'Front vs Back' (directive 2026-12-14 §4)
def _barcode(im, x0, y0, w, h, n, t, t0, t1, lit=None, dim_upto=0, a=1.0):
    """one column per label line, filling left to right between t0 and t1; lit {line: (color, grow 0..1)}"""
    lit = lit or {}; d = ImageDraw.Draw(im); cw = w / n; k = int(n * ease(clamp((t - t0) / max(0.01, t1 - t0)))) if t >= t0 else 0
    for i in range(k):
        ln = i + 1; col, g = lit.get(ln, (None, 0))
        if col is None: col = (96, 96, 92) if ln > dim_upto else (150, 150, 142)
        hh = h * (1 + 0.8 * g); x = x0 + i * cw
        d.rectangle((x + 1, y0 + h - hh, x + cw - 2, y0 + h), fill=col + (int(255 * a),))


def layout_G(spec, tl):
    """G 'Front vs Back' (dark). One luxury jar: what its front + brand page say, then a hard flip to its own back label.
    Cold open: the jar huge + price + stake ("WHERE'S THE X?") from frame 0; cut to the jar's name ringed on the
    spoken name word; price sticker on the spoken price. Act 1 (FRONT, red X): the jar left, the name word stamped,
    the brand's verbatim claim on a quote card, a red X + 'a label can't show this' on the claim word. Act 2 (BACK,
    green check): the jar squash-flips; the whole label as a barcode (one column per line), count shown once filled;
    the named ingredient's column lights + grows, 'No. n OF N'. Turn (#12): giant 'n-1 COME FIRST' + the spoken
    lines as pills over their columns. Act 3: per-ml columns for every size (values only once settled), the posted
    size highlighted. End: save card (jar, front quote vs back line, per ml, caveat, Weekly Edit line, highlight
    cycle); the last 0.5 s returns to frame 0 so a replay loops.
    spec: slug, brand, product, price, size_ml, stake [l1, l2], name_word, price_word, front {s, tag, word, claim,
    claim_word, x_line, src}, back {s, total, total_word, hit, hit_name, hit_word, tag}, turn {s, big, sub, rows [{line,
    name, word}]}, per {s, title, sizes [{size, price, per, per_txt, word?}], hot}, q_s, question 'l1|l2', end_lines,
    caveat, credit"""
    S = tl.s; end = tl.end; slug = spec['slug']; F, B, T, PE = spec['front'], spec['back'], spec['turn'], spec['per']
    s_f, s_b, s_t, s_p, t_q = S(F['s']), S(B['s']), S(T['s']), S(PE['s']), S(spec['q_s'])
    s_hit = S(B.get('hit_s', B['s'] + 1))
    t_name = tl.word(spec.get('name_word', r'^caviar'), 0.25, 0.7, before=s_f)
    t_price = max(t_name + 0.45, tl.word(spec.get('price_word', r'610|^six'), t_name + 0.1, t_name + 0.7, before=s_f))
    t_fw = max(s_f + 0.05, tl.word(F.get('word', r'^caviar'), s_f, s_f + 0.4, before=s_b))
    t_claim = max(t_fw + 0.5, tl.word(F.get('page_word', r'^page|^promis'), t_fw + 0.2, t_fw + 0.8, before=s_b))
    t_x = max(t_claim + 0.5, tl.word(F.get('claim_word', r'^lift'), t_claim + 0.2, t_claim + 0.9, before=s_b) + 0.1)
    t_flip = s_b; t_fill0 = s_b + 0.55
    t_fill1 = max(t_fill0 + 0.7, tl.word(B.get('total_word', r'84|^eighty'), s_b + 0.3, s_b + 1.4, before=s_hit) + 0.05)
    t_hit = max(s_hit + 0.1, tl.word(B.get('hit_word', r'19|^nineteen'), s_hit + 0.2, s_hit + 0.9, before=s_t) - 0.05)
    t_big = s_t + 0.1; rows = T['rows']; rt = []; last = t_big + 0.2
    for r in rows:
        x = tl.word(r['word'], last + 0.05, -1.0, before=s_p); x = x if x > 0 else last + 0.45; rt.append(max(x, last + 0.3)); last = rt[-1]
    sizes = PE['sizes']; t_pw = [max(s_p + 0.3 + 0.35 * k, tl.word(z['word'], s_p, s_p + 0.3 + 0.35 * k, before=t_q) if z.get('word') else s_p + 0.3 + 0.35 * k) for k, z in enumerate(sizes)]
    loop_t = end - 0.5; N = B['total']; HIT = B['hit']
    tl.fx(0.0, 'slam', 0.9); tl.fx(t_name, 'pop', 0.8); tl.fx(t_price, 'slam', 0.9); tl.fx(s_f - 0.05, 'whoosh'); tl.fx(t_fw, 'pop', 0.7)
    tl.fx(t_claim, 'slam', 0.8); tl.fx(t_x, 'slam', 1.0); tl.fx(t_flip - 0.05, 'whoosh', 1.0)
    for j in range(10): tl.fx(t_fill0 + (t_fill1 - t_fill0) * j / 10, 'tick', 0.45)
    tl.fx(t_fill1, 'pop', 0.8); tl.fx(t_hit, 'slam', 1.0); tl.fx(s_t - 0.05, 'whoosh'); tl.fx(t_big, 'slam', 1.0)
    for x in rt: tl.fx(x, 'pop', 0.8)
    tl.fx(s_p - 0.05, 'whoosh')
    for x in t_pw: tl.fx(x, 'pop', 0.7)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 0.3, 'slam', 0.9); tl.fx(loop_t, 'whoosh', 0.6)
    RED, GREEN = OX, (46, 158, 98)

    def stake(im, t, y0=130):
        text(im, spec['stake'][0], W / 2, y0, fit(spec['stake'][0], 140, 1000), WHITE)
        text(im, spec['stake'][1], W / 2, y0 + 120, fit(spec['stake'][1], 100, 1000, 'sans:Bold'), AMBER, 'sans:Bold')

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_name - 0.03 else 2)
        if shot == 1:                                     # frame 0: the jar huge, name + price + stake
            z = 1 + 0.05 * t; place(im, slug, W / 2, 850, fh(slug, 900, 860) * z)
            text(im, spec['brand'], W / 2, 1330, fit(spec['brand'], 96, 1000, 'sans:Bold'), WHITE, 'sans:Bold')
            text(im, f"{spec['price']} · {spec['size_ml']} ML", W / 2, 1440, 96, AMBER)
        else:                                             # close-up on the jar's name, ringed; price sticker on the word
            lt_ = t - t_name; cz = spec.get('close', [0.5, 0.58]); hh = fh(slug, 1900, 2300) * (1 + 0.04 * lt_)
            ww = hh * pack(slug).width / pack(slug).height
            place(im, slug, W / 2 + (0.5 - cz[0]) * ww, 900 + (0.5 - cz[1]) * hh, hh, shadow=False)
            rb = spec.get('ring_box', [190, 815, 890, 915]); ring(im, rb, t, t_name + 0.05, AMBER, 12)
            if t >= t_price: sticker(im, f"{spec['price']} · {spec['size_ml']} ML", W / 2, 540, 110, t, t_price, OX, rot=-4)
            ImageDraw.Draw(im).rectangle((0, 0, W, 330), fill=INK + (225,))
        stake(im, t)

    def tag(im, s, ok, cx, cy, t, t0):
        if t < t0: return
        p = P(t, t0, 0.25); col = GREEN if ok else RED
        w = int(sans(72, 'Bold').getlength(s)) + 190; x0 = cx - w / 2
        d = ImageDraw.Draw(im); d.rounded_rectangle((x0, cy - 60, x0 + w, cy + 60), radius=60, fill=col + (int(255 * min(1, p * 2)),))
        (_check if ok else _cross)(im, x0 + 75, cy, 26, WHITE, p, 11)
        text(im, s, x0 + 130, cy, 72, WHITE, 'sans:Bold', anchor='l', a=min(1, p * 2))

    def act_front(im, t):
        lt_ = t - s_f
        tag(im, F.get('tag', 'THE FRONT SAYS'), False, W / 2, 120, t, s_f)
        place(im, slug, 250, 560, fh(slug, 400, 380) * (1 + 0.03 * lt_), rot=-3)
        stamp(im, F.get('name_stamp', '"CAVIAR"'), 770, 470, 104, t, t_fw, RED, rot=-6)
        if t >= t_fw + 0.25: rise(im, F.get('name_sub', 'ON THE JAR'), 770, 640, 88, WHITE, t, t_fw + 0.25, 'sans:Bold')
        t_card = s_f + 0.4
        if t >= t_card:                                   # the brand's verbatim claim on a paper quote card
            p = P(t, t_card, 0.3); y = 1080 + 60 * (1 - p); d = ImageDraw.Draw(im)
            d.rounded_rectangle((50, y - 250, W - 50, y + 250), radius=28, fill=PAPERW + (int(255 * p),))
            text(im, F.get('src', "LA PRAIRIE'S PAGE:"), 90, y - 175, 76, MUTED, 'sans:Bold', a=p, anchor='l')
            if t >= t_claim: marker(im, (90, y - 120, W - 90, y + 120), t, t_claim, AMBER, 0.45, 90)
            for k, ln in enumerate(F['claim']):
                text(im, ln, W / 2, y - 55 + 128 * k, fit(ln, 104, 920), INK, a=p)
            if t >= t_x:                                  # red X on the claim: a label can't show it
                q = P(t, t_x, 0.3); _cross(im, W - 130, y - 175, 48, RED, q, 16)
                d.rectangle((90, y + 150, W - 90, y + 160), fill=RED + (int(255 * q),))
                slam(im, F.get('x_line', "A LABEL CAN'T SHOW A LIFT"), W / 2, y + 330, fit(F.get('x_line', "A LABEL CAN'T SHOW A LIFT"), 80, 1000, 'sans:Bold'), RED if False else (255, 120, 108), t, t_x + 0.1, 'sans:Bold')

    BX, BW_, BY, BH = 50, W - 100, 760, 330
    def act_back(im, t):
        if t < t_flip + 0.5:                              # squash-turn: the jar spins to its back
            p = clamp((t - t_flip) / 0.5); sq = abs(math.cos(p * math.pi)); h = int(fh(slug, 700, 700)) // 4 * 4
            s_ = _scaled(slug, h); s_ = s_.resize((max(1, int(s_.width * max(0.06, sq))), s_.height), Image.BILINEAR)
            if p > 0.5: s_ = s_.point(lambda v: v * 0.55)
            _paste(im, s_, int(W / 2 - s_.width / 2), int(860 - s_.height / 2))
            tag(im, B.get('tag', 'THE BACK LISTS'), True, W / 2, 120, t, t_flip + 0.25); return
        tag(im, B.get('tag', 'THE BACK LISTS'), True, W / 2, 120, t, t_flip + 0.25)
        place(im, slug, 170, 400, fh(slug, 250, 230), rot=-4, a=0.95)
        hot = t >= t_hit
        lit = {HIT: (AMBER, P(t, t_hit, 0.3))} if hot else {}
        _barcode(im, BX, BY, BW_, BH, N, t, t_fill0, t_fill1, lit, dim_upto=0)
        sc = 1 + 0.15 * (1 - P(t, t_fill1, 0.25)) if t >= t_fill1 else 1.0
        text(im, f"{N}", 640, 390, 210, WHITE, scale=sc); text(im, B.get('total_sub', 'INGREDIENTS'), 640, 545, 80, WHITE, 'sans:Bold')
        text(im, 'No. 1', BX, BY + BH + 60, 88, (190, 190, 182), 'sans:Bold', anchor='l')
        text(im, f'No. {N}', BX + BW_, BY + BH + 60, 88, (190, 190, 182), 'sans:Bold', anchor='r')
        if s_hit <= t < t_hit:                            # scanner sweeps from No. 1 looking for the named ingredient
            cw = BW_ / N; q = ease(clamp((t - s_hit - 0.1) / max(0.3, t_hit - s_hit - 0.2))); xs = BX + (HIT - 0.5) * cw * q + 0.5 * cw * (1 - q)
            ImageDraw.Draw(im).rectangle((xs - 3 * cw, BY - 40, xs + 3 * cw, BY + BH + 10), outline=WHITE + (255,), width=6)
            slam(im, B.get('scan_line', 'LOOKING FOR CAVIAR...'), W / 2, 1290, fit(B.get('scan_line', 'LOOKING FOR CAVIAR...'), 96, 1000, 'sans:Bold'), WHITE, t, s_hit, 'sans:Bold')
        if hot:
            cw = BW_ / N; x = BX + (HIT - 0.5) * cw; d = ImageDraw.Draw(im)
            d.rectangle((x - 1.5 * cw, BY - 0.8 * BH * P(t, t_hit, 0.3), x + 1.5 * cw, BY + BH), fill=AMBER + (255,))
            d.line([(x, BY - 0.45 * BH * P(t, t_hit, 0.3)), (x, 1240)], fill=AMBER + (255,), width=4)
            slam(im, B['hit_name'], W / 2, 1290, fit(B['hit_name'], 130, 1040), AMBER, t, t_hit)
            stamp(im, f"No. {HIT} OF {N}", W / 2, 1425, 116, t, t_hit + 0.3, AMBER_D, rot=-3)

    def act_turn(im, t):
        lt_ = t - s_t
        lit = {HIT: (AMBER, 1.0)}
        for k, r in enumerate(rows):
            if t >= rt[k]: lit[r['line']] = (TEAL, P(t, rt[k], 0.25) * 0.6)
        _barcode(im, BX, 1100, BW_, 220, N, t, -1, -0.5, lit, dim_upto=HIT - 1)
        cw = BW_ / N; d = ImageDraw.Draw(im)
        d.rectangle((BX, 1335, BX + (HIT - 1) * cw, 1345), fill=TEAL + (255,))
        text(im, f'No. {HIT}', BX + (HIT - 0.5) * cw + 40, 1405, 84, AMBER, 'sans:Bold')
        slam(im, T['big'], W / 2, 250, 260, AMBER, t, t_big)
        slam(im, T['sub'], W / 2, 430, fit(T['sub'], 104, 1000, 'sans:Bold'), WHITE, t, t_big + 0.2, 'sans:Bold')
        for k, r in enumerate(rows):                      # each spoken line as a pill, stacked, linked to its column
            if t < rt[k]: continue
            y = 580 + 112 * k; s = f"No. {r['line']} · {r['name']}"
            _pill(im, s, 460, y, 76 if P(t, rt[k], 0.2) >= 1 else int(76 * (1.3 - 0.3 * P(t, rt[k], 0.2))), TEAL)
        place(im, slug, 970, 980, fh(slug, 180, 150) * (1 + 0.04 * lt_), rot=4, shadow=False)

    def act_per(im, t):
        ttl = PE.get('title', 'PER ML'); text(im, ttl, W / 2, 120, 130, WHITE)
        sub = PE.get('sub', 'EVERY SIZE, LA PRAIRIE.COM'); text(im, sub, W / 2, 245, fit(sub, 88, 1000, 'sans:Bold'), (200, 200, 192), 'sans:Bold')
        mx = max(z['per'] for z in sizes); base = 1150; d = ImageDraw.Draw(im); n = len(sizes)
        for k, z in enumerate(sizes):
            x = 200 + (W - 400) * k / max(1, n - 1); g = ease(clamp((t - t_pw[k] + 0.3) / 0.5)) if t >= t_pw[k] - 0.3 else 0
            hb = max(16, 560 * z['per'] / mx * g); hot = k == PE.get('hot', 1)
            d.rounded_rectangle((x - 105, base - hb, x + 105, base), radius=22, fill=(OX if hot else (88, 88, 84)) + (255,))
            if g >= 1: text(im, z['per_txt'], x, base - hb - (78 if hot else 64), fit(z['per_txt'], 110 if hot else 84, 340, 'sans:Bold'), AMBER if hot else WHITE, 'sans:Bold', scale=1 + 0.15 * (1 - P(t, t_pw[k] + 0.2, 0.25)))
            text(im, z['size'], x, base + 65, 84, WHITE if hot else (200, 200, 192), 'sans:Bold')
            text(im, z['price'], x, base + 160, 84, AMBER if hot else (200, 200, 192), 'sans:Bold')
        if t >= t_pw[min(PE.get('hot', 1), n - 1)] + 0.4:
            stamp(im, PE.get('stamp', 'THE ONE WE PRICED'), 540, 365, 80, t, t_pw[min(PE.get('hot', 1), n - 1)] + 0.4, OX, rot=-3)

    def endcard(im, t):
        t0 = t_q; y = 100
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 110, 1000), WHITE, t, t0 + 0.05 * k); y += 112
        hl = int(max(0, t - t0 - 0.5) / 0.7) % 3 if t >= t0 + 0.5 else -1
        place(im, slug, 200, 420, fh(slug, 280, 240) * (1 + 0.08 * (1 - P(t, t0, 0.2))) * (1.06 if hl == 0 else 1.0), rot=-3)
        pm = f"{PE['sizes'][PE.get('hot', 1)]['per_txt']}/ML"; pl = f"{spec['price']} · {spec['size_ml']} ML"
        text(im, pm, 690, 370, fit(pm, 130, 540), AMBER if hl == 2 else (232, 96, 84), a=P(t, t0, 0.15), scale=1.06 if hl == 2 else 1.0)
        text(im, pl, 690, 490, fit(pl, 84, 540, 'sans:Bold'), WHITE, 'sans:Bold', a=P(t, t0 + 0.05, 0.15))
        d = ImageDraw.Draw(im); top = 600
        d.rounded_rectangle((30, top, W - 30, top + 840), radius=26, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        tag(im, 'FRONT', False, 270, top + 80, t, t0 + 0.08)
        text(im, spec['end_front'], W / 2, top + 190, fit(spec['end_front'], 92, 960), (255, 140, 128) if hl == 0 else WHITE, a=P(t, t0 + 0.1, 0.15))
        tag(im, 'BACK', True, 270, top + 310, t, t0 + 0.12)
        eb = spec['end_back'] if isinstance(spec['end_back'], list) else [spec['end_back']]
        for k, ln in enumerate(eb): text(im, ln, W / 2, top + 420 + 100 * k, fit(ln, 92, 960), AMBER if hl == 1 else WHITE, a=P(t, t0 + 0.14, 0.15))
        yc = top + 420 + 100 * len(eb) + 5
        for k, ln in enumerate(spec.get('caveat', [])):
            text(im, ln, W / 2, yc + 84 * k, fit(ln, 80, 960, 'sans:Bold'), (205, 205, 197), 'sans:Bold', a=P(t, t0 + 0.2, 0.15))
        yl = yc + 84 * len(spec.get('caveat', [])) + 10
        for k, ln in enumerate(spec.get('cta_lines', ['Full cheat sheet: The Weekly Edit (free)'])):
            text(im, ln, W / 2, yl + 82 * k, fit(ln, 76, 960, 'sans:Bold'), AMBER, 'sans:Bold', a=P(t, t0 + 0.25, 0.15))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_q: endcard(im, t)
        elif t >= s_p: act_per(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_b: act_back(im, t)
        elif t >= s_f: act_front(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout A, variant A4: 'peptide count' (dark duel, Dec 17)
def layout_A4(spec, tl):
    """A4 'peptide count' (VS-duel family, dark; the La Mer winner grammar). Luxury A vs budget B in the same size.
    Cold open: both packs big with brand + price from frame 0 and the stake; punch-in on A's label on its name, A's
    price sticker on the spoken price; hard cut to B on its name, B's price; side by side with '? PEPTIDES' stamps.
    Act 1 (shared): the one ingredient both labels list, slammed between the two packs with connectors + each
    label's line. Act 2 (count): both whole labels as barcodes (one column per line); each label's peptide lines light
    on its spoken count, giant counters. Turn (#12): giant 'B vs A' count + sub-line, B big, A small. Act 3 (fairness):
    what A adds that B's list doesn't have. Act 4: per-ml columns on the spoken per-ml prices (values once settled).
    End: save card (both packs, counts, per ml, shared line, caveat, Weekly Edit line, highlight cycle); last 0.5 s
    returns to frame 0 so a replay loops.
    spec: a/b {slug, brand, price, size, per, per_txt, total, peps [lines], shared (line), word, price_word, count_word},
    stake [l1, l2], s_q, s_shared, s_count, s_ca, s_cb, s_turn, s_extra, s_per, q_s, shared {name [l1, l2], word, title,
    stamp}, count_title, turn {big, sub [..], kicker}, extra {title, rows [{name, line, word}], sub, note}, per {title,
    sub, a_word, b_word, ratio}, question 'l1|l2', end_shared, caveat, cta_lines, credit"""
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; SH, TU, EX, PE = spec['shared'], spec['turn'], spec['extra'], spec['per']
    s_q, s_sh, s_c, s_ca, s_cb, s_t, s_x, s_p, t_q = (S(spec[k]) for k in ('s_q', 's_shared', 's_count', 's_ca', 's_cb', 's_turn', 's_extra', 's_per', 'q_s'))
    t_eye = tl.word(spec.get('a_name_word', r'^eye'), 0.25, 0.6, before=S(1))
    t_ap = max(t_eye + 0.4, tl.word(A['price_word'], t_eye, t_eye + 0.6, before=S(1)))
    t_bw = S(1); t_bp = max(t_bw + 0.35, tl.word(B['price_word'], t_bw + 0.1, t_bw + 0.5, before=s_q))
    t_pep = max(s_q + 0.2, tl.word(r'^peptide', s_q + 0.1, s_q + 0.6, before=s_sh))
    t_ac = max(s_sh + 0.15, tl.word(SH.get('word', r'^acetyl'), s_sh + 0.1, s_sh + 0.5, before=s_c))
    t_fill0, t_fill1 = s_c + 0.15, s_c + 0.95
    t_ca = max(s_ca + 0.1, tl.word(A['count_word'], s_ca + 0.2, s_ca + 0.6, before=s_cb))
    t_cb = max(s_cb + 0.1, tl.word(B['count_word'], s_cb + 0.2, s_cb + 0.6, before=s_t))
    t_big = s_t + 0.1
    t_more = max(t_big + 0.7, tl.word(TU.get('more_word', r'^more'), s_t + 0.5, s_t + 1.2, before=s_x))
    xr = EX['rows']; t_xr = []; last = s_x + 0.2
    for r in xr:
        x = tl.word(r['word'], last, -1.0, before=s_p); x = x if x > 0 else last + 0.6; t_xr.append(max(x, last)); last = t_xr[-1] + 0.3
    t_note = max(t_xr[-1] + 0.6, s_p - 0.55)
    t_pa = max(s_p + 0.3, tl.word(PE.get('a_word', r'^five|587'), s_p + 0.3, s_p + 0.9, before=t_q))
    t_pb = max(t_pa + 0.5, tl.word(PE.get('b_word', r'^dollar|1\.07'), t_pa + 0.3, t_pa + 1.0, before=t_q + 0.3))
    loop_t = end - 0.5
    tl.fx(0.0, 'slam', 0.9); tl.fx(t_eye, 'whoosh', 0.6); tl.fx(t_ap, 'slam', 0.8); tl.fx(t_bw, 'whoosh', 0.8); tl.fx(t_bp, 'slam', 0.8)
    tl.fx(s_q, 'pop', 0.7); tl.fx(t_pep, 'slam', 0.8); tl.fx(s_sh - 0.05, 'whoosh'); tl.fx(t_ac, 'slam', 1.0); tl.fx(t_ac + 0.45, 'pop', 0.7)
    tl.fx(s_c - 0.05, 'whoosh')
    for j in range(8): tl.fx(t_fill0 + (t_fill1 - t_fill0) * j / 8, 'tick', 0.4)
    tl.fx(t_ca, 'slam', 0.9); tl.fx(t_cb, 'slam', 0.9); tl.fx(s_t - 0.05, 'whoosh'); tl.fx(t_big, 'slam', 1.0); tl.fx(t_more, 'pop', 0.9)
    tl.fx(s_x - 0.05, 'whoosh')
    for x in t_xr: tl.fx(x, 'pop', 0.8)
    tl.fx(t_note, 'slam', 0.7); tl.fx(s_p - 0.05, 'whoosh'); tl.fx(t_pa, 'pop', 0.8); tl.fx(t_pb, 'pop', 0.8); tl.fx(t_pb + 0.45, 'slam', 0.8)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(t_q + 0.3, 'slam', 0.9); tl.fx(loop_t, 'whoosh', 0.6)
    CA, CB, DIM = OX, TEAL, (200, 200, 192)

    def stake(im, t, two=True):
        text(im, spec['stake'][0], W / 2, 120, fit(spec['stake'][0], 150, 1000), WHITE)
        if two: text(im, spec['stake'][1], W / 2, 245, fit(spec['stake'][1], 92, 1000, 'sans:Bold'), AMBER, 'sans:Bold')

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_eye else 2 if t < t_bw else 3 if t < s_q else 4)
        if shot == 1:                                   # frame 0: both packs big, brand + price under each, the stake
            stake(im, t); z = 1 + 0.04 * t
            place(im, A['slug'], 285, 740, fh(A['slug'], 470, 780) * z, rot=-2)
            place(im, B['slug'], 795, 740, fh(B['slug'], 470, 780) * z, rot=2)
            for k, pr in enumerate((A, B)):
                cx = 285 + 510 * k; bx = 290 if k == 0 else 810
                text(im, pr['brand'], bx, 1200, fit(pr['brand'], 84, 560 if k == 0 else 440, 'sans:Bold'), WHITE, 'sans:Bold')
                text(im, pr['price'], cx, 1330, 140, CA if k == 0 else CB)
            ImageDraw.Draw(im).ellipse((W / 2 - 70, 670, W / 2 + 70, 810), fill=INK + (255,), outline=AMBER + (255,), width=5)
            text(im, 'vs', W / 2, 735, 110, AMBER, 'bod:600-italic')
        elif shot == 2:                                 # punch-in on A's label as its name is spoken; price sticker on the price
            lt_ = t - t_eye; cz = spec.get('a_close', [0.5, 0.62])
            hh = fh(A['slug'], 2000, 2300) * (1.0 + 0.05 * lt_); ww = hh * pack(A['slug']).width / pack(A['slug']).height
            place(im, A['slug'], W / 2 + (0.5 - cz[0]) * ww, 900 + (0.5 - cz[1]) * hh, hh, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 330), fill=INK + (230,)); stake(im, t)
            if t >= t_ap: sticker(im, f"{A['price']} · {A['size']}", W / 2, 1400, 110, t, t_ap, CA, rot=-4)
            else: text(im, A['brand'], W / 2, 1400, fit(A['brand'], 110, 1000), WHITE)
        elif shot == 3:                                 # hard cut: B alone, big
            stake(im, t); lt_ = t - t_bw
            place(im, B['slug'], W / 2, 830, fh(B['slug'], 700, 980) * (1.03 + 0.06 * lt_), rot=1)
            if t >= t_bp: sticker(im, f"{B['price']} · {B['size']}", W / 2, 1400, 110, t, t_bp, CB, rot=4)
            else: text(im, B['brand'], W / 2, 1400, fit(B['brand'], 110, 1000), WHITE)
        else:                                           # side by side; the question lands as a stamp on each pack
            lt_ = t - s_q
            text(im, spec['stake'][0], W / 2, 120, fit(spec['stake'][0], 150, 1000), WHITE)
            slam(im, spec['stake'][1], W / 2, 250, fit(spec['stake'][1], 92, 1000, 'sans:Bold'), AMBER, t, s_q, 'sans:Bold')
            for k, pr in enumerate((A, B)):
                cx = 285 + 510 * k
                place(im, pr['slug'], cx, 800, fh(pr['slug'], 430, 700) * (1 + 0.04 * lt_), rot=(-2 if k == 0 else 2))
                stamp(im, '? PEPTIDES', cx, 1260, 80, t, t_pep + 0.12 * k, AMBER_D, rot=(-5 if k == 0 else 5))
                text(im, pr['price'], cx, 1400, 96, CA if k == 0 else CB, a=P(t, s_q, 0.2))

    def act_shared(im, t):
        lt_ = t - s_sh
        ttl = SH.get('title', 'BOTH LABELS LIST'); slam(im, ttl, W / 2, 120, fit(ttl, 100, 1000, 'sans:Bold'), WHITE, t, s_sh, 'sans:Bold')
        for k, pr in enumerate((A, B)):
            cx = 230 + 620 * k
            place(im, pr['slug'], cx, 520, fh(pr['slug'], 360, 520) * (1 + 0.04 * lt_), rot=(-3 if k == 0 else 3))
        if t >= t_ac:
            p = P(t, t_ac, 0.3); d = ImageDraw.Draw(im)
            for k in (0, 1):                            # connectors from each pack's line tag to the shared name
                x0 = 230 + 620 * k; d.line([(x0, 960), (W / 2 + (-200 if k == 0 else 200), 1060)], fill=AMBER + (int(255 * p),), width=6)
            d.rounded_rectangle((40, 1050, W - 40, 1330), radius=30, fill=(34, 36, 38, int(255 * p)), outline=AMBER + (int(255 * p),), width=5)
            for j, ln in enumerate(SH['name']):
                slam(im, ln, W / 2, 1125 + 125 * j, fit(ln, 120, 960), AMBER, t, t_ac + 0.08 * j)
            for k, pr in enumerate((A, B)):
                _pill_in(im, f"No. {pr['shared']} OF {pr['total']}", 230 + 620 * k, 920, 72, CA if k == 0 else CB, a=P(t, t_ac + 0.4, 0.2))
        if t >= t_ac + 0.9: stamp(im, SH.get('stamp', 'ON BOTH LABELS'), W / 2, 1420, 76, t, t_ac + 0.9, OX, rot=-3)

    ROWS = ((A, 300, CA, t_ca), (B, 860, CB, t_cb))
    def act_count(im, t):
        ttl = spec.get('count_title', 'PEPTIDES ON EACH LABEL'); text(im, ttl, W / 2, 110, fit(ttl, 84, 1000, 'sans:Bold'), WHITE, 'sans:Bold')
        for pr, y0, col, tc in ROWS:
            hot = t >= tc
            place(im, pr['slug'], 115, y0 + 150, fh(pr['slug'], 170, 290) * (1.08 if hot and t < tc + 0.6 else 1.0), rot=-3, shadow=False)
            text(im, pr['brand'], 230, y0 + 40, fit(pr['brand'], 76, 560, 'sans:Bold'), WHITE, 'sans:Bold', anchor='l')
            text(im, f"{pr['total']} INGREDIENTS", 230, y0 + 125, 72, DIM, 'sans:Bold', anchor='l', a=P(t, t_fill1, 0.2))
            lit = {ln: (col, 0.12 * P(t, tc, 0.3)) for ln in pr['peps']} if hot else {}
            _barcode(im, 230, y0 + 190, 790, 210, pr['total'], t, t_fill0, t_fill1, lit)
            if hot:
                cw = 790 / pr['total']; q = P(t, tc, 0.25); dd = ImageDraw.Draw(im)
                xa, xb = 230 + (min(pr['peps']) - 1) * cw - 8, 230 + max(pr['peps']) * cw + 8
                dd.rectangle((xa, y0 + 176, xb, y0 + 412), outline=WHITE + (int(255 * q),), width=6)
            if hot:
                sc = 1 + 0.25 * (1 - P(t, tc, 0.3))
                text(im, str(len(pr['peps'])), 930, y0 + 30, 200, AMBER, scale=sc)
                lab = 'No. ' + ' · '.join(str(x) for x in pr['peps'])
                rise(im, lab, 625, y0 + 470, fit(lab, 72, 780, 'sans:Bold'), col if col != CA else (232, 110, 98), t, tc + 0.15, 'sans:Bold')

    def act_turn(im, t):
        lt_ = t - s_t
        kk = TU.get('kicker', 'PEPTIDES ON THE LABEL'); slam(im, kk, W / 2, 110, fit(kk, 84, 1000, 'sans:Bold'), WHITE, t, s_t, 'sans:Bold')
        slam(im, TU['big'], W / 2, 330, 300, AMBER, t, t_big)
        for j, ln in enumerate(TU['sub']):
            if t >= t_big + 0.2 + 0.1 * j: rise(im, ln, W / 2, 560 + 120 * j, fit(ln, 104, 1000, 'sans:Bold'), WHITE, t, t_big + 0.2 + 0.1 * j, 'sans:Bold')
        m = P(t, t_more, 0.3) if t >= t_more else 0
        place(im, A['slug'], 270, 1110, fh(A['slug'], 300, 400) * (1 + 0.03 * lt_) * (1 - 0.12 * m), rot=-4, a=0.85 - 0.4 * m)
        place(im, B['slug'], 760, 1080, fh(B['slug'], 420, 470) * (1 + 0.03 * lt_) * (1 + 0.08 * m), rot=3)
        _pill_in(im, f"{len(A['peps'])} · {A['price']}", 250, 1400, 76, CA, a=P(t, t_big + 0.3, 0.2) * (1 - 0.35 * m))
        _pill_in(im, f"{len(B['peps'])} · {B['price']}", 780, 1400, 84 if m <= 0 else int(84 + 20 * m), CB, a=P(t, t_big + 0.3, 0.2))
        if m > 0: ImageDraw.Draw(im).rounded_rectangle((570, 790, 950, 1335), radius=28, outline=AMBER + (int(255 * m),), width=7)

    def act_extra(im, t):
        lt_ = t - s_x
        ttl = EX.get('title', 'WHAT THE $88 ADDS'); slam(im, ttl, W / 2, 120, fit(ttl, 110, 1000), AMBER, t, s_x)
        place(im, A['slug'], W / 2, 540, fh(A['slug'], 460, 640) * (1 + 0.04 * lt_))
        for k, r in enumerate(xr):
            if t < t_xr[k]: continue
            y = 960 + 150 * k; pp = P(t, t_xr[k], 0.2); s_ = f"{r['name']} · No. {r['line']}"; z = 84
            while z > 64 and sans(z, 'Bold').getlength(s_) + z > 990: z -= 2
            _pill(im, s_, W / 2, y, z if pp >= 1 else int(z * (1.3 - 0.3 * pp)), AMBER_D)
        if EX.get('sub') and len(t_xr) > 1 and t >= t_xr[1] + 0.2 and EX.get('show_sub'):
            rise(im, EX['sub'], W / 2, 920 + 150 * (len(xr) - 1) + 95, fit(EX['sub'], 64, 1000, 'sans:Bold'), DIM, t, t_xr[1] + 0.2, 'sans:Bold')
        if t >= t_note: stamp(im, EX.get('note', "NATURIUM: NEITHER"), W / 2, 1330, 80, t, t_note, OX, rot=-2)

    def act_per(im, t):
        text(im, PE.get('title', 'PER ML'), W / 2, 120, 130, WHITE)
        sub = PE.get('sub', 'BOTH 15 ML'); text(im, sub, W / 2, 240, fit(sub, 84, 1000, 'sans:Bold'), DIM, 'sans:Bold')
        d = ImageDraw.Draw(im); base = 1150; mx = max(A['per'], B['per'])
        for k, (pr, tt, col) in enumerate(((A, t_pa, CA), (B, t_pb, CB))):
            x = 330 + 420 * k; g = ease(clamp((t - (tt - 0.3)) / 0.5)) if t >= tt - 0.3 else 0
            hb = max(16, 620 * pr['per'] / mx * g)
            d.rounded_rectangle((x - 120, base - hb, x + 120, base), radius=24, fill=col + (255,))
            if g >= 1: text(im, pr['per_txt'], x, base - hb - 70, 104, AMBER if k == 0 else WHITE, scale=1 + 0.15 * (1 - P(t, tt + 0.2, 0.25)))
            h = fh(pr['slug'], 200, 230); place(im, pr['slug'], x, base + 40 + h / 2, h, shadow=False)
        if t >= t_pb + 0.45: stamp(im, PE['ratio'], 770, 640, 88, t, t_pb + 0.45, OX, rot=-4)

    def endcard(im, t):
        t0 = t_q; y = 100
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 110, 1000), WHITE, t, t0 + 0.05 * k); y += 118
        hl = int(max(0, t - t0 - 0.5) / 0.7) % 2 if t >= t0 + 0.5 else -1
        d = ImageDraw.Draw(im); top = 720
        d.rounded_rectangle((30, top, W - 30, top + 740), radius=26, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        for k, (pr, col) in enumerate(((A, CA), (B, CB))):
            cx = 285 + 510 * k; on = hl == k
            place(im, pr['slug'], cx, 445, fh(pr['slug'], 300, 290) * (1 + 0.08 * (1 - P(t, t0, 0.2))) * (1.07 if on else 1.0), rot=(-2 if k == 0 else 2))
            _pill(im, pr['price'], cx, 640, 76, col, a=P(t, t0 + 0.05, 0.15))
            text(im, f"{len(pr['peps'])} PEPTIDES", cx, top + 75, 82, AMBER if on else WHITE, 'sans:Bold', a=P(t, t0 + 0.08, 0.15))
            text(im, f"{pr['per_txt']}/ML", cx, top + 175, 84, AMBER if on else WHITE, 'sans:Bold', a=P(t, t0 + 0.1, 0.15))
        d.line([(W / 2, top + 30), (W / 2, top + 220)], fill=(90, 90, 86, 255), width=3)
        for k, ln in enumerate(spec.get('end_shared', ['ON BOTH LABELS:', 'ACETYL HEXAPEPTIDE-8'])):
            text(im, ln, W / 2, top + 285 + 88 * k, fit(ln, 80, 980, 'sans:Bold' if k == 0 else 'bod:700-normal'), WHITE if k == 0 else AMBER, 'sans:Bold' if k == 0 else 'bod:700-normal', a=P(t, t0 + 0.12, 0.15))
        cv = spec.get('caveat', "A list isn't an amount.")
        text(im, cv, W / 2, top + 470, fit(cv, 76, 980, 'sans:Bold'), DIM, 'sans:Bold', a=P(t, t0 + 0.15, 0.15))
        for k, ln in enumerate(spec.get('cta_lines', ['Full cheat sheet:', 'The Weekly Edit (free)'])):
            text(im, ln, W / 2, top + 570 + 84 * k, fit(ln, 76, 980, 'sans:Bold'), AMBER, 'sans:Bold', a=P(t, t0 + 0.2, 0.15))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_q: endcard(im, t)
        elif t >= s_p: act_per(im, t)
        elif t >= s_x: act_extra(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_c: act_count(im, t)
        elif t >= s_sh: act_shared(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f


def layout_C5(spec, tl):
    """C5 'little vs big' (dark): is a gift set of minis a deal? Cold open: the open tray huge + '$86 SET · A DEAL?'
    (frame 0), hard cut to the whole set at 0.6 s, price sticker on the spoken price. Act 1 (MINIS): the set's minis as
    cards, each with its own single-mini price, the minis' total counting up on the spoken number, the spine bar with
    SET / MINIS marks, 'SET SAVES $16'. Act 2 (BIG): the big sizes fan in. Act 3: one beat per spoken item: the mini
    card (in the set) vs the big card (its price/size) and '= $x' at the big-size rate; the spine grows. Turn (#12):
    giant big-size total + all three marks on one bar. Save card: three rows (minis / set / big), the two verdict stamps
    on the spoken numbers, caveat, Weekly Edit line. End: question with a two-state highlight; the last 0.5 s returns to
    frame 0 so a replay loops.
    spec: set {slug, tight, price, price_v, minis_v, minis_txt, big_v, big_txt}, stake [l1, l2], cold_pill, price_word,
    minis {s, title, word, save_txt}, big {s, title, sub}, items [{little, big, name, inset, big_txt, value, v, word,
    mini_price}], turn {s, word, big, sub}, verdict {s, w1, w2, stamp1, stamp2}, q_s, question 'l1|l2', rows
    [[label, value]], caveat, credit"""
    S = tl.s; end = tl.end; st = spec['set']; its = spec['items']; M, B, T, V = spec['minis'], spec['big'], spec['turn'], spec['verdict']
    s_m, s_b, s_i, s_t, s_v, t_q = S(M['s']), S(B['s']), S(B['s'] + 1), S(T['s']), S(V['s']), S(spec['q_s'])
    t_price = tl.word(spec.get('price_word', r'86|^eighty'), 0.3, 0.8, before=s_m)
    t_mt = max(s_m + 0.9, tl.word(M.get('word', r'102|^hundred'), s_m + 0.4, s_m + 1.4, before=s_b))
    t_save = t_mt + 0.6
    last = s_i - 0.1
    for k, it in enumerate(its):
        x = tl.word(it['word'], last + 0.05, -1.0, before=s_t)
        it['t0'] = max(x - 0.05 if x > 0 else last + 0.55, last + 0.35 if k else s_i - 0.05); last = it['t0']
    for k, it in enumerate(its): it['tv'] = it['t0'] + 0.22
    t_big = max(s_t + 0.05, tl.word(T.get('word', r'62|^sixty'), s_t, s_t + 0.1, before=s_v) - 0.05)
    t_v1 = max(s_v + 0.2, tl.word(V.get('w1', r'16|^sixteen'), s_v, s_v + 0.2, before=t_q))
    t_v2 = max(t_v1 + 0.6, tl.word(V.get('w2', r'38|^thirty'), t_v1 + 0.3, t_v1 + 1.2, before=t_q))
    loop_t = end - 0.5
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.6, 'whoosh', 0.7); tl.fx(t_price, 'slam', 0.9); tl.fx(s_m - 0.05, 'whoosh')
    for k in range(len(its)): tl.fx(s_m + 0.1 + 0.12 * k, 'pop', 0.5)
    tl.fx(t_mt, 'slam', 0.8); tl.fx(t_save, 'ding', 0.5); tl.fx(s_b - 0.05, 'whoosh')
    for it in its: tl.fx(it['t0'], 'whoosh', 0.6); tl.fx(it['tv'], 'print', 0.8)
    tl.fx(t_big, 'slam', 1.0); tl.fx(s_v - 0.05, 'whoosh'); tl.fx(t_v1, 'slam', 0.8); tl.fx(t_v2, 'slam', 0.9)
    tl.fx(t_q - 0.05, 'whoosh'); tl.fx(loop_t, 'whoosh', 0.6)
    GREY = (200, 200, 192); DIM = (60, 62, 64); GREEN = (46, 158, 98)
    VMAX = spec.get('vmax', 115.0); BX0, BX1 = 80, W - 80
    vx = lambda v: BX0 + (BX1 - BX0) * v / VMAX

    def running(t):
        return sum(it['v'] * ease(clamp((t - it['tv']) / 0.3)) for it in its)

    def spine(im, t, y, v, col=TEAL, marks=('set', 'minis'), lab_big=False):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((BX0, y, BX1, y + 48), radius=24, fill=DIM + (255,))
        x = vx(v)
        if x > BX0 + 8: _bar(im, BX0, y, x - BX0, 48, col)
        mk = {'set': (st['price_v'], f"SET {st['price']}", AMBER, True), 'minis': (st['minis_v'], f"MINIS {st['minis_txt']}", GREY, False),
              'big': (st['big_v'], f"BIG {st['big_txt']}", (120, 210, 196), False)}
        for m in marks:
            val, lab, c, up = mk[m]; mx = vx(val); d.rectangle((mx - 5, y - 28, mx + 5, y + 76), fill=c + (255,))
            if m == 'big' and not lab_big: continue
            if m == 'set': text(im, lab, min(mx - 30, W - 40 - sans(100, 'Bold').getlength(lab)), y - 84, 100, c, 'sans:Bold', anchor='l')
            elif m == 'big': text(im, lab, mx + 30, y - 84, 100, c, 'sans:Bold', anchor='r')
            else: text(im, lab, min(mx + 30, W - 40), y + 136, 100, c, 'sans:Bold', anchor='r')

    def stake(im, t, y0=150):
        text(im, spec['stake'][0], W / 2, y0, fit(spec['stake'][0], 130, 1000), WHITE, scale=1 + 0.06 * (1 - P(t, 0, 0.25)))
        text(im, spec['stake'][1], W / 2, y0 + 140, fit(spec['stake'][1], 112, 1020, 'sans:Bold'), AMBER, 'sans:Bold')

    def cold(im, t, shot=None):
        shot = shot or (1 if t < 0.6 else 2)
        if shot == 1:
            place(im, st['tight'], W / 2, 860, fh(st['tight'], 980, 960) * (1 + 0.05 * t))
        else:
            lt_ = t - 0.6; place(im, st['slug'], 900, 520, fh(st['slug'], 260, 300), rot=6)
            place(im, st['tight'], W / 2 - 40, 900, fh(st['tight'], 900, 860) * (1 + 0.03 * lt_) * (1 + 0.05 * (1 - P(t, t_price, 0.25)) * (t >= t_price)), rot=-3)
            if t >= t_price: sticker(im, st['price'], 830, 1250, 150, t, t_price, OX, rot=-6)
        _pill(im, spec.get('cold_pill', '5 MINIS IN A GIFT BOX'), W / 2, 1400, 96, TEAL)
        stake(im, t)

    def card_row(im, t, slugs, y, h, t0, step=0.12, labels=None, hot=-1, lab_col=WHITE):
        n = len(slugs); gap = (W - 80) / n
        for k, sl in enumerate(slugs):
            ts_ = t0 + step * k
            if t < ts_: continue
            p = ease_back(clamp((t - ts_) / 0.3)); cx = 40 + gap * (k + 0.5)
            place(im, sl, cx, y + 40 * (1 - p), fh(sl, gap - 18, h) * (0.6 + 0.4 * p) * (1.12 if k == hot else 1.0), rot=(-2 if k % 2 else 2))
            if labels: text(im, labels[k], cx, y + h / 2 + 66, 96, AMBER if k == hot else lab_col, 'sans:Bold', a=min(1, p))

    def card_grid(im, t, slugs, y0, h, t0, step=0.12, labels=None, lab_col=WHITE):
        pos = [(200, y0), (540, y0), (880, y0), (370, y0 + h + 130), (710, y0 + h + 130)]
        for k, sl in enumerate(slugs):
            ts_ = t0 + step * k
            if t < ts_: continue
            p = ease_back(clamp((t - ts_) / 0.3)); cx, cy = pos[k]
            place(im, sl, cx, cy + 40 * (1 - p), fh(sl, 310, h) * (0.6 + 0.4 * p) * (1 + 0.03 * (t - ts_)), rot=(-2 if k % 2 else 2))
            if labels: text(im, labels[k], cx, cy + h / 2 + 64, 104, lab_col, 'sans:Bold', a=min(1, p))

    def act_minis(im, t):
        slam(im, M.get('title', 'BOUGHT AS 5 MINIS'), W / 2, 140, fit(M.get('title', 'BOUGHT AS 5 MINIS'), 120, 1000), WHITE, t, s_m)
        card_grid(im, t, [it['little'] for it in its], 440, 320, s_m + 0.1, labels=[it['mini_price'] for it in its])
        if t >= t_mt - 0.05:
            slam(im, f"= {st['minis_txt']}", W / 2, 1235, 170, WHITE, t, t_mt - 0.05)
        if t >= t_save: _pill(im, M.get('save_txt', 'THE SET SAVES $16'), W / 2, 1395, 100, TEAL, a=P(t, t_save, 0.2))

    def act_big(im, t):
        lt_ = t - s_b
        slam(im, B.get('title', 'SAME OUNCES, BIG SIZES'), W / 2, 140, fit(B.get('title', 'SAME OUNCES, BIG SIZES'), 140, 1000), WHITE, t, s_b)
        rise(im, B.get('sub', "RHODE'S OWN BIG-SIZE PRICES"), W / 2, 270, fit(B.get('sub', "RHODE'S OWN BIG-SIZE PRICES"), 110, 1020, 'sans:Bold'), AMBER, t, s_b + 0.15, 'sans:Bold')
        card_grid(im, t, [it['big'] for it in its], 500, 330, s_b + 0.1, step=0.1, labels=[it['big_price'] for it in its])
        if t >= s_b + 0.8: _pill(im, B.get('ask', 'BIG-SIZE TOTAL: ?'), W / 2, 1360, 100, (88, 88, 84), a=P(t, s_b + 0.8, 0.2))

    def act_items(im, t):
        k = max(i for i, it in enumerate(its) if t >= it['t0'] or i == 0); it = its[k]; lt_ = t - it['t0']
        slam(im, it['name'], W / 2, 120, fit(it['name'], 116, 1040), WHITE, t, it['t0'])
        pin = ease(clamp(lt_ / 0.2))
        place(im, it['little'], 270 - 200 * (1 - pin), 520, fh(it['little'], 400, 470), rot=-2)
        place(im, it['big'], 790 + 200 * (1 - pin), 520, fh(it['big'], 440, 520), rot=2)
        text(im, 'IN SET', 270, 815, 100, GREY, 'sans:Bold'); _pill(im, it['inset'], 270, 935, 100, TEAL)
        text(im, 'BIG SIZE', 790, 815, 100, GREY, 'sans:Bold'); _pill(im, it['big_txt'].split(' · ')[-1], 790, 935, 100, (88, 88, 84))
        sticker(im, it['big_price'], 930, 330, 120, t, it['t0'] + 0.1, OX, rot=6)
        if t >= it['tv']: stamp(im, '= ' + it['value'], W / 2, 1065, 112, t, it['tv'], OX, rot=-3)
        for j, x in enumerate(its):                     # progress dots: which item of 5
            ImageDraw.Draw(im).ellipse((W / 2 - 130 + 65 * j - 14, 236, W / 2 - 130 + 65 * j + 14, 264), fill=(AMBER if j <= k else DIM) + (255,))
        spine(im, t, 1300, running(t), TEAL, ('set', 'minis', 'big'))

    def act_turn(im, t):
        lt_ = t - s_t; v = counter(t, s_t, 0.3, running(s_t), st['big_v'])
        if t >= t_big: slam(im, T.get('big', '$62'), W / 2, 330, 300, (120, 210, 196), t, t_big)
        else: text(im, f"${v:.0f}", W / 2, 330, 300, (120, 210, 196))
        slam(im, T.get('sub', 'SAME OUNCES IN BIG SIZES'), W / 2, 570, fit(T.get('sub', 'SAME OUNCES IN BIG SIZES'), 120, 1020, 'sans:Bold'), WHITE, t, t_big + 0.15, 'sans:Bold')
        card_row(im, t, [it['big'] for it in its], 800, 240 * (1 + 0.03 * lt_), s_t - 1, step=0)
        spine(im, t, 1150, st['big_v'], TEAL, ('set', 'minis', 'big'), lab_big=True)

    def rows_card(im, t, t0, top, hl=-1, stamps=True):
        d = ImageDraw.Draw(im); rows = spec['rows']; RH = 120
        d.rounded_rectangle((40, top, W - 40, top + 40 + RH * len(rows)), radius=24, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        for j, (lab, val) in enumerate(rows):
            y = top + 20 + RH * j + RH / 2; hot = j == hl or (hl < 0 and j == 1)
            if hot: d.rounded_rectangle((56, y - 52, W - 56, y + 52), radius=16, fill=(64, 52, 36, 255))
            c = AMBER if hot else WHITE
            text(im, lab, 84, y, 100, c, 'sans:Bold', anchor='l', a=P(t, t0 + 0.06 * j, 0.15))
            text(im, val, W - 84, y, 104, c, 'sans:Bold', anchor='r', a=P(t, t0 + 0.06 * j, 0.15))

    def act_verdict(im, t):
        slam(im, spec.get('save_title', 'rhode winter set'), W / 2, 120, fit(spec.get('save_title', 'rhode winter set'), 120, 1000), WHITE, t, s_v)
        text(im, spec.get('save_sub', 'SAME OUNCES, 3 PRICES'), W / 2, 250, fit(spec.get('save_sub', 'SAME OUNCES, 3 PRICES'), 108, 1040, 'sans:Bold'), AMBER, 'sans:Bold')
        rows_card(im, t, s_v, 340)
        if t >= t_v1: stamp(im, V['stamp1'], W / 2, 880, 124, t, t_v1, TEAL, rot=-3)
        if t >= t_v2: stamp(im, V['stamp2'], W / 2, 1040, 124, t, t_v2, OX, rot=2)
        for k, ln in enumerate(spec.get('caveat', [])):
            rise(im, ln, W / 2, 1190 + 112 * k, fit(ln, 104, 1040, 'sans:Bold'), GREY, t, s_v + 0.4 + 0.1 * k, 'sans:Bold')
        yl = 1190 + 112 * len(spec.get('caveat', []))
        for k, ln in enumerate(spec.get('cta_lines', ['Full cheat sheet: The Weekly Edit (free)']) if spec.get('verdict_cta', True) else []):
            rise(im, ln, W / 2, yl + 88 * k, fit(ln, 88, 1000, 'sans:Bold'), AMBER, t, s_v + 0.6, 'sans:Bold')

    def endcard(im, t):
        t0 = t_q; y = 130
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 120, 1000), WHITE, t, t0 + 0.06 * k); y += 140
        hl = int(max(0, t - t0 - 0.6) / 0.7) % 3 if t >= t0 + 0.6 else 1
        if t < t0 + 1.4:                                   # part 1: the set, big
            place(im, st['slug'], W / 2, 860, fh(st['slug'], 700, 680) * (1 + 0.04 * (t - t0)))
            _pill(im, spec.get('end_pill', f"{st['price']} · 5 MINIS"), W / 2, 1300, 100, OX)
        else:                                              # part 2: the three prices, lit in turn
            card_row(im, t, [it['big'] for it in its], 470, 220, t0 + 1.4, step=0.05)
            rows_card(im, t, t0 + 1.4, 640, hl)
            _pill(im, V['stamp1'], W / 2, 1100, 100, TEAL, a=P(t, t0 + 1.5, 0.15))
            _pill(im, V['stamp2'], W / 2, 1245, 100, OX, a=P(t, t0 + 1.55, 0.15))
            for k, ln in enumerate(spec.get('cta_lines', ['Full cheat sheet: The Weekly Edit (free)'])):
                text(im, ln, W / 2, 1375 + 104 * k, fit(ln, 100, 1040, 'sans:Bold'), AMBER, 'sans:Bold', a=P(t, t0 + 1.6, 0.15))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_q: endcard(im, t)
        elif t >= s_v: act_verdict(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_i: act_items(im, t)
        elif t >= s_b: act_big(im, t)
        elif t >= s_m: act_minis(im, t)
        else: cold(im, t)
        footer(im, spec['credit'], True); return im
    return f


def _gtag(im, lines, cx, cy, bgc, rot=0.0, a=1.0, scale=1.0, string_to=None, pad=34, minw=0):
    """gift tag (Dec 20, layout H): a card with a notched left end, a punched hole and a string to string_to.
    lines = [(text, size, font, color)]; the tag sizes itself to the text."""
    if a <= 0.01: return
    fonts = [(bod(z, f[4:]) if f.startswith('bod:') else sans(z, f[5:])) for (_, z, f, _) in lines]
    ws = [fo.getlength(s) for fo, (s, _, _, _) in zip(fonts, lines)]
    hs = [z * 1.18 for (_, z, _, _) in lines]
    notch = 90; w = int(max(max(ws) + 2 * pad, minw)) + notch; h = int(sum(hs) + 2 * pad - 10)
    tag = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
    poly = [(4 + notch, 4), (w + 4, 4), (w + 4, h + 4), (4 + notch, h + 4), (4, h / 2 + 4)]
    d.polygon(poly, fill=bgc + (255,)); d.line(poly + [poly[0]], fill=AMBER + (255,), width=5)
    hx, hy = 4 + notch * 0.62, h / 2 + 4
    d.ellipse((hx - 15, hy - 15, hx + 15, hy + 15), fill=(0, 0, 0, 0), outline=AMBER + (255,), width=5)
    d.ellipse((hx - 10, hy - 10, hx + 10, hy + 10), fill=(0, 0, 0, 0))
    y = 4 + pad - 6
    for fo, (s, z, f, col), wd, hh in zip(fonts, lines, ws, hs):
        d.text((4 + notch + (w - notch) / 2, y + hh / 2), s, font=fo, fill=col + (255,), anchor='mm'); y += hh
    if scale != 1: tag = tag.resize((max(1, int(tag.width * scale)), max(1, int(tag.height * scale))), Image.BILINEAR)
    # pivot = the hole: rotate about it, then place the hole near (cx - w/2 + notch*0.6, cy)
    tag = tag.rotate(rot, expand=True, resample=Image.BICUBIC)
    if a < 1: tag.putalpha(tag.split()[3].point(lambda v: int(v * a)))
    if string_to:
        r = math.radians(-rot); ox, oy = (hx - (w + 8) / 2) * scale, (hy - (h + 8) / 2) * scale
        px, py = cx + ox * math.cos(r) - oy * math.sin(r), cy + ox * math.sin(r) + oy * math.cos(r)
        ImageDraw.Draw(im).line([string_to, (px, py)], fill=AMBER + (int(230 * a),), width=4)
    _paste(im, tag, int(cx - tag.width / 2), int(cy - tag.height / 2))


def _swing(t, t0, r0=0.0, amp=11.0):
    """tag swing: damped oscillation after it lands"""
    if t < t0: return r0
    x = t - t0; return r0 + amp * math.exp(-3.2 * x) * math.sin(10 * x + 1.2)


def _ribbon(im, t, cuts, col=AMBER):
    """gift-ribbon wipe across the frame on each cut (diagonal satin band, 0.36 s)"""
    for c in cuts:
        if not (c - 0.08 <= t < c + 0.18): continue
        p = ease(clamp((t - (c - 0.08)) / 0.26)); x = -700 + 2500 * p; d = ImageDraw.Draw(im)
        d.polygon([(x, -50), (x + 300, -50), (x - 400, H + 50), (x - 700, H + 50)], fill=col + (235,))
        d.polygon([(x + 110, -50), (x + 190, -50), (x - 510, H + 50), (x - 590, H + 50)], fill=AMBER_D + (255,))


def _sparkle(im, cx, cy, r, a=1.0, col=(255, 236, 190)):
    if a <= 0.01 or r < 2: return
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.22; th = k * math.pi / 4
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
    ImageDraw.Draw(im).polygon(pts, fill=col + (int(255 * a),))


def layout_H(spec, tl):
    """H 'gift tag' (dark; the La Mer duel grammar, holiday dressing). Luxury A vs budget B, one label fact each way.
    Cold open: both packs giant with brand gift tags + the stake; punch-in on A with its price tag swinging in on the
    spoken price; hard cut to B, its price tag. Question: both tags flip to 'CERAMIDES?'. Act A: A's whole label as a
    ribbon barcode, the luxury line (gold) lit on its word, sparkles, 'No. n OF N'. Act B: B's label barcode, its
    count lines lit, giant counter. Turn (#12): A's tag flips to a giant '0' on the spoken zero + the 2-row tally
    (gold 1/0, ceramides 0/3). Per-oz columns (values only once settled), then the ratio slam. End: save card (both
    packs, prices, per oz, both facts, caveat, Weekly Edit line, highlight cycle); last 0.5 s returns to frame 0.
    Ribbon wipes on every scene cut. spec: a/b {slug, brand, price, size, per, per_txt, total, lines [..], price_word,
    word}, stake [l1, l2], s_b, s_q, s_a, s_bf, s_turn, s_per, s_ratio, q_s, fact_a {name, label}, fact_b {name, label,
    count}, turn {kicker, big, sub, word}, tally [[label, a, b], ..], per {title, sub, a_word, b_word}, ratio {big, sub,
    word}, question 'l1|l2', caveat, cta_lines, credit"""
    S = tl.s; end = tl.end; A, B = spec['a'], spec['b']; FA, FB, TU, PE, RA = spec['fact_a'], spec['fact_b'], spec['turn'], spec['per'], spec['ratio']
    s_b, s_q, s_a, s_bf, s_t, s_p, s_r, t_q = (S(spec[k]) for k in ('s_b', 's_q', 's_a', 's_bf', 's_turn', 's_per', 's_ratio', 'q_s'))
    t_ap = max(0.45, tl.word(A['price_word'], 0.2, 0.55, before=s_b))
    t_bp = max(s_b + 0.35, tl.word(B['price_word'], s_b + 0.1, s_b + 0.5, before=s_q))
    t_qw = max(s_q + 0.25, tl.word(spec.get('q_word', r'^ceram'), s_q + 0.1, s_q + 0.6, before=s_a))
    t_fa = max(s_a + 0.3, tl.word(A['word'], s_a + 0.1, s_a + 0.7, before=s_bf))
    t_fan = max(t_fa + 0.4, tl.word(FA.get('num_word', r'26|^twenty'), t_fa + 0.1, t_fa + 0.7, before=s_bf))
    t_fb = max(s_bf + 0.3, tl.word(B['word'], s_bf + 0.1, s_bf + 0.6, before=s_t))
    t_zw = max(s_t + 0.9, tl.word(TU.get('word', r'^zero|^0'), s_t + 0.3, s_t + 1.2, before=s_p))
    t_zero = s_t + 0.4                              # the '0' lands early so a sampled frame catches the turn
    t_tally = t_zw
    t_pa = max(s_p + 0.35, tl.word(PE.get('a_word', r'43|^forty'), s_p + 0.3, s_p + 0.9, before=s_r))
    t_pb = max(t_pa + 0.5, tl.word(PE.get('b_word', r'6\.66|^six|^\$6'), t_pa + 0.3, t_pa + 1.0, before=s_r + 0.2))
    t_rw = max(s_r + 0.05, tl.word(RA.get('word', r'6\.5|^six'), s_r, s_r + 0.2, before=t_q))
    loop_t = end - 0.5
    cuts = [s_q, s_a, s_bf, s_t, s_p, s_r, t_q]
    tl.fx(0.0, 'slam', 0.9); tl.fx(t_ap - 0.05, 'whoosh', 0.6); tl.fx(t_ap, 'slam', 0.8); tl.fx(s_b - 0.05, 'whoosh', 0.8); tl.fx(t_bp, 'slam', 0.8)
    for c in cuts: tl.fx(c - 0.12, 'whoosh', 0.7)
    tl.fx(t_qw, 'pop', 0.8); tl.fx(t_qw + 0.12, 'pop', 0.7)
    for j in range(6): tl.fx(s_a + 0.15 + 0.12 * j, 'tick', 0.35)
    tl.fx(t_fa, 'ding', 0.7); tl.fx(t_fan, 'pop', 0.8)
    for j in range(5): tl.fx(s_bf + 0.15 + 0.1 * j, 'tick', 0.35)
    tl.fx(t_fb, 'slam', 0.9); tl.fx(t_zero, 'slam', 1.0); tl.fx(t_tally, 'pop', 0.8); tl.fx(t_tally + 0.25, 'pop', 0.8)
    tl.fx(t_pa, 'pop', 0.8); tl.fx(t_pb, 'pop', 0.8); tl.fx(t_rw + 0.05, 'slam', 1.0); tl.fx(t_q + 0.3, 'slam', 0.8); tl.fx(loop_t, 'whoosh', 0.6)
    CA, CB, DIM, GOLD = OX, TEAL, (200, 200, 192), (226, 186, 96)
    BF = 'bod:700-normal'; SB = 'sans:Bold'

    def stake(im, t, t0=None):
        l1, rest = spec['stake'][0], spec['stake'][1:]
        text(im, l1, W / 2, 120, fit(l1, 150, 1000), WHITE)
        for j, ln in enumerate(rest):
            text(im, ln, W / 2, 250 + 108 * j, fit(ln, 100, 1000, SB), AMBER, SB)

    def cold(im, t, shot=None):
        shot = shot or (1 if t < t_ap else 2 if t < s_b else 3)
        if shot == 1:                                     # frame 0: both packs big, brand tags, the stake
            stake(im, t); z = 1 + 0.05 * t
            place(im, A['slug'], 300, 880, fh(A['slug'], 620, 640) * z * spec.get('a_z0', 1.0), rot=spec.get('a_rot0', -2))
            place(im, B['slug'], 850, 830, fh(B['slug'], 420, 790) * z, rot=2)
            _gtag(im, [(A['brand'], 92, SB, WHITE)], spec.get('a_tag0', [270, 1340])[0], spec.get('a_tag0', [270, 1340])[1], CA, rot=_swing(t, 0.0, -4, 6), string_to=(300, 1150))
            _gtag(im, [(B['brand'], 92, SB, WHITE)], 820, 1350, CB, rot=_swing(t, 0.05, 4, 6), string_to=(850, 1230))
        elif shot == 2:                                   # punch-in on A, price tag swings in on the spoken price
            lt_ = t - t_ap
            cz = spec.get('a_close', [0.5, 0.55]); zc = spec.get('a_close_h', 1250)
            cz = [cz[0], cz[1] + spec.get('a_close_pan', 0.0) * P(t, t_ap + 0.35, max(0.3, s_b - t_ap - 0.5))]   # label punch-in (whole-jar close-ups trip the frame check)
            hh = zc * (1.0 + 0.05 * lt_); ww = hh * pack(A['slug']).width / pack(A['slug']).height
            place(im, A['slug'], W / 2 + (0.5 - cz[0]) * ww, 860 + (0.5 - cz[1]) * hh, hh, shadow=False)
            ImageDraw.Draw(im).rectangle((0, 0, W, 420), fill=INK + (235,))
            stake(im, t)
            _gtag(im, [(A['price'], 150, BF, WHITE), (A['size'], 100, SB, (255, 214, 206))], W / 2 + 30, 1330, CA,
                  rot=_swing(t, t_ap, -5), scale=1 + 0.5 * (1 - P(t, t_ap, 0.2)), string_to=(W / 2 - 40, 1150))
        else:                                             # hard cut: B alone, tall, price tag
            lt_ = t - s_b
            place(im, B['slug'], W / 2 - 150, 920, fh(B['slug'], 700, 1000) * (1.03 + 0.05 * lt_), rot=1)
            stake(im, t)
            if t >= t_bp:
                _gtag(im, [(B['price'], 150, BF, WHITE), (B['size'], 100, SB, (206, 240, 232))], 770, 1130, CB,
                      rot=_swing(t, t_bp, 6), scale=1 + 0.5 * (1 - P(t, t_bp, 0.2)), string_to=(560, 660))
            else:
                _gtag(im, [(B['brand'], 110, SB, WHITE)], 770, 1130, CB, rot=4, string_to=(560, 660))

    def act_q(im, t):                                     # both tags flip to the question
        lt_ = t - s_q
        for j, ln in enumerate(spec['q_head']):
            slam(im, ln, W / 2, 120 + 125 * j, fit(ln, 110, 1000, SB), WHITE if j == 0 else AMBER, t, s_q + 0.08 * j, SB)
        for k, pr in enumerate((A, B)):
            cx = 290 + 520 * k
            place(im, pr['slug'], cx, 760, (fh(A['slug'], 500, 560) if k == 0 else fh(B['slug'], 380, 720)) * (1 + 0.04 * lt_), rot=(-3 if k == 0 else 3))
            tt = t_qw + 0.14 * k; fl = abs(math.cos(math.pi * P(t, tt - 0.2, 0.4))) if t >= tt - 0.2 else 1
            lab = [(pr['brand'], 92, SB, WHITE)] if t < tt else [('?', 180, BF, WHITE)]
            _gtag(im, lab, cx, 1290, CA if k == 0 else CB, rot=_swing(t, tt, 4 * (1 if k else -1), 8), scale=max(0.05, fl), string_to=(cx, 1120))

    def act_a(im, t):                                     # A's label as a barcode, the gold line
        lt_ = t - s_a
        text(im, f"{A['brand']}'S LABEL", W / 2, 120, fit(f"{A['brand']}'S LABEL", 100, 1000, SB), WHITE, SB)
        text(im, f"{A['total']} INGREDIENTS", W / 2, 230, 92, DIM, SB)
        place(im, A['slug'], W / 2, 560, fh(A['slug'], 640, 420) * (1 + 0.04 * lt_))
        hot = t >= t_fa
        lit = {A['line']: (GOLD, P(t, t_fa, 0.3))} if hot else {}
        _barcode(im, 60, 830, 960, 200, A['total'], t, s_a - 0.15, s_a + 0.6, lit)
        if hot:
            cw = 960 / A['total']; x = 60 + (A['line'] - 0.5) * cw
            ImageDraw.Draw(im).line([(x, 800), (x, 1080)], fill=GOLD + (255,), width=4)
            slam(im, FA['name'], W / 2, 1180, 190, GOLD, t, t_fa)
            for j in range(5):
                ph = (t - t_fa) * 3 + j * 1.3; r = 26 + 16 * math.sin(ph)
                _sparkle(im, W / 2 + 330 * math.cos(j * 1.25 + 0.4), 520 + 210 * math.sin(j * 1.9), r, P(t, t_fa + 0.05 * j, 0.2))
        if t >= t_fan: _pill(im, f"No. {A['line']} OF {A['total']}", W / 2, 1360, 92, AMBER_D, a=P(t, t_fan, 0.15))

    def act_b(im, t):
        lt_ = t - s_bf
        text(im, f"{B['brand']}'S LABEL", W / 2, 120, fit(f"{B['brand']}'S LABEL", 100, 1000, SB), WHITE, SB)
        text(im, f"{B['total']} INGREDIENTS", W / 2, 230, 92, DIM, SB, a=P(t, s_bf + 0.3, 0.2))
        place(im, B['slug'], 200, 640, fh(B['slug'], 300, 640) * (1 + 0.04 * lt_), rot=-2)
        hot = t >= t_fb
        lit = {ln: (CB, P(t, t_fb, 0.3)) for ln in B['lines']} if hot else {}
        _barcode(im, 400, 520, 620, 200, B['total'], t, s_bf + 0.1, s_bf + 0.6, lit)
        if hot:
            cw = 620 / B['total']; dd = ImageDraw.Draw(im)
            xa, xb = 400 + (min(B['lines']) - 1) * cw - 8, 400 + max(B['lines']) * cw + 8
            dd.rectangle((xa, 340, xb, 732), outline=WHITE + (int(255 * P(t, t_fb, 0.25)),), width=6)
            slam(im, str(len(B['lines'])), 710, 880, 260, (120, 214, 196), t, t_fb)
            rise(im, FB['name'], 710, 1060, fit(FB['name'], 110, 640, BF), WHITE, t, t_fb + 0.15)
            rise(im, FB['label'], 710, 1190, fit(FB['label'], 100, 640, SB), (150, 226, 212), t, t_fb + 0.3, SB)
            rise(im, FB.get('sub', ''), W / 2, 1350, fit(FB.get('sub', ''), 100, 1000, SB), DIM, t, t_fb + 0.45, SB)

    def act_turn(im, t):
        lt_ = t - s_t
        kk = TU['kicker']; slam(im, kk, W / 2, 115, fit(kk, 110, 1000, SB), WHITE, t, s_t, SB)
        place(im, A['slug'], 330, 560, fh(A['slug'], 560, 420) * (1 + 0.03 * lt_), rot=-2)
        if t < t_zero:
            _gtag(im, [('?', 200, BF, WHITE)], 800, 560, CA, rot=_swing(t, s_t, 6, 6), string_to=(560, 470))
        else:
            _gtag(im, [(TU['big'], 300, BF, WHITE)], 800, 560, CA, rot=_swing(t, t_zero, 6, 12),
                  scale=1 + 0.5 * (1 - P(t, t_zero, 0.2)), string_to=(560, 470))
            rise(im, TU['sub'], W / 2, 880, fit(TU['sub'], 130, 1000, BF), AMBER, t, t_zero + 0.1, BF)
        if t >= t_tally:                                   # 2-row tally: what each label lists
            d = ImageDraw.Draw(im); q = P(t, t_tally, 0.2)
            d.rounded_rectangle((40, 980, W - 40, 1420), radius=28, fill=(30, 32, 34, int(255 * q)), outline=AMBER + (int(255 * q),), width=4)
            for k, pr in enumerate((A, B)):            # column headers = the packs themselves (no small brand text)
                place(im, pr['slug'], 790 + 180 * k, 1060, (fh(A['slug'], 160, 100) if k == 0 else fh(B['slug'], 90, 130)) * (0.6 + 0.4 * q), shadow=False)
            for j, (lab, va, vb) in enumerate(spec['tally']):
                y = 1210 + 135 * j; tt = t_tally + 0.25 * j
                if t < tt: continue
                text(im, lab, 80, y, fit(lab, 96, 590, SB), WHITE, SB, anchor='l', a=P(t, tt, 0.15))
                for k, v in enumerate((va, vb)):
                    win = (v != '0')
                    text(im, v, 790 + 180 * k, y, 120, GOLD if win else (120, 120, 114), BF, scale=1 + 0.3 * (1 - P(t, tt, 0.2)))

    def act_per(im, t):
        text(im, PE.get('title', 'PER OUNCE'), W / 2, 120, 130, WHITE)
        sub = PE.get('sub', ''); text(im, sub, W / 2, 240, fit(sub, 92, 1000, SB), DIM, SB)
        d = ImageDraw.Draw(im); base = 1130; mx = max(A['per'], B['per'])
        for k, (pr, tt, col) in enumerate(((A, t_pa, CA), (B, t_pb, CB))):
            x = 310 + 460 * k; g = ease(clamp((t - (tt - 0.3)) / 0.5)) if t >= tt - 0.3 else 0
            hb = max(16, 600 * pr['per'] / mx * g)
            d.rounded_rectangle((x - 130, base - hb, x + 130, base), radius=24, fill=col + (255,))
            if g >= 1: text(im, pr['per_txt'], x, base - hb - 75, 110, AMBER if k == 0 else WHITE, scale=1 + 0.15 * (1 - P(t, tt + 0.2, 0.25)))
            h = fh(pr['slug'], 260, 250); place(im, pr['slug'], x, base + 30 + h / 2, h, shadow=False)

    def act_ratio(im, t):
        lt_ = t - s_r
        place(im, A['slug'], 290, 1080, fh(A['slug'], 480, 400) * (1 + 0.05 * lt_), rot=-3)
        place(im, B['slug'], 820, 1060, fh(B['slug'], 300, 560) * (1 + 0.05 * lt_), rot=3)
        slam(im, RA['big'], W / 2, 420, 330, GOLD, t, t_rw)
        rise(im, RA['sub'], W / 2, 690, fit(RA['sub'], 110, 1000, SB), WHITE, t, t_rw + 0.15, SB)
        for j in range(4):
            _sparkle(im, 140 + 270 * j, 230 + 420 * (j % 2), 24 + 12 * math.sin((t - t_rw) * 4 + j), P(t, t_rw + 0.1 * j, 0.2))

    def endcard(im, t):
        t0 = t_q; y = 105
        for k, ln in enumerate(spec['question'].split('|')):
            slam(im, ln.strip(), W / 2, y, fit(ln.strip(), 120, 1000), WHITE, t, t0 + 0.05 * k); y += 125
        hl = int(max(0, t - t0 - 0.5) / 0.7) % 2 if t >= t0 + 0.5 else -1
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((30, 310, W - 30, 1250), radius=26, fill=(30, 32, 34, 255), outline=AMBER + (255,), width=4)
        d.line([(70, 780), (W - 70, 780)], fill=(90, 90, 86, 255), width=3)
        for k, (pr, col, fx) in enumerate(((A, CA, spec['end_facts'][0]), (B, CB, spec['end_facts'][1]))):
            y0 = 330 + 450 * k; on = hl == k
            hh = fh(A['slug'], 300, 250) if k == 0 else fh(B['slug'], 200, 330)
            place(im, pr['slug'], 195, y0 + 175, hh * (1 + 0.08 * (1 - P(t, t0, 0.2))) * (1.07 if on else 1.0), rot=(-2 if k == 0 else 2))
            text(im, pr['price'], 370, y0 + 70, 110, (232, 110, 98) if k == 0 else (120, 214, 196), BF, anchor='l', a=P(t, t0 + 0.05, 0.15))
            for j, ln in enumerate([pr['per_txt'] + '/OZ'] + fx):
                c = (AMBER if on else WHITE) if j == 0 else (GOLD if ln[:1] not in '0N' else DIM)
                text(im, ln, 370, y0 + 175 + 98 * j, fit(ln, 92, 660, SB), c, SB, anchor='l', a=P(t, t0 + 0.08 + 0.03 * j, 0.15))
        for k, ln in enumerate(spec.get('caveat_lines', ['Label check only.', "A list isn't an amount."])):
            text(im, ln, W / 2, 1340 + 105 * k, fit(ln, 96, 1000, SB), DIM, SB, a=P(t, t0 + 0.15, 0.15))
        for k, ln in enumerate(spec.get('cta_lines', ['Full cheat sheet:', 'The Weekly Edit (free)'])):
            text(im, ln, W / 2, 1570 + 100 * k, fit(ln, 92, 1000, SB), AMBER, SB, a=P(t, t0 + 0.2, 0.15))

    def f(t):
        im = bg(t, True)
        if t >= loop_t: cold(im, 0.0, 1); footer(im, spec['credit'], True); return im
        if t >= t_q: endcard(im, t)
        elif t >= s_r: act_ratio(im, t)
        elif t >= s_p: act_per(im, t)
        elif t >= s_t: act_turn(im, t)
        elif t >= s_bf: act_b(im, t)
        elif t >= s_a: act_a(im, t)
        elif t >= s_q: act_q(im, t)
        else: cold(im, t)
        _ribbon(im, t, cuts)
        footer(im, spec['credit'], True); return im
    return f


LAYOUTS = {'A': layout_A, 'B': layout_B, 'C': layout_C, 'D': layout_D, 'E': layout_E, 'F': layout_F, 'G': layout_G}
LAYOUTS['H'] = layout_H      # Dec 20: 'gift tag'
LAYOUTS['I'] = lambda spec, tl: __import__('v3_i').layout_I(spec, tl, globals())   # Dec 22: 'hype check' (kit/lib/v3_i.py)
LAYOUTS['J'] = lambda spec, tl: __import__('v3_j').layout_J(spec, tl, globals())   # Dec 25: 'family tree' (kit/lib/v3_j.py)
LAYOUTS['K'] = lambda spec, tl: __import__('v3_k').layout_K(spec, tl, globals())   # Dec 28: 'what $X buys' (kit/lib/v3_k.py)
# V4b real-photo layouts (directive 2026-12-28-v4b): Pexels photo base + Ken Burns, frosted cards, packshot tiles (kit/lib/v4b.py)
LAYOUTS['R1'] = lambda spec, tl: __import__('v3_r1').layout_R1(spec, tl, globals())     # R1 'Want this?' result-first (kit/lib/v3_r1.py)
LAYOUTS['S2B'] = lambda spec, tl: __import__('v3_s2b').layout_S2B(spec, tl, globals())  # S2 label translator, V4b look (kit/lib/v3_s2b.py)
LAYOUTS['S6B'] = lambda spec, tl: __import__('v3_s6b').layout_S6B(spec, tl, globals())  # S6 myth in 20 s, V4b look (kit/lib/v3_s6b.py)
LAYOUTS['S6C'] = lambda spec, tl: __import__('v3_s6c').layout_S6C(spec, tl, globals())  # S6 myth, 28-item gate build (kit/lib/v3_s6c.py)
LAYOUTS['S6E'] = lambda spec, tl: __import__('v3_s6e').layout_S6E(spec, tl, globals())  # S6 myth, vitamin C rebuild Dec 30 (kit/lib/v3_s6e.py)
LAYOUTS['S6F'] = lambda spec, tl: __import__('v3_s6f').layout_S6F(spec, tl, globals())  # S6 myth, SPF 100 vs 50 (Dec 31 2026, kit/lib/v3_s6f.py)
LAYOUTS['S6G'] = lambda spec, tl: __import__('v3_s6g').layout_S6G(spec, tl, globals())  # S6 myth, retinol vs retinal (Dec 31 2026, kit/lib/v3_s6g.py)
LAYOUTS['S6H'] = lambda spec, tl: __import__('v3_s6h').layout_S6H(spec, tl, globals())  # S6 myth 'dose ruler', azelaic 10% vs trial 15-20% (Jan 1 2027, kit/lib/v3_s6h.py)
LAYOUTS['R4'] = lambda spec, tl: __import__('v3_r4').layout_R4(spec, tl, globals())     # R4 'Why it's not working' (kit/lib/v3_r4.py)
LAYOUTS['S3B'] = lambda spec, tl: __import__('v3_s3b').layout_S3B(spec, tl, globals())  # S3 claim court, V4b look (kit/lib/v3_s3b.py)
LAYOUTS['R1C'] = lambda spec, tl: __import__('v3_r1c').layout_R1C(spec, tl, globals())  # R1-3 pores, texture-smoothing wipe (kit/lib/v3_r1c.py)
LAYOUTS['R1V'] = lambda spec, tl: __import__('v3_r1v').layout_R1V(spec, tl, globals())  # R1-2 vitamin C, brightness sweep (kit/lib/v3_r1v.py)
LAYOUTS['DV'] = lambda spec, tl: __import__('v3_dv').layout_DV(spec, tl, globals())     # V4b duel DV-1/2/3 (kit/lib/v3_dv.py)
LAYOUTS['R2'] = lambda spec, tl: __import__('v3_r2').layout_R2(spec, tl, globals())     # R2 'Your goal -> your bottle' (kit/lib/v3_r2.py)
LAYOUTS['R3'] = lambda spec, tl: __import__('v3_r3').layout_R3(spec, tl, globals())     # R3 'Reverse the routine' (kit/lib/v3_r3.py)
LAYOUTS['S7'] = lambda spec, tl: __import__('v3_s7').layout_S7(spec, tl, globals())     # S7 'Launch Decode' (strategist review 2026-12-28 §4, kit/lib/v3_s7.py)
LAYOUTS['S3C'] = lambda spec, tl: __import__('v3_s3c').layout_S3C(spec, tl, globals())   # S3 claim court, 45-65 / GLP-1 (kit/lib/v3_s3c.py)


# ------------------------------------------------------------------ narration timing + captions
def whisper_words(voice, sents):
    from faster_whisper import WhisperModel
    from vshort import snap_words
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', voice, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'])
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    segs, _ = m.transcribe(audio, word_timestamps=True, language="en")
    ws = snap_words([w for s in segs for w in s.words], sents)
    return [(w.start, w.end, w.word.strip()) for w in ws]


def sentence_starts(words, sents, voice=None):
    """Sentence starts: character-proportional estimate snapped to the narration's pauses (silencedetect), then
    refined by a speech-to-text word that matches the sentence's first word nearby (whisper can drop words, so it
    only ever refines)."""
    norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice]).decode())
    err = subprocess.run(["ffmpeg", "-i", voice, "-af", "silencedetect=noise=-38dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    tot = sum(len(x) + 6 for x in sents); t, est = 0.1, []
    for x in sents: est.append(t); t += (dur - 0.3) * (len(x) + 6) / tot
    # sequence-align script tokens with heard tokens: the heard time of each sentence's first token (repeated words safe)
    import difflib
    toks, first_idx = [], []
    for x in sents:
        first_idx.append(len(toks)); toks += [norm(z) for z in x.split() if norm(z)]
    heard = [norm(w[2]) for w in words]
    mapping = {}
    for a_, b_, n_ in difflib.SequenceMatcher(None, toks, heard, autojunk=False).get_matching_blocks():
        for q in range(n_): mapping[a_ + q] = b_ + q
    S = [0.0]
    for i, e in enumerate(est[1:], 1):
        fi = first_idx[i]
        if fi in mapping and words[mapping[fi]][0] > S[-1] + 0.4:
            S.append(words[mapping[fi]][0] - 0.03); continue
        c = min(ends, key=lambda z: abs(z - e)) if ends else e
        v = c - 0.04 if abs(c - e) < 1.6 and c > S[-1] + 0.4 else e
        first = norm(sents[i].split()[0])[:4]
        cand = [w[0] for j, w in enumerate(words) if abs(w[0] - v) < 1.6 and norm(w[2])[:4] == first and
                (j == 0 or words[j - 1][2].strip()[-1:] in '.?!' or w[0] - words[j - 1][1] > 0.3)]   # a real sentence start
        if cand: v = min(cand, key=lambda z: abs(z - v)) - 0.03
        S.append(max(v, S[-1] + 0.4))
    return S


KEEP = []


def pin_cues(cues_, cap_at):
    """move the start of each caption chunk named in cap_at (and the previous chunk's end) to the pinned time, so a
    caption switches on the same frame as the card it belongs to (gate-fix rescue 2026-12-30 §2.1)"""
    for i, c in enumerate(cues_):
        t = cap_at.get(c[2].replace('\u00a0', ' '))
        if t is None: continue
        c[0] = t
        if i: cues_[i - 1][1] = t
    return cues_


def script_cues(caps, S, end_voice, maxlen=16):
    """captions straight from the script's display text (exact spelling, $ and digits), chunked, timed by
    character share inside each sentence"""
    out = []
    for i, cap in enumerate(caps):
        t0 = S[i]; t1 = (S[i + 1] if i + 1 < len(S) else end_voice) - 0.08
        for ph in KEEP: cap = cap.replace(ph, ph.replace(' ', '\u00a0'))
        words, chunks, cur = cap.split(' '), [], []
        for w in words:
            cur.append(w)
            if len(' '.join(cur)) >= maxlen or w[-1:] in ',.?!:': chunks.append(' '.join(cur)); cur = []
        if cur: chunks.append(' '.join(cur))
        tot = sum(len(c) + 2 for c in chunks); t = t0
        for c in chunks:
            d = (t1 - t0) * (len(c) + 2) / tot; out.append([t, t + d, c]); t += d
    return out


CAP = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,80,&H00FCFAF5,&H00FCFAF5,&H00151311,&H00151311,-1,0,0,0,100,100,0,0,3,16,0,2,60,60,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def cues(words):
    out, cur = [], []
    for w in words:
        cur.append(w); txt = ' '.join(x[2] for x in cur)
        if len(txt) >= 15 or txt[-1:] in ',.?!:': out.append([cur[0][0], cur[-1][1], txt]); cur = []
    if cur: out.append([cur[0][0], cur[-1][1], ' '.join(x[2] for x in cur)])
    for i in range(len(out) - 1):
        if out[i + 1][0] - out[i][1] < 0.35: out[i][1] = out[i + 1][0]
    return out


def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def render(spec, voice, out, tail=1.4, words=None, ranges=None):
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice]).decode())
    work = out + '.work'; os.makedirs(work, exist_ok=True)
    if words is None:
        wf = f'{work}/words.json'
        if os.path.exists(wf): words = json.load(open(wf))
        else: words = whisper_words(voice, spec['sents']); json.dump(words, open(wf, 'w'))
    S = spec.get('starts') or sentence_starts(words, spec['sents'], voice)
    json.dump(S, open(f'{work}/starts.json', 'w')); KEEP[:] = spec.get('keep', [])
    tail = spec.get('tail', tail); end = dur + tail
    tl = TL(S, words, end)
    f = LAYOUTS[spec['layout']](spec, tl)
    with open(f'{work}/cap.ass', 'w') as fh:
        cap = CAP.replace('Inter Display,80,', f"Inter Display,{spec.get('cap_size', 80)},")
        if spec.get('cap_margin'): cap = cap.replace(',60,60,300,1', f",60,60,{spec['cap_margin']},1")       # V4b: lower caption band
        if spec.get('cap_back'): cap = cap.replace('&H00151311,&H00151311,-1', f"&H{spec['cap_back']}151311,&H{spec['cap_back']}151311,-1")   # V4b: see-through box
        fh.write(cap + ''.join(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{x}\n" for a, b, x in pin_cues(script_cues(spec['caps'], S, dur) if spec.get('caps') else cues(words), tl.cap_at)
                         if not (spec.get('no_q_caption') and a >= S[-1] - 0.05)))
    sfx.mix(tl.ev, end, f'{work}/sfx.wav')
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{work}/v.mp4"], stdin=subprocess.PIPE)
    keep = None
    if ranges and os.path.exists(f'{work}/v.mp4'):    # partial re-render (lean pipeline 2026-12-30 §1): frames outside `ranges`
        os.replace(f'{work}/v.mp4', f'{work}/v_prev.mp4')   # come from the previous raw render, only the listed scenes are redrawn
        keep = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{work}/v_prev.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n_new = 0
    for i in range(round(end * FPS)):
        t = i / FPS
        old = keep.stdout.read(W * H * 3) if keep else b''
        if keep and len(old) == W * H * 3 and not any(a <= t < b for a, b in ranges):
            p.stdin.write(old); continue
        p.stdin.write(f(t).convert('RGB').tobytes()); n_new += 1
    if keep: keep.stdout.close(); keep.wait(); print(f'partial render: {n_new} of {round(end * FPS)} frames redrawn', file=sys.stderr)
    p.stdin.close(); assert p.wait() == 0
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{work}/v.mp4', '-i', voice, '-i', f'{work}/sfx.wav', '-filter_complex',
                    f"[1:a]apad=pad_dur={tail}[v1];[v1][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11" + (f",volume={spec['post_gain']}dB,alimiter=limit=0.84" if spec.get('post_gain') else "") + "[a];"
                    f"[0:v]ass={work}/cap.ass:fontsdir={FONTS}[v]",
                    '-map', '[v]', '-map', '[a]', '-t', f"{end:.3f}", '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', out + '.tmp.mp4'], check=True)
    os.replace(out + '.tmp.mp4', out)
    json.dump({'starts': S, 'sfx': tl.ev, 'end': end}, open(f'{work}/timeline.json', 'w'))
    return out


def contact_sheet(video, out, cols=4):
    """frames at 0.3 s, 1 s, then every 2 s (directive §4), labelled, in a grid"""
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video]).decode())
    times = [0.3, 1.0] + [x for x in np.arange(2.0, dur - 0.05, 2.0)]
    tw, th = 360, 640; rows = math.ceil(len(times) / cols)
    sheet = Image.new('RGB', (cols * tw, rows * (th + 44)), (30, 30, 30)); d = ImageDraw.Draw(sheet)
    for k, tt in enumerate(times):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', f'{tt:.2f}', '-i', video, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        fr = Image.frombytes('RGB', (W, H), raw[:W * H * 3]).resize((tw, th), Image.LANCZOS)
        x, y = (k % cols) * tw, (k // cols) * (th + 44)
        sheet.paste(fr, (x, y + 44)); d.text((x + 10, y + 8), f"{tt:.1f} s", font=sans(28, 'SemiBold'), fill=(240, 240, 236))
    sheet.save(out, quality=88)
    return out, times


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--spec', required=True); ap.add_argument('--voice', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--range', help='comma list a-b (s): redraw only these spans, reuse the rest of the previous raw render')
    ap.add_argument('--sheet'); ap.add_argument('--frames', help='comma list of seconds: write stills only (no video)')
    a = ap.parse_args(); spec = json.load(open(a.spec))
    if a.frames:
        work = a.out + '.work'; os.makedirs(work, exist_ok=True)
        wf = f'{work}/words.json'
        words = json.load(open(wf)) if os.path.exists(wf) else whisper_words(a.voice, spec['sents'])
        json.dump(words, open(wf, 'w'))
        dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.voice]).decode())
        S = spec.get('starts') or sentence_starts(words, spec['sents'], a.voice); print('starts', [round(x, 2) for x in S], 'dur', dur)
        f = LAYOUTS[spec['layout']](spec, TL(S, words, dur + 1.6))
        for x in a.frames.split(','): f(float(x)).convert('RGB').save(f"{work}/still_{float(x):05.1f}.jpg", quality=85)
        sys.exit()
    rg = [tuple(float(x) for x in r.split('-')) for r in a.range.split(',')] if a.range else None
    print(render(spec, a.voice, a.out, ranges=rg))
    if a.sheet: print(contact_sheet(a.out, a.sheet))
