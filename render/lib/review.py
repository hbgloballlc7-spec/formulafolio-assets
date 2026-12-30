"""V3 creative review gate (directive 2026-12-03 §4): a separate `claude -p` run with no memory of making the
Short scores the contact sheet (0.3 s, 1 s, then every 2 s) + the script against the 14-point checklist.
Pass = 13/14 or better with #6, #7, #10, #11, #12, #13 and #14 all met (strategist review 2026-12-21 §2); anything else is
blocked. #7 is settled by the machine text-size audit (sizeaudit.py, --sizes): no audit, or any row under the glyph
floor, scores #7 = 0 whatever the reviewer says (2026-12-21 §1). Scores are appended to status/reviews.md.

  python review.py --key K --video V --spec S --sheet contact.jpg --prev-layout B [--ledger detail] --sizes audit.txt
V4b (spec v4b, strategist review 2026-12-28 §2): 28 items. Gate fix 2026-12-30: pass = non-negotiables 6/10/13/14/18/21/22/26 + >= 26/28,
--recheck PREV.json re-scores only the previous round's fails + the non-negotiables; #27 is the machine motion audit
(motionaudit.py), #28 the fact read off a 3 s silent mid-loop strip.
exit 0 = pass (>= 13/14 + #6/#7/#10/#11/#12/#13/#14), 1 = blocked, 2 = reviewer error."""
import argparse, datetime, json, os, re, subprocess, sys

KIT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
REPO = os.path.dirname(KIT)
REVIEWS = os.path.join(REPO, 'status', 'reviews.md')
CLAUDE = os.environ.get('CLAUDE_BIN', '/home/hb/.local/bin/claude')

CHECKLIST = """1. A real recognizable product is in the first frame, the products together filling at least 40% of it (raised Dec 27 from 1/3), with its label readable and no text or sticker crossing a product's label; when brands are compared, every compared brand's product or name is legible in that first frame.
2. Brand names appear in the first frame and the first spoken words.
3. No stock-looking imagery.
4. Layout differs from the previous post.
5. No asset reused within 14 days.
6. Something changes every <=1.5 s.
7. Text is legible on a phone: every text element except the small legal footer (credit + disclaimer) has a glyph height (capital H, ink px on the 1080x1920 frame) of at least {min_cap} px. Do NOT eyeball this: use the machine text-size audit below, which measures every string we draw and the burned captions. Score 0 if the audit is missing or lists any row as UNDER. Also score 0 if text inside a photo crop (a label close-up used as a quote) is the only place a key fact is readable and it looks smaller than the audited rows.
8. Captions are spelled correctly.
9. A clear payoff that lands on a concrete number (price per ml, a %, a count) and a question at the end, on a save-worthy end card (the products + the number) held at least 1.5 s.
10. Would a beauty editor share this?
11. The first 0-2 s state a concrete stake (a number + tension, e.g. "$21 pad. $37 liquid. One has 4x the acid.") that the ending resolves, and the 0.3 s frame already shows that stake on screen (both prices or the key number, plus the tension line, in type at least 96 px). A title-only or label-only open ("BRAND vs BRAND"), or a stake that only appears after the first second, fails.
12. Mid-video turn: in a frame between 8 s and 16 s, one beat reverses or sharpens the stake (a shock multiple, a missing ingredient, a crossed-out claim) in type at least 96 px tall, held at least 1 s. Since Dec 27 the turn must add a fact NOT already shown in the 0-2 s hook (a new number, line number or missing ingredient); repeating the hook's number or restating it in other words fails. A list building up row by row does not count.
13. Product stays the star: EVERY sampled frame shows at least one real product packshot (the actual bottle/jar/tube photo, not an icon, box or text card) at least 180 px wide on the 1080x1920 frame (about 1/6 of the frame width; on the contact sheet compare with the frame width), and in the 0.3 s frame the products fill at least 1/3 of the frame. Corner thumbnails under 180 px for several seconds, or a body section of text-only frames, fail.
14. Every frame is true: no sampled frame shows a number, count, label or claim that is false at that instant. A counter mid-count, a running total, a partial list labelled as the whole ("WHOLE LABEL 5 LINES" when the label has 12), "0" before a value lands, or a stamp that contradicts the facts all fail. A screenshot of any frame must be true on its own; check every number on every frame against the script and the facts."""

