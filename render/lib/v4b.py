"""V4b real-photo aesthetic (directive 2026-12-28-v4b-real-photo-aesthetic.md): shared scene kit for the V4b layouts.

Every scene sits on a REAL licensed stock photo (Pexels, logged in status/photo-credits.md), full-bleed 1080x1920,
graded warm with a cream lift in the shadows, with a slow Ken Burns push/pan (3-6 %). The science goes ON the photo:
callout lines that draw on, a soft highlight ring that follows the area, a depth slice; evidence chips, cite chips and
the dose gauge are frosted-glass cards (blurred photo behind, dark or cream tint). Real packshots sit on rounded white
studio tiles (never flood-filled) and drop in with a soft shadow. Every string goes through v3.text() so the #7 size
audit measures it.

Photos: work/v4b/hires/<pexels id>.jpg (fetched from images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg?w=2400).

use: in a layout, `K = v4b.Kit(G)` with G = v3's globals (so the size audit's patched text() is the one called)."""
import math, os
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
PHOTOS = os.environ.get('V4B_PHOTOS', '/srv/folio/work/v4b/hires')
TEAL = (15, 76, 92)           # science accent #0F4C5C
TEAL_L = (120, 196, 204)      # teal readable on dark glass
AMBER = (232, 172, 98); AMBER_D = (150, 92, 24)
CREAM = (248, 242, 232); INK = (24, 22, 20); WHITE = (255, 253, 248)
GRADE = {'A': (36, 112, 72), 'B': (196, 136, 40), 'C': (128, 128, 122)}


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3                      # cubic out
def inout(x): x = clamp(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2   # cubic in-out
def P(t, t0, d=0.4): return ease((t - t0) / d)
def back(x, s=1.5):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2


# ------------------------------------------------------------------ photos
@lru_cache(None)
def graded(pid):
    """warm, consistent grade: slight desaturation, warm balance, cream lift in the shadows, gentle contrast"""
    im = Image.open(os.path.join(PHOTOS, f'{pid}.jpg')).convert('RGB')
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    a = lum[..., None] + (a - lum[..., None]) * 0.9                       # -10 % saturation
    a = a * np.array([1.06, 1.0, 0.88], np.float32)                       # warm (one shared grade: grey bathrooms read warm too)
    a = a * 0.86 + np.array([0.13, 0.10, 0.07], np.float32) * (1 - lum[..., None]) * 0.9 + 0.012   # cream/brown split-tone in the shadows
    lift = np.array([0.075, 0.062, 0.045], np.float32)                    # cream shadows
    a = lift + a * (1 - lift)
    a = np.clip(a, 0, 1) ** 1.04
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


class Shot:
    """one photo + its Ken Burns move. focus = (fx, fy) centre fraction at the start, to = centre at the end;
    z0/z1 = zoom over the cover scale (1.0 = cover the frame). The move runs over [t0, t1] with cubic in-out."""
    def __init__(self, pid, focus=(0.5, 0.5), to=None, z0=1.0, z1=1.05, flip=False, bright=1.0, sat=None):
        self.pid, self.f0, self.f1, self.z0, self.z1, self.flip, self.bright = pid, focus, to or focus, z0, z1, flip, bright
        self.sat = sat                          # optional colour (saturation) factor, e.g. 0.7 to calm a red photo

    def frame(self, u, extra=1.0):
        src = graded(self.pid)
        if self.flip: src = _flip(self.pid)
        sw, sh = src.size; cover = max(W / sw, H / sh)
        z = (self.z0 + (self.z1 - self.z0) * inout(u)) * extra
        s = cover * z; cw, ch = W / s, H / s
        fx = self.f0[0] + (self.f1[0] - self.f0[0]) * inout(u); fy = self.f0[1] + (self.f1[1] - self.f0[1]) * inout(u)
        cx = clamp(fx * sw, cw / 2, sw - cw / 2); cy = clamp(fy * sh, ch / 2, sh - ch / 2)
        out = src.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)
        if self.bright != 1.0:
            from PIL import ImageEnhance
            out = ImageEnhance.Contrast(ImageEnhance.Brightness(out).enhance(self.bright)).enhance(1.08)
        if self.sat is not None:
            from PIL import ImageEnhance
            out = ImageEnhance.Color(out).enhance(self.sat)
        return out

    def point(self, u, px, py, extra=1.0):
        """frame position of a photo point (fractions) at progress u: callouts stay pinned to the skin while it moves"""
        sw, sh = graded(self.pid).size; cover = max(W / sw, H / sh)
        z = (self.z0 + (self.z1 - self.z0) * inout(u)) * extra; s = cover * z; cw, ch = W / s, H / s
        fx = self.f0[0] + (self.f1[0] - self.f0[0]) * inout(u); fy = self.f0[1] + (self.f1[1] - self.f0[1]) * inout(u)
        cx = clamp(fx * sw, cw / 2, sw - cw / 2); cy = clamp(fy * sh, ch / 2, sh - ch / 2)
        if self.flip: px = 1 - px
        return ((px * sw - (cx - cw / 2)) * s, (py * sh - (cy - ch / 2)) * s)


