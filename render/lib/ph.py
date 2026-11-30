"""Shared photo layer: real photography with slow Ken Burns, graded toward the Folio palette."""
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw
from functools import lru_cache
import numpy as np

from base import KIT
import os
STOCK = os.path.join(KIT, 'photos') + '/'
AI = {}
CLIPS = os.path.join(KIT, 'clips') + '/'
CACHE = os.environ.get('FOLIO_CLIPCACHE', os.path.expanduser('~/.cache/folio_clipframes')) + '/'

def _frames_dir(name):
    d = CACHE + name + '/'
    if not os.path.exists(d + 'done'):
        import subprocess
        os.makedirs(d, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', CLIPS + name + '.mp4', '-vf', 'fps=30', '-q:v', '3', d + '%04d.jpg'], check=True)
        open(d + 'done', 'w').close()
    return d

@lru_cache(None)
def _vn(name): return len([f for f in os.listdir(_frames_dir(name)) if f.endswith('.jpg')])

@lru_cache(64)
def _vf(name, idx): return Image.open(f"{_frames_dir(name)}{idx:04d}.jpg").convert('RGB')

def vframe(name, tl, speed=0.75):
    """AI video clip frame at local time tl; plays at 0.75x and ping-pongs so any length works."""
    n = _vn(name); pos = int(max(0.0, tl) * 30 * speed); cyc = 2 * (n - 1); pos %= cyc
    return _vf(name, (pos if pos < n else cyc - pos) + 1)

def is_video(key): return key.startswith('v_')


@lru_cache(None)
def src(key):
    p = STOCK + key + '.jpg'
    im = Image.open(p).convert('RGB')
    # gentle grade: slight desaturation + warm-paper lift for one cohesive look
    im = ImageEnhance.Color(im).enhance(0.88)
    arr = np.asarray(im).astype(np.float32)
    tint = np.array([238, 236, 228], np.float32)
    arr = arr * 0.94 + tint * 0.06
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def cover(key, w, h, p=0.0, focus=(0.5, 0.5), z0=1.0, z1=1.07, tl=None):
    """Crop `key` to w x h at zoom interpolated by p in [0,1], centered on focus. Keys v_<clip> are AI video."""
    if is_video(key):
        im = vframe(key[2:], tl if tl is not None else p * 8.0); z1 = min(z1, 1.04)
    else:
        im = src(key)
    sw, sh = im.size; p = max(0.0, min(1.0, p))
    base = max(w / sw, h / sh); z = z0 + (z1 - z0) * p
    cw, ch = w / (base * z), h / (base * z)
    cx = min(max(focus[0] * sw, cw / 2), sw - cw / 2); cy = min(max(focus[1] * sh, ch / 2), sh - ch / 2)
    cw, ch = min(cw, sw), min(ch, sh)
    box = (max(0.0, cx - cw / 2), max(0.0, cy - ch / 2), min(float(sw), cx + cw / 2), min(float(sh), cy + ch / 2))
    return im.resize((w, h), Image.LANCZOS, box=box, reducing_gap=2.0)

def schedule(t, items, end, fade=0.7):
    """items: list of (start_time, key, focus). Returns list of (key, focus, alpha, progress)."""
    out = []
    for i, (t0, key, foc) in enumerate(items):
        t1 = items[i + 1][0] if i + 1 < len(items) else end
        if t < t0 - 0.01 or t > t1 + fade: continue
        a = 1.0 if i == 0 else ease((t - t0) / fade)
        p = (t - t0) / max(1.0, (t1 + fade) - t0)
        out.append((key, foc, a, max(0, min(1, p)), t - t0))
    return out

def panel(im, box, t, items, end, cap=True):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    layers = schedule(t, items, end)
    base = None
    for key, foc, a, p, tl in layers:
        fr = cover(key, w, h, p, foc, tl=tl)
        base = fr if base is None or a >= 1 else Image.blend(base, fr, a)
    if base is None: return None
    im.paste(base, (x0, y0))
    return layers[-1][0] if layers else None

def vignette_bottom(im, box, strength=0.55, color=(16, 19, 21)):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    g = np.linspace(0, 1, h) ** 1.6 * strength
    a = (np.repeat(g[:, None], w, 1) * 255).astype(np.uint8)
    ov = Image.new('RGB', (w, h), color)
    im.paste(ov, (x0, y0), Image.fromarray(a, 'L'))

def vignette_top(im, box, strength=0.5, color=(16, 19, 21)):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    g = (1 - np.linspace(0, 1, h)) ** 1.8 * strength
    a = (np.repeat(g[:, None], w, 1) * 255).astype(np.uint8)
    im.paste(Image.new('RGB', (w, h), color), (x0, y0), Image.fromarray(a, 'L'))
