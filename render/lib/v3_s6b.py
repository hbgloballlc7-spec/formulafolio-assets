"""Layout S6B (rebuilt Dec 30 2026 for the 28-item gate: a beat with a photo re-crop or a new composition at least
every ~1 s, 3-composition hook, split gauge, per-ml turn at >= 96 px, takeaway card <= 3 s + decode CTA)

Original: Layout S6B 'Ingredient myths in 20 seconds', V4b real-photo look (directive 2026-12-28 V4 §2 S6 + V4b §7): the myth
as a question over a real face photo with the two highest-% bottles on white tiles, the lineup with stated % and price,
the studied-dose gauge on cream glass over a real macro skin photo (the TURN: no trial of the high % vs the studied %),
'20% vs 5%: not proven better (or worse)' + the bottle that states a studied dose, and the cream YOUR TAKEAWAY card.

spec: photos {hook, lineup, gauge, truth, takeaway}, a/b/c {slug, brand, pct, price}, takeaway [lines], credit.
Sentences: hook question, lineup, studied range + no trial, truth + in-range bottle, takeaway."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)


def fill(evs, a, b, gap=0.95):
    ev = sorted(set([a] + [e for e in evs if a <= e < b])); out = []
    for x, y in zip(ev, ev[1:] + [b]):
        out.append(x); n = int((y - x) / gap)
        for j in range(1, n + 1): out.append(x + (y - x) * j / (n + 1))
    return sorted(set(round(x, 3) for x in out))


def layout_S6B(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B, C = spec['a'], spec['b'], spec['c']
    s1, s2, s3, s4 = (S(i) for i in range(1, 5))
    W_ = tl.word
    t_prv = W_(r"proven", 0.8, 1.1, before=s1)
    t_pc0 = W_(r"paula", 1.6, 2.0, before=s1); t_to0 = W_(r"ordinary", t_pc0 + 0.9, t_pc0 + 1.4, before=s1)
    t_nat = W_(r"naturium", s1, s1 + 0.3, before=s2)
    t_two = W_(r"^2$|^two", s2 + 0.6, s2 + 1.0, before=s3)
    t_and = W_(r"^and", t_two + 0.5, t_two + 0.9, before=s3)
    t_tri = W_(r"trial", t_and + 0.5, t_and + 0.9, before=s3)
    t_wor = W_(r"worse", s3 + 1.0, s3 + 1.5, before=s4)
    t_ord = W_(r"ordinary", t_wor + 0.6, t_wor + 1.0, before=s4)
    t_14 = W_(r"14|fourteen", t_ord + 0.6, t_ord + 1.3, before=s4)
    t_take = W_(r"studied", s4 + 0.8, s4 + 1.1) - 0.1                   # takeaway card from 'studied' (<= 3 s on screen)
    t_g2 = t_two + 0.8                                                  # gauge -> 'no trial' cut

    def sh(k, f, z, br=1.0): return Shot(ph[k], f, (f[0] + 0.02, f[1] - 0.01), z, z * 1.05, bright=br)
    cuts = [(0, s1), (s1, s2), (s2, t_g2), (t_g2, s3), (s3, t_take), (t_take, end)]
    CR = [[sh('hook', (0.5, 0.42), 1.08), sh('hook', (0.56, 0.36), 1.45), sh('hook', (0.42, 0.5), 1.25), sh('hook', (0.6, 0.55), 1.6)],
          [sh('lineup', (0.38, 0.62), 1.55), sh('lineup', (0.6, 0.45), 1.3)],
          [sh('gauge', (0.5, 0.45), 1.1), sh('gauge', (0.35, 0.6), 1.5), sh('gauge', (0.65, 0.4), 1.3)],
          [sh('truth', (0.62, 0.5), 1.0), sh('truth', (0.35, 0.4), 1.5), sh('truth', (0.55, 0.7), 1.25)],
          [sh('truth', (0.45, 0.35), 1.35), sh('truth', (0.7, 0.6), 1.1), sh('truth', (0.3, 0.55), 1.6)],
          [sh('takeaway', (0.42, 0.45), 1.0, 1.25), sh('takeaway', (0.6, 0.4), 1.35, 1.25), sh('takeaway', (0.35, 0.55), 1.2, 1.25)]]
    EV = [[1.0, t_pc0 - 0.05, t_to0 - 0.05, t_to0 + 0.6], [t_nat + 0.7], [t_two], [t_tri], [t_wor, t_ord - 0.05, t_14 + 0.5],
          [t_take + 0.95, t_take + 1.9]]
    BEATS = [fill(EV[i], a, b) for i, (a, b) in enumerate(cuts)]

    for t in (s1, t_nat, s2, t_two, t_tri, s3, t_ord, t_take): tl.fx(t, 'tick', 0.6)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(t_tri + 0.05, 'slam', 0.6); tl.fx(t_14 + 0.5, 'pop', 0.7); tl.fx(t_take + 0.1, 'ding', 0.6)

    def nbeat(i, t): return max(0, sum(1 for x in BEATS[i] if x <= t) - 1)

    CR4 = [[sh('gauge', (0.62, 0.35), 1.3), sh('gauge', (0.4, 0.62), 1.6)],          # 'not proven': freckled/uneven-tone photo
           [sh('truth', (0.5, 0.45), 1.2), sh('truth', (0.3, 0.6), 1.5)],             # 5% = $14
           [sh('hook', (0.3, 0.62), 1.7), sh('hook', (0.68, 0.7), 1.45)]]            # per ml: back to the face, new crops

    def shot(i, t):
        if i == 4:
            k = 0 if t < t_ord - 0.05 else 1 if t < t_14 + 0.5 else 2
            return CR4[k][nbeat(i, t) % 2]
        return CR[i][nbeat(i, t) % len(CR[i])]

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        im = K.base(shot(i, t), u, t, top=620, bot=640)
        if i + 1 < len(cuts) and t > b - 0.15:
            k = (t - (b - 0.15)) / 0.15
            im = Image.blend(im, K.base(shot(i + 1, b), 0.0, t, top=620, bot=640), inout(k))
        return im

    def hero(im, p, t, cx=540, cy=1030, h=640): return K.tile(im, p, cx, cy, h, t, -9, wmax=640, pad=0.05)

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t); a, b = cuts[i]; nb = nbeat(i, t)
        if i == 0:                                                     # ---- hook: CLAIM, then PC 20% hero, then TO 5% hero
            K.headline(im, f"{A['pct']} isn't proven", 200, t, -1, 116)
            K.headline(im, f"better than {C['pct']}.", 335, t, -1, 116)
            if t < 1.0:                                                # (a) both bottles
                z = 1.0
                K.tile(im, A, 275, 1005, 640, t, -9, scale=z, wmin=470, pad=0.05)
                K.tile(im, C, 805, 1005, 640, t, -9, scale=z, wmin=470, pad=0.05)
                K.pill(im, A['pct'], 275, 540, 110, INK, WHITE, 1, 'bod:700-normal', 0.4)
                K.pill(im, C['pct'], 805, 540, 110, TEAL, WHITE, 1, 'bod:700-normal', 0.4)
            elif t < t_to0 - 0.05:                                     # (b) cut to Paula's Choice 20% hero by 1.0 s, re-staged on its name
                px = 600 if t < t_pc0 - 0.05 else 470
                K.tile(im, A, px, 1020 if px == 600 else 1000, 720, t, -9, wmin=520, pad=0.05)
                K.pill(im, "MYTH CHECK", 540, 540, 92, OX, WHITE, 1, 'sans:Bold', 0.4)
                K.pill(im, A['pct'], 245 if px == 600 else 900, 800, 130 if px != 600 else 140, INK, WHITE, 1, 'bod:700-normal', 0.4)
                if t >= t_pc0 - 0.05: K.ring(im, px, 930, 270, 290, t, t_pc0, d=0.5, double=False, pulse=True, col=AMBER)
            elif t < t_to0 + 0.6:                                      # (c) The Ordinary 5% hero
                K.tile(im, C, 480, 1020, 720, t, -9, wmin=520, pad=0.05)
                K.pill(im, C['pct'], 860, 760, 150, TEAL, WHITE, 1, 'bod:700-normal', 0.4)
                K.ring(im, 480, 930, 300, 380, t, t_to0, d=0.5, double=False, pulse=True, col=TEAL_L)
            else:                                                      # (d) side by side, 20 vs 5
                K.tile(im, A, 275, 1005, 640, t, -9, wmin=470, pad=0.05, scale=1.03)
                K.tile(im, C, 805, 1005, 640, t, -9, wmin=470, pad=0.05, scale=1.03)
                K.pill(im, f"{A['pct']} vs {C['pct']}", 540, 540, 110, OX, WHITE, 1, 'bod:700-normal', 0.4)
        elif i == 1:                                                   # ---- the lineup: stated %, 3 big tiles
            K.headline(im, "On the shelf:", 200, t, a, 130)
            for j, (p, t0, x) in enumerate(((A, a, 185), (B, t_nat - 0.1, 540), (C, a + 0.25, 895))):
                K.tile(im, p, x, 960, 560, t, t0, bsize=50, wmax=340, pad=0.05, scale=1.05 if (nb % 3 == j) else 1.0)
                pa = P(t, t0 + 0.15, 0.3)
                K.pill(im, p['pct'], x, 470, 100, OX if j < 2 else TEAL, WHITE, pa, 'bod:700-normal', 0.35)
        elif i == 2:                                                   # ---- TURN part 1: the studied band
            K.glass(im, (60, 140, 1020, 700), 'cream', 1.0, 44)
            text(im, "MOST STUDIES:", 110, 220, 92, TEAL, 'sans:Bold', 1.0, 1, 'l')
            text(im, "2–5%", 110, 360, 190, INK, 'bod:700-normal', 1.0, 1, 'l')
            X = K.gauge(im, 120, 960, 530, 2, 5, 20, t, a, 1.0, 34)
            text(im, "5%", X(5), 620, 92, (90, 84, 76), 'sans:SemiBold', 1.0)
            d = ImageDraw.Draw(im, 'RGBA')
            for j, (v, lab) in enumerate(((12, "12%"), (20, "20%"))):
                if t >= a + 0.5 + 0.4 * j:
                    d.line([(X(v) - 3, 490), (X(v) - 3, 570)], fill=OX + (255,), width=8)
                    text(im, lab, X(v), 620, 92, OX, 'sans:SemiBold', 1.0, 1, 'r' if v == 20 else 'c')
            for j, (p, x) in enumerate(((A, 185), (B, 540), (C, 895))):
                K.tile(im, p, x, 1100, 520, t, -9, wmax=330, pad=0.05, scale=1.05 if (j == 2 and nb % 2) else 1.0)
        elif i == 3:                                                   # ---- TURN part 2: no trial of 20 vs 5 (new composition)
            if t < t_tri - 0.05:
                K.glass(im, (60, 140, 1020, 330), 'dark', 1.0, 44)
                text(im, "20% vs 5%:", 110, 230, 120, WHITE, 'bod:700-normal', 1.0, 1, 'l')
                K.tile(im, A, 290, 1000, 600, t, -9, wmin=420, pad=0.05)
                K.tile(im, C, 800, 1000, 600, t, -9, wmin=420, pad=0.05)
                K.pill(im, "?", 545, 1000, 120, OX, WHITE, 1, 'bod:700-normal', 0.5)
            else:                                                      # 'no trial' lands: new card + re-staged tiles, emphasis swaps
                K.glass(im, (60, 120, 1020, 600), 'cream', 1.0, 44)
                text(im, "20% vs 5%:", 110, 210, 112, INK, 'bod:700-normal', 1.0, 1, 'l')
                text(im, "no trial found", 110, 345, 112, OX, 'bod:700-normal', 1.0, 1 + 0.08 * math.sin(math.pi * clamp((t - t_tri) / 0.35)) if 0 < t - t_tri < 0.35 else 1, 'l')
                text(im, "Most studies: 2–5%", 110, 485, 96, TEAL, 'bod:700-normal', 1.0, 1, 'l')
                big = nb % 2 == 1
                K.tile(im, A, 300 if big else 330, 1080 if big else 1130, 640 if big else 500, t, -9, wmin=440 if big else 380, pad=0.05)
                K.tile(im, C, 800 if big else 770, 1130 if big else 1080, 500 if big else 640, t, -9, wmin=380 if big else 440, pad=0.05)
        elif i == 4:                                                   # ---- truth + per-ml turn
            if t < t_ord - 0.05:
                K.glass(im, (60, 140, 1020, 560), 'dark', 1.0, 44)
                text(im, "Not proven better", 540, 250, 98, WHITE, 'bod:700-normal', 1.0)
                text(im, "(or worse).", 540, 380, 98, (250, 226, 190), 'bod:700-normal', P(t, t_wor - 0.15, 0.2))
                left = nb % 2 == 0
                K.tile(im, A, 290, 1030, 560, t, -9, wmax=460, pad=0.05, scale=1.05 if left else 0.97)
                K.tile(im, C, 790, 1030, 560, t, -9, wmax=460, pad=0.05, scale=0.97 if left else 1.05)
                K.ring(im, 290 if left else 790, 960, 240, 300, t, BEATS[4][nb] if nb < len(BEATS[4]) else a, d=0.4, double=False, pulse=True, col=AMBER if left else TEAL_L)
            elif t < t_14 + 0.5:                                       # The Ordinary 5% = $14, inside the studied band
                K.glass(im, (60, 140, 1020, 560), 'dark', 1.0, 44)
                text(im, f"{C['pct']} · {C['price']} · 100 ml", 540, 240, 112, WHITE, 'bod:700-normal', 1.0)
                text(im, "face & body lotion", 540, 365, 96, (250, 226, 190), 'sans:SemiBold', 1.0)
                text(im, "a studied dose", 540, 475, 96, AMBER, 'sans:SemiBold', 1.0)
                K.tile(im, C, 540 if nb % 2 else 580, 1060, 660, t, -9, wmin=500, pad=0.05, scale=1.0 if nb % 2 else 1.1)
            else:                                                      # per-ml (verified: $59 / 20 ml = $2.95, $14 / 100 ml = $0.14)
                K.glass(im, (30, 140, 1050, 700), 'cream', 1.0, 44)
                text(im, "PER ML", 80, 215, 92, TEAL, 'sans:Bold', 1.0, 1, 'l')
                text(im, f"Ordinary {C['pct']}", 80, 340, 92, INK, 'sans:SemiBold', 1.0, 1, 'l')
                text(im, "$0.14", 1015, 335, 100, INK, 'bod:700-normal', 1.0, 1, 'r')
                text(im, f"Paula's {A['pct']}", 80, 465, 92, OX, 'sans:SemiBold', 1.0, 1, 'l')
                text(im, "$2.95", 1015, 460, 100, OX, 'bod:700-normal', 1.0, 1, 'r')
                text(im, "(lotion vs serum)", 80, 595, 92, (96, 92, 86), 'sans:SemiBold', 1.0, 1, 'l')
                K.pill(im, "21x", 880, 220, 110, OX, WHITE, 1, 'bod:700-normal', 0.4)
                hot = nb % 2
                K.tile(im, A, 290, 1130, 500, t, -9, wmax=440, pad=0.05, scale=1.04 if hot else 0.98)
                K.tile(im, C, 790, 1130, 500, t, -9, wmax=440, pad=0.05, scale=0.98 if hot else 1.04)
        else:                                                          # ---- YOUR TAKEAWAY (<= 3 s) + decode CTA within 1 s
            K.glass(im, (40, 90, 1040, 865), 'cream', 1.0, 44)
            text(im, "YOUR TAKEAWAY", 95, 150, 92, TEAL, 'sans:Bold', 1.0, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 95, 245 + j * 90, 96, INK, 'bod:700-normal', 1.0, 1, 'l')
            text(im, "Studied: 2–5%", 95, 522, 96, TEAL, 'bod:700-normal', 1.0, 1, 'l')
            text(im, "Save this.", 95, 614, 92, INK, 'sans:Bold', 1.0, 1, 'l')
            ck = 1.0 if t >= a + 0.4 else 0.0
            text(im, "Comment a product,", 95, 706, 92, AMBER_D, 'sans:SemiBold', ck, 1, 'l')
            text(im, "we'll decode it.", 95, 796, 92, AMBER_D, 'sans:SemiBold', ck, 1, 'l')
            for j, (p, x) in enumerate(((A, 285), (C, 795))):
                K.tile(im, p, x, 1222, 440, t, -9, wmin=400, pad=0.05, scale=(1.06 if (nb % 2 == 1) == (j == 1) else 1.0))
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