@lru_cache(None)
def _flip(pid): return graded(pid).transpose(Image.FLIP_LEFT_RIGHT)


@lru_cache(None)
def _edge(top, bot, strength=0.62):
    """soft dark gradient only at the text edges (legibility), not a panel"""
    a = np.zeros((H,), np.float32)
    if top: a[:top] = np.linspace(strength, 0, top) ** 1.4
    if bot: a[H - bot:] = np.maximum(a[H - bot:], np.linspace(0, strength + 0.1, bot) ** 1.6)
    m = (a[:, None] * 255).repeat(W, 1).astype(np.uint8)
    im = Image.new('RGBA', (W, H), (18, 14, 12, 0)); im.putalpha(Image.fromarray(m)); return im


@lru_cache(None)
def _vignette():
    g = np.linspace(-1, 1, 270); xx, yy = np.meshgrid(np.linspace(-1, 1, 270), np.linspace(-1, 1, 480))
    d = np.clip((np.sqrt(xx ** 2 * 0.9 + yy ** 2) - 0.55) / 0.9, 0, 1) ** 1.6
    im = Image.new('RGBA', (270, 480), (16, 12, 10, 0)); im.putalpha(Image.fromarray((d * 150).astype(np.uint8)))
    return im.resize((W, H), Image.BILINEAR)


