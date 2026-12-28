# Needs Marcus

## 2-minute ask list, in this order (added Tue Dec 22 2026, strategist review 2026-12-21 §7)
_Dec 28 reminder: Weekly Edit #4 is due **today, Mon Dec 28 at 11:00 AM CT** (item 3); if 11:00 has passed, send it as soon as you can. All three items are still open._
The newsletter has 1 subscriber because the only clickable paths are the Instagram bio and YouTube; Instagram caption links can't be clicked. These three fix the funnel. All are sign-in actions, so they're yours.
1. **Instagram bio link (top ask, ~30 s).** In the Instagram app: Edit profile -> Links -> Add external link -> `https://theformulafolio.beehiiv.com`. I can't read the bio headless (Instagram shows a login wall), and Upload-Post's analytics show **0 profile link taps**, so the link may be missing. From Dec 22 every Instagram caption says "Free per-ml cheat sheet every Monday: link in bio", and new save cards say "Free per-ml cheat sheet: link in bio". If the link is already there, reply "IG bio done" and I'll stop asking.
2. **TikTok Business Account (~1 min, free).** Our TikTok bio has no link (9 followers; a personal account needs 1,000 for a website link). In TikTok: Settings and privacy -> Account -> Switch to Business Account, then Edit profile -> Website -> `https://theformulafolio.beehiiv.com` if the field appears. Your call: it's free, but you accept TikTok's business terms.
3. **Paste the Weekly Edits (~5 min each), in order:**
   - **#3, now:** `status/weekly-edit-2026-12-21.md` missed its Mon Dec 21 slot. It's paste-ready to send right away; its prices were re-checked Dec 22.
   - **#4, for Mon Dec 28, 11:00 AM CT:** `status/weekly-edit-2026-12-28.md` is **ready to paste** (drafted Thu Dec 24; every price re-checked Dec 24). It leads with the 1% retinol price elevator, then the 4-line SkinCeuticals B5 label and a January moisturizer per-ml cheat sheet. Schedule it for Mon 11:00 after #3 has gone out. (#3 still doesn't show on the public site, so I'm treating it as unsent. If you already sent it, reply "#3 sent".)
   - (Optional) Pin a TikTok comment on La Mer pt 2, our top video: "Free per-ml cheat sheet every Monday: theformulafolio.beehiiv.com".

## YouTube channel check (FYI, Dec 22 2026, strategist review 2026-12-21 §6)
- Read without the Data API (there are no YouTube API credentials on the server; Upload-Post uploads for us). Results: all 25 uploads since Nov 25 answer YouTube's public oEmbed, so none is private. The last 15 (Dec 7-22) are in the channel's public RSS feed, so they're **public**; the older 10 could also be unlisted, and only Studio shows that. Every Short is **vertical** (oEmbed 113x200; renders 1080x1920) and **21-25 s**. The two long videos are 16:9. **No duplicate uploads** among the last 15, including the 2 quota retries.
- Upload-Post sends `privacyStatus=public` and `madeForKids=false` on every upload. I can't read the **channel-level** audience setting ("made for kids") without YouTube Studio. **Please check once:** YouTube Studio -> Settings -> Channel -> Advanced settings -> Audience should be "No, set this channel as not made for kids". A kids setting would explain ~5 views per Short.
- Upload-Post's shared YouTube quota failed both Dec 20 and Dec 21 at 12:15 PM, so they posted at ~2-3 AM CT on auto-retry (both are live now). That delay hurts YouTube reach. There's no free fix on our side, and any paid option needs your approval, so this is a note only.

## ~~Paste Weekly Edit #3 into beehiiv by Mon Dec 21, 11:00 AM CT (added Dec 17 2026)~~: SUPERSEDED Dec 22 by the ask list above (item 3)
- The issue is ready in status/weekly-edit-2026-12-21.md (La Mer vs Aquaphor, the marula twins, and a holiday per-ounce cheat sheet). The Lite plan blocks API posting, so it needs a paste in beehiiv (~5 min), or Claude can build it in your browser as on Dec 14.

## Claude token renewal: due ~Nov 9 2027 (reminder; added Dec 10 2026)
- Done Dec 9 2026: you ran `claude setup-token`. The 1-year token is in hb's crontab and ~/.bashrc, and (Dec 10) every folio systemd service that calls `claude` (bot, replies, /do tasks, growth, stats) loads it too, from `/home/hb/.claude_oauth_env` (mode 600). Tested from a clean service context: "TOKEN OK".
- It expires around **Dec 9 2027**. Around **Nov 9 2027**, please run `claude setup-token` again and replace the token in `/home/hb/.claude_oauth_token`, `/home/hb/.claude_oauth_env`, the top of hb's crontab and ~/.bashrc. Nothing to do until then.

## ~~TikTok bio link: needs your account settings (added Dec 15 2026, directive 2026-12-14 §7)~~: SUPERSEDED Dec 22 by the ask list above (item 2); background kept below
- TikTok's help center says a clickable website link in the bio needs **at least 1,000 followers, or a verified Business Account** (support.tiktok.com, "linking another social media account"). We have 6 followers, so no link today.
- What I did instead: the Weekly Edit link is now line 2 of every YouTube and Instagram description, and each Short's save card carries a line "Full cheat sheet: The Weekly Edit (free)" (from the Dec 22 Short on).
- **Optional, your call (sign-in + business verification are yours):** switch @theformulafolio to a Business Account in TikTok settings (free) and see whether the "Website" field appears. If it does, add https://theformulafolio.beehiiv.com.
- **Pinned TikTok comment:** Upload-Post can't post or pin TikTok comments. If you have 10 s in the app, comment "Free per-ml cheat sheet every Monday: theformulafolio.beehiiv.com" on the La Mer pt 2 video (our top post) and pin it.

## La Mer pt 3 missed Dec 14 (FYI, fixed Dec 15)
- The bot process had been running since Dec 12 6:04 AM, before that morning's safety fix (06:36). So at 12:15 on Dec 14 it still flagged the word "healing" inside the Ulta/Aquaphor source URLs and held La Mer pt 3; nothing posted. Today I restarted the bot, re-released La Mer pt 3 for Dec 15 and moved the holiday set to Mon Dec 21. The TikTok upload went out at ~6:05 AM instead of 12:15, because the old Dec 14 TikTok slot was already overdue. Lesson: restart the bot after every app fix.

## HeyGen wallet (updated Dec 1 2026, reset)
- Thanks for the $25 top-up. Every Short is Deanne again. HeyGen retired its old video endpoint today, so narration now uses HeyGen's text-to-speech (same Deanne voice_id), at **under $0.01 per Short** instead of ~$0.43. The wallet is $25.20, which covers months of Shorts.
- **Please listen to one Short** (e.g. `/srv/folio/work/shorts/FF_Short_g1203_lamer.mp4`, Dec 3). The pitch measures the same as the old Deanne narrations, but a machine can't judge warmth.

## beehiiv access for The Weekly Edit (added Nov 30 2026)
- The brief says to draft each issue on Thursday and schedule it for Monday 11:00 AM CT. Issue #1 (Mon Dec 7) is already scheduled in beehiiv (Claude, Nov 30). Option B starts with the Dec 14 issue: I write it to status/weekly-edit-2026-12-14.md on Thu Dec 10.
- **Done Dec 14:** issue #2 (Mon Dec 14) was built and scheduled in beehiiv by Claude from status/weekly-edit-2026-12-14.md (directive 2026-12-14-newsletter.md). The free Lite plan blocks posting through the API/MCP, so option B continues: issue #3 (Mon Dec 21) will be drafted Thu Dec 17.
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
