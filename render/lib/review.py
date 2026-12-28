"""V3 creative review gate (directive 2026-12-03 §4): a separate `claude -p` run with no memory of making the
Short scores the contact sheet (0.3 s, 1 s, then every 2 s) + the script against the 14-point checklist.
Pass = 13/14 or better with #6, #7, #10, #11, #12, #13 and #14 all met (strategist review 2026-12-21 §2); anything else is
blocked. #7 is settled by the machine text-size audit (sizeaudit.py, --sizes): no audit, or any row under the glyph
floor, scores #7 = 0 whatever the reviewer says (2026-12-21 §1). Scores are appended to status/reviews.md.

  python review.py --key K --video V --spec S --sheet contact.jpg --prev-layout B [--ledger detail] --sizes audit.txt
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

NAMES = {'A': 'VS Duel', 'B': 'Receipt', 'C': 'Ingredient X-ray', 'D': 'Fine-print zoom', 'E': 'Tier list', 'F': 'Price Guess', 'G': 'Front vs Back', 'H': 'Gift Tag', 'I': 'Hype Check', 'J': 'Family Tree', 'K': 'What $X Buys'}
GATE = ('6', '7', '10', '11', '12', '13', '14')
MIN_CAP = 64


def run(key, video, spec, sheet, prev, ledger, extra=None, timeout=900, sizes=None):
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


def log(key, video, spec, res, prev):
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M CT')
    if not os.path.exists(REVIEWS):
        open(REVIEWS, 'w').write("# V3 creative reviews\n\nSeparate `claude -p` reviewer run per render (directive 2026-12-03 §4). "
                                 "Checklist items 1-11 (since Dec 8 2026; 1-10 before), 1 point each; pass = 10/11 + #6/#10/#11.\n")
    sc = ' '.join(f"{k}:{v}" for k, v in sorted(res['scores'].items(), key=lambda kv: int(kv[0])))
    lines = [f"\n## {now} · {key} · layout {spec['layout']} (prev {prev}) · **{res['total']}/{res.get('max', 12)} {res['verdict'].upper()}**",
             f"- File: `{os.path.basename(video)}` · scores {sc}"]
    for k, v in (res.get('notes') or {}).items(): lines.append(f"- #{k}: {v}")
    for f in res.get('fixes') or []: lines.append(f"- fix: {f}")
    open(REVIEWS, 'a').write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--key', required=True); ap.add_argument('--video', required=True); ap.add_argument('--spec', required=True)
    ap.add_argument('--sheet', required=True); ap.add_argument('--prev-layout', default='unknown')
    ap.add_argument('--ledger', default='ok'); ap.add_argument('--extra', nargs='*')
    ap.add_argument('--no-sizes', action='store_true', help='skip the text-size audit (then #7 scores 0)')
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
        res = run(a.key, a.video, spec, a.sheet, a.prev_layout, a.ledger, a.extra, sizes=sizes)
    except Exception as e:
        print('review error:', e); sys.exit(2)
    print(json.dumps(res, indent=1), flush=True)
    log(a.key, a.video, spec, res, a.prev_layout); sys.exit(0 if res['verdict'] == 'pass' else 1)
