# V4b — Real-photo aesthetic (supersedes V4 section on visuals) — Dec 28 2026

Marcus reviewed the V4 storyboard: concepts GOOD, aesthetics REJECTED ("absolute trash").
Flat dark panels and hand-drawn diagrams are out. Keep every V4 content rule (S1–S6 formats,
evidence grades, citations, "Best formula" vs "Best value", no cheap-option bias, reviewer gate).
Replace the LOOK with the rules below. These override V4 sections on aesthetic/visuals.

## 1. Real photography is the core (non-negotiable)
- Every scene is built on a REAL photo, full-bleed 1080x1920. No flat colour backgrounds, no
  drawn-only scenes. Real stock photography is what viewers identify with — it is part of why
  La Mer vs Nivea pt 2 hit.
- Sources: licensed free stock only — Pexels API, Unsplash (images.unsplash.com), Pixabay.
  Log every photo URL + photographer in status/photo-credits.md. Never scrape Getty/Shutterstock.
- Shot types to rotate through (at least 3 different per Short):
  1. Real faces — natural skin, all ages 25–65, all skin tones; close crops (cheek, jaw, eye area).
  2. Macro skin texture — pores, fine lines, dark spots, redness, dewy vs dry skin.
  3. Hands applying product — dropper, cream on fingertips, pump.
  4. Product packshots — the REAL product (brand site / retailer image), clean background cut-out.
  5. Lifestyle — bathroom shelf, vanity, morning light, texture swatches on glass/skin.
- Faces: real stock photos only. Never AI-generated faces. Never a real celebrity/public figure.
  Never imply the person in the photo used the product or got a result (no fake before/after).
  Before/after style comparisons must be labelled "illustration" or use published study images
  with citation.
- Never repeat a photo within 14 days (track in status/asset-log).

## 2. The science goes ON the photo
- Instead of a drawn skin cross-section, annotate the real macro skin photo: thin cream lines,
  small labelled callouts ("barrier", "pigment transfer"), a soft highlight circle that follows
  the area, a subtle depth "slice" overlay on the real photo if showing layers.
- Molecule: small, elegant line overlay in a corner card — accent, never the hero.
- Evidence grade chips (A/B/C), cite chips, dose gauge: frosted-glass cards (semi-transparent
  dark or cream with 24–40 px blur behind) floating over the photo, not solid panels.

## 3. Look & motion
- Editorial luxury magazine: Bodoni/Didot display serif for headlines, Inter for data, large
  (headline ≥ 84 px, data ≥ 56 px), generous margins, soft vignette/gradient only at the text edge
  for legibility.
- Colour grade photos warm and consistent (slight cream lift in shadows). Teal #0F4C5C and amber
  only as accent lines/chips.
- Motion: slow Ken Burns push/pan on every photo (3–6%), new photo or reveal every 1.5–2.5 s,
  match-cut transitions (zoom into skin → next photo), product drops in with soft shadow.
- First frame = real face or real skin close-up + the hook text + real product. Must stop a scroll.

## 4. Reviewer additions
- #19 Every scene has a real photo as its base (no flat/drawn-only scene).
- #20 At least one real face or real skin close-up in the first 2 s.
- #21 Photo licence logged; no AI faces; no implied results.
Any fail = rebuild before posting.

## 5. Immediate action
- Discard any V4 sample built with flat/dark drawn panels.
- Rebuild the 3 samples (S1 niacinamide, S2 Protini label translator, S6 niacinamide myth) in
  V4b and save to previews/v4b/ with 3 stills each (0 s, mid, verdict).

## 6. Reference frames (approved direction)
previews/v4b/f1–f4.jpg (+ frames_reference.py): real face photo with result circle, real macro
skin annotated with callouts, frosted-glass evidence + dose cards over a real photo, verdict
cards with real packshots on white studio tiles, cream takeaway card. Match this quality or better;
add motion (Ken Burns, callout lines drawing on, packshots dropping in, chips popping).
Packshots: place on rounded white studio tiles (do NOT flood-fill cut out — it erases white bottles).

## 7. Every video = one definitive takeaway (Marcus, Dec 28)
- Each Short teaches ONE clear, usable fact the viewer definitively learns, stated on screen in a
  final cream "YOUR TAKEAWAY" card (≤ 14 words) + "Save this" line. It must be a rule they can
  apply while shopping (e.g. "Past 5%, more niacinamide isn't proven better.").
- Education first, buying decision second: the takeaway explains WHY, the verdict says WHICH.
- Reviewer #22: a viewer can repeat the takeaway in one sentence after one watch. Fail = rewrite.

## 8. Result-first ("reverse-engineered") formats (Marcus, Dec 28)
Open on the RESULT the viewer wants, on a real face/skin photo, then work backwards to the
ingredient, then the products. Rotate these new hook formats into the mix:
- R1 "Want this?" — real photo of the goal/problem (dark spots, glass skin, crepey eyes, big
  pores) circled → "here's the ingredient that does it" → products ranked for that goal.