@lru_cache(None)
def _grain():
    rng = np.random.default_rng(11); return [(rng.standard_normal((H // 2, W // 2)) * 5.5).astype(np.int16) for _ in range(4)]


class Kit:
    def __init__(self, G):
        self.G = G
        self.text, self.fit, self.footer, self.pack = G['text'], G['fit'], G['footer'], G['pack']
        self.label = G['tile_label']

    # ---------------------------------------------------------- base
    def base(self, shot, u, t, top=520, bot=560, extra=1.0, dark=0.62):
        im = shot.frame(u, extra).convert('RGBA')
        im.alpha_composite(_vignette()); im.alpha_composite(_edge(top, bot, dark))
        return im

    def grain(self, im, t):
        g = _grain()[int(t * 12) % 4]
        a = np.asarray(im.convert('RGB')).astype(np.int16)
        g2 = np.repeat(np.repeat(g, 2, 0), 2, 1)
        return Image.fromarray(np.clip(a + g2[..., None], 0, 255).astype(np.uint8)).convert('RGBA')

    def xfade(self, a, b, k):
        """match-cut: a pushes in while b settles; k 0..1"""
        return Image.blend(a, b, inout(k))

    # ---------------------------------------------------------- glass + tiles
    def glass(self, im, box, tone='dark', a=1.0, r=40, border=True):
        if a <= 0.01: return
        x0, y0, x1, y1 = [int(v) for v in box]; x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
        w, h = x1 - x0, y1 - y0
        if w < 8 or h < 8: return
        crop = im.crop((x0, y0, x1, y1)).convert('RGB')
        sm = crop.resize((max(1, w // 4), max(1, h // 4)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(8)).resize((w, h), Image.BILINEAR)
        tint = Image.new('RGB', (w, h), (30, 26, 24) if tone == 'dark' else (246, 240, 230))
        card = Image.blend(sm, tint, 0.58 if tone == 'dark' else 0.74).convert('RGBA')
        # soft top-light sheen
        sheen = np.linspace(28 if tone == 'dark' else 14, 0, h).astype(np.uint8)
        sh = Image.new('RGBA', (w, h), (255, 255, 255, 0)); sh.putalpha(Image.fromarray(np.repeat(sheen[:, None], w, 1)))
        card.alpha_composite(sh)
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=int(255 * a))
        shadow = Image.new('RGBA', (w + 80, h + 80), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle((40, 52, w + 40, h + 52), radius=r, fill=(0, 0, 0, int(90 * a)))
        shadow = shadow.filter(ImageFilter.GaussianBlur(22))
        _paste(im, shadow, x0 - 40, y0 - 40)
        im.paste(card, (x0, y0), m)
        if border:
            d = ImageDraw.Draw(im, 'RGBA')
            col = (255, 255, 255, int((110 if tone == 'dark' else 200) * a))
            d.rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=r, outline=col, width=2)

    @lru_cache(64)
    def _tile(self, slug, h, pad=0.08, wmax=None, wmin=None):
        p = self.pack(slug)
        bb = p.split()[3].getbbox(); p = p.crop(bb)
        ih = int(h * (1 - 2 * pad)); iw = int(p.width * ih / p.height)
        tw = max(int(iw + 2 * h * pad), int(h * 0.56), wmin or 0)
        if wmax and tw > wmax:
            tw = wmax; iw = int(tw - 2 * h * pad); ih = int(p.height * iw / p.width)
        p = p.resize((iw, ih), Image.LANCZOS)
        r = int(min(tw, h) * 0.09)
        tile = Image.new('RGBA', (tw, h), (0, 0, 0, 0))
        ImageDraw.Draw(tile).rounded_rectangle((0, 0, tw - 1, h - 1), radius=r, fill=(255, 255, 255, 255))
        tile.alpha_composite(p, ((tw - iw) // 2, (h - ih) // 2))
        return tile

    def tile(self, im, slug, cx, cy, h, t=99, t0=-9, a=1.0, scale=1.0, wmax=None, drop=70, brand=None, product=None, bsize=None, pmax=None, pad=0.08, wmin=None):
        """real packshot on a rounded white studio tile, dropping in with a soft shadow; with `brand`, a white plate under
        the tile carries BRAND (Inter Bold caps) + the product name (V4b §10)"""
        if isinstance(slug, dict):              # a spec product {slug, brand, product}: label it (§10)
            brand = brand or slug.get('brand'); product = product or slug.get('product'); slug = slug['slug']
        k = P(t, t0, 0.5); a = a * clamp((t - t0) / 0.1)       # opaque within 0.1 s: no ghosted plate on a sampled frame
        if a <= 0.01: return None
        tl = self._tile(slug, int(h), pad, wmax=wmax, wmin=wmin)
        if brand:
            bs = bsize or (60 if h >= 400 else 46)
            f = self.G['sans'](bs, 'Bold'); lines = [brand.upper()]
            lim = max(tl.width, pmax or 0) - 24
            if f.getlength(lines[0]) > lim and ' ' in lines[0]:
                wds = lines[0].split(' '); best = None
                for j in range(1, len(wds)):
                    l1, l2 = ' '.join(wds[:j]), ' '.join(wds[j:]); w_ = max(f.getlength(l1), f.getlength(l2))
                    if best is None or w_ < best[0]: best = (w_, [l1, l2])
                lines = best[1]
            ps = 26; pf = self.G['sans'](ps, 'Medium')
            pw = int(max([f.getlength(x) for x in lines] + [tl.width - 36]) + 36)
            plines = []
            if product:                         # the product name wraps inside the plate (never widens it)
                cur = ''
                for wd in product.split(' '):
                    tt = (cur + ' ' + wd).strip()
                    if pf.getlength(tt) <= pw - 28 or not cur: cur = tt
                    else: plines.append(cur); cur = wd
                plines.append(cur)
            ph = int(len(lines) * bs * 1.12 + len(plines) * ps * 1.25 + 30)
            plate = Image.new('RGBA', (pw, tl.height + ph), (0, 0, 0, 0))
            dd = ImageDraw.Draw(plate, 'RGBA')
            dd.rounded_rectangle((0, tl.height - 30, pw - 1, tl.height + ph - 1), radius=int(min(tl.width, h) * 0.09), fill=(255, 255, 255, 255))
            dd.line([(18, tl.height + 2), (pw - 18, tl.height + 2)], fill=(226, 220, 210, 255), width=2)
            plate.alpha_composite(tl, ((pw - tl.width) // 2, 0)); tl = plate
            lab = (lines, bs, plines, ps, ph)
        else: lab = None
        if scale != 1: tl = tl.resize((max(1, int(tl.width * scale)), max(1, int(tl.height * scale))), Image.LANCZOS)
        dy = -drop * (1 - back(k)) if k < 1 else 0
        x, y = int(cx - tl.width / 2), int(cy - tl.height / 2 + dy)
        sh = Image.new('RGBA', (tl.width + 120, tl.height + 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((60, 78, tl.width + 60, tl.height + 70), radius=24, fill=(0, 0, 0, int(120 * a)))
        sh = sh.filter(ImageFilter.GaussianBlur(20)); _paste(im, sh, x - 60, y - 60)
        if a < 1: tl = tl.copy(); tl.putalpha(tl.split()[3].point(lambda v: int(v * a)))
        _paste(im, tl, x, y)
        if lab:
            lines, bs, plines, ps, ph = lab; sc = scale; yy = y + tl.height - ph * sc + 14 * sc
            for ln in lines:
                self.label(im, ln, cx, yy + bs * 0.56 * sc, int(bs * sc), INK, 'sans:Bold', a); yy += bs * 1.12 * sc
            for ln in plines:
                self.label(im, ln, cx, yy + ps * 0.62 * sc, int(ps * sc), (96, 92, 86), 'sans:Medium', a); yy += ps * 1.25 * sc
        return (x, y, x + tl.width, y + tl.height)

    # ---------------------------------------------------------- annotation on the photo
    def ring(self, im, cx, cy, rx, ry, t, t0, a=1.0, d=0.6, col=(252, 246, 236), double=True, pulse=True):
        k = P(t, t0, d)
        if k <= 0: return
        s = 1 + (0.025 * math.sin((t - t0) * 3.2) if pulse and k >= 1 else 0)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
        for j, (dr, wd) in enumerate(((0, 5), (18, 2)) if double else ((0, 5),)):
            bx = (cx - (rx + dr) * s, cy - (ry + dr) * s, cx + (rx + dr) * s, cy + (ry + dr) * s)
            dd.arc(bx, -90, -90 + 360 * k, fill=col + (int(235 * a),), width=wd)
        im.alpha_composite(ov)

    def glow(self, im, cx, cy, r, a=1.0, col=(255, 236, 200)):
        if a <= 0.01: return
        g = _glowimg(int(r), col); _paste(im, g, int(cx - r), int(cy - r), a)

    def line(self, im, p0, p1, t, t0, d=0.45, a=1.0, col=(252, 246, 236), width=4):
        k = P(t, t0, d)
        if k <= 0: return
        x = p0[0] + (p1[0] - p0[0]) * k; y = p0[1] + (p1[1] - p0[1]) * k
        dd = ImageDraw.Draw(im, 'RGBA')
        dd.line([p0, (x, y)], fill=col + (int(240 * a),), width=width)
        dd.ellipse((p0[0] - 9, p0[1] - 9, p0[0] + 9, p0[1] + 9), fill=AMBER + (int(255 * a),))
        if k >= 1: dd.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col + (int(255 * a),))

    def chip(self, im, letter, cx, cy, size=124, t=99, t0=-9, a=1.0):
        """evidence grade chip (A green / B amber / C grey), pops in"""
        k = P(t, t0, 0.3); a = a * k
        if a <= 0.01: return
        s = size * (0.6 + 0.4 * back(k))
        dd = ImageDraw.Draw(im, 'RGBA')
        dd.rounded_rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), radius=int(s * 0.22), fill=GRADE[letter] + (int(255 * a),))
        self.text(im, letter, cx, cy, 92, WHITE, 'sans:Bold', a, s / size)

    def pill(self, im, s, cx, cy, size, bg, fg=WHITE, a=1.0, font='sans:Bold', pad=0.55):
        """text on a rounded pill; the string itself goes through text() (measured by the audit)"""
        if a <= 0.01: return
        f = self.G['sans'](size, font[5:]) if font.startswith('sans:') else self.G['bod'](size, font[4:])
        w = f.getlength(s) + size * pad * 2; h = size * 1.42
        ImageDraw.Draw(im, 'RGBA').rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(h / 2), fill=bg + (int(255 * a),))
        self.text(im, s, cx, cy, size, fg, font, a)
        return w

    def gauge(self, im, x0, x1, y, lo, hi, vmax, t, t0, a=1.0, h=30, ticks=(), tick_col=INK):
        """dose gauge bar on a cream card: 0..vmax, studied band lo..hi in teal (fills on), returns x(v)"""
        X = lambda v: x0 + (x1 - x0) * v / vmax
        k = 1.0                                   # drawn at its final width: a band short of its label would be a false frame (#14)
        dd = ImageDraw.Draw(im, 'RGBA')
        dd.rounded_rectangle((x0, y - h / 2, x1, y + h / 2), radius=h // 2, fill=(218, 208, 192, int(255 * a)))
        if k > 0:
            dd.rounded_rectangle((X(lo), y - h / 2 - 4, X(lo) + (X(hi) - X(lo)) * k, y + h / 2 + 4), radius=h // 2 + 4, fill=TEAL + (int(255 * a),))
        return X

    def headline(self, im, s, y, t, t0, size=132, color=WHITE, x=None, anchor='c', font='bod:600-normal', d=0.45):
        k = P(t, t0, d)
        if k <= 0: return
        self.text(im, s, W / 2 if x is None else x, y + 26 * (1 - k), size, color, font, k, 1.0, anchor)

    def credit_footer(self, im, credit):
        self.footer(im, credit, dark=True)


@lru_cache(None)
def _glowimg(r, col):
    g = np.linspace(-1, 1, 2 * r); xx, yy = np.meshgrid(g, g); d = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2), 0, 1) ** 2
    im = Image.new('RGBA', (2 * r, 2 * r), col + (0,)); im.putalpha(Image.fromarray((d * 150).astype(np.uint8))); return im


def _paste(im, t, x, y, a=1.0):
    if a < 1: t = t.copy(); t.putalpha(t.split()[3].point(lambda v: int(v * a)))
    bx0, by0 = max(0, -x), max(0, -y); bx1, by1 = min(t.width, W - x), min(t.height, H - y)
    if bx1 <= bx0 or by1 <= by0: return
    im.alpha_composite(t.crop((bx0, by0, bx1, by1)), (x + bx0, y + by0))


def scenes_at(t, cuts):
    """index of the scene playing at t and its local progress, cuts = [(t_start, t_end), ...]"""
    for i, (a, b) in enumerate(cuts):
        if t < b or i == len(cuts) - 1: return i, clamp((t - a) / max(0.01, b - a))
    return len(cuts) - 1, 1.0
