# Task: growth engine. Approved by Marcus in chat, Nov 29 2026, with full authority to proceed.

Context: the first two Shorts got 8–13 views each. The accounts are new and posting is too thin. Marcus wants daily content, better hooks, proper Instagram covers, and adjustments driven by what performs. Work autonomously. Do not message Marcus on Telegram. Write results to the status files below; Claude reviews them in chat.

## 1. Kit
- Run `git -C /srv/folio/kit-repo pull`. Run it as the repo owner; run it as root and git refuses ("dubious ownership").
- Read render/README.md, section "Nov 29 upgrades".
- Set FOLIO_CLIPCACHE=/srv/folio/cache/clipframes for every service that renders.
- Warm the cache by rendering one test frame for each clip.
- Every Short renders with lib/vshort.py using --cover.

## 2. Covers
- Find the Upload-Post API field for an Instagram Reel cover image (check their docs; e.g. a cover_url / thumbnail field).
- Wire it into posting so every Instagram post uploads its cover JPG.
- For the 6 launch Shorts, attach launch/covers/<file>.jpg to the matching items (same base names as the mp4s).
- Use the long videos' existing thumbnails as the covers for their Instagram crossposts, if any.
- If Upload-Post truly has no cover field, use its frame-offset option, and prepend the cover as the first 0.4 s of the video instead.

## 3. Refresh the two live Reels (Instagram only)
- Re-render P1 (CeraVe 120h) and P2 (Bora Barrier) with the new kit, using their existing narration (no new spend):
  - add a hook;
  - make at least half of the beats v_ clips;
  - add a cover.
- Post them to **Instagram only**:
  - P2 refresh: Mon Nov 30 12:15 CT
  - P1 refresh: Mon Nov 30 7:15 PM CT
- Do not re-post them to YouTube.
- Record the new Instagram URLs in status/growth.md. Claude will then remove the old two Reels by hand.

## 4. Daily Shorts, starting Tue Dec 1
- **Cadence:**
  - One Short every day at 12:15 PM CT to YouTube + Instagram. Add TikTok once it is connected; that is expected around Dec 1–3, and TikTok slots post only when connected.
  - Launch Shorts already hold Dec 8–10 and Dec 15–17. Do not double-book those days at 12:15.
  - On launch days, add the daily Short at 7:15 PM CT to YouTube only.
- **Buffer:** always keep at least 7 days rendered, QA-passed, and scheduled ahead.
- **Length and shape:** 20–35 s, with one idea per Short.
  - On screen within 1.8 s: the hook as a question or number (spec "hook").
  - Change the picture every 2–4 s.
  - End with a payoff, then "Follow for the next label".
- **Formats.** These are our own take on what is winning in skincare short-form right now. Use ideas, never copy anyone's script, footage, or on-screen text. Rotate through them:
  1. **Price-per-ml duel:** luxury product vs a lookalike, with bars.
  2. **Label word decoded:** e.g. hypoallergenic, non-comedogenic, fragrance-free vs unscented, clean, medical-grade, "clinically shown", "visibly".
  3. **Viral ingredient check:** PDRN, exosomes, tranexamic acid, peptides, snail mucin, beef tallow, rice water, retinal vs retinol. Cover what the evidence actually shows, with a ranked verdict.
  4. **Myth vs fact:** one myth per Short.
  5. **Is it worth it?** One luxury product, the Folio verdict, and the cheaper equal if one exists.
- **Rules (unchanged):**
  - Research every claim, keep the sources in the description, and check prices the same day.
  - No medical claims; "education, not medical advice".
  - AI voice line stays.
  - No third-party logos or footage.
  - No Amazon affiliate links.
  - AI faces never hold or use products; there is no host.
  - Never use the home address.
- **Approvals:** Marcus has pre-approved Shorts that pass QA, so auto-approve them.
  - A face flag that comes only from v_ portrait clips passes (decorative b-roll; see the README).
  - Any other flag (medical claim, unverified number, missing source): fix and re-render. Do not post with a flag.
  - If it can't be fixed, skip that topic and log it.
- **Spend:** use the existing voice/narration path and current plan credits only. No new subscriptions or paid upgrades. If credits would run out before Dec 18, scale back to 5 per week and log it.

## 5. Learn and adjust
- Every day at 9 PM CT, log per post to the stats table and log: views, likes, comments, shares, and (where the APIs give them) average view duration / % viewed.
- Every Sunday 8 PM CT, write status/weekly.md:
  - top 3 and bottom 3 posts, with numbers;
  - which format, hook type, length, and opening clip won;
  - what you're changing next week.
- Then shift the next week's mix toward the winners: at least 50% of slots go to the best format, and keep testing one new idea a week.
- Commit and push status/*.md via push-repo (github-ff).

## 6. Report
Write status/growth.md with:
- what changed in code;
- the cover field used;
- the P1/P2 refresh schedule;
- the next 14 days of scheduled Shorts (date, time, format, title, hook);
- the narration credits left.

Commit and push it.
