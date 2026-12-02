"""The Formula Folio vertical Short renderer (house style).

Full-bleed real photography on top (slow Ken Burns, cross-fades per beat), the product/brand name large in the
header, one big serif statement per beat in the paper panel below, optional data visual, burned captions, and a
branded end card. Photos whose key starts with ai_ or spec_ are credited as AI/illustration.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import ph

W, H, FPS = 1080, 1920, 30
PH = 1160

def credit_for(key):
    if key.startswith('v_'): return "AI-generated video"
    if key.startswith('ai_'): return "AI-generated photo · labels by The Formula Folio"
    if key.startswith('spec_') or key == 'patentart': return "Photo: Unsplash · card by The Formula Folio"
    return "Photo: Unsplash"

def wrapc(c, cx, y, txt, f, col, a, maxw=940):
    lh = int(f.size * 1.18)
    for ln in wrap(txt, f, maxw): c.text((cx, y), ln, f, col, a, "ma"); y += lh
    return y

# ---------- data visuals ----------
def vis_bars(c, t, t0, y, a, v):
    rows = v['rows']; mx = max(r['value'] for r in rows); unit = v.get('unit', '')
    for k, r in enumerate(rows):
        aa = prog(t, t0 + r.get('at', 0.3 + k * 0.7)); yy = y + 10 + k * 170; col = COLORS[r.get('color', 'teal')]
        c.text((100, yy), r['label'], sans(34, "Medium"), INK, aa)
        c.rect((100, yy + 56, 700, yy + 114), fill=RULE, r=29, a=aa)
        ww = 600 * r['value'] / mx * ease(clamp((t - t0 - r.get('at', 0.3 + k * 0.7)) / 1.0))
        if ww > 6: c.rect((100, yy + 56, 100 + ww, yy + 114), fill=col, r=29, a=aa)
        c.text((990, yy + 34), r.get('text', f"{r['value']}{unit}"), bod(78, "700-normal"), col, aa, "ra")

def vis_chips(c, t, t0, y, a, v):
    x = 80; yy = y
    for k, w_ in enumerate(v['items']):
        fnt = sans(34, "SemiBold"); ww = fnt.getlength(w_) + 56
        if x + ww > W - 80: x = 80; yy += 92
        aa = prog(t, t0 + 0.4 + k * 0.5)
        c.rect((x, yy, x + ww, yy + 72), fill=CARD, outline=RULE, width=2, r=36, a=aa)
        c.text((x + 28, yy + 16), w_, fnt, INK, aa); x += ww + 18

def vis_stamp(c, t, t0, y, a, v):
    stamp(c, W / 2, y + 110, v['text'], t, t0 + v.get('at', 0.6), COLORS[v.get('color', 'ox')], v.get('size', 64), -4)

def vis_rank(c, t, t0, y, a, v):
    """Ingredient-position tracks: rows of {label, total, hi:[from,to], color}."""
    for k, r in enumerate(v['rows']):
        aa = prog(t, t0 + r.get('at', 0.3 + k * 0.8)); yy = y + 10 + k * 175; col = COLORS[r.get('color', 'teal')]
        c.text((100, yy), r['label'], sans(32, "Medium"), INK, aa)
        n = r['total']; x0, x1 = 100, 980; cw = (x1 - x0) / n
        for i in range(n):
            on = r['hi'][0] <= i + 1 <= r['hi'][1]
            c.rect((x0 + i * cw + 1, yy + 58, x0 + (i + 1) * cw - 1, yy + 108), fill=col if on else RULE, r=3, a=aa)
        c.text((x1, yy + 118), r.get('note', ''), sans(28, "SemiBold"), col, aa, "ra")

def vis_stat(c, t, t0, y, a, v):
    c.text((W / 2, y), v['big'], bod(150, "700-normal"), COLORS[v.get('color', 'teal')], prog(t, t0 + 0.3), "ma")
    if v.get('small'): wrapc(c, W / 2, y + 185, v['small'], sans(34, "Medium"), MUTED, prog(t, t0 + 0.6))

VIS = {'bars': vis_bars, 'chips': vis_chips, 'stamp': vis_stamp, 'rank': vis_rank, 'stat': vis_stat}

HOOK_T = 2.0

def cold_open(t, beats, hook):
    """First HOOK_T seconds: full-bleed motion + giant hook. No logo, no header, no panel (reads as content, not an ad)."""
    b0 = beats[0]; c = Canvas(W, H, (16, 19, 21))
    fr = ph.cover(b0['photo'], W, H, clamp(t / 6), tuple(b0.get('focus', (0.5, 0.5))), z0=1.08, z1=1.16, tl=t)
    c.im.paste(ImageEnhance.Brightness(fr).enhance(0.62), (0, 0))
    band = Image.new('L', (1, 900), 0); band.putdata([int(150 * (1 - abs(i - 450) / 450) ** 0.6) for i in range(900)])
    c.im.paste(Image.new('RGB', (W, 900), (10, 12, 14)), (0, 450), band.resize((W, 900)))
    ph.vignette_bottom(c.im, (0, 1300, W, H), 0.6); c.redraw()
    hf = bod(150 if len(hook) < 16 else (128 if len(hook) < 24 else 108), "700-normal"); lines = wrap(hook, hf, 980)
    lh = int(hf.size * 1.12); y = 900 - len(lines) * lh // 2
    sc = prog(t, 0, 0.18)
    for ln in lines:
        c.text((W / 2 + 4, y + 5), ln, hf, (0, 0, 0), 0.55 * sc, "ma")
        c.text((W / 2, y), ln, hf, (255, 255, 252), sc, "ma"); y += lh
    c.rect((W / 2 - 90, y + 40, W / 2 + 90, y + 48), fill=(230, 170, 98), a=sc)
    return c.im

def frame(t, header, beats, total, hook=None):
    if hook and t < HOOK_T: return cold_open(t, beats, hook)
    c = Canvas(W, H)
    ph.panel(c.im, (0, 0, W, PH), t, [(b['t'], b['photo'], tuple(b.get('focus', (0.5, 0.5)))) for b in beats], total)
    ph.vignette_top(c.im, (0, 0, W, 560), 0.92); ph.vignette_bottom(c.im, (0, PH - 380, W, PH), 0.35); c.redraw()
    c.text((W / 2, 64), "THE FORMULA FOLIO", sans(36, "SemiBold"), (236, 238, 234), 0.95, "ma")
    hs = 104
    while bod(hs, "700-normal").getlength(header) > 1000 and hs > 64: hs -= 2
    c.text((W / 2, 118), header, bod(hs, "700-normal"), (252, 252, 248), 1.0, "ma")
    cur = [b for b in beats if b['t'] <= t + 0.01]; cur = cur[-1] if cur else beats[0]
    c.text((W - 24, PH - 36), credit_for(cur['photo']), sans(20), (240, 240, 236), 0.85, "ra")
    c.rect((0, PH, W, H), fill=PAPER); c.line([(80, PH + 2), (W - 80, PH + 2)], RULE, 3)
    t0 = cur['t']; a = prog(t, t0, 0.45) if beats.index(cur) > 0 else prog(t, 0, 0.3)
    y = PH + 90; col = COLORS[cur.get('color', 'ink')]
    if cur.get('kicker'): c.text((W / 2, y), cur['kicker'].upper(), sans(30, "SemiBold"), col, a, "ma"); y += 62
    s = cur.get('text', '')
    if s: y = wrapc(c, W / 2, y, s, bod(96 if len(s) < 24 else (80 if len(s) < 44 else 68), "700-normal"), INK, a)
    if cur.get('vis'): VIS[cur['vis']['type']](c, t, t0, y + 24, a, cur['vis'])
    c.text((W / 2, H - 92), "Follow for the next label we decode", sans(30, "Medium"), MUTED, 1, "ma")
    c.text((W / 2, H - 48), "Education, not medical advice · AI narration", sans(24), MUTED, 1, "ma")
    return c.im

def end_frame(t, dur, key='v_drop'):
    c = Canvas(W, H, (21, 25, 27))
    c.im.paste(ImageEnhance.Brightness(ph.cover(key, W, H, clamp(t / dur), (0.5, 0.5), tl=t)).enhance(0.4), (0, 0)); c.redraw()
    a = prog(t, 0.1, 0.5)
    c.text((W / 2, 760), "The Formula Folio", bod(104), (242, 242, 238), a, "ma")
    wrapc(c, W / 2, 920, "We read the formula so you don’t overpay.", bod(56, "400-italic"), (230, 170, 98), a, 900)
    c.text((W / 2, 1120), "Follow for the next label", sans(38, "SemiBold"), (126, 200, 190), prog(t, 0.6), "ma")
    return c.im

def cover_image(spec, out):
    """Reel/Short cover: full-bleed photo, brand + product big, the hook in the middle. All text sits inside the
    centre 1080x1350 so Instagram's 4:5/3:4 grid crop never cuts it; no paper panel."""
    key = spec.get('cover_photo') or spec['beats'][0]['photo']; foc = tuple(spec.get('cover_focus', spec['beats'][0].get('focus', (0.5, 0.5))))
    c = Canvas(W, H, (21, 25, 27)); c.im.paste(ImageEnhance.Brightness(ph.cover(key, W, H, 0.0, foc, tl=2.0)).enhance(0.62), (0, 0))
    ph.vignette_top(c.im, (0, 0, W, 900), 0.75); ph.vignette_bottom(c.im, (0, 1000, W, H), 0.85); c.redraw()
    c.text((W / 2, 330), "THE FORMULA FOLIO", sans(40, "SemiBold"), (236, 238, 234), 1, "ma")
    hdr = spec['header']; hs = 112
    while bod(hs, "700-normal").getlength(hdr) > 980 and hs > 64: hs -= 2
    c.text((W / 2, 390), hdr, bod(hs, "700-normal"), (252, 252, 248), 1, "ma")
    hook = spec.get('cover_text') or spec.get('hook') or spec['beats'][0].get('text', '')
    hf = bod(132 if len(hook) < 18 else (112 if len(hook) < 30 else 94), "700-normal"); lines = wrap(hook, hf, 960)
    y = 1000 - len(lines) * int(hf.size * 1.15) // 2
    for ln in lines: c.text((W / 2, y), ln, hf, (252, 252, 248), 1, "ma"); y += int(hf.size * 1.15)
    c.rect((W / 2 - 70, y + 30, W / 2 + 70, y + 36), fill=(230, 170, 98))
    sub = spec.get('cover_sub', '')
    if sub: c.text((W / 2, y + 70), sub.upper(), sans(38, "SemiBold"), (244, 214, 170), 1, "ma")
    c.im.save(out, quality=92)
    return out

