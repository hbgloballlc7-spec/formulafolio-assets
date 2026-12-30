"""Layout R2 'Your skin's goal -> your bottle' (V4b result-first, directive 2026-12-28-v4b §8 R2).

Hook: the stake on screen from frame 0 ('1 of 3 is under-dosed.') over three real skin photos side by side (one per goal,
numbered 1-2-3) with the three bottles as big label packshots on white tiles. Then one split-screen answer per goal: top =
that goal's real face/skin photo with its own mechanism overlay (redness glow calming / pigment dots fading / texture
smoothing wipe), the ingredient pill and its evidence grade; bottom = the hero bottle (label crop, >= 180 px wide) and a
cream card with the studied dose, a gauge, and the bottle's stated % sliding onto it; a verdict stamp ('BELOW THE DOSE' /
'IN THE RANGE') lands on the split line. Ends on a cream YOUR TAKEAWAY card + a per-bottle scorecard + a question.

spec: photos {g1, g2, g3, bottom, takeaway}, focus {g1..g3}, top_focus [..], goals [{short, name, ingredient, ing_word,
grade, grade_txt, studied [lo, hi], studied_txt, vmax, bottle_pct, pct_word, prod{slug, brand, product}, overlay, spot_xy |
ring, sat}], stake [l1, l2], takeaway [lines], end_q, credit.
Sentences: 0 brands, 1 stake, then per goal 3 sentences (goal+ingredient, evidence, bottle), 11 = takeaway."""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

SPLIT = 760
OFF = 580          # the top band shows the photo's focus area (frame rows OFF..OFF+SPLIT)
OK_G, BAD_R = (36, 112, 72), (166, 50, 44)


