"""Layout R1C 'Want this?' variant R1-3 (V4b result-first, directive 2026-12-28-v4b §8 R1 + §11): the RESULT the viewer
wants on a real face photo (pores circled) with both bottles + prices, then the ingredient's mechanism drawn ON a real
pore close-up as a texture-smoothing wipe (acids: §11), the TURN (a front-of-bottle claim vs 'no published trial'), the
per-ml prices, 'Best formula' / 'Best value' (V4 §8) and the cream YOUR TAKEAWAY card (§7).

Different composition from R1-1 (v3_r1.py: depth slice + dose gauge + grade ladder): here a vertical wipe line sweeps
across the real skin and leaves it smoothed behind it, a label-quote card carries the turn, per-ml bars, and a two-row
picks card.

spec: photos {hook, macro, turn, perml, picks, takeaway}, hook_focus, a / b {slug, brand, price, product}, takeaway,
credit. Sentences: S0 hook, S1 brands/prices/'both 2%', S2 oil-soluble, S3 dead-cell glue, S4 label claim vs no trial,
S5 per ml, S6 best formula/value, S7 takeaway + question."""
import math
from PIL import Image, ImageDraw, ImageFilter
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)


def layout_R1C(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']
    s1, s2, s3, s4, s5, s6, s7 = (S(i) for i in range(1, 8))
    t_pc = min(s1 + 0.1, tl.word(r"paula", s1 - 0.2, s1 + 0.1, before=s2))
    t_to = tl.word(r"ordinary", t_pc + 1.0, t_pc + 2.4, before=s2)
    t_both = tl.word(r"^both", t_to + 0.5, t_to + 1.6, before=s2)
    t_lin = tl.word(r"lining", s2 + 1.5, s2 + 3.0, before=s3)
    t_clog = tl.word(r"clog", s3 + 1.2, s3 + 2.4, before=s4)
    t_shr = tl.word(r"shrink", s4 + 1.0, s4 + 2.4, before=s5)
    t_no = tl.word(r"^no$|published", t_shr + 0.8, t_shr + 1.8, before=s5)
    t_31 = tl.word(r"31|thirty", s5 + 0.8, s5 + 1.6, before=s6)
    t_25 = tl.word(r"25|twenty", t_31 + 0.5, t_31 + 1.4, before=s6)
    t_val = tl.word(r"value", s6 + 2.0, s6 + 3.4, before=s7)
    t_q = tl.word(r"which", s7 + 2.5, s7 + 4.0)

    hook = Shot(ph['hook'], tuple(spec.get('hook_focus', (0.45, 0.42))), (0.46, 0.40), 1.08, 1.14)
    mac = Shot(ph['macro'], (0.66, 0.37), (0.68, 0.39), 1.75, 1.65)
    trn = Shot(ph['turn'], (0.46, 0.42), (0.48, 0.40), 1.0, 1.05)
    pml = Shot(ph['perml'], (0.30, 0.55), (0.32, 0.53), 1.0, 1.05)
    pck = Shot(ph['picks'], (0.5, 0.5), (0.52, 0.48), 1.05, 1.0)
    take = Shot(ph['takeaway'], (0.42, 0.62), (0.40, 0.60), 1.35, 1.42, bright=1.05)
    cuts = [(0, s2), (s2, s4), (s4, s5), (s5, s6), (s6, s7), (s7, end)]
    shots = [hook, mac, trn, pml, pck, take]

    for t in (s1, t_to, t_both, s2, t_lin, s3, t_clog, s4, t_shr, t_no, s5, t_31, t_25, s6, t_val, s7, t_q):
        tl.fx(t, 'tick', 0.6)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(t_no + 0.05, 'slam', 0.6); tl.fx(s6 + 0.1, 'pop', 0.8); tl.fx(s7 + 0.2, 'ding', 0.6)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        ex = (1 + 0.16 * inout(clamp((t - t_to + 0.1) / 0.6))) if i == 0 else 1.0     # hook: push in at the 2nd brand
        im = K.base(shots[i], u, t, top=640, bot=660, extra=ex)
        if i + 1 < len(cuts) and t > b - 0.3:
            k = (t - (b - 0.3)) / 0.3
            im = Image.blend(K.base(shots[i], u, t, top=640, bot=660, extra=ex * (1 + 0.10 * inout(k))),
                             K.base(shots[i + 1], 0.0, t, top=640, bot=660), inout(k))
        if shots[i].pid in spec.get('tame', []):          # a saturated studio backdrop pulled toward the shared warm grade
            im.alpha_composite(Image.new('RGBA', im.size, (118, 92, 74, 105)))
        return im

    def wipe(im, t, t0, y0, y1, d=2.2):
        """texture-smoothing wipe (acids, V4b §11): a cream line sweeps left->right over the real skin; behind it the
        photo is softened and lifted (illustration of exfoliation, not a result)"""
        k = inout(clamp((t - t0) / d))
        if k <= 0: return
        x = int(W * k)
        if x > 4:
            reg = im.crop((0, y0, x, y1)).convert('RGB')
            sm = reg.filter(ImageFilter.GaussianBlur(9))
            sm = Image.blend(sm, Image.new('RGB', sm.size, (252, 238, 224)), 0.16)
            im.paste(sm, (0, y0))
        dd = ImageDraw.Draw(im, 'RGBA')
        dd.line([(x, y0), (x, y1)], fill=(252, 246, 236, 240), width=6)
        dd.ellipse((x - 16, (y0 + y1) / 2 - 16, x + 16, (y0 + y1) / 2 + 16), fill=AMBER + (255,))

    def bar(im, x0, y, w_full, frac, col, a):
        d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((x0, y - 22, x0 + w_full, y + 22), radius=22, fill=(218, 208, 192, int(255 * a)))
        d.rounded_rectangle((x0, y - 22, x0 + max(44, w_full * frac), y + 22), radius=22, fill=col + (int(255 * a),))

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                     # ---- hook: the result wanted, circled, + both bottles
            ex = 1 + 0.16 * inout(clamp((t - t_to + 0.1) / 0.6))
            cx, cy = hook.point(clamp(t / max(0.01, s2)), 0.80, 0.43, ex)
            K.ring(im, cx, cy, 150, 115, t, 0.0, d=0.8, col=AMBER)
            K.headline(im, "Want smaller-", 170, t, -1, 124)
            K.headline(im, "looking pores?", 305, t, -1, 124)
            hotA = t_pc - 0.05 <= t < t_to - 0.05; hotB = t_to - 0.05 <= t < t_both - 0.05
            sA = 1 + 0.07 * P(t, t_pc - 0.05, 0.25) * (1 - P(t, t_to - 0.05, 0.25))
            sB = 1 + 0.07 * P(t, t_to - 0.05, 0.25) * (1 - P(t, t_both - 0.05, 0.25))
            K.tile(im, A, 275, 1180, 450, t, -9, a=0.75 if hotB else 1.0, scale=sA)
            K.tile(im, B, 805, 1180, 450, t, -9, a=0.75 if hotA else 1.0, scale=sB)
            for p_, x, tt in ((A, 275, t_pc), (B, 805, t_to)):
                h_ = t - tt
                sc = 1 + 0.12 * math.sin(math.pi * clamp(h_ / 0.5)) if 0 < h_ < 0.5 else 1
                K.pill(im, p_['price'], x, 845, int(112 * sc), INK, WHITE, 1.0, 'bod:700-normal', 0.35)
            bk = P(t, t_both - 0.1, 0.3)
            K.pill(im, "BOTH 2% BHA", 540, 470, int(96 * (0.75 + 0.25 * back(bk))) if bk > 0 else 96, TEAL, WHITE, max(0.0, bk), 'sans:Bold', 0.4)
        elif i == 1:                                                   # ---- mechanism on a real pore close-up: the wipe
            a, b = cuts[1]
            K.headline(im, "Salicylic acid", 190, t, a - 0.1, 124)
            wipe(im, t, a + 0.3, 560, 1080, d=(s3 - a) - 0.4)
            c1 = P(t, a + 0.4, 0.35) * (1 - P(t, s3 - 0.2, 0.25))
            if c1 > 0:
                K.glass(im, (60, 300, 1020, 520), 'dark', c1, 36)
                text(im, "Oil-soluble:", 110, 365, 96, AMBER, 'bod:700-normal', c1, 1, 'l')
                text(im, "works in the pore", 110, 465, 92, WHITE, 'sans:SemiBold', P(t, t_lin - 0.2, 0.3) * c1, 1, 'l')
            c2 = P(t, s3 - 0.1, 0.35)
            if c2 > 0:
                wipe(im, t, s3, 560, 1080, d=(s4 - s3) - 0.4)
                K.glass(im, (60, 300, 1020, 520), 'dark', c2, 36)
                text(im, "Loosens the glue", 110, 365, 96, AMBER, 'bod:700-normal', c2, 1, 'l')
                text(im, "between dead cells", 110, 465, 92, WHITE, 'sans:SemiBold', c2, 1, 'l')
                K.pill(im, "CLOGS CAN CLEAR", 540, 1130, 92, TEAL, WHITE, P(t, t_clog - 0.1, 0.3), 'sans:Bold', 0.4)
            K.tile(im, A, 275, 1360, 300, t, a - 0.6, bsize=46)
            K.tile(im, B, 805, 1360, 300, t, a - 0.6, bsize=46)
        elif i == 2:                                                   # ---- TURN: the label claim vs no published trial
            a, b = cuts[2]
            K.headline(im, "The bottle says:", 190, t, a - 0.1, 116)
            qk = P(t, a + 0.3, 0.35)
            K.glass(im, (60, 300, 1020, 520), 'cream', qk, 36)
            text(im, "“shrinks enlarged", 540, 365, 96, INK, 'bod:700-normal', qk)
            text(im, "pores”", 540, 460, 96, INK, 'bod:700-normal', qk)
            nk = P(t, t_no - 0.1, 0.35)
            K.glass(im, (60, 560, 1020, 840), 'dark', nk, 40)
            text(im, "Published trial:", 110, 630, 96, WHITE, 'bod:700-normal', nk, 1, 'l')
            text(im, "none found", 110, 760, 124, (240, 120, 100), 'bod:700-normal', nk, 0.9 + 0.1 * back(nk), 'l')
            K.chip(im, 'C', 150, 920, 104, t, t_no + 0.5)
            text(im, "Brand data only", 230, 920, 92, WHITE, 'sans:Bold', P(t, t_no + 0.5, 0.3), 1, 'l')
            K.tile(im, A, 540, 1290, 400, t, a - 0.6)
        elif i == 3:                                                   # ---- per ml: close
            a, b = cuts[3]
            K.headline(im, "Per milliliter:", 190, t, a - 0.1, 124)
            ca = P(t, a + 0.2, 0.35)
            K.glass(im, (60, 300, 1020, 780), 'cream', ca, 44)
            ka = P(t, t_31 - 0.1, 0.3); kb = P(t, t_25 - 0.1, 0.3)
            text(im, A['brand'], 110, 380, 92, INK, 'sans:Bold', ca, 1, 'l')
            if ka > 0:
                bar(im, 110, 470, 520, 1.0, AMBER_D, ka); text(im, "$0.31", 980, 470, 104, INK, 'bod:700-normal', ka, 1, 'r')
            text(im, B['brand'], 110, 580, 92, INK, 'sans:Bold', ca, 1, 'l')
            if kb > 0:
                bar(im, 110, 670, 520, 0.25 / 0.31, TEAL, kb); text(im, "$0.25", 980, 670, 104, INK, 'bod:700-normal', kb, 1, 'r')
            K.pill(im, "CLOSE", 540, 860, 96, OX, WHITE, P(t, t_25 + 0.4, 0.3), 'sans:Bold', 0.5)
            K.tile(im, A, 275, 1260, 330, t, a - 0.6, bsize=46)
            K.tile(im, B, 805, 1260, 330, t, a - 0.6, bsize=46)
        elif i == 4:                                                   # ---- best formula (oily skin) / best value
            a, b = cuts[4]
            fa = P(t, a - 0.25, 0.25); va = P(t, t_val - 0.1, 0.3)
            K.pill(im, "BEST FORMULA", 540, 200, 92, AMBER_D, WHITE, fa, 'sans:Bold', 0.4)
            K.tile(im, A, 250, 540, 380, t, a - 0.5, scale=1 + 0.05 * fa * (1 - va))
            K.glass(im, (470, 400, 1050, 700), 'dark', fa, 36)
            text(im, "Oily skin", 760, 490, 100, WHITE, 'bod:700-normal', fa)
            text(im, "water base", 760, 610, 92, AMBER, 'sans:SemiBold', fa)
            K.pill(im, "BEST VALUE", 540, 900, 92, TEAL, WHITE, va, 'sans:Bold', 0.4)
            K.tile(im, B, 250, 1250, 360, t, t_val - 0.5, scale=1 + 0.05 * va)
            K.glass(im, (470, 1100, 1050, 1400), 'dark', va, 36)
            text(im, "$7.50", 760, 1190, 104, WHITE, 'bod:700-normal', va)
            text(im, "squalane", 760, 1310, 92, AMBER, 'sans:SemiBold', va)
        else:                                                          # ---- YOUR TAKEAWAY + question
            a, b = cuts[5]
            ka = P(t, a, 0.4)
            K.glass(im, (40, 120, 1040, 1060), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 90, 200, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 90, 320 + j * 112, 100, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
            sa = P(t, a + 0.7, 0.35)
            text(im, "2% salicylic acid", 90, 690, 92, TEAL, 'bod:700-normal', sa, 1, 'l')
            text(im, "Save this.", 90, 800, 92, AMBER_D, 'sans:SemiBold', sa, 1, 'l')
            qk = P(t, t_q - 0.1, 0.3)
            text(im, "Which one", 90, 900, 92, INK, 'sans:SemiBold', qk, 1, 'l')
            text(im, "do you use?", 90, 995, 92, INK, 'sans:SemiBold', qk, 1, 'l')
            K.tile(im, A, 300, 1290, 260, t, a + 0.3, bsize=46)
            K.tile(im, B, 780, 1290, 260, t, a + 0.45, bsize=46)
            pk = P(t, a + 2.6, 0.3)
            K.pill(im, A['price'], 300, 1530, 92, INK, WHITE, pk, 'sans:Bold', 0.3)
            K.pill(im, B['price'], 780, 1530, 92, INK, WHITE, pk, 'sans:Bold', 0.3)
            alt = int((t - a - 1.0) / 0.7) % 2 if t > a + 1.0 else -1
            if alt >= 0:
                cx = 300 if alt == 0 else 780
                K.ring(im, cx, 1280, 150, 205, t, a + 1.0 + 0.7 * int((t - a - 1.0) / 0.7), d=0.3, double=False, pulse=False,
                       col=AMBER if alt == 0 else TEAL_L)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
