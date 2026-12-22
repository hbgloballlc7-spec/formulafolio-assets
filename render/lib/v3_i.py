"""Layout I 'Hype Check' (format experiment, strategist review 2026-12-21 §5), Dec 22 2026. 60-65 s, dark.

Five viral products, ~8-10 s each: the real studio photo, the brand's own front words quoted verbatim, the fact from
its own ingredient list (one barcode column per line, the named line lit), then a stamp (LABEL BACKS IT / the front
word isn't on the list). Never an efficacy verdict. Bold-claim cold open (the count of fronts whose word their own
list never names) over all five products; mid-video turn (#12) on the first product's crossed-out front word;
a twist (another product's list names what the 'X cream' doesn't); per-ml bars (same unit only; per-pad apart);
question card; save card (front word -> line on its list, question, CTA); last 0.5 s = frame 0 (loop).

spec: prods [{slug, brand, name, price, size, per_txt, total, front_head, front [lines], front_word, front2_word?,
  name_word, price_word, list_word, msgs [[regex, big, sub, 'cross'?]], lit [[regex, [lines]]], stamp [regex, [l1, l2],
  'teal'|'ox'], per_word?, save_word, save_line, ok}] (sentence index s0 each), stake [4 lines], dim (indexes of the
  products whose front word is missing), twist {s, slug, head, sub, lines, msg [big, sub], zero_slug}, per {s, title, sub,
  rows [[idx, value(float), txt]], pad [idx, txt], cheap_word, cheap_idx, dear_word, dear_idx}, q_s, question,
  save_title [2], save_head, cta_lines, credit."""
import math
from PIL import Image, ImageDraw

SAFE_MIN = 92


