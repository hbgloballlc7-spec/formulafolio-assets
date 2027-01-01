"""Layout DV 'V4b duel' (directive 2026-12-28-v4b-go §2: the ~20% proven reveal/duel formats rebuilt in the V4b look).
A1/B1 grammar (the viewer WATCHES the ingredient evidence happen) + V4 education (what the lines do, evidence grades) +
a fair 'Best formula' / 'Best value' verdict (V4 §8) + the cream YOUR TAKEAWAY card (V4b §7). Every scene is a real
Pexels photo (v4b.Shot, Ken Burns), packshots on white studio tiles with BRAND plates (§10).

Variants (each a different composition, spec `variant`):
  DV-1 'first lines' (La Mer vs Olay): label rows land one by one on a frosted card, function-coloured (seal / pull water /
       active / extract); 'brick wall' seal overlay sliding over real skin; grade chips; per-product verdict tiles.
  DV-2 / DV-3: see layout functions below.

spec (DV-1): photos {hook, label, skin, swatch, olay, ferment, formula, value, takeaway}, a/b {slug, brand, product, price?},
a_rows / b_rows [[no, name, role, word-regex]], takeaway [lines], take_sub, credit."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)
ROLE = {'seal': ((214, 150, 70), "SEALS"), 'pull': ((96, 186, 196), "PULLS WATER IN"), 'active': ((112, 196, 140), "ACTIVE"),
        'extract': ((190, 182, 170), "EXTRACT"), 'base': ((170, 196, 220), "BASE")}


def _base_factory(K, shots, cuts, top=620, bot=640):
    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        im = K.base(shots[i], u, t, top=top, bot=bot)
        if i + 1 < len(cuts) and t > b - 0.28:                 # match cut: push in + dissolve into the next photo
            k = (t - (b - 0.28)) / 0.28
            im = Image.blend(K.base(shots[i], u, t, top=top, bot=bot, extra=1 + 0.10 * inout(k)),
                             K.base(shots[i + 1], 0.0, t, top=top, bot=bot), inout(k))
        return im
    return base


def _bricks(im, x0, y0, x1, y1, k, seal, a=1.0):
    """'brick wall' barrier overlay drawn on the real skin photo: bricks build row by row (k), then an amber seal layer
    slides across the top (seal 0..1) and water drops bounce back under it"""
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    rows, bw, bh = 4, 150, 52; n = 0; tot = rows * int((x1 - x0) / bw + 1)
    for r in range(rows):
        off = 0 if r % 2 == 0 else bw // 2
        y = y1 - (r + 1) * (bh + 8)
        x = x0 - off
        while x < x1:
            n += 1
            if n / tot <= k:
                d.rounded_rectangle((max(x0, x + 4), y, min(x1, x + bw - 4), y + bh), radius=8, fill=(248, 238, 222, int(150 * a)),
                                    outline=(255, 255, 255, int(220 * a)), width=2)
            x += bw
    if seal > 0:
        ys = y1 - rows * (bh + 8) - 30
        d.rounded_rectangle((x0, ys, x0 + (x1 - x0) * seal, ys + 26), radius=13, fill=(214, 150, 70, int(235 * a)))
    im.alpha_composite(ov)
    return y1 - rows * (bh + 8) - 30


def _drop(im, x, y, r, a=1.0, col=(150, 214, 230)):
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse((x - r, y - r * 0.9, x + r, y + r * 1.1), fill=col + (int(235 * a),))
    d.polygon([(x - r * 0.72, y - r * 0.55), (x, y - r * 2.0), (x + r * 0.72, y - r * 0.55)], fill=col + (int(235 * a),))


def take_card(K, G, im, spec, tl, t, a, A, B):
    """cream YOUR TAKEAWAY card + its question + both jars large (>= 240 px), with a beat every ~1 s (V4b §7, #9, #13)"""
    text = K.text
    ka = P(t, a, 0.4)
    K.glass(im, (60, 100, 1020, 800), 'cream', ka, 44)
    text(im, "YOUR TAKEAWAY", 110, 170, 92, TEAL, 'sans:Bold', ka, 1, 'l')
    for j, ln in enumerate(spec['takeaway']):
        text(im, ln, 100, 268 + j * 94, 94, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
    yy = 268 + len(spec['takeaway']) * 94 + 4
    t_q = tl.word(spec.get('q_word', r"^is$"), a + 2.0, a + 3.0); t_s = tl.word(r"^save", t_q + 0.5, t_q + 1.2)
    text(im, spec.get('take_q', "Is it in yours?"), 110, yy, 96, TEAL, 'bod:700-normal', P(t, t_q - 0.1, 0.3), 1, 'l')
    ps = 1 + 0.08 * math.sin(math.pi * clamp((t - t_s) / 0.5)) if t_s < t < t_s + 0.5 else 1
    text(im, "Save this.", 110, yy + 94, 92, AMBER_D, 'sans:SemiBold', P(t, t_s - 0.1, 0.3), ps, 'l')
    K.tile(im, A, 290, 1190, 420, t, a + 0.3)
    K.tile(im, B, 790, 1190, 420, t, a + 0.45)
    for n, (cx, lab, tt) in enumerate(((290, spec.get('a_stamp', 'No. 3'), a + 1.5), (790, spec.get('b_stamp', 'No. 2'), a + 2.3))):
        sk = P(t, tt, 0.3)
        if sk > 0: K.pill(im, lab, cx, 860, int(92 * (0.8 + 0.2 * back(sk))), AMBER_D if n == 0 else TEAL, WHITE, sk, 'sans:Bold', 0.35)
    alt = int((t - a - 3.0) / 0.7) % 2 if t > a + 3.0 else -1
    if alt >= 0:
        cx = 290 if alt == 0 else 790
        K.ring(im, cx, 1190, 220, 270, t, a + 3.0 + 0.7 * int((t - a - 3.0) / 0.7), d=0.3, double=False, pulse=False,
               col=AMBER if alt == 0 else TEAL_L)


def layout_DV(spec, tl, G):
    v = spec.get('variant', 'DV-1')
    if v == 'DV-2': return layout_DV2(spec, tl, G)
    if v == 'DV-3': return layout_DV3(spec, tl, G)
    if v == 'DV-4':                         # Dec 29 2026 'broth decode' (La Mer pt 4, 28-item gate): kit/lib/v3_dv4.py
        from v3_dv4 import layout_DV4; return layout_DV4(spec, tl, G)
    if v == 'DV-5':                         # Jan 1 2027 'DNA decode' (Rodial vs medicube, 28-item gate): kit/lib/v3_dv5.py
        from v3_dv5 import layout_DV5; return layout_DV5(spec, tl, G)
    return layout_DV1(spec, tl, G)


# ====================================================================== DV-1 'first lines'
def layout_DV1(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']
    s1, s2, s3, s4, s5, s6, s7, s8, s9, s10 = (S(i) for i in range(1, 11))
    t_a = tl.word(spec.get('a_word', r"^la$|^mer"), 0.4, s1, before=s2)
    t_b = tl.word(spec.get('b_word', r"^olay|^ole"), t_a + 0.6, t_a + 1.6, before=s2)
    rows_a = [(no, nm, ro, tl.word(rx, s2 + 0.3 + 0.5 * j, s2 + 0.8 + 0.7 * j, before=s3)) for j, (no, nm, ro, rx) in enumerate(spec['a_rows'])]
    t_slow = tl.word(r"^slow", s3 + 0.5, s3 + 1.2, before=s4)
    t_gB = tl.word(r"^grade", s4 + 1.2, s4 + 2.2, before=s5)
    t_gA = tl.word(r"^grade", s5 + 0.8, s5 + 1.4, before=s6)
    rows_b = [(no, nm, ro, tl.word(rx, s6 + 0.2 + 0.5 * j, s6 + 0.6 + 0.8 * j, before=s7)) for j, (no, nm, ro, rx) in enumerate(spec['b_rows'])]
    t_gB2 = tl.word(r"^grade", s7 - 1.2, s7 - 0.6, before=s7)
    t_gC = tl.word(r"^grade", s7 + 1.4, s7 + 2.2, before=s8)
    t_four = tl.word(r"^four|^4", s8 + 1.4, s8 + 2.2, before=s9)
    t_frac = tl.word(r"^fraction", s9 + 1.6, s9 + 2.6, before=s10)

    sh = {k: Shot(*v_) for k, v_ in {
        'hook': (ph['hook'], tuple(spec.get('hook_focus', (0.5, 0.42))), tuple(spec.get('hook_focus', (0.5, 0.42))), 1.0, 1.06),
        'label': (ph['label'], (0.42, 0.6), (0.46, 0.56), 1.0, 1.06),
        'skin': (ph['hook'], (0.40, 0.62), (0.42, 0.66), 2.1, 2.3),
        'swatch': (ph['swatch'], (0.5, 0.45), (0.5, 0.52), 1.08, 1.02),
        'olay': (ph['olay'], (0.5, 0.5), (0.54, 0.5), 1.0, 1.06),
        'ferment': (ph['ferment'], (0.55, 0.62), (0.52, 0.6), 1.5, 1.6),
        'formula': (ph['formula'], (0.5, 0.5), (0.5, 0.45), 1.3, 1.36),
        'value': (ph['value'], (0.5, 0.4), (0.5, 0.46), 1.18, 1.12),
        'take': (ph['takeaway'], (0.5, 0.5), (0.47, 0.5), 1.0, 1.05),
    }.items()}
    cuts = [(0, s2), (s2, s3), (s3, s5), (s5, s6), (s6, s7), (s7, s8), (s8, s9), (s9, s10), (s10, end)]
    shots = [sh[k] for k in ('hook', 'label', 'skin', 'swatch', 'olay', 'ferment', 'formula', 'value', 'take')]
    base = _base_factory(K, shots, cuts)

    for t in [s1, t_a, t_b, s2] + [r[3] for r in rows_a] + [s3, t_slow, s4, t_gB, s5, t_gA, s6] + [r[3] for r in rows_b] + [s7, t_gC, s8, t_four, s9, s10]:
        tl.fx(t, 'tick', 0.55)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(s8 + 0.1, 'pop', 0.8); tl.fx(s10 + 0.2, 'ding', 0.6)

    def rows_card(im, title, rows, t, t0, y0=150, sub=None):
        n = max(1, sum(1 for r in rows if t >= r[3] - 0.06)); hh = 170 + 132 * n
        t0 = max(t0, rows[0][3] - 0.25); ca = P(t, t0, 0.25)                # the card arrives with its first row (never empty)
        if ca <= 0.01: return y0 + hh
        K.glass(im, (50, y0, 1030, y0 + hh), 'dark', ca, 44)
        if '{n}' in title:                                              # header names only the rows on screen (#14)
            shown = [r[0] for r in rows if t >= r[3] - 0.06] or [rows[0][0]]
            title = title.replace('{n}', ('LINE ' + shown[0]) if len(shown) == 1 else f"LINES {shown[0]}-{shown[-1]}")
        text(im, title, 95, y0 + 75, 92, TEAL_L, 'sans:Bold', ca, 1, 'l')
        for j, (no, nm, ro, tw) in enumerate(rows):
            if t < tw - 0.06: continue
            k = P(t, tw - 0.06, 0.3); y = y0 + 200 + 132 * j
            col, lab = ROLE[ro]
            ImageDraw.Draw(im, 'RGBA').rounded_rectangle((80, y - 50, 92, y + 50), radius=6, fill=col + (int(255 * k),))
            text(im, no, 165, y, 92, AMBER if ro == 'seal' else WHITE, 'bod:700-normal', k, 1, 'c')
            text(im, nm, 240, y, 92, WHITE, 'sans:SemiBold', k, 1, 'l')
        return y0 + hh

    def role_key(im, roles, y, t, t0s):
        for j, ro in enumerate(roles):                              # one pill per row: what the coloured bars mean
            col, lab = ROLE[ro]; k = P(t, t0s[j], 0.3)
            if k <= 0.01: continue
            f = G['sans'](92, 'Bold'); w = f.getlength(lab) + 90; yy = y + j * 150
            ImageDraw.Draw(im, 'RGBA').rounded_rectangle((70, yy - 64, 70 + w, yy + 64), radius=64, fill=col + (int(240 * k),))
            text(im, lab, 70 + w / 2, yy, 92, INK, 'sans:Bold', k)

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                      # ---- hook: dry skin, both brands, VS
            K.headline(im, spec['hook'][0], 185, t, -1, 100)
            K.pill(im, spec['series'], 540, 345, 92, (40, 34, 30), WHITE, P(t, 0.4, 0.3), 'sans:Bold', 0.4)
            cx, cy = sh['hook'].point(clamp(t / max(0.01, s2)), *spec.get('ring_at', (0.36, 0.58)))
            K.ring(im, cx, cy, 150, 120, t, 0.05, d=0.7, col=AMBER)
            hA = P(t, t_a - 0.08, 0.25) * (1 - P(t, t_b - 0.08, 0.25)); hB = P(t, t_b - 0.08, 0.25)
            K.tile(im, A, 275, 1190, 430, t, -9, scale=1 + 0.07 * hA, a=1 - 0.25 * hB)
            K.tile(im, B, 805, 1190, 430, t, -9, scale=1 + 0.07 * hB, a=1 - 0.25 * hA)
            K.pill(im, "VS", 540, 1110, 92, INK, WHITE, 1.0, 'sans:Bold', 0.45)
            if A.get('price'):                                          # the stake is on screen from frame 0
                sc = 1 + 0.12 * math.sin(math.pi * clamp((t - t_a) / 0.5)) if t_a < t < t_a + 0.5 else 1
                K.pill(im, A['price'], 255, 830, int(120 * sc), INK, WHITE, 1.0, 'bod:700-normal', 0.35)
            bt = spec.get('b_tag', 'DRUGSTORE')
            sc = 1 + 0.12 * math.sin(math.pi * clamp((t - t_b) / 0.5)) if t_b < t < t_b + 0.5 else 1
            K.pill(im, bt, 755, 830, int(92 * sc), TEAL, WHITE, 1.0, 'sans:Bold', 0.25)
            if spec.get('stake'):
                st = spec['stake'] if t < t_b + 0.35 or not spec.get('stake2') else spec['stake2']
                text(im, st, 540, 520, 110, AMBER, 'bod:700-normal', 1.0, 1 + 0.06 * math.sin(math.pi * clamp((t - t_b - 0.35) / 0.4)) if t > t_b + 0.35 else 1)
        elif i == 1:                                                    # ---- La Mer's first lines land, function-coloured
            a, b = cuts[1]
            yb = rows_card(im, spec['a_title'], rows_a, t, a)
            role_key(im, ['seal', 'pull'], yb + 100, t, (rows_a[1][3], rows_a[3][3]))
            K.tile(im, A, 860, 1320, 280, t, a - 0.6)
        elif i == 2:                                                    # ---- the seal: brick wall on real skin
            a, b = cuts[2]
            hk = 1 - P(t, s4 - 0.25, 0.25)                             # the headline gives way to the evidence card
            if hk > 0.01:
                text(im, spec.get('turn', ["Petrolatum =", "a sealer"])[0], 540, 190, 130, WHITE, 'bod:600-normal', hk * P(t, a - 0.2, 0.45))
                text(im, spec.get('turn', ["Petrolatum =", "a sealer"])[1], 540, 330, 130, AMBER, 'bod:600-normal', hk * P(t, a - 0.2, 0.45))
            kb = clamp((t - a - 0.2) / 1.1); seal = clamp((t - t_slow + 0.1) / 0.8)
            ytop = _bricks(im, 60, 560, 1020, 900, kb, seal)
            for j, x in enumerate((230, 540, 850)):                     # water rising, bounced back once sealed
                ph_ = ((t - a) * 0.9 + j * 0.33) % 1.0
                if seal < 1: y = 860 - 420 * ph_
                else: y = ytop + 70 - 160 * abs(math.sin(math.pi * ph_))
                _drop(im, x, y, 26, 0.9)
            if seal >= 1: text(im, "water stays in", 540, 955, 92, WHITE, 'sans:SemiBold', P(t, t_slow + 0.7, 0.3))
            gk = P(t, s4 - 0.05, 0.35)
            if gk > 0:
                K.glass(im, (60, 140, 1020, 380), 'dark', gk, 40)
                K.chip(im, 'B', 150, 260, 116, t, t_gB - 0.1)
                text(im, "Faster repair", 245, 210, 92, WHITE, 'sans:SemiBold', gk, 1, 'l')
                text(im, "Ghadially 1992", 245, 312, 92, AMBER, 'sans:SemiBold', gk, 1, 'l')
            K.tile(im, A, 540, 1230, 300, t, a - 0.6, a=1.0)
        elif i == 3:                                                    # ---- glycerin: pulls water in (grade A)
            a, b = cuts[3]
            K.headline(im, "Glycerin =", 190, t, a - 0.2, 130)
            K.headline(im, "pulls water in", 330, t, a - 0.2, 130, color=TEAL_L)
            for j in range(5):                                          # drops drawn toward the swatch
                ph_ = ((t - a) * 0.8 + j * 0.2) % 1.0
                x = 140 + 200 * j; y = 560 + 300 * inout(ph_)
                _drop(im, x, y, 22, 0.85 * (1 - ph_ * 0.6))
            gk = P(t, t_gA - 0.15, 0.3)
            K.glass(im, (60, 870, 1020, 1110), 'dark', gk, 40)
            K.chip(im, 'A', 150, 990, 116, t, t_gA - 0.1)
            text(im, "Many trials", 245, 940, 92, WHITE, 'sans:SemiBold', gk, 1, 'l')
            text(im, "Fluhr 2008", 245, 1042, 92, TEAL_L, 'sans:SemiBold', gk, 1, 'l')
            K.tile(im, A, 260, 1380, 320, t, a - 0.6, product=None)
            K.tile(im, B, 820, 1380, 320, t, a - 0.6, product=None)
            K.pill(im, "BOTH", 540, 1400, 92, TEAL, WHITE, P(t, a + 0.4, 0.3), 'sans:Bold', 0.3)
        elif i == 4:                                                    # ---- Olay's first lines
            a, b = cuts[4]
            yb = rows_card(im, spec['b_title'], rows_b, t, a)
            nk = P(t, rows_b[-1][3] + 0.5, 0.3)
            if nk > 0:
                K.glass(im, (60, yb + 40, 1020, yb + 280), 'dark', nk, 40)
                K.chip(im, 'B', 150, yb + 160, 116, t, t_gB2 - 0.1)
                text(im, spec['b_note'][0], 245, yb + 110, 92, WHITE, 'sans:SemiBold', nk, 1, 'l')
                text(im, spec['b_note'][1], 245, yb + 212, 92, (112, 196, 140), 'sans:SemiBold', nk, 1, 'l')
            K.tile(im, B, 540, 1310, 340, t, a - 0.6)
        elif i == 5:                                                    # ---- La Mer's ferment: brand data only (C)
            a, b = cuts[5]
            K.headline(im, "Seaweed ferment?", 200, t, a - 0.2, 124)
            gk = P(t, a + 0.3, 0.3)
            K.glass(im, (60, 330, 1020, 640), 'dark', gk, 40)
            K.chip(im, 'C', 150, 485, 116, t, t_gC - 0.1)
            text(im, "Brand studies", 245, 430, 96, WHITE, 'sans:SemiBold', gk, 1, 'l')
            text(im, "only", 245, 540, 92, (224, 214, 198), 'sans:SemiBold', gk, 1, 'l')
            text(im, "C = brand data", 540, 730, 92, WHITE, 'sans:SemiBold', P(t, t_gC + 0.1, 0.3))
            K.tile(im, A, 540, 1170, 520, t, a - 0.6)
        elif i == 6:                                                    # ---- best formula: very dry skin
            a, b = cuts[6]
            K.headline(im, spec['formula_for'], 190, t, a - 0.3, 124)
            K.pill(im, "BEST FORMULA", 540, 350, 92, AMBER_D, WHITE, P(t, a + 0.15, 0.3), 'sans:Bold', 0.4)
            K.tile(im, A, 540, 830, 560, t, a - 0.6)
            fk = P(t, t_four - 0.1, 0.35)
            K.glass(im, (60, 1225, 1020, 1470), 'dark', fk, 40)
            text(im, spec['formula_why'][0], 540, 1290, 104, AMBER, 'bod:700-normal', fk)
            text(im, spec['formula_why'][1], 540, 1400, 92, WHITE, 'sans:SemiBold', fk)
        elif i == 7:                                                    # ---- best value
            a, b = cuts[7]
            K.headline(im, spec['value_for'], 190, t, a - 0.3, 124)
            K.pill(im, "BEST VALUE", 540, 350, 92, TEAL, WHITE, P(t, a + 0.1, 0.3), 'sans:Bold', 0.5)
            K.tile(im, B, 540, 830, 560, t, a - 0.6)
            vk = P(t, a + 0.5, 0.35)
            K.glass(im, (60, 1225, 1020, 1470), 'dark', vk, 40)
            t_n = tl.word(r"^niacin", a + 1.0, a + 1.6, before=b)
            text(im, spec['value_why'][0], 540, 1290, 92, TEAL_L, 'sans:Bold', vk)
            text(im, spec['value_why'][1], 540, 1400, 92, (112, 196, 140), 'sans:Bold', P(t, t_n - 0.1, 0.35))
            sw = clamp((t - t_frac + 0.2) / 0.8)                       # highlight sweep on 'a fraction of the price'
            if 0 < sw < 1:
                x = 60 + 960 * inout(sw); ImageDraw.Draw(im, 'RGBA').rectangle((x - 30, 1230, x + 30, 1465), fill=(255, 255, 255, 60))
        else:                                                           # ---- YOUR TAKEAWAY (cream) + question + big jars
            take_card(K, G, im, spec, tl, t, cuts[8][0], A, B)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f


# ====================================================================== DV-2 'label tally'
def layout_DV2(spec, tl, G):
    """count what each label brings: one tally row per scene (both bottles + their counts pop on the spoken number),
    each over its own real photo with its own overlay (ceramide 'mortar' filling the gaps between skin cells on a real
    cheek; seed/fruit oils landing as line-numbered chips over golden oil; peptide/TFC8 grade C over a cream jar),
    then a two-sided verdict and the takeaway card"""
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']; T = spec['tally']
    s1, s2, s3, s4, s5, s6, s7, s8, s9, s10 = (S(i) for i in range(1, 11))
    t_a = tl.word(spec.get('a_word', r"^augustinus|^bader"), 0.4, s1 + 0.2, before=s2)
    t_b = tl.word(spec.get('b_word', r"^vanicream|^vani"), t_a + 0.8, t_a + 2.0, before=s2)
    tv = [(tl.word(r['word_a'], a0 + 0.6, a0 + 1.6, before=b0), tl.word(r['word_b'], a0 + 1.2, a0 + 2.6, before=b0))
          for r, (a0, b0) in zip(T, ((s3, s4), (s5, s6), (s7, s8)))]
    t_gB1 = tl.word(r"^grade", s4 + 1.5, s4 + 2.6, before=s5)
    oil_t = [tl.word(rx, s5 + 1.0 + 0.4 * j, s5 + 1.6 + 0.5 * j, before=s6) for j, (_, _, rx) in enumerate(spec['oils'])]
    t_gB2 = tl.word(r"^grade", s6 + 2.5, s6 + 3.6, before=s7)
    t_gC = tl.word(r"^grade", s7 + 2.0, s7 + 3.0, before=s8)

    sh = {k: Shot(*v_) for k, v_ in {
        'hook': (ph['hook'], tuple(spec.get('hook_focus', (0.5, 0.45))), tuple(spec.get('hook_focus', (0.5, 0.45))), 1.08, 1.14),
        'board': (ph['board'], (0.55, 0.5), (0.5, 0.5), 1.05, 1.0),
        'cer': (ph['cer'], tuple(spec.get('cheek', (0.35, 0.62))), tuple(spec.get('cheek', (0.35, 0.62))), 1.9, 2.05),
        'oils': (ph['oils'], (0.5, 0.5), (0.56, 0.5), 1.0, 1.06),
        'pep': (ph['pep'], (0.6, 0.45), (0.6, 0.5), 1.25, 1.18),
        'formula': (ph['verdict'], (0.45, 0.6), (0.5, 0.6), 1.15, 1.08),
        'value': (ph['hook'], (0.5, 0.42), (0.5, 0.4), 1.35, 1.42),
        'take': (ph['takeaway'], (0.5, 0.5), (0.47, 0.5), 1.0, 1.05),
    }.items()}
    cuts = [(0, s2), (s2, s3), (s3, s5), (s5, s7), (s7, s8), (s8, s9), (s9, s10), (s10, end)]
    shots = [sh[k] for k in ('hook', 'board', 'cer', 'oils', 'pep', 'formula', 'value', 'take')]
    base = _base_factory(K, shots, cuts)

    for t in [s1, t_a, t_b, s2, s3] + [x for p in tv for x in p] + [s4, t_gB1, s5] + oil_t + [s6, t_gB2, s7, t_gC, s8, s9, s10]:
        tl.fx(t, 'tick', 0.55)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(s8 + 0.1, 'pop', 0.8); tl.fx(s10 + 0.2, 'ding', 0.6)

    def row_card(im, j, t, t0, y0=120):
        """tally row: label, then each bottle with its count (pops on the spoken number, never counts up)"""
        r = T[j]; ca = P(t, t0, 0.3)
        K.glass(im, (50, y0, 1030, y0 + 520), 'dark', ca, 44)
        text(im, r['label'], 540, y0 + 70, 92, TEAL_L, 'sans:Bold', ca)
        K.tile(im, A, 200, y0 + 300, 220, t, t0 - 0.6, product=None, wmax=250)
        K.tile(im, B, 660, y0 + 300, 220, t, t0 - 0.6, product=None, wmax=250)
        for x, v, tw, win in ((420, r['a'], tv[j][0], r['a'] > r['b']), (900, r['b'], tv[j][1], r['b'] > r['a'])):
            k = P(t, tw - 0.05, 0.25)
            if k <= 0:
                text(im, "?", x, y0 + 300, 150, (150, 140, 128), 'bod:700-normal', ca); continue
            sc = 1 + 0.15 * math.sin(math.pi * clamp((t - tw) / 0.45)) if tw < t < tw + 0.45 else 1
            text(im, str(v), x, y0 + 300, 170, AMBER if win else WHITE, 'bod:700-normal', k, sc)

    def cells(im, t, k_fill, y0=640, y1=1080):
        """skin cells ('bricks') drawn as rounded outlines; the gaps between them fill with teal lipid 'mortar'"""
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        cw, ch, gap = 190, 74, 18; r = 0
        y = y0
        while y + ch <= y1:
            x = -(cw // 2) * (r % 2) + 40
            while x < W - 40:
                if k_fill > 0:
                    d.rounded_rectangle((max(40, x - gap / 2), y - gap / 2, min(W - 40, x + cw + gap / 2), y + ch + gap / 2), radius=14,
                                        fill=TEAL_L + (int(170 * k_fill),))
                x += cw + gap
            x = -(cw // 2) * (r % 2) + 40
            while x < W - 40:
                d.rounded_rectangle((max(40, x), y, min(W - 40, x + cw), y + ch), radius=12, fill=(250, 240, 226, 120), outline=(255, 255, 255, 230), width=3)
                x += cw + gap
            y += ch + gap; r += 1
        im.alpha_composite(ov)

    def evid(im, g, l1, l2, t, t0, y=1230):
        gk = P(t, t0 - 0.15, 0.3)
        if gk <= 0: return
        K.glass(im, (60, y, 1020, y + 240), 'dark', gk, 40)
        K.chip(im, g, 150, y + 120, 116, t, t0 - 0.1)
        text(im, l1, 245, y + 70, 92, WHITE, 'sans:SemiBold', gk, 1, 'l')
        text(im, l2, 245, y + 172, 92, AMBER if g == 'B' else (200, 200, 192), 'sans:SemiBold', gk, 1, 'l')

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                      # ---- hook: the concern + both bottles, VS
            K.headline(im, spec['hook'][0], 185, t, -1, 100)
            hA = P(t, t_a - 0.08, 0.25) * (1 - P(t, t_b - 0.08, 0.25)); hB = P(t, t_b - 0.08, 0.25)
            K.tile(im, A, 275, 1180, 440, t, -9, scale=1 + 0.07 * hA, a=1 - 0.25 * hB)
            K.tile(im, B, 805, 1180, 440, t, -9, scale=1 + 0.07 * hB, a=1 - 0.25 * hA)
            K.pill(im, "VS", 540, 1100, 92, INK, WHITE, 1.0, 'sans:Bold', 0.45)
            sc = 1 + 0.12 * math.sin(math.pi * clamp((t - t_a) / 0.5)) if t_a < t < t_a + 0.5 else 1
            K.pill(im, A['price'], 255, 800, int(120 * sc), INK, WHITE, 1.0, 'bod:700-normal', 0.35)
            sc = 1 + 0.12 * math.sin(math.pi * clamp((t - t_b) / 0.5)) if t_b < t < t_b + 0.5 else 1
            K.pill(im, spec.get('b_tag', 'DRUGSTORE'), 755, 800, int(92 * sc), TEAL, WHITE, 1.0, 'sans:Bold', 0.25)
            if spec.get('stake'): text(im, spec['stake'], 540, 330, 110, AMBER, 'bod:700-normal', 1.0)
        elif i == 1:                                                    # ---- the board: 3 rows, counts hidden
            a, b = cuts[1]
            K.headline(im, "Count what", 180, t, a - 0.2, 124)
            K.headline(im, "each label brings", 310, t, a - 0.2, 110, color=AMBER)
            ca = P(t, a + 0.1, 0.3)
            K.glass(im, (50, 420, 1030, 1150), 'dark', ca, 44)
            for j, r in enumerate(T):
                k = P(t, a + 0.25 + 0.3 * j, 0.3); y = 520 + 225 * j
                text(im, r['label'], 540, y, 92, TEAL_L, 'sans:Bold', k)
                text(im, "?    vs    ?", 540, y + 105, 92, (200, 190, 176), 'sans:SemiBold', k)
            K.tile(im, A, 290, 1330, 280, t, a - 0.6, product=None)
            K.tile(im, B, 790, 1330, 280, t, a - 0.6, product=None)
        elif i == 2:                                                    # ---- ceramides: mortar fills the gaps on real skin
            a, b = cuts[2]
            row_card(im, 0, t, a)
            kf = clamp((t - tv[0][1] + 0.1) / 0.9)
            cells(im, t, kf, 700, 1040)
            text(im, "They fill the gaps", 540, 1140, 92, WHITE, 'sans:SemiBold', P(t, tv[0][1] + 0.4, 0.3))
            evid(im, 'B', "Studied: eczema-", "prone skin", t, t_gB1)
        elif i == 3:                                                    # ---- seed and fruit oils land, line-numbered
            a, b = cuts[3]
            row_card(im, 1, t, a)
            for j, (nm, no, _) in enumerate(spec['oils']):
                k = P(t, oil_t[j] - 0.06, 0.3)
                if k <= 0: continue
                y = 720 + 122 * j
                K.glass(im, (90, y - 55, 990, y + 55), 'dark', k, 30)
                ImageDraw.Draw(im, 'RGBA').rounded_rectangle((110, y - 38, 122, y + 38), radius=6, fill=(214, 150, 70, int(255 * k)))
                text(im, nm, 150, y, 92, WHITE, 'sans:SemiBold', k, 1, 'l')
                text(im, no, 960, y, 92, AMBER, 'bod:700-normal', k, 1, 'r')
            evid(im, 'B', "Sunflower oil:", "Danby 2013", t, t_gB2)
        elif i == 4:                                                    # ---- peptides + TFC8: brand data only
            a, b = cuts[4]
            row_card(im, 2, t, a)
            gk = P(t, a + 0.9, 0.3)
            if gk > 0:
                K.glass(im, (60, 700, 1020, 940), 'dark', gk, 40)
                text(im, "TFC8 complex", 540, 760, 100, WHITE, 'bod:700-normal', gk)
                text(im, "Bader's own blend", 540, 870, 92, (224, 214, 198), 'sans:SemiBold', gk)
            evid(im, 'C', "Brand studies", "only", t, t_gC, y=1010)
        elif i == 5:                                                    # ---- best formula: weak barrier
            a, b = cuts[5]
            K.headline(im, "Weak barrier:", 190, t, a - 0.3, 124)
            K.pill(im, "BEST FORMULA", 540, 350, 92, AMBER_D, WHITE, P(t, a + 0.15, 0.3), 'sans:Bold', 0.4)
            K.tile(im, B, 540, 840, 580, t, a - 0.6)
            fk = P(t, a + 0.7, 0.35)
            K.glass(im, (60, 1245, 1020, 1465), 'dark', fk, 40)
            text(im, "5 ceramides", 540, 1300, 104, AMBER, 'bod:700-normal', fk)
            text(im, "Nos. 9-13", 540, 1405, 92, WHITE, 'sans:SemiBold', P(t, a + 1.6, 0.35))
        elif i == 6:                                                    # ---- best for oil-loving dry skin: Bader
            a, b = cuts[6]
            K.headline(im, "Oil-loving dry skin:", 190, t, a - 0.3, 100)
            K.pill(im, "BEST FOR YOU", 540, 350, 92, TEAL, WHITE, P(t, a + 0.15, 0.3), 'sans:Bold', 0.4)
            K.tile(im, A, 540, 840, 580, t, a - 0.6)
            fk = P(t, a + 0.7, 0.35)
            K.glass(im, (60, 1245, 1020, 1465), 'dark', fk, 40)
            text(im, "5 seed & fruit oils", 540, 1300, 100, TEAL_L, 'bod:700-normal', fk)
            text(im, "sunflower No. 3", 540, 1405, 92, WHITE, 'sans:SemiBold', P(t, a + 1.8, 0.35))
        else:                                                           # ---- YOUR TAKEAWAY (cream)
            take_card(K, G, im, spec, tl, t, cuts[7][0], A, B)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f


# ====================================================================== DV-3 'line two face-off'
def layout_DV3(spec, tl, G):
    """split screen, one half per bottle: line 1 (water) gets struck off on both halves, line 2 flips over as a card;
    then each line-2 ingredient gets its own full-frame scene with its evidence (frosted chip over a real photo), a
    two-sided verdict and the takeaway card"""
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']
    s1, s2, s3, s4, s5, s6, s7, s8, s9, s10 = (S(i) for i in range(1, 11))
    t_a = tl.word(r"^est|^lauder", 0.5, s1 + 0.2, before=s2)
    t_b = tl.word(r"^cera", t_a + 0.8, t_a + 2.0, before=s2)
    t_w = tl.word(r"^water", s2 + 0.8, s2 + 1.4, before=s3)
    t_l2 = tl.word(r"^two|^2", s3 + 0.3, s3 + 0.6, before=s4)
    t_bif = tl.word(r"^bifida", s4 + 1.0, s4 + 1.4, before=s5)
    t_bac = tl.word(r"^bacteria", s4 + 2.5, s4 + 3.2, before=s5)
    t_gB1 = tl.word(r"^grade", s5 + 3.5, s5 + 4.5, before=s6)
    t_nia = tl.word(r"^niacin", s6 + 1.0, s6 + 1.4, before=s7)
    t_cer = tl.word(r"^ceramide", s6 + 2.2, s6 + 2.8, before=s7)
    t_gB2 = tl.word(r"^grade", s7 + 2.0, s7 + 3.0, before=s8)
    t_q = tl.word(r"^quarter", s9 + 2.0, s9 + 3.0, before=s10)

    sh = {k: Shot(*v_) for k, v_ in {
        'hook': (ph['hook'], tuple(spec.get('hook_focus', (0.45, 0.36))), tuple(spec.get('hook_focus', (0.45, 0.36))), 1.08, 1.14),
        'line': (ph['line'], (0.5, 0.5), (0.5, 0.46), 1.0, 1.05),
        'lysate': (ph['lysate'], (0.5, 0.55), (0.5, 0.5), 1.05, 1.0),
        'skin': (ph['skin'], tuple(spec.get('skin_focus', (0.5, 0.42))), tuple(spec.get('skin_focus', (0.5, 0.42))), 1.15, 1.22),
        'formula': (ph['hook'], (0.42, 0.3), (0.44, 0.3), 1.6, 1.66),
        'value': (ph['verdict'], (0.5, 0.45), (0.5, 0.5), 1.2, 1.12),
        'take': (ph['takeaway'], (0.5, 0.5), (0.47, 0.5), 1.0, 1.05),
    }.items()}
    cuts = [(0, s2), (s2, s4), (s4, s6), (s6, s8), (s8, s9), (s9, s10), (s10, end)]
    shots = [sh[k] for k in ('hook', 'line', 'lysate', 'skin', 'formula', 'value', 'take')]
    base = _base_factory(K, shots, cuts)

    for t in [s1, t_a, t_b, s2, t_w, s3, t_l2, s4, t_bif, t_bac, s5, t_gB1, s6, t_nia, t_cer, s7, t_gB2, s8, s9, t_q, s10]:
        tl.fx(t, 'tick', 0.55)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(t_l2 + 0.05, 'pop', 0.8); tl.fx(s10 + 0.2, 'ding', 0.6)

    def flip_card(im, cx, y, w, h, t, t0, front, back_, col):
        """a card that squashes shut and opens on its back face at t0 (flip); front/back = (big, small)"""
        k = clamp((t - t0) / 0.4); sx = abs(math.cos(math.pi * k)); face = back_ if k >= 0.5 else front
        ww = max(8, w * sx)
        K.glass(im, (cx - ww / 2, y, cx + ww / 2, y + h), 'cream' if k >= 0.5 else 'dark', 1.0, 32)
        if sx > 0.35:
            text(im, face[0], cx, y + h * 0.36, 92, col if k >= 0.5 else WHITE, 'sans:Bold', 1.0, sx)
            text(im, face[1], cx, y + h * 0.72, 120 if face[1] == "?" else 92, INK if k >= 0.5 else (220, 210, 196), 'bod:700-normal', 1.0, sx)

    def evid(im, g, l1, l2, t, t0, y=1230):
        gk = P(t, t0 - 0.15, 0.3)
        if gk <= 0: return
        K.glass(im, (60, y, 1020, y + 240), 'dark', gk, 40)
        K.chip(im, g, 150, y + 120, 116, t, t0 - 0.1)
        text(im, l1, 245, y + 70, 92, WHITE, 'sans:SemiBold', gk, 1, 'l')
        text(im, l2, 245, y + 172, 92, AMBER, 'sans:SemiBold', gk, 1, 'l')

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                      # ---- hook
            for j, ln in enumerate(spec['hook']): K.headline(im, ln, 170 + 130 * j, t, -1, 124)
            hA = P(t, t_a - 0.08, 0.25) * (1 - P(t, t_b - 0.08, 0.25)); hB = P(t, t_b - 0.08, 0.25)
            K.tile(im, A, 275, 1190, 440, t, -9, scale=1 + 0.07 * hA, a=1 - 0.25 * hB)
            K.tile(im, B, 805, 1190, 440, t, -9, scale=1 + 0.07 * hB, a=1 - 0.25 * hA)
            K.pill(im, "VS", 540, 1110, 92, INK, WHITE, 1.0, 'sans:Bold', 0.45)
            for x, pr, tw in ((275, A['price'], t_a), (805, B['price'], t_b)):
                sc = 1 + 0.12 * math.sin(math.pi * clamp((t - tw) / 0.5)) if tw < t < tw + 0.5 else 1
                K.pill(im, pr, x, 795, int(116 * sc), INK, WHITE, 1.0, 'bod:700-normal', 0.35)
            if spec.get('stake'): text(im, spec['stake'], 540, 470, 110, AMBER, 'bod:700-normal', 1.0)
        elif i == 1:                                                    # ---- split: strike line 1, flip line 2
            a, b = cuts[1]
            d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((537, 0, 543, H), fill=CREAM + (230,))
            for cx, pr in ((270, A), (810, B)):
                K.tile(im, pr, cx, 420, 330, t, a - 0.6, product=None, wmax=330)
                ck = P(t, a + 0.2, 0.3)
                K.glass(im, (cx - 235, 690, cx + 235, 900), 'dark', ck, 32)
                text(im, "LINE 1", cx, 750, 92, (200, 190, 176), 'sans:Bold', ck)
                text(im, "Water", cx, 845, 92, WHITE, 'bod:700-normal', ck)
                sk = clamp((t - t_w + 0.05) / 0.35)
                if sk > 0: d.line([(cx - 200, 800), (cx - 200 + 400 * sk, 800)], fill=(190, 60, 50, 255), width=10)
                if t >= s3 - 0.1:
                    flip_card(im, cx, 960, 470, 250, t, t_l2, ("LINE 2", "?"), ("LINE 2", "?"), TEAL)
            if t >= s3 - 0.1:
                text(im, "next biggest", 540, 1300, 100, AMBER, 'bod:700-normal', P(t, s3 + 0.2, 0.3))
        elif i == 2:                                                    # ---- Estee Lauder's line 2: the lysate
            a, b = cuts[2]
            K.tile(im, A, 830, 420, 360, t, a - 0.6)
            ck = P(t, a + 0.1, 0.3)
            K.glass(im, (50, 200, 620, 680), 'cream', ck, 40)
            text(im, "LINE 2", 90, 270, 92, TEAL, 'sans:Bold', ck, 1, 'l')
            bk = P(t, t_bif - 0.08, 0.3)
            if bk < 1: text(im, "?", 335, 470, 200, (150, 140, 128), 'bod:700-normal', ck * (1 - bk))
            text(im, "Bifida", 90, 395, 120, INK, 'bod:700-normal', bk, 1, 'l')
            text(im, "ferment", 90, 505, 100, INK, 'bod:700-normal', bk, 1, 'l')
            text(im, "lysate", 90, 600, 100, INK, 'bod:700-normal', bk, 1, 'l')
            rk = P(t, t_bac - 0.1, 0.3)
            if rk > 0:
                K.pill(im, "from bacteria", 540, 790, 92, TEAL, WHITE, rk, 'sans:Bold', 0.4)
            lk = P(t, s5 + 0.3, 0.3)
            if lk > 0:
                K.glass(im, (60, 920, 1020, 1150), 'dark', lk, 40)
                text(im, "10% cream, 2 months:", 540, 980, 92, WHITE, 'sans:SemiBold', lk)
                text(im, "less sensitivity", 540, 1090, 100, AMBER, 'bod:700-normal', lk)
            evid(im, 'B', "Guéniche 2010", "n = 66, RCT", t, t_gB1, y=1220)
        elif i == 3:                                                    # ---- CeraVe's line 2: niacinamide + ceramides
            a, b = cuts[3]
            K.tile(im, B, 830, 420, 360, t, a - 0.6)
            ck = P(t, a + 0.1, 0.3)
            K.glass(im, (50, 200, 620, 680), 'cream', ck, 40)
            text(im, "LINE 2", 90, 270, 92, TEAL, 'sans:Bold', ck, 1, 'l')
            nk = P(t, t_nia - 0.08, 0.3)
            if nk < 1: text(im, "?", 335, 470, 200, (150, 140, 128), 'bod:700-normal', ck * (1 - nk))
            text(im, "Niacin-", 90, 400, 120, INK, 'bod:700-normal', nk, 1, 'l')
            text(im, "amide", 90, 520, 120, INK, 'bod:700-normal', nk, 1, 'l')
            kc = P(t, t_cer - 0.1, 0.3)
            if kc > 0:
                K.glass(im, (60, 760, 1020, 980), 'dark', kc, 40)
                text(im, "+ 3 ceramides", 540, 820, 100, WHITE, 'bod:700-normal', kc)
                text(im, "lines 8, 9 and 11", 540, 925, 92, TEAL_L, 'sans:SemiBold', kc)
            evid(im, 'B', "Less water loss", "Soma 2005", t, t_gB2, y=1100)
        elif i == 4:                                                    # ---- best formula: reactive skin -> EL
            a, b = cuts[4]
            K.headline(im, "Reactive skin:", 190, t, a - 0.3, 124)
            K.pill(im, "BEST FORMULA", 540, 350, 92, AMBER_D, WHITE, P(t, a + 0.15, 0.3), 'sans:Bold', 0.4)
            K.tile(im, A, 540, 830, 560, t, a - 0.6)
            fk = P(t, a + 0.9, 0.35)
            K.glass(im, (60, 1225, 1020, 1470), 'dark', fk, 40)
            text(im, "Line 2: the lysate", 540, 1290, 96, AMBER, 'bod:700-normal', fk)
            text(im, "% not stated", 540, 1400, 92, WHITE, 'sans:SemiBold', P(t, a + 2.2, 0.35))
        elif i == 5:                                                    # ---- best value: CeraVe
            a, b = cuts[5]
            K.headline(im, "Every night:", 190, t, a - 0.3, 124)
            K.pill(im, "BEST VALUE", 540, 350, 92, TEAL, WHITE, P(t, a + 0.1, 0.3), 'sans:Bold', 0.5)
            K.tile(im, B, 540, 830, 560, t, a - 0.6)
            vk = P(t, a + 0.5, 0.35)
            K.glass(im, (60, 1225, 1020, 1470), 'dark', vk, 40)
            text(im, f"{B['price']} vs {A['price']}", 540, 1290, 104, TEAL_L, 'bod:700-normal', vk)
            text(im, "same 1.7 oz", 540, 1400, 92, WHITE, 'sans:SemiBold', P(t, t_q - 0.3, 0.3))
        else:                                                           # ---- YOUR TAKEAWAY
            take_card(K, G, im, spec, tl, t, cuts[6][0], A, B)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
