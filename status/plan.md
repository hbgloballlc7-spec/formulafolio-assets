# V3 (Dec 3 2026 directive) — read this first

Every Short is now V3: the real product is the star. The old house-style/Unsplash pipeline is retired (config
`shorts.renderer: v3`; the growth refill timer is off). The queue is held until the V3 go/no-go is posted in directives/.
Full state: `status/v3.md`. Reviews: `status/reviews.md`.

How to make a V3 Short (one per day, nearest day first, no two layouts in a row, A-E):
1. Pick a brand-led topic naming >= 2 famous brands (La Mer, Drunk Elephant, Sol de Janeiro, Rhode, The Ordinary,
   CeraVe, Medicube, SkinCeuticals, Augustinus Bader, Glow Recipe, Summer Fridays, Laneige, Paula's Choice, Clinique,
   Kiehl's, Tatcha, Sunday Riley). Re-use the verified facts of the held V2 item for that day where it fits.
2. Capture each product: `/srv/folio/pw-venv/bin/python /srv/folio/kit/lib/capture.py --slug <brand>-<product> --url <page>
   --retailer <name> [--claims-text "..."] [--packshot-url <img on that page>]`. Use Bluemercury, Dermstore, Ulta, or the
   brand site (Sephora/Macy's/CVS/Walgreens deny; Target/Walmart challenge: never bypass). Add price/size/price_source/
   price_checked to meta.json. Check the cut-out on a dark background: set meta `cut: grabcut` for white-on-white packs,
   and `alpha_cut: 200` for PNGs with a baked-in shadow. No promo tiles, film tie-ins, celebrity photos, or reseller watermarks.
3. Write `/srv/folio/work/v3/<key>.json` (copy a sample: v3_lamer_nivea A, v3_bader_receipt B, v3_protini_ordinary C,
   v3_hypoallergenic D). Keep it to 40-50 words, both brands in the first sentence, and a question at the end.
4. `cd /srv/folio/app && ../venv/bin/python -m folio.v3 make <key> --day YYYY-MM-DD`. Below 9/10: apply the reviewer's
   fixes and run it again (re-renders reuse the narration).
5. After the go/no-go: `python -m folio.v3 release <key>`, then `/resume` once the nearest days are released.

# Formula Folio living plan
_Last updated: Thu Dec 24 2026 (autopilot). Steering: directives/2026-12-21-review.md (covers Dec 22-28) + the V3 standard._

## Dec 24 (Thu): Jan 1 + Jan 2 built (14/14 r1, 13/14 r2, claim hooks); buffer Dec 24-Jan 2 (10 days); Weekly Edit #4 drafted
- **Data (6 AM, stats then scorecard):** retinol E4 **final at 48 h: TikTok 182 / 18%**, IG 37 / 22% (77% swipe-away). That misses the 35% trigger, so there's **no 3rd tier/elevator entry**. La Prairie G (Dec 23, ~18 h): TikTok 70 / **7.5%** (our lowest), IG 0 views at ~12 h, YT 1. A single-product "front vs back" with no drugstore foil looks like a weak opener. G gets at most 1 more try, and only with an icon-vs-drugstore pair. C4 label barcode (Dec 19): TikTok 248 / 20%, IG 143 / 3 saves. La Mer pt 2: TikTok **2,887** / 30%. Followers: **TikTok 10 (+1), IG 5 (+1)**, YouTube 0. No new comments (the TikTok replies job still hits 429s; La Mer pt 2 shows 4 comments vs 3 captured).
- **YouTube fix:** the Dec 22 retinol E4 YouTube upload failed on Upload-Post's shared quota with no auto-retry ("send again"). I re-sent it YouTube-only at ~6:10 AM: https://www.youtube.com/watch?v=7Iw_y5em4yI (slot posted_at kept on Dec 22 so today's YouTube cap stays free). Check `upload.status` of every YouTube slot each morning: some quota failures retry, some don't.
- **Today:** EL ANR Eye Lift + Sculpt $88 / 0.5 oz (Ulta list price; $83.60 is Replenish & Save, not used) vs Naturium Multi-Peptide Eye $16 (naturium.com .js). Both in stock. OK to post 12:15 (TikTok + YT), IG 6:30 PM.
- **Page check Dec 25-31 (research fork):** every price and stock status matches the specs. **Lala Retro is in stock**: a real add-to-bag on drunkelephant.com worked and the cart event said IN_STOCK; the JSON-LD flag is stale. Re-check Dec 28 morning anyway. medicube pads show a $24 sale; the spec uses the $31 regular price.
- **Jan 1: `v3_lamer_olay_water`**, new variant **A6 "water line"** (dark sea, water-line motif). Crème de la Mer $390 / 2 oz (Bluemercury page; its .js now shows a bot check) vs Olay Regenerist Micro-Sculpting $36.65 / 1.7 oz (olay.com): 9x per oz. Water is line 25 of 43 on La Mer's list (Bluemercury copy; lamer.com blocks headless) and line 1 of 30 on Olay's (niacinamide 5, peptides 9-11). On-screen caveat: "List order isn't amount." **14/14 r1.** Re-check both Jan 1.
- **Jan 2: `v3_collagen_gauge`**, new variant **D3 "depth gauge"** (dark). Biodance Bio-Collagen Real Deep Mask $19 / 4 masks vs Medicube Collagen Night Wrapping Mask $24 / 75 ml (brand sites). Collagen extract sits at line 24 of 34 and line 25 of 26; niacinamide at 4 and 5 on both. Per-pack prices only, since the units differ. **13/14 r2** (missed only #2: the first words aren't a brand). Replaces the held `v3_collagen_hunt` (marked skipped). Re-check both Jan 2. Medicube also appears Dec 29 (Hype Check, different product).
- **Hook tally Dec 29-Jan 2:** 5 of 5 claim opens (the directive needs >= 4 of 6). Score claim vs question at 48 h in weekly.md (Sun Dec 27).
- **Next builds (Fri-Sat): Jan 3 and Jan 4.** No D after Jan 2. Candidates (research Dec 24):
  1. Kiehl's 1cc CollaShot $55 (Ulta; check the $78 old price on kiehls.com, which showed Cloudflare today) vs a collagen-stick foil. Medicube's PDRN balm ($21.90) fits the collagen-stick trend, but Medicube already airs Dec 29 + Jan 2, so prefer another brand.
  2. Drunk Elephant B-Goldi Drops vs The Ordinary or e.l.f. glow drops.
  3. SKIN1004 Centella Ampoule vs a luxury centella serum (bold experiment).
  - This week's format experiment is done (A6 + D3). Sunday Dec 27: weekly.md + checklist re-check.
- **Weekly Edit #4** drafted: status/weekly-edit-2026-12-28.md (lead: retinol price elevator; Folio Card: January moisturizer per-ml cheat sheet; prices checked Dec 24). The needs-marcus ask list is updated (#3, then #4).
- **Trend radar Dec 24 (thin):**
  - Korean skincare tops the TikTok Shop trackers (Medicube holds 6 of the top 20).
  - Collagen balm sticks are the viral format; barrier-first 3-step routines persist.
  - Launches: Kiehl's 1cc CollaShot ($55 at Ulta), Kiehl's Ultra Facial Glow "Lacto-Creatine" serum, MERIT Great Skin Rich (Jan 4).
  - Regulatory: nothing new in December.

## Dec 23 (Wed): Dec 30 + Dec 31 built (14/14 each, claim hooks); buffer Dec 23-31 (9 days)
- **Data (6 AM, stats then scorecard):** retinol E4 (Dec 22, ~18 h): TikTok 125 / **15%**, IG 31 / 27% (64% swipe-away), so the 35% tier-family trigger looks out of reach; final score Thu Dec 24. rhode C5 (Dec 21, 48 h): TikTok 75 / 15%, IG 13, YT 13: under the 20% keep bar (1st try). C4 label barcode (Dec 19) TikTok 246 / 20%, IG 143 / 3 saves. La Mer pt 2 TikTok 2,842. Older bests by % viewed: vitamin C tier (Dec 7) 52%, Bader receipt (Dec 4) 46% (both small samples). No new comments; nothing to reply to (the replies job keeps hitting TikTok 429s).
- **Today:** La Prairie Skin Caviar (G) posts 12:15 (TikTok + YT), IG 6:30 PM. **$610 / 50 ml re-checked** on laprairie.com (.js via browser), in stock. OK to post.
- **Dec 30: `v3_bader_vanicream_guess`**, new variant **F2 "The Lineup"** (Price Guess pt 2): Bader Rich Cream $315 / 50 ml vs Vanicream Daily Facial $18.99 / 89 ml (Ulta), 29.5x per ml; 0 vs 5 ceramides, 2 vs 0 peptides; 36 vs 19 lines. 14/14 r2. Re-check both Dec 30.
- **Dec 31: `v3_sturm_hydroboost`**, new variant **C7 "index card"** (C4 pt 2): Sturm Hyaluronic Serum $325 / 1 oz (8 lines) vs Neutrogena Hydro Boost serum $29.99 / 1 oz (27 lines, Ulta INCI copy), 4 of 8 shared, 10.8x. 14/14 r2. Re-check Dec 31.
- **Hook tally Dec 29-Jan 3:** Dec 29 claim, Dec 30 claim, Dec 31 claim. Need >= 1 more claim of Jan 1-3.
- **Page check Dec 24-29:** all prices match the specs. **Lala Retro: drunkelephant.com JSON-LD says OutOfStock** while Add to Bag is enabled: re-check stock Dec 27-28; if truly out, hold Dec 28 (skip > post an unbuyable price).
- **Next builds (Thu-Fri): Jan 1, Jan 2.** No back-to-back layout after C (Dec 31). Candidates (research Dec 23): (1) La Mer Crème $390 / 2 oz (Bluemercury) vs Olay Regenerist Micro-Sculpting $36.65 (olay.com .js), January anti-aging reset, lane >= 5x, La Mer is our breakout brand; verify the peptide claim on both first-party lists before any hook. (2) Kiehl's Ultra Facial $39 (Ulta) vs a short drugstore list (not Vanicream Daily Facial, used Dec 30; the Vanicream Moisturizing Cream is a different asset but same brand, so prefer another). (3) Revive held `v3_collagen_hunt` (Biodance $19) after a 13/14 re-review with a claim opener. (4) SKIN1004 sun serum (TikTok Shop No. 6) as a bold experiment, no SPF efficacy claims. Clé de Peau unsourceable (US page 410).
- **Thu Dec 24:** draft Weekly Edit #4 (status/weekly-edit-2026-12-28.md) for Mon Dec 28 11:00 (Marcus paste); score retinol E4 at 48 h; re-read IG 6:30 PM results (now permanent).
- **Trend radar (thin again):** barrier-first / 3-step / January reset lead; Medicube pads still the top seller; SKIN1004 Hyalu-Cica sun serum + Biodance masks in the week-of-Dec-15 TikTok Shop list (aggregator data). No MoCRA/FDA/FTC news in December.

## Dec 22 (Tue): gate 13/14 live; Lala + Magic Cream fixed; layout I built for Dec 29; buffer Dec 22-29
- **Steering:** directives/2026-12-21-review.md (covers Dec 22-28). Gate = 13/14 with #6/#7/#10/#11/#12/#13/#14. #7 is machine-measured by `kit/lib/sizeaudit.py` (glyph = capital-H ink px; floor 64, about a 92 px font; captions need `cap_size` >= ~108; use 112). review.py runs the audit itself; no audit means #7 scores 0.
- **Data (6 AM):** retinol E4 airs today. A3 is **dropped** (SK-II 15% at 48 h, 2nd try under the bar). C5 rhode set 12% at 18 h (1st try). E3 is dropped (directive). Keep: B4, B5, C4, F (19%, watch).
- **Hooks:** the Dec 22-29 posts' titles and first caption lines are bold claims (`hook_type: claim` in the specs). Dec 29-Jan 3 builds need >= 4 of 6 claim opens in >= 96 px. Weekly.md compares TikTok % viewed at 48 h by hook type.
- **Dec 29: `v3_hype_check`**, layout I (63.9 s, `long_format: true`; QA allows 55-66 s). Facts: medicube pads $31 (lactic No. 4, salicylic No. 9 of 47; "zero pore" is a promise, not an ingredient); Anua PDRN $30 / 30 ml (sodium DNA No. 21 of 34); rhode peptide lip $20 / 10 ml (palmitoyl tripeptide-1 No. 17 of 27); INKEY Ectoin $17 / 30 ml (ectoin No. 5 of 40, ceramides NP/AP/EOP 30/32/40); AESTURA Atobarrier365 $32 / 80 ml (no INCI named ceramide; pseudo-ceramides at No. 11/14). **Re-check all 5 prices on Dec 29** (INKEY .js said $16 vs $17 shown). Score at 48 h against the 20 s median.
- **Next builds:** Dec 30 = **Price Guess pt 2** (F family, new composition): Augustinus Bader The Rich Cream $315 / 50 ml (augustinusbader.com, 36 lines, no ceramide, palmitoyl tripeptide-8 last) vs a drugstore cream that is **not CeraVe** (CeraVe airs Dec 25/26/28; 14-day rule), e.g. Vanicream, Aveeno, La Roche-Posay Toleriane. Dec 31 = C4 label-barcode pt 2 (needs a luxury product with a very short first-party INCI; none found yet). Both open on a bold claim. Aldi Lacura dupe: **dropped** (UK only, no US INCI/price).
- **Score Thu Dec 24:** retinol E4 at 48 h. If TikTok % viewed >= 35%, the tier/elevator family gets a 3rd entry by Jan 3.
- **YouTube check (§6):** no Data API credentials on the server. Via oEmbed/RSS, all uploads are public, vertical, 21-25 s, with no duplicates. upload.py sends public + madeForKids=false. The channel-level "made for kids" setting is unread (needs-marcus). Upload-Post's shared quota is now failing at 12:15 too, so uploads land at ~2-3 AM CT.
- **Funnel:** needs-marcus has the 2-minute ask list at the top. Weekly Edit #3 is paste-ready. **Draft #4 Thu Dec 24** for Mon Dec 28.
- **Trend radar (thin, no dated December list):** barrier-first 3-step, January reset, Medicube pads still the top seller, azelaic/PDRN/exosome 2027 forecasts, "GLP-1 skincare" as repackaging (fits a label check). MoCRA: nothing new.

## Dec 21 (Mon): Dec 27 + Dec 28 built (12/12 each), buffer Dec 21-28
- **Data (6 AM scorecard):** La Mer vs Nivea pt 2 TikTok **2,624** / 30%. C4 label barcode (Dec 19, `v3_b5_label`) TikTok 228 / 21%, IG 143. SK-II A3 (Dec 20, ~18 h): TikTok 75 / 15%, IG 110, YouTube 1. Marula B5 TikTok 94 / 20%. Followers TikTok 9, IG 4, YouTube 0. No new comments.
- **Variant keep/drop (TikTok % viewed at 48 h, keep >= 20%):** B4 25% keep; B5 (marula) 20% keep; C4 21% keep; F 19% (watch, 1st miss); E3 13% (1 try < 15%); A3 15% at 18 h, final score Tue.
- **Dec 27: `v3_magiccream_elf`, new variant B6 "label receipt"** (dark thermal receipt). CT Magic Cream $105 / 50 ml (charlottetilbury.com, now loads headless) vs e.l.f. Holy Hydration $13 / 50 g (elfcosmetics.com). Lists of 47 vs 35, ectoin at No. 24 on CT and none on e.l.f.; niacinamide at No. 7 + peptides at 17-18 on e.l.f. and none on CT; 10 names match. Units differ (ml vs g), so jar prices only. 12/12 r2. Re-check prices on Dec 27.
- **Dec 28: `v3_lala_cerave`, new variant C6 "ceramide ladder"** (cream cold open, vertical INCI ladders). DE Lala Retro $68 / 50 ml (drunkelephant.com) vs CeraVe Moisturizing Cream $19.99 / 16 oz (Ulta list price; INCI from cerave.com). Ceramides AP/EOP/NP at DE lines 19/20/22 and NP/AP/EOP at CeraVe 9/10/11; 16 of CeraVe's 24 lines appear on both; DE adds 5 African oils (12-16), CeraVe adds petrolatum (7). 12/12 r3. Re-check prices on Dec 28.
- **Next builds (Dec 22-23): Dec 29 and Dec 30.** January-reset lane continues (barrier-first, 3-step). No back-to-back layout after C (Dec 28). Candidates: Kiehl's Ultra Facial vs Vanicream; Augustinus Bader Rich Cream vs CeraVe (new composition); Medicube Zero Pore Pads part 2; a "3-step reset: what $30 vs $300 buys" E/H-family stack. NIVEA has no checkable price source (Target/Walmart challenge, Ulta doesn't stock it).
- **Weekly Edit #3** is due in beehiiv today 11:00 (Marcus paste). Weekly Edit #4 draft is due Thu Dec 24 (lead: best of Dec 21-24).
- **Trend radar Dec 21 (thin):** no dated December list again. Barrier-first, 3-step, ceramide/lipid repair, and longevity language lead the 2026 roundups; Medicube pads remain Amazon's top seller. MoCRA: nothing after the Oct 22 recall guidance.
- **Price check today (Dec 21 Short, rhode winter set C5):** set $86; littles $22/$18/$20/$20/$22; bigs $38/$30/$30/$32/$36 (rhodeskin.com .js, all available). OK to post.

## Dec 20 (Sun): Dec 25 + Dec 26 built (12/12 each), buffer Dec 20-26; checklist raised; Dec 19 cycle incomplete
- **Dec 19 cycle was cut short:** it measured, checked prices and posted normally (the B5 Short went out on all 3 platforms), but its Dec 25 build ran as a background fork and was killed when the session ended, so there was no log/plan entry and no Dec 25 Short. **Rule: run builds as foreground agents in the cron session.**
- **Data (6 AM, scorecard of Dec 19 21:01):** B5 label (Dec 19): TikTok 118 / 16% viewed at ~9 h, **Instagram 64 views, 62% avg viewed, 3 saves** (best IG retention yet). Marula (Dec 18): TikTok 92 / **21%**, 2 follows. Shade ladder: TikTok 93 / 13%. Azelaic: TikTok 223 / 18%, Instagram 132, YouTube 40. La Mer pt 3: TikTok 238 / 25%. La Mer vs Nivea pt 2: TikTok **2,499** / 30%. **Followers: TikTok 9 (+2), Instagram 3 (+2), YouTube 0.** No new viewer comments since Dec 11.
- **Variant keep/drop (directive 2026-12-14 §4, TikTok % viewed at 48 h, keep >= 20%, drop after 3 tries < 15%):** B4 25% keep; B5 21% keep; F 18% (watch); C4 16% at ~9 h (prelim); E3 13% (1 try < 15%); A3 airs today.
- **Dec 25 (Christmas) built: `v3_tatcha_cerave`, new layout H "Gift Tag"** (this week's format experiment): Tatcha Dewy Skin $74 / 1.7 oz lists gold (No. 26 of 47) and no ceramide; CeraVe PM $19.99 / 3 oz lists 3 ceramides (Nos. 7-9); 6.5x per oz. **12/12 on round 2.**
- **Dec 26 built: `v3_eighthour_vaseline` (actually EL Advanced Night Repair $135 vs CeraVe Super Boost $29.99, both 1.7 oz)**, new variant A5 "line two": 43-line lists, only 8 names shared, line 2 ferment vs niacinamide; 4.5x per oz. **12/12 on round 3.** Eight Hour vs Vaseline dropped (out of stock on elizabetharden.com, no Drug Facts %, vaseline.com 403s).
- **Sunday checklist raise:** every review this week was 12/12, so #7 goes to **72 px** and #11 needs the stake on screen in the **0.3 s frame** (swipe-away is our bottleneck: IG 62-73%, TikTok 13-25% viewed).
- **Next builds (Dec 21-22): Dec 27 and Dec 28.** Week of Dec 28 = "January reset" (barrier-first, 3-step routines). Lane candidates (verify first-party INCI + price on build day): Dr. Jart+ Cicapair vs a drugstore centella; Augustinus Bader The Rich Cream vs CeraVe Moisturizing Cream (the Bader receipt aired Dec 4, so new composition + new photos); Charlotte Tilbury Magic Cream vs Nivea Creme; Kiehl's Ultra Facial vs Vanicream (Kiehl's needs a first-party INCI). Free variants after Dec 26: A1 (Dec 22+), B1-B3, C1-C2, D1-D2 (check the ledger); H blocks until Jan 8, A5 until Jan 9.
- **Trend radar Dec 20 (thin):** still no dated December list. 2027 forecasts (Dr Rachel Ho, reviewed to Dec 3): PDRN keeps expanding; azelaic acid search +87% US (OpenRush estimate), niacinamide, salicylic; "skin longevity" claims; Cosmetics Business: extracellular vesicles beyond exosomes (migrasomes). Barrier-first 3-step routines for winter (New Engen); glass-skin claim skepticism (a 2026 congress study: almost all viral glass-skin videos misleading) fits our label-check angle. MoCRA: nothing after the Oct 22 final recall guidance.
- **Price check today (Dec 20 Short, SK-II vs COSRX A3):** SK-II Facial Treatment Essence 2.5 oz **$99** regular on sk-ii.com (a 15%-off promo shows $84.15; not used, the description says regular price); COSRX Galactomyces 95 **$24** (cosrx.com .js, in stock). Matches the Short. OK to post (TikTok + YouTube 12:15, Instagram 6:30 PM).

## Dec 18: timing call made (YT 12:15, IG 6:30 PM); rhode set passed 12/12 for Dec 21; buffer Dec 18-24
- **Data (6 AM):** La Mer vs Nivea pt 2 (TikTok) **2,277**, 29% viewed. Azelaic F at ~42 h: TikTok 195 / **18%** viewed (under the 20% keep bar: 1st F miss, not yet under 15%), Instagram 131, YouTube 23. Shade ladder E3 (Dec 17): TikTok 92 / 13%, Instagram 25, YouTube posted 2:18 AM after a quota failure. Followers: TikTok 7, Instagram 1, YouTube 0. No new comments.
- **Timing-test call:** Instagram 24 h views at 6:30 PM (Dec 14-17 posts): 5, 131, 25 -> median 25 vs ~6 at 12:15 last week, so IG passes the >= 2x bar and **stays at 6:30 PM through Dec 24** (re-read then). YouTube: 0-15 views and two upload-quota failures at 6:30 PM -> **back to 12:15** from today. Config `post.platform_times: {instagram: 18:30}`, until 2026-12-24; all queued Shorts repacked.
- **Dec 21: `v3_rhode_winterset` (C5 "little vs big") 12/12**, released. Prices + stock re-checked today on rhodeskin.com .js: set $86; littles $22/$18/$20/$20/$22 = $102; bigs $38/$30/$30/$32/$36. Fix that passed: every label and pill raised to >= 92 px nominal (reviewer reads ~15-25% low), cold/end pills shortened so they don't clip, fairness caveat on 2 lines ("BIG SIZES COST / $166 UP FRONT"), CTA only on the end card. Reviewer polish ideas, not applied: move the "= $x" stamps off the size pills, price badges off the big-size photos, a labeled-mini push-in at ~1.2 s, a different scale for the big-size grid vs the minis grid.
- **Tool:** `tools-tmp/sizeaudit.py <key> [min]` renders every 0.25 s and lists text() calls under min px (pills/stamps excluded). Run it at 96 before any reviewer round.
- **Next build (Sat Dec 19): Dec 25.** Christmas Day: keep it light and save-worthy. Candidates: a rhode "everything" follow-up is too soon (14-day asset rule); Medicube Zero Pore Pads (Amazon's fastest-selling skincare of 2026 per ITV) vs a drugstore pad, if a clean label fact exists; or an E-variant "what $25 buys" stocking-stuffer ladder. Verify first-party INCI + price on build day.
- **Trend radar Dec 18 (thin):** still no dated mid-December list. Russh's 2026 year-in-beauty (early Dec) names "rhode everything", Korean wrapping masks, underpainting and lymphatic drainage; ITV names Medicube Zero Pore Pads Amazon's fastest seller of 2026. New Engen (Nov): barrier-first 3-step routines and derm fact-checks. MoCRA: nothing after the Oct 22 final recall guidance.
- **Price check today (Dec 18 Short, marula twins B5):** Drunk Elephant Virgin Marula 30 ml **$72.00** one-time (drunkelephant.com; subscribe $61.20 not used); The Ordinary 100% Cold-Pressed Virgin Marula 30 ml **$11.40** (Product-Variation JSON). Matches the Short. OK to post (TikTok + YouTube 12:15, Instagram 6:30 PM).

## Dec 17: La Mer pt 3 scored (no part 4); Dec 21 holiday set HELD (set delisted); Weekly Edit #3 drafted
- **Data (6 AM):** La Mer pt 3 (B4) at 48 h: TikTok **233 views / 26% viewed**, 0 saves; Instagram 5, YouTube 15. **Trigger missed** (500 in 48 h): no part 4; the La Mer series rests, and the lane continues with new icon pairs. Azelaic Price Guess (F, Dec 16): TikTok 130 / **13% viewed** at ~18 h; **Instagram 130 views** (73% swipe-away, 31% viewed), our best Instagram Reel so far; YouTube posted late (see below). La Mer vs Nivea pt 2 **2,210** views (+47). Followers: TikTok 6, **Instagram 1** (first), YouTube 0. No new comments.
- **YouTube upload-limit incident:** azelaic's 6:30 PM YouTube upload hit Upload-Post's shared Google-project daily quota (`youtube_project_daily_upload_limit`, not our channel). Upload-Post retried it automatically at 2:29 AM CT: https://www.youtube.com/watch?v=b18DD7TWVoo . DB slot fixed to posted. If it recurs, the 12:15 time (before the quota fills) is safer for YouTube, which supports tomorrow's revert.
- **Instagram carousel #2** (azelaic) posted OK: https://www.instagram.com/p/DhB7pzeCPrq/
- **Dec 21 holiday set HELD:** summerfridays.com/products/dewy-skin-set is **404** today (delisted/sold out; no retailer listing found). A value check on a set nobody can buy fails the same-day price rule, so its slots are skipped. Replacement being built today: **rhode "the winter skin set" $86** (5 minis, 6.1 oz; the same littles bought singly cost $102; the same ounces at rhode's own big-size rates cost ~$62.10). If it doesn't pass the gate, Dec 21 is skipped. **End of Dec 17: `v3_rhode_winterset` at 11/12, failing only #7 (the "RHODE'S OWN BIG-SIZE PRICES" / "SAME OUNCES, 3 PRICES" subheads, the spine labels and the cover kicker read ~54-60 px). Dec 18 task: lift them to 72-80 px, `make --day 2026-12-21`, release on pass.**
- **Dec 24 (40+ eye-cream slot, directive §5):** being built today (Estée Lauder ANR Eye Lift + Sculpt vs a drugstore eye cream, only with a clean first-party label fact).
- **Timing-test call due tomorrow (Dec 18):** Instagram 24 h views at 6:30 PM: 16, 6, 5, 130 (median ~11); last week at 12:15, median ~6. One outlier (azelaic) and no YouTube lift (4-15 views), so the read is leaning toward a revert to 12:15. Decide tomorrow with the Dec 17 shade-ladder data.
- **Weekly Edit #3** drafted: status/weekly-edit-2026-12-21.md (lead La Mer pt 3, runner-up marula twins, Folio Card = holiday per-ounce cheat sheet from the brands' own sites: rhode set math, Glow Recipe Plum Plump duo $70 vs "was $84" (singles $78), mini vs full per-ml for Dew Drops, Pink Dew and caffeine reset, and La Mer per oz by jar size). Prices re-checked today: La Mer 2 oz $390, Aquaphor 2.8 oz $10.49, DE marula $72, TO marula $11.40. **Needs Marcus/Claude-in-browser to paste + schedule for Mon Dec 21 11:00.**
- **Directive §4 check:** keep F/B5/C4/A3 only if TikTok % viewed >= 20% at 48 h. F (azelaic) is at 13% at ~18 h, so it is likely the first F under 15%. Two more tries under 15% drop it.
- **Trend radar Dec 17 (thin):** still no dated December 2026 trend list. Barrier-first, 3-step winter routines (New Engen, Nov 2026); growing skepticism about viral fads (glass skin claims, skin flooding) fits our label-check angle. Holiday gift sets are heavily discounted against "was" prices (Glow Recipe, Laneige, Summer Fridays at 15-45% off "value"), so set value checks are timely through Dec 24. MoCRA: nothing new after the Oct 22 recall guidance.
- **Price check today (Dec 17 Short, shade ladder E3):** Beauty of Joseon Tinted Mineral Dayscreen SPF 30 **$20** / 40 ml in all 15 shades 15C-59N (beautyofjoseon.com .js); Supergoop! Mineral Mattescreen SPF 40 **$40** / 1.5 fl oz in Sunrise, Golden Hour, Sunset + Untinted (supergoop.com .js). Matches the Short. OK to post (TikTok 12:15, YouTube + Instagram 6:30 PM).

## Dec 16: layout G "Front vs Back" built + released for Dec 23 (12/12); buffer 8 days (Dec 16-23)
- **Data (6 AM):** La Mer pt 3 (Crème de la Mer $390 vs Aquaphor, B4) at ~24 h: TikTok **186 views / 27% viewed**, 0 saves; Instagram 3, YouTube 9 (6:30 PM post). La Mer vs Nivea pt 2 (TikTok) **2,163 views**, 31% viewed, 12 saves, 6 shares, 5 follows (+17 in 24 h: the tail has flattened). PDRN remake TikTok 190 / 22%. Followers: TikTok 6, Instagram 0, YouTube 0. No new comments (reply bot: 0).
- **First Instagram save-card carousel posted OK** (La Mer pt 3, Dec 15 ~6:30 PM): https://www.instagram.com/p/Dg_UtmFCG0r/ . Upload-Post `upload_photos` works; every queued Short gets one automatically.
- **Reading:** La Mer pt 3 is tracking well under the 500-views/48 h trigger (186 at 24 h, but 27% viewed, close to pt 2's 31%). Final score Thu Dec 17 ~6:05 AM. If it misses, part 4 isn't due; the lane continues with new icon pairs.
- **Dec 23 built (directive §4, the week's format experiment): `v3_lp_caviar_back`, new layout G "Front vs Back"** (G1, dark). La Prairie Skin Caviar Luxe Cream, **$610 / 50 ml** (laprairie.com Shopify JSON, regular; 30 ml $385, 100 ml $1,100). Front: the jar says "Skin Caviar"; La Prairie's page says, verbatim, "Provides a visible lifting effect." Red X + "A LABEL CAN'T SHOW A LIFT": that only means an ingredient list can't show an effect (no efficacy verdict). Back: La Prairie's own 84-entry ingredient list as a barcode; **Caviar Extract = No. 19**. The turn: "18 COME BEFORE THE CAVIAR" (water 1, glycerin 2, shea butter 6, sweet almond oil 12). Per ml $12.83 / **$12.20** / $11.00. Save card: FRONT quote vs BACK line, "List order isn't amount.", Weekly Edit line. Description cites FDA's labeling guide (descending order down to 1%, then any order). **12/12 on round 3** (r1 11/12: #7 sizes; r2 10/12: #7 captions + #10 end-card crowding). Re-check $610 on Dec 23 morning.
  - Reviewer polish ideas, not applied (pass kept): a harder cut at ~5 s (quote close-up); stop the No. 19 marker line above the "CAVIAR EXTRACT" headline; keep "SWITZERLAND" clear of the caption in the 1-2 s close-up; a bigger jar in the 8-12 s barcode scenes.
  - G stays alive only if TikTok % viewed >= 20% at 48 h (directive §4); drop after 3 tries under 15%. Next G candidates: Guerlain Abeille Royale (honey/royal jelly line), Lancôme Absolue (rose), StriVectin/Olay "collagen" names vs their peptide line.
- **Kit:** spec `cap_size` (burned caption font, default 80); G uses 90 because the reviewer read 80 px captions as under 64 px.
- **Dec 24 slot (build tomorrow, Dec 17):** the 40+ eye-cream slot (directive §5). Lead candidate: Estée Lauder Advanced Night Repair Eye Lift + Sculpt ($85, named the "best firming eye cream" in 2026 roundups) vs a drugstore eye cream with a checkable shared fact (CeraVe Eye Repair, Olay, Neutrogena Rapid Wrinkle Repair Eye): verify first-party INCI + price that day; drop the pair if there's no clean label fact. Also tomorrow: **Weekly Edit #3 draft** (lead La Mer pt 3 + the marula twins; Folio Card = holiday gift per-oz cheat sheet) and the La Mer pt 3 48 h score.
- **Trend radar Dec 16 (thin):** still no dated December 2026 trend list. Directional: ectoin ranks as the top skincare hashtag of 2026 (Cosmetify TikTok Beauty Index); barrier repair, skinimalism, skin cycling and glass skin keep recurring. 2026 eye-cream roundups (Fortune, NewBeauty awards) name EL ANR Eye Lift + Sculpt the best firming/luxury eye cream ($85), which supports the Dec 24 pick. MoCRA: nothing after the Oct 22 final recall guidance (fragrance-allergen rule unconfirmed, GMP long-term, talc testing re-proposal pending).
- **Price check today (Dec 16 Short, azelaic Price Guess):** Paula's Choice 10% Azelaic Acid Booster **$42.00** / 30 ml (paulaschoice.com + Dermstore list; the 12DAYS / WINTER sale prices are not used); The Ordinary Azelaic Acid Suspension 10% **$12.20** / 30 ml (Product-Variation JSON, no list price). Matches the Short. OK to post (TikTok 12:15, YouTube + Instagram 6:30 PM, timing test).

## Dec 15: La Mer pt 3 recovered (missed Dec 14); retinol tier list (vitamin C pt 2) built for Dec 22; gate raised to 12 items
- **Incident:** La Mer pt 3 did **not** post on Dec 14. The bot process (started Dec 12 06:04) predated the 06:36 safety fix, so at 12:15 it flagged "healing" inside the Ulta/Aquaphor source URLs and held the Short. Fix: bot restarted with current code; every queued Short re-checked against the live final-text check (all clean); La Mer pt 3 re-released for **today**; the holiday set moved from Dec 15 to **Mon Dec 21** (still pre-Christmas). The old overdue TikTok slot fired on restart, so La Mer pt 3 went to TikTok at **~6:05 AM** (https://www.tiktok.com/@theformulafolio/video/7719499959619423501); YouTube + Instagram at 6:30 PM. **Rule from now on: restart folio-bot after every app commit.**
- **Data (6 AM):** La Mer vs Nivea pt 2 (TikTok) **2,146 views**, 31% viewed, 6 shares, 12 saves, 5 follows (+55 in 24 h). PDRN remake (Dec 13): TikTok 182 / 22% viewed, Instagram 17 (81% swipe-away), YouTube 4. Long video 2 (Dec 14 11:00): 0 views at 19 h. Followers: TikTok 6, Instagram 0, YouTube 0. No new comments (reply bot: 0).
- **La Mer pt 3 scoring moves to Thu Dec 17 ~6:05 AM** (48 h after the TikTok post). Trigger (directive §3): 500+ TikTok views in 48 h -> part 4 (La Mer Soft Cream or The Concentrate vs Vaseline/CeraVe, new photo + composition) by Dec 21-22.
- **Dec 22 built (directive §3, vitamin C tier list part 2):** `v3_retinol_elevator`, new variant **E4 "price elevator"** (dark; one rail per product, card height = price, label stamp per card; label close-up of the SkinCeuticals tube's own "WITH 1.0% PURE RETINOL"; mid-video turn "10× PER ML" at ~13.9 s in 300/110 px; per-ml columns; save card with the Weekly Edit line; 0.5 s loop). All 30 ml / 1 fl oz, regular prices checked today:
  - SkinCeuticals Retinol 1.0 **$102** (Bluemercury JSON; Dermstore $102), page "1% pure retinol", retinol line 13 of 29, $3.40/ml.
  - Paula's Choice CLINICAL 1% Retinol Treatment **$65** (paulaschoice.com normal price; 12DAYS sale $48.75 not used), retinol line 17 of 52, $2.17/ml.
  - CeraVe Resurfacing Retinol Serum **$21.99** (cerave.com + Ulta), "encapsulated retinol", **no % on its page**, retinol line 19 of 33, $0.73/ml.
  - The Ordinary Retinol 1% in Squalane **$9.90** (theordinary.com), retinol line 4 of 8, $0.33/ml. **10.3× per ml for the same stated 1%.**
  - Dropped: Drunk Elephant A-Passioni 1% ($76) is **out of stock** on drunkelephant.com and not findable on Bluemercury/Ulta/Dermstore today.
  - **12/12 at the reviewer on round 3** (round 1: reviewer JSON error, and -12.3 LUFS from an inherited `post_gain`; round 2: 9/12, failing #1 (all four brands needed in frame 0), #7 (badges, caveat and newsletter line under 64 px) and #9 (save card still building at 18 s, no multiple on the card)). Released for **Tue Dec 22 12:15** on all platforms. Preview: previews/v3/v3_retinol_elevator.sheet.jpg. **Re-check $102 / $65 / $21.99 / $9.90 on Dec 22 morning**, plus A-Passioni stock for a possible part 3.
  - Reviewer polish ideas, not applied (pass kept): make the 18-20 s end-card change bolder; brighten the waiting cards at 6 s; bigger '1% · 30 ML' stamps at 14 s; name each format (cream / squalane serum / serum) on the save card.
- **Reviewer gate raised (directive §2):** 12 items; #7 (64 px) mandatory; new #12 "mid-video turn" (8-16 s, >= 96 px, reverses/sharpens the stake; a list building doesn't count). Pass = 11/12 with #6, #7, #10, #11, #12. Kit `render/lib/review.py` + app messages. Already-released Shorts Dec 16-21 keep their earlier pass.
- **Preview sheets (directive §1):** contact sheet + mp4 + spec for all 7 Shorts built Dec 9-14 pushed to previews/v3/. From now on each sheet goes up the day it is released.
- **Funnel (directive §7):** TikTok bio link needs 1,000 followers or a verified Business Account (TikTok help center) -> needs-marcus (optional business switch + a 10-second pinned comment). Weekly Edit link is now **line 2** of every YouTube/Instagram description (config `brand.newsletter_line2`, live on the bot since 06:19). Save cards get "Full cheat sheet: The Weekly Edit (free)" (kit helper `cta_line`, first use E4 on Dec 22; add it to every new layout).
- **Instagram carousel (directive §6):** Upload-Post supports image carousels (`POST /api/upload_photos`, several `photos[]` = one carousel). Built: after a V3 Short's Reel posts on Instagram, its cover, label fact and save card post as a 3-slide 4:5 carousel the same day (config `post.ig_carousel`; spec `carousel` times set for every queued Short). First one: La Mer pt 3, today ~6:30 PM. Check it tomorrow.
- **Week plan (Dec 16-24):** Dec 16 azelaic Price Guess (F) · Dec 17 shade ladder (E3) · Dec 18 marula twins (B5) + **timing-test call** (revert YT/IG to 12:15 unless Dec 14-17 24 h medians are >= 2x last week's) · Dec 19 B5 label barcode (C4) · Dec 20 SK-II vs COSRX (A3) · Dec 21 holiday set (C3) · **Dec 22 retinol elevator (E4)** · **Dec 23 layout G "Front vs Back"** (build Dec 16-17: one luxury anti-aging "firming/lifting" front claim read against its own INCI; verbatim first-party claim text; no efficacy verdict) · **Dec 24 40+ eye-cream slot** ("$X vs $Y eye cream: what's in the 'anti-aging' one?"), or a lane pair (Elizabeth Arden Eight Hour vs Vaseline, Estee Lauder ANR vs CeraVe Skin Renewing Super Boost if >= 4.5x with a checkable shared fact). Weekly Edit #3 draft Thu Dec 17 (lead La Mer pt 3 + marula twins; Folio Card = holiday gift per-oz cheat sheet).
- **Trend radar Dec 15 (thin again):** no dated December 2026 bestseller/trend lists found. WWD (holiday 2026): Medicube among TikTok Shop's top-10 Black Friday beauty brands. Nov 18 2026 coverage names PDRN, snail mucin, hypochlorous acid, azelaic acid, glass skin. Regulatory: FTC's $100M proposed Shein settlement (Nov 24, first case under the reviews rule's review-suppression part); FDA final sunlamp rule (Dec 14, warning labels, no under-18 ban); MoCRA nothing new after the Oct 22 recall guidance; bemotrizinol final since Jun 10. Retinol/eye cream: no fresh viral signal; Beauty of Joseon Revive Eye Serum is named a top retinol eye pick in a 2026 roundup (candidate for the 40+ eye slot vs a luxury eye cream).
- **Price check today (Dec 15 Short, La Mer pt 3):** Crème de la Mer 2 oz **$390** (Bluemercury JSON, no compare-at), Aquaphor Healing Ointment 2.8 oz **$10.49** (Ulta list; Replenish & Save $9.97 not used). Matches the Short. OK to post.

## Dec 14: SK-II vs COSRX (icon pair 3) built for Dec 20; buffer 7 days
- **Data (6 AM):** La Mer vs Nivea pt 2 (TikTok) **2,091 views**, 31% viewed, 12 saves, 5 shares, 5 follows (+52 in 24 h). PDRN remake (Dec 13): TikTok 157 views / 22% viewed (already above the old V2 PDRN's 104 / 16%); 6:30 PM test: Instagram 6 views (83% swipe-away), YouTube 4. Lip ladder: TikTok 115 / 9%, Instagram 16, YouTube 4. Followers: TikTok 6, Instagram 0, YouTube 0. One new viewer comment on La Mer pt 2 (TikTok, "add some algae extract to Nivea"), answered by the reply bot.
- **Reading:** the PDRN remake (Rejuran vs Medicube, ~2.5x gap) sits in the mid-gap band like the other non-lane posts. Today La Mer pt 3 (Aquaphor, 52x) is the lane test: score it at 48 h (Wed Dec 16 12:15): 500+ TikTok views means part 4 is due within 72 h (needs a new La Mer photo or a new La Mer SKU; 14-day asset rule).
- **Scorecard fix (app, local):** the "Part 2 due" line had flagged the PDRN Reel off **0 Instagram views** (0% skip read as "beat"). A post is now judged only after 20 views. The directive's series trigger (500+ TikTok views in 48 h, or 30%+ viewed with 3+ saves) is applied by hand in this file.
- **Dec 20 built (directive §1, icon pair 3 of 3):** `v3_skii_cosrx`, new variant **A3 "No. 1 match"** (this week's format experiment). SK-II Facial Treatment Essence **$99 / 2.5 oz** (sk-ii.com Shopify JSON + Dermstore $99.00, regular) vs COSRX Galactomyces 95 Tone Balancing Essence **$24 / 3.38 fl oz (100 ml)** (cosrx.com, regular). Both brand pages' full ingredient lists open with galactomyces ferment filtrate (SK-II: 7 lines, "PITERA"; COSRX: 12 lines, niacinamide No. 2; butylene glycol on both). SK-II says "more than 90% PITERA"; COSRX says "95% Galactomyces Ferment Filtrate" (both shown as "SAYS", brand-stated). **$39.60 vs $7.10 per oz = 5.6x** (the biggest SK-II, 11 oz $325, is $29.55/oz = 4.2x: in the description for fairness). Caveat on screen: "Brand-stated %. Ferments and processing can differ." **10/11 on round 1**. Re-check $99 / $24 on Dec 20 morning.
- **Why this pair:** two names strangers know by the bottle, a gap of 5x or more, and a checkable label fact (same line 1 plus each brand's own % claim). The alternatives didn't clear it: Drunk Elephant vs The Ordinary already airs Dec 18 (marula); Charlotte Tilbury still serves no price or ingredient list headless; Estee Lauder ANR has no drugstore icon with the same lead ingredient.
- **Next:** Dec 21+ (E1 frees Dec 21, A1 Dec 22). Directive 2026-12-11 ends Dec 18; Marcus's "Dec 14 review" may arrive as a new directive. Candidates for the lane: Tatcha / Charlotte Tilbury vs CeraVe (needs a first-party ingredient list), Elizabeth Arden Eight Hour vs Vaseline (Drug Facts petrolatum %), Kiehl's Ultra Facial vs CeraVe (18x per oz, but a weak label fact). The collagen hunt (B3, parked) still needs a slot.
- **Trend radar Dec 14:** again no dated December 2026 trend or regulatory source. The most recent items: New Engen (Nov 6), with barrier-first routines, 3-step routines, glass skin and dermatologist explainers; TikTok Shop skincare $844M over 12 months (+123%); EADV 2026: 95% of glass-skin videos misleading. MoCRA: nothing after the Oct 22 final recall guidance (talc/asbestos rule re-proposal pending; fragrance-allergen rule unconfirmed; GMP long-term). K-beauty (COSRX, Medicube, Anua) is still the TikTok Shop engine, which supports the Dec 20 pick.
- **Price check today (Dec 14 Short, La Mer pt 3):** Crème de la Mer 2 oz **$390** (Bluemercury product JSON, no compare-at; 1 oz $200), Aquaphor Healing Ointment 2.8 oz **$10.49** list (Ulta; Replenish & Save $9.97 not used). Matches the Short. OK to post. Long video 2 airs 11:00 (approved Dec 4; the channel's first comment is added automatically, pinning is Marcus's 10-second item in needs-marcus).

## Dec 13: SkinCeuticals vs The Ordinary (icon pair 2) built for Dec 19; buffer 7 days; Sunday review
- **Data (6 AM):** La Mer vs Nivea pt 2 (TikTok) **2,039 views**, 31% viewed, 5 shares, 12 saves, 5 follows (+53 in 24 h: the tail is flattening). Vitamin C tier list 361 / 56%. Lip ladder (Dec 12, E2): TikTok 106 views / 9% viewed (12:15); **first 6:30 PM test post**: Instagram 16 views / 87% swipe-away / 7% viewed, YouTube 0 views at ~12 h. Zero Pore fine print TikTok 119 / 12%, YouTube 21. Followers: TikTok 6, Instagram 0, YouTube 0. No new viewer comments (reply bot: 0).
- **Reading:** a 3-brand lip ladder at $20-24 (no 5x gap) landed in the same ~105-view / 9% band as the other mid-gap posts. The lane rule holds: only the luxury icon vs drugstore icon (5x+) broke out. Tomorrow (Dec 14) La Mer pt 3 is the lane's real test.
- **Dec 19 built (directive §1, icon pair 2 of 3):** `v3_b5_label`, new variant **C4 "label barcode"**: SkinCeuticals Hydrating B5 Gel **$95 / 30 ml** (Bluemercury Shopify JSON + Dermstore $95.00, regular) vs The Ordinary Hyaluronic Acid 2% + B5 (with Ceramides) **$9.90 / 30 ml** (theordinary.com variation JSON). SkinCeuticals' full list (Bluemercury + Dermstore): aqua/water, phenoxyethanol, calcium pantothenate, sodium hyaluronate, **4 lines**. On The Ordinary's 23-line list (theordinary.com): water No. 1, sodium hyaluronate No. 2, phenoxyethanol No. 22; B5 appears as panthenol No. 9 (a different B5 form, shown amber, not as a match). $3.17 vs $0.33 per ml = **9.6x**. On-screen caveat: "A label lists what's in it, not how much." **11/11 on round 2** (round 1 10/11: #6, the opener held from 1.0 to 2.0 s). Released for Sat Dec 19 12:15 (the timing test ends Dec 18, so all platforms post at 12:15). Re-check $95 / $9.90 that morning.
- **Next:** Dec 20 = icon pair 3 (D1 frees). Candidates to verify first-party on build day: Drunk Elephant Framboos $90 vs The Ordinary Glycolic 7% (water first, glycolic second on both?), Tatcha Dewy Skin Cream vs a drugstore cream (check full INCI), Charlotte Tilbury Magic Cream vs CeraVe Moisturizing Cream ($14.99, cerave.com; the CT US product page served no price or INCI to headless today, so try Ulta/Nordstrom or the brand JSON). Score La Mer pt 3 (Dec 14) at 48 h: 500+ TikTok views = part 4 due within 72 h (needs a new La Mer photo before Dec 22).
- **Trend radar Dec 13:** again no dated December 2026 trend or regulatory source. The most recent roundups (Nov 2026) list barrier-first routines, glass-skin lineups, 3-step skinimalism, and ingredient explainers for PDRN, exosomes and ectoin. TikTok Shop top items: Medicube Zero Pore Pads, a vitamin C + glycolic body wash, a PDRN ampoule mask. MoCRA: nothing after the Oct 22 recall guidance (GMP = long-term action; talc and fragrance-allergen rules pending). The PDRN remake airs today, on trend.
- **Price check today (Dec 13 Short, PDRN remake):** Rejuran Turnover Ampoule US$52.00 list (StyleKorean; 10% sale $46.80 not used); Medicube PDRN Pink Peptide Serum $21.00 (Ulta list, no sale). Matches the Short. OK to post.
- **Tomorrow's run:** add the PDRN remake's live URLs to growth.md ("remake live"), so the old V2 PDRN posts can be deleted by hand.

## Dec 12: mid-week directive in motion: La Mer pt 3 on Dec 14, marula receipt on Dec 18, per-platform packaging + timing test live
- **Data (6 AM):** La Mer vs Nivea pt 2 (TikTok) **1,986 views**, 31% viewed, 5 shares, 11 saves, 5 follows (still climbing slowly). Vitamin C tier list 361 / 56%. Zero Pore fine print (Dec 11, D2): TikTok 108 views / 10% viewed / 1 save, Instagram 10 views (90% swipe-away), YouTube 7. Niacinamide X-ray TikTok 112 / 14%. Followers: TikTok 6, Instagram 0, YouTube 0. No new viewer comments (reply bot: 0).
- **Reading:** the D2 fine-print (Paula's Choice vs Medicube) landed in the same ~110-view / 10-14% band as the other Paula's Choice-led mid-gap posts. This supports the directive: the 60% lane is icon vs drugstore icon, a 5x+ gap, and one checkable label fact.
- **Dec 14 swap done (directive §1):** `v3_lamer_aquaphor`, **La Mer pt 3 "label match"** in a new composition **B4** (cream receipt). Crème de la Mer 2 oz **$390** (Bluemercury, regular; 1 oz $200) vs Aquaphor Healing Ointment 2.8 oz jar **$10.49** (Ulta list). Aquaphor's whole label (aquaphorus.com) is 7 ingredients: petrolatum 41% (active), mineral oil, ceresin, lanolin alcohol, panthenol, glycerin, bisabolol. **5 of the 7 are on La Mer's 43-line list** (Bluemercury today): mineral oil No. 2, petrolatum No. 3, glycerin No. 4, lanolin alcohol No. 7, panthenol No. 33. Ceresin and bisabolol aren't. La Mer adds algae extract (No. 1) + 37 more. Per oz **$195.00 vs $3.75 = 52x**. Frame 0 shows both jars, both prices and "SAME BASE?"; the last 0.5 s loops back to frame 0; the end card is a save card (both jars, $/oz, the 5 shared ingredients, the caveat). **11/11 on round 1.** Round 2 (extra polish) scored 10/11 (#7 text size), so round 1's render was kept. New La Mer photo (2 oz jar), so no asset repeats Dec 8. The collagen hunt (B3) is **parked** (held, slots skipped, ledger = preview) for a later expansion slot.
- **Dec 18 built (directive §1, icon pair 1 of 3):** `v3_marula_receipt`, new variant **B5 "twin receipts"** (dark): Drunk Elephant Virgin Marula Luxury Face Oil **$72 / 30 ml** (drunkelephant.com, regular; auto-replenish $64.80 not used) vs The Ordinary 100% Cold-Pressed Virgin Marula Oil **$11.40 / 30 ml** (theordinary.com). **Each brand's own full ingredient list is one line**: "100% Unrefined Sclerocarya Birrea (Marula) Kernel Oil" vs "Sclerocarya Birrea Seed Oil". $2.40 vs $0.38 per ml = **6.3x**. On-screen caveat: "Processing can differ". **11/11 on round 3** (round 1, old B1 layout: 9/11, failing #1 and #10; round 2, B5: 9/11, failing #1 and #7). Re-check $72 / $11.40 on Dec 18 morning.
- **Dropped pair:** SkinCeuticals C E Ferulic vs Timeless. SkinCeuticals' 2026 "new patent-pending formula" adds carnosine, panthenol, HA and dandelion, and Timeless is 20% vitamin C (not 15%), so there is no clean same-% label fact.
- **Per-platform packaging (directive §4), live from today's 12:15 post onward, Dec 12-18 included:** each V3 spec now carries `yt_title` (max 50 chars, both brands + both prices as a question, no #shorts), `yt_desc` (a keyword sentence first, then facts and sources, 2-3 tags), `ig_caption` (keyword line, then a true send prompt, then sources, 3-5 tags), `tt_caption` (search words first, then facts and sources, then #skincare #skintok + 2 brand tags). App: Upload-Post per-platform fields; `folio.v3 repack <key>` re-applies the texts and the timing.
- **Timing test Dec 12-18:** TikTok 12:15 CT; YouTube + Instagram 6:30 PM CT (config `post.platform_times`, until Dec 18). Log 24 h views per platform vs last week in weekly.md, and revert if both drop.
- **Next:** Dec 19 + 20 = icon pairs 2 and 3 (C1 frees Dec 19, D1 Dec 20). Candidates, to verify first-party on build day: Vaseline / Aquaphor vs another luxury balm (no La Mer for 14 days, so the series rests), SkinCeuticals Hydrating B5 $95 vs The Ordinary HA + B5 (4-line label), Drunk Elephant Framboos $90 vs The Ordinary Glycolic 7% (water first, glycolic second on both). Score B4 (La Mer pt 3) against pt 2's 1,986 views; if it gets 500+ views in 48 h, part 4 is due within 72 h (directive §3).
- **Trend radar Dec 12:** I found no dated December 2026 trend, launch or regulatory source again. The Hailey Bieber Weleda Skin Food "prep hack" coverage is from 2022-23, so it's demoted (not a current spike). MoCRA: nothing newer than spring-2026 commentary (talc testing rule and GMP still pending; FDA's Dec 2025 PFAS report found the data insufficient). Medicube Zero Pore Pads and Biodance collagen masks are still on the 2026 viral lists.
- **Price check today (Dec 12 Short, lip ladder):** Laneige Lip Sleeping Mask Vanilla $24, Summer Fridays Lip Butter Balm $24, rhode Peptide Lip Treatment $20 (all brand Shopify JSON, Dec 12). Matches the Short.

## Dec 11: shade ladder E3 built for Dec 17 (deeper-skin-tone slot); buffer 7 days
- **Data (6 AM):** La Mer vs Nivea part 2 (TikTok) is at **1,925 views, 31% viewed, 5 shares, 11 saves, 5 follows**: still our top post, but growth has slowed (1,817 yesterday). Vitamin C tier list 360 views / 56% viewed. Niacinamide X-ray (Dec 10): TikTok 107 views / 14%, Instagram 17 views (93% swipe-away), YouTube 10. Bum Bum receipt: TikTok 117 / 12%. Followers: TikTok 6, Instagram 0, YouTube 0. No new viewer comments.
- **Reading:** both Paula's Choice-led X-ray / receipt Shorts (Dec 9-10) stalled at ~110 TikTok views and 12-14% viewed. The two posts that broke out (La Mer vs Nivea, the 5-brand tier list) open on an icon-level name with a big price gap or a ranking promise. Keep that the 60% lane: luxury icon vs drugstore icon, or a ranking.
- **Dec 17 = E3 "shade ladder"** (`v3_shade_ladder`, directive 2026-12-07 §3 demographic slot): Beauty of Joseon Tinted Mineral Dayscreen SPF 30, **15 shades (15C to 59N), $20 / 40 ml** vs Supergoop! Mineral Mattescreen SPF 40, **3 tints + untinted, $40 / 1.5 fl oz (45 ml)**. Both labels list zinc oxide and titanium dioxide (Supergoop actives: ZnO 17.42%, TiO2 1.33%; BoJ's list has ZnO at No. 2 and TiO2 at No. 5, with no percentages published, so levels are not compared). Per ml $0.50 vs $0.89 (1.8x). The end card shows the deepest shade on each list (59N vs Sunset). Labels and brand pages only: no white-cast or match claims. **11/11 after 3 rounds.** Why not the Relief Sun as planned: the Relief Sun's US page publishes no ingredient or filter list (checked today), so a filter-list Short couldn't be sourced first-party. Shade range is the label-only angle that matters most for deeper skin tones. Re-check $20 / $40 on Dec 17 morning.
- **Next:** Dec 18 = La Mer part 3 as a receipt (B1 frees Dec 18; series lane, opens long video 3). Dec 19 = C1 frees; candidate "label lie detector" (Naturium "Azelaic Acid Derivative Complex 10%", $19.99 Ulta, vs a true 10% azelaic) or a SPF sequel (Supergoop Unseen vs Beauty of Joseon Relief Sun if a first-party filter list turns up). Score E3 and F on TikTok % viewed after they air.
- **Trend radar Dec 11:** I found no dated December 2026 trend source again. Most recent items: Medicube Zero Pore Pads still "Amazon's fastest-selling skincare of 2026" with 170M TikTok views (ours airs today); Hailey Bieber's Weleda Skin Food prep hack is viral (a possible Weleda vs La Mer / Nivea receipt); the EADV study found ~95% of viral glass-skin TikToks had at least one misleading claim (a "label lie detector" angle); TikTok Shop skincare +123% y/y. MoCRA: nothing newer than the Oct 22 mandatory-recall guidance (GMP rule is still a long-term action; fragrance-allergen and talc rules are pending). Beauty of Joseon sells 15 shades of its tinted mineral SPF on its US site (15C to 59N); Supergoop's Mattescreen has 3 tints.
- **Price check today (Dec 11 Short):** Medicube Zero Pore Pad $21.00 regular (Ulta; holiday sale $16.80), Paula's Choice 2% BHA $37.00 regular (paulaschoice.com; 12DAYS code price $31.45). Matches the Short.

## Dec 10: Price Guess F built for Dec 16; newsletter #2 drafted
- **Data (6 AM):** La Mer vs Nivea part 2 (TikTok) is still climbing: **1,817 views, 31% viewed, 4 shares, 10 saves, 5 follows, 46 likes**. The vitamin C tier list rose to **57% viewed** (353 views), the best retention after the Bader receipt. Bum Bum receipt (Dec 9) is weak: TikTok 106 views at 10%, Instagram 2 views, YouTube 1. TikTok followers **6** (API); Instagram 0, YouTube 0.
- **Reading:** the two winners (La Mer pt 2 and the tier list) both open on a famous luxury product with a cheap rival and a number in the first frame. The Bum Bum receipt opened on a body cream with a $48 vs $18 gap, which is a smaller stake. Keep luxury icon vs drugstore icon as the 60% "proven" lane.
- **Dec 16 = layout F "Price Guess"** (`v3_azelaic_guess`, directive 2026-12-07 §3): Paula's Choice 10% Azelaic Acid Booster **$42 / 30 ml** (paulaschoice.com + Dermstore, regular; Dermstore sale $35.70 not used) vs The Ordinary Azelaic Acid Suspension 10% **$12.20 / 30 ml** (theordinary.com variation JSON; the 100 ml is $28.80). Prices are hidden under redaction bars from frame 0. Clue 1: both 30 ml. Clue 2: azelaic is No. 2 in Paula's Choice and No. 4 in The Ordinary (after an emollient ester and dimethicone). Clue 3: Paula's Choice also lists salicylic acid (No. 10) and licorice (No. 12); The Ordinary's list has neither. Answer: **$1.40 vs $0.41 per ml = 3.4x**. Score F on TikTok % viewed: keep it if it gets 30% or more on 2 of 3 tries. Re-check both prices on Dec 16 morning.
- **Next to build:** Dec 17 = D3/E3, mineral vs chemical SPF filter lists for deeper skin tones (Beauty of Joseon Relief Sun vs a zinc-oxide SPF; labels only). La Mer part 3 for Dec 18-19 (B1 frees Dec 18).
- **Trend radar Dec 10:** I found no dated December 2026 trend, bestseller or regulatory source again. Most recent: New Engen TikTok guide (Nov 6) lists barrier resets, PDRN, at-home tools and sunscreen sticks. Sephora UK flags PDRN and ectoin. Parade quotes a dermatologist calling azelaic acid a "good" viral trend, which supports the Dec 16 topic. Regulatory: MoCRA recall guidance final Oct 22 and nothing newer; bemotrizinol final order June 10, 2026, effective Aug 9, up to 6% (a future SPF Short once US products ship). FTC: no beauty action (Shein's Dec 1 settlement is apparel). Naturium renamed its azelaic serum to "Azelaic Acid Derivative Complex 10%" (Ulta, $19.99), which is a possible "label lie detector" topic later.
- **Ops:** the Claude token renewal is done (Marcus, Dec 9). Every folio systemd service that runs `claude` now loads it from `/home/hb/.claude_oauth_env` (drop-ins `claude-token.conf`), so the reply bot, /do tasks and the reviewer keep working past Dec 16.
- **Weekly Edit #2** (Mon Dec 14) is written to `status/weekly-edit-2026-12-14.md` (option B: Marcus pastes it into beehiiv). It leads with the Bader receipt plus a Price Guess teaser, and the Folio Card is a per-ml cheat sheet of this week's 10 products.

## Dec 9: La Mer part 2 broke out on TikTok; holiday-set receipt built for Dec 15
- **Data (6 AM):** La Mer vs Nivea part 2 (V3 A1, Dec 8) on TikTok: **1,074 views, 31% viewed, 3 shares, 8 saves, 5 follows** in ~18 h. That is 4x our previous best reach and our first shares. TikTok followers 3 (API). Vitamin C tier list 322 views / 27%. Instagram 2-7 views, YouTube 0-13. **Proven winner = luxury icon vs drugstore icon, ingredient proof.**
- **Series rule (brief §4):** turn it into part 3 + a long-video chapter. Part 3 candidates: La Mer The Concentrate / Moisturizing Soft Cream vs a drugstore counterpart, or "what La Mer's Miracle Broth is, per its own label". A1 (Dec 8) and A2 (Dec 13) block layout A until Dec 22 / 27, so part 3 needs a new A3 composition, or the receipt (B1 frees Dec 18). Target: **Dec 18 or 19**. Long video 3 ("5 receipts", ~Dec 28) opens with La Mer.
- **First viewer comment** (TikTok, La Mer pt 2: "they don't feel the same... so expensive"). Answered as The Formula Folio within 4 h (texture is real; the video compares ingredient lists, plus a question back).
- **Dec 15 = holiday-set receipt** (`v3_holiday_set`, new variant **C3 "set X-ray"**: cream page, the brand's own set photo, one beat per item, receipt printing + running-total bar = the receipt spine). Summer Fridays Dewy Skin Set $44, brand says "$71 value" (38% off). At the brand's own full-size rates: cleanser 50 ml of $28/150 ml = $9.33; Cloud Dew 50 ml (full size) $38; 1 Gentle Reset pad of $42/30 = $1.40; ShadeDrops SPF 50 15 ml of $38/50 ml = $11.40 -> **$60.13, so 27% off, not 38%**. Case not sold alone, counted $0. All prices from summerfridays.com Shopify JSON + pages, Dec 9. **Length test #2: 18.2 s.** Re-check the 5 prices on Dec 15 morning.
- **14-day variant map:** every existing variant (A1 A2 B1 B2 B3 C1 C2 D1 D2 E1 E2) is inside the window until B1 frees on Dec 18, C1 Dec 19, D1 Dec 20, E1 Dec 21, A1 Dec 22. So **Dec 16 and Dec 17 also need new compositions**: Dec 16 = layout F "Price Guess" (The Ordinary Azelaic 10% vs a premium azelaic; directive deadline), Dec 17 = D3 or E3 for the deeper-skin-tone SPF filter lists (Beauty of Joseon Relief Sun vs a zinc-oxide SPF; labels only). Build F first tomorrow, early in the cycle.
- **Loudness:** single-pass loudnorm undershoots on ~17 s Shorts (-15.6 LUFS fails QA's -14 +/-1.5). Kit fix: spec `post_gain` (dB, then a limiter at 0.84).
- **Trend radar Dec 9:** no dated December trend report found; recent roundups: Medicube Zero Pore Pads still "Amazon's fastest-selling skincare of 2026" (ours airs Dec 11), barrier-first 3-step winter routines, TikTok Shop skincare sales +123% y/y (to Jun 2026). Azelaic: The Ordinary 10% is the budget benchmark; premium azelaic options are niche (ANFISA ~$196, REMEDY 15%), good for Price Guess. MoCRA: nothing new in December (recall guidance final Oct 22; fragrance-allergen and talc/asbestos rules still pending).

## Dec 8: strategist review (Dec 7) in motion
- **Reviewer gate is now 11 items** (kit `render/lib/review.py`): #11 = "0-2 s states a concrete stake (number + tension) that the ending resolves". Pass = 10/11 or better with #6, #10 and #11 all met. First Short under it: Dec 14 B3 (round 1 failed #11 because its '$19 vs $24' hook was never paid off; the fix was a hook the ending resolves: 'COLLAGEN IS IN THE 20s' answered by No. 24 / No. 25).
- **Dec 14 = B3 "collagen hunt"** (`v3_collagen_hunt`, new composition: cream page, photo card + line counter = the receipt spine, receipt prints the label then fast-scrolls to the collagen line). Biodance Bio-Collagen Real Deep Mask $19 / 4 masks ($4.75 a mask) vs Medicube Collagen Night Wrapping Mask $24 / 75 ml, both regular, brand pages Dec 8. From each brand's own full list: Collagen Extract No. 24 of 34 (Biodance) and No. 25 of 26 (Medicube); niacinamide No. 4 and No. 5. No per-use number for Medicube (the page doesn't say how many nights a tube lasts), so it isn't claimed. **Length test #1: 18.9 s.** Re-check $19 / $24 on the morning of Dec 14.
- **Holiday-set candidates (brand Shopify stores, read Dec 8; set price / the brand's stated value):** Glow Recipe Watermelon Glow Best-Sellers Kit $48 / $83, Glass Balm Set $62 / $88; Summer Fridays Vanilla Favorites Set $58 / $72, Dewy Skin Set $44 / $71; Laneige Stocking Stuffer Set $91 / $130, The Treatment Trio $65.10 / $93; rhode sets (no stated value). Method: price each item's mini size against the same brand's full-size $/ml, then show set price vs mini-equivalent value. The brand's own "value" number is usually a full-price sum, so the receipt checks it.
- **Length test:** #2 should be the holiday-set receipt or Price Guess F, at 16-19 s. Deanne at speed 1.15 + tempo 1.12 lands ~32 words in ~18 s (spec `max_voice`).
- **Next to build (in order):** (1) the holiday-set receipt (must post Dec 15-20; pick a set whose full-size prices sit on a capturable first-party page, e.g. brand-site value sets), (2) layout F "Price Guess" (The Ordinary Azelaic Acid 10% vs a premium azelaic, by Dec 16; redaction stickers, then the price reveal and $/ml), (3) the deeper-skin-tone SPF filter-list Short (Beauty of Joseon Relief Sun vs a zinc-oxide SPF; labels only), (4) the receipt-spine ticker as a component in A/C/D/E.
- **Instagram trial reels:** Upload-Post supports `share_mode` (TRIAL_REELS_*), and the app already passes it. Instagram only allows trial reels for public professional accounts with >= 200 followers, and we have 0. Config is now every Reel once >= 200 (was every 2nd Reel at >= 1,000). Until then, normal Reels.
- **YouTube check (Dec 8):** every V3 Short opens at /shorts/<id> (counted as a Short), isFamilySafe = true, available in 249 countries, so nothing is age- or region-limited. Long video 1 is public (oEmbed OK) but has 0 views after 20 h: it's a reach problem, not a restriction.
- **Data Dec 8 (6 AM):** the vitamin C tier list (E1) got 187 TikTok views, our most yet, at 25% viewed with 3 likes and 1 save. That's the second-best retention after the Bader receipt (51%). Tier list + receipt = the two formats that hold people. Instagram 2-7 views, YouTube 0-13.
- **Trend radar Dec 8:** collagen overnight masks (Biodance, Medicube) were the strategist's pick (both sold as viral overnight masks), and Biodance's own store titles its listings "Amazon #1". The Dec 14 Short covers them. Today's general web search turned up no dated December 2026 trend source; re-try with retailer bestseller pages tomorrow. MoCRA: the mandatory-recall guidance was finalized Oct 22 2026; the GMP rule is still a "long-term action"; I found no December action. Holiday gift sets are the seasonal angle this week.


## Remakes live: note it in growth.md
- Hypoallergenic remake posts Sun Dec 6 12:15; PDRN remake Sat Dec 13 12:15. After each posts, add a line to status/growth.md ("remake live: <urls>") so Claude can delete the old V2 posts by hand.

## First V3 read (Dec 5): the receipt works
- Bader receipt (V3 B, Dec 4) on TikTok: 107 views, **52% average viewed** (13.1 s of 25 s), 2 likes. The V2 Shorts sat at 10-14%. That is a 4x jump on the
  same account in one post. Instagram (2 views) and YouTube (7) still get almost no distribution, so the read is TikTok-only.
- Proven-winner share: lean receipts (B) and price-per-ml payoffs. Keep the rotation (the directive requires it), but every layout should end on a
  per-ml number. The receipt's "bar" was 60% viewed for 'part 2 within 48 h'; it fell to 52% as views grew, so no forced part 2, but the next free
  B slot goes to a Bader follow-up (e.g. "the $315 receipt vs a $30 cream", or a TFC8 decode) once Dec 11-12 are built.

## Next V3 to build: Dec 14+ (Dec 12 E2 done Dec 7, 10/10)
- **Dec 12 E2 released:** `v3_lip_ladder` (Laneige vs Summer Fridays vs Rhode, same base; +33% per gram; Rhode by ml shown apart). Re-check $24 / $24 / $20 on Dec 12 morning.
- **Dec 14 (next):** not A (Dec 13 is A2). B1/B2 are inside 14 days, so a receipt needs a new B3 composition (proven winner: Bader receipt 51% viewed on TikTok). Topic: SkinCeuticals Phyto Corrective PDRN $90 vs Medicube PDRN (we hold Medicube PDRN captures), or the "two #1 lip brands" label check. Build it early in the next cycle; reviewer rounds run 4-9 per new composition.
- Week of Dec 7 format experiment: E2 spotlight + per-unit ladder (Dec 12) counts. Score it on the scorecard after it airs.

## Older notes (Dec 12 E2 planning)
- **Dec 11 D2 released:** Medicube Zero Pore Pads $21 / 70 pads (Ulta, regular; sale $16.80) vs Paula's Choice 2% BHA $37 / 118 ml. Spec `v3_zeropore_fineprint`.
  Re-check both prices on the morning of Dec 11. Layout D2 is spec-driven (cold, shots, fine {proof_lines, hero, hero2, cues, label, label2, after}, results {cards}, q_lines, ab_names, abc).
- **Dec 12 E2 (next):** winter lip-treatment tier list. Verified Dec 6 on brand pages: Rhode Peptide Lip Treatment $20 / 10 ml, Laneige Lip Sleeping Mask $25 / 20 g,
  Summer Fridays Lip Butter Balm $24 / 15 g, Kiehl's Lip Balm #1 $14 / 0.51 oz (Ulta). Products captured (render/products/rhode-peptidelip, laneige-lipsleepingmask,
  summerfridays-lipbutterbalm, kiehls-lipbalm1). INCI: Rhode = hydrogenated polyisobutene, diisostearyl malate, shea, polybutene...; Summer Fridays = phytosteryl/... dimer dilinoleate,
  diisostearyl malate, hydrogenated polyisobutene, polybutene... (3 of the first 4 shared). Laneige's lip-mask INCI still needs a first-party source (us.laneige.com shows a
  different product's list in its JSON; Sephora denies headless). Units are mixed (ml vs g): show each unit as labeled, or rank by "same base" rather than price per unit.
  E2 needs a composition unlike E1 (Dec 7), e.g. a vertical ranked ladder on cream. If it isn't 9/10 by Dec 12 morning, skip the day.
- Lesson Dec 6: for #10 the reviewer wants (a) the same test applied to both brands, (b) captions that never run ahead of the visual cut, (c) page crops at word boundaries, 64 px or more,
  inside a 60 px margin, (d) no static 2 s pair, including on the end card.
- Dec 9 Bum Bum receipt passed 10/10 after the jar became the brand's own studio photo (photo card) and B2 became a vertical stack.
- Dec 10 niacinamide X-ray (C2) passed 10/10: Paula's Choice $53 vs The Ordinary $6, both niacinamide No. 2, extras at No. 4, 13x per ml.
- Dec 11 D: generalize layout D first (see v3.md Open). Candidate: Medicube Zero Pore Pads (trend radar Dec 5). Dec 12 E: needs an E2 composition.
- Dec 7 E tier list is done and released (10/10). Products captured Dec 4: e.l.f. Bright Icon (elfcosmetics.com, $17 / 30 ml),
  Paula's Choice C15 (Dermstore, $59 / 20 ml), Timeless via Vitacost ($27.95 / 30 ml, clean bottle; timelessha.com only has promo tiles),
  C-Firma packshot cut by hand. Re-check all five prices the morning of Dec 7.
- Dec 9 `v3_bumbum_receipt` is registered HELD at 9/10 (#10 fails). Spec: /srv/folio/work/v3/v3_bumbum_receipt.json. Open reviewer notes
  in status/reviews.md (last entry): keep the jar inside a padded 0-456 px column (remove the push wobble/scale overshoot past 420 px),
  keep the price pill clear of the receipt, fill the lower third, cut to CeraVe as "CeraVe lotion" is spoken (cue word timing),
  CeraVe header/pill when it returns at 18 s, shade the jar base (contact shadow). If it can't pass by Dec 9 morning, skip the day.
- Layout rotation after Dec 9: C (Dec 10), D (Dec 11), E (Dec 12). The tier list is now a strong template (layout E: hero cut ->
  drop, reason pill, per-spec tier names); a second E needs a new composition variant (E2) under the 14-day rule.
- Innovation loop: the week's new-format experiment is still open. Candidate: layout F "dupe court" (verdict stamp per claim).

## Where we are
- Live since the reset: "Hypoallergenic" (Dec 1) and "PDRN salmon DNA" (Dec 2) on YouTube, Instagram and TikTok, plus the
  "reverses 10 years" cut (Dec 2, 7:15 PM YouTube). TikTok is our only real reach: 95 and 92 views (10% and 14% viewed).
  Instagram: 14 and 4 views (67% / 100% swipe-away). YouTube: 4, 0 and 2 views. Followers: 0 everywhere. No viewer comments yet.
- PDRN beat Hypoallergenic on TikTok % viewed (14% vs 10%) but is nowhere near the bar, so no PDRN part 2 yet.
- Bar this month: swipe-away < 50%, average viewed > 60%. Nothing has beaten it yet. The opening still loses most people.
- Queue: daily 12:15 PM CT Shorts rendered, QA-passed and scheduled **through Sun Dec 20** (18 days ahead). Second
  YouTube Short at 7:15 PM CT = cuts of long videos 1/2, 11 in the queue (Dec 3: added "Tested on which skin tones?" Sun Dec 6 and "'Up to' = best case" Fri Dec 11; open 7:15 slots left: Dec 12-14, 18-19). Long video 1 posts Mon Dec 7, long video 2 Mon Dec 14.
- TikTok: connected (API check Dec 2). Exactly **one TikTok a day, on the 12:15 Short** (first 7 days: Dec 1-7; kept at 1/day after that
  until the data says otherwise). The bot's backfill now moves the TikTok slot back to the 12:15 Short if an evening cut took it.
- Voice: Deanne (HeyGen v3 TTS) for everything, under $0.01 per Short. Wallet $25.20. Kokoro is the emergency fallback only.

## Captions (fixed Dec 2)
Burned captions came from speech-to-text, so brand names were misspelled on screen ("skin pseudocals" for SkinCeuticals,
"Lancombe Genefique", "protein is" for Protini, "Clean it Sephora"). The renderer now snaps caption words to the script
wherever speech-to-text misheard a non-number word (numbers keep their digit form: $315, 15%). The 9 queued Shorts with
real mishearings were re-rendered from cached narration ($0).

## Monetization rules (checked Dec 1 2026)
- From **Feb 1 2027**, new YPP applicants need 1,000 subs + **8,000** watch hours (365 days) or **20M** Shorts views (90 days).
  Today it is 4,000 h / 10M. Source: YouTube's own Community post (support.google.com/youtube/thread/451804019), plus vidIQ and others.
  Channels already in YPP are grandfathered.
- Lower tier (fan funding, no ad revenue): 500 subs + 3 public uploads in 90 days + 3,000 watch hours or 3M Shorts views
  (support.google.com/youtube/answer/13429240). No official source says this tier changes in 2027. I couldn't confirm it stays
  the same, so I'll re-check in January.
- What follows: full YPP before Feb 1 is out of reach. Target the 500-sub tier first. Long-form watch hours are the YPP
  lever; Shorts are for discovery. The Weekly Edit is the earliest money path, so **a list subscriber is worth more than a Short view right now**.

## Mix (reset rules)
- At least 60% of 12:15 slots are dupes ("Luxury vs $10") or famous-product deconstructions ("What's really in ..."). Famous
  product names go in the title, hook and first frame.
- About 30% expansions (series parts, new demographics: deeper skin tones, men 35+, 40+, sensitive skin, budget) and about 10%
  experiments ("Stop paying for this word", viral claim checks).
- A Short that beats the bar gets a part 2 within 48 h. A format below the bar for 5 posts gets dropped (scorecard.md tracks this).
- Sun Dec 6: first weekly ranking (by % viewed first, then views), split by platform, TikTok separately.

## Next topics (researched Dec 2)
- **Ectoin** claim check: one beauty index ranks it the top 2026 TikTok skincare tag (~186B hashtag views; one site's count,
  verify before scripting). Angle: what the published studies tested (mostly barrier and hydration endpoints) vs the claims.
- **Copper peptides**: new launches keep using them (Renue copper peptide cream, Nov 2026). Angle: famous product vs The Ordinary copper peptide price per ml.
- **3-step winter routine** (creators are trimming routines to 3 steps before cold weather; New Engen). Extends P2.
- **PDRN part 2** only if today's PDRN Short beats the bar (Neora added a PDRN mask to its holiday set, Nov 2026).
- **FDA adverse-event dashboard** for cosmetics (launched 2026): "you can look up your moisturizer". Verify on fda.gov.
- Sources: newengen.com/insights/tiktok-skincare-trends, cosmetify.com/tiktok-beauty-index, drugstorenews.com (weekly launches),
  kelleydrye.com (MoCRA, May 2026). MoCRA: no new November/December 2026 action found.

## Same-day price checks (guardrail)
The cycle on each date verifies the on-screen prices before 12:15 PM CT. If a regular (non-sale) price is off by more than
~10%, reschedule or skip the Short (`folio.approve`) and log it.
- Thu Dec 3 `g1203_lamer`: La Mer 1 oz $200 (Sephora), NIVEA Creme 13.5 oz $9.99 (Target). **Checked Dec 3: OK** (La Mer 1 oz $200 list at Macy's and Target, Target sale $149; Sephora page blocks automated reads. Nivea $9.99 at Target.)
- Fri Dec 4 `g1204_bader`: Augustinus Bader The Rich Cream 50 ml $315 (Dermstore).
- Sat Dec 5 `g1205_goodgenes`: Good Genes $85, The Ordinary Lactic Acid $12.20.
- Mon Dec 7 `v3_vitc_tier` + long video 1: SkinCeuticals C E Ferulic $185 (Dermstore), DE C-Firma $79 (brand), e.l.f. $17 (brand), Paula's Choice C15 $59 (Dermstore), Timeless $27.95 (Vitacost/brand). All checked Dec 4.
- Wed Dec 9 `v3_bumbum_receipt` (released): Sol de Janeiro $48 / 240 ml (brand), CeraVe Daily Lotion 12 oz $17.99 (Ulta).
- Thu Dec 10 `v3_niacinamide_xray`: Paula's Choice booster $53 / 20 ml (Dermstore), The Ordinary niacinamide $6.00 / 30 ml (theordinary.com).
- Fri Dec 11 `v3_zeropore_fineprint`: Medicube Zero Pore Pad $21 / 70 pads (Ulta regular), Paula's Choice 2% BHA $37 / 118 ml (paulaschoice.com).
- Tue Dec 8 `g1208_b5gel` ($95 vs $9.90), Wed Dec 9 `g1209_protini`, Fri Dec 11 `g1211_niacinamide` ($53 vs $6),
  Sat Dec 12 `g1212_cfirma` ($79), Mon Dec 14 `g1214_marula` ($72 vs $11), Tue Dec 15 `g1215_retinol` ($102 vs $9.90),
  Wed Dec 16 `g1216_bumbum` ($48), Fri Dec 18 `g1218_framboos` ($90 vs $13.50), Sat Dec 19 `g1219_dewdrops` ($36).
- Sun Dec 20 `g1220_clean`: no prices (ingredient-list counts: Sephora 50+, Whole Foods 240+, Credo 2,700+; checked Dec 2).

## Research: Sat Dec 5
- Trend radar: **Medicube Zero Pore Pads** keep leading (called Amazon's fastest-selling skincare of 2026 in one UK list; #medicube ~10.6B TikTok views per
  NewBeauty). Medicube's peel-off mask is named by TikTok's head of beauty as a top seller (Who What Wear). Rhode Glazing Mist still viral. Korean wrapping masks
  and PDRN serums remain the 2026 K-beauty story. -> Dec 11 D candidate: Medicube Zero Pore Pads claim vs label (verify on the brand/retailer page first).
- Launches: SkinCeuticals Phyto Corrective PDRN Serum $90 and TNXA-Shot $120 (press release Nov 17 2026; skinceuticals.com). PDRN part 3 / "$90 PDRN vs $21
  Medicube PDRN" receipt is a ready B topic after the Dec 13 PDRN remake posts.
- Reformulation wave (Cosmetics Business, 2026): Estée Lauder Double Wear, Charlotte Tilbury Magic Cream, SkinCeuticals C E Ferulic. "Old vs new label" is a
  D/C idea for later.
- MoCRA: nothing new since the Oct 22 2026 final recall guidance; GMP rule now listed as long-term; talc asbestos testing re-proposal still pending.
- Sources: whowhatwear.com/beauty/tiktok-viral-beauty-products-2026, newbeauty.com (fastest-growing skin care brands on TikTok), cosmeticsbusiness.com
  (2026 beauty reformulations), webull.com/news/15939496926036992 (SkinCeuticals PDRN launch), venable.com (MoCRA recall guidance, Nov 2026).

## Research: Mon Dec 7
- Trend radar: barrier-first, 3-step winter routines and lip care still lead the roundups (New Engen, updated Nov 6). Medicube Zero Pore Pads are still the top product signal (ITV/Who What Wear: Amazon's fastest-selling skincare of 2026, 170M TikTok views); ours airs Dec 11. EADV 2026 study: ~95% of viral K-beauty / "glass skin" TikToks reviewed had at least one potentially misleading claim (small sample). Possible "claim check" hook later; verify the abstract first.
- **Lip finding (Dec 12 E2):** each brand's own full ingredient list puts the same two emollients in the top 3. Laneige Lip Sleeping Mask (Vanilla and Berry): No. 1 diisostearyl malate, No. 2 hydrogenated polyisobutene. Summer Fridays Lip Butter Balm: No. 2 / No. 3. rhode Peptide Lip Treatment: No. 2 / No. 1. Prices today: Laneige $24 / 20 g (Berry and Vanilla; Gingerbread holiday $25 / 22 g), Summer Fridays $24 / 15 g, rhode $20 / 10 ml (Shopify product JSON + page). Kiehl's #1 $14 / 0.51 oz (Ulta) is dropped: no first-party ingredient list (kiehls.com blocks; the Ulta capture grabbed the wrong product).
- Packshot pitfall: Laneige's "Berry" infographic shows the **8 g mini** jar. Never pair it with the 20 g price. Use the Vanilla 20 g studio shot.
- Claim watch: Laneige says "#1 Lip Treatment Brand four years in a row" (Circana) and Summer Fridays says "#1 Lip Brand" (YipitData, 2025). Two "#1"s on two data sources is a ready D/"label lie detector" topic. Quote both footnotes exactly.
- Regulatory: no new FDA/MoCRA action since the Oct 22 2026 final recall guidance. Nothing Short-worthy.
- Sources: newengen.com/insights/tiktok-skincare-trends, itv.com/thismorning/articles/nadine-baggotts-viral-beauty-buys, us.laneige.com/products/lip-sleeping-mask, summerfridays.com/products/lip-butter-balm, rhodeskin.com/products/peptide-lip-treatment, venable.com (MoCRA recall guidance, Nov 2026).

## Same-day price checks: Mon Dec 7
- `v3_vitc_tier` (12:15 today): SkinCeuticals C E Ferulic $185.00 (Dermstore), Drunk Elephant C-Firma $79.00 regular (brand; promo $71.10), e.l.f. Bright Icon $17 (brand), Paula's Choice C15 $59.00 (Dermstore), Timeless $27.95 (Vitacost). **All match. OK to post.**

## Research: Sun Dec 6
- Trend radar: Medicube Zero Pore Pads are still the top signal (Amazon's fastest-selling skincare of 2026 per Who What Wear; 170M TikTok views). Used for Dec 11.
  Winter barrier-first routines and lip care lead early-December roundups (New Engen, Nov 6). The Rhode / Summer Fridays / Laneige lip trio is the Dec 12 E2 topic.
- Regulatory: nothing new from FDA on MoCRA since spring 2026 (FAERS cosmetic dashboard live; talc asbestos rule and GMP rule still pending). Nothing Short-worthy.
- Kiehl's Lip Balm #1: Target/Macy's reviews complain about a reformulation (thinner, no lanolin). Possible "old vs new label" D idea; verify both INCI lists first.
- Sources: whowhatwear.com/beauty/tiktok-viral-beauty-products-2026, newengen.com/insights/tiktok-skincare-trends, ulta.com (Medicube, Kiehl's), paulaschoice.com, rhodeskin.com,
  summerfridays.com, us.laneige.com, kelleydrye.com (MoCRA, May 2026).

## Same-day price checks: Sun Dec 6
- `v3_hypoallergenic` (12:15 today): no prices. Claims re-checked on cerave.com, clinique.com and vanicream.com; "hypoallergenic" appears on none of them. **OK to post.**
- Captured for Dec 11: Medicube Zero Pore Pad $21.00 regular / 70 pads (Ulta; holiday sale $16.80), Paula's Choice 2% BHA Liquid Exfoliant $37.00 / 118 ml (paulaschoice.com).

## Same-day price checks: Sat Dec 5
- `v3_protini_ordinary` (12:15 today): Drunk Elephant Protini $72.00 (drunkelephant.com), The Ordinary Multi-Peptide + HA $19.90 (theordinary.com). **OK to post.**
- Captured today for Dec 10: Paula's Choice 10% Niacinamide Booster $53.00 / 20 ml (Dermstore), The Ordinary Niacinamide 10% + Zinc 1% $6.00 / 30 ml (theordinary.com).

## Research: Fri Dec 4
- Trend searches came back thin (no December-dated roundups). Steady evergreen signals: vitamin C dupes of C E Ferulic
  (e.l.f. Bright Icon $17 and Drunk Elephant C-Firma print the same 15% C / 1% E / 0.5% ferulic on their pages; used for Dec 7),
  Medicube overnight wrapping mask, Paula's Choice 2% BHA, The Ordinary niacinamide. Holiday sales are live everywhere
  (Dermstore, Ulta "Big Holiday Beauty Sale", Timeless BF 50%): on-screen prices use regular list prices; captions say so.
- New angle found: e.l.f.'s first-listed vitamin C is 3-O-ethyl ascorbic acid, not L-ascorbic acid, though the page says 15% vitamin C.
  Possible D (fine print) Short: "15% vitamin C... which vitamin C?" Verify the form claims on each page first.
- Sol de Janeiro Bum Bum Cream INCI (39 lines): Parfum No. 6, guaraná No. 12 (page: guaraná "visibly firms and tightens").

## Same-day price checks: Fri Dec 4
- `v3_bader_receipt` (12:15 today): Augustinus Bader The Rich Cream 50 ml $315 regular (Dermstore $315, sale $267.75; brand site $315).
  The Ordinary squalane 30 ml $10.40 regular (sale $7.80). **OK to post.**

## Research: Thu Dec 3
- **Bemotrizinol, the first new US sunscreen filter since the late 1990s** (regulatory + SPF format, expands P2/winter-SPF idea).
  FDA final order OTC000039 (June 10 2026) adds bemotrizinol up to 6% to the OTC sunscreen monograph; effective Aug 9 2026;
  DSM-Firmenich has 18 months' exclusivity. Angle: "Why US sunscreens lagged Europe for 20 years, and what changed." Before scripting,
  find which US products actually carry it now (none confirmed today). Sources: fda.gov press release "FDA expands sunscreen options
  for first time in 20 years"; Federal Register 2026-11578; Venable LLP summary (June 2026).
- MoCRA: the final mandatory-recall guidance (Oct 22 2026) is still the latest FDA action. Fragrance-allergen and GMP rules are still not issued. Nothing Short-worthy this week.
- TikTok trend roundups for early December still lead with barrier-first 3-step routines, PDRN, ectoin and K-beauty. Nothing new beats the topics already queued.

## Research archive (Nov 29 - Dec 1)
1. **Glass skin claims check** (experiment: claims-audit format). A study presented at EADV 2026 found 95% of the
   most-viewed glass-skin TikToks carried at least one potentially misleading claim. Angle: "3 claims to ignore in a glass-skin video".
   Cite the study, not the creators. Never show their footage. Sources: personalcareinsights.com, newbeauty.com coverage, plus the EADV abstract (verify before writing).
2. **Winter barrier, 3 steps** (expansion of P2's ceramide topic, our most-viewed post). Creators are cutting routines to 3 steps for cold weather (New Engen, Nov 6 2026). Angle: what a barrier cream actually needs on the label (ceramides + cholesterol + fatty acids), price per ml.
3. **Holiday gift set math** (proven price-per-ml format, seasonal). Price per ml of a holiday set vs the full sizes. Marie Claire (Nov 15 2026) lists sets at $26-$45. Check prices the same day on brand pages.
4. **FDA adverse-event dashboard** (label/regulatory format). Serious cosmetic adverse-event reports are now searchable by product name. Angle: "you can look up your moisturizer". Verify on fda.gov first.
5. **Skin flooding vs. skin cycling** (myth vs fact, 2026 trends that are still searched).
6. `g1214_snail` (snail mucin): narrated with the local voice Dec 1, scheduled Dec 14.
7. Later demographics (30% expansion): deeper skin tones and SPF white cast, men 35+, 40+ retinoids, sensitive skin, budget seekers.

## Research: Mon Nov 30 additions
- **Cyber Week "is the sale real?"** (price-per-ml format, seasonal, today is Cyber Monday). Brand-site sales such as Drunk Elephant's sitewide 30% off: show the per-ml price at list vs sale vs the drugstore equivalent. Short shelf life: only useful through ~Dec 7, and only if a top-up arrives.
- **PDRN part 2** (expansion). PDRN is the fastest-growing ingredient topic (Skinara, June 2026: ~1.9M weekly TikTok posts; it rated topical PDRN about moisturizer-level). SkinCeuticals has reformulated a PDRN serum (Marie Claire, Nov 2026). If Dec 2's PDRN Short beats the median, make this its part 2.
- **Vaseline melasma repair cream** (label-word/claims decode). Vaseline entered "therapeutic" facial care (Beautymatter, week 47). Angle: what a cosmetic can and can't claim about melasma (cosmetic vs drug claims). Verify the product page wording first; no medical claims of our own.
- **FDA recall guidance under MoCRA** (Beautymatter, Nov 1 2026): what a cosmetics recall now means. Read the guidance on fda.gov before scripting.

## Research: Tue Dec 1
- YPP 2027 change verified (above). The Feb 1 2027 bar moves to 8,000 h / 20M Shorts views.
- EADV 2026 glass-skin study verified: EADV press release, Sept 30 2026. 38 videos; almost 95% had at least 1 potentially misleading claim;
  84% ignored skin type; 45% stacked actives with no safety guidance; 32% promised instant results; 1 mentioned irritation; 2 mentioned sun protection. Now the Dec 15 Short.
- Barrier lipids: ceramides, cholesterol and free fatty acids in roughly equal parts (PubMed 9308554, PMC7592940). AAD winter guidance:
  moisturize on damp skin; creams/ointments over lotions. Now the Dec 18 Short.
- Winter and holiday: gift sets are on shelves (Marie Claire, Nov 15 2026: Estee Lauder set $45). The holiday shipping cutoff is around Dec 17,
  so a "gift set price per ml" Short only works by about Dec 12. That needs a free slot, so I'm skipping it this year unless a slot opens.
- MoCRA: nothing new in November beyond the FDA recall guidance (Nov 1). The fragrance-allergen labeling proposed rule is still unconfirmed.
  Not Short-worthy yet.
- **Vaseline melasma decode, on hold:** our refill rules say "no disease names", and the product name contains one. It needs a
  careful label-only script (cosmetic vs drug claim). I'll write it only if it passes `safety.check_text` without an override.
  Otherwise it's dropped.
- Cyber Week "is the sale real?": dropped (it couldn't post by Dec 4).

## Series and long video
- When a Short beats the median by 2x on views and % viewed, turn it into a part 2 and part 3. Its topic becomes the next long video.
- A third long video needs narration credits (~$8-10 for 8-10 min), so it waits on a top-up.

## Funnel
- Every upload's description now ends with "The Weekly Edit -> https://theformulafolio.beehiiv.com" (added at post time in `bot.final_text`).
- Weekly Edit issue #1 ("The $185 vitamin C serum lost its patent") is **already scheduled in beehiiv** for Mon Dec 7, 11:00 AM CT
  (Claude, Nov 30). I am not drafting a Dec 7 issue.
- Option B starts with the Dec 14 issue: **Thu Dec 10**, write status/weekly-edit-2026-12-14.md (best decode of the week + 1 exclusive
  Folio Card + sources, no Amazon links, business address only). Marcus or Claude pastes and schedules it.
- YouTube first comment on every upload: a question plus the Weekly Edit link (live from Dec 1). Long video 1's description now ends with
  "Get this week's exclusive Folio Card, free: subscribe to The Weekly Edit -> ...". Its end card is unchanged: changing it means
  re-rendering the whole long video. Both long videos are already rendered, so the end-card line goes into the next long video made.

## Rules I will not break
Sources on every claim, prices checked the same day, no medical claims, AI-voice line, no host or avatar, no third-party
logos or footage, no Amazon links in email, no new spend without Marcus.
