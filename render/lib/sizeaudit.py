"""Text size audit for the V3 reviewer (strategist review 2026-12-21 §1: "#7 is being eyeballed").

Re-runs a Short's layout every 0.25 s and measures EVERY string the layout draws (text() calls and the pills/stamps
that draw with ImageDraw directly), plus the burned captions. For each string it reports the font size (em px) and the
measured glyph height: the ink height of a capital "H" in that font at that size on the full-res 1080x1920 frame, times
the scale the string is held at. The legal footer (credit + disclaimer) is excluded.

  python sizeaudit.py <key> [min_cap_px]      -> prints the table; exit 1 when anything is under min (default 64)

audit(key) returns (rows, caption, end); table(...) formats them for the reviewer prompt.
Text inside photographs (label close-ups, packshots) is not drawn by us and is not in this table."""
import json, os, sys
from functools import lru_cache
from PIL import ImageDraw, ImageFont

LIB = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, LIB)
WORK = os.environ.get('FOLIO_V3_WORK', '/srv/folio/work/v3')
MIN_CAP = 64          # glyph (cap-height) px; a 92 px Bodoni/Inter line measures ~68, a 72 px line ~53
STEP = 0.25
HOLD = 0.5            # a smaller scale counts only when held >= 0.5 s (entrance animations are shorter)


@lru_cache(4096)
def cap_px(font):
    b = font.getbbox('H'); return b[3] - b[1]


def caption_cap(size):
    """burned ASS captions (Inter Display Bold, PlayResY 1920): libass maps Fontsize to ascender-descender"""
    f = ImageFont.truetype(os.path.join(os.path.dirname(LIB), 'fonts', 'InterDisplay-Bold.otf'), 1000)
    asc, desc = f.getmetrics(); em = size * 1000 / (asc + desc)
    g = ImageFont.truetype(os.path.join(os.path.dirname(LIB), 'fonts', 'InterDisplay-Bold.otf'), max(1, round(em)))
    return round(em), cap_px(g)


def audit(key):
    import v3
    spec = json.load(open(f'{WORK}/{key}.json'))
    work = f'{WORK}/{key}.mp4.work'
    words = json.load(open(f'{work}/words.json')); S = json.load(open(f'{work}/starts.json'))
    tlf = f'{work}/timeline.json'
    end = json.load(open(tlf))['end'] if os.path.exists(tlf) else S[-1] + 4
    tl = v3.TL(S, words, end); v3.KEEP[:] = spec.get('keep', [])
    seen = {}                                   # (string, font size, cap px at scale 1) -> {t: effective cap px}
    state = {'t': 0.0, 'foot': False, 'intext': False}

    def note(s, font, scale=1.0):
        if state['foot'] or not str(s).strip(): return
        k = (str(s)[:70], getattr(font, 'size', 0), cap_px(font))
        d = seen.setdefault(k, {})
        d[state['t']] = min(d.get(state['t'], 9e9), k[2] * scale)

    labels = {}                                 # V4b §10 brand plates: (string, font px) -> kind
    _text, _foot, _draw, _lab = v3.text, v3.footer, ImageDraw.ImageDraw.text, v3.tile_label

    def text(im, s, cx, cy, size, color=v3.INK, font='bod:700-normal', a=1.0, scale=1.0, *r, **kw):
        if a > 0.01 and s:
            f = v3.bod(size, font[4:]) if font.startswith('bod:') else v3.sans(size, font[5:])
            note(s, f, scale)
        state['intext'] = True
        try: return _text(im, s, cx, cy, size, color, font, a, scale, *r, **kw)
        finally: state['intext'] = False

    def footer(*a, **k):
        state['foot'] = True
        try: return _foot(*a, **k)
        finally: state['foot'] = False

    def tile_label(im, s, cx, cy, size, color=v3.INK, font='sans:Bold', a=1.0):
        if a > 0.01 and s: labels[(str(s)[:40], size)] = 'brand' if font == 'sans:Bold' else 'product'
        state['foot'] = True
        try: return _lab(im, s, cx, cy, size, color, font, a)
        finally: state['foot'] = False

    def draw_text(self, xy, s, *a, **k):
        if not state['intext']:
            f = k.get('font') or (a[1] if len(a) > 1 else None)
            if f is not None and hasattr(f, 'getbbox'): note(s, f)
        return _draw(self, xy, s, *a, **k)

    v3.text, v3.footer, ImageDraw.ImageDraw.text, v3.tile_label = text, footer, draw_text, tile_label
    for mod in list(sys.modules.values()):      # variant modules (v3_a5, v3_b6, ...) hold their own references
        if mod is not None and getattr(mod, '__name__', '').startswith('v3_'):
            if getattr(mod, 'text', None) is _text: mod.text = text
            if getattr(mod, 'footer', None) is _foot: mod.footer = footer
    try:
        f = v3.LAYOUTS[spec['layout']](spec, tl)
        t = 0.0
        while t < end:
            state['t'] = round(t, 2); f(t); t += STEP
    finally:
        v3.text, v3.footer, ImageDraw.ImageDraw.text, v3.tile_label = _text, _foot, _draw, _lab
    rows = []
    for (s, size, cap1), d in seen.items():
        ts = sorted(d)
        # the smallest glyph height the string is HELD at for >= HOLD seconds (short entrance scales don't count)
        vals = sorted(set(round(v) for v in d.values()))
        held = cap1
        for v in vals:
            if sum(1 for x in d.values() if round(x) <= v) * STEP >= HOLD: held = v; break
        rows.append({'s': s, 'size': size, 'cap': round(min(cap1, held)), 't0': ts[0], 't1': ts[-1]})
    rows.sort(key=lambda r: (r['cap'], r['t0']))
    cs = spec.get('cap_size', 80)
    return rows, {'ass_size': cs, 'em': caption_cap(cs)[0], 'cap': caption_cap(cs)[1], 'labels': labels}, end