def layout_I(spec, tl, G):
    g = globals()
    for k, v in G.items():                 # the renderer's helpers at call time (size audits patch them)
        if not k.startswith('__'): g[k] = v
    S = tl.s; end = tl.end; PR = spec['prods']; N = len(PR)
    COL = {'teal': TEAL, 'ox': OX, 'amber': AMBER}
    LIT = (236, 186, 104); BAR = (70, 72, 74); DIM = (150, 150, 144)

    def wd(pat, after, before, dflt=None):
        return tl.word(pat, after, dflt if dflt is not None else after, before=before)

    # ------------------------------------------------------------ per-product timeline
    seg = []
    for i, p in enumerate(PR):
        t0 = S(p['s0']); t1 = S(PR[i + 1]['s0']) if i + 1 < N else S(spec['twist']['s'])
        x = dict(t0=t0, t1=t1)
        x['name'] = max(t0 + 0.35, wd(p['name_word'], t0, t1, t0 + 0.5))
        x['price'] = wd(p['price_word'], x['name'], t1, t0 + 1.8)
        x['front'] = wd(p['front_word'], t0 + 0.2, t1, x['price'] + 0.6)
        x['front2'] = wd(p['front2_word'], x['front'] + 0.1, t1, x['front'] + 0.6) if p.get('front2_word') else None
        x['list'] = wd(p['list_word'], max(x['front'], x['price']) + 0.5, t1, x['price'] + 1.2)
        x['punch'] = t0 + 1.2
        prev = x['list'] - 0.05; ms = []
        for m in p.get('msgs', []):
            tt = wd(m[0], prev + 0.05, t1, prev + 0.6); ms.append((tt, m)); prev = tt
        x['msgs'] = ms
        x['lit'] = [(wd(r[0], x['list'], t1, x['list'] + 0.6), r[1]) for r in p.get('lit', [])]
        st = p['stamp']; x['stamp'] = wd(st[0], x['list'] + 0.3, t1, t1 - 0.9)
        x['per'] = wd(p['per_word'], x['stamp'], t1, x['stamp'] + 0.5) if p.get('per_word') else x['stamp'] + 0.45
        seg.append(x)
    TW = spec['twist']; t_tw = S(TW['s']); PE = spec['per']; t_pe = S(PE['s']); t_q = S(spec['q_s'])
    t_tw_p = wd(TW.get('price_word', r'17|seventeen'), t_tw, t_pe, t_tw + 0.3)
    t_tw_n = wd(TW.get('names_word', r'^names'), t_tw_p, t_pe, t_tw + 1.3)
    t_tw_3 = wd(TW.get('count_word', r'^three|^3'), t_tw_n, t_pe, t_tw_n + 0.5)
    t_tw_z = wd(TW.get('zero_word', r'^ceramides'), t_tw_3 + 0.1, t_pe, t_tw_3 + 0.45)
    t_pe_s = wd(PE.get('sub_word', r'^milli|^ml'), t_pe, t_q, t_pe + 0.35)
    t_bars = [t_pe_s + 0.1 + 0.32 * k for k in range(len(PE['rows']))]
    t_cheap = wd(PE['cheap_word'], t_bars[-1], t_q, t_bars[-1] + 0.6)
    t_cheap2 = wd(PE.get('cheap2_word', r'^cheapest'), t_cheap + 0.1, t_q, t_cheap + 0.8)
    t_dear = wd(PE['dear_word'], t_cheap2 + 0.3, t_q, t_cheap2 + 1.2)
    t_dear2 = wd(PE.get('dear2_word', r'^priciest'), t_dear + 0.1, t_q, t_dear + 0.9)
    t_save = t_q + spec.get('q_card', 1.5)
    loop_t = end - 0.5
    t_br = []                                           # cold open: each card pops on its spoken brand (sentence 0)
    for k, p in enumerate(PR):
        t_br.append(max(0.55, wd(p.get('cold_word', '^' + p['brand'].replace('THE ', '').split()[0].lower()[:5]), (t_br[-1] + 0.1) if t_br else 0.0, S(1), 0.5 + 0.45 * k)))
    t_c2 = wd(r'^one|^1', S(1) - 0.1, S(2), S(1)); t_c3 = wd(r'^never', t_c2, S(2), t_c2 + 2.0)
    t_c1 = t_br[0]; t_q5 = []
    for k, pat in enumerate(spec.get('q_words', [r'^fronts', r'^names', r'^ingredient', r'^own', r'^list'])):
        t_q5.append(wd(pat, (t_q5[-1] + 0.1) if t_q5 else t_c2, t_c3 + 0.01, t_c2 + 0.4 * (k + 1)))

    fx = [(0.0, 'slam', 0.9), (t_c2, 'slam', 0.8), (t_c3, 'pop', 0.8)] + [(b, 'pop', 0.6) for b in t_br]
    for x in seg:
        fx += [(x['t0'] - 0.04, 'whoosh', 1.0), (x['price'], 'slam', 0.8), (x['front'], 'pop', 0.7), (x['list'], 'whoosh', 0.7),
               (x['stamp'], 'slam', 1.0), (x['per'], 'pop', 0.6)] + [(tt, 'tick', 0.8) for tt, _ in x['msgs']]
    fx += [(t_tw - 0.04, 'whoosh', 1.0), (t_tw_n, 'pop', 0.8), (t_tw_3, 'slam', 1.0), (t_tw_z, 'slam', 0.8),
           (t_pe - 0.04, 'whoosh', 1.0), (t_cheap2, 'pop', 0.8), (t_dear2, 'pop', 0.8), (t_q - 0.04, 'whoosh', 1.0),
           (t_save, 'whoosh', 0.8), (loop_t, 'whoosh', 0.6)] + [(b, 'tick', 0.5) for b in t_bars]
    for a, k, gn in fx: tl.fx(a, k, gn)

    # ------------------------------------------------------------ helpers
    def T(s, cx, cy, size, col, font='bod:700-normal', maxw=1000, **kw):
        z = fit(s, size, maxw, font); text(im_[0], s, cx, cy, max(z, SAFE_MIN) if z < SAFE_MIN else z, col, font, **kw)

    im_ = [None]

    def lines_w(s, size, font):
        f = bod(size, font[4:]) if font.startswith('bod:') else sans(size, font[5:]); return f.getlength(s)

    def xmark(im, cx, cy, r, col=OX, w=16):
        d = ImageDraw.Draw(im); d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=col + (255,), width=w); d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=col + (255,), width=w)

    def check(im, cx, cy, r, col=TEAL, w=16):
        ImageDraw.Draw(im).line([(cx - r, cy), (cx - r * 0.3, cy + r * 0.7), (cx + r, cy - r * 0.8)], fill=col + (255,), width=w, joint='curve')

    def stamp2(im, lines, cx, cy, t, t0, col, rot=-4, size=118):
        if t < t0: return
        p = clamp((t - t0) / 0.28); sc = 1.7 - 0.7 * ease(p)
        sz = size
        while sz > SAFE_MIN and max(lines_w(l, sz, 'bod:700-normal') for l in lines) > 860: sz -= 2
        f = bod(sz, '700-normal'); lh = int(sz * 1.12)
        w = int(max(f.getlength(l) for l in lines)) + 90; h = lh * len(lines) + 60
        st = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
        d.rounded_rectangle((10, 10, w + 10, h + 10), radius=22, outline=col + (255,), width=10, fill=(24, 26, 28, 240))
        for k, l in enumerate(lines):
            d.text((w / 2 + 10, 40 + lh * k + lh / 2), l, font=f, fill=col + (255,) if col != OX else (236, 92, 80, 255), anchor='mm')
        st = st.resize((max(1, int(st.width * sc)), max(1, int(st.height * sc))), Image.BILINEAR).rotate(rot, expand=True, resample=Image.BICUBIC)
        st.putalpha(st.split()[3].point(lambda v: int(v * min(1, p * 2))))
        _paste(im, st, int(cx - st.width / 2), int(cy - st.height / 2))

    def barcode(im, total, y0, y1, lit, t, t0, scan=False, x0=40, x1=W - 40):
        """one column per ingredient-list line, drawn left to right from t0; lit {line: color}"""
        d = ImageDraw.Draw(im); cw = (x1 - x0) / total; k = int(total * ease(clamp((t - t0) / 0.45)))
        for i in range(k):
            ln = i + 1; c = lit.get(ln); xa = x0 + i * cw
            if c: d.rectangle((xa + 1, y0 - 18, xa + cw - 1, y1 + 18), fill=c + (255,))
            else: d.rectangle((xa + 2, y0, xa + cw - 2, y1), fill=BAR + (255,))
        if scan and k == total:
            xs = x0 + (x1 - x0) * (((t - t0) / 1.4) % 1.0)
            d.rectangle((xs - 5, y0 - 34, xs + 5, y1 + 34), fill=(236, 92, 80, 235))
        return cw

    def col_x(total, ln, x0=40, x1=W - 40): return x0 + (ln - 0.5) * (x1 - x0) / total

    # ------------------------------------------------------------ cold open (dark): stake + all five
    CO = spec.get('cold_pos', [[0, 200, 830, 360, 520], [1, 540, 815, 340, 520], [2, 885, 830, 300, 520],
                               [3, 300, 1215, 460, 500], [4, 790, 1215, 460, 500]])

    def cold(im, t):
        for j, l in enumerate(spec['stake']):
            if j == 0:
                text(im, l, W / 2, 120, fit(l, 150, 1000), AMBER)
                if t >= t_c3:                               # beat on 'never': an underline sweeps under the count
                    q = P(t, t_c3, 0.3); ImageDraw.Draw(im).rectangle((60, 196, 60 + 960 * q, 210), fill=OX + (255,))
            else: text(im, l, W / 2, 250 + 108 * (j - 1), fit(l, 104, 1000, 'sans:Bold'), WHITE, 'sans:Bold')
        hot = spec['dim']
        nxt = lambda i: t_br[i + 1] if i + 1 < N else S(1)
        order = sorted(CO, key=lambda c: 0 if t < t_br[c[0]] or t >= nxt(c[0]) else 1)   # the spoken one on top
        rq = P(t, t_c3, 0.3) if t >= t_c3 else 0.0          # on 'never': the collage snaps into one line-up row
        for k, (i, cx, cy, mw, mh) in enumerate(order):
            if rq > 0:
                cx, cy = cx + (108 + 216 * i - cx) * rq, cy + (900 - cy) * rq
                mw, mh = mw + (205 - mw) * rq, mh + (470 - mh) * rq
            p = PR[i]; e = 1 + 0.12 * (1 - P(t, 0.06 * i, 0.4)); z = 1 + 0.015 * t
            pop = (0.04 + 0.08 * (1 - P(t, t_br[i] + 0.1, 0.25))) if t_br[i] <= t < nxt(i) else 0.0
            a = 1.0
            hh = fh(p['slug'], mw, mh) * e * z * (1 + pop)
            place(im, p['slug'], cx, cy, hh, a=a, rot=(-3, 2, 3, -2, 2)[i])
            if t_br[i] <= t < nxt(i) and rq == 0:
                ww = hh * pack(p['slug']).width / pack(p['slug']).height
                ImageDraw.Draw(im).rounded_rectangle((cx - ww / 2 - 12, cy - hh / 2 - 12, cx + ww / 2 + 12, cy + hh / 2 + 12), radius=28, outline=AMBER + (255,), width=9)
        if t >= t_c3:
            for k in range(N): sticker(im, '?', 108 + 216 * k, 1210, 110, t, t_c3 + 0.25 + 0.08 * k, OX, rot=(-6, 5, -4, 6, -5)[k])
        if t >= t_c2 and t < t_c3:                          # 'one of these five ...': a '?' on one card per spoken word
            for k, (i, cx, cy, mw, mh) in enumerate(CO):
                if t >= t_q5[k]: sticker(im, '?', cx + 110, cy - 160, 120, t, t_q5[k], OX, rot=8)

    # ------------------------------------------------------------ one product
    def header(im, t, p, x):
        text(im, p['brand'], W / 2, 112, fit(p['brand'], 124, 1000), WHITE)
        if t >= x['per']: s, c, t0 = p['per_txt'], AMBER, x['per']
        elif t >= x['price']: s, c, t0 = f"{p['price']} · {p['size']}", AMBER, x['price']
        else: s, c, t0 = p['name'], DIM, x['name']
        if t >= x['name']: slam(im, s, W / 2, 238, fit(s, 100, 1000, 'sans:Bold'), c, t, t0, 'sans:Bold')

    def card_pos(t, x, p):
        A = (540, 840, 800, 840); B = (540, 615, 700, 560); C = (540, 535, 700, 490)
        if t < x['front']: a, b, tt = A, A, x['t0']
        elif t < x['list']: a, b, tt = A, B, x['front']
        else: a, b, tt = B, C, x['list']
        q = P(t, tt, 0.3)
        cx, cy, mw, mh = (a[k] + (b[k] - a[k]) * q for k in range(4))
        z = 1.0 + 0.02 * (min(t, x['list']) - x['t0'])
        if x['punch'] <= t < x['front']: z *= 1.09
        return cx, cy, fh(p['slug'], mw, mh) * z

    def product(im, t, i):
        p, x = PR[i], seg[i]
        lt_ = t - x['t0']
        cx, cy, hh = card_pos(t, x, p)
        sl = 1 - ease(clamp(lt_ / 0.22))
        place(im, p['slug'], cx + (1 if i % 2 else -1) * 700 * sl, cy, hh, rot=(-2 if i % 2 else 2))
        header(im, t, p, x)
        if t < x['front']:
            if t >= x['price']: sticker(im, f"{p['price']}", 860, 1260, 130, t, x['price'], AMBER, INK, rot=-6)
            return
        if t < x['list']:                                   # the front words, verbatim
            rise(im, p['front_head'], W / 2, 1010, fit(p['front_head'], 100, 1000, 'sans:Bold'), AMBER, t, x['front'] + 0.3, 'sans:Bold')
            for j, l in enumerate(p['front']):
                t0 = x['front'] + 0.4 if (j == 0 or not x['front2']) else max(x['front2'], x['front'] + 0.5)
                if t >= t0: slam(im, l, W / 2, 1150 + 125 * j, fit(l, 120, 1000, 'bod:600-italic'), WHITE, t, t0, 'bod:600-italic')
            return
        lit = {}
        for tt, lines in x['lit']:
            if t >= tt:
                for ln in lines: lit[ln] = LIT
        k_ = f"ITS {p['total']}-LINE LIST"
        text(im, k_, W / 2, 830, fit(k_, 100, 1000, 'sans:Bold'), DIM, 'sans:Bold')
        barcode(im, p['total'], 890, 1005, lit, t, x['list'], scan=not lit and t < x['stamp'])
        if lit:                                             # pointers from the lit columns to the message zone
            d = ImageDraw.Draw(im)
            for ln in lit: d.line([(col_x(p['total'], ln), 1025), (col_x(p['total'], ln), 1065)], fill=LIT + (255,), width=6)
        cur = None
        for tt, m in x['msgs']:
            if t >= tt: cur = (tt, m)
        st_on = t >= x['stamp'] and (cur is None or x['stamp'] >= cur[0])
        if st_on:
            sc = {'teal': (90, 200, 186), 'ox': OX}.get(p['stamp'][2], AMBER)
            stamp2(im, p['stamp'][1], W / 2, 1235, t, x['stamp'], sc)
        elif cur:
            tt, m = cur
            slam(im, m[1], W / 2, 1150, fit(m[1], 150, 1000), AMBER if 'cross' not in m else WHITE, t, tt)
            if 'cross' in m and t >= tt + 0.05:
                wdt = min(1000, lines_w(m[1], fit(m[1], 150, 1000), 'bod:700-normal')); q = P(t, tt + 0.05, 0.2)
                ImageDraw.Draw(im).line([(W / 2 - wdt / 2 - 20, 1165), (W / 2 - wdt / 2 - 20 + (wdt + 40) * q, 1135)], fill=OX + (255,), width=18)
            if m[2]: rise(im, m[2], W / 2, 1300, fit(m[2], 104, 1000, 'sans:Bold'), WHITE, t, tt + 0.1, 'sans:Bold')

    # ------------------------------------------------------------ twist: the $17 serum names 3, the 'ceramide cream' 0
    def twist(im, t):
        a = next(p for p in PR if p['slug'] == TW['slug']); z = next(p for p in PR if p['slug'] == TW['zero_slug'])
        text(im, TW['head'], W / 2, 112, fit(TW['head'], 124, 1000), WHITE)
        if t >= t_tw_3: slam(im, TW['sub'], W / 2, 238, fit(TW['sub'], 104, 1000, 'sans:Bold'), AMBER, t, t_tw_3, 'sans:Bold')
        lt_ = t - t_tw; e = 1 + 0.1 * (1 - P(t, t_tw, 0.3))
        place(im, a['slug'], 300, 560, fh(a['slug'], 440, 470) * e * (1 + 0.02 * lt_), rot=-2)
        place(im, z['slug'], 790, 580, fh(z['slug'], 400, 420) * (1 + 0.02 * lt_), rot=2, a=1.0 if t < t_tw_z else 0.85)
        if t >= t_tw_p: _pill(im, a['price'], 300, 820, 100, TEAL, a=P(t, t_tw_p, 0.15))
        _pill(im, z['price'], 790, 820, 100, (60, 62, 64))
        lit = {ln: LIT for ln in TW['lines']} if t >= t_tw_n else {}
        barcode(im, a['total'], 900, 1010, lit, t, t_tw + 0.1)
        if t >= t_tw_3:
            slam(im, TW['msg'][0], W / 2, 1150, fit(TW['msg'][0], 140, 1000), AMBER, t, t_tw_3)
            rise(im, TW['msg'][1], W / 2, 1295, fit(TW['msg'][1], 104, 1000, 'sans:Bold'), WHITE, t, t_tw_3 + 0.1, 'sans:Bold')
        if t >= t_tw_z:
            sticker(im, TW.get('zero_tag', '0 NAMED'), 790, 400, 110, t, t_tw_z, OX, WHITE, rot=6)

    # ------------------------------------------------------------ per ml (same unit only), pads apart
    def per(im, t):
        """the cheapest and the dearest per ml as big photo cards; all five as rows (value only once its bar settles)"""
        text(im, PE['title'], W / 2, 112, fit(PE['title'], 140, 1000), WHITE)
        if t >= t_dear2: s2, c2, t2 = PE['dear_sub'], (236, 92, 80), t_dear2
        elif t >= t_cheap2: s2, c2, t2 = PE['cheap_sub'], (90, 200, 186), t_cheap2
        else: s2, c2, t2 = PE['sub'], DIM, t_pe_s
        if t >= t_pe_s: slam(im, s2, W / 2, 238, fit(s2, 100, 1000, 'sans:Bold'), c2, t, t2, 'sans:Bold')
        lt_ = t - t_pe
        for k, (i, cx, ton) in enumerate(((PE['cheap_idx'], 300, t_cheap), (PE['dear_idx'], 790, t_dear))):
            p = PR[i]; on = t >= ton
            e = 1 + 0.1 * (1 - P(t, t_pe + 0.1 * k, 0.3)); pop = 1.08 if on and t < ton + 0.6 else 1.0
            place(im, p['slug'], cx, 535, fh(p['slug'], 420, 400) * e * pop * (1 + 0.01 * lt_), rot=(-3 if k == 0 else 3))
            if on: _pill(im, PE['rows'][[r[0] for r in PE['rows']].index(i)][2], cx, 775, 96, TEAL if k == 0 else OX, a=P(t, ton, 0.15))
        mx = max(r[1] for r in PE['rows']); d = ImageDraw.Draw(im)
        rows = [(i, v, txt) for i, v, txt in PE['rows']]     # per-pad prices stay out of a per-ml table
        for k, (i, v, txt) in enumerate(rows):
            p = PR[i]; y = 960 + 112 * k; tb = t_bars[min(k, len(t_bars) - 1)]
            hot = (i == PE['cheap_idx'] and t >= t_cheap) or (i == PE['dear_idx'] and t >= t_dear)
            if hot: d.rounded_rectangle((30, y - 50, W - 30, y + 50), radius=18, fill=(44, 40, 34, 255), outline=AMBER + (255,), width=4)
            nm = p.get('short', p['brand'])
            text(im, nm, 60, y, fit(nm, 92, 640, 'sans:Bold'), WHITE if v is not None else DIM, 'sans:Bold', anchor='l')
            if v is not None and t >= tb:
                text(im, txt, W - 60, y, 96, AMBER if hot else WHITE, anchor='r', scale=1.0 + 0.25 * (1 - P(t, tb, 0.2)))
            elif v is None and t >= t_bars[-1]: text(im, txt, W - 60, y, 92, DIM, anchor='r')

    # ------------------------------------------------------------ question card, save card
    QPOS = [(0, 210, 760, 330, 420), (1, 540, 740, 300, 420), (2, 870, 760, 300, 420), (3, 320, 1180, 400, 420), (4, 770, 1180, 400, 420)]

    def question(im, t):
        for k, l in enumerate(spec['question'].split('|')):
            slam(im, l, W / 2, 140 + 135 * k, fit(l, 128, 1000), WHITE, t, t_q + 0.06 * k)
        hl = int(max(0, t - t_q - 0.3) / 0.5) % N
        for k, (i, cx, cy, mw, mh) in enumerate(QPOS):
            p = PR[i]; on = hl == i
            place(im, p['slug'], cx, cy, fh(p['slug'], mw, mh) * (1 + 0.1 * (1 - P(t, t_q + 0.05 * k, 0.25))) * (1.07 if on else 1.0), rot=(-3, 2, 3, -2, 2)[k])

    def save(im, t):
        """save card: the count, the four backed fronts small with checks, the one big X, the question, the CTA"""
        t0 = t_save; hl = int(max(0, t - t0 - 0.3) / 0.6) % N
        for j, l in enumerate(spec['save_title']):
            slam(im, l, W / 2, 85 + 112 * j, fit(l, 124 if j == 0 else 104, 1010, 'bod:700-normal' if j == 0 else 'sans:Bold'),
                 AMBER if j == 0 else WHITE, t, t0 + 0.08 * j, 'bod:700-normal' if j == 0 else 'sans:Bold')
        oks = [p for p in PR if p['ok']]; bad = [p for p in PR if not p['ok']][0]
        for k, p in enumerate(oks):
            cx = 135 + 270 * k; on = hl == k
            place(im, p['slug'], cx, 430, fh(p['slug'], 230, 260) * (1.06 if on else 1.0))
            check(im, cx + 80, 560, 34, (90, 200, 186), 16)
        on = hl >= len(oks)
        place(im, bad['slug'], 300, 880, fh(bad['slug'], 420, 440) * (1.05 if on else 1.0), rot=-3)
        xmark(im, 470, 700, 46, (236, 92, 80), 20)
        for j, l in enumerate(spec['save_fact']):
            text(im, l, 770, 820 + 125 * j, fit(l, 124, 520, 'bod:700-normal'), (236, 92, 80) if j == 0 else WHITE, 'bod:700-normal',
                 scale=1.0 + (0.06 if j == 0 and int((t - t0) / 0.7) % 2 else 0))
        for k, l in enumerate(spec['question'].split('|')):
            text(im, l, W / 2, 1210 + 110 * k, fit(l, 112, 1000), WHITE)
        for k, l in enumerate(spec.get('cta_lines', CTA_LINES)):
            text(im, l, W / 2, 1565 + 100 * k, fit(l, 96, 1000, 'sans:Bold'), AMBER, 'sans:Bold')

    starts = [x['t0'] for x in seg]

    def f(t):
        im = bg(t, True); im_[0] = im
        if t >= loop_t or t < starts[0]: cold(im, 0.0 if t >= loop_t else t)
        elif t >= t_save: save(im, t)
        elif t >= t_q: question(im, t)
        elif t >= t_pe: per(im, t)
        elif t >= t_tw: twist(im, t)
        else:
            i = max(k for k in range(N) if starts[k] <= t); product(im, t, i)
        footer(im, spec['credit'], True); return im
    return f
