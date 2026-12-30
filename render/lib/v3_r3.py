"""Layout R3 'Which step is worth paying for' (V4b result-first R3 'reverse the routine', directive 2026-12-28-v4b §8):
a real dewy-skin photo -> the 3 steps' bottles (brands spoken in the first 3 s) -> each step on its own real photo with its own
overlay (hydrate: water drops drawn into the top layer; seal: a brick-wall barrier sealing over cream on skin; protect: UV rays
deflecting off a sunlit hand) -> the turn: the seal step's 14x per-ml gap -> per-column facts (2:4:2 vs plant lipids) ->
Best formula / Best value -> SPF pick for sensitive skin -> cream YOUR TAKEAWAY card with the per-ml number.

spec: photos {hook, hydrate, seal, protect}, steps [3 x {slug, brand, price, product}], seal_value {...}, takeaway, credit.
Sentences S0..S10 as in work/v3/v4b_r3_glow.json."""
import math
from PIL import Image, ImageDraw
import v4b
from v4b import Shot, P, ease, inout, clamp, W, H, TEAL, TEAL_L, AMBER, AMBER_D, INK, WHITE

GREEN = (36, 112, 72); RED = (166, 50, 44)


def layout_R3(spec, tl, G):
    K = v4b.Kit(G); text = K.text; S = tl.s; end = tl.end
    ph = spec['photos']; st = spec['steps']; SV = spec['seal_value']
    s1, s2, s3, s4, s5, s6, s7, s8, s9, s10 = (S(i) for i in range(1, 11))
    t_b1 = tl.word(r"ordinary", s1, s1 + 0.4, before=s2)
    t_b2 = tl.word(r"skinceut", t_b1 + 0.2, t_b1 + 0.7, before=s2)
    t_b3 = tl.word(r"elta|^md", t_b2 + 0.2, t_b2 + 0.8, before=s2)
    t_gb = tl.word(r"grade", s2 + 0.8, s2 + 2.0, before=s3)
    t_cov = tl.word(r"ninety|9\.90|^covers", s2 + 1.6, s3 - 1.0, before=s3)
    t_14 = tl.word(r"fourteen|^14", s3 + 0.6, s3 + 1.8, before=s4)
    t_old = tl.word(r"older", s4 + 1.0, s4 + 2.5, before=s5)
    t_val = tl.word(r"value", s6 + 1.0, s6 + 2.4, before=s7)
    t_24 = tl.word(r"twenty|^24", s7 + 0.8, s7 + 2.0, before=s8)
    t_zinc = tl.word(r"^zinc", s8 + 1.2, s8 + 2.4, before=s9)
    t_save = tl.word(r"^save", s10 + 2.5, end - 1.2)

    hook = Shot(ph['hook'], (0.5, 0.27), (0.48, 0.27), 1.55, 1.62, bright=1.12)
    hyd = Shot(ph['hydrate'], (0.5, 0.33), (0.48, 0.31), 1.25, 1.31, bright=1.18)
    hyd2 = Shot(ph['hydrate'], (0.55, 0.38), (0.52, 0.36), 1.7, 1.8, bright=1.18)
    seal = Shot(ph['seal'], (0.5, 0.5), (0.5, 0.46), 1.04, 1.10, bright=1.15)
    seal2 = Shot(ph['seal'], (0.55, 0.6), (0.52, 0.58), 1.35, 1.28, bright=1.1)
    seal3 = Shot(ph['seal'], (0.45, 0.35), (0.48, 0.38), 1.6, 1.5, bright=1.12)
    prot = Shot(ph['protect'], (0.45, 0.5), (0.5, 0.5), 1.05, 1.10, bright=1.12)
    prot2 = Shot(ph['protect'], (0.62, 0.42), (0.58, 0.45), 1.6, 1.5, bright=1.12)
    take = Shot(ph['hook'], (0.5, 0.27), (0.5, 0.27), 1.65, 1.58, bright=1.1)
    cuts = [(0, s2), (s2, s3), (s3, s4), (s4, s6), (s6, s7), (s7, s8), (s8, s10), (s10, end)]
    shots = [hook, hyd, seal, seal2, seal3, prot, prot2, take]

    for t in (s1, t_b1, t_b2, t_b3, s2, t_gb, t_cov, s3, t_14, s4, t_old, s5, s6, t_val, s7, t_24, s8, t_zinc, s9, s10, t_save):
        tl.fx(t, 'tick', 0.6)
    for t in (s2, s3, s4, s6, s7, s8, s10): tl.fx(t - 0.12, 'whoosh', 0.7)
    tl.fx(t_14, 'slam', 0.7); tl.fx(s6 + 0.1, 'pop', 0.8); tl.fx(s10 + 0.2, 'ding', 0.6)

    def base(i, t):
        a, b = cuts[i]; u = clamp((t - a) / max(0.01, b - a))
        sh = shots[i]
        if i == 1 and t >= t_cov - 0.1: sh = hyd2; u = clamp((t - t_cov) / 2.0)          # hydrate beat 2: push in
        im = K.base(sh, u, t, top=620, bot=640)
        if i + 1 < len(cuts) and t > b - 0.3:
            k = (t - (b - 0.3)) / 0.3
            im2 = K.base(shots[i + 1], 0.0, t, top=620, bot=640)
            im = K.base(sh, u, t, top=620, bot=640, extra=1 + 0.10 * inout(k))
            im = Image.blend(im, im2, inout(k))
        return im

    def step_head(im, n, word, t, t0, col=AMBER):
        k = P(t, t0, 0.35)
        if k <= 0: return
        d = ImageDraw.Draw(im, 'RGBA'); r = 62; cx, cy = 130, 190
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (int(255 * k),))
        text(im, str(n), cx, cy, 96, INK, 'bod:700-normal', k)
        text(im, word, 220, 190, 140, WHITE, 'bod:700-normal', k, 1, 'l')

    def price_tag(im, s, cx, cy, a=1.0, size=96):
        K.pill(im, s, cx, cy, size, INK, WHITE, a, 'bod:700-normal', 0.35)

    def bricks(im, t, t0, y0, rows=5, dur=1.0):
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        bw, bh = 170, 74; n = int(clamp((t - t0) / dur) * rows * 8); c = 0
        for r_ in range(rows):
            off = 0 if r_ % 2 == 0 else bw // 2
            for cI in range(-1, 7):
                x = cI * bw + off; y = y0 + r_ * bh
                if x > W or x + bw < 0: continue
                c += 1
                if c > n: continue
                d.rounded_rectangle((x + 5, y + 5, x + bw - 5, y + bh - 5), radius=10, fill=(248, 242, 232, 110), outline=(252, 246, 236, 220), width=3)
        im.alpha_composite(ov)

    def f(t):
        i, u = v4b.scenes_at(t, cuts)
        im = base(i, t)
        if i == 0:                                                     # ---- hook: goal + stake + the 3 steps' bottles
            K.ring(im, 330, 640 - 15 * inout(clamp(t / max(0.01, s2))), 170, 90, t, 0.0, d=0.9)
            K.headline(im, "Want this glow?", 160, t, -1, 132)
            K.glass(im, (60, 250, 1020, 390), 'dark', 1.0, 36)
            text(im, "Which is worth $155?", 540, 320, 92, AMBER, 'bod:700-normal', 1.0)
            xs = (180, 540, 900); tts = (t_b1, t_b2, t_b3)
            for j, p in enumerate(st):
                hot = t >= tts[j] - 0.05 and (j == 2 or t < tts[j + 1] - 0.05) and t < s2 - 0.3
                K.tile(im, p, xs[j], 1110, 450, t, -9, scale=1.05 if hot else 1.0, wmax=330, pmax=330, bsize=46)
                price_tag(im, p['price'], xs[j], 800)
        elif i == 1:                                                   # ---- 1 HYDRATE: drops drawn into the top layer
            a, b = cuts[1]
            step_head(im, 1, "Hydrate", t, a - 0.1, TEAL_L)
            ys = 440; k = P(t, a + 0.2, 0.5)
            if k > 0:
                ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
                d.rectangle((0, ys, int(W * k), ys + 100), fill=TEAL + (70,))
                d.line([(0, ys), (W * k, ys)], fill=(252, 246, 236, 220), width=3)
                im.alpha_composite(ov)
                d = ImageDraw.Draw(im, 'RGBA')
                for j in range(7):
                    ph_ = (t - a - 0.3 - 0.18 * j) % 2.0
                    x = 120 + 140 * j; y = 330 + (ys + 50 - 330) * inout(clamp(ph_ / 1.3))
                    r = 16 if ph_ < 1.3 else 16 + 6 * math.sin((ph_ - 1.3) * 6)
                    d.ellipse((x - r, y - r * 1.2, x + r, y + r), fill=(200, 236, 240, 220))
            ca = P(t, a + 0.4, 0.3)
            K.glass(im, (50, 580, 1030, 700), 'dark', ca, 36)
            text(im, "Hyaluronic acid", 90, 640, 92, WHITE, 'sans:SemiBold', ca, 1, 'l')
            K.chip(im, 'B', 960, 640, 100, t, t_gb)
            K.tile(im, st[0], 540, 1110, 500, t, a + 0.1)
            if t >= t_cov - 0.1:
                K.pill(im, "$9.90 COVERS IT", 540, 785, 100, GREEN, WHITE, P(t, t_cov - 0.1, 0.25), 'sans:Bold', 0.4)
        elif i == 2:                                                   # ---- 2 SEAL: the turn, 14x per ml
            a, b = cuts[2]
            step_head(im, 2, "Seal", t, a - 0.1, AMBER)
            bricks(im, t, a + 0.1, 330, rows=4, dur=0.9)
            K.tile(im, st[1], 290, 1020, 400, t, a + 0.15, wmax=480)
            K.tile(im, SV, 790, 1020, 400, t, a + 0.35, wmax=480)
            sk = P(t, t_14 - 0.08, 0.25)
            if sk > 0:
                sc = 1 + 0.25 * (1 - ease(clamp((t - t_14 + 0.08) / 0.3)))
                K.glass(im, (60, 330, 1020, 640), 'dark', sk, 40)
                text(im, "14x per ml", 540, 430, 140, AMBER, 'bod:700-normal', sk, sc)
                text(im, "$3.23 vs $0.23", 540, 570, 100, WHITE, 'bod:700-normal', P(t, t_14 + 0.5, 0.3))
        elif i == 3:                                                   # ---- why: per-column facts on a cream-on-skin close-up
            a, b = cuts[3]
            bricks(im, t, a - 2, 140, rows=3, dur=0.1)
            K.tile(im, st[1], 290, 760, 400, t, a - 0.5, wmax=480)
            K.tile(im, SV, 790, 760, 400, t, a - 0.5, wmax=480)
            la = P(t, a + 0.3, 0.3)
            K.glass(im, (30, 1090, 535, 1410), 'cream', la, 36)
            text(im, "2:4:2", 282, 1155, 100, INK, 'bod:700-normal', la)
            text(im, "extra", 282, 1255, 92, AMBER_D, 'bod:700-normal', la)
            text(im, "cholesterol", 282, 1345, 92, AMBER_D, 'bod:700-normal', la)
            ga = P(t, t_old - 0.1, 0.3)
            K.chip(im, 'B', 490, 1090, 92, t, t_old)
            va = P(t, s5 - 0.1, 0.3)
            K.glass(im, (545, 1090, 1050, 1410), 'cream', va, 36)
            text(im, "plant", 797, 1155, 100, INK, 'bod:700-normal', va)
            text(im, "versions", 797, 1255, 92, TEAL, 'bod:700-normal', va)
            text(im, "of 3 lipids", 797, 1345, 92, TEAL, 'bod:700-normal', va)
            if ga > 0 and t < s5 - 0.1:
                K.glass(im, (60, 380, 1020, 520), 'dark', ga, 32)
                text(im, "Older skin · small study", 540, 450, 92, WHITE, 'sans:SemiBold', ga)
        elif i == 4:                                                   # ---- seal verdict
            a, b = cuts[4]
            K.headline(im, "For the seal:", 190, t, a - 0.3, 132)
            fa = P(t, a + 0.1, 0.3); va = P(t, t_val - 0.1, 0.3)
            K.pill(im, "FORMULA", 290, 340, 92, AMBER_D, WHITE, fa, 'sans:Bold', 0.35)
            K.pill(im, "VALUE", 790, 340, 92, TEAL, WHITE, va, 'sans:Bold', 0.35)
            K.tile(im, st[1], 290, 720, 400, t, a - 0.4, wmax=480, scale=1.06 if t < t_val - 0.1 else 1.0)
            K.tile(im, SV, 790, 720, 400, t, a - 0.3, wmax=480, scale=1.06 if t >= t_val - 0.1 else 1.0)
            text(im, "older skin", 290, 1110, 92, WHITE, 'sans:SemiBold', fa)
            price_tag(im, "$0.23/ml", 790, 1115, va, 92)
        elif i == 5:                                                   # ---- 3 PROTECT: UV rays deflecting
            a, b = cuts[5]
            step_head(im, 3, "Protect", t, a - 0.1, (120, 200, 150))
            d = ImageDraw.Draw(im, 'RGBA'); hx, hy = 560, 900
            for j in range(5):
                k = clamp((t - a - 0.2 - 0.25 * j) / 0.7)
                if k <= 0: continue
                sx, sy = 980 - 60 * j, 380 + 40 * j
                mx = sx + (hx + 40 * j - 100 - sx) * min(1, k * 1.6); my = sy + (hy - 60 + 30 * j - sy) * min(1, k * 1.6)
                d.line([(sx, sy), (mx, my)], fill=(255, 214, 120, 230), width=6)
                if k > 0.62:
                    kk = (k - 0.62) / 0.38
                    d.line([(mx, my), (mx - 260 * kk, my - 120 * kk + 40 * j)], fill=(255, 214, 120, int(200 * (1 - 0.4 * kk))), width=6)
            K.glow(im, hx - 60, hy - 30, 200, 0.6 * P(t, a + 0.6, 0.4))
            ga = P(t, t_24 - 0.1, 0.35)
            K.glass(im, (50, 1060, 1030, 1340), 'dark', ga, 36)
            K.chip(im, 'A', 140, 1135, 104, t, t_24)
            text(im, "24% less aging", 230, 1135, 92, WHITE, 'sans:SemiBold', ga, 1, 'l')
            text(im, "Hughes 2013, n=903", 100, 1260, 92, AMBER, 'sans:SemiBold', ga, 1, 'l')
            K.tile(im, st[2], 870, 640, 360, t, a - 0.6, pmax=300)
        elif i == 6:                                                   # ---- SPF pick for sensitive skin, then any SPF 30+
            a, b = cuts[6]
            K.headline(im, "For sensitive skin:", 190, t, a - 0.3, 108)
            K.tile(im, st[2], 540, 700, 500, t, a - 0.6, scale=1.0 if t < s9 - 0.1 else 0.86)
            price_tag(im, st[2]['price'], 860, 420, P(t, a + 0.3, 0.3))
            za = P(t, t_zinc - 0.1, 0.35)
            if t < s9 - 0.1:
                K.pill(im, "ZINC OXIDE", 540, 1090, 100, (40, 34, 30), WHITE, za, 'sans:Bold', 0.4)
            else:
                va = P(t, s9 - 0.1, 0.35)
                K.glass(im, (40, 1030, 1040, 1300), 'cream', va, 40)
                text(im, "OR ANY", 540, 1095, 92, TEAL, 'sans:Bold', va)
                sp_ = 1 + 0.08 * math.sin(math.pi * clamp((t - s9 - 1.2) / 0.5)) if s9 + 1.2 < t < s9 + 1.7 else 1
                text(im, "SPF 30+, worn daily", 540, 1215, 100, INK, 'bod:700-normal', va, sp_)
        else:                                                          # ---- YOUR TAKEAWAY + the number + the three picks
            a, b = cuts[7]
            ka = P(t, a, 0.4)
            K.glass(im, (60, 110, 1020, 1000), 'cream', ka, 44)
            text(im, "YOUR TAKEAWAY", 110, 185, 92, TEAL, 'sans:Bold', ka, 1, 'l')
            for j, ln in enumerate(spec['takeaway']):
                text(im, ln, 100, 295 + j * 110, 96, INK, 'bod:700-normal', P(t, a + 0.15 + 0.12 * j, 0.35), 1, 'l')
            text(im, "$0.23 vs $3.23/ml", 100, 640, 100, AMBER_D, 'bod:700-normal', P(t, a + 1.0, 0.35), 1, 'l')
            text(im, "Save this.", 110, 760, 96, TEAL, 'sans:SemiBold', P(t, t_save - 0.1, 0.35), 1, 'l')
            qa_ = P(t, t_save + 1.0, 0.35)
            text(im, "Which step do", 110, 865, 92, INK, 'sans:SemiBold', qa_, 1, 'l')
            text(im, "you skip?", 110, 950, 92, (110, 100, 90), 'sans:SemiBold', qa_, 1, 'l')
            xs = (190, 540, 890)
            for j, p in enumerate(st):
                K.tile(im, p, xs[j], 1230, 260, t, a + 0.2 + 0.12 * j, pmax=330)
            alt = int((t - a - 1.0) / 0.7) % 3 if t > a + 1.0 else -1
            if alt >= 0:
                K.ring(im, xs[alt], 1230, 160, 180, t, a + 1.0 + 0.7 * int((t - a - 1.0) / 0.7), d=0.3, double=False, pulse=False,
                       col=(AMBER, TEAL_L, (120, 200, 150))[alt])
        K.credit_footer(im, spec['credit'])
        return K.grain(im, t)
    return f
