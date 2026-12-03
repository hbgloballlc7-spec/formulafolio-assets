"""V3 real-product capture (directive 2026-12-03 §1). Headless Chromium (Playwright) on the same retailer page the
price comes from. Saves into render/products/<brand>-<product>/:
  packshot.png   main product image, highest resolution the page offers (largest <img>/og:image, fetched full size)
  listing.png    viewport screenshot of the listing (name, price, size, rating)
  claims.png     close crop of the claims / fine print block (first element matching a claims selector or text)
  ingredients.png + ingredients.txt   the ingredient list
  meta.json      {url, retailer, captured (date), title, price_text, files}
Usage: pw-venv/bin/python capture.py --slug lamer-cremedelamer --url URL --retailer Sephora [--claims-text "clinically"]
Run with /srv/folio/pw-venv/bin/python (Playwright lives there, not in the app venv)."""
import argparse, datetime, json, os, re, sys, urllib.request
from playwright.sync_api import sync_playwright

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS = os.path.join(KIT, 'products')
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")

JS_BEST_IMG = r"""
() => {
  const og = document.querySelector('meta[property="og:image"]');
  let best = null, area = 0;
  for (const im of document.images) {
    const r = im.getBoundingClientRect();
    if (r.top > 1400 || r.width < 200 || !(im.currentSrc || im.src) || (im.currentSrc || im.src).startsWith('data:')) continue;
    let src = im.currentSrc || im.src;
    if (im.srcset) { const c = im.srcset.split(',').map(s => s.trim().split(/\s+/)); const last = c[c.length - 1][0]; if (last && !last.startsWith('data:')) src = last; }
    const a = r.width * r.height;
    if (a > area) { area = a; best = src; }
  }
  return {og: og ? og.content : null, best};
}"""


def fetch(url, dest, referer):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Referer': referer})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, 'wb') as f:
        f.write(r.read())
    return dest


def text_crop(page, needle, dest, pad=24):
    """Screenshot of the smallest visible element whose text contains needle (case-insensitive)."""
    loc = page.get_by_text(re.compile(needle, re.I)).first
    try:
        loc.scroll_into_view_if_needed(timeout=5000)
        box = loc.bounding_box()
        if not box: return None
        # grow to the enclosing block (paragraph / list) so the crop has context
        h = loc.evaluate("e => { let p = e; for (let i = 0; i < 3 && p.parentElement; i++) { if (p.getBoundingClientRect().height > 60) break; p = p.parentElement; } return p.getBoundingClientRect().toJSON(); }")
        x, y = max(0, h['x'] - pad), max(0, h['y'] - pad)
        page.screenshot(path=dest, clip={'x': x, 'y': y, 'width': min(h['width'] + 2 * pad, 1300 - x),
                                         'height': min(h['height'] + 2 * pad, 1400)})
        return dest
    except Exception as e:
        print('crop failed', needle, e, file=sys.stderr)
        return None


def hires(src):
    """ask the CDN for the biggest rendition (Demandware sw/sh, Shopify width, Sitecore mw, Scene7 wid/hei)"""
    src = re.sub(r'([?&])sw=\d+', r'\1sw=2000', src); src = re.sub(r'([?&])sh=\d+', r'\1sh=2000', src)
    src = re.sub(r'([?&])width=\d+', r'\1width=2400', src); src = re.sub(r'([?&])mw=\d+', r'\1mw=2000', src)
    src = re.sub(r'([?&])wid=\d+', r'\1wid=2000', src); src = re.sub(r'([?&])hei=\d+', r'\1hei=2000', src)
    return src


def dismiss(page):
    """close cookie banners / email pop-ups (they appear late, so run twice around the variant click)"""
    for _ in range(2):
        for sel in ('#onetrust-accept-btn-handler', 'text=/^no,? thanks/i', 'button[aria-label*="lose" i]',
                    '[aria-label="Close"]', '[aria-label*="close dialog" i]', 'button:has-text("Accept")'):
            try:
                loc = page.locator(sel).first
                if loc.is_visible(timeout=600): loc.click(timeout=1500); page.wait_for_timeout(600)
            except Exception: pass
        page.keyboard.press('Escape'); page.wait_for_timeout(1500)


