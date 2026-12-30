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
    F = [frames(ph['hook'], *[tuple(map(tuple, x[:2])) + (x[2],) for x in hf], spec.get('hook_bright', 1.3)),
         frames(ph['fine'], ((0.55, 0.40), (0.55, 0.41), 1.0), ((0.50, 0.30), (0.50, 0.31), 1.35), ((0.6, 0.5), (0.6, 0.48), 1.15)),
         frames(ph['turn'], ((0.5, 0.45), (0.5, 0.44), 1.0), ((0.55, 0.30), (0.55, 0.31), 1.4), ((0.45, 0.6), (0.45, 0.58), 1.2)),
         frames(ph['good'], ((0.5, 0.40), (0.5, 0.42), 1.0), ((0.45, 0.30), (0.45, 0.31), 1.35), ((0.55, 0.5), (0.55, 0.48), 1.15)),
         frames(ph['verdict'], ((0.5, 0.30), (0.5, 0.31), 1.0), ((0.5, 0.25), (0.5, 0.26), 1.35), ((0.5, 0.4), (0.5, 0.38), 1.15)),
         frames(ph['take'], ((0.52, 0.25), (0.52, 0.26), 1.15), ((0.45, 0.30), (0.45, 0.31), 1.4), ((0.55, 0.35), (0.55, 0.33), 1.25), 1.05)]

    t_glp = tl.word(r"glp|prescribed", s1 + 0.6, s1 + 1.6, before=s2)
    t_8w = tl.word(r"^8$|^eight", t_glp + 0.6, t_glp + 1.5, before=s2)
    t_img = tl.word(r"listing|image", t_8w + 0.6, t_8w + 1.4, before=s2)
    t_22 = tl.word(r"22|twenty", t_img + 0.6, t_img + 1.4, before=s2)
    t_grp = tl.word(r"group", t_22 + 0.8, t_22 + 1.6, before=s2)
    t_ctl = tl.word(r"control", t_grp + 0.6, t_grp + 1.4, before=s2)
    t_pap = tl.word(r"paper", t_ctl + 0.5, t_ctl + 1.2, before=s2)
    SB = [s1, t_glp - 0.15, t_8w - 0.15, t_img - 0.15, t_grp - 0.45, t_ctl - 0.15, t_pap - 0.3, s2]   # 7 compositions
    fp, hp = ph['fine'], ph['hook']
    SUBS = [Shot(fp, (0.55, 0.40), (0.55, 0.42), 1.0, 1.04), Shot(fp, (0.42, 0.36), (0.43, 0.37), 1.45, 1.5),
            Shot(fp, (0.62, 0.55), (0.61, 0.54), 1.25, 1.3), Shot(hp, (0.40, 0.62), (0.41, 0.61), 1.5, 1.56, bright=1.18),
            Shot(fp, (0.50, 0.30), (0.50, 0.31), 1.3, 1.36), Shot(fp, (0.35, 0.50), (0.36, 0.50), 1.6, 1.65),
            Shot(fp, (0.58, 0.45), (0.58, 0.44), 1.1, 1.15)]
    for t in SB[1:-1]: tl.fx(t, 'tick', 0.6)
    tl.fx(t_22, 'slam', 0.6)
    for t in (s1, s2, s3, s4, s5): tl.fx(t - 0.12, 'whoosh', 0.7)
    t_line = tl.word(r"25|twenty", s2 + 0.3, s2 + 1.8, before=s3)
    t_ga = tl.word(r"grade", s3 + 1.0, s3 + 2.6, before=s4)
    t_no = tl.word(r"^no$|study", s4 + 0.2, s4 + 1.2, before=s5)
    for t in (0.8, 1.6, t_line, t_ga): tl.fx(t, 'tick', 0.6)
    tl.fx(t_no, 'slam', 0.6); tl.fx(s5 + 0.15, 'ding', 0.6)

    def shot_at(i, t):
        if i == 2:                                                     # turn: B/C crops sit on the palm, below the dropper bottle
            a2, b2 = cuts[2]; tB = max(a2 + 1.6, min(a2 + 2.1, t_line + 0.45)); tC = max(tB + 1.2, min(tB + 1.6, b2 - 1.2))
            if t >= tC: return Shot(ph['turn'], (0.55, 0.80), (0.54, 0.79), 1.35, 1.4), clamp((t - tC) / max(0.01, b2 - tC))
            if t >= tB: return Shot(ph['turn'], (0.35, 0.80), (0.36, 0.80), 1.55, 1.6), clamp((t - tB) / (tC - tB))
        if i == 1:
            j = max(0, sum(1 for x in SB[:-1] if t >= x) - 1); d = SB[j + 1] - SB[j]; m = SB[j] + d / 2
            sh = SUBS[j]
            if d > 1.2 and t >= m:                                     # hard re-crop mid-beat (#27: change in every 1.2 s window)
                sh = Shot(sh.pid, (sh.f0[0] + 0.08, sh.f0[1] - 0.05), (sh.f1[0] + 0.08, sh.f1[1] - 0.05), sh.z0 * 1.22, sh.z1 * 1.22, bright=sh.bright)
                return sh, clamp((t - m) / max(0.01, SB[j + 1] - m))
            return sh, clamp((t - SB[j]) / max(0.01, m - SB[j] if d > 1.2 else d))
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
            if t < 2.4:
                K.glass(im, (50, 70, 1030, 545), 'dark', 1.0, 40)
                for j, ln in enumerate(spec['hook']):
                    last = j == len(spec['hook']) - 1
                    text(im, ln, 540, 140 + 104 * j + (18 if last else 0), 96, WHITE if last else (250, 226, 190), 'sans:Bold' if last else 'bod:700-normal')
            else:                                                      # 2.4 s: the claim card compacts to the stake
                K.glass(im, (50, 70, 1030, 400), 'dark', 1.0, 40)
                text(im, spec.get('hook_short', spec['hook'][0] + '"'), 540, 160, 120, (250, 226, 190), 'bod:700-normal')
                text(im, spec['hook'][-1], 540, 310, 104, WHITE, 'sans:Bold')
            mv = inout(clamp((t - 1.5) / 0.3))                          # 1.5 s: tile slides LEFT, fine-print peek in on the right
            sw = inout(clamp((t - 3.4) / 0.3))                          # 3.4 s ('no study size'): tile back RIGHT, peek LEFT
            pu = inout(clamp((t - 4.7) / 0.25))                         # 4.7 s: punch-in on the bottle
            tx = 830 - 600 * mv + 600 * sw
            K.tile(im, A, tx, 1035 + 25 * (mv - sw), 821 - 70 * (mv - sw), t, -9, pad=0.04)
            pk = P(t, 0.75, 0.25)
            if pu > 0.01: stamp(im, "n = ?", 255, 1060, t, 4.7, OX, 150, -6)
            K.pill(im, spec['tag'], 300 + 470 * mv - 470 * sw, 650, int(92 * (0.85 + 0.15 * back(pk))), OX, WHITE, pk, 'sans:Bold', 0.26)
            if mv > 0.01 and pu < 0.99:
                x1 = (1040 + 560 * (1 - mv)) if sw < 0.01 else 1040 - 440 * sw   # card right edge
                shown = sum(1 for j in range(len(spec['peek'])) if t >= 1.7 + 0.75 * j) or 1
                K.glass(im, (x1 - 560, 780, x1, 800 + 125 * shown + 10), 'cream', 1.0 - pu, 36)
                for j, ln in enumerate(spec['peek']):
                    text(im, ln, x1 - 515, 860 + 125 * j, 92, INK if j < 2 else OX, 'sans:SemiBold' if j < 2 else 'sans:Bold', P(t, 1.7 + 0.75 * j, 0.2) * (1 - pu), 1, 'l')
        elif i == 1:                                                   # ---- the fine print: 7 compositions (<= 2 s each)
            j = max(0, sum(1 for x in SB[:-1] if t >= x) - 1); t0 = SB[j]
            if j == 0:                                                 # header + big bottle centre
                K.headline(im, "The fine print:", 230, t, a - 0.2, 124)
                K.tile(im, B, 540, 900, 760, t, -9, pad=0.04)
            elif j == 1:                                               # who: GLP-1 users (card left, tile right)
                K.glass(im, (40, 300, 690, 640), 'cream', 1.0, 40)
                text(im, "Tested on:", 80, 390, 92, TEAL, 'sans:Bold', 1.0, 1, 'l')
                text(im, "GLP-1 users", 80, 530, 100, INK, 'bod:700-normal', P(t, t0, 0.2), 1, 'l')
                sl = inout(clamp((t - (t0 + (SB[2] - t0) / 2)) / 0.25))
                K.tile(im, B, 870, 1030 - 80 * sl, 640 + 60 * sl, t, -9, pad=0.04)
            elif j == 2:                                               # how long: 8 weeks (tile left, card right)
                K.glass(im, (400, 360, 1040, 720), 'cream', 1.0, 40)
                text(im, "8 weeks", 720, 470, 150, INK, 'bod:700-normal', P(t, t0, 0.2) and 1.0, 1 + 0.08 * math.sin(math.pi * clamp((t - t0) / 0.35)) if t - t0 < 0.35 else 1)
                text(im, "GLP-1 users", 720, 630, 92, TEAL, 'sans:Bold', 1.0)
                K.tile(im, B, 230, 1060, 640, t, -9, pad=0.04)
            elif j == 3:                                               # CLASH: the claim vs the listing's own image
                K.glass(im, (40, 200, 1040, 790), 'dark', 1.0, 40)
                text(im, "Claim", 280, 290, 92, (250, 226, 190), 'sans:SemiBold')
                text(im, "Its image", 800, 290, 92, (150, 232, 236), 'sans:SemiBold', 1.0)
                wl = text(im, "+41%", 280, 470, 150, WHITE, 'bod:700-normal')
                k22 = 1.0
                text(im, "SAME LISTING", 540, 690, 96, AMBER, 'sans:Bold', 1.0)
                if t >= t_22 - 0.45:
                    d = ImageDraw.Draw(im, 'RGBA'); kk = clamp((t - t_22 + 0.45) / 0.25)
                    d.line([(280 - wl / 2 - 10, 500), (280 - wl / 2 - 10 + (wl + 20) * kk, 440)], fill=OX + (255,), width=18)
                text(im, "+22%", 800, 470, 150, (150, 232, 236), 'bod:700-normal', k22, 1 + 0.1 * math.sin(math.pi * clamp((t - t_22 + 0.45) / 0.35)) if 0 < t - t_22 + 0.45 < 0.35 else 1)
                K.tile(im, B, 300 if t < t_22 - 0.45 else 780, 1150, 600, t, -9, pad=0.04)
            elif j == 4:                                               # people: ? (tile bottom-right, card top)
                K.glass(im, (40, 220, 1040, 560), 'cream', 1.0, 40)
                text(im, "How many people?", 540, 310, 92, TEAL, 'sans:Bold')
                text(im, "Not given", 540, 450, 132, OX, 'bod:700-normal', P(t, t0 + 0.2, 0.2))
                K.tile(im, B, 790, 1080, 640, t, -9, pad=0.04)
            elif j == 5:                                               # control: ? (tile left, card right, lower)
                K.glass(im, (360, 560, 1040, 980), 'cream', 1.0, 40)
                text(im, "Control", 700, 660, 92, TEAL, 'sans:Bold')
                text(im, "group?", 700, 770, 92, TEAL, 'sans:Bold')
                text(im, "Not given", 700, 890, 112, OX, 'bod:700-normal', P(t, t0 + 0.15, 0.2))
                K.tile(im, B, 220, 900, 620, t, -9, pad=0.04)
            else:                                                      # no paper + evidence slider
                stamp(im, "NO PAPER CITED", 540, 260, t, t0, OX, 104, -4)
                K.glass(im, (40, 470, 1040, 800), 'dark', 1.0, 36)
                slider(im, 530, 0.08 + 0.06 * P(t, t0 + 0.3, 0.4), 1.0)
                text(im, "Not disclosed", 90, 630, 92, (236, 228, 218), 'sans:SemiBold', 1.0, 1, 'l')
                text(im, "Strong", 990, 735, 92, (130, 214, 150), 'sans:SemiBold', 1.0, 1, 'r')
                K.tile(im, B, 540, 1170, 560, t, -9, pad=0.04)
        elif i == 2:                                                   # ---- TURN: where the named hero ingredient sits (3 compositions)
            tB = max(a + 1.6, min(a + 2.1, t_line + 0.45)); tC = max(tB + 1.2, min(tB + 1.6, b - 1.2))
            if t < tB:                                                 # A: whole label as bars, line 25 lit
                tl0 = min(t_line, a + 0.6); ca0 = P(t, a - 0.1, 0.3); lk = P(t, tl0 - 0.15, 0.3)
                K.glass(im, (40, 90, 1040, 380), 'dark', ca0, 40)
                text(im, spec['turn'][0], 540, 175, fit(spec['turn'][0], 100, 940, 'bod:700-normal'), (250, 226, 190), 'bod:700-normal', ca0)
                text(im, spec['turn'][1], 540, 310, fit(spec['turn'][1], 140, 940, 'bod:700-normal'), WHITE, 'bod:700-normal', lk, 0.9 + 0.1 * back(lk))
                ca = P(t, a + 0.3, 0.3)
                K.glass(im, (40, 600, 600, 1490), 'dark', ca, 36)
                ys = ladder(im, 80, 640, 1460, ca, t, t_line)
                if ys:
                    text(im, f"{LD['hero']}", 300, ys[LD['hero']], 92, (150, 232, 236), 'sans:Bold', lk, 1, 'l')
                    text(im, f"{LD['good']}", 300, ys[LD['good']] + 30, 92, GOOD, 'sans:Bold', ca, 1, 'l')
                K.tile(im, B, 820, 1080, 600, t, a - 0.4)
            elif t < tC:                                               # B: zoom on lines 20-25, packshot left and bigger
                K.glass(im, (40, 90, 1040, 330), 'dark', 1.0, 40)
                text(im, spec['turn'][2], 540, 210, fit(spec['turn'][2], 112, 940, 'sans:Bold'), SCENT, 'sans:Bold', 1.0)
                K.glass(im, (405, 400, 1062, 1150), 'dark', 1.0, 36)
                d = ImageDraw.Draw(im, 'RGBA')
                for r, j in enumerate(range(LD['hero'] - 5, LD['hero'] + 1)):
                    y = 470 + 115 * r; kk = P(t, tB + 0.12 * r, 0.15)
                    c = HERO if j == LD['hero'] else SCENT if j in LD['scent'] else OTHER
                    d.rounded_rectangle((432, y - 34, 468, y + 34), radius=8, fill=c + (int(255 * kk),))
                    lab = 'collagen' if j == LD['hero'] else 'scent' if j in LD['scent'] else 'other'
                    text(im, f"{j} {lab}", 488, y, 92, (150, 232, 236) if j == LD['hero'] else SCENT if j in LD['scent'] else (210, 204, 196), 'sans:Bold', kk, 1, 'l')
                mB = inout(clamp((t - (tB + tC) / 2) / 0.25))         # rescue 2026-12-30 §2.4: tile steps mid-zoom (#27)
                K.tile(im, B, 205, 1000 - 40 * mB, 660 + 100 * mB, t, -9, pad=0.04)
            else:                                                      # C: packshot hero + the line number
                stamp(im, f"LINE {LD['hero']} OF {LD['total']}", 540, 240, t, tC, HERO, 104, -4)
                K.tile(im, B, 540, 935, 680, t, -9, pad=0.04)
                K.pill(im, f"{len(LD['scent'])} SCENT LINES FIRST", 540, 1440, 92, AMBER_D, WHITE, P(t, tC + 0.3, 0.2), 'sans:Bold', 0.3)
        elif i == 3:                                                   # ---- what IS well studied on this label
            K.headline(im, spec['good'][0], 180, t, a - 0.2, fit(spec['good'][0], 120, 1000, 'bod:600-normal'))
            ca = P(t, a - 0.1, 0.12)
            rows = spec['good'][1:]; tt = [a + 0.1 + 0.8 * j for j in range(len(rows))]
            shown = sum(1 for x in tt if t >= x)
            K.glass(im, (60, 300, 1020, 490 + 115 * shown), 'dark', ca, 40)
            K.glass(im, (60, 300, 1020, 490 + 115 * shown), 'dark', ca, 40)     # doubled: darker card, crisper type
            K.chip(im, 'A', 170, 400, 124, t, a)
            text(im, "Grade A", 270, 400, 104, WHITE, 'bod:700-normal', P(t, a - 0.05, 0.12), 1, 'l')
            for j, ln in enumerate(rows):
                text(im, ln, 110, 540 + 115 * j, 92, (255, 236, 200) if j == 0 else WHITE, 'sans:Bold', P(t, tt[j], 0.15), 1, 'l')
            g1 = inout(clamp((t - a - 0.95) / 0.25)); g3 = inout(clamp((t - a - 2.85) / 0.25))   # composition steps ~every 0.95 s
            K.tile(im, B, 300 + 240 * g1 + 240 * P(t, a + 1.9, 0.35), 1190 + 25 * g3, 520 - 50 * g3, t, a - 0.4)
        elif i == 4:                                                   # ---- verdict: no study disclosed (fair to the brand)
            stamp(im, spec['verdict']['stamp'], 540, 230, t, t_no - 0.1, OX, 92, -5)
            rows = spec['verdict']['rows']; tt = [t_no - 0.1] + [t_no + 0.7 + 0.8 * j for j in range(len(rows) - 1)]
            shown = sum(1 for x in tt if t >= x) or 1
            K.glass(im, (40, 400, 1040, 450 + 110 * shown + 30), 'dark', P(t, t_no - 0.1, 0.15), 40)
            for j, ln in enumerate(rows):
                text(im, ln, 85, 490 + 110 * j, max(92, fit(ln, 104, 900, 'bod:700-normal')) if j == 0 else 92, AMBER if j == 0 else WHITE,
                     'bod:700-normal' if j == 0 else 'sans:SemiBold', P(t, tt[j], 0.3), 1, 'l')
            mv = inout(clamp((t - a - 2.6) / 0.35))
            v1 = inout(clamp((t - a - 1.3) / 0.25))                   # verdict: tile steps up at +1.3 s, then slides at +2.6 s
            K.tile(im, B, 540 + 120 * v1 - 370 * mv, 1168, 580, t, a - 0.3)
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
