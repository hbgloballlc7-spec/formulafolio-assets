# Needs Marcus

_Rewritten Wed Dec 30 2026 (strategist review 2026-12-28 §7): exactly 3 open asks. They are all sign-ins, so they're yours. The newsletter has 1 subscriber, and these three fix the funnel._

## Open (in this order)
1. **Instagram bio link (~30 s).** In the Instagram app: Edit profile -> Links -> Add external link -> `https://theformulafolio.beehiiv.com`. Every IG caption and save card says "link in bio", and Upload-Post shows 0 profile-link taps. If the link is already there, reply "IG bio done".
2. **Paste the Jan 4 Weekly Edit (~5 min).** Copy everything below the line in `status/weekly-edit-2027-01-04.md` ("The studied-dose cheat sheet") into a new beehiiv post and schedule it for **Mon Jan 4, 11:00 AM CT**, email + web. The Lite plan blocks API posting, and no beehiiv MCP is connected in the cron session. Prices were checked Dec 30; the Jan 3 cycle re-checks them.
3. **TikTok Business Account (~1 min, free).** In TikTok: Settings and privacy -> Account -> Switch to Business Account. Then Edit profile -> Website -> `https://theformulafolio.beehiiv.com` if the field appears. A personal account needs 1,000 followers for a link, and we have 13. This is your call, because it means accepting TikTok's business terms.

## Done / superseded
- Weekly Edit #3 (`weekly-edit-2026-12-21.md`) and #4 (`weekly-edit-2026-12-28.md`) never went out. They're **superseded**: retired as stale V3 per-ml content and replaced by the Jan 4 issue.
- Older items (the YouTube audience check, pinning comments, the HeyGen listen test, the V3 decisions) are closed or FYI only. Their history is in git (`git log -p status/needs-marcus.md`).

## Reminder: Claude token renewal, ~Nov 9 2027
- The 1-year token from Dec 9 2026 expires around Dec 9 2027. Around Nov 9 2027, run `claude setup-token` and replace the token in `/home/hb/.claude_oauth_token`, `/home/hb/.claude_oauth_env`, the top of hb's crontab and `~/.bashrc`.
