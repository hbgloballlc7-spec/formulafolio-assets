"""Layout S3B 'Does it actually do that?' claim court, V4b real-photo look (directive 2026-12-28 V4 §2 S3 + V4b §1-§12):
a brand's own claim quoted over a real face photo with the bottle(s), the evidence behind it on frosted glass (an
evidence slider Unproven -> Some evidence -> Strong, with the cited study or 'brand data only' and a verdict stamp), the
TURN to a different claim on the same bottle that has strong evidence (UV-deflection overlay on a real sun-exposed skin
photo, then the trial numbers), Best formula / Best value, and the cream YOUR TAKEAWAY card.

spec: photos {hook, proof, uv, trial, takeaway}, a (claim brand) / b {slug, brand, price, product}, takeaway [lines], credit.
Sentences: S0 claim, S1 its proof, S2 turn, S3 trial numbers, S4 best formula / value, S5 takeaway."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, back, W, H, TEAL, TEAL_L, AMBER, AMBER_D, CREAM, INK, WHITE, GRADE

OX = (166, 50, 44)
GREEN = (36, 112, 72)


def layout_S3B(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; A, B = spec['a'], spec['b']
    sc, s1, s2, s3, s4, s5 = (S(i) for i in range(1, 7))          # sc = the claim sentence (brands + prices are S0)
    t_elf = tl.word(r"elf|e\.l\.f", 0.8, 1.5, before=sc)
    t38 = tl.word(r"38|thirty", 0.3, 0.9, before=t_elf); t15 = tl.word(r"15|fifteen", t_elf + 0.2, t_elf + 0.7, before=sc)
    t_clin = tl.word(r"clinic", sc + 0.4, sc + 1.0, before=s1)
    t_33 = tl.word(r"33|thirty", s1 + 0.6, s1 + 1.4, before=s2)
    t_4w = tl.word(r"^4$|^four", t_33 + 0.4, t_33 + 1.0, before=s2)
    t_pub = tl.word(r"publish", t_4w + 0.4, t_4w + 1.2, before=s2)
    t_real = tl.word(r"real", s2 + 1.2, s2 + 2.0, before=s3)
    t_45 = tl.word(r"half|4\.5", s3 + 1.2, s3 + 2.4, before=s4)
    t_24 = tl.word(r"24|twenty", t_45 + 0.8, t_45 + 2.2, before=s4)
    t_val = tl.word(r"value", s4 + 1.4, s4 + 2.6, before=s5)
    t_daily = tl.word(r"daily", t_45 + 0.3, t_45 + 1.0, before=s4)

    hook = Shot(ph['hook'], (0.55, 0.42), (0.57, 0.40), 1.0, 1.06)
    proof = Shot(ph['proof'], (0.5, 0.42), (0.5, 0.46), 1.05, 1.0)
    uv = Shot(ph['uv'], (0.42, 0.42), (0.46, 0.46), 1.15, 1.08)
    trial = Shot(ph['trial'], (0.55, 0.40), (0.55, 0.42), 1.0, 1.06)
    picks = Shot(ph.get('picks', ph['hook']), (0.5, 0.62), (0.5, 0.58), 1.25, 1.2)
    take = Shot(ph['takeaway'], (0.5, 0.50), (0.5, 0.46), 1.0, 1.04, bright=1.05)
    cuts = [(0, s1), (s1, s2), (s2, s3), (s3, s4), (s4, s5), (s5, end)]
    shots = [hook, proof, uv, trial, picks, take]

    for t in (t38, t_elf, t15, sc, t_clin, s1, t_33, t_4w, t_pub, s2, t_real, s3, t_45, t_24, s4, t_val, s5): tl.fx(t, 'tick', 0.6)
    for a, b in cuts[1:]: tl.fx(a - 0.12, 'whoosh', 0.7)
    tl.fx(t_pub + 0.4, 'slam', 0.6); tl.fx(t_24 + 0.05, 'slam', 0.6); tl.fx(s5 + 0.2, 'ding', 0.6)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        ex = (1 + 0.14 * inout(clamp((t - sc + 0.1) / 0.6))) if i == 0 else 1.0      # hook: push in on the claim
        im = K.base(shots[i], u, t, top=640, bot=660, extra=ex)
        if i + 1 < len(cuts) and t > b - 0.3:
            k = (t - (b - 0.3)) / 0.3
            im = Image.blend(K.base(shots[i], u, t, top=640, bot=660, extra=ex * (1 + 0.10 * inout(k))),
                             K.base(shots[i + 1], 0.0, t, top=640, bot=660), inout(k))
        if shots[i] is uv or (i + 1 < len(cuts) and shots[i + 1] is uv and t > b - 0.3):   # warm the B&W skin photo to the shared grade
            ov = Image.new('RGBA', im.size, (196, 128, 70, 70)); im.alpha_composite(ov)
        return im

    def slider(im, y, pos, a, label=None, col=AMBER):
        """evidence slider on a cream card: Unproven | Some evidence | Strong; pos 0..1"""
        if a <= 0.01: return
        x0, x1 = 120, 960
        d = ImageDraw.Draw(im, 'RGBA')
        for j, c in enumerate(((150, 140, 128), GRADE['B'], GREEN)):
            xa = x0 + (x1 - x0) * j / 3; xb = x0 + (x1 - x0) * (j + 1) / 3
            d.rounded_rectangle((xa + (0 if j == 0 else 4), y - 16, xb - (0 if j == 2 else 4), y + 16), radius=16, fill=c + (int(235 * a),))
        x = x0 + (x1 - x0) * pos
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=WHITE + (int(255 * a),), outline=INK + (int(255 * a),), width=6)
        return x

    def stamp(im, s, cx, cy, t, t0, col, size=112, rot=-6):
        k = P(t, t0, 0.3)
        if k <= 0: return
        sc = 1.35 - 0.35 * back(k)
        f = G['sans'](int(size * sc), 'Bold'); w = f.getlength(s) + size * 0.8 * sc; h = size * 1.5 * sc
        ov = Image.new('RGBA', (int(w) + 20, int(h) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle((10, 10, w + 10, h + 10), radius=int(h * 0.18), outline=col + (int(255 * k),), width=10)
        ov = ov.rotate(rot, expand=True, resample=Image.BICUBIC)
        v4b._paste(im, ov, int(cx - ov.width / 2), int(cy - ov.height / 2))
        text(im, s, cx, cy, int(size * sc), col, 'sans:Bold', k, 1, 'c', rot)

    def rays(im, t, t0, y_shield, a=1.0):
        """UV deflection: amber rays fall toward the skin and bounce off a translucent shield line"""
        k = P(t, t0, 0.4) * a
        if k <= 0: return
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle((0, y_shield - 10, W, y_shield + 10), fill=(200, 232, 236, int(120 * k)))
        d.line([(0, y_shield - 10), (W, y_shield - 10)], fill=(240, 250, 252, int(230 * k)), width=4)
        for j in range(7):
            x = 90 + j * 150; ph_ = ((t - t0) * 1.4 + j * 0.37) % 1.0
            ytop = 520; L = y_shield - ytop
            # incoming ray (diagonal), then a short reflected segment once it hits the shield
            xs, xe = x - 80, x
            yi = ytop + L * min(1.0, ph_ * 1.6)
            xi = xs + (xe - xs) * (yi - ytop) / L
            d.line([(xs, ytop), (xi, yi)], fill=AMBER + (int(230 * k),), width=7)
            if ph_ * 1.6 > 1.0:
                r = min(1.0, (ph_ * 1.6 - 1.0) / 0.6)
                d.line([(xe, y_shield), (xe + 80 * r, y_shield - L * 0.55 * r)], fill=(255, 214, 150, int(200 * k * (1 - 0.5 * r))), width=6)
        im.alpha_composite(ov)

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                     # ---- hook: the claim, quoted, + both bottles
            K.headline(im, "“Clinically", 165, t, -1, 128)
            K.headline(im, "tested”?", 300, t, -1, 128)
            qk = P(t, t_clin - 0.1, 0.3)
            K.glass(im, (90, 380, 990, 520 + 100 * qk), 'dark', 1.0, 34)
            if qk < 0.5: text(im, "for skin clarity?", 540, 450, 92, AMBER, 'sans:SemiBold', 1.0 - 2 * qk)
            else:
                text(im, "“to improve", 540, 450, 92, AMBER, 'sans:SemiBold', 2 * qk - 1)
                text(im, "skin clarity”", 540, 550, 92, AMBER, 'sans:SemiBold', 2 * qk - 1)
            mv = inout(clamp((t - sc + 0.1) / 0.5)); ek = P(t, t_elf - 0.1, 0.25) * (1 - mv); gone = inout(clamp((t - t_clin - 0.6) / 0.5))
            ax = 330 + 60 * mv; bx = 820 + 40 * mv
            if gone < 1: K.tile(im, B, bx + 260 * gone, 1135, 400, t, -9, a=(1.0 - 0.25 * mv) * (1 - gone), scale=(1 + 0.07 * ek) * (1 - 0.12 * mv))
            K.tile(im, A, ax + 150 * gone, 1080 + 40 * gone, 520, t, -9, scale=(1 + 0.05 * P(t, 0.0, 0.3) * (1 - ek)) * (1 + 0.12 * mv))
            pa = 1 + 0.16 * math.sin(math.pi * clamp((t - t38 + 0.05) / 0.5)) if t38 - 0.05 < t < t38 + 0.45 else 1
            pb = 1 + 0.16 * math.sin(math.pi * clamp((t - t15 + 0.05) / 0.5)) if t15 - 0.05 < t < t15 + 0.45 else 1
            K.pill(im, A['price'], ax + 150 * gone, 700 - 25 * mv + 40 * gone, int(112 * pa), INK, WHITE, 1.0, 'bod:700-normal', 0.35)
            K.pill(im, B['price'], bx + 260 * gone, 805 + 30 * mv, int(104 * pb), INK, WHITE, (1.0 - 0.3 * mv) * (1 - gone), 'bod:700-normal', 0.35)
        elif i == 1:                                                   # ---- the claim's proof: brand data only
            a, b = cuts[1]
            K.headline(im, "The proof:", 190, t, a - 0.2, 128)
            ca = P(t, a + 0.2, 0.35)
            K.glass(im, (60, 300, 1020, 1060), 'cream', ca, 44)
            text(im, "1 brand study", 110, 385, 112, INK, 'bod:700-normal', ca, 1, 'l')
            r1 = P(t, t_33 - 0.1, 0.3); r2 = P(t, t_4w - 0.1, 0.3); r3 = P(t, t_pub - 0.1, 0.3)
            text(im, "33 women", 110, 510, 92, INK, 'sans:SemiBold', r1, 1, 'l')
            text(im, "4 weeks", 620, 510, 92, INK, 'sans:SemiBold', r2, 1, 'l')
            text(im, "Not published", 110, 630, 100, OX, 'sans:Bold', r3, 1, 'l')
            sk = P(t, a + 0.3, 0.3)
            pos = 0.08 + 0.17 * P(t, t_pub, 0.5)
            slider(im, 780, pos, sk)
            text(im, "Unproven", 110, 870, 92, (110, 100, 90), 'sans:SemiBold', sk, 1, 'l')
            text(im, "Strong", 970, 870, 92, GREEN, 'sans:SemiBold', sk, 1, 'r')
            K.chip(im, 'C', 150, 985, 104, t, t_33 - 0.1)
            text(im, "Brand data only", 230, 985, 92, INK, 'sans:Bold', P(t, t_33 - 0.1, 0.3), 1, 'l')
            K.tile(im, A, 540, 1320, 400, t, a - 0.6)
        elif i == 2:                                                   # ---- TURN: the other claim (UV deflection on real skin)
            a, b = cuts[2]
            K.headline(im, "A different claim", 185, t, a - 0.1, 116)
            K.headline(im, "has real proof", 320, t, t_real - 0.15, 116, color=(250, 226, 190))
            rays(im, t, a + 0.2, 760)
            qk = P(t, a + 0.5, 0.35)
            K.glass(im, (90, 795, 990, 1135), 'cream', qk, 36)
            for j, ln in enumerate(("“help prevent the", "visible signs", "of aging”")):
                text(im, ln, 540, 858 + j * 104, 92, INK, 'bod:700-normal', qk)
            K.tile(im, A, 330, 1370, 280, t, a - 0.6, bsize=46)
            K.tile(im, B, 790, 1370, 280, t, a - 0.6, bsize=46)
        elif i == 3:                                                   # ---- the trial: 903 adults, 4.5 years, 24% less aging
            a, b = cuts[3]
            ca = P(t, a, 0.35); nk = P(t, t_24 - 0.1, 0.35)
            K.glass(im, (60, 130, 1020, 515 + 305 * nk), 'dark', ca, 44)
            text(im, "903 adults", 110, 220, 112, WHITE, 'bod:700-normal', ca, 1, 'l')
            text(im, "4.5 years", 110, 345, 104, WHITE, 'bod:700-normal', P(t, t_45 - 0.15, 0.3), 1, 'l')
            text(im, "Daily SPF 15+", 110, 460, 92, TEAL_L, 'sans:SemiBold', P(t, t_daily - 0.1, 0.3), 1, 'l')
            text(im, "24% less", 110, 615, 160, AMBER, 'bod:700-normal', nk, 0.9 + 0.1 * back(nk), 'l')
            text(im, "skin aging", 110, 765, 104, WHITE, 'bod:700-normal', nk, 1, 'l')
            # slider moves to Strong
            sk = P(t, t_24 + 0.3, 0.3)
            K.glass(im, (90, 845, 990, 1175), 'cream', sk, 36)
            slider(im, 910, 0.25 + 0.65 * P(t, t_24 + 0.5, 0.6), sk)
            text(im, "Unproven", 120, 1000, 92, (110, 100, 90), 'sans:SemiBold', sk, 1, 'l')
            text(im, "Strong", 960, 1000, 92, GREEN, 'sans:Bold', sk, 1, 'r')
            text(im, "Hughes 2013 · RCT", 540, 1100, 92, INK, 'sans:SemiBold', sk)
            K.tile(im, A, 300, 1380, 320, t, a - 0.6, bsize=46)
            K.tile(im, B, 790, 1380, 320, t, a - 0.6, bsize=46)
        elif i == 4:                                                   # ---- best formula / best value
            a, b = cuts[4]
            fa = P(t, a - 0.25, 0.25); va = P(t, t_val - 0.1, 0.3)
            K.pill(im, "BEST FORMULA", 540, 200, 92, AMBER_D, WHITE, fa, 'sans:Bold', 0.4)
            K.tile(im, A, 300, 530, 360, t, a - 0.5, scale=1 + 0.05 * fa * (1 - va))
            K.glass(im, (600, 400, 1010, 700), 'dark', fa, 36)
            text(im, "SPF 50", 805, 495, 120, WHITE, 'bod:700-normal', fa)
            text(im, "$38", 805, 620, 112, AMBER, 'bod:700-normal', fa)
            K.pill(im, "BEST VALUE", 540, 905, 92, TEAL, WHITE, va, 'sans:Bold', 0.4)
            K.tile(im, B, 300, 1260, 360, t, t_val - 0.5, scale=1 + 0.05 * va)
            K.glass(im, (600, 1085, 1010, 1385), 'dark', va, 36)
            text(im, "SPF 35", 805, 1180, 120, WHITE, 'bod:700-normal', va)
            text(im, "$15", 805, 1305, 112, AMBER, 'bod:700-normal', va)
            K.pill(im, "BOTH OVER SPF 15", 540, 1560, 92, GREEN, WHITE, P(t, t_val + 1.0, 0.3), 'sans:Bold', 0.4)
        else:                                                          # ---- YOUR TAKEAWAY
            a, b = cuts[5]
            ka = P(t, a, 0.4)
            K.glass(im, (40, 120, 1040, 1010), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 90, 200, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 90, 320 + j * 112, 100, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
            sa = P(t, a + 0.7, 0.35)
            text(im, "Hughes 2013 trial", 90, 690, 92, TEAL, 'bod:700-normal', sa, 1, 'l')
            text(im, "Save this.", 90, 800, 92, AMBER_D, 'sans:SemiBold', sa, 1, 'l')
            text(im, "What's your SPF?", 90, 905, 92, INK, 'sans:SemiBold', P(t, a + 1.3, 0.3), 1, 'l')
            K.tile(im, A, 300, 1260, 280, t, a + 0.3, bsize=46)
            K.tile(im, B, 780, 1260, 280, t, a + 0.45, bsize=46)
            sp_ = P(t, a + 1.5, 0.3); bt = int((t - a - 1.5) / 1.3) if t > a + 1.5 else -1
            K.pill(im, "SPF 50", 300, 1560, 112 if bt >= 0 and bt % 2 == 0 else 92, AMBER_D, WHITE, sp_, 'sans:Bold', 0.35)
            K.pill(im, "SPF 35", 780, 1560, 112 if bt % 2 == 1 else 92, TEAL, WHITE, sp_, 'sans:Bold', 0.35)
            alt = -1
            if alt >= 0:
                cx = 300 if alt == 0 else 780
                K.ring(im, cx, 1250, 160, 215, t, a + 1.0 + 0.7 * int((t - a - 1.0) / 0.7), d=0.3, double=False, pulse=False,
                       col=AMBER if alt == 0 else TEAL_L)
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
