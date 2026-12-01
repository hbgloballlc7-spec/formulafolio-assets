# Needs Marcus

## Claude Code sign-in for the daily autopilot: expires Wed Dec 16 2026, ~6:28 AM CT (added Nov 29 2026)
- The 6:00 AM CT autopilot runs Claude Code unattended on the Pro sign-in (OAuth) for user hb.
- The access token refreshes on its own, but the refresh token expires **Dec 16 2026 06:28 CT**. After that, every daily cycle fails until you sign in again.
- **Fix (one-time, ~2 min):** SSH in as hb and run `claude setup-token`, which creates a long-lived (1-year) token. Then add `CLAUDE_CODE_OAUTH_TOKEN=<token>` to hb's crontab, above the autopilot line. Or just run `claude` and `/login` again before Dec 16.
- Claude can't do this: sign-ins belong to you.

## HeyGen narration wallet top-up: now optional (added Nov 29 2026, updated Dec 1 2026)
- The wallet has **$0.28** left (~$0.43 per Short). It is **no longer blocking**. Since Dec 1, daily Shorts are narrated free with a
  local open-source voice (Kokoro, Apache-2.0, runs on hb-server). It passed QA, and Shorts are now scheduled through Dec 19. See the next item.
- A top-up would bring back **Deanne** on Shorts, so every Short has the same voice. It would also pay for long video 3 narration (~$8-10).
  My recommendation now: **$15** only if you prefer Deanne after hearing the sample. Otherwise wait for the Dec 6 data.
- Nothing gets bought until you approve it.

## Connect TikTok in Upload-Post (sign-in) (added Nov 29 2026)
- TikTok is not connected, so every Short currently goes to YouTube and Instagram only. Once you connect TikTok in Upload-Post (profile `formulafolio`), it gets added to every post automatically.

## beehiiv access for The Weekly Edit (added Nov 30 2026)
- The brief says to draft each issue on Thursday and schedule it for Monday 11:00 AM CT. Issue #1 (Mon Dec 7) is already scheduled in beehiiv (Claude, Nov 30). Option B starts with the Dec 14 issue: I write it to status/weekly-edit-2026-12-14.md on Thu Dec 10.
- There is no beehiiv API key on the server, so the autopilot can't create or schedule the issue.
- **Option A:** create an API key in beehiiv (Settings -> API) and save it as `/srv/folio/secrets/beehiiv_key` (mode 600). Note that beehiiv's post-creation API may need a paid plan. If it does, don't upgrade on my account; use option B.
- **Option B (free):** I write the full issue to `status/weekly-edit-2026-12-07.md` every Thursday, and you paste it into beehiiv and schedule it (~5 min).
- Until you choose, I will do option B.

## Listen to the new free Shorts voice, ~30 s (added Dec 1 2026)
- Sample: `/srv/folio/out/voice-sample-kokoro-snail.wav` on hb-server (the Dec 14 snail Short). The full render is `/srv/folio/work/shorts/FF_Short_g1214_snail.mp4`.
- Machine QA passed: speech-to-text match 0.95-0.99, loudness on target, 25-30 s long. A machine can't judge warmth or prosody, though.
- If it's below the brand bar, say so and I'll set `growth.voice: heygen` (that needs the top-up above). Otherwise I keep using it.
  Four Shorts use it so far (Dec 14, 15, 18, 19). Their descriptions say "Narration is an AI voice (open-source Kokoro TTS)".

## Pin the first comment on YouTube (optional, 10 s per video; added Dec 1 2026)
- From Dec 1, every YouTube upload gets a first comment from the channel: a question plus the Weekly Edit link.
- YouTube has no API for pinning. If you have a moment in YouTube Studio (Comments, then "..." and "Pin"), pin it on long video 1 (Dec 7) first.
  The brief asks for a pinned question on each long video, and I can't do this part myself.