# ---------- captions ----------
CAP_HDR = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,70,&H00ECF0EE,&H00ECF0EE,&H001B1915,&H001B1915,-1,0,0,0,100,100,0,0,3,18,0,2,60,60,790,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

class _W:
    def __init__(self, start, end, word): self.start, self.end, self.word = start, end, word

def _n(tok): return re.sub(r"[^\w$%']", "", tok.lower())

def snap_words(words, script):
    """Speech-to-text mishears brand names ("skin pseudocals" for SkinCeuticals, "it" for "at"). Where the heard words
    differ from the script and neither side has a digit, show the script's words over the same time span. Numbers keep
    the heard form ($315, 15%), which reads better on screen than the spelled-out script."""
    import difflib
    toks = [t for t in re.findall(r"\S+", " ".join(script)) if _n(t)]
    a, b = [_n(t) for t in toks], [_n(w.word) for w in words]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'replace' and not re.search(r"\d", " ".join(a[i1:i2] + b[j1:j2])) and i2 - i1 <= 4 and j2 - j1 <= 6 and abs((i2 - i1) - (j2 - j1)) <= 2:
            t0, t1 = words[j1].start, words[j2 - 1].end
            k = i2 - i1
            for n, tok in enumerate(toks[i1:i2]):
                tail = words[j2 - 1].word.strip()[-1:] if n == k - 1 and words[j2 - 1].word.strip()[-1:] in ',.?!:' else ''
                tok = tok.rstrip(',.?!:;') + tail if n == k - 1 else tok.rstrip(',.?!:;')
                out.append(_W(t0 + (t1 - t0) * n / k, t0 + (t1 - t0) * (n + 1) / k, ' ' + tok.strip('"')))
        elif op == 'replace' and i2 - i1 != j2 - j1:      # number + misheard name ("ten SkinCeuticals" / "10 skin pseudocals")
            NUM = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                      "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand "
                      "and a point percent dollars dollar".split())
            isn = lambda t: bool(re.search(r"\d", t)) or t in NUM
            ia, ib, ja, jb = i1, i2, j1, j2
            while ia < ib and isn(a[ia]): ia += 1
            while ib > ia and isn(a[ib - 1]): ib -= 1
            while ja < jb and (re.search(r"\d", b[ja]) or not re.search(r"[a-z]", b[ja])): ja += 1
            while jb > ja and (re.search(r"\d", b[jb - 1]) or not re.search(r"[a-z]", b[jb - 1])): jb -= 1
            mid_ok = ia < ib and ja < jb and (ia > i1 or ib < i2) and (ja > j1 or jb < j2) \
                and not re.search(r"\d", " ".join(a[ia:ib] + b[ja:jb])) and abs((ib - ia) - (jb - ja)) <= 2 and ib - ia <= 4
            if not mid_ok:
                out.extend(words[j1:j2]); continue
            out.extend(words[j1:ja])
            t0, t1, k = words[ja].start, words[jb - 1].end, ib - ia
            for n, tok in enumerate(toks[ia:ib]):
                out.append(_W(t0 + (t1 - t0) * n / k, t0 + (t1 - t0) * (n + 1) / k, ' ' + tok.rstrip(',.?!:;').strip('"')
                              + (words[jb - 1].word.strip()[-1:] if n == k - 1 and words[jb - 1].word.strip()[-1:] in ',.?!:' else '')))
            out.extend(words[jb:j2])
        elif op == 'replace' and i2 - i1 == j2 - j1:      # same length with a number inside: word by word, digits kept
            for tok, an, w in zip(toks[i1:i2], a[i1:i2], words[j1:j2]):
                if re.search(r"\d", an + _n(w.word)) or not re.search(r"[a-z]", an):
                    out.append(w); continue
                p = w.word.strip()[-1:] if w.word.strip()[-1:] in ',.?!:' else ''
                out.append(_W(w.start, w.end, ' ' + tok.rstrip(',.?!:;').strip('"') + p))
        elif op == 'equal':                               # same word: take the script's capitalisation (Drunk Elephant)
            for tok, w in zip(toks[i1:i2], words[j1:j2]):
                core = tok.strip('".,?!:;')
                hw = w.word.strip()
                if core and core.lower() != core and core.lower() == hw.strip('".,?!:;').lower() and core != hw.strip('".,?!:;'):
                    w = _W(w.start, w.end, w.word.replace(hw.strip('".,?!:;'), core, 1))
                out.append(w)
        else:
            out.extend(words[j1:j2])
    return out