PROMPT = """You are an independent creative reviewer for The Formula Folio, a luxury-editorial skincare Shorts channel.
You did not make this video. Be strict: the owner rejected earlier Shorts as generic and stock-looking, and he wants
the real product to be the star.

Open the contact sheet image with the Read tool: {sheet}
It shows frames of a 1080x1920 vertical Short at 0.3 s, 1 s, then every 2 s (time labels above each frame); burned
captions are visible in the frames. {extra_frames}

Layout of this Short: {layout} ({layout_name}). Layout of the previous post: {prev}.
Asset ledger check (machine): {ledger}
Facts about the real products you should not mark down: {notes}

{sizes}
Narration script (the first sentence is the first spoken line):
{script}

Score each checklist item 1 (clearly met) or 0 (not met / can't tell). For item 6, judge from the 2 s spacing:
consecutive frames should differ in composition or content, not just a slow zoom; the ledger line settles item 5.
Checklist:
{checklist}

Reply with ONLY one JSON object, no prose before or after:
{{"scores": {{"1": 0|1, ..., "14": 0|1}}, "total": N, "notes": {{"<item>": "<why, for every 0>"}},
 "fixes": ["<concrete change that would raise the score>", ...], "verdict": "pass" if total >= 13 and items 6, 7, 10, 11, 12, 13 and 14 are all 1, else "block"}}"""

V4_EXTRA = """15. The viewer learns one specific, usable fact by 10 s (a dose, what the ingredient does, a label fact they can act on), stated plainly on screen, not just a price.
16. At least one ORIGINAL animated science visual (skin cross-section, molecule, dose gauge, function-icon label map, evidence slider) appears, drawn in the channel's style (not stock, not an AI skin close-up). Required for formats S1-S3; for other formats score 1 if not applicable.
17. Would someone SAVE this as a reference (a dose, a cheapest-that-works pick, a translated label they would come back to)? Required for S1, S2 and S4; for other formats score 1 if it is clearly worth saving or sharing.
18. Claim <-> source: EVERY benefit, mechanism, dose, grade and product fact spoken or shown is supported by the source list below (the finding summaries are the evidence; you may spot-check up to 3 PubMed pages with WebFetch). Weak evidence must be labelled weak on screen; no 'treats/cures/reverses/heals'. Any unsupported or overstated line scores 0 (automatic block); name the line in notes."""

V4_PROMPT_ADD = """This is a V4 "Skin Science" education Short (directive 2026-12-28), format {fmt}: {fmt_name}. Target length {length}.
V4 adjustments to the checklist: for #13, original science scenes (cross-section, molecule, gauge, label map) may show the product
smaller (>= 120 px wide) or not at all, but never for more than 2 consecutive sampled frames, and every other frame needs a >= 180 px
packshot. For #9, the payoff may be a pick ("cheapest one that hits the dose: X, $Y"), a count or a verdict, and the end card's question
may be the decode CTA ("Comment a product, we'll decode it").

Sources (author, year, journal, PMID/URL, what it found, evidence grade):
{sources}

Claim map (each on-screen/spoken claim -> source ids):
{claims}
"""

V4B_EXTRA = """19. Every scene has a REAL photo as its base (licensed stock photo full-bleed behind the cards): no flat colour background, no drawn-only scene.
20. At least one real face or real skin close-up is visible in the first 2 s (the 0.3 s / 1 s frames).
21. Photo licence logged (the review notes list each photo's Pexels id + photographer); no AI-generated faces; no celebrity; nothing implies the person in a photo used the product or got a result (no fake before/after).
22. One definitive takeaway: a final cream 'YOUR TAKEAWAY' card states ONE usable shopping rule in <= 14 words plus a 'Save this' line, and a viewer could repeat it in one sentence after one watch.
23. Every price shown on screen was verified on a second retailer the same day (the review notes list the verification); a price that did not verify is not shown.
24. Brand names are readable on a phone at arm's length in EVERY frame that shows a product: each packshot carries its BRAND in bold caps on a white plate (V4b §10; the size audit's brand-plate section gives the font sizes).
25. The photos match what the product targets (the concern in the review notes), there are at least 3 distinct real photos, and the hero/opening photo is not used in another Short within 30 days (machine ledger line below).
26. No face (real person) appears in another Short within the last 30 days (machine ledger line below); reusing a face within this Short is fine."""

