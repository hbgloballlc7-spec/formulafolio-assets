"""Layout S2B 'Label translator', V4b real-photo look (directive 2026-12-28 V4 §2 S2 + V4b): a famous product's full
ingredient list translated line by line, every scene on a real Pexels photo with a Ken Burns move.

Hook (jar on a white studio tile over a real face photo, price + count + 'how many are actives?'), the top lines of the
label translated with function colours (frosted card over a real texture photo), the TURN: the whole label as a
58-segment strip coloured by function with the first peptide's line lit (cream glass over a real 'reading the label'
photo), peptide evidence grades (B / C) over a real macro skin photo, 'where the lines go' by job with the actives
reveal, a fairness beat, and the cream YOUR TAKEAWAY card (V4b §7).

spec: lines [[label, function]], photos {hook, label, turn, peptides, money, fair, takeaway}, a {slug, brand, price}, credit.
Sentences: hook, top lines, turn (first peptide + % not disclosed), peptide evidence, base count, actives, fairness,
takeaway, CTA."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

FN = {'base': ((150, 186, 204), "water"), 'emollient': ((222, 160, 84), "oil"), 'humectant': ((86, 170, 178), "moisture"),
      'other': ((178, 168, 150), "texture"), 'conditioning': ((160, 140, 196), "conditioning"),
      'preservative': ((196, 84, 70), "preservative"), 'active': ((64, 150, 96), "active")}


def layout_S2B(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A = spec['a']; L = spec['lines']; N = len(L)
    s1, s2, s3, s4, s5, s6, s7, s8 = (S(i) for i in range(1, 9))
    first_pep = next(i for i, x in enumerate(L) if 'peptide' in x[0].lower()) + 1
    n_act = sum(1 for x in L if x[1] == 'active')
    grp = {k: sum(1 for x in L if x[1] == k) for k in FN}
    n_base = grp['base'] + grp['other'] + grp['emollient'] + grp['humectant']
    w_top = [tl.word(p, s1 + 0.3 * j, s1 + 0.9 * j + 0.8, before=s2) for j, p in enumerate((r"water", r"oil", r"glycerin", r"fatty"))]
    t_much = tl.word(r"^much|^how", s2 + 1.0, s2 + 2.2, before=s3)
    t_two = tl.word(r"^two|^2", s3 + 0.6, s3 + 1.4, before=s4); t_seven = tl.word(r"seven|^7", t_two + 0.6, t_two + 2.0, before=s4)
    t_fair = s6

    hook = Shot(ph['hook'], (0.55, 0.30), (0.55, 0.27), 1.35, 1.42)
    lab = Shot(ph['label'], (0.5, 0.5), (0.47, 0.55), 1.12, 1.05)
    turn = Shot(ph['turn'], (0.5, 0.45), (0.5, 0.42), 1.0, 1.06)
    pep = Shot(ph['peptides'], (0.45, 0.5), (0.5, 0.5), 1.05, 1.1)
    money = Shot(ph['money'], (0.5, 0.5), (0.5, 0.46), 1.0, 1.05)
    fair = Shot(ph['fair'], (0.5, 0.4), (0.5, 0.36), 1.03, 1.08)
    take = Shot(ph['takeaway'], (0.5, 0.5), (0.52, 0.5), 1.06, 1.0)
    cuts = [(0, s1), (s1, s2), (s2, s3), (s3, s4), (s4, s6), (s6, s7), (s7, end)]
    shots = [hook, lab, turn, pep, money, fair, take]

    for t in [s1] + w_top + [s2, t_much, s3, t_two, t_seven, s4, s5, s6, s7]: tl.fx(t, 'tick', 0.6)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(s2 + 0.15, 'slam', 0.6); tl.fx(s5 + 0.1, 'pop', 0.8); tl.fx(s7 + 0.2, 'ding', 0.6)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        im = K.base(shots[i], u, t, top=620, bot=640)
        if i + 1 < len(cuts) and t > b - 0.3:
            k = (t - (b - 0.3)) / 0.3
            im = Image.blend(K.base(shots[i], u, t, top=620, bot=640, extra=1 + 0.10 * inout(k)),
                             K.base(shots[i + 1], 0.0, t, top=620, bot=640), inout(k))
        return im

    def strip(im, x0, x1, y, h, t, t0, lit=None, a=1.0, groups=False, hot=None):
        """the whole label as N segments coloured by function (drawn complete at once: every frame shows all N)"""
        if a <= 0.01: return
        d = ImageDraw.Draw(im, 'RGBA'); seg = (x1 - x0) / N
        order = list(range(N))
        if groups:                                  # regroup by job, keeping the count of each colour
            keys = ['base', 'other', 'emollient', 'humectant', 'conditioning', 'preservative', 'active']
            order = sorted(range(N), key=lambda i: keys.index(L[i][1]))
        k = P(t, t0, 0.5)
        for j, i in enumerate(order):
            col = FN[L[i][1]][0]; aa = a
            if hot and L[i][1] not in hot: aa = a * 0.35
            hh = h * (1.35 if lit and i + 1 == lit else 1)
            d.rectangle((x0 + j * seg + 1, y - hh / 2, x0 + (j + 1) * seg - 2, y + hh / 2), fill=col + (int(255 * aa * (0.4 + 0.6 * k)),))

    t58 = tl.word(r"fifty|^58", 1.0, 2.2, before=s1); t_how = tl.word(r"^how", t58 + 0.4, t58 + 1.5, before=s1)

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                     # ---- hook
            K.headline(im, f"{N} ingredients.", 200, t, -1, 136)
            K.headline(im, "How many actives?", 340, t, -1, 100, color=(250, 226, 190))
            K.ring(im, 540, 1090, 330, 330, t, 0.45, d=0.6, double=True, pulse=True)
            t_pr = tl.word(r"seventy|^\$?72", 0.4, 1.4, before=s1)
            ps = 1 + 0.12 * math.sin(math.pi * clamp((t - t_pr) / 0.5)) if t_pr < t < t_pr + 0.5 else 1
            K.tile(im, A, 540, 1090, 560, t, -9, scale=1 + 0.07 * P(t, t_how - 0.1, 0.4))
            K.pill(im, A['price'], 215, 690, int(108 * ps), INK, WHITE, 1, 'bod:700-normal', 0.4)
            k58 = 1 + 0.12 * math.sin(math.pi * clamp((t - t58) / 0.5)) if t58 < t < t58 + 0.5 else 1
            K.pill(im, f"{N} lines", 540, 470, int(92 * k58), TEAL, WHITE, P(t, 0.7, 0.3), 'sans:Bold', 0.35)
            hk = P(t, t_how - 0.1, 0.4)
            if hk > 0: K.pill(im, "actives = ?", 540, 590, 92, (64, 150, 96), WHITE, hk, 'sans:Bold', 0.4)
        elif i == 1:                                                   # ---- top of the label, translated
            a, b = cuts[1]
            K.headline(im, "Line by line.", 215, t, a, 108, x=70, anchor='l')
            K.tile(im, A, 900, 300, 250, t, a - 0.6)
            n = sum(1 for j in range(4) if t >= w_top[j] - 0.08)
            ga = P(t, a, 0.35)
            K.glass(im, (60, 500, 1020, 500 + 140 + 190 * max(1, n)), 'dark', ga, 44)
            text(im, "Biggest first", 110, 575, 92, (224, 214, 198), 'sans:Bold', P(t, a + 0.1, 0.3), 1, 'l')
            for j in range(4):
                lab_, fn = L[j]; tj = w_top[j] - 0.08; ra = P(t, tj, 0.3); y = 700 + j * 190
                if ra <= 0: continue
                text(im, str(j + 1), 140, y + 40, 110, AMBER, 'bod:700-normal', ra)
                text(im, lab_, 230, y, 92, WHITE, 'sans:SemiBold', ra, 1, 'l')
                ImageDraw.Draw(im, 'RGBA').rounded_rectangle((230, y + 62, 262, y + 94), radius=8, fill=FN[fn][0] + (int(255 * ra),))
                text(im, FN[fn][1], 285, y + 80, 92, FN[fn][0], 'sans:SemiBold', ra, 1, 'l')
        elif i == 2:                                                   # ---- TURN: the first peptide is line N
            a, b = cuts[2]
            ca = P(t, a, 0.35)
            K.glass(im, (60, 150, 1020, 1010), 'cream', ca, 44)
            text(im, "FIRST PEPTIDE", 110, 240, 92, TEAL, 'sans:Bold', ca, 1, 'l')
            text(im, f"Line {first_pep}", 110, 400, 200, INK, 'bod:700-normal', ca, 0.9 + 0.1 * ease(ca), 'l')
            text(im, f"of {N} lines", 970, 525, 92, (110, 100, 90), 'sans:SemiBold', ca, 1, 'r')
            strip(im, 110, 970, 620, 90, t, a + 0.15, lit=first_pep, a=ca)
            seg = (970 - 110) / N; xl = 110 + (first_pep - 0.5) * seg
            kk = P(t, a + 0.5, 0.35)
            if kk > 0:
                d = ImageDraw.Draw(im, 'RGBA'); d.polygon([(xl - 16, 695), (xl + 16, 695), (xl, 672)], fill=(64, 150, 96, int(255 * kk)))
                text(im, "peptide", xl - 20, 760, 92, (40, 110, 70), 'sans:Bold', kk, 1, 'l')
            nk = P(t, t_much - 0.1, 0.35)
            if nk > 0:
                K.pill(im, "% not disclosed", 540, 905, 96, (166, 50, 44), WHITE, nk, 'sans:Bold', 0.4)
            K.tile(im, A, 540, 1295, 300, t, a - 0.6)
        elif i == 3:                                                   # ---- peptide evidence (B / C)
            a, b = cuts[3]
            K.headline(im, "9 peptides.", 215, t, a, 112, x=70, anchor='l')
            # peptides = firmness: a fine grid over the real skin that tightens through the scene (V4b §11)
            gk = P(t, a, 0.5) * 0.55; sp_ = 96 - 22 * inout(clamp((t - a) / max(0.1, b - a)))
            if gk > 0:
                dd = ImageDraw.Draw(im, 'RGBA'); x = 540 % sp_
                while x < W: dd.line([(x, 0), (x, 1460)], fill=(252, 246, 236, int(45 * gk)), width=2); x += sp_
                y = 960 % sp_
                while y < 1460: dd.line([(0, y), (W, y)], fill=(252, 246, 236, int(45 * gk)), width=2); y += sp_
            K.tile(im, A, 900, 300, 250, t, a - 0.6)
            nb = 1 if t < t_seven - 0.05 else 2
            gb = P(t, a, 0.35); K.glass(im, (60, 470, 1020, 850 if nb == 1 else 1420), 'dark', gb, 44)
            text(im, "Each one checked:", 110, 560, 92, (224, 214, 198), 'sans:SemiBold', gb * (1 - P(t, t_two - 0.05, 0.12)), 1, 'l')
            K.chip(im, 'B', 150, 570, 112, t, t_two - 0.05)
            rb = P(t, t_two - 0.05, 0.35)
            text(im, "2 of 9", 240, 565, 110, WHITE, 'bod:700-normal', rb, 1, 'l')
            text(im, "small human studies", 100, 680, 90, AMBER, 'sans:SemiBold', P(t, t_two + 0.3, 0.3), 1, 'l')
            text(im, "Schagen 2017", 100, 780, 92, (224, 214, 198), 'sans:Medium', P(t, t_two + 0.6, 0.3), 1, 'l')
            if nb == 2:
                K.chip(im, 'C', 150, 935, 112, t, t_seven - 0.05)
                rc = P(t, t_seven - 0.05, 0.35)
                text(im, "7 of 9", 240, 930, 110, WHITE, 'bod:700-normal', rc, 1, 'l')
                text(im, "no peer-reviewed", 100, 1045, 92, (230, 230, 224), 'sans:SemiBold', P(t, t_seven + 0.3, 0.3), 1, 'l')
                text(im, "human trials found", 100, 1145, 92, (230, 230, 224), 'sans:SemiBold', P(t, t_seven + 0.3, 0.3), 1, 'l')
                text(im, "our PubMed search", 100, 1250, 92, (200, 194, 184), 'sans:Medium', P(t, t_seven + 0.7, 0.3), 1, 'l')
                text(im, "C = weak evidence", 100, 1350, 92, (200, 194, 184), 'sans:Medium', P(t, t_seven + 1.1, 0.3), 1, 'l')
        elif i == 4:                                                   # ---- where the lines go (by job) + actives reveal
            a, b = cuts[4]
            reveal = t >= s5 - 0.05
            K.headline(im, f"{n_act} of {N}." if reveal else "Lines by job.", 200, t, s5 - 0.05 if reveal else a, 140)
            ca = P(t, a, 0.35)
            K.glass(im, (60, 330, 1020, 1100), 'cream', ca, 44)
            real = t >= s5 + 1.2
            strip(im, 110, 970, 420, 80, t, a + 0.1, a=ca, groups=not real, hot=('active',) if reveal else None)
            rows = [(n_base, "cream base", ('base', 'other', 'emollient', 'humectant'), (140, 120, 96)),
                    (grp['conditioning'], "conditioning", ('conditioning',), FN['conditioning'][0]),
                    (grp['preservative'], "preservatives", ('preservative',), FN['preservative'][0]),
                    (n_act, "brand actives", ('active',), FN['active'][0])]
            for j, (n, lab_, keys, col) in enumerate(rows):
                y = 560 + j * 135; ra = P(t, a + 0.35 + 0.25 * j, 0.3)
                if reveal and j != 3: ra *= 0.45
                ImageDraw.Draw(im, 'RGBA').rounded_rectangle((110, y - 28, 166, y + 28), radius=10, fill=col + (int(255 * ra),))
                text(im, str(n), 300, y, 110, INK, 'bod:700-normal', ra, 1, 'r')
                text(im, "lines 8–18" if (real and j == 3) else lab_, 340, y, 92, INK, 'sans:SemiBold', ra, 1, 'l')
            K.tile(im, A, 540, 1335, 280, t, a - 0.6)
        elif i == 5:                                                   # ---- fairness
            a, b = cuts[5]
            K.headline(im, "To be fair.", 215, t, a, 140)
            K.tile(im, A, 540, 720, 560, t, a - 0.6)
            ka = P(t, a + 0.5, 0.35)
            K.glass(im, (60, 1090, 1020, 1460), 'dark', ka, 40)
            text(im, "That base is what", 540, 1170, 92, WHITE, 'sans:SemiBold', ka)
            text(im, "makes it a cream.", 540, 1275, 92, AMBER, 'sans:SemiBold', ka)
            text(im, "$72 · 50 ml", 540, 1385, 92, (224, 214, 198), 'sans:Medium', P(t, a + 0.9, 0.3))
        else:                                                          # ---- YOUR TAKEAWAY (staged: rule, save, CTA, stat)
            a, b = cuts[6]
            ka = P(t, a, 0.4)
            K.glass(im, (60, 130, 1020, 1000), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 110, 215, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(("A label's order", "isn't a dose.", "Look for a", "stated %.")):
                text(im, ln, 110, 345 + j * 122, 108, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
            text(im, "Save this.", 110, 840, 92, AMBER_D, 'sans:SemiBold', P(t, a + 0.9, 0.35), 1, 'l')
            t_cm = tl.word(r"comment", a + 1.0, a + 2.0)
            text(im, "Comment a product", 110, 940, 92, AMBER_D, 'sans:SemiBold', P(t, t_cm - 0.1, 0.35), 1, 'l')
            push = 1.0 + 0.08 * clamp((t - a) / max(0.5, end - a))
            K.tile(im, A, 290, 1290, 280, t, a - 0.6, scale=push)
            ra = P(t, t_cm + 0.9, 0.3)
            if ra > 0:
                K.glass(im, (540, 1110, 990, 1420), 'dark', ra, 36)
                hot = int((t - t_cm - 0.9) / 0.8) % 2
                text(im, "Actives:", 760, 1190, 92, (64, 150, 96) if hot == 0 else TEAL_L, 'sans:Bold', ra)
                text(im, f"{n_act} of {N}", 760, 1320, int(120 * (1.06 if hot == 0 else 1.0)), WHITE, 'bod:700-normal', ra)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
