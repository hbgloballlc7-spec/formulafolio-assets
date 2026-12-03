"""The Formula Folio V3 Short renderer (directive 2026-12-03): the real product is the star.

Real packshots captured from the retailer/brand page (render/products/<slug>/, see capture.py), five layouts
(A VS Duel, B Receipt, C Ingredient X-ray, D Fine-print zoom, E Tier list), kinetic Bodoni/Inter type in the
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
    if a[..., 3].min() < 250:                      # already transparent
        out = im
    else:
        import cv2
        rgb = np.ascontiguousarray(a[..., :3]); h, w = rgb.shape[:2]
        corners = [rgb[2, 2], rgb[2, w - 3], rgb[h - 3, 2], rgb[h - 3, w - 3]]
        if min(int(c.min()) for c in corners) >= 225 and max(int(c.max()) - int(c.min()) for c in corners) < 18:
            mask = np.zeros((h + 2, w + 2), np.uint8)
            for (x, y) in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
                cv2.floodFill(rgb.copy(), mask, (x, y), (0, 0, 0), (3, 3, 3), (3, 3, 3), cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8) | 4)
            bg = mask[1:-1, 1:-1] > 0
            alpha = np.where(bg, 0, 255).astype(np.uint8)
            alpha = cv2.GaussianBlur(cv2.erode(alpha, np.ones((3, 3), np.uint8)), (5, 5), 0)
            a[..., 3] = alpha; out = Image.fromarray(a)
        else:                                       # lifestyle photo: rounded card
            m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=int(im.width * 0.05), fill=255)
            im.putalpha(m); out = im
    bb = out.getbbox(); out = out.crop(bb) if bb else out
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


def sticker(im, s, cx, cy, size, t, t0, bg=OX, fg=WHITE, rot=-7):
    """price tag that slams in: rounded pill, rotated"""
    if t < t0: return
    p = clamp((t - t0) / 0.24); sc = 1.8 - 0.8 * ease_back(p)
    f = bod(size, '700-normal'); w = int(f.getlength(s)) + size; h = int(size * 1.45)
    tag = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
    d.rounded_rectangle((10, 10, w + 10, h + 10), radius=h // 2, fill=bg + (255,))
    d.text((w / 2 + 10, h / 2 + 10), s, font=f, fill=fg + (255,), anchor='mm')
    tag = tag.resize((max(1, int(tag.width * sc)), max(1, int(tag.height * sc))), Image.BILINEAR).rotate(rot, expand=True, resample=Image.BICUBIC)
    if p < 1: tag.putalpha(tag.split()[3].point(lambda v: int(v * min(1, p * 1.6))))
    _paste(im, tag, int(cx - tag.width / 2), int(cy - tag.height / 2))


def stamp(im, s, cx, cy, size, t, t0, color=OX, rot=-6):
    if t < t0: return
    p = clamp((t - t0) / 0.3); sc = 1.9 - 0.9 * ease(p)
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


def brandbar(im, dark):
    text(im, "THE FORMULA FOLIO", W / 2, 70, 30, (200, 196, 186) if dark else MUTED, 'sans:SemiBold')


# ------------------------------------------------------------------ timeline helpers
class TL:
    """sentence starts S, word times, voice end; SFX events collected while building"""
    def __init__(self, S, words, end):
        self.S, self.words, self.end = S, words, end; self.ev = []

    def s(self, i): return self.S[i] if i < len(self.S) else self.end

    def word(self, pat, after=0.0, default=None, before=1e9):
        for w in self.words:
            if after - 0.05 <= w[0] < before and re.search(pat, w[2], re.I): return w[0]
        return default if default is not None else after

    def fx(self, t, kind, g=1.0): self.ev.append((max(0, t), kind, g)); return t


# ============================================================ layout A: VS duel
def layout_A(spec, tl):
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

    def f(t):
        if t < S(1):                                     # ---- cold open: both brands + prices from frame 0, a beat every ~1 s
            im = bg(t, True); z = 1 + 0.05 * t
            tn = tl.word(r'^nivea', 0.3, 1.3, before=S(1))               # when "Nivea" is spoken the camera punches to Nivea
            pn = ease(clamp((t - tn) / 0.3))
            hL = fh(L['slug'], 480, 560) * z * (1 + 0.04 * (1 - P(t, 0, 0.3)))
            hR = fh(R['slug'], 480, 560) * z * (1 + 0.22 * pn)
            place(im, L['slug'], 280 - 40 * pn, 830, hL * (1 - 0.15 * pn), a=1 - 0.35 * pn, rot=2)
            place(im, R['slug'], 800 - 30 * pn, 830, hR, rot=-2)
            text(im, L['brand'], W / 2, 250, fit(L['brand'], 190, 1000), WHITE, scale=1 + 0.06 * (1 - P(t, 0, 0.3)), a=1 - 0.3 * pn)
            sticker(im, L['price'], W / 2, 410, 92, t, -1, OX)
            text(im, R['brand'], W / 2, 1270, fit(R['brand'], 190, 1000), WHITE, scale=(1 + 0.12 * (1 - P(t, tn, 0.3))) if t >= tn else 1)
            sticker(im, R['price'], W / 2, 1420, 92 if t < tn else 104, t, -1 if t < tn else tn, TEAL, rot=6)
            slam(im, 'vs', W / 2, 830, 120, AMBER, t, 0.35, 'bod:600-italic')
            if t > tn + 0.9: stamp(im, spec.get('cold_stamp', 'SAME BASE?'), W / 2, 1110, 76, t, tn + 0.9, AMBER, rot=-5)
            footer(im, spec['credit'], True); return im
        if t < S(3):                                     # ---- hero, one product each
            k = 0 if t < S(2) else 1; P_ = L if k == 0 else R; t0 = S(1) if k == 0 else S(2)
            im = bg(t, False); brandbar(im, False); lt_ = t - t0; side = -1 if k == 0 else 1
            x = W / 2 + side * 700 * (1 - ease(clamp(lt_ / 0.4)))
            place(im, P_['slug'], x, 790, fh(P_['slug'], 860, 680) * (1 + 0.05 * lt_))
            rise(im, P_['name'].upper(), W / 2, 200, fit(P_['name'].upper(), 64, 980, 'sans:SemiBold'), MUTED, t, t0 + 0.1, 'sans:SemiBold')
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
            rise(im, 'PRICE PER OUNCE', W / 2, 240, 64, AMBER, t, t0, 'sans:Bold')
            mx = L['per']
            for k, P_ in enumerate((L, R)):
                y = 560 + k * 420; ts = t0 + 0.25 + 0.35 * k
                place(im, P_['slug'], 150, y, fh(P_['slug'], 230, 230), a=P(t, ts - 0.1, 0.2))
                text(im, P_['brand'], 300, y - 95, 64, WHITE, anchor='l', a=P(t, ts - 0.1, 0.2))
                frac = counter(t, ts, 1.1, 0, P_['per'] / mx); wbar = max(10, 720 * frac)
                ImageDraw.Draw(im).rounded_rectangle((300, y - 30, 300 + wbar, y + 50), radius=36, fill=(OX if k == 0 else TEAL) + (255,))
                text(im, P_['per_fmt'].format(counter(t, ts, 1.1, 0, P_['per'])), 300, y + 130, 96, AMBER, anchor='l', a=P(t, ts, 0.2))
            stamp(im, spec['ratio'], W / 2, 1330, 110, t, t0 + 1.6, AMBER, rot=-5)
            footer(im, spec['credit'], True); return im
        if t < S(8):                                     # ---- flip the jars: ingredient line-up
            t0 = S(4); im = bg(t, False); brandbar(im, False)
            slam(im, 'FLIP THE JARS', W / 2, 190, 96, INK, t, t0)
            place(im, L['slug'], 250, 410, fh(L['slug'], 260, 220) * (1 + 0.04 * math.sin(t * 2))); place(im, R['slug'], 830, 410, fh(R['slug'], 260, 220) * (1 + 0.04 * math.cos(t * 2)))
            d = ImageDraw.Draw(im)
            for k, (lv, rv) in enumerate(rows):
                y = 600 + k * 190; num = f"#{k + 1}"
                same = k > 0
                if t >= min(lt[k], rt[k]) - 0.05: text(im, num, W / 2, y, 52, MUTED, 'sans:Bold', a=P(t, min(lt[k], rt[k])))
                for side, v, ts in ((-1, lv, lt[k]), (1, rv, rt[k])):
                    if t < ts: continue
                    sz = fit(v, 68, 400, 'sans:Bold'); cx = W / 2 + side * 290
                    x = cx + side * 300 * (1 - ease(clamp((t - ts) / 0.25)))
                    hl = same and t >= S(7)
                    if hl: d.rounded_rectangle((cx - 230, y - 58, cx + 230, y + 58), radius=20, fill=AMBER + (90,))
                    text(im, v, x, y, sz, OX if not same else INK, 'sans:Bold', a=P(t, ts, 0.2))
                if same and t >= S(7):
                    p = clamp((t - S(7) - 0.1 * k) / 0.3)
                    if p > 0: text(im, '=', W / 2, y + 2, 84, AMBER_D, 'bod:700-normal', a=p, scale=1.4 - 0.4 * p)
            if t >= S(7): stamp(im, spec['same_stamp'], W / 2, 1380, 92, t, S(7) + 0.1, OX, rot=-4)
            footer(im, spec['credit'], False); return im
        if t < S(9):                                     # ---- what the money buys
            t0 = S(8); im = bg(t, True); brandbar(im, True)
            place(im, L['slug'], W / 2, 800, fh(L['slug'], 900, 760) * (1 + 0.08 * (t - t0)))
            rise(im, spec['buys_kicker'], W / 2, 260, 72, AMBER, t, t0, 'sans:Bold')
            sticker(im, spec['buys'], W / 2, 1330, 92, t, t0 + 0.8, OX, rot=-4)
            footer(im, spec['credit'], True); return im
        t0 = S(9); im = bg(t, False); brandbar(im, False)        # ---- question
        place(im, L['slug'], 290, 1080 + 10 * math.sin(t * 3), fh(L['slug'], 440, 430)); place(im, R['slug'], 800, 1080 + 10 * math.cos(t * 3), fh(R['slug'], 440, 430))
        words = spec['question'].split(); n = len(words)
        lines = _wrap_words(words, 118, 960)
        y = 280; i = 0
        for ln in lines:
            text(im, ' '.join(ln), W / 2, y, 118, INK, a=min(1, max(0, (t - t0 - 0.12 * i) / 0.2))) ; y += 140; i += len(ln)
        rise(im, 'Tell me in the comments ↓', W / 2, 1380, 76, OX, t, t0 + 1.0, 'sans:Bold')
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
    S = tl.s; end = tl.end; hero = spec['hero']
    items = []                                      # (time, kind, label, value)
    for it in spec['lines']:
        at = it.get('word') and tl.word(it['word'], S(it['s']), S(it['s']) + it.get('dt', 0.6), before=S(it['s'] + 1)) or (S(it['s']) + it.get('dt', 0.2))
        items.append(dict(it, at=at))
    tl.fx(0.0, 'slam', 0.9)
    for it in items: tl.fx(it['at'], 'print', 0.9)
    for it in items:
        if it.get('ring'): tl.fx(it['at'] + 0.35, 'pop', 0.7)
    tl.fx(S(4) - 0.05, 'whoosh'); tl.fx(S(4) + 1.0, 'slam', 0.7)
    tl.fx(S(len(tl.S) - 1) + 1.1, 'slam', 0.9); tl.fx(end - 0.2, 'ding', 0.6)
    LH = 92; TOP = 470
    side = spec.get('side')
    cold_end = min(tl.word(r'receipt', 0.5, S(1)) + 0.5, S(1))
    tl.fx(cold_end, 'whoosh')

    def f(t):
        if t < cold_end:                            # ---- cold open: both real products fill the frame
            im = bg(t, True); z = 1 + 0.04 * t; cs = spec['cold_side']
            place(im, hero['slug'], 360, 920, 880 * z * (1 + 0.05 * (1 - P(t, 0, 0.3))))
            place(im, cs['slug'], 820, 1010, 560 * z, rot=-4)
            text(im, hero['brand'], W / 2, 170, fit(hero['brand'], 150, 1000), WHITE)
            sticker(im, hero['price'], 360, 330, 104, t, -1, OX, rot=-6)
            text(im, cs['brand'], 820, 600, 66, WHITE, 'sans:Bold')
            sticker(im, cs['price'], 820, 700, 84, t, -1, TEAL, rot=6)
            if t > cold_end - 1.0: rise(im, 'THE RECEIPT', W / 2, 1400, 110, AMBER, t, cold_end - 1.0)
            footer(im, spec['credit'], True); return im
        im = bg(t, True)
        # header band: brand + small product
        text(im, hero['brand'] + ' · ' + hero['short'], W / 2, 90, fit(hero['brand'] + ' · ' + hero['short'], 64, 1000), WHITE)
        place(im, hero['slug'], 960, 300, 330 + 8 * math.sin(t * 2.2), shadow=False)
        text(im, 'THE RECEIPT', 80, 250, 76, AMBER, 'sans:Bold', anchor='l', a=1)
        text(im, spec['receipt_sub'], 80, 330, 32, (190, 186, 176), 'sans:Medium', anchor='l')
        # receipt paper grows as lines print; scrolls once it would pass the caption zone
        shown = [it for it in items if t >= it['at']]
        n = len(shown); paper_h = 40 + n * LH + 40
        last = shown[-1]['at'] if shown else t; feed = ease(clamp((t - last) / 0.25))
        cur_h = max(60, paper_h - LH * (1 - feed)) if shown else 60
        max_h = CAP_TOP - 40 - TOP
        scroll = max(0, cur_h - max_h)
        x0, x1 = 70, W - 70
        paper = Image.new('RGBA', (x1 - x0, int(min(cur_h, max_h)) + 30), (0, 0, 0, 0)); pd = ImageDraw.Draw(paper)
        ph_ = paper.height - 30
        pd.rectangle((0, 0, paper.width, ph_), fill=PAPERW + (255,))
        for xx in range(0, paper.width, 30): pd.polygon([(xx, ph_), (xx + 15, ph_ + 18), (xx + 30, ph_)], fill=PAPERW + (255,))
        for k, it in enumerate(shown):
            y = 40 + k * LH + LH / 2 - scroll
            if y < -LH or y > ph_ + LH: continue
            col = OX if it.get('hl') else INK
            if it.get('rule'): pd.line((30, y, paper.width - 30, y), fill=RULE + (255,), width=4); continue
            if it.get('hl_bg'): pd.rounded_rectangle((16, y - 42, paper.width - 16, y + 42), radius=14, fill=AMBER + (90,))
            size = it.get('size', 64)
            la = feed if k == n - 1 else 1.0
            text(paper, it['label'], 34, y, size, col, 'sans:Bold' if it.get('bold') else 'sans:SemiBold', anchor='l', a=la)
            if it.get('value'): text(paper, it['value'], paper.width - 34, y, size, col, 'sans:Bold', anchor='r', a=la)
            if it.get('ring'):
                lw = sans(size, 'SemiBold').getlength(it['label'])
                ring(paper, (34, y - 36, 34 + lw, y + 36), t, it['at'] + 0.35, OX, 9)
        _paste(im, paper, x0, TOP)
        # printer slot
        ImageDraw.Draw(im).rounded_rectangle((50, TOP - 26, W - 50, TOP + 8), radius=12, fill=(48, 50, 52, 255))
        # side product (e.g. The Ordinary squalane) slides in during its sentence
        if side and S(side['s']) <= t < S(side['s'] + 1):     # the cheaper real product slides up under the receipt
            ts = S(side['s']); p = ease(clamp((t - ts) / 0.35)); y0 = 118; xo = 1100 * (1 - p)
            ImageDraw.Draw(im).rounded_rectangle((50 + xo, y0, W - 50 + xo, y0 + 330), radius=28, fill=(40, 43, 46, 255))
            place(im, side['slug'], 190 + xo, y0 + 165, fh(side['slug'], 200, 300), shadow=False)
            text(im, side['brand'], 340 + xo, y0 + 80, 64, WHITE, 'sans:Bold', anchor='l')
            text(im, side['what'], 340 + xo, y0 + 160, 50, (200, 196, 186), 'sans:SemiBold', anchor='l')
            sticker(im, side['price'], 700 + xo, y0 + 255, 76, t, ts + 0.9, TEAL, rot=-5)
        qt = S(len(tl.S) - 1) + 1.1
        if t >= qt:                                  # final question card over the receipt
            a = P(t, qt, 0.3)
            ov = Image.new('RGBA', im.size, INK + (int(240 * a),)); im.alpha_composite(ov)
            y = 330
            for k, ln in enumerate(_wrap_words(spec['question'].split(), 116, 980)):
                slam(im, ' '.join(ln), W / 2, y, 116, WHITE, t, qt + 0.12 * k); y += 140
            place(im, hero['slug'], 330, 960, 620 * a); place(im, side['slug'] if side else hero['slug'], 760, 1050, 420 * a)
            sticker(im, hero['price'], 330, 1300, 96, t, qt + 0.3, OX, rot=-5)
            rise(im, 'Tell me below ↓', 760, 1340, 72, AMBER, t, qt + 0.8, 'sans:Bold')
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout C: ingredient X-ray
def layout_C(spec, tl):
    S = tl.s; end = tl.end; L, R = dict(spec['left']), dict(spec['right'])
    L['hit_t'] = tl.word(r'^10\b|^ten', S(3), S(3) + 1.0, before=S(4)); R['hit_t'] = tl.word(r'^4\b|^four', S(4) + 1.5, S(4) + 3.0, before=S(5))
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.35, 'pop', 0.7); tl.fx(S(1) + 0.2, 'whoosh', 1.0)
    tl.fx(S(2) - 0.05, 'whoosh')
    for k in range(L['hit'] - 1): tl.fx(S(2) + (S(3) - S(2)) * 0.9 * k / (L['hit'] - 1), 'tick', 0.7)
    tl.fx(S(4) - 0.05, 'whoosh')
    for k in range(R['hit'] - 1): tl.fx(S(4) + 0.3 + 0.45 * k, 'tick', 0.7)
    tl.fx(R['hit_t'] + 0.5, 'slam', 0.9); tl.fx(L['hit_t'] + 0.5, 'slam', 0.9)
    tl.fx(S(5) - 0.05, 'whoosh'); tl.fx(S(5) + 0.4, 'pop'); tl.fx(S(5) + 0.9, 'pop')
    tl.fx(S(6) - 0.05, 'whoosh'); tl.fx(S(7) - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)

    def ilist(im, t, P_, t0, t1, side_x, title_col):
        """numbered real ingredient list, rows reveal in sync, the first active highlighted + circled"""
        items = P_['ingredients'][:P_['hit'] + 2]; n = P_['hit']
        place(im, P_['slug'], 900 if side_x < 500 else 180, 330, 360, shadow=False)
        text(im, P_['brand'].upper(), 80 if side_x < 500 else W - 80, 250, 60, title_col, 'sans:Bold', anchor='l' if side_x < 500 else 'r')
        text(im, P_['name'], 80 if side_x < 500 else W - 80, 320, 40, MUTED, 'sans:Medium', anchor='l' if side_x < 500 else 'r')
        rowh = min(96, (CAP_TOP - 520) // len(items)); y0 = 520 + rowh / 2
        hit_t = P_['hit_t']
        for k, ing in enumerate(items):
            if k < n - 1: ts = t0 + 0.2 + (hit_t - 0.5 - t0 - 0.2) * k / max(1, n - 2)
            elif k == n - 1: ts = hit_t
            else: ts = hit_t + 0.6 + 0.3 * (k - n)
            if t < ts: continue
            y = y0 + k * rowh; a = P(t, ts, 0.2); x = 120 + 60 * (1 - a)
            is_hit = k == n - 1; is_after = k >= n
            col = OX if is_hit else (INK if not is_after else (120, 116, 108))
            text(im, f"{k + 1}", x + 40, y, 52, MUTED if not is_hit else OX, 'sans:Bold', a=a, anchor='r')
            nm = P_.get('short', {}).get(str(k + 1), ing)
            sz = fit(nm, 64 if not is_hit else 70, 860, 'sans:Bold' if is_hit else 'sans:SemiBold')
            if is_hit: marker(im, (x + 70, y - 44, x + 80 + sans(sz, 'Bold').getlength(nm), y + 44), t, ts, AMBER, 0.35, 140)
            text(im, nm, x + 70, y, sz, col, 'sans:Bold' if is_hit else 'sans:SemiBold', a=a, anchor='l')
            if is_hit:
                ring(im, (x - 20, y - 50, x + 70, y + 50), t, ts + 0.25, OX, 10)
                stamp(im, f"#{n}", 860, y - 10, 120, t, ts + 0.5, OX, rot=-8)

    def f(t):
        if t < S(1):                                         # ---- cold open
            im = bg(t, True); z = 1 + 0.05 * t
            place(im, L['slug'], 300, 820, 620 * z, rot=0)
            place(im, R['slug'], 800, 840, 640 * z, rot=-3)
            text(im, L['brand'].upper(), W / 2, 200, fit(L['brand'].upper(), 130, 1000), WHITE, scale=1 + 0.06 * (1 - P(t, 0, 0.3)))
            sticker(im, L['price'], 280, 350, 84, t, -1, OX, rot=-6)
            text(im, R['brand'].upper(), W / 2, 1290, fit(R['brand'].upper(), 130, 1000), WHITE, scale=1 + 0.06 * (1 - P(t, 0, 0.3)))
            sticker(im, R['price'], 800, 1430, 84, t, -1, TEAL, rot=6)
            slam(im, 'vs', W / 2, 820, 120, AMBER, t, 0.35, 'bod:600-italic')
            footer(im, spec['credit'], True); return im
        if t < S(2):                                         # ---- x-ray sweep
            t0 = S(1); im = bg(t, True); brandbar(im, True)
            place(im, L['slug'], 300, 780, 620); place(im, R['slug'], 790, 800, 640)
            p = clamp((t - t0 - 0.2) / 1.2); x = -60 + (W + 120) * ease(p)
            ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            if x > 0: d.rectangle((0, 300, x, 1300), fill=(20, 60, 70, 120))
            d.rectangle((x - 6, 300, x + 6, 1300), fill=AMBER + (255,))
            im.alpha_composite(ov)
            slam(im, 'X-RAY THE LABELS', W / 2, 200, 100, AMBER, t, t0)
            text(im, 'PEPTIDES?', W / 2, 1380, 110, WHITE, a=P(t, t0 + 0.6))
            footer(im, spec['credit'], True); return im
        if t < S(4):                                         # ---- left list
            im = bg(t, False); brandbar(im, False); ilist(im, t, L, S(2), S(3), 0, INK)
            footer(im, spec['credit'], False); return im
        if t < S(5):                                         # ---- right list
            im = bg(t, False); brandbar(im, False); ilist(im, t, R, S(4), S(4) + 1.2, 1000, INK)
            footer(im, spec['credit'], False); return im
        if t < S(6):                                         # ---- shared peptides
            t0 = S(5); im = bg(t, True); brandbar(im, True)
            slam(im, 'SHARED', W / 2, 200, 120, AMBER, t, t0)
            place(im, L['slug'], 230, 470, 300); place(im, R['slug'], 850, 470, 320)
            d = ImageDraw.Draw(im)
            for k, sh in enumerate(spec['shared']):
                ts = t0 + 0.3 + 0.5 * k; y = 860 + k * 300
                if t < ts - 0.2: continue
                a = P(t, ts - 0.2, 0.25)
                text(im, f"#{sh['l']}", 150, y, 96, OX, a=a); text(im, f"#{sh['r']}", 930, y, 96, TEAL, a=a)
                p = ease(clamp((t - ts) / 0.4))
                d.line((240, y, 240 + (600) * p, y), fill=AMBER + (255,), width=8)
                text(im, sh['name'], W / 2, y - 80, fit(sh['name'], 68, 640, 'sans:Bold'), WHITE, 'sans:Bold', a=a)
            footer(im, spec['credit'], True); return im
        if t < S(7):                                         # ---- cream vs serum, per ml
            t0 = S(6); im = bg(t, False); brandbar(im, False)
            for k, P_ in enumerate((L, R)):
                cx = 290 + k * 500; ts = t0 + 0.2 + 0.3 * k
                place(im, P_['slug'], cx, 640 + 10 * math.sin(t * 2 + k), 640)
                rise(im, P_['form'], cx, 1060, 96, INK, t, ts)
                text(im, P_['per_fmt'].format(counter(t, ts, 1.0, 0, P_['per'])), cx, 1190, 80, OX if k == 0 else TEAL, 'sans:Bold', a=P(t, ts))
            slam(im, 'NOT A STRAIGHT SWAP', W / 2, 220, 84, INK, t, t0 + 0.3)
            footer(im, spec['credit'], False); return im
        t0 = S(7); im = bg(t, True); brandbar(im, True)             # ---- question
        place(im, L['slug'], 300, 1050, 500); place(im, R['slug'], 800, 1060, 500)
        y = 300
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 112, 980)):
            slam(im, ' '.join(ln), W / 2, y, 112, WHITE, t, t0 + 0.15 * k); y += 132
        rise(im, 'Tell me below ↓', W / 2, 1400, 76, AMBER, t, t0 + 1.2, 'sans:Bold')
        footer(im, spec['credit'], True); return im
    return f

# ============================================================ layout D: fine-print zoom
def layout_D(spec, tl):
    """The real retailer listing screenshot; the camera pushes in on the claim, a circle draws round it, then on to
    the footnote/asterisk (underline), then the reveal. spec.shots: [{s, box:[x0,y0,x1,y1] in listing px, mark:
    ring|underline, label}], spec.reveal: {s, lines:[...]}; spec.cold: {slugs:[..], brands:[..], claim}"""
    S = tl.s; end = tl.end; cold = spec['cold']; slug = spec['listing']
    shots = spec['shots']; rv = spec['reveal']
    src = Image.open(os.path.join(PRODUCTS, slug, 'listing.png')).convert('RGB')
    tl.fx(0.0, 'slam', 0.9); tl.fx(0.4, 'pop', 0.6)
    for sh in shots: tl.fx(S(sh['s']) - 0.05, 'whoosh'); tl.fx(S(sh['s']) + 0.75, 'pop', 0.8)
    tl.fx(S(rv['s']) - 0.05, 'whoosh'); tl.fx(S(rv['s']) + 0.3, 'slam', 0.8)
    for k in range(1, len(rv['lines'])): tl.fx(S(rv['s']) + 0.3 + 0.6 * k, 'tick', 0.7)
    tl.fx(S(spec['q_s']) - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)
    full = (0, 0, src.width, src.height)

    def cam(box, aspect=W / 1300):
        """box -> crop rect with the frame's aspect (1080 x 1300 window), padded"""
        x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        w = max(x1 - x0, (y1 - y0) * aspect) * 1.5; h = w / aspect
        return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

    def lerp(a, b, p): return tuple(a[i] + (b[i] - a[i]) * p for i in range(4))

    def view(t):
        cur = cam(full); prev_t = 0
        for sh in shots:
            ts = S(sh['s'])
            if t < ts: break
            nxt = cam(tuple(sh['box'])); p = ease(clamp((t - ts) / 0.7))
            cur = lerp(cur, nxt, p) if p < 1 else nxt
            # slow continued push after landing
            if p >= 1:
                k = 1 - 0.04 * min(2.5, t - ts - 0.7); cx, cy = (cur[0] + cur[2]) / 2, (cur[1] + cur[3]) / 2
                w, h = (cur[2] - cur[0]) * k, (cur[3] - cur[1]) * k; cur = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        return cur

    def f(t):
        if t < S(1):                                               # ---- cold open: products + claim
            im = bg(t, True); n = len(cold['slugs']); z = 1 + 0.04 * t
            for k, sl in enumerate(cold['slugs']):
                cx = W / 2 if n == 1 else 250 + k * (580 / max(1, n - 1))
                place(im, sl, cx, 820, fh(sl, 900 / n + 80, 620) * z)
            text(im, cold['brands'], W / 2, 200, fit(cold['brands'], 150, 1000), WHITE)
            for k, ln in enumerate(_wrap_words(cold['claim'].split(), 100, 980)):
                slam(im, ' '.join(ln), W / 2, 1260 + k * 118, 100, AMBER, t, 0.0 + 0.1 * k)
            footer(im, spec['credit'], True); return im
        if t < S(rv['s']):                                         # ---- the listing, camera moves
            im = bg(t, True)
            v = view(t); x0, y0, x1, y1 = v
            crop = src.crop((int(x0), int(y0), int(x1), int(y1))).resize((W, 1300), Image.BILINEAR)
            im.paste(crop, (0, 140))
            ImageDraw.Draw(im).rectangle((0, 140, W, 150), fill=AMBER + (255,))
            sx, sy = W / (x1 - x0), 1300 / (y1 - y0)
            for sh in shots:
                ts = S(sh['s']) + 0.7
                if t < ts: continue
                bx0, by0, bx1, by1 = sh['box']
                r = ((bx0 - x0) * sx, (by0 - y0) * sy + 140, (bx1 - x0) * sx, (by1 - y0) * sy + 140)
                if sh.get('mark', 'ring') == 'ring': ring(im, r, t, ts, OX, 11)
                else:
                    p = ease(clamp((t - ts) / 0.4)); ImageDraw.Draw(im).line((r[0], r[3] + 8, r[0] + (r[2] - r[0]) * p, r[3] + 8), fill=OX + (255,), width=12)
                if sh.get('label') and t >= ts + 0.3: sticker(im, sh['label'], W / 2, 1360, 70, t, ts + 0.3, OX, rot=-4)
            text(im, spec['listing_name'], W / 2, 80, 44, (220, 216, 206), 'sans:SemiBold')
            footer(im, spec['credit'], True); return im
        if t < S(spec['q_s']):                                     # ---- reveal
            t0 = S(rv['s']); im = bg(t, False); brandbar(im, False)
            slam(im, rv.get('title', 'TRANSLATION'), W / 2, 220, 100, OX, t, t0)
            y = 420
            for k, ln in enumerate(rv['lines']):
                ts = t0 + 0.3 + 0.6 * k
                for j, sub in enumerate(_wrap_words(ln.split(), 84, 940)):
                    rise(im, ' '.join(sub), W / 2, y, 84, INK, t, ts); y += 100
                y += 40
            footer(im, spec['credit'], False); return im
        t0 = S(spec['q_s']); im = bg(t, True); brandbar(im, True)        # ---- question
        n = len(cold['slugs'])
        for k, sl in enumerate(cold['slugs']):
            cx = W / 2 if n == 1 else 250 + k * (580 / max(1, n - 1))
            place(im, sl, cx, 1050, fh(sl, 800 / n + 60, 480))
        y = 300
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 112, 980)):
            slam(im, ' '.join(ln), W / 2, y, 112, WHITE, t, t0 + 0.15 * k); y += 132
        rise(im, 'Tell me below ↓', W / 2, 1400, 76, AMBER, t, t0 + 1.0, 'sans:Bold')
        footer(im, spec['credit'], True); return im
    return f


