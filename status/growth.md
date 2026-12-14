# Growth engine: status (Nov 29 2026)

Task: `launch/TASK_GROWTH.md`. Steps 1-6 are done, with one limit: the HeyGen API wallet. It covered 12 narrations, so 11 new Shorts are scheduled through Dec 13 (details below).

## What changed in code (`/srv/folio/app`, commits d4572cd, 24f353e, 64d1708 + this report)
- **Kit:** pulled; `FOLIO_CLIPCACHE=/srv/folio/cache/clipframes` is set on every rendering unit (folio-bot, -ingest, -shorts-launch, -task, -growth-*). The cache is warm: one test frame was rendered for each of the 28 clips (`work/growth/warm/`).
- **House rules (`folio/house.py`):**
  - `v_<clip>` keys are valid photo keys.
  - Every spec needs a `hook` (a question or a number, max 28 chars), must open on a v_ clip, and needs v_ clips on at least half its beats.
  - New check: stamp text too wide for the frame.
  - Split beats (`"at"`): a new picture mid-sentence, to keep the 2-4 s cadence.
  - `render()` always runs `vshort --cover`.
  - A face flag that comes only from the `v_portrait*` clips passes. A face anywhere else still holds.
- **Clip audit:** contact sheet plus the frame detector on all 28 clips. No third-party labels. Blocklisted: v_dryskin and v_patch (nudity-check false positives), v_mirror (face on a non-portrait clip), v_pump (false positive inside a Ken Burns crop, found in the P2 refresh). Details: `kit-audit.md`.
- **Instagram covers:** `upload.py` and `bot.py` send each item's cover JPG with every Instagram post. The 6 launch Shorts got `launch/covers/<same base name>.jpg` (`python -m folio.launch covers`). The long videos are YouTube-only, so they have no Instagram crossposts and need no cover.
- **Planner:** `post.cap_overrides` allows 2 Instagram posts on Nov 30 (the two refreshes) and 2 YouTube posts on launch days (12:15 launch Short plus the 7:15 PM daily Short). These apply only at post time; the planner for cut Shorts ignores them.
- **`folio/growth.py`:**
  - calendar;
  - `make` (narrate, render, QA, auto-approve). QA covers: 20-35 s, picture change at most every 4.5 s, outro, sources in the description, no Amazon links, plus every existing check;
  - P1/P2 refresh;
  - 9 PM stats;
  - Sunday `weekly.md` and next week's mix (at least 50% best format, plus 1 new idea);
  - daily refill to keep 7 days ahead.
- **New timers:** `folio-growth-stats` (9 PM CT), `folio-growth-weekly` (Sun 8 PM CT), `folio-growth-refill` (5:30 AM CT).
- **Stats:** `post_stats` gained `pct_viewed`, `skip_rate` and `duration_s`. `stats.py` now inserts by column name.
- **Telegram:** no messages sent. Growth Shorts never get cards, and held growth items stay out of the 9 AM digest; they are logged in `work/growth/log.md`. The bot still sends its usual "posted" result notes.

## Cover field used
Upload-Post **`cover_image`**: binary JPEG, max 8 MB, Instagram section of the upload-video docs. `cover_url` takes precedence if both are given, and `thumb_offset` is the frame-offset alternative. Upload-Post has a real cover field, so no video got a prepended cover frame.

## P1/P2 refresh (Instagram only, not YouTube)
Both were re-rendered from the existing narration (no new spend). Each has a hook, 7 of 11 (P1) and 9 of 13 (P2) beats are v_ clips, and each has a cover. Both passed QA.
P2 keeps Marcus's earlier approval of the "Clinically proven" narration flag, because it is the same audio he approved.
<!-- refresh-urls -->
- P2 refresh (`ff-p2r`), Instagram only, 2026-11-30 12:15 CT: **https://www.instagram.com/reel/DgYCDatht9e/** - replaces the old Reel https://www.instagram.com/reel/DgLJr9zOMU7/ (removed Dec 1 2026; no longer tracked)
- P1 refresh (`ff-p1r`), Instagram only, 2026-11-30 19:15 CT: **https://www.instagram.com/reel/DgYxvWnqmoF/** - replaces the old Reel https://www.instagram.com/reel/DgQTRXLBRV-/ (removed Dec 1 2026; no longer tracked)
<!-- /refresh-urls -->
The new Instagram URLs fill in here automatically after the 9 PM CT stats run on Nov 30. Then Claude removes the two old Reels by hand.

## Next 14 days of daily Shorts (all rendered, QA-passed, approved, scheduled)
TikTok gets added automatically once it is connected (it is not connected tonight). Launch days Dec 8-10 also carry the launch Short at 12:15 PM on every platform.