# strategist review 2026-12-28 §1-§2 (bar raised: the 26-item gate was being negotiated, not met)
V4B_28 = """27. Motion, MEASURED (machine-only since the gate fix 2026-12-30 §1): the machine motion audit above settles this item; you may note by-eye holds in "notes_extra" but you may NOT score 27 on them. Write 1.
28. The middle teaches on its own: open the MID-LOOP strip ({mid_strip}): 6 frames, 0.5 s apart, of a 3 s SILENT loop cut from the middle of the video ({mid_from:.1f}-{mid_to:.1f} s). From those frames alone (no sound, no other frames) state in "mid_fact" the one fact a viewer learns. If you can't state a specific, true fact (a dose, a number, a label fact, a verdict) from the strip alone, score 0 and set "mid_fact" to "NONE"."""

V4B_RULES = """Strategist review 2026-12-28 rules for every new V4b build, enforced through the items above: frame 0 opens on a TRUE, CHECKABLE CLAIM in type at least 96 px (a question hook such as "Want these to fade?" fails #11); the real packshot fills at least 1/3 of frame 0 and is at least 180 px wide in EVERY sampled frame, science scenes included (#13); S1/S2/R builds run no longer than 35 s, S6 15-20 s, S3/S7 25-35 s."""

V4B_OVERRIDES = {   # directive 2026-12-28-v4b overrides the V3 product-first look: the photo is the base, packshots sit on tiles
    '1. ': "1. A real recognizable product (real packshot on a white studio tile) is in the first frame next to the real face/skin photo and the hook text; every compared brand's packshot is legible there, the packshots together are at least ~450 px tall, and no text or sticker crosses a product's label.",
    '2. ': "2. Brand names appear in the first frame (on the packshots/labels) and are spoken within the first ~3 s (V4b result-first hooks open on the RESULT in <= 5 words, then name the brands).",
    '3. ': "3. Photography looks editorial (warm, consistent grade, natural real skin, not cheesy posed stock or clip-art); real licensed stock photos are REQUIRED by directive V4b, so their use alone is not a fail.",
}

V4_FORMATS = {'S1': 'What it actually does (ingredient deep-dive)', 'S2': 'Label translator', 'S3': 'Does it actually do that? (claim court)',
              'S4': '$50 routine vs $500 routine', 'S5': 'Comment -> we decode it', 'S6': 'Ingredient myths in 20 seconds',
              'S7': 'Launch Decode, first 72 h (a brand-new launch decoded while search interest peaks)'}
V4_GATE = {'S1': ('15', '16', '17', '18'), 'S2': ('15', '16', '17', '18'), 'S3': ('15', '16', '18'), 'S4': ('15', '17', '18'),
           'S5': ('15', '18'), 'S6': ('15', '18'), 'S7': ('15', '17', '18')}

NAMES = {'A': 'VS Duel', 'B': 'Receipt', 'C': 'Ingredient X-ray', 'D': 'Fine-print zoom', 'E': 'Tier list', 'F': 'Price Guess', 'G': 'Front vs Back', 'H': 'Gift Tag', 'I': 'Hype Check', 'J': 'Family Tree', 'K': 'What $X Buys'}
GATE = ('6', '7', '10', '11', '12', '13', '14')
# gate fix 2026-12-30 §1 (V4b): pass = these non-negotiables all 1 + total >= 26/28; rounds 2+ re-check only the items that failed
# the previous round + these; #27 is the machine motion audit alone
NONNEG = ('6', '10', '13', '14', '18', '21', '22', '26')
V4B_PASS = 26
MIN_CAP = 64


