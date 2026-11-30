# Needs Marcus

## Claude Code sign-in for the daily autopilot: expires Wed Dec 16 2026, ~6:28 AM CT (added Nov 29 2026)
- The 6:00 AM CT autopilot runs Claude Code unattended on the Pro sign-in (OAuth) for user hb.
- The access token refreshes on its own, but the refresh token expires **Dec 16 2026 06:28 CT**. After that, every daily cycle fails until you sign in again.
- **Fix (one-time, ~2 min):** SSH in as hb and run `claude setup-token`, which creates a long-lived (1-year) token. Then add `CLAUDE_CODE_OAUTH_TOKEN=<token>` to hb's crontab, above the autopilot line. Or just run `claude` and `/login` again before Dec 16.
- Claude can't do this: sign-ins belong to you.

## HeyGen narration wallet top-up (new spend, needs your OK) (added Nov 29 2026)
- The wallet has **$0.28** left. Each Short costs ~$0.43 to narrate (~$1 per narrated minute).
- Shorts are scheduled through **Sun Dec 13**. After that the channel goes quiet, except for long video 2 and its launch Shorts (Dec 14-17).
- Options: **$15** covers ~5 weeks at 5 Shorts/week. **$25** covers a Short a day for ~8 weeks. **$35** covers that plus one new long video (~8-10 min of narration).
- My recommendation: $25 now. Decide on a long-video budget after the Dec 6 data.
- Nothing gets bought until you approve it. Top-ups go through your HeyGen account (payment details are yours).

## Connect TikTok in Upload-Post (sign-in) (added Nov 29 2026)
- TikTok is not connected, so every Short currently goes to YouTube and Instagram only. Once you connect TikTok in Upload-Post (profile `formulafolio`), it gets added to every post automatically.

## beehiiv access for The Weekly Edit (added Nov 30 2026)
- The brief says to draft each issue on Thursday and schedule it for Monday 11:00 AM CT. The first one is due Mon Dec 7.
- There is no beehiiv API key on the server, so the autopilot can't create or schedule the issue.
- **Option A:** create an API key in beehiiv (Settings -> API) and save it as `/srv/folio/secrets/beehiiv_key` (mode 600). Note that beehiiv's post-creation API may need a paid plan. If it does, don't upgrade on my account; use option B.
- **Option B (free):** I write the full issue to `status/weekly-edit-2026-12-07.md` every Thursday, and you paste it into beehiiv and schedule it (~5 min).
- Until you choose, I will do option B.
