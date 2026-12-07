# Autopilot log

## 2026-11-29 (Sun, test cycle right after install)
- Posted: nothing new today. Live: P1 + P2 (40 views combined, 0 likes/comments). P2/P1 Instagram refreshes post Nov 30, 12:15 and 7:15 PM CT; daily Shorts from Dec 1.
- Best: P2 "$76 barrier cream vs $17 tub" (22 views, 6.7% viewed on Instagram). Worst: P1 "120 hours" (18 views, 7.4% viewed, 75% skip).
- Change: every description now ends with the Weekly Edit newsletter link (bot.final_text + config `brand.newsletter_line`, bot restarted). Wrote plan.md (5 researched topics) and weekly.md.
- Credits: HeyGen wallet $0.28 (no new narration possible). Buffer: 13 days of Shorts (through Dec 13).
- Risks: there are no Shorts after Dec 13 without a wallet top-up. The Claude sign-in expires Dec 16. TikTok is not connected. Old P1/P2 Reels still need removing once the refreshes are live (next cycle).

## 2026-11-30 (Mon, Cyber Monday)
- Posted: nothing yet today. Due: P2 Instagram refresh at 12:15 PM CT and P1 at 7:15 PM CT. Live totals: P1 + P2 = 42 views (+2), 0 likes/comments/shares, 0 followers.
- Best: P2 (23 views; YouTube 14). Worst: P1 (19 views; Instagram 7.4% viewed, 75% skip). There are no comments to answer.
- Change: today's prices are re-checked (CeraVe $17 tub holds; Bora Barrier $76 is the Sephora US list price). Added a same-day price-check calendar for the Dec 4/5/7/8/9/11 Shorts and 4 researched topics (Cyber Week sale math, PDRN part 2, Vaseline melasma claims, FDA recall guidance) to plan.md.
- Credits: HeyGen wallet $0.28 (no narration possible). Buffer: Dec 1-13 (13 days; 5/week cadence).
- Risks: no Shorts after Dec 13 without a top-up; no beehiiv access for the Dec 7 issue (new item in needs-marcus); Claude sign-in expires Dec 16; TikTok not connected; old P1/P2 Reels to remove after tonight's refreshes.

## 2026-12-01 (Tue)
- Posted: nothing yet; first daily Short "Hypoallergenic" goes out 12:15 PM CT (YT+IG). Live: P1/P2 YouTube 11/14 views, old Reels 8/9, refreshed Reels P1r 11 views (12.5% viewed, 72.7% skip) and P2r 1; 0 likes/comments, 0 followers.
- Best: P1 refresh Reel (12.5% viewed, up from 7.4% on the old P1 Reel, so the hook-first change is working). Worst: P2 refresh Reel (1 view, 100% skip).
- Change: tested a free local voice (Kokoro, open source): it passed QA, logged as voice: local, and is the default for Shorts. I scheduled 4 new Shorts (Dec 14 snail rewrite, Dec 15 glass-skin claims audit, Dec 18 winter barrier, Dec 19 SPF white cast on deeper skin). Dec 1-6 and Dec 11-13 got "Next on the Folio" open-loop end cards from their paid narration, at no cost. Every YouTube upload now gets a first comment (a question + Weekly Edit link). The Folio Card line was added to long videos 1 and 2. YPP Feb 2027 rules are verified in plan.md.
- Credits: HeyGen $0.28 (no longer blocking). Local voice costs $0. Buffer: 18 days scheduled (through Dec 19, 5/week).
- Risks: Claude sign-in expires Dec 16; the voice switches from Deanne to Kokoro on Dec 14 (Marcus to listen); TikTok not connected; old P1/P2 Reels still up (Claude removes them); Dec 4/5 price checks due.

