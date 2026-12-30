"""Layout S3C 'Does it actually do that?' claim court, V4b real-photo look, 45-65 demographic (strategist review
2026-12-28 §4: GLP-1-branded skincare). The brand's front-of-pack claim quoted at frame 0 with our checkable line ('no
study size given') over a real 45+ face photo and a large real packshot; the fine-print card (who was tested, how long,
what is NOT disclosed) with an evidence slider; the TURN = where the named hero ingredient sits on the full INCI
(label ladder, every line a bar, scent lines marked); what on the label IS well studied (grade chip); the verdict stamp
('No study disclosed'); the cream YOUR TAKEAWAY card (<= 3 s) with the decode CTA.

Motion (#27, measured): photo re-frames on a 0.8 s cadence + card/tile events between (same engine as S7).
Faces are licensed stock models aged 45+; nothing on screen implies any of them uses the product or a GLP-1 drug.

spec: photos {hook, fine, turn, good, verdict, take}, a {slug, brand, product}, hook [3 lines], fine [rows],
ladder {total, hero, scent [lines], good}, good [rows], verdict {stamp, rows}, takeaway [lines], credit.
Sentences: S0 claim, S1 fine print, S2 turn (label line), S3 what is studied, S4 verdict, S5 takeaway."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)
GREEN = (36, 112, 72)
CAD = 0.8
HERO = (58, 170, 176); SCENT = (232, 172, 98); OTHER = (150, 144, 136); GOOD = (120, 200, 140)


def layout_S3C(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end; fit = G['fit']
    ph = spec['photos']; A = spec['a']; B = spec.get('a2', A); LD = spec['ladder']
    s1, s2, s3, s4, s5 = (S(i) for i in range(1, 6))
    cuts = [(0, s1), (s1, s2), (s2, s3), (s3, s4), (s4, s5), (s5, end)]

    def frames(pid, a, b, c, bright=1.0):
        return [Shot(pid, a[0], a[1], a[2], a[2] * 1.03, bright=bright), Shot(pid, b[0], b[1], b[2], b[2] * 1.03, bright=bright),
                Shot(pid, c[0], c[1], c[2], c[2] * 1.03, bright=bright)]
    hf = spec.get('hook_frames') or [((0.5, 0.30), (0.5, 0.31), 1.0), ((0.48, 0.22), (0.48, 0.23), 1.35), ((0.55, 0.40), (0.55, 0.38), 1.15)]
    F = [frames(ph['hook'], *[tuple(map(tuple, x[:2])) + (x[2],) for x in hf], 1.05),
         frames(ph['fine'], ((0.55, 0.40), (0.55, 0.41), 1.0), ((0.50, 0.30), (0.50, 0.31), 1.35), ((0.6, 0.5), (0.6, 0.48), 1.15)),
         frames(ph['turn'], ((0.5, 0.45), (0.5, 0.44), 1.0), ((0.55, 0.30), (0.55, 0.31), 1.4), ((0.45, 0.6), (0.45, 0.58), 1.2)),
         frames(ph['good'], ((0.5, 0.40), (0.5, 0.42), 1.0), ((0.45, 0.30), (0.45, 0.31), 1.35), ((0.55, 0.5), (0.55, 0.48), 1.15)),
         frames(ph['verdict'], ((0.5, 0.30), (0.5, 0.31), 1.0), ((0.5, 0.25), (0.5, 0.26), 1.35), ((0.5, 0.4), (0.5, 0.38), 1.15)),
         frames(ph['take'], ((0.52, 0.25), (0.52, 0.26), 1.15), ((0.45, 0.30), (0.45, 0.31), 1.4), ((0.55, 0.35), (0.55, 0.33), 1.25), 1.05)]

    for t in (s1, s2, s3, s4, s5): tl.fx(t - 0.12, 'whoosh', 0.7)
    t_line = tl.word(r"25|twenty", s2 + 0.3, s2 + 1.8, before=s3)
    t_ga = tl.word(r"grade", s3 + 1.0, s3 + 2.6, before=s4)
    t_no = tl.word(r"^no$|study", s4 + 0.2, s4 + 1.2, before=s5)
    for t in (0.8, 1.6, t_line, t_ga): tl.fx(t, 'tick', 0.6)
    tl.fx(t_no, 'slam', 0.6); tl.fx(s5 + 0.15, 'ding', 0.6)

    def shot_at(i, t):
        a, b = cuts[i]; k = int(max(0.0, t - a) / CAD); u = clamp((t - a - k * CAD) / CAD)
        return F[i][k % 3], u

    def base(i, t):
        sh, u = shot_at(i, t)
        im = K.base(sh, u, t, top=640, bot=620)
        a, b = cuts[i]
        if i + 1 < len(cuts) and t > b - 0.22:
            kk = (t - (b - 0.22)) / 0.22
            im = Image.blend(K.base(sh, u, t, top=640, bot=620, extra=1 + 0.10 * inout(kk)),
                             K.base(F[i + 1][0], 0.0, t, top=640, bot=620), inout(kk))
        return im

    def ladder(im, x, y0, y1, a, t, t_hi):
        """the whole INCI as bars: hero ingredient teal, scent lines amber, the well-studied line green"""
        if a <= 0.01: return {}
        n = LD['total']; rh = (y1 - y0) / n; d = ImageDraw.Draw(im, 'RGBA'); hk = P(t, t_hi, 0.3)
        for j in range(1, n + 1):
            c = HERO if j == LD['hero'] else SCENT if j in LD['scent'] else GOOD if j == LD['good'] else OTHER
            w = 120 + (70 * hk if j == LD['hero'] else 0)
            yy = y0 + (j - 1) * rh
            d.rounded_rectangle((x, yy + 2, x + w, yy + rh - 2), radius=4, fill=c + (int(255 * a),))
        return {j: y0 + (j - 0.5) * rh for j in range(1, n + 1)}

    def slider(im, y, pos, a, x0=120, x1=960):
        if a <= 0.01: return
        d = ImageDraw.Draw(im, 'RGBA')
        for j, c in enumerate(((150, 140, 128), GRADE['B'], GREEN)):
            xa = x0 + (x1 - x0) * j / 3; xb = x0 + (x1 - x0) * (j + 1) / 3
            d.rounded_rectangle((xa + (0 if j == 0 else 4), y - 16, xb - (0 if j == 2 else 4), y + 16), radius=16, fill=c + (int(235 * a),))
        x = x0 + (x1 - x0) * pos
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=WHITE + (int(255 * a),), outline=INK + (int(255 * a),), width=6)

    def stamp(im, s, cx, cy, t, t0, col, size=96, rot=-5):
        k = P(t, t0, 0.3)
        if k <= 0: return
        sc = 1.35 - 0.35 * back(k)
        f = G['sans'](int(size * sc), 'Bold'); w = f.getlength(s) + size * 0.8 * sc; h = size * 1.5 * sc
        ov = Image.new('RGBA', (int(w) + 20, int(h) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle((10, 10, w + 10, h + 10), radius=int(h * 0.18), fill=(255, 253, 248, int(235 * k)), outline=col + (int(255 * k),), width=10)
        ov = ov.rotate(rot, expand=True, resample=Image.BICUBIC)
        v4b._paste(im, ov, int(cx - ov.width / 2), int(cy - ov.height / 2))
        text(im, s, cx, cy, int(size * sc), col, 'sans:Bold', k, 1, 'c', rot)

    def f(t):
        i, _ = v4b.scenes_at(t, cuts)
        a, b = cuts[i]
        im = base(i, t)
        if i == 0:                                                     # ---- hook: the brand's claim + our checkable line
            K.glass(im, (50, 80, 1030, 600), 'dark', 1.0, 40)
            for j, ln in enumerate(spec['hook']):
                last = j == len(spec['hook']) - 1
                text(im, ln, 540, 160 + 115 * j + (20 if last else 0), 104, WHITE if last else (250, 226, 190), 'sans:Bold' if last else 'bod:700-normal')
            mv = inout(clamp((t - 1.55) / 0.35)); sw = inout(clamp((t - 4.3) / 0.35))   # 4.3 s: tile and card swap sides
            K.tile(im, A, 790 - 500 * sw, 1085, 740 - 60 * mv, t, -9)
            pk = P(t, 0.75, 0.25)
            K.pill(im, spec['tag'], 385 + 310 * sw, 690, int(96 * (0.85 + 0.15 * back(pk))), OX, WHITE, pk, 'sans:Bold', 0.4)
            if mv > 0.01:                                              # 1.6 s: the fine-print preview slides in from the left
                x1 = 600 - 560 * (1 - mv) + 440 * sw
                shown = sum(1 for j in range(len(spec['peek'])) if t >= 1.75 + 0.8 * j) or 1
                K.glass(im, (x1 - 560, 780, x1, 800 + 125 * shown + 10), 'cream', 1.0, 36)
                for j, ln in enumerate(spec['peek']):
                    text(im, ln, x1 - 515, 860 + 125 * j, 92, INK if j < 2 else OX, 'sans:SemiBold' if j < 2 else 'sans:Bold', P(t, 1.75 + 0.8 * j, 0.25), 1, 'l')
        elif i == 1:                                                   # ---- the fine print (left) + packshot (right) + slider
            K.headline(im, spec['fine'][0], 175, t, a - 0.2, fit(spec['fine'][0], 112, 1000, 'bod:600-normal'))
            rows = spec['fine'][1:]; n = len(rows); gap = max(0.8, min(1.5, (b - a - 1.9) / max(1, n - 1)))
            tt = [a + 0.3 + gap * j for j in range(n)]                  # rows spread over the narration: a beat every <= 1.5 s
            shown = sum(1 for x in tt if t >= x) or 1
            K.glass(im, (40, 290, 730, 330 + 100 * shown + 20), 'cream', P(t, a + 0.1, 0.3), 40)
            for j, ln in enumerate(rows):
                bad = ln.lower().startswith(('no ', 'not ')) or '?' in ln or '+22' in ln
                text(im, ln, 80, 385 + 100 * j, 96 if bad else 92, OX if bad else INK, 'sans:Bold' if bad else 'sans:SemiBold', P(t, tt[j], 0.3), 1, 'l')
            sk = P(t, tt[-1] + 0.3, 0.3)
            K.glass(im, (40, 960, 1040, 1150), 'dark', sk, 36)
            slider(im, 1010, 0.08 + 0.06 * P(t, tt[-1] + 0.5, 0.4), sk)
            text(im, "Unproven", 100, 1090, 92, (220, 210, 200), 'sans:SemiBold', sk, 1, 'l')
            text(im, "Strong", 980, 1090, 92, (120, 200, 140), 'sans:SemiBold', sk, 1, 'r')
            K.tile(im, B, 895, 610, 520, t, a - 0.4)
        elif i == 2:                                                   # ---- TURN: where the named hero ingredient sits
            tl0 = min(t_line, a + 0.6); ca0 = P(t, a - 0.1, 0.3); lk = P(t, tl0 - 0.15, 0.3); sk = P(t, tl0 + 0.8, 0.3)
            K.glass(im, (40, 90, 1040, 380 + 160 * (sk > 0.01)), 'dark', ca0, 40)
            text(im, spec['turn'][0], 540, 175, fit(spec['turn'][0], 100, 940, 'bod:700-normal'), (250, 226, 190), 'bod:700-normal', ca0)
            text(im, spec['turn'][1], 540, 310, fit(spec['turn'][1], 140, 940, 'bod:700-normal'), WHITE, 'bod:700-normal', lk, 0.9 + 0.1 * back(lk))
            text(im, spec['turn'][2], 540, 455, fit(spec['turn'][2], 96, 940, 'sans:Bold'), SCENT, 'sans:Bold', sk)
            ca = P(t, a + 0.3, 0.3)
            K.glass(im, (40, 600, 600, 1490), 'dark', ca, 36)
            ys = ladder(im, 80, 640, 1460, ca, t, t_line)
            if ys:
                text(im, f"{LD['hero']}", 300, ys[LD['hero']], 92, (150, 232, 236), 'sans:Bold', lk, 1, 'l')
                sy = (ys[LD['scent'][0]] + ys[LD['scent'][-1]]) / 2
                text(im, "scent", 300, sy - 60, 92, SCENT, 'sans:Bold', sk, 1, 'l')
                text(im, f"{LD['good']}", 300, ys[LD['good']] + 30, 92, GOOD, 'sans:Bold', ca, 1, 'l')
            K.tile(im, B, 820, 1080, 600, t, a - 0.4)
        elif i == 3:                                                   # ---- what IS well studied on this label
            K.headline(im, spec['good'][0], 180, t, a - 0.2, fit(spec['good'][0], 120, 1000, 'bod:600-normal'))
            ca = P(t, a + 0.25, 0.3)
            rows = spec['good'][1:]; tt = [a + 0.3 + 0.8 * j for j in range(len(rows))]
            shown = sum(1 for x in tt if t >= x)
            K.glass(im, (60, 300, 1020, 490 + 115 * shown), 'dark', ca, 40)
            K.chip(im, 'A', 170, 400, 124, t, a + 0.3)
            text(im, "Grade A", 270, 400, 104, WHITE, 'bod:700-normal', P(t, a + 0.3, 0.3), 1, 'l')
            for j, ln in enumerate(rows):
                text(im, ln, 110, 540 + 115 * j, 92, (250, 226, 190) if j == 0 else WHITE, 'sans:SemiBold', P(t, tt[j], 0.3), 1, 'l')
            K.tile(im, B, 300 + 480 * P(t, a + 1.9, 0.35), 1190, 520, t, a - 0.4)
        elif i == 4:                                                   # ---- verdict: no study disclosed (fair to the brand)
            stamp(im, spec['verdict']['stamp'], 540, 230, t, t_no - 0.1, OX, 92, -5)
            rows = spec['verdict']['rows']; tt = [a + 0.3 + 0.8 * j for j in range(len(rows))]
            shown = sum(1 for x in tt if t >= x) or 1
            K.glass(im, (40, 400, 1040, 450 + 125 * shown + 30), 'dark', P(t, a + 0.2, 0.3), 40)
            for j, ln in enumerate(rows):
                text(im, ln, 85, 490 + 125 * j, 104 if j == 0 else 92, AMBER if j == 0 else WHITE,
                     'bod:700-normal' if j == 0 else 'sans:SemiBold', P(t, tt[j], 0.3), 1, 'l')
            mv = inout(clamp((t - a - 2.6) / 0.35))
            K.tile(im, B, 540 - 250 * mv, 1200, 520, t, a - 0.3)
            K.pill(im, spec['verdict']['tag'], 760, 1200, 96, INK, WHITE, P(t, a + 3.0, 0.25), 'bod:700-normal', 0.35)
        else:                                                          # ---- YOUR TAKEAWAY (<= 3 s)
            ka = P(t, a - 0.1, 0.3)
            K.glass(im, (40, 100, 1040, 880), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 90, 170, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 90, 280 + j * 105, 96, INK, 'bod:700-normal', P(t, a - 0.1, 0.2), 1, 'l')
            text(im, spec['take_num'], 90, 280 + len(spec['takeaway']) * 105 + 5, 96, OX, 'bod:700-normal', P(t, a - 0.1, 0.2), 1, 'l')
            text(im, "Save this.", 90, 600, 92, AMBER_D, 'sans:SemiBold', P(t, a + 0.1, 0.2), 1, 'l')
            text(im, "Comment a product,", 90, 705, 92, INK, 'sans:SemiBold', P(t, a + 0.6, 0.25), 1, 'l')
            K.pill(im, "we'll decode it", 400, 815, 92, TEAL, WHITE, P(t, a + 0.65, 0.25), 'sans:Bold', 0.4)
            K.tile(im, B, 300 + 470 * inout(clamp((t - a - 1.3) / 0.35)), 1195, 520, t, a - 0.3)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