def run(key, video, spec, sheet, prev, ledger, extra=None, timeout=900, sizes=None, recheck=None):
    if spec.get('v4'): return run_v4(key, video, spec, sheet, prev, ledger, extra, max(timeout, 1500), sizes, recheck)
    """sizes = (audit text, number of rows under the glyph floor) from sizeaudit.table, or None (= #7 fails)"""
    sz = (sizes[0] if sizes else "Machine text-size audit: MISSING (no measurement), so item 7 scores 0.")
    script = '\n'.join(f"{i + 1}. {s}" for i, s in enumerate(spec['sents']))
    prompt = PROMPT.format(sheet=sheet, extra_frames=f"Extra frames: {', '.join(extra)}." if extra else '',
                           layout=spec['layout'], layout_name=NAMES.get(spec['layout'], ''), prev=prev, ledger=ledger,
                           script=script, checklist=CHECKLIST.replace('{min_cap}', str(MIN_CAP)), sizes=sz, notes=spec.get('review_notes', 'none'))
    for attempt in (1, 2):                      # one retry when the reply isn't valid JSON (e.g. an unescaped quote in a note)
        r = subprocess.run([CLAUDE, '-p', prompt + ('' if attempt == 1 else '\n\nYour previous reply was not valid JSON. '
                            'Reply with valid JSON only; escape any double quote inside a string as \\" or use single quotes.'),
                            '--allowedTools', 'Read', '--output-format', 'text'], capture_output=True, text=True, timeout=timeout, cwd='/tmp')
        m = re.search(r'\{.*\}', r.stdout, re.S)
        try:
            if not m: raise ValueError(f"reviewer gave no JSON: {r.stdout[-400:]} {r.stderr[-400:]}")
            res = json.loads(m.group(0)); break
        except ValueError as e:
            if attempt == 2: raise RuntimeError(str(e))
    res['scores'] = {k: int(v) for k, v in res['scores'].items() if str(k).isdigit() and 1 <= int(k) <= 14}
    if len(res['scores']) != 14: raise RuntimeError(f"reviewer scored {len(res['scores'])} items, want 14")
    if not sizes or sizes[1]:                   # 2026-12-21 §1: the measurement settles #7, not the reviewer's eye
        res['scores']['7'] = 0
        res.setdefault('notes', {})['7'] = (f"machine audit: {sizes[1]} text row(s) under {MIN_CAP} px glyph" if sizes
                                            else "machine audit missing") + ('; ' + res['notes']['7'] if res.get('notes', {}).get('7') else '')
    res['total'] = sum(res['scores'].values())
    # go directive (2026-12-03-v3-go.md) + strategist review 2026-12-07 §2: 10/11 AND #6 (motion), #10 (editor would
    # share) and #11 (0-2 s stake the ending resolves) must all pass
    # strategist review 2026-12-14 §2: 11/12 AND #6, #7 (72 px since Dec 20), #10, #11, #12 (mid-video turn) must all pass
    # strategist review 2026-12-21 §2: 13/14 AND #6, #7 (machine-measured), #10, #11, #12, #13 (product >= 180 px in every
    # frame), #14 (every frame true) must all pass
    res['max'] = 14
    res['verdict'] = 'pass' if res['total'] >= 13 and all(res['scores'].get(k) == 1 for k in GATE) else 'block'
    return res