| Date | Time | Platforms | Format | Title | Hook (first 1.8 s) | Length |
|---|---|---|---|---|---|---|
| Tue Dec 01 | 12:15 PM CT | YouTube + Instagram | Label word decoded | "Hypoallergenic" Has No Federal Definition. Here's Why | Hypoallergenic means what? | 30.5 s |
| Wed Dec 02 | 12:15 PM CT | YouTube + Instagram | Viral ingredient check | PDRN "Salmon DNA" Skincare: What the Evidence Actually Shows | Salmon DNA on your face? | 28.3 s |
| Thu Dec 03 | 12:15 PM CT | YouTube + Instagram | Myth vs fact | Is a Higher % Vitamin C Serum Better? The 20% Ceiling | More vitamin C is better? | 24.8 s |
| Fri Dec 04 | 12:15 PM CT | YouTube + Instagram | Price-per-ml duel | $200 La Mer vs $10 Nivea: Same 3 Ingredients After the First | $200 or $10? | 35.1 s |
| Sat Dec 05 | 12:15 PM CT | YouTube + Instagram | Is it worth it? | $300 Augustinus Bader Rich Cream: Is It Worth It? | $300 cream. Worth it? | 33.3 s |
| Sun Dec 06 | 12:15 PM CT | YouTube + Instagram | Label word decoded | "Non-Comedogenic" Has No Legal Definition | Non-comedogenic, says who? | 26.6 s |
| Mon Dec 07 | 12:15 PM CT | YouTube + Instagram | Viral ingredient check | Retinal vs Retinol: One Letter, One Step Closer | Retinal or retinol? | 29.4 s |
| Tue Dec 08 | 7:15 PM CT | YouTube | Myth vs fact | Skip Sunscreen on Cloudy Days? Up to 80% of UV Gets Through | Skip SPF when it's cloudy? | 21.5 s |
| Wed Dec 09 | - | - | - | *5/week cadence (credits); launch Short still posts at 12:15* | | |
| Thu Dec 10 | - | - | - | *5/week cadence (credits); launch Short still posts at 12:15* | | |
| Fri Dec 11 | 12:15 PM CT | YouTube + Instagram | Price-per-ml duel | $85 Good Genes vs $9.20 Lactic Acid: The Price-per-ml Gap | $85 or $9.20? | 31.7 s |
| Sat Dec 12 | 12:15 PM CT | YouTube + Instagram | Myth vs fact | Does Steam Open Your Pores? Pores Have No Muscles | Steam opens your pores? | 20.2 s |
| Sun Dec 13 | 12:15 PM CT | YouTube + Instagram | Label word decoded | "Unscented" vs "Fragrance-Free": Not the Same Thing | Unscented = fragrance-free? | 23.9 s |
| Mon Dec 14 | - | - | - | *not made: HeyGen wallet empty (script g1214_snail written + checked, narration needs ~$0.43)* | | |

Buffer: **13 days** ahead (Dec 1-13).

## Narration credits left
HeyGen API wallet: **$0.28** (started at $5.00). This run used $4.72 for 12 narrations, about $1.00 per narrated minute, or ~$0.43 per Short.
- That is below one more narration, and far short of a Short a day to Dec 18. Per the task, the cadence is now **5/week** (logged in `work/growth/log.md`): every non-launch day plus the first launch day of each week.
- Even at 5/week, the credits ran out after Dec 13. **Dec 14 (`g1214_snail`, written and checked) and anything from Dec 15 on need a wallet top-up.** That's Marcus's call, since it's new spend.
- The refill timer won't research or write new Shorts while the wallet can't pay for them.

## Notes
- Every Short has its sources in the description, prices checked Nov 29 2026, the AI-voice/education line, and no Amazon links. There is no host, and AI faces appear only as decorative b-roll.
- Held, then fixed and re-rendered with no new spend (`work/growth/log.md`):
  - P2 refresh: nudity false positive on v_pump; swapped the clip.
  - Dec 4: 37.7 s long. Voice tempo raised to 1.08x and one sentence split across two pictures.
  - Dec 5, Dec 8, Dec 11: one picture each held over 4.5 s; split beats.
  - Dec 12: 19.2 s long. Tempo lowered to 0.94x.
  - Dec 3: replaced an illustrative bar chart with the paper's single number (20%).
  - Dec 4: title and cover corrected to "same 3 ingredients after the first".
- Live Reels, baseline before the change: Instagram average view 2.4-2.7 s (6.7-7.4% viewed), skip rate 75-88%. That is why every Short now leads with the hook.

## V3 remakes live: old V2 posts ready to delete by hand (autopilot, Dec 7 2026)
- **Hypoallergenic remake live (Sun Dec 6, 12:15 CT):** YouTube https://www.youtube.com/watch?v=WJIhPMCY71c · Instagram https://www.instagram.com/reel/Dgnebd_qKNY/ · TikTok https://www.tiktok.com/@theformulafolio/video/7716256258688339214
  - Old V2 "Hypoallergenic" (Dec 1) to delete: YouTube https://www.youtube.com/watch?v=QwbRBKRAmWs · Instagram https://www.instagram.com/reel/DgamjWZBSl-/ · TikTok https://www.tiktok.com/@theformulafolio/video/7714400896871943438
  - Note: the old TikTok has 95 views vs the remake's 87 (7% viewed), and the old post brought no follows; the remake brought our first TikTok follow.
- **PDRN remake live (Sun Dec 13; TikTok 12:15, YouTube + Instagram 6:30 PM CT):** YouTube https://www.youtube.com/watch?v=f12hs3t92GQ · Instagram https://www.instagram.com/reel/Dg6K5jXhf6K/ · TikTok https://www.tiktok.com/@theformulafolio/video/7718853872923495694
  - Old V2 "PDRN" (Dec 2) to delete: YouTube https://www.youtube.com/watch?v=cR_SKKibhcg · Instagram https://www.instagram.com/reel/DgdLTIZAGN8/ · TikTok https://www.tiktok.com/@theformulafolio/video/7714771865725652238
  - Note (Dec 14, 6 AM): the remake already beats the old post on TikTok (157 views at 22% viewed vs 104 at 16%).