def word_cues(voice, script=None):
    """Caption chunks (<=~16 chars) from faster-whisper word timestamps (snapped to the script when given)."""
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    import numpy as np
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', voice, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'])
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    segs, _ = m.transcribe(audio, word_timestamps=True, language="en")
    words = [w for s in segs for w in s.words]
    if script: words = snap_words(words, script)
    cues = []; cur = [];
    for w in words:
        cur.append(w)
        txt = ''.join(x.word for x in cur).strip()
        if len(txt) >= 14 or txt[-1:] in ',.?!:':
            cues.append([cur[0].start, cur[-1].end, txt]); cur = []
    if cur: cues.append([cur[0].start, cur[-1].end, ''.join(x.word for x in cur).strip()])
    fixes = {'Folioverdict': 'Folio verdict', 'Folio verdict?': 'Folio verdict:', 'Folio Verdict': 'Folio verdict',
             'Formula Folio?': 'Formula Folio.', 'Sarah V': 'CeraVe', 'Sarah Vee': 'CeraVe', 'Cera V': 'CeraVe', 'Sera V': 'CeraVe'}
    for c in cues:
        for k, v in fixes.items(): c[2] = c[2].replace(k, v)
    for i in range(len(cues) - 1):  # close small gaps
        if cues[i + 1][0] - cues[i][1] < 0.35: cues[i][1] = cues[i + 1][0]
    return cues