def layout_R2(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; goals = spec['goals']; fo = spec['focus']
    s1 = S(1); gs = [S(2 + 3 * j) for j in range(3)]; s_take = S(11)
    hook_shots = [Shot(ph[f'g{j + 1}'], tuple(fo[f'g{j + 1}']), (fo[f'g{j + 1}'][0], fo[f'g{j + 1}'][1] + 0.02), 1.0, 1.05) for j in range(3)]
    top_shots = [Shot(ph[f'g{j + 1}'], tuple(spec['top_focus'][j]), (spec['top_focus'][j][0] + 0.02, spec['top_focus'][j][1]), 1.25, 1.36) for j in range(3)]
    bot = Shot(ph['bottom'], (0.5, 0.55), (0.5, 0.5), 1.05, 1.0)
    take = Shot(ph['takeaway'], (0.5, 0.5), (0.5, 0.47), 1.0, 1.05)
    cuts = [(0, gs[0]), (gs[0], gs[1]), (gs[1], gs[2]), (gs[2], s_take), (s_take, end)]
    t_b = [tl.word(goals[j].get('word', r'^zzz'), 0.2 + 0.6 * j, 0.6 + 0.9 * j, before=s1 + 0.5) for j in range(3)]
    t_ing = [tl.word(g['ing_word'], gs[j] + 0.4, gs[j] + 0.9, before=S(3 + 3 * j)) for j, g in enumerate(goals)]
    t_grade = [tl.word(r'^grade', S(3 + 3 * j) + 1.5, S(3 + 3 * j) + 2.5, before=S(4 + 3 * j)) for j in range(3)]
    t_bot = [S(4 + 3 * j) for j in range(3)]
    t_pct = [tl.word(g['pct_word'], t_bot[j] + 0.4, t_bot[j] + 1.0, before=(gs[j + 1] if j < 2 else s_take)) for j, g in enumerate(goals)]

    for t in [s1] + t_b + gs + t_ing + t_grade + t_bot + t_pct + [s_take]: tl.fx(t, 'tick', 0.55)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    for t in t_pct: tl.fx(t + 0.3, 'slam', 0.5)
    tl.fx(s_take + 0.2, 'ding', 0.6)

    def graded_frame(shot, u, t, j, extra=1.0):
        fr = shot.frame(u, extra)
        sat = goals[j].get('sat', 1.0)
        if sat != 1.0: fr = ImageEnhance.Color(fr).enhance(sat)
        return fr.convert('RGBA')

    def split_base(j, t):
        a, b = cuts[j + 1]; u = clamp((t - a) / max(0.01, b - a))
        punch = 1 + 0.07 * inout(clamp((t - t_grade[j] + 0.3) / 0.6))          # punch-in on the evidence beat
        fr = graded_frame(top_shots[j], u, t, j, punch)
        lo = K.base(bot, u, t, top=0, bot=0, dark=0.0)
        im = lo.copy(); im.paste(fr.crop((0, OFF, W, OFF + SPLIT)), (0, 0))
        im.alpha_composite(v4b._edge(400, 0, 0.6))
        ov = Image.new('RGBA', (W, H - SPLIT), (238, 230, 218, 150)); im.alpha_composite(ov, (0, SPLIT))   # a lighter stage for the bottle
        ImageDraw.Draw(im, 'RGBA').rectangle((0, SPLIT - 3, W, SPLIT + 3), fill=CREAM + (255,))
        return im

    def hook_base(t):
        u = clamp(t / max(0.01, gs[0]))
        im = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        for j in range(3):
            fr = graded_frame(hook_shots[j], u, t, j)
            im.paste(fr.crop((360, 0, 720, H)), (j * 360, 0))
        im.alpha_composite(v4b._edge(620, 600, 0.62))
        d = ImageDraw.Draw(im, 'RGBA')
        for x in (360, 720): d.rectangle((x - 3, 400, x + 3, H), fill=CREAM + (255,))   # dividers start below the stake
        K.glass(im, (30, 60, 1050, 380), 'dark', 1.0, 40)
        return im

    def base(i, t):
        if i == 0: im = hook_base(t)
        elif i <= 3: im = split_base(i - 1, t)
        else:
            a, b = cuts[4]; im = K.base(take, clamp((t - a) / max(0.01, b - a)), t, top=0, bot=0)
        a, b = cuts[i]
        if i + 1 < len(cuts) and t > b - 0.28:
            k = (t - (b - 0.28)) / 0.28
            nxt = split_base(i, b + 0.001) if i + 1 <= 3 else K.base(take, 0.0, t, top=0, bot=0)
            big = im.resize((int(W * (1 + 0.08 * inout(k))), int(H * (1 + 0.08 * inout(k)))), Image.BILINEAR)
            ox, oy = (big.width - W) // 2, (big.height - H) // 2
            im = Image.blend(big.crop((ox, oy, ox + W, oy + H)), nxt, inout(k))
        return im

    def overlay(im, j, t, a0):
        g = goals[j]; sh = top_shots[j]; u = clamp((t - a0) / max(0.01, cuts[j + 1][1] - a0))
        punch = 1 + 0.07 * inout(clamp((t - t_grade[j] + 0.3) / 0.6))
        kind = g['overlay']
        if kind == 'spots':                                       # pigment dots marked, then fade
            fade = clamp((t - t_grade[j] + 1.2) / 1.5)
            for n, (px, py) in enumerate(g['spot_xy']):
                x, y = sh.point(u, px, py, punch); y -= OFF
                if y > SPLIT - 40 or y < 0: continue
                k = P(t, a0 + 0.3 + 0.25 * n, 0.3)
                d = ImageDraw.Draw(im, 'RGBA')
                d.ellipse((x - 36, y - 36, x + 36, y + 36), outline=AMBER + (int(230 * k),), width=5)
                d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(110, 70, 40, int(160 * (1 - 0.8 * fade) * k)))
        elif kind == 'redness':                                   # red glow over the cheek that calms down
            x, y = sh.point(u, *g['ring'][:2], punch); y -= OFF; calm = clamp((t - t_grade[j] + 1.0) / 1.6)
            gl = Image.new('RGBA', (520, 420), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((40, 40, 480, 380), fill=(210, 60, 50, int(80 * (1 - 0.7 * calm) * P(t, a0 + 0.2, 0.4))))
            gl = gl.filter(ImageFilter.GaussianBlur(40)); v4b._paste(im, gl, int(x - 260), int(y - 210))
            K.ring(im, x, y, g['ring'][2], g['ring'][3], t, a0 + 0.3, d=0.6, col=TEAL_L if calm > 0.5 else AMBER)
        else:                                                     # smoothing wipe across the rough patch
            k = clamp((t - t_grade[j] + 1.4) / 1.6)
            if k > 0:
                x1 = int(W * inout(k)); band = im.crop((0, 380, max(1, x1), SPLIT - 6)).filter(ImageFilter.GaussianBlur(3))
                im.paste(band, (0, 380))
                ImageDraw.Draw(im, 'RGBA').line([(x1, 380), (x1, SPLIT - 6)], fill=CREAM + (220,), width=5)

    def mark(im, ok, cx, cy, s, a=1.0):
        """drawn check / cross (the fonts have no check glyph)"""
        d = ImageDraw.Draw(im, 'RGBA'); col = (OK_G if ok else BAD_R) + (int(255 * a),)
        d.ellipse((cx - s, cy - s, cx + s, cy + s), fill=col)
        w = max(6, int(s * 0.22))
        if ok: d.line([(cx - s * 0.45, cy + s * 0.02), (cx - s * 0.1, cy + s * 0.38), (cx + s * 0.5, cy - s * 0.35)], fill=(255, 255, 255, int(255 * a)), width=w, joint='curve')
        else:
            d.line([(cx - s * 0.4, cy - s * 0.4), (cx + s * 0.4, cy + s * 0.4)], fill=(255, 255, 255, int(255 * a)), width=w)
            d.line([(cx - s * 0.4, cy + s * 0.4), (cx + s * 0.4, cy - s * 0.4)], fill=(255, 255, 255, int(255 * a)), width=w)

    def inrange(g): return g['studied'][0] <= g['bottle_pct'] <= g['studied'][1]

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                      # ---- hook: the stake + 3 goals + 3 bottles
            text(im, spec['stake'][0], 540, 160, 124, WHITE, 'bod:700-normal', 1.0)
            text(im, spec['stake'][1], 540, 295, 124, AMBER, 'bod:700-normal', 1.0)
            bad = [j for j, g in enumerate(goals) if not inrange(g)]
            for j, g in enumerate(goals):
                cx = 180 + 360 * j
                K.pill(im, str(j + 1), cx, 480, 96, AMBER_D if j in bad else TEAL, WHITE, 1.0, 'sans:Bold', 0.6)
                pulse = 1 + 0.05 * math.sin(math.pi * clamp((t - t_b[j]) / 0.5)) if t_b[j] < t < t_b[j] + 0.5 else 1
                K.tile(im, g['prod'], cx, 1110, 500, t, -9, scale=pulse, wmax=345, pmax=345, bsize=52)
            for j in bad: K.ring(im, 180 + 360 * j, 1060, 185, 300, t, 0.0, d=0.5, double=False, pulse=True, col=AMBER)
        elif i <= 3:                                                    # ---- one goal: split screen
            j = i - 1; g = goals[j]; a, b = cuts[i]
            overlay(im, j, t, a)
            K.headline(im, g['name'], 140, t, a - 0.25, 132)
            K.pill(im, g['ingredient'], 540, 285, 96, TEAL, WHITE, P(t, t_ing[j] - 0.1, 0.3), 'sans:Bold', 0.45)
            gk = P(t, t_grade[j] - 0.15, 0.3)
            if gk > 0:
                K.glass(im, (60, 420, 1020, 590), 'dark', gk, 40)
                K.chip(im, g['grade'], 150, 505, 116, t, t_grade[j] - 0.1)
                text(im, g['grade_txt'], 240, 505, 96, WHITE, 'sans:SemiBold', gk, 1, 'l')
            mir = (j == 1)                                              # the middle goal is mirrored (variety)
            tx, c0 = (800, 560) if mir else (275, 560)
            K.tile(im, g['prod'], tx, 1135, 600, t, a - 0.6, wmax=460, pmax=460)
            cx0, cx1 = (40, 520) if mir else (560, 1040); ccx = (cx0 + cx1) / 2
            ck = P(t, a + 0.2, 0.3)
            K.glass(im, (cx0, 815, cx1, 1470), 'cream', ck, 40)
            text(im, "STUDIED", ccx, 875, 92, TEAL, 'sans:Bold', ck)
            lo, hi = g['studied']
            text(im, g['studied_txt'], ccx, 985, 130, INK, 'bod:700-normal', ck)
            X = K.gauge(im, cx0 + 40, cx1 - 40, 1095, lo, hi, g['vmax'], t, a + 0.3, ck, 44)
            pk = P(t, t_pct[j] - 0.1, 0.4)
            ok = inrange(g)
            text(im, "BOTTLE", ccx, 1210, 92, (110, 100, 90), 'sans:Bold', ck)
            if pk < 1: text(im, "?", ccx, 1335, 130, (150, 140, 128), 'bod:700-normal', ck * (1 - pk))
            if pk > 0:                                                  # the bottle's % slides onto the gauge
                x = X(0) + (X(g['bottle_pct']) - X(0)) * pk; d = ImageDraw.Draw(im, 'RGBA')
                col = (OK_G if ok else BAD_R) + (255,)
                d.polygon([(x - 22, 1045), (x + 22, 1045), (x, 1072)], fill=col); d.rectangle((x - 5, 1066, x + 5, 1124), fill=col)
                text(im, f"{g['bottle_pct']:g}%", ccx, 1335, 130, OK_G if ok else BAD_R, 'bod:700-normal', pk)
            sk = P(t, t_pct[j] + 0.25, 0.3)
            if sk > 0:                                                  # verdict stamp on the split line (the turn)
                sc = 1 + 0.25 * (1 - back(sk))
                K.pill(im, "BELOW THE DOSE" if not ok else "IN THE RANGE", 540, SPLIT - 50, int(100 * sc), BAD_R if not ok else OK_G, WHITE, sk, 'sans:Bold', 0.4)
        else:                                                           # ---- YOUR TAKEAWAY + scorecard + question
            a, b = cuts[4]; ka = P(t, a, 0.4)
            K.glass(im, (60, 110, 1020, 760), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 110, 185, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 100, 295 + j * 108, 94, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
            text(im, "Save this.", 110, 640, 92, AMBER_D, 'sans:SemiBold', P(t, a + 0.7, 0.35), 1, 'l')
            for j, g in enumerate(goals):                               # scorecard: goal, bottle, its %, in range or not
                cx = (190, 540, 890)[j]; k = P(t, a + 0.4 + 0.35 * j, 0.3)
                text(im, g['short_name'], cx, 815, 92, WHITE, 'bod:700-normal', P(t, a + 0.3 + 0.35 * j, 0.3))
                K.tile(im, g['prod'], cx, 1135, 320, t, a + 0.3 + 0.35 * j, wmax=320, pmax=320, bsize=46)
                if k > 0:
                    K.pill(im, f"{g['bottle_pct']:g}%", cx - 30, 1385, 96, OK_G if inrange(g) else BAD_R, WHITE, k, 'bod:700-normal', 0.3)
                    mark(im, inrange(g), cx + 105, 1385, 44, k)
            qk = P(t, tl.word(r"^which", a + 2.0, a + 3.5) - 0.1, 0.35)
            text(im, spec['end_q'], 540, 1500, 104, WHITE, 'bod:700-normal', qk)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