def run_v4(key, video, spec, sheet, prev, ledger, extra, timeout, sizes, recheck=None):
    """V4 'Skin Science' review (directive 2026-12-28 §4-§5): checklist 1-14 + #15-#17 + #18 claim <-> source.
    Pass = total >= 17/18 and #6, #7, #10-#14 plus the format's V4 items all met; #18 is an automatic block."""
    fmt = spec['v4']; vb = bool(spec.get('v4b')); n = 28 if vb else 18
    motion = mid = None
    if vb:                                   # 2026-12-28 §2: #27 measured motion + #28 mid-loop fact
        import motionaudit
        try: motion = motionaudit.table(video)
        except Exception as e: print('motion audit failed (#27 will score 0):', e, file=sys.stderr)
        try: mid = mid_loop(key, video)
        except Exception as e: print('mid loop export failed (#28 will score 0):', e, file=sys.stderr)
    sz = (sizes[0] if sizes else "Machine text-size audit: MISSING (no measurement), so item 7 scores 0.")
    script = '\n'.join(f"{i + 1}. {s}" for i, s in enumerate(spec['sents']))
    src = '\n'.join(f"[{s['id']}] {s['cite']} -- {s.get('finding', '')} (grade {s.get('grade', '-')})" for s in spec.get('sources', [])) or 'NONE LISTED'
    clm = '\n'.join(f"- {c['line']} -> {', '.join(c.get('src', [])) or 'NO SOURCE'}" for c in spec.get('claims', [])) or 'NONE LISTED'
    lo, hi = (15, 20) if fmt == 'S6' else (25, 35) if fmt in ('S3', 'S7') else (25, 35) if vb else (30, 45)
    chk = CHECKLIST.replace('{min_cap}', str(MIN_CAP)) + '\n' + V4_EXTRA
    if vb:
        lines = chk.split('\n')
        lines = [next((v for k, v in V4B_OVERRIDES.items() if ln.startswith(k)), ln) for ln in lines]
        chk = '\n'.join(lines).replace("16. At least one ORIGINAL animated science visual (skin cross-section, molecule, dose gauge, function-icon label map, evidence slider) appears, drawn in the channel's style (not stock, not an AI skin close-up).",
                                        "16. At least one animated science visual appears ON the real photos (V4b): callout lines/highlight ring/depth slice annotating real skin, a frosted dose gauge, a molecule accent card, or a function-coloured label map.")
        chk += '\n' + V4B_EXTRA + '\n' + V4B_28.format(mid_strip=mid[0] if mid else 'MISSING (score 28 = 0)',
                                                           mid_from=mid[1] if mid else 0, mid_to=mid[2] if mid else 0) + '\n' + V4B_RULES
        sz = sz + '\n\n' + (motion[0] if motion else 'Machine motion audit (#27): MISSING, so item 27 scores 0.')
    prompt = PROMPT.format(sheet=sheet, extra_frames=f"Extra frames: {', '.join(extra)}." if extra else '',
                           layout=spec['layout'], layout_name=V4_FORMATS.get(fmt, ''), prev=prev, ledger=ledger, script=script,
                           checklist=chk, sizes=sz, notes=spec.get('review_notes', 'none'))
    prompt = prompt.replace('Narration script (the first', V4_PROMPT_ADD.format(fmt=fmt, fmt_name=V4_FORMATS.get(fmt, ''), length=f"{lo}-{hi} s",
                                                                              sources=src, claims=clm) + '\nNarration script (the first')
    gate = GATE + V4_GATE.get(fmt, ('15', '18')) + (('19', '20', '21', '22', '23', '24', '25', '26', '27', '28') if vb else ())
    if vb: prompt = prompt.replace("You did not make this video.", "You did not make this video. This Short uses the V4b real-photo aesthetic (directive 2026-12-28-v4b): every scene is a licensed stock photo with frosted-glass cards and packshots on white tiles; judge it against that look.")
    prompt = prompt.replace('"14": 0|1}', f'"{n}": 0|1}}').replace(
        '"pass" if total >= 13 and items 6, 7, 10, 11, 12, 13 and 14 are all 1, else "block"',
        f'"pass" if total >= {n - 1} and items {", ".join(gate)} are all 1, else "block"')
    if vb:
        prompt = prompt.replace(f'total >= {n - 1} and items {", ".join(gate)} are all 1', f'total >= {V4B_PASS} and items {", ".join(NONNEG)} are all 1 (gate fix 2026-12-30)').replace(
            '"verdict":', '"mid_fact": "<item 28: the fact a viewer learns from the silent mid-loop strip alone, or NONE>", "notes_extra": ["<by-eye or taste notes that are not fails>"], "verdict":')
    todo = None
    if vb and recheck:                       # gate fix 2026-12-30 §1: rounds 2+ re-check only failed items + non-negotiables
        prev_sc = {k: int(v) for k, v in recheck['scores'].items()}
        todo = sorted({k for k, v in prev_sc.items() if not v and k not in ('7', '27')} | set(NONNEG), key=int)
        prompt += (f"\n\nRE-CHECK ROUND (gate fix 2026-12-30 §1). This is round {recheck.get('round', 1) + 1} of this Short. The previous round failed "
                   f"item(s) {', '.join(k for k, v in sorted(prev_sc.items(), key=lambda kv: int(kv[0])) if not v)}, with these notes: "
                   + json.dumps({k: v for k, v in (recheck.get('notes') or {}).items() if not prev_sc.get(k, 1)}, ensure_ascii=False)
                   + f"\nScore ONLY items {', '.join(todo)} (the previously failed items + the non-negotiables {', '.join(NONNEG)}). Every other item "
                   "is carried over from the previous round and is not yours to change: give it 1 in the JSON. A NEW concern about an item outside "
                   "your list is a note: put it in \"notes_extra\", it is not a fail. Items 7 and 27 are machine-measured.")
    for attempt in (1, 2):
        r = subprocess.run([CLAUDE, '-p', prompt + ('' if attempt == 1 else '\n\nYour previous reply was not valid JSON. '
                            'Reply with valid JSON only; escape any double quote inside a string as \\" or use single quotes.'),
                            '--allowedTools', 'Read', 'WebFetch', '--output-format', 'text'], capture_output=True, text=True, timeout=timeout, cwd='/tmp')
        m = re.search(r'\{.*\}', r.stdout, re.S)
        try:
            if not m: raise ValueError(f"reviewer gave no JSON: {r.stdout[-400:]} {r.stderr[-400:]}")
            res = json.loads(m.group(0)); break
        except ValueError as e:
            if attempt == 2: raise RuntimeError(str(e))
    res['scores'] = {k: int(v) for k, v in res['scores'].items() if str(k).isdigit() and 1 <= int(k) <= n}
    if len(res['scores']) != n: raise RuntimeError(f"reviewer scored {len(res['scores'])} items, want {n}")
    if not sizes or sizes[1]:
        res['scores']['7'] = 0
        res.setdefault('notes', {})['7'] = (f"machine audit: {sizes[1]} text row(s) under {MIN_CAP} px glyph" if sizes
                                            else "machine audit missing") + ('; ' + res['notes']['7'] if res.get('notes', {}).get('7') else '')
    if vb:
        if motion and not motion[1]:         # gate fix 2026-12-30 §1: a clean audit is a pass, whatever the eye says
            res['scores']['27'] = 1
        if not motion or motion[1]:          # the measurement settles #27, not the reviewer's eye
            res['scores']['27'] = 0
            res.setdefault('notes', {})['27'] = (f"machine audit: static spans {', '.join(f'{a:.2f}-{b:.2f} s' for a, b in motion[2])}" if motion
                                                 else "machine motion audit missing") + ('; ' + res['notes']['27'] if res.get('notes', {}).get('27') else '')
        if not mid or str(res.get('mid_fact', 'NONE')).strip().upper() in ('', 'NONE'):
            res['scores']['28'] = 0
        res.setdefault('notes', {}).setdefault('28', f"mid-loop fact: {res.get('mid_fact', 'NONE')}")
    if todo is not None:                     # carry the items outside the re-check list over from the previous round
        for k, v in prev_sc.items():
            if k not in todo and k not in ('7', '27', '28'): res['scores'][k] = v
        if mid and str(res.get('mid_fact', 'NONE')).strip().upper() in ('', 'NONE') and prev_sc.get('28'): res['scores']['28'] = 1
        res['rechecked'] = todo; res['round'] = recheck.get('round', 1) + 1
    else: res['round'] = 1
    res['total'] = sum(res['scores'].values()); res['max'] = n; res['v4'] = fmt + ('/V4b' if vb else '')
    if vb:                                   # gate fix 2026-12-30 §1: non-negotiables + >= 26/28
        res['gate'] = f"non-negotiables {'/'.join(NONNEG)} + >= {V4B_PASS}/{n} (gate fix 2026-12-30)"
        res['verdict'] = 'pass' if res['total'] >= V4B_PASS and all(res['scores'].get(k) == 1 for k in NONNEG) else 'block'
        return res
    need = n - 1
    res['verdict'] = 'pass' if res['total'] >= need and all(res['scores'].get(k) == 1 for k in gate) else 'block'
    return res