def capture(slug, url, retailer, claims_text=None, ingr_text='Water|Aqua|Ingredients', expand=(), select=(), packshot_url=None, mobile=False):
    out = os.path.join(PRODUCTS, slug); os.makedirs(out, exist_ok=True)
    files = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-blink-features=AutomationControlled'])
        if mobile:      # phone layout: claim text wraps narrow, so a zoom can show it >= 64 px on a 1080 frame
            ctx = b.new_context(user_agent=UA.replace('Windows NT 10.0; Win64; x64', 'iPhone; CPU iPhone OS 17_0 like Mac OS X'),
                                viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True, locale='en-US')
        else:
            ctx = b.new_context(user_agent=UA, viewport={'width': 1300, 'height': 1400}, device_scale_factor=2, locale='en-US')
        page = ctx.new_page()
        page.goto(url, wait_until='domcontentloaded', timeout=90000)
        page.wait_for_timeout(6000)
        dismiss(page)
        for label in select:      # pick the size variant the price is for (e.g. "1 OZ") before any screenshot
            try:
                locs = page.get_by_text(re.compile(r"^\s*" + re.escape(label) + r"\s*$", re.I))
                vis = [locs.nth(i) for i in range(locs.count()) if locs.nth(i).is_visible()]
                vis[-1].click(timeout=4000, force=True); page.wait_for_timeout(3000)
            except Exception as e: print('select failed', label, e, file=sys.stderr)
        dismiss(page)
        title = page.title()
        page.mouse.wheel(0, 1); page.wait_for_timeout(1500)
        page.screenshot(path=os.path.join(out, 'listing.png')); files['listing'] = 'listing.png'
        img = page.evaluate(JS_BEST_IMG)
        for src in (packshot_url, img.get('best'), img.get('og')):
            if not src or src.startswith('data:'): continue
            src = hires(src)
            try:
                fetch(src if src.startswith('http') else 'https:' + src, os.path.join(out, 'packshot_raw'), url)
                from PIL import Image
                im = Image.open(os.path.join(out, 'packshot_raw')).convert('RGBA'); im.save(os.path.join(out, 'packshot.png'))
                os.unlink(os.path.join(out, 'packshot_raw')); files['packshot'] = 'packshot.png'; files['packshot_src'] = src
                files['packshot_px'] = list(im.size)
                break
            except Exception as e:
                print('packshot fetch failed', src, e, file=sys.stderr)
        for label in expand:      # open the Ingredients tab/accordion (exact text, first visible match)
            try:
                locs = page.get_by_text(re.compile(r"^\s*" + re.escape(label) + r"\s*$", re.I))
                vis = [locs.nth(i) for i in range(locs.count()) if locs.nth(i).is_visible()]
                vis[0].scroll_into_view_if_needed(timeout=3000); vis[0].click(timeout=3000, force=True); page.wait_for_timeout(1500)
            except Exception as e: print('expand failed', label, e, file=sys.stderr)
        if claims_text and text_crop(page, claims_text, os.path.join(out, 'claims.png')): files['claims'] = 'claims.png'
        if claims_text:                       # layout D: viewport screenshot with the claim centred + its box (2x px)
            try:
                loc = page.get_by_text(re.compile(claims_text, re.I))
                vis = [loc.nth(i) for i in range(min(loc.count(), 12)) if loc.nth(i).is_visible()]
                el = vis[0]
                dismiss(page)
                for fr in page.frames:                # consent dialogs often live in an iframe
                    try: fr.evaluate("() => { for (const b of document.querySelectorAll('button, a')) if (/^\\s*accept( all)?\\s*$/i.test(b.innerText || '')) { b.click(); return 1; } }")
                    except Exception: pass
                page.wait_for_timeout(1200)
                page.evaluate("""() => { for (const e of document.querySelectorAll('body *')) {   // leftover consent overlays
                    const cs = getComputedStyle(e); if (cs.position !== 'fixed' && cs.position !== 'sticky') continue;
                    const r = e.getBoundingClientRect(); const t = (e.innerText || '').toLowerCase();
                    if (r.width * r.height > 0.25 * innerWidth * innerHeight || /cookie|consent|privacy/.test(t)) e.remove(); } }""")
                el.evaluate("e => e.scrollIntoView({block: 'center'})"); page.wait_for_timeout(1200)
                bb = el.evaluate("""(e, pat) => {            // box of the exact phrase (falls back to the element)
                    const re = new RegExp(pat, 'i'); const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
                    let n; while ((n = w.nextNode())) { const m = n.data.match(re);
                      if (m) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
                               const b = r.getBoundingClientRect(); return [b.x, b.y, b.x + b.width, b.y + b.height]; } }
                    const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect();
                    return [b.x, b.y, b.x + b.width, b.y + b.height]; }""", claims_text)
                page.screenshot(path=os.path.join(out, 'claim_view.png')); files['claim_view'] = 'claim_view.png'
                files['claim_box'] = [round(v * (3 if mobile else 2)) for v in bb]; files['claim_text'] = el.inner_text()[:200]
            except Exception as e: print('claim view failed', e, file=sys.stderr)
        if text_crop(page, ingr_text, os.path.join(out, 'ingredients.png')):
            files['ingredients'] = 'ingredients.png'
            try:
                txt = page.get_by_text(re.compile(ingr_text, re.I)).first.inner_text(timeout=3000)
                open(os.path.join(out, 'ingredients.txt'), 'w').write(txt)
            except Exception: pass
        ip = os.path.join(out, 'ingredients.txt')
        if not (os.path.exists(ip) and re.search(ingr_text, open(ip).read(), re.I)):   # hidden accordion: read the DOM text
            full = page.evaluate("() => document.documentElement.textContent")
            m = re.search(ingr_text, full, re.I)
            if m:
                seg = full[m.start():m.start() + 4000]
                seg = re.split(r"(?i)please be aware|\s{6,}|\n\s*\n", seg)[0].strip()
                open(ip, 'w').write(seg); files['ingredients_txt'] = 'ingredients.txt'
        open(os.path.join(out, 'page.txt'), 'w').write(page.evaluate("() => document.body.innerText"))
        price = page.evaluate(r"() => (document.body.innerText.match(/\$\s?\d[\d,]*(\.\d\d)?/) || [null])[0]")
        b.close()
    meta = {'slug': slug, 'url': url, 'retailer': retailer, 'captured': datetime.date.today().isoformat(),
            'title': title, 'price_text': price, 'files': files,
            'credit': f"Product image: {retailer}, captured {datetime.date.today().strftime('%b %-d %Y')}"}
    json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), indent=1)
    print(json.dumps(meta, indent=1))
    return meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--slug', required=True); ap.add_argument('--url', required=True); ap.add_argument('--retailer', required=True)
    ap.add_argument('--claims-text'); ap.add_argument('--ingr-text', default='Water|Aqua')
    ap.add_argument('--mobile', action='store_true', help='phone viewport (390 px, 3x) for legible claim zooms')
    ap.add_argument('--packshot-url', help='product image URL from this same page, when the page lazy-loads it')
    ap.add_argument('--select', action='append', default=[], help='exact text of a size/variant button to click first')
    ap.add_argument('--expand', action='append', default=[], help='text of a tab/accordion to click first (e.g. Ingredients)')
    a = ap.parse_args()
    capture(a.slug, a.url, a.retailer, a.claims_text, a.ingr_text, a.expand, a.select, a.packshot_url, a.mobile)