## 2026-12-01 (Tue) - Reset applied (kit-repo/directives/2026-12-01-reset.md)
- **Today's 12:15 Short** ("Hypoallergenic") was re-rendered with the new 2.0 s full-screen cold open (same narration; the first spoken word is the hook). It passed QA at 08:28 CT and kept its 12:15 YT+IG slot. Its description wrongly said "Kokoro"; it now carries the Deanne line (fixed on 9 Dec 1-13 Shorts too).
- **New rules in code** (app/folio/growth.py): 15-25 s; first spoken sentence = the on-screen hook (no "Today/Let's/brand" openers); the line before the follow line is a question that loops back to the hook; titles < 60 chars; 3-5 hashtags. `growth.voice: heygen` (Deanne for all; Kokoro = emergency only); cadence back to daily (7/week).
- **HeyGen retired** POST /v2/video/generate and GET /v2/voices today (HTTP 410). Narration now uses POST /v3/models/audio/tts with Deanne's voice_id: under $0.01 per Short (wallet $25.28 -> $25.20 after 18 narrations).
- **Second daily YouTube Short, 7:15 PM CT, $0:** 10 cuts of long videos 1+2 (their own Deanne narration, word-aligned): queue = 10. On launch days (Dec 8-10, 16-17) a cut takes the 12:15 slot on YT+IG instead of the old launch Short. YouTube cap = 2/day.
- **Topic mix Dec 2-19:** 12 of 18 daily Shorts (67%) are dupes or famous-product deconstructions (Luxury vs $10 eps 1-6, What's really in eps 1-5), plus viral claim checks (PDRN, Medicube, beef tallow, exosomes) and "Stop paying for this word" (eps 1-3).
- **Instagram Trial Reels:** Upload-Post supports them (`share_mode`), but Instagram needs >= 1,000 followers, and we have fewer. Wired in (config `post.instagram_trial`): every 2nd Reel goes out as a trial automatically once we qualify.
- **TikTok:** still not connected. The bot backfill adds TikTok to each 12:15 Short as soon as it is.
- **Measurement:** `growth scorecard` -> status/scorecard.md after every 9 PM stats run: views, swipe-away (IG skip rate), avg % viewed, shares, saves, follows; bar = swipe-away < 50% and viewed > 60%; part 2 due within 48 h of a winner; any format below the bar for 5 posts gets dropped. YouTube "viewed vs swiped away" is only in YouTube Studio (no API).
- **Price changes caught today:** Augustinus Bader Rich Cream $300 -> $315 (Dermstore); The Ordinary Lactic Acid $9.20 -> $12.20 (theordinary.com).

### Reset applied: re-rendered queue (all cold open, Deanne, QA passed)
| Day | 12:15 PM CT (YT+IG) | 7:15 PM CT (YouTube) |
|---|---|---|
| Tue Dec 1 | Hypoallergenic (re-render, same narration) | - |
| Wed Dec 2 | PDRN "salmon DNA": promising or proven? | Cut: SkinCeuticals "reverses 10 years" |
| Thu Dec 3 | $200 La Mer vs $10 Nivea (Luxury vs $10 ep 1) | Cut: 20% vitamin C isn't better |
| Fri Dec 4 | $315 Augustinus Bader (What's really in ep 1) | Cut: the 1% label trick |
| Sat Dec 5 | $85 Good Genes vs $12 The Ordinary (ep 2) | Cut: FTC vs L'Oreal |
| Sun Dec 6 | "Non-comedogenic" (Stop paying ep 2) | - |
| Mon Dec 7 | Medicube Zero Pore Pads claim check | Cut: why "visibly" is on the box |
| Tue Dec 8 | Cut: $46 vs $7 a month (launch slot) | $95 SkinCeuticals B5 vs $9.90 The Ordinary |
| Wed Dec 9 | Cut: $185 or $28? (launch slot) | Drunk Elephant Protini |
| Thu Dec 10 | Cut: the C E Ferulic patent (launch slot) | Beef tallow claim check |
| Fri Dec 11 | $53 Paula's Choice vs $6 The Ordinary | - |
| Sat Dec 12 | $79 Drunk Elephant C-Firma | - |
| Sun Dec 13 | "Natural" (Stop paying ep 3) | - |
| Mon Dec 14 | $72 Drunk Elephant Marula vs $11 The Ordinary | - |
| Tue Dec 15 | old launch Short ff-v2-s1 (kept, see needs-marcus) | $102 SkinCeuticals Retinol vs $9.90 The Ordinary |
| Wed Dec 16 | Cut: "dermatologist tested" (launch slot) | $48 Sol de Janeiro Bum Bum Cream |
| Thu Dec 17 | Cut: "8x": eight times what? (launch slot) | Medicube exosome claim check |
| Fri Dec 18 | Drunk Elephant Framboos vs The Ordinary | - |
| Sat Dec 19 | $36 Glow Recipe Dew Drops | - |
- Open 7:15 PM slots: Dec 6, 11-14 and 18-19. The next autopilot cycles fill them with more cuts. Two video-2 cuts were dropped because their narration says "clinically proven", which the safety check holds.

## 2026-12-02 (Wed)
- Posted: nothing yet today. Due: PDRN "salmon DNA" at 12:15 PM CT (YouTube, Instagram, TikTok) and the SkinCeuticals "reverses 10 years" cut at 7:15 PM CT (YouTube). Yesterday's "Hypoallergenic" did go to TikTok (posted 12:15, /video/7714400896871943438), so no backfill was needed.
- Best: Hypoallergenic on TikTok (80 views, 6% viewed; our biggest single post so far). Worst: P2 refresh Reel (1 view, 100% swipe-away). On Instagram, Hypoallergenic had 71% swipe-away and 18% viewed (P1 refresh: 69% / 12%), still far from the bar (< 50% / > 60%). YouTube 0 so far. Followers 0. No viewer comments.
- Changes: (1) TikTok: the API confirms it is connected. Dec 2/3/4/7 had their TikTok slot on the 7:15 PM cut, not the 12:15 Short. I moved them, so every day Dec 2-20 now has exactly one TikTok, on the 12:15 Short. The bot's backfill now corrects this on its own. (2) Old Reels DgLJr9zOMU7 / DgQTRXLBRV- are marked removed: no stats, out of the scorecard, and shown as removed in growth.md (final: 8 and 9 views). (3) Burned captions came from speech-to-text and misspelled brand names on screen ("skin pseudocals", "Lancombe Genefique", "protein is" for Protini, "Clean it Sephora", "stink"). The renderer now snaps captions to the script's spelling and casing (numbers keep their digits). I re-rendered 11 queued Shorts from cached narration ($0), and all passed QA. (4) New Short: Sun Dec 20 "Clean" at Sephora: 50 vs Credo's 2,700 (Stop paying ep 4). I verified the counts: Credo 2,700+, Whole Foods 240+, Sephora 50+. (5) plan.md was rewritten for the post-reset state, with new topics: ectoin, copper peptides, 3-step winter routine. (6) Our own YouTube first comment ("@theformulafolio") is no longer classed as spam.
- Credits: HeyGen wallet $25.20 (Deanne TTS, under $0.01 per Short). Buffer: 12:15 Shorts scheduled through Sun Dec 20 (19 days). 7:15 PM cut queue: 10.
- Risks: retention is still far below the bar; the first real read on the reset opening comes from Dec 2-6. Claude sign-in expires Dec 16. Prices for La Mer/Nivea must be re-checked tomorrow before 12:15, and Bader on Dec 4. The Dec 15 TNXA launch-Short numbers are still unconfirmed (needs-marcus).

## 2026-12-03 (Thu)
- Posted: nothing yet today. Due: "$200 La Mer vs $10 Nivea" (Luxury vs $10 ep 1) at 12:15 PM CT (YouTube, Instagram, TikTok) and the "20% vitamin C vs 15%" cut at 7:15 PM CT (YouTube). Prices re-checked this morning: La Mer 1 oz $200 regular (Macy's/Target list), Nivea 13.5 oz $9.99 (Target). OK to post.
- Best: PDRN on TikTok (92 views, 14% viewed). Worst: PDRN on Instagram (4 views, 100% swipe-away). Hypoallergenic: TikTok 95 views / 10%, IG 14 / 67% swipe-away. YouTube Shorts 0-4 views each. Followers 0. Comments: none from viewers (reply bot: 0). Nothing near the bar (< 50% swipe-away, > 60% viewed).
- Changes: (1) Two new $0 cuts from long video 2's own narration, QA passed (20.5 s each, captions 1.0), frames checked: "Tested on which skin tones?" (deeper-skin demographic test, Sun Dec 6 7:15 PM) and "'Up to' = the best case" (FTC 2012 study, Fri Dec 11 7:15 PM). Cut queue 9 -> 11. (2) plan.md: Dec 3 research (bemotrizinol, the first new US sunscreen filter in 20+ years; MoCRA quiet) and the price check.
- Credits: HeyGen wallet ~$25.20 (no narration spent today). Buffer: 12:15 Shorts through Sun Dec 20 (17 days). Weekly Edit: Dec 7 issue already scheduled; the Dec 14 draft is due Thu Dec 10.
- Risks: the opening still loses people (IG swipe-away 67-100%, viewed 10-22%). The first real read on the reset comes on Sun Dec 6. YouTube Shorts get almost no impressions. Claude sign-in expires Dec 16. The Dec 15 TNXA numbers are still unconfirmed. Bader price check tomorrow before 12:15.

## 2026-12-04 (Fri)
- Posted: nothing yet today. Due: V3 "Augustinus Bader $315 receipt vs The Ordinary $10.40" (layout B) at 12:15 PM CT on YouTube, Instagram and TikTok. Prices re-checked this morning: Bader $315 regular (Dermstore + brand site; sales show $267.75 / $252), The Ordinary squalane $10.40 regular. OK to post.
- Best: La Mer vs Nivea (V2) on TikTok, 71 views (12% viewed). Worst: the same Short on Instagram (2 views, 100% swipe-away) and PDRN on YouTube (0). Followers still 0 everywhere; no viewer comments (the only YouTube comments are our own first comments).
- Changes: (1) Long videos released per the new directive: ff-v1 Mon Dec 7 11:00 AM CT, ff-v2 Mon Dec 14 11:00 AM CT (Marcus's approval, relayed). Their V2 cuts/Shorts stay held. (2) Dec 7 Short built and released: vitamin C tier list (SkinCeuticals $185, Drunk Elephant $79 and e.l.f. $17 print the same 15/1/0.5; Timeless $27.95, Paula's Choice $59), 10/10 at the reviewer after 4 rounds, YT + IG + TikTok. It airs the same day as long video 1 on the same topic. (3) Kit: layout E rebuilt; layout B made generic plus a mirrored B2 variant; `no_q_caption` flag. (4) Dec 9 Sol de Janeiro Bum Bum receipt (fragrance No. 6, guaraná No. 12 of 39) is rendered but HELD at 9/10 (#10) after 5 rounds; continue tomorrow or skip the day. (5) Restored review-log entries that a kit-repo reset wiped (marked reconstructed in reviews.md).
- Credits: HeyGen wallet ~$25.19 (two TTS narrations today, under $0.01 each). Buffer: V3 Shorts passed and scheduled Dec 4, 5, 6, 7, 8 and 13 (5 days ahead). Weekly Edit: the Dec 7 issue is already scheduled; the Dec 14 draft is due Thu Dec 10.
- Risks: retention is still far below the bar; Dec 4 is the first V3 post, so the first V3 read comes this weekend. Dec 9-12 are not built yet (skip any day that doesn't pass). Claude sign-in expires Dec 16. The 7:15 PM cuts stay paused until they are re-cut as V3.

## 2026-12-05 (Sat)
- Posted: nothing yet today. Due: V3 "Drunk Elephant Protini $72 vs The Ordinary $19.90" (layout C) at 12:15 PM CT on YouTube, Instagram and TikTok. Prices re-checked this morning: Protini $72.00, Multi-Peptide + HA $19.90 (both brand sites). OK to post.
- Best: the first V3 post, the Bader receipt, on TikTok: 107 views, 52% average viewed (13.1 s), 2 likes. That is 4x the V2 Shorts' 10-14%. Worst: the same Short on Instagram (2 views, 100% swipe-away), and YouTube Shorts still get 0-7 views each. Followers still 0; no viewer comments (reply bot: 0).
- Changes: (1) Dec 9 Bum Bum receipt passed 10/10 and is released: B2 rebuilt as a vertical stack, and the jar is now Sol de Janeiro's own studio photo shown as a photo card (the hand cut-out was what kept failing #10). (2) Dec 10 built and released: Paula's Choice $53 vs The Ordinary $6 niacinamide X-ray, 10/10 after 5 rounds (layout C made spec-driven, new C2 variant). (3) Kit: `meta.card` photo cards, scan-line receipts, a frame-preview tool. All kit edits, reviews and ledger committed via push-repo before syncing kit-repo.
- Credits: HeyGen wallet $25.05 (checked by API; two TTS narrations today). Buffer: V3 Shorts passed and scheduled Dec 5-10 and Dec 13 (6 days ahead). Weekly Edit: the Dec 7 issue is scheduled; the Dec 14 draft is due Thu Dec 10.
- Risks: one V3 data point so far (TikTok only); Instagram/YouTube distribution is near zero. Dec 11-12 are not built (layout D needs generalizing first). The weekly report is due tomorrow (Sun). Claude sign-in expires Dec 16 (needs-marcus).

## 2026-12-06 (Sun)
- Posted: nothing yet today. Due: V3 remake "CeraVe vs Clinique vs Vanicream: is any of them 'hypoallergenic'?" (layout D) at 12:15 PM CT on YouTube, Instagram and TikTok. Claims re-checked this morning on all three brand pages: CeraVe "developed with dermatologists", Clinique "dermatologist developed / dermatologist tested", Vanicream "dermatologist tested"; the word "hypoallergenic" appears on none of them. OK to post (no prices in this Short). Tomorrow: long video 1 at 11:00 and the vitamin C tier list at 12:15 (re-check its 5 prices).
- Best: Bader receipt (V3 B) on TikTok, 113 views and 51% viewed. Worst: Protini X-ray (V3 C) on Instagram, 7 views and 86% swipe-away; La Mer V2 on Instagram, 2 views. Protini on TikTok: 89 views, 15% viewed. Followers still 0 everywhere; no viewer comments. Weekly report written (status/weekly.md).
- Changes: (1) Dec 11 built and released: Medicube Zero Pore Pads $21 vs Paula's Choice 2% BHA $37. Fine print: Medicube's pad has 4.5% lactic + 0.45% salicylic, Paula's Choice has 2% salicylic (4.4x the BHA), and neither page lists a pore-size number. New layout variant D2 (this week's format experiment): cream page, real page zooms with word-boundary claim strips, an evidence card per brand, a 50/50 split end card. It passed the reviewer 10/10 on round 8; the earlier rounds fixed fairness to both brands, 64 px text, and caption/visual sync. YouTube + Instagram, with TikTok added by the bot's backfill. (2) Reviewer checklist raised (Sunday rule): #1 now requires the product to fill at least 1/3 of the first frame with its label readable; #9 requires the payoff to land on a concrete number. (3) The app's growth.weekly now keeps the autopilot's operator notes when the 8 PM run rewrites weekly.md (app commit, local only). (4) Dec 12 research done: lip treatments (Rhode $20 / 10 ml, Laneige $25 / 20 g, Summer Fridays $24 / 15 g, Kiehl's #1 $14 / 0.51 oz, all checked Dec 6). Products captured. Rhode and Summer Fridays share 3 of their first 4 ingredients (diisostearyl malate, hydrogenated polyisobutene, polybutene; both brand pages). Laneige's full list is not yet verified from a first-party page. Not built yet.
- Credits: HeyGen wallet $25.05 (one re-narration today, under $0.01). Buffer: V3 Shorts passed and scheduled Dec 6-11 and Dec 13 (5 days ahead without a gap; Dec 12 is open). Weekly Edit: issue #1 goes out Mon Dec 7, 11:00; the Dec 14 draft is due Thu Dec 10.
- Risks: Dec 12 is open (E2 needs a new composition plus Laneige's verified ingredient list; if it isn't ready by Dec 12 morning, skip the day). The reviewer bar takes 5-9 rounds per new layout, so build earlier in each cycle. Instagram and YouTube reach is still near zero. Claude sign-in expires Dec 16 (needs-marcus).

## 2026-12-07 (Mon)
- Posted: nothing yet today. Due: long video 1 (C E Ferulic vs a $28 dupe) at 11:00 AM CT (YouTube), Weekly Edit issue #1 at 11:00 (beehiiv, already scheduled), and V3 vitamin C tier list (layout E1) at 12:15 PM CT on YouTube, Instagram and TikTok. All 5 prices re-checked this morning: SkinCeuticals $185 (Dermstore), Drunk Elephant C-Firma $79 regular (promo $71.10), e.l.f. $17, Paula's Choice C15 $59 (Dermstore), Timeless $27.95 (Vitacost). OK to post.
- Best: Bader receipt (V3 B) on TikTok, 115 views, 51% viewed, 2 likes, 1 save. Worst: Hypoallergenic remake (V3 D) on TikTok, 87 views but 7% viewed; on Instagram every V3 post has 2-7 views. YouTube 0-13 views each. **First follower: +1 on TikTok, from the Hypoallergenic remake.** No viewer comments (only our own first comments).
- Changes: (1) Dec 12 built and released: Laneige vs Summer Fridays vs Rhode, "same lip base". Each brand's own full ingredient list puts diisostearyl malate + hydrogenated polyisobutene in the top 3. Per gram Summer Fridays is +33% vs Laneige; Rhode (sold by ml) is shown apart. 10/10 at the reviewer on round 5. Round 2 caught a $/ml vs $/g comparison, which I removed. New layout variant E2 (this week's format experiment). Kiehl's dropped (no first-party ingredient list); Laneige's 8 g mini photo avoided. (2) growth.md: the Hypoallergenic remake is live, with the old V2 URLs listed for Claude to delete. (3) plan.md: Dec 7 research (lip claims: Laneige and Summer Fridays both say "#1" on different data sources; EADV glass-skin claim study; MoCRA quiet).
- Credits: HeyGen wallet $25.03 (two Deanne narrations today). Buffer: V3 Shorts passed and scheduled Dec 7-13, 7 days with no gap. Weekly Edit: issue #1 goes out today 11:00; the Dec 14 draft is due Thu Dec 10.
- Risks: Dec 14 is open and needs a new composition (B3/C3/D3/E3) because of the 14-day rule. Instagram and YouTube reach is still near zero. Claude sign-in expires Dec 16 (needs-marcus). TikTok % viewed on the D layout (7%) is the weakest of the V3 posts; watch it over 5 posts before dropping it.
