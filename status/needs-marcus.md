# Needs Marcus

## Claude token renewal: due ~Nov 9 2027 (reminder; added Dec 10 2026)
- Done Dec 9 2026: you ran `claude setup-token`. The 1-year token is in hb's crontab and ~/.bashrc, and (Dec 10) every folio systemd service that calls `claude` (bot, replies, /do tasks, growth, stats) loads it too, from `/home/hb/.claude_oauth_env` (mode 600). Tested from a clean service context: "TOKEN OK".
- It expires around **Dec 9 2027**. Around **Nov 9 2027**, please run `claude setup-token` again and replace the token in `/home/hb/.claude_oauth_token`, `/home/hb/.claude_oauth_env`, the top of hb's crontab and ~/.bashrc. Nothing to do until then.

## HeyGen wallet (updated Dec 1 2026, reset)
- Thanks for the $25 top-up. Every Short is Deanne again. HeyGen retired its old video endpoint today, so narration now uses HeyGen's text-to-speech (same Deanne voice_id), at **under $0.01 per Short** instead of ~$0.43. The wallet is $25.20, which covers months of Shorts.
- **Please listen to one Short** (e.g. `/srv/folio/work/shorts/FF_Short_g1203_lamer.mp4`, Dec 3). The pitch measures the same as the old Deanne narrations, but a machine can't judge warmth.

## beehiiv access for The Weekly Edit (added Nov 30 2026)
- The brief says to draft each issue on Thursday and schedule it for Monday 11:00 AM CT. Issue #1 (Mon Dec 7) is already scheduled in beehiiv (Claude, Nov 30). Option B starts with the Dec 14 issue: I write it to status/weekly-edit-2026-12-14.md on Thu Dec 10.
- There is no beehiiv API key on the server, so the autopilot can't create or schedule the issue.
- **Option A:** create an API key in beehiiv (Settings -> API) and save it as `/srv/folio/secrets/beehiiv_key` (mode 600). Note that beehiiv's post-creation API may need a paid plan. If it does, don't upgrade on my account; use option B.
- **Option B (free):** I write the full issue to `status/weekly-edit-2026-12-07.md` every Thursday, and you paste it into beehiiv and schedule it (~5 min).
- Until you choose, I will do option B.

## ~~Dec 15 launch Short "Up to 30% vs the 22% average" (TNXA-Shot)~~: OBSOLETE (Dec 8 2026)
- V2 is retired, so this Short will never post. Nothing to do.

## Pin the first comment on YouTube (optional, 10 s per video; added Dec 1 2026)
- From Dec 1, every YouTube upload gets a first comment from the channel: a question plus the Weekly Edit link.
- YouTube has no API for pinning. If you have a moment in YouTube Studio (Comments, then "..." and "Pin"), pin it on long video 1 (Dec 7) first.
  The brief asks for a pinned question on each long video, and I can't do this part myself.

## V3 overhaul: three decisions (added Dec 3 2026; long videos released Dec 4 per directive 2026-12-03-release-long-videos.md)
- **Third-party logos.** The standing guardrail says "no third-party logos". V3 now shows real retailer/brand packshots with the brand on the label, as commentary/review, credited "Product image: <retailer>, captured <date>". I'm treating the Dec 3 directive as your decision on this. If a brand objects, the Short comes down the same day and gets logged here.
- **Retailer blocking.** Sephora, Macy's, CVS and Walgreens refuse headless capture. Target and Walmart show a "press & hold, are you human" check, which I won't get around. I capture from Bluemercury, Dermstore, Ulta and the brand sites instead. When the price comes from a retailer I couldn't capture (NIVEA at Target), the on-screen credit names both sources. Note that Sephora's price can differ from the source I capture.
- **"No layout variant repeats within 14 days."** If a "layout variant" is one of the 5 layouts, only 5 posts fit in any 14 days. I'm treating it as layout + composition (for example A1 dark duel, A2 mirrored/light duel), so the rule bites on exact repeats while daily posting stays possible. Tell me if you meant it literally.