# ============================================================ layout E: tier list
TIERS = [('PAY FOR IT', TEAL), ('DEPENDS', AMBER_D), ('SKIP', OX)]


def layout_E(spec, tl):
    """4-6 real packshots drop into tiers. spec.items: [{slug, brand, price, tier: 0|1|2, s, word?}]"""
    S = tl.s; end = tl.end; items = []
    for it in spec['items']:
        at = tl.word(it['word'], S(it['s'])) if it.get('word') else S(it['s']) + it.get('dt', 0.2)
        items.append(dict(it, at=at))
    tl.fx(0.0, 'slam', 0.9)
    for it in items: tl.fx(it['at'], 'whoosh', 0.7); tl.fx(it['at'] + 0.35, 'slam', 0.8)
    tl.fx(S(spec['q_s']) - 0.05, 'whoosh'); tl.fx(end - 0.2, 'ding', 0.6)
    cold = spec['cold']; TOP, TH = 330, 370

    def f(t):
        if t < S(1):                                               # ---- cold open: all products fill the frame
            im = bg(t, True); sl = [i['slug'] for i in spec['items']]; n = len(sl); z = 1 + 0.04 * t
            cols = min(3, n); rows = math.ceil(n / cols)
            for k, s_ in enumerate(sl):
                r, c = divmod(k, cols); cx = (c + 0.5) * W / cols; cy = 560 + r * 520
                place(im, s_, cx, cy, fh(s_, W / cols - 40, 460) * z, rot=(k % 2 * 2 - 1) * 3)
            text(im, cold['title'], W / 2, 190, fit(cold['title'], 130, 1000), WHITE)
            slam(im, cold['sub'], W / 2, 1380, 84, AMBER, t, 0.1, 'sans:Bold')
            footer(im, spec['credit'], True); return im
        if t < S(spec['q_s']):
            im = bg(t, False); brandbar(im, False)
            text(im, spec['header'], W / 2, 200, fit(spec['header'], 84, 1000), INK)
            d = ImageDraw.Draw(im)
            for k, (lab, col) in enumerate(TIERS):
                y0 = TOP + k * (TH + 20)
                d.rounded_rectangle((40, y0, W - 40, y0 + TH), radius=24, fill=col + (40,), outline=col + (255,), width=4)
                d.rounded_rectangle((40, y0, 250, y0 + TH), radius=24, fill=col + (255,))
                for j, word in enumerate(lab.split()):
                    text(im, word, 145, y0 + TH / 2 + (j - (len(lab.split()) - 1) / 2) * 62, 50, WHITE, 'sans:Bold')
            slots = {0: 0, 1: 0, 2: 0}
            for it in items:
                if t < it['at']: continue
                k = it['tier']; j = slots[k]; slots[k] += 1
                y0 = TOP + k * (TH + 20); cx = 380 + j * 230; cy = y0 + TH / 2 - 30
                p = clamp((t - it['at']) / 0.35); yy = cy - 700 * (1 - ease_back(p, 1.2))
                place(im, it['slug'], cx, yy, fh(it['slug'], 200, 250), a=min(1, p * 2))
                if p >= 1: text(im, it['price'], cx, cy + 160, 52, INK, 'sans:Bold', a=P(t, it['at'] + 0.35, 0.2))
            footer(im, spec['credit'], False); return im
        t0 = S(spec['q_s']); im = bg(t, True); brandbar(im, True)
        y = 330
        for k, ln in enumerate(_wrap_words(spec['question'].split(), 112, 980)):
            slam(im, ' '.join(ln), W / 2, y, 112, WHITE, t, t0 + 0.15 * k); y += 132
        sl = [i['slug'] for i in spec['items']]; n = len(sl)
        for k, s_ in enumerate(sl): place(im, s_, (k + 0.5) * W / n, 1050 + 12 * math.sin(t * 3 + k), fh(s_, W / n - 20, 380))
        rise(im, 'Tell me below ↓', W / 2, 1400, 76, AMBER, t, t0 + 1.0, 'sans:Bold')
        footer(im, spec['credit'], True); return im
    return f


