# Needs Marcus

## Claude Code sign-in for the daily autopilot: expires Wed Dec 16 2026, ~6:28 AM CT (added Nov 29 2026)
- The 6:00 AM CT autopilot runs Claude Code unattended on the Pro sign-in (OAuth) for user hb.
- The access token refreshes on its own, but the refresh token expires **Dec 16 2026 06:28 CT**. After that, every daily cycle fails until you sign in again.
- **Fix (one-time, ~2 min):** SSH in as hb and run `claude setup-token`, which creates a long-lived (1-year) token. Then add `CLAUDE_CODE_OAUTH_TOKEN=<token>` to hb's crontab, above the autopilot line. Or just run `claude` and `/login` again before Dec 16.
- Claude can't do this: sign-ins belong to you.

## HeyGen wallet (updated Dec 1 2026, reset)
- Thanks for the $25 top-up. Every Short is Deanne again. HeyGen retired its old video endpoint today, so narration now uses HeyGen's text-to-speech (same Deanne voice_id), at **under $0.01 per Short** instead of ~$0.43. The wallet is $25.20, which covers months of Shorts.
- **Please listen to one Short** (e.g. `/srv/folio/work/shorts/FF_Short_g1203_lamer.mp4`, Dec 3). The pitch measures the same as the old Deanne narrations, but a machine can't judge warmth.

## Connect TikTok in Upload-Post (sign-in) (added Nov 29 2026)
- TikTok is not connected, so every Short currently goes to YouTube and Instagram only. Once you connect TikTok in Upload-Post (profile `formulafolio`), it gets added to every post automatically.

## beehiiv access for The Weekly Edit (added Nov 30 2026)
- The brief says to draft each issue on Thursday and schedule it for Monday 11:00 AM CT. Issue #1 (Mon Dec 7) is already scheduled in beehiiv (Claude, Nov 30). Option B starts with the Dec 14 issue: I write it to status/weekly-edit-2026-12-14.md on Thu Dec 10.
- There is no beehiiv API key on the server, so the autopilot can't create or schedule the issue.
- **Option A:** create an API key in beehiiv (Settings -> API) and save it as `/srv/folio/secrets/beehiiv_key` (mode 600). Note that beehiiv's post-creation API may need a paid plan. If it does, don't upgrade on my account; use option B.
- **Option B (free):** I write the full issue to `status/weekly-edit-2026-12-07.md` every Thursday, and you paste it into beehiiv and schedule it (~5 min).
- Until you choose, I will do option B.

## Dec 15 launch Short "Up to 30% vs the 22% average" (TNXA-Shot): check the numbers (added Dec 1 2026)
- I re-rendered every other queued Short with the new cold open, but left this one as-is. I couldn't confirm the 30% / 22% / 59-people figures today, and one retailer (Bluemercury) lists the claim as "up to 20%".
- If the long video 2 research still holds, it posts Dec 15 as before. If not, tap Skip on it, and I'll cut a different video 2 moment for that slot.

## Pin the first comment on YouTube (optional, 10 s per video; added Dec 1 2026)
- From Dec 1, every YouTube upload gets a first comment from the channel: a question plus the Weekly Edit link.
- YouTube has no API for pinning. If you have a moment in YouTube Studio (Comments, then "..." and "Pin"), pin it on long video 1 (Dec 7) first.
  The brief asks for a pinned question on each long video, and I can't do this part myself.