def table(rows, cap, min_cap=MIN_CAP):
    under = [r for r in rows if r['cap'] < min_cap] + ([{'s': '(burned captions)'}] if cap['cap'] < min_cap else [])
    out = [f"Machine text-size audit (kit sizeaudit.py, every 0.25 s, full-res 1080x1920; footer excluded). "
           f"'glyph' = ink height of a capital H in that font at the size it is held: #7 needs glyph >= {min_cap} px for every row.",
           f"Burned captions: ASS size {cap['ass_size']} (= {cap['em']} px font), glyph {cap['cap']} px.",
           f"{len(rows)} drawn strings; {len(under)} under {min_cap} px glyph.", "glyph | font px | seen | text"]
    for r in rows:
        out.append(f"{r['cap']:>3} | {r['size']:>3} | {r['t0']:.2f}-{r['t1']:.2f}s | {r['s']!r}" + ('  <-- UNDER' if r['cap'] < min_cap else ''))
    lab = cap.get('labels') or {}
    if lab:     # V4b §10 (directive 2026-12-28-v4b): brand plates under packshot tiles follow their own size rule
        bad = [(s, z) for (s, z), k in lab.items() if (k == 'brand' and (z < 44 or s != s.upper())) or (k == 'product' and z > 30)]
        out.append(f"V4b §10 brand plates under packshots ({len(lab)} strings; rule: BRAND Inter Bold caps >= 44 px font, >= 60 on hero/verdict "
                   f"tiles; product name <= 30 px). These are exempt from the 64 px glyph floor above; {len(bad)} break the §10 rule.")
        for (s, z), k in sorted(lab.items(), key=lambda kv: -kv[0][1]):
            out.append(f"  {k:7} | {z:>3} px font | {s!r}" + ('  <-- BREAKS §10' if (s, z) in bad else ''))
        under = under + [{'s': s} for s, z in bad]
    return '\n'.join(out), len(under)


if __name__ == '__main__':
    key = sys.argv[1]; mn = float(sys.argv[2]) if len(sys.argv) > 2 else MIN_CAP
    rows, cap, end = audit(key)
    txt, n = table(rows, cap, mn)
    print(txt); sys.exit(1 if n else 0)
