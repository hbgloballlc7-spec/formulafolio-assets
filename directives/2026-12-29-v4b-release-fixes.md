# Dec 29 — V4b release fixes (do FIRST in the 6 AM run, before anything else)

Read status/v4b-queue.md (release order set by Marcus Dec 28 15:24) and /srv/folio/app/V4B_RELEASE_NOTE.md.

1. **Protini must post today.** `v3-v4b_s2_protini` and `v3-v4b_s6_niacin_myth` have an empty DB `fact`,
   so `bot.final_text` would HOLD them. Set `fact` on every V4b row from its spec / on-screen numbers
   (Protini: "First peptide is line 10 of 58; 11 of 58 lines are brand actives; 2 of 9 peptides have
   small human studies"; myth: "Studies used 2-5% niacinamide; no trial compares 20% vs 5%; $2.95/ml vs
   $0.14/ml"). Run final_text for both and confirm it returns text, not HOLD.
2. **Schedule + resume:** Protini Tue Dec 29 12:15 YT/TikTok, 18:30 IG. Resume auto-post for V4b items
   ONLY (no V3/older item may be re-queued). Wed Dec 30: the best passing new V4b topic (not
   niacinamide). Niacin myth no earlier than Sat Jan 2.
3. **YouTube R1 re-send:** confirm the 02:20 one-shot re-send of v4b_r1_niacinamide went live; log the URL.
   If it failed again, retry after the 12:15 Protini YT upload succeeds (quota permitting).
4. **Rebuild (v4b-go §2-§5):** if the ffgo task finished, push all passing V4b Shorts + contact sheets to
   previews/v4b/ and fill status/v4b-queue.md with the next 14 days (title, format, brands, takeaway,
   review score). If ffgo died or is stuck, continue it in this run.
5. **Early performance:** pull 12h/24h stats for v4b_r1_niacinamide (TikTok views, avg watch %, saves,
   shares; IG views/saves) and add a line to status/scorecard.md comparing against La Mer pt 2
   (3,363 views, 30% viewed) and the V3 median.
Push when done; log each step in status/log.md.
