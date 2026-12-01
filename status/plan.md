# Formula Folio living plan
_Last updated: Tue Dec 1 2026, ~7:00 AM CT (autopilot)_

## Where we are
- Live: P1 + P2 (YouTube + old Reels) and the two refreshed Reels. 0 followers, 0 comments on every platform.
  The P1 refresh Reel is the first sign the hook change works: 11 views, 12.5% viewed, 72.7% skip (old P1 Reel: 7.4% viewed, 75% skip).
- Today: first daily Short, "Hypoallergenic", 12:15 PM CT (YouTube + Instagram).
- Queue: Shorts rendered, QA-passed and scheduled through **Sat Dec 19** (5/week cadence). Dec 20 is the next open day.
  Long video 1 posts Mon Dec 7, long video 2 Mon Dec 14, with launch Shorts Dec 8-10 and Dec 15-17.
- **Narration is no longer the bottleneck:** the free local voice passed QA (see "Voice" below). The HeyGen wallet still has $0.28.

## Monetization rules (checked Dec 1 2026)
- From **Feb 1 2027**, new YPP applicants need 1,000 subs + **8,000** watch hours (365 days) or **20M** Shorts views (90 days).
  Today it is 4,000 h / 10M. Source: YouTube's own Community post (support.google.com/youtube/thread/451804019), plus vidIQ and others.
  Channels already in YPP are grandfathered.
- Lower tier (fan funding, no ad revenue): 500 subs + 3 public uploads in 90 days + 3,000 watch hours or 3M Shorts views
  (support.google.com/youtube/answer/13429240). No official source says this tier changes in 2027. I couldn't confirm it stays
  the same, so I'll re-check in January.
- What follows: full YPP before Feb 1 is out of reach. Target the 500-sub tier first. Long-form watch hours are the YPP
  lever; Shorts are for discovery. The Weekly Edit is the earliest money path, so **a list subscriber is worth more than a Short view right now**.

## Voice (Nov 30 review, section 2), tested Dec 1
- Local TTS: **Kokoro v1.0** (Apache-2.0, open source, runs offline on hb-server CPU in ~25 s per Short). Voice `af_heart` at 1.1x.
  No account, no spend.
- QA: speech-to-text matched the script at 0.95-0.99 (HeyGen Shorts: 0.88-1.0). Loudness -15.0 LUFS (target -14, +-1.5). Lengths 25-30 s.
  No dropped or garbled words in the transcript.
- Trade-off: it is **not Deanne**. The voice changes between the Dec 1-13 Shorts (Deanne) and the Dec 14+ Shorts (Kokoro),
  but it never changes inside one video. The disclosure line on those posts names the right voice:
  "Narration is an AI voice (open-source Kokoro TTS)...". A machine check can't judge warmth or prosody, so Marcus should
  listen to one sample (needs-marcus.md). If he rejects it, set `growth.voice: heygen` in config.yaml.
- Verdict: passes our QA bar, logged as **voice: local** (config `growth.voice: local`). Long videos stay on Deanne/HeyGen (unchanged).

## Hooks and format (Dec 1-7 test)
- Hook text in frame 1: already true. The renderer draws it at full opacity from t=0, and I checked frame 0 of the Dec 1 Short.
- Open loop: the Dec 1-6 and Dec 11-13 Shorts now end on an on-screen "Next on the Folio: <next topic>" card. They were re-rendered
  from the paid narration at no cost. Dec 7 and Dec 8 keep the generic end card, because launch Shorts and the long video sit between them and the next daily Short.
  New local-voice scripts say the open loop out loud ("Next: three glass-skin claims to ignore.").
  I use "Next" rather than "Tomorrow" whenever a platform's next daily Short isn't the next day.
- New scripts open on the claim or the number, not on a sentence that repeats the hook.
- First comment: every YouTube upload from today's 12:15 post on gets a channel comment with one question and the Weekly Edit link
  (Upload-Post `youtube_first_comment`). **Pinning has no API**, so it stays a manual Studio step (optional, needs-marcus).