- R2 "Your skin's goal → your bottle": viewer picks a goal on screen (3 options, each a real skin
  photo) → split-screen answer per goal (save-bait).
- R3 "Reverse the routine": a real glowing-skin photo → "to get here you need 3 things" →
  ingredient per step → best formula / best value bottle per step.
- R4 "Why it's not working": real frustrated-skin photo → the 3 reasons (wrong %, wrong form,
  wrong pairing) → which product fixes each.
- R5 "Goal match": same ingredient, 3 different skin goals → a different bottle wins each.
Hook text must name the result in ≤ 5 words in the first second ("Want these to fade?").
Track R-format hooks separately in status/scorecard.md (3s hold, % viewed, saves/100).

## 9. Price verification gate (Dec 28)
A captured price_text was wrong (Dermstore "$150" = free-shipping threshold, real price $53).
Before any price appears on screen: confirm it on a 2nd retailer page (Sephora/Ulta/brand site)
the same day, store size + price-per-mL in meta.json with "price_verified", and compare per mL
when sizes differ. Mismatch or unverified = no price on screen. Reviewer #23.
Verified Dec 28: Paula's Choice 10% Niacinamide Booster $53 / 20 mL ($2.65/mL);
The Ordinary Niacinamide 10% + Zinc 1% from $6 / 30 mL ($0.20/mL) — about 13x per mL.

## 10. Brand clarity (Marcus, Dec 28 10:25)
Viewers must know instantly which brands are being compared.
- Every frame showing a product: BRAND NAME in Inter Bold ALL CAPS, ≥ 44 px (≥ 60 px on verdict
  cards), product name underneath in ≤ 30 px. Never product name alone.
- Hero packshots ≥ 35% of frame width (≈ 380–420 px tall) on hook and verdict frames; ≥ 220 px
  on supporting frames. White studio tiles, real bottle labels legible.
- Hook frame shows both brands side by side with "VS". Reference: updated previews/v4b/f1–f4.jpg.
- Reviewer #24: brand names readable on a phone at arm's length in every product frame.

## 11. Visual variety — match the photo to what the product corrects (Marcus, Dec 28 10:29)
Visuals carry the channel. Never run the same picture across videos.
- Pick photos by CONCERN, not by "a pretty face". Build/extend render/photos/ by concern, with
  ≥ 8 licensed real photos per concern (Pexels/Unsplash/Pixabay, free licence, logged):
  dark spots/hyperpigmentation · redness/sensitivity · acne/breakouts · enlarged pores/oil ·
  fine lines/wrinkles (forehead, crow's feet, smile lines) · crepey under-eye/dark circles ·
  dryness/flaking/barrier damage · dullness/uneven texture · sagging/loss of firmness ·
  sun damage · neck/décolleté (no chest/shoulder nudity-risk crops) · lips · hands.
  Also "result" shots per concern (even tone, dewy/glass skin, smooth texture, plump hydrated).
- Each product's video uses the photos for the concern THAT product targets (retinol → lines &
  texture; vitamin C → dullness & spots; ceramides → dryness/barrier; azelaic → redness & bumps;
  SPF → sun damage). Two products doing different jobs = two different illustration sets.
- Show the mechanism differently per ingredient: e.g. retinoid = cell-turnover layers sliding on
  a real skin macro; vitamin C = light/brightness sweep across dull→bright crop; peptides = firmness
  grid tightening over a jawline photo; ceramides = "brick wall" overlay sealing over dry skin;
  acids = texture smoothing wipe; SPF = UV ray deflection overlay. Rotate overlay styles.
- Rotate ages 25–65+, all skin tones, men and women, across the week.
- No repeats: a hero/opening photo never reused within 30 days; any photo not within 14 days;
  track in render/asset_ledger.json and block reuse automatically.
- Weekly innovation: each Monday add ≥ 1 new visual treatment (new overlay, transition, split-
  screen, macro zoom, texture swatch, real-time "drop on skin" shot) and log it in status/v3.md.
- Reviewer #25: photos match the product's target concern; hero image not used in last 30 days;
  ≥ 3 distinct real photos per Short.

## 12. FACES never repeat ACROSS videos (Marcus, Dec 28 10:30–10:31 — clarified)
- Within one Short: reusing the same face across scenes is FINE (e.g. a hook face, then a zoom on
  the same skin). Variety inside a video is optional, not required.
- Across Shorts: each new video uses NEW faces/photos. The same person (same model, even a
  different photo of her/him) is not used again for 30 days. Same-model sets (e.g. freckles2 /
  freckles_acne) count as one face. Never recycle the same stock photos video after video.
- Record a face_id per photo in render/asset_ledger.json; block cross-video reuse automatically.
- Grow the face library continuously (>= 40 distinct people across ages 25-65+, all skin tones,
  men and women) so variety never runs dry.
- Reviewer #26: no face used in another Short within the last 30 days. Fail = swap photos.
Reference: previews/v4b/f1-f4.jpg (approved look).