LAYOUTS = {'A': layout_A, 'B': layout_B, 'C': layout_C, 'D': layout_D, 'E': layout_E}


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
    S = [0.0]
    for i, e in enumerate(est[1:], 1):
        c = min(ends, key=lambda z: abs(z - e)) if ends else e
        v = c - 0.04 if abs(c - e) < 1.6 and c > S[-1] + 0.4 else e
        first = norm(sents[i].split()[0])[:4]
        cand = [w[0] for w in words if abs(w[0] - v) < 1.6 and norm(w[2])[:4] == first]
        if cand: v = min(cand, key=lambda z: abs(z - v)) - 0.03
        S.append(max(v, S[-1] + 0.4))
    return S


KEEP = []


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


def render(spec, voice, out, tail=1.4, words=None):
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice]).decode())
    work = out + '.work'; os.makedirs(work, exist_ok=True)
    if words is None:
        wf = f'{work}/words.json'
        if os.path.exists(wf): words = json.load(open(wf))
        else: words = whisper_words(voice, spec['sents']); json.dump(words, open(wf, 'w'))
    S = spec.get('starts') or sentence_starts(words, spec['sents'], voice)
    json.dump(S, open(f'{work}/starts.json', 'w')); KEEP[:] = spec.get('keep', [])
    end = dur + tail
    tl = TL(S, words, end)
    f = LAYOUTS[spec['layout']](spec, tl)
    with open(f'{work}/cap.ass', 'w') as fh:
        fh.write(CAP + ''.join(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{x}\n" for a, b, x in (script_cues(spec['caps'], S, dur) if spec.get('caps') else cues(words))))
    sfx.mix(tl.ev, end, f'{work}/sfx.wav')
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{work}/v.mp4"], stdin=subprocess.PIPE)
    for i in range(round(end * FPS)):
        p.stdin.write(f(i / FPS).convert('RGB').tobytes())
    p.stdin.close(); assert p.wait() == 0
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{work}/v.mp4', '-i', voice, '-i', f'{work}/sfx.wav', '-filter_complex',
                    f"[1:a]apad=pad_dur={tail}[v1];[v1][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a];"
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
    print(render(spec, a.voice, a.out))
    if a.sheet: print(contact_sheet(a.out, a.sheet))
