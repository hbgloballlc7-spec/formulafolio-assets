"""Layout S6H 'dose ruler' (Jan 1 2027, azelaic myth; week Jan 4-10 format experiment). Based on S6E machinery (hard cuts
held 0.7-1.7 s, photo punch + tile step mid-composition, <= 2.95 s takeaway + one end card), TWO products (same stated %).
New beats: (1) a DOSE RULER 0-25 % where both bottles sit on their label % and the trial doses land as chips on the word;
(2) a 'wrong way -> fix' card: a red X on the myth line, then a green check on the true line.

spec: photos {hook, lineup, ruler, proof, fix, takeaway}; products a/b {slug, brand, product, pct, size}; `hook` [2 lines],
`hook_tag`; `ruler` {title, label_v, marks [[v, top, sub]], vmax}; `proof` {cards [[title, l1, l2, grade]]};
`fix` {wrong, right [2 lines]}; `takeaway` [<= 2 lines]; `end_picks` [2 x {key?, title, lines}].
Sentences (6): brands + label %, lineup, ruler (trial doses), trial card, wrong->fix, takeaway."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE
from v3_s6e import _cropper, _shadow

OX = (166, 50, 44)
GOLD = (250, 226, 190)
GREEN = (46, 125, 82)
MUTED = (224, 214, 198)


def layout_S6H(spec, tl, G):
    G2 = dict(G); G2['pack'] = _cropper(G['pack'])
    K = v4b.Kit(G2); text = K.text; S = tl.s; end = tl.end; Wd = tl.word
    ph = spec['photos']; PR = {k: spec[k] for k in ('a', 'b')}
    s1, s2, s3, s4, s5 = (S(i) for i in range(1, 6))
    t15 = Wd(r"fifteen|^15", s2 + 0.5, s2 + 1.2, before=s3)
    t20 = Wd(r"twenty|^20", t15 + 0.3, t15 + 1.0, before=s3)
    t_not = Wd(r"^not$|^not\b", s4 + 1.0, s4 + 1.5, before=s5)
    take = min(max(s5, end - spec.get('take_max', 2.95)), end - 2.5)
    R, PF, FX = spec['ruler'], spec['proof'], spec['fix']
    C = [(0.0, 'H1', 'hook', (0.5, 0.42), 1.08), (0.72, 'H2', 'hook', (0.38, 0.34), 1.5), (1.42, 'H3', 'hook', (0.62, 0.58), 1.3),
         (s1, 'L1', 'lineup', (0.45, 0.5), 1.15),
         (s2, 'R1', 'ruler', (0.5, 0.5), 1.05), (t15 - 0.05, 'R2', 'ruler', (0.62, 0.40), 1.4), (t20 - 0.05, 'R3', 'lineup', (0.35, 0.62), 1.35),
         (s3, 'P1', 'proof', (0.45, 0.45), 1.1), (s3 + max(0.9, (s4 - s3) / 2), 'P2', 'proof', (0.62, 0.35), 1.45),
         (s4, 'X1', 'fix', (0.5, 0.45), 1.1), (max(t_not - 0.05, s4 + 0.8), 'X2', 'hook', (0.35, 0.65), 1.45),
         (take, 'K1', 'takeaway', (0.5, 0.40), 1.05), (take + spec.get('k1_len', 1.2), 'K2', 'lineup', (0.55, 0.45), 1.4)]
    C = sorted(C, key=lambda c: c[0])
    # split any composition longer than 1.7 s into two (photo refocus), so the shot list changes every <= 1.8 s
    out = []
    for j, c in enumerate(C):
        nxt = C[j + 1][0] if j + 1 < len(C) else end
        out.append(c)
        if nxt - c[0] > 1.75 and c[1][0] not in 'K':
            out.append(((c[0] + nxt) / 2, c[1] + 'b', c[2], (1 - c[3][0], c[3][1] + 0.05), c[4] * 1.18))
    C = out
    starts = [c[0] for c in C] + [end + 1]
    shots = [Shot(ph[c[2]], c[3], (c[3][0] + 0.015, c[3][1] - 0.01), c[4], c[4] * 1.04, bright=1.12 if c[2] == 'hook' else 1.0) for c in C]
    for i, c in enumerate(C[1:], 1): tl.fx(c[0] - 0.08, 'whoosh' if c[1][0] != C[i - 1][1][0] else 'tick', 0.6)
    tl.fx(t15, 'slam', 0.55); tl.fx(t20, 'slam', 0.55); tl.fx(t_not, 'slam', 0.55); tl.fx(take + 0.1, 'ding', 0.6)

    def ci(t):
        for j in range(len(C)):
            if t < starts[j + 1]: return j
        return len(C) - 1

    IM = [None]; SC = [1.0]

    def tile(k, x, cy, h, w, bs=50, damp=False):
        return K.tile(IM[0], PR[k], x, cy, h, 99, -9, bsize=bs, wmax=w, pmax=w, scale=1 + (SC[0] - 1) * (0.25 if damp else 1))

    def pair(cy, h, w, pills=False, gap=0):
        for k, x, dy in (('a', 290 - gap, 0), ('b', 790 + gap, -20)):
            bx = tile(k, x, cy + dy, h, w, 54, True)
            if pills: K.pill(IM[0], PR[k]['pct'], x, bx[3] + 80, 96, TEAL, WHITE, 1, 'bod:700-normal', 0.32)

    def card(y1, tone='dark', y0=130): K.glass(IM[0], (50, y0, 1030, y1), tone, 1.0, 44)

    def ruler(y, t, stage):
        d = ImageDraw.Draw(IM[0], 'RGBA'); x0, x1 = 110, 970; vmax = R.get('vmax', 25); X = lambda v: x0 + (x1 - x0) * v / vmax
        d.rounded_rectangle((x0, y - 16, x1, y + 16), radius=16, fill=(218, 208, 192, 255))
        for v in range(0, vmax + 1, 5):
            d.line([(X(v), y - 30), (X(v), y + 30)], fill=(120, 110, 100, 255), width=4)
        lv = R.get('label_v', 10)
        d.rounded_rectangle((X(lv) - 10, y - 40, X(lv) + 10, y + 40), radius=8, fill=TEAL + (255,))
        text(IM[0], f"{lv}%", X(lv), y + 92, 96, TEAL, 'bod:700-normal', 1)
        text(IM[0], R.get('label_sub', 'BOTH BOTTLES'), x0, y + 190, 92, TEAL, 'sans:Bold', 1, 1, 'l')
        for q, (v, lab) in enumerate(R['marks']):       # trial doses land on the word; labels stack above the bar
            if stage <= q: continue
            a = P(t, (t15, t20)[q], 0.12) if stage == q + 1 else 1.0
            d.rounded_rectangle((X(v) - 10, y - 40, X(v) + 10, y + 40), radius=8, fill=OX + (int(255 * a),))
            yy = y - 110 - q * 115
            d.line([(X(v), y - 44), (X(v), yy + 46)], fill=OX + (int(200 * a),), width=5)
            if q == 0: text(IM[0], lab, X(v) - 10, yy, 96, OX, 'bod:700-normal', a, 1, 'r')
            else: text(IM[0], lab, X(v) + 10, yy, 96, OX, 'bod:700-normal', a, 1, 'l') if X(v) + 10 + 96 * 0.55 * len(lab) < 1010 else text(IM[0], lab, 1000, yy, 96, OX, 'bod:700-normal', a, 1, 'r')

    def mark(cx, cy, ok, r=58):
        d = ImageDraw.Draw(IM[0], 'RGBA')
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(GREEN if ok else OX) + (255,))
        if ok: d.line([(cx - 28, cy + 2), (cx - 6, cy + 26), (cx + 30, cy - 24)], fill=WHITE + (255,), width=14, joint='curve')
        else:
            d.line([(cx - 24, cy - 24), (cx + 24, cy + 24)], fill=WHITE + (255,), width=14)
            d.line([(cx - 24, cy + 24), (cx + 24, cy - 24)], fill=WHITE + (255,), width=14)

    def f(t):
        j = ci(t); a = starts[j]; b = starts[j + 1]; nm = C[j][1]; base_nm = nm.rstrip('b') if len(nm) > 2 else nm
        u = clamp((t - a) / max(0.01, min(b, end) - a))
        mid = a + (min(b, end) - a) / 2
        lng = min(b, end) - a > 1.05 and t > mid
        z = 1.0 + 0.08 * inout((t - mid) / 0.2) if lng else 1.0
        SC[0] = 1.0 + 0.07 * inout((t - mid) / 0.2) if lng else 1.0
        im = K.base(shots[j], u, t, top=spec.get('hook_top', 640) if nm[0] == 'H' else 640, bot=560, extra=z,
                    dark=spec.get('hook_dark', 0.62) if nm[0] == 'H' else 0.62)
        IM[0] = im
        if nm[0] == 'H':                                   # ---- the claim + both brands
            for q, ln in enumerate(spec['hook']):
                hs = spec.get('hook_size', 100)
                shd = _shadow(G['_txt'], ln, hs)
                im.alpha_composite(shd, (int(W / 2 - shd.width / 2), int(190 + q * 116 - shd.height / 2)))
                text(im, ln, W / 2, 190 + q * 116, hs, WHITE if q < len(spec['hook']) - 1 else GOLD, 'bod:700-normal', 1)
            K.pill(im, spec['hook_tag'], W / 2, 190 + len(spec['hook']) * 116 + 14, 96, OX, WHITE, 1, 'sans:Bold', 0.35)
            if nm == 'H1': pair(990, 700, 440, pills=True)
            elif nm == 'H2':
                tile('a', 330, 1000, 760, 560, 60); K.pill(im, PR['a']['pct'], 820, 760, 150, TEAL, WHITE, 1, 'bod:700-normal', 0.3)
                tile('b', 830, 1290, 340, 300, 50)
            else:
                tile('b', 750, 1000, 760, 560, 60); K.pill(im, PR['b']['pct'], 250, 760, 150, TEAL, WHITE, 1, 'bod:700-normal', 0.3)
                tile('a', 250, 1290, 340, 300, 50)
        elif base_nm == 'L1':
            K.headline(im, spec.get('shelf_title', 'Both labels:'), 230, t, a - 1, 124)
            if nm == 'L1': pair(900, 700, 440, pills=True)
            else: pair(880, 640, 400, pills=True, gap=-30)
        elif base_nm in ('R1', 'R2', 'R3'):              # ---- NEW: the dose ruler
            card(850, 'cream'); text(im, R['title'] if base_nm != 'R1' else R.get('title0', R['title']), 100, 215, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            stage = {'R1': 0, 'R2': 1, 'R3': 2}[base_nm]
            ruler(580, t, stage)
            if stage == 0: tile('a', 290, 1170, 400, 400, 54); tile('b', 790, 1170, 400, 400, 54)
            elif stage == 1: tile('a', 330, 1180, 430, 440, 56); tile('b', 800, 1200, 360, 340, 50)
            else: tile('b', 330, 1180, 430, 440, 56); tile('a', 800, 1200, 360, 340, 50)
        elif base_nm in ('P1', 'P2'):                      # ---- the trials
            ti, l1, l2, gr, sub = PF['cards'][0 if base_nm == 'P1' else 1]
            card(840); text(im, ti, 100, 215, 92, TEAL_L, 'sans:Bold', 1, 1, 'l'); K.chip(im, gr, 950, 370, 110)
            text(im, l1, 100, 370, 124, GOLD, 'bod:700-normal', 1, 1, 'l')
            text(im, l2, 100, 510, 104, WHITE, 'bod:700-normal', 1, 1, 'l')
            text(im, sub, 100, 660, G['fit'](sub, 92, 880, 'sans:SemiBold'), MUTED, 'sans:SemiBold', 1, 1, 'l')
            if base_nm == 'P1': tile('a', 320, 1200, 460, 440, 54); tile('b', 800, 1210, 400, 380, 50)
            else: tile('b', 320, 1200, 460, 440, 54); tile('a', 800, 1210, 400, 380, 50)
        elif base_nm in ('X1', 'X2'):                      # ---- NEW: wrong way -> fix
            card(900 if base_nm == 'X2' else 520)
            mark(150, 250, False); text(im, FX['wrong'], 240, 250, 96, WHITE if base_nm == 'X1' else MUTED, 'bod:700-normal', 1, 1, 'l')
            if base_nm == 'X2':
                d = ImageDraw.Draw(im, 'RGBA'); d.line([(236, 256), (980, 256)], fill=OX + (255,), width=10)
                for q, ln in enumerate(FX['right']):
                    if q == 0: mark(150, 430, True)
                    xq = 240 if q < 2 else 100
                    text(im, ln, xq, 430 + q * 118, G['fit'](ln, 104 if q == 0 else 96, 1000 - xq), GOLD if q == 0 else WHITE, 'bod:700-normal', 1, 1, 'l')
                tile('a', 300, 1270, 420, 400, 52); tile('b', 790, 1280, 380, 380, 50)
            else:
                text(im, FX.get('wrong_sub', ''), 240, 380, G['fit'](FX.get('wrong_sub', ''), 92, 760, 'sans:SemiBold'), MUTED, 'sans:SemiBold', 1, 1, 'l')
                pair(1050, 620, 420, pills=True)
        elif nm == 'K1':                                   # ---- YOUR TAKEAWAY (<= 2 lines) + Save this
            K.glass(im, (40, 120, 1040, 660), 'cream', 1.0, 44)
            text(im, "YOUR TAKEAWAY", 90, 205, 92, TEAL, 'sans:Bold', 1, 1, 'l')
            if spec.get('take_chip'): K.chip(im, spec['take_chip'], 975, 205, 84, t, a)
            for q, ln in enumerate(spec['takeaway']): text(im, ln, 90, 330 + q * 112, spec.get('take_size', 96), INK, 'bod:700-normal', 1, 1, 'l')
            text(im, "Save this.", 90, 330 + len(spec['takeaway']) * 112 + 5, 92, AMBER_D, 'sans:SemiBold', 1, 1, 'l')
            st = 1.0 + 0.08 * inout((t - a - 0.6) / 0.2)
            tile('a', 300, 1100, 580 * st, 460, 56); tile('b', 790, 1110, 540 * st, 440, 52)
        else:                                              # ---- K2: one end card, both lines + CTA
            K.glass(im, (40, 110, 1040, 850), 'cream', 1.0, 44)
            for q, pk in enumerate(spec['end_picks']):
                y0 = 190 + q * 360
                text(im, pk['title'], 90, y0, 92, TEAL, 'sans:Bold', 1, 1, 'l')
                text(im, pk['lines'][0][0], 90, y0 + 108, G['fit'](pk['lines'][0][0], 96, 900), INK, 'bod:700-normal', 1, 1, 'l')
                text(im, pk['lines'][1][0], 90, y0 + 210, G['fit'](pk['lines'][1][0], 92, 900, 'sans:SemiBold'), {'ink': INK, 'ox': OX, 'teal': TEAL}[pk['lines'][1][1]], 'sans:SemiBold', 1, 1, 'l')
            pc = 1.0 + 0.06 * inout((t - a - 0.5) / 0.2) - 0.06 * inout((t - a - 1.3) / 0.2)
            yk = 1190 if t < a + 0.9 else 1150
            tile('a', 290, yk, 340 * pc, 380, 54); tile('b', 790, yk, 340 / pc, 380, 54)
            ca = a + spec.get('cta_at', 0.4)
            if t > ca:
                K.glass(im, (120, 1500, 960, 1740), 'dark', P(t, ca, 0.15), 36)
                text(im, "Comment a product,", 540, 1575, 92, WHITE, 'sans:Bold', P(t, ca, 0.15), 1)
                text(im, "we'll decode it.", 540, 1675, 92, WHITE, 'sans:Bold', P(t, ca, 0.15), 1)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
