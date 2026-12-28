"""V3 asset ledger (directive 2026-12-03 §1): render/asset_ledger.json.
No image, clip or layout variant may repeat within 14 days on any platform; a render that breaks this fails QA.

Entry: {"short": key, "date": "YYYY-MM-DD" (planned/posted day), "status": preview|scheduled|posted|removed,
        "layout": "A", "variant": "A1", "assets": ["products/<slug>/packshot.png", ...]}
Only scheduled/posted entries block (previews and removed posts don't).
  python ledger.py check <spec.json> <YYYY-MM-DD>      -> prints conflicts, exit 1 if any
  python ledger.py add <spec.json> <YYYY-MM-DD> <status>"""
import datetime, json, os, sys

KIT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
LEDGER = os.path.join(KIT, 'asset_ledger.json')
WINDOW = 14


def load():
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {"rule": "no image, clip or layout variant repeats within 14 days on any platform", "entries": []}


def save(d):
    json.dump(d, open(LEDGER + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(LEDGER + '.tmp', LEDGER)


def assets_of(spec):
    """every real image a spec puts on screen"""
    out = set()

    def walk(x):
        if isinstance(x, dict):
            if 'slug' in x:
                out.add(f"products/{x['slug']}/packshot.png")
                if x.get('proof'): out.add(f"products/{x['slug']}/listing.png")
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(spec)
    for c in spec.get('clips', []): out.add(f"clips/{c}.mp4")
    for pid in (spec.get('photos') or {}).values(): out.add(f"photos/pexels-{pid}")     # V4b: real stock photos (14-day rule)
    return sorted(out)


def faces_of(spec): return sorted(set(spec.get('faces') or []))          # V4b §12: one id per real person (30-day rule)


def hero_of(spec):
    h = (spec.get('photos') or {}).get('hook'); return f"photos/pexels-{h}" if h else None   # V4b §11: opening photo (30 days)


def variant_of(spec): return spec.get('variant') or (spec['layout'] + '1')


def conflicts(spec, day, key=None):
    d = load(); day = datetime.date.fromisoformat(day); key = key or spec.get('key')
    mine = set(assets_of(spec)); var = variant_of(spec); out = []
    for e in d['entries']:
        if e.get('short') == key or e.get('status') not in ('scheduled', 'posted'): continue
        if abs((datetime.date.fromisoformat(e['date']) - day).days) >= WINDOW: continue
        for a in mine & set(e['assets']): out.append(f"{a} also in {e['short']} ({e['date']})")
    for e in d['entries']:                      # V4b: faces and the hero photo never repeat across Shorts within 30 days
        if e.get('short') == key or e.get('status') not in ('scheduled', 'posted'): continue
        if abs((datetime.date.fromisoformat(e['date']) - day).days) >= 30: continue
        for f in set(faces_of(spec)) & set(e.get('faces') or []): out.append(f"face {f} also in {e['short']} ({e['date']}, 30-day rule)")
        h = hero_of(spec)
        if h and h in (e.get('assets') or []): out.append(f"hero photo {h} also in {e['short']} ({e['date']}, 30-day rule)")
        if e.get('variant') == var: out.append(f"layout variant {var} also in {e['short']} ({e['date']})")
    return out


def add(spec, day, status, key=None):
    d = load(); key = key or spec.get('key')
    d['entries'] = [e for e in d['entries'] if e.get('short') != key]
    d['entries'].append({'short': key, 'date': day, 'status': status, 'layout': spec['layout'],
                         'variant': variant_of(spec), 'assets': assets_of(spec), **({'faces': faces_of(spec)} if spec.get('faces') else {})})
    save(d)


if __name__ == '__main__':
    cmd, sp, day = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
    sp.setdefault('key', os.path.basename(sys.argv[2]).rsplit('.', 1)[0])
    if cmd == 'check':
        c = conflicts(sp, day); print('\n'.join(c) or 'ok'); sys.exit(1 if c else 0)
    if cmd == 'add': add(sp, day, sys.argv[4]); print('added')