def mid_loop(key, video):
    """#28: a 3 s silent loop from the middle (centred on 50%, inside 40-60%) + a 6-frame strip for the reviewer"""
    import motionaudit
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video],
                               capture_output=True, text=True, check=True).stdout.strip())
    a = max(0.0, dur * 0.5 - 1.5); b = a + 3.0
    base = os.path.join('/srv/folio/work/v3', key)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{a:.2f}', '-t', '3', '-i', video, '-an', '-c:v', 'libx264', '-crf', '20',
                    base + '.midloop.mp4'], check=True, timeout=300)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{a:.2f}', '-t', '3', '-i', video, '-vf',
                    'fps=2,scale=360:640,tile=6x1:padding=8:color=white', '-frames:v', '1', '-q:v', '3', base + '.midstrip.jpg'],
                   check=True, timeout=300)
    return base + '.midstrip.jpg', a, b


def log(key, video, spec, res, prev):
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M CT')
    if not os.path.exists(REVIEWS):
        open(REVIEWS, 'w').write("# V3 creative reviews\n\nSeparate `claude -p` reviewer run per render (directive 2026-12-03 §4). "
                                 "Checklist items 1-11 (since Dec 8 2026; 1-10 before), 1 point each; pass = 10/11 + #6/#10/#11.\n")
    sc = ' '.join(f"{k}:{v}" for k, v in sorted(res['scores'].items(), key=lambda kv: int(kv[0])))
    lines = [f"\n## {now} · {key} · layout {spec['layout']} (prev {prev}) · **{res['total']}/{res.get('max', 12)} {res['verdict'].upper()}**",
             f"- File: `{os.path.basename(video)}` · scores {sc}"]
    for k, v in (res.get('notes') or {}).items(): lines.append(f"- #{k}: {v}")
    if res.get('mid_fact'): lines.append(f"- mid-loop fact (#28): {res['mid_fact']}")
    if res.get('rechecked'): lines.append(f"- round {res.get('round')}: re-checked {', '.join(res['rechecked'])} only (gate fix 2026-12-30); others carried over")
    for x in res.get('notes_extra') or []: lines.append(f"- note (not a fail): {x}")
    for f in res.get('fixes') or []: lines.append(f"- fix: {f}")
    open(REVIEWS, 'a').write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--key', required=True); ap.add_argument('--video', required=True); ap.add_argument('--spec', required=True)
    ap.add_argument('--sheet', required=True); ap.add_argument('--prev-layout', default='unknown')
    ap.add_argument('--ledger', default='ok'); ap.add_argument('--extra', nargs='*')
    ap.add_argument('--no-sizes', action='store_true', help='skip the text-size audit (then #7 scores 0)')
    ap.add_argument('--recheck', help="previous round's review JSON: re-check only its failed items + the non-negotiables (gate fix 2026-12-30)")
    a = ap.parse_args(); spec = json.load(open(a.spec))
    sizes = None
    if not a.no_sizes:
        try:
            import sizeaudit
            rows, cap, _ = sizeaudit.audit(a.key)
            sizes = sizeaudit.table(rows, cap, MIN_CAP)
            open(os.path.join(sizeaudit.WORK, f"{a.key}.sizes.txt"), 'w').write(sizes[0] + '\n')
        except Exception as e:
            print('size audit failed (#7 will score 0):', e, file=sys.stderr)
    try:
        res = run(a.key, a.video, spec, a.sheet, a.prev_layout, a.ledger, a.extra, sizes=sizes,
                  recheck=json.load(open(a.recheck)) if a.recheck else None)
    except Exception as e:
        print('review error:', e); sys.exit(2)
    print(json.dumps(res, indent=1), flush=True)
    log(a.key, a.video, spec, res, a.prev_layout); sys.exit(0 if res['verdict'] == 'pass' else 1)
