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