def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

def render(spec, voice, starts, out, end_dur=2.6, cues=None, script=None):
    """spec: {header, beats:[{s: sentence_index | t: seconds, photo, focus, kicker, text, color, vis}]}"""
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice]).decode())
    beats = []
    for b in spec['beats']:
        b = dict(b); b['t'] = b['t'] if 't' in b else starts[b['s']]; beats.append(b)
    beats.sort(key=lambda b: b['t']); beats[0]['t'] = 0.0
    if cues is None: cues = word_cues(voice, script)
    work = out + '.work'; os.makedirs(work, exist_ok=True)
    with open(f'{work}/cap.ass', 'w') as f:
        f.write(CAP_HDR + ''.join(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{x}\n" for a, b, x in cues))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", f"{work}/v.mp4"], stdin=subprocess.PIPE)
    for i in range(round(dur * FPS)): p.stdin.write(frame(i / FPS, spec['header'], beats, dur, spec.get('hook')).tobytes())
    for i in range(round(end_dur * FPS)): p.stdin.write(end_frame(i / FPS, end_dur, spec.get('end_photo', 'v_drop')).tobytes())
    p.stdin.close(); assert p.wait() == 0
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{work}/v.mp4', '-i', voice, '-filter_complex',
                    f"[1:a]apad=pad_dur={end_dur},loudnorm=I=-14:TP=-1.5:LRA=11[a];[0:v]ass={work}/cap.ass:fontsdir={FONTS}[v]",
                    '-map', '[v]', '-map', '[a]', '-t', str(dur + end_dur), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', out + '.tmp.mp4'], check=True)
    os.replace(out + '.tmp.mp4', out)
    return out

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--spec', required=True); ap.add_argument('--voice', required=True)
    ap.add_argument('--starts', required=True, help='JSON list of sentence start times'); ap.add_argument('--out', required=True)
    ap.add_argument('--cover', help='also write the cover JPG here')
    ap.add_argument('--script', help='JSON list of the narration sentences: captions snap to its spelling')
    a = ap.parse_args(); spec = json.load(open(a.spec))
    if a.cover: print(cover_image(spec, a.cover))
    print(render(spec, a.voice, json.load(open(a.starts)), a.out, script=json.load(open(a.script)) if a.script else None))