- Sun Dec 6: rank by % viewed first, views second. No second daily Short (retention is ~7-12% against a 70% bar).

## Dec 14-20 (voice: local)
| Day | Slot | Short | Format |
|---|---|---|---|
| Mon Dec 14 | 12:15 YT+IG | g1214_snail "Does Snail Mucin Work? What 10 Studies Show" (rewritten: opens on "Ten clinical studies") | viral ingredient |
| Tue Dec 15 | 7:15 PM YT | g1215_glassskin "Almost 95% of Viral Glass-Skin Videos Had a Misleading Claim" (EADV 2026, study cited only) | myth vs fact (claims audit, experiment) |
| Fri Dec 18 | 12:15 YT+IG | g1218_winterbarrier "Winter Skin Barrier in 3 Steps: What the Label Needs" (extends P2) | label word |
| Sat Dec 19 | 12:15 YT+IG | g1219_whitecast "Why Mineral Sunscreen Looks Ashy on Deeper Skin" (demographic expansion) | label word |
| Sun Dec 20 | 12:15 YT+IG | **open**: PDRN part 2 if Dec 2 beats the median, otherwise the Vaseline melasma label decode (see below) | |
Dec 16-17: the 5/week cadence skips them (launch Shorts at 12:15).

## Mix rule (from the brief)
About 60% proven winners, 30% expansions, 10% bold experiments. Until Dec 6 there is no winner data, so the
queue rotates all 5 formats (price-per-ml duel, label word decoded, viral ingredient check, myth vs fact, is it worth it?).
On Sun Dec 6 the weekly report picks the best format, and it takes 4 of 7 slots from Dec 6.

## Research: this week (Nov 29), adapted ideas for the next scripts (after a top-up)
1. **Glass skin claims check** (experiment: claims-audit format). A study presented at EADV 2026 found 95% of the
   most-viewed glass-skin TikToks carried at least one potentially misleading claim. Angle: "3 claims to ignore in a glass-skin video".
   Cite the study, not the creators. Never show their footage. Sources: personalcareinsights.com, newbeauty.com coverage, plus the EADV abstract (verify before writing).
2. **Winter barrier, 3 steps** (expansion of P2's ceramide topic, our most-viewed post). Creators are cutting routines to 3 steps for cold weather (New Engen, Nov 6 2026). Angle: what a barrier cream actually needs on the label (ceramides + cholesterol + fatty acids), price per ml.
3. **Holiday gift set math** (proven price-per-ml format, seasonal). Price per ml of a holiday set vs the full sizes. Marie Claire (Nov 15 2026) lists sets at $26-$45. Check prices the same day on brand pages.
4. **FDA adverse-event dashboard** (label/regulatory format). Serious cosmetic adverse-event reports are now searchable by product name. Angle: "you can look up your moisturizer". Verify on fda.gov first.
5. **Skin flooding vs. skin cycling** (myth vs fact, 2026 trends that are still searched).
6. `g1214_snail` (snail mucin): narrated with the local voice Dec 1, scheduled Dec 14.
7. Later demographics (30% expansion): deeper skin tones and SPF white cast, men 35+, 40+ retinoids, sensitive skin, budget seekers.

## Same-day price checks (guardrail: prices checked the day they post)
The cycle on each date verifies the on-screen prices before 12:15 PM CT. If a price is off by more than ~10% at the
regular (non-sale) price, reschedule or skip the Short (`folio.approve`) and log it.
- Fri Dec 4 `g1204_lamer_nivea`: La Mer ~$200, Nivea ~$10.
- Sat Dec 5 `g1205_bader`: Augustinus Bader Rich Cream ~$300.
- Tue Dec 8 / Wed Dec 9 `ff-v1-s1`, `ff-v1-s2`: SkinCeuticals C E Ferulic $185, Timeless $28.
- Fri Dec 11 `g1211_goodgenes`: Sunday Riley Good Genes 30 ml $85, The Ordinary Lactic Acid 30 ml $9.20.
- Mon Dec 7 long video 1 (same C E Ferulic / Timeless prices).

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
