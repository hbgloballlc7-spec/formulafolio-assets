# V3 VISUAL OVERHAUL (Marcus, Dec 3 2026). This overrides older directives where they conflict.

Marcus watched the first two TikToks and they are not acceptable. They had nearly the same layout and flow, reused the same graphic, used stock-looking imagery, and named no brands people recognize. His words: "nothing stock... no generic run of the mill... do 100% better."
New rule: **the real product is the star of every Short.** Viewers must recognize the actual bottle/jar and label within the first second.

## 0. Pause now
- Hold every unposted item: tonight's 7:15 cut and everything from Dec 4 on. Nothing posts until it is rebuilt as V3 and passes the creative review in §4.
- Bring posting back as V3 Shorts pass. Target: daily posting resumes Fri Dec 4 or Sat Dec 5 at the latest. Rebuild the nearest days first.

## 1. Real product visuals: sourcing (no stock, ever)
- For every product in a Short, capture **real product imagery** with Playwright (headless Chromium) from the same retailer page the price comes from (Sephora, Ulta, Target, Dermstore, Amazon, the brand site):
  - the main packshot, at the highest resolution available;
  - the full listing screenshot (name, price, size, rating);
  - a close crop of the claims/fine print;
  - the ingredient list.
- Save into render/products/<brand>-<product>/ with source URL and capture date in meta.json.
- On screen, credit as "Product image: <Retailer>, captured <date>". This is commentary/review use. If a brand ever objects, take that Short down at once and log it in needs-marcus.md.
- **Retire the Unsplash/stock photo library for Shorts completely.**
- AI clips (v_) are allowed only as background texture behind real products, at most 15% of screen time. Never use an AI clip as the main visual.
- **Asset ledger:** keep render/asset_ledger.json. No image, clip or layout variant may repeat within 14 days on any platform. Renders that break this fail QA automatically.

## 2. Five layouts. No two posts in a row may share one.
- **A. VS Duel:** split screen with both real packshots, brand names huge, price tags slamming in, a price-per-ml bar race, then the verdict stamp.
- **B. Receipt:** an animated receipt prints line by line (product, size, price, $/ml, what you're really paying for), ending in a total.
- **C. Ingredient X-ray:** the real ingredient list scrolls, the key actives get highlighted/circled, and the shared ingredients line up between two products.
- **D. Fine-print zoom:** the retailer listing screenshot with a camera push-in on the claim, an animated circle/underline on the asterisk or footnote, and a reveal.
- **E. Tier list / Ranking:** 4–6 real packshots drop into tiers (Pay for it / Depends / Skip).

**Cold open for every layout (first 1.5 s):** the real product(s) fill the frame, with the brand + product name in huge type and a price or claim, e.g. "LA MER $200 vs NIVEA $10". The first spoken words name the brands.

**Motion:** something moves or changes every 1–1.5 s (push-ins, slams, wipes, counters ticking up). Add short synthesized whoosh/tick SFX on cuts (generate them; no copyrighted music).

**Typography:** keep the brand palette (Bodoni + Inter, cream/ink/amber). Use real kinetic type, not static cards.

## 3. Topics: brand-led only
- Every Short names at least 2 famous brands or products in the title, hook, first frame and first spoken line.
- Rebuild the queue around: La Mer, Drunk Elephant, Sol de Janeiro, Rhode, The Ordinary, CeraVe, Medicube, SkinCeuticals, Augustinus Bader, Glow Recipe, Summer Fridays, Laneige, Paula's Choice, Clinique, Kiehl's, Tatcha, Sunday Riley.
- Remake the two weak ones as brand-led V3 Shorts:
  - "Hypoallergenic" becomes the real products that print the word: e.g. Clinique vs CeraVe vs Vanicream, with what the word legally means.
  - "PDRN" becomes Rejuran vs Medicube PDRN, real products and real prices.
- Post the remakes once they pass. Claude will delete the old versions by hand after the new ones are live.

## 4. Creative review gate (a separate reviewer agent)
- Every render goes through a **separate `claude -p` reviewer run** with no memory of making it. Feed it a contact sheet (frames at 0.3 s, 1 s, then every 2 s) plus the script.
- It scores against this checklist and blocks anything below 9/10:
  1. A real recognizable product is in the first frame.
  2. Brand names appear in the first frame and the first spoken words.
  3. No stock-looking imagery.
  4. Layout differs from the previous post.
  5. No asset reused within 14 days.
  6. Something changes every ≤1.5 s.
  7. Text is legible on a phone (min 64 px).
  8. Captions are spelled correctly.
  9. A clear payoff and a question at the end.
  10. Would a beauty editor share this?
- Log the scores in status/reviews.md.

## 5. Samples first
- Render 3 V3 samples now:
  - La Mer vs Nivea (layout A)
  - Augustinus Bader receipt (B)
  - Drunk Elephant Protini vs The Ordinary (C)
- Push each one's mp4 plus a contact sheet to previews/v3/ in the push repo **before** posting anything. Claude reviews them and posts the go/no-go in directives/.
- Today's already-posted La Mer vs Nivea stays up. The V3 version replaces it later if it's clearly better.
