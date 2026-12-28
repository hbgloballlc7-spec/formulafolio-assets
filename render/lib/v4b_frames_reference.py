from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np

W, H = 1080, 1920
R = '/home/claude/formulafolio-assets/render/'
P = R + 'photos/'
PR = R + 'products/'
FI = R + 'fonts/'
BOD = '/home/claude/v4b/bodoni-moda-latin-600-normal.ttf'
BODI = '/home/claude/v4b/bodoni-moda-latin-400-italic.ttf'
CREAM = (246, 240, 230)
INK = (22, 22, 22)
AMBER = (230, 170, 98)
TEAL = (15, 76, 92)
GA = (74, 160, 112)
GB = (214, 160, 70)


def f(path, size):
    return ImageFont.truetype(path, size)


def inter(size, w='Medium'):
    return f(FI + f'Inter-{w}.otf', size)


def cover(name, cx=0.5, cy=0.5, zoom=1.0):
    im = Image.open(name).convert('RGB')
    w, h = im.size
    s = max(W / w, H / h) * zoom
    im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
    w, h = im.size
    x = int(min(max(cx * w - W / 2, 0), w - W))
    y = int(min(max(cy * h - H / 2, 0), h - H))
    im = im.crop((x, y, x + W, y + H))
    a = np.asarray(im).astype(np.float32)
    a = a * np.array([1.03, 1.0, 0.95]) + np.array([6, 4, 0])
    a = np.clip(a, 0, 255).astype(np.uint8)
    return Image.fromarray(a)


def shade(im, top=0.0, bottom=0.0):
    a = np.asarray(im).astype(np.float32)
    y = np.linspace(0, 1, H)[:, None, None]
    m = np.ones_like(y)
    if top:
        m *= 1 - top * np.clip(1 - y / 0.38, 0, 1) ** 1.6
    if bottom:
        m *= 1 - bottom * np.clip((y - 0.45) / 0.55, 0, 1) ** 1.4
    return Image.fromarray(np.clip(a * m, 0, 255).astype(np.uint8))


def glass(im, box, dark=True, r=28, alpha=150):
    x0, y0, x1, y1 = box
    reg = im.crop(box).filter(ImageFilter.GaussianBlur(28))
    tint = Image.new('RGB', reg.size, (18, 20, 22) if dark else CREAM)
    reg = Image.blend(reg, tint, alpha / 255)
    mask = Image.new('L', reg.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *reg.size), r, fill=255)
    im.paste(reg, (x0, y0), mask)
    ImageDraw.Draw(im).rounded_rectangle(box, r, outline=(255, 255, 255, 60) if dark else (255, 255, 255), width=2)


def cutout(path):
    import cv2
    p = Image.open(path).convert('RGBA')
    a = np.array(p)
    if a[..., 3].min() < 250:
        return p
    rgb = np.ascontiguousarray(a[..., :3])
    hh, ww = rgb.shape[:2]
    mask = np.zeros((hh + 2, ww + 2), np.uint8)
    for sx, sy in [(0, 0), (ww - 1, 0), (0, hh - 1), (ww - 1, hh - 1), (ww // 2, 0), (ww // 2, hh - 1)]:
        cv2.floodFill(rgb.copy(), mask, (sx, sy), 0, (6, 6, 6), (6, 6, 6), cv2.FLOODFILL_MASK_ONLY | (255 << 8) | 8)
    bg = mask[1:-1, 1:-1] > 0
    al = np.where(bg, 0, 255).astype(np.uint8)
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3), np.uint8)), (3, 3), 0)
    a[..., 3] = al
    return Image.fromarray(a)


def pack(im, slug, h, x, y, shadow=True):
    p = Image.open(PR + slug + '/packshot.png').convert('RGBA')
    a = np.asarray(p.convert('L'))
    ys, xs = np.where(a < 245)
    p = p.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    s = h / p.height
    p = p.resize((int(p.width * s), h), Image.LANCZOS)
    pad = max(10, h // 12)
    tile = Image.new('RGBA', (p.width + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(tile).rounded_rectangle((0, 0, tile.width - 1, tile.height - 1), max(10, h // 14), fill=(255, 255, 255, 255))
    bgw = Image.new('RGBA', p.size, (255, 255, 255, 255))
    tile.paste(Image.alpha_composite(bgw, p), (pad, pad))
    p = tile
    h = p.height
    y = y + pad
    if shadow:
        sh = Image.new('RGBA', (p.width + 80, 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((10, 10, p.width + 70, 50), fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        im.paste(sh, (x - p.width // 2 - 40, y - 30), sh)
    im.paste(p, (x - p.width // 2, y - h), p)
    return p.width


def text(d, xy, s, font, fill=CREAM, anchor='la', spacing=10):
    d.multiline_text(xy, s, font=font, fill=fill, anchor=anchor, spacing=spacing)


def chip(d, x, y, label, col):
    d.rounded_rectangle((x, y, x + 64, y + 64), 14, fill=col)
    text(d, (x + 32, y + 33), label, inter(40, 'Bold'), fill=(255, 255, 255), anchor='mm')


def brand(d):
    text(d, (W // 2, 1860), 'THE FORMULA FOLIO', inter(26, 'SemiBold'), fill=(246, 240, 230), anchor='mm')


# ---------- Frame 1: hook ----------
im = shade(cover(P + 'freckles2.jpg', 0.5, 0.5, 1.05), top=0.6, bottom=0.75)
d = ImageDraw.Draw(im)
text(d, (80, 120), 'SKIN SCIENCE  ·  NIACINAMIDE', inter(30, 'SemiBold'), fill=AMBER)
text(d, (80, 175), 'Want these\nto fade?', f(BOD, 118), spacing=0)
cx, cy = 250, 760
d.ellipse((cx - 160, cy - 130, cx + 160, cy + 130), outline=CREAM, width=4)
text(d, (cx + 175, cy + 110), 'dark spots\n+ redness', inter(34, 'SemiBold'), spacing=4)
text(d, (80, 1235), 'One ingredient does it. Two bottles. One fits you.', inter(34, 'SemiBold'))
glass(im, (90, 1300, 990, 1790), dark=False, alpha=110)
d = ImageDraw.Draw(im)
pack(im, 'paulaschoice-niacinamide', 300, 330, 1640)
pack(im, 'theordinary-niacinamide', 280, 750, 1640)
text(d, (330, 1745), "Paula's Choice 10%", inter(30, 'SemiBold'), fill=INK, anchor='mm')
text(d, (750, 1745), 'The Ordinary 10%', inter(30, 'SemiBold'), fill=INK, anchor='mm')
brand(d)
im.save('f1.jpg', quality=92)

# ---------- Frame 2: where it works (annotated real skin) ----------
im = shade(cover(P + 'freckles2.jpg', 0.36, 0.52, 1.9), top=0.6, bottom=0.55)
d = ImageDraw.Draw(im)
text(d, (80, 120), 'WHAT IT ACTUALLY DOES', inter(30, 'SemiBold'), fill=AMBER)
text(d, (80, 175), 'It works right here.', f(BOD, 92))
cx, cy = 560, 900
for rr, a in [(150, 255), (168, 90)]:
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(246, 240, 230, a), width=3)
d.line((cx + 106, cy - 106, 900, 560), fill=CREAM, width=3)
d.line((cx - 106, cy + 106, 260, 1300), fill=CREAM, width=3)
for p_ in [(900, 560), (260, 1300)]:
    d.ellipse((p_[0] - 9, p_[1] - 9, p_[0] + 9, p_[1] + 9), fill=AMBER)
glass(im, (560, 360, 1010, 560))
glass(im, (70, 1300, 640, 1530))
d = ImageDraw.Draw(im)
text(d, (595, 392), 'BARRIER', inter(28, 'SemiBold'), fill=AMBER)
text(d, (595, 435), 'Helps skin make\nmore ceramides', inter(36), spacing=6)
text(d, (105, 1332), 'DARK SPOTS', inter(28, 'SemiBold'), fill=AMBER)
text(d, (105, 1375), 'Slows pigment moving\nup to the surface', inter(40), spacing=6)
glass(im, (70, 1620, 1010, 1780), dark=False, alpha=170)
d = ImageDraw.Draw(im)
text(d, (110, 1650), 'Vitamin B3  ·  works in the top layers of skin', inter(32, 'SemiBold'), fill=TEAL)
text(d, (110, 1705), 'Tanno 2000 · Hakozaki 2002 (Br J Dermatol)', inter(28), fill=(70, 70, 70))
brand(d)
im.save('f2.jpg', quality=92)

# ---------- Frame 3: evidence + dose on real photo ----------
im = shade(cover(P + 'deep2.jpg', 0.55, 0.5, 1.15), top=0.6, bottom=0.8)
d = ImageDraw.Draw(im)
text(d, (80, 120), 'HOW STRONG IS THE PROOF?', inter(30, 'SemiBold'), fill=AMBER)
text(d, (80, 175), 'The evidence.', f(BOD, 96))
glass(im, (70, 880, 1010, 1260))
d = ImageDraw.Draw(im)
rows = [('A', GA, 'Barrier & redness', 'Draelos 2005'), ('A', GA, 'Dark spots', 'Hakozaki 2002'), ('B', GB, 'Oil & pore look', 'Draelos 2006')]
for i, (g, c, t, ci) in enumerate(rows):
    y = 915 + i * 112
    chip(d, 110, y, g, c)
    text(d, (200, y + 4), t, inter(42, 'SemiBold'))
    text(d, (200, y + 54), ci, inter(26), fill=(200, 200, 200))
glass(im, (70, 1300, 1010, 1790), dark=False, alpha=185)
d = ImageDraw.Draw(im)
text(d, (110, 1330), 'DOSE CHECK', inter(28, 'SemiBold'), fill=TEAL)
text(d, (110, 1372), 'Studied range: 2–5%', f(BOD, 54), fill=INK)
bx0, bx1, by = 110, 970, 1480
d.rounded_rectangle((bx0, by, bx1, by + 22), 11, fill=(220, 212, 200))
x2, x5 = bx0 + (bx1 - bx0) * 0.2, bx0 + (bx1 - bx0) * 0.5
d.rounded_rectangle((x2, by, x5, by + 22), 11, fill=TEAL)
for v in [0, 5, 10]:
    xx = bx0 + (bx1 - bx0) * v / 10
    text(d, (xx, by + 40), f'{v}%', inter(26), fill=(90, 90, 90), anchor='ma')
d.line((bx1, by - 10, bx1, by + 32), fill=INK, width=5)
pack(im, 'paulaschoice-niacinamide', 130, 860, 1730, shadow=False)
pack(im, 'theordinary-niacinamide', 125, 955, 1730, shadow=False)
text(d, (790, 1555), 'Both: 10%', inter(28, 'SemiBold'), fill=INK)
pack(im, 'cerave-pmlotion', 130, 180, 1730, shadow=False)
text(d, (260, 1640), 'CeraVe PM: % not listed', inter(28, 'SemiBold'), fill=INK)
text(d, (260, 1685), 'Above 5%: no proven extra benefit', inter(28), fill=(80, 80, 80))
brand(d)
im.save('f3.jpg', quality=92)

# ---------- Frame 4: verdict + takeaway ----------
im = shade(cover(P + 'palmdrop.jpg', 0.5, 0.55, 1.1), top=0.7, bottom=0.85)
d = ImageDraw.Draw(im)
text(d, (80, 120), 'THE VERDICT', inter(30, 'SemiBold'), fill=AMBER)
text(d, (80, 175), 'Depends on you.', f(BOD, 96))
glass(im, (70, 380, 1010, 760))
d = ImageDraw.Draw(im)
text(d, (110, 410), 'BEST FORMULA  ·  DARK SPOTS', inter(28, 'SemiBold'), fill=AMBER)
text(d, (110, 455), "Paula's Choice 10%", f(BOD, 60))
text(d, (110, 545), 'Adds acetyl glucosamine — paired with\nniacinamide, studied for dark spots\n(Kimball 2010). Worth paying for.', inter(32), spacing=8)
pack(im, 'paulaschoice-niacinamide', 210, 920, 700, shadow=False)
glass(im, (70, 800, 1010, 1120))
d = ImageDraw.Draw(im)
text(d, (110, 830), 'BEST VALUE  ·  OILY SKIN', inter(28, 'SemiBold'), fill=AMBER)
text(d, (110, 875), 'The Ordinary 10%', f(BOD, 60))
text(d, (110, 965), 'Adds zinc for oil control.\nSame 10%, a fraction of the price.', inter(32), spacing=8)
pack(im, 'theordinary-niacinamide', 200, 925, 1065, shadow=False)
glass(im, (70, 1360, 1010, 1800), dark=False, alpha=215)
d = ImageDraw.Draw(im)
text(d, (110, 1395), 'YOUR TAKEAWAY', inter(30, 'Bold'), fill=TEAL)
text(d, (110, 1450), 'Past 5%, more niacinamide\nisn\'t proven better.', f(BOD, 58), fill=INK, spacing=4)
text(d, (110, 1620), 'Choose by the partner ingredient.', f(BODI, 46), fill=INK)
text(d, (110, 1712), 'Save this for your next restock', inter(30, 'SemiBold'), fill=(150, 100, 40))
brand(d)
im.save('f4.jpg', quality=92)

strip = Image.new('RGB', (W * 4 + 60, H), (255, 255, 255))
for i in range(4):
    strip.paste(Image.open(f'f{i+1}.jpg'), (i * (W + 20), 0))
strip.resize((strip.width // 2, H // 2), Image.LANCZOS).save('v4b_niacinamide_storyboard.jpg', quality=88)
print('done')
