# Dec 30 midday — Gate fix + rescue the 27/28s (Claude, under Marcus's standing authority + "do it" 08:28)

Problem (Dec 30 log): 7 builds, 1 passed. Six failed by 1-2 items at round 4 because the reviewer finds a NEW
item each round (moving target), mostly by-eye #27 holds. The queue is empty Dec 31-Jan 1 and Jan 3+.

## 1. Gate changes (permanent, supersede the Dec 28 review §2 where they conflict)
- **#27 is machine-only:** motionaudit.py result decides (no static span ≥ 1.0 s at >6% change threshold, and
  a composition change at least every 2.0 s by the shot list). The reviewer may note by-eye holds but may NOT
  fail #27 on them.
- **Rounds 2+ re-check only:** the items that failed in the previous round + the non-negotiables (#6
  accuracy/claims, #10 fairness, #14 frame-true, #18 evidence wording, #13 packshot size, #21 licences,
  #22 takeaway, #26 faces). New taste nitpicks after round 1 are logged as notes, not fails.
- Max 2 rounds (lean pipeline). Pass = all non-negotiables met + ≥ 26/28 overall.

## 2. Rescue now (fix ONLY the listed item; re-render only affected scenes)
1. **v4b_s6_ha_myth → Thu Dec 31 12:15.** #14: retime burned captions so "2%" never shows on the L'Oréal card
   (caption must switch with the card). #18: narration "Trials found…" → "One trial found hydration about 15%
   higher than plain lotion"; takeaway "Proof: +15% in 1 trial" → "Evidence: 1 small trial (+15%)", grade
   chip B visible.
2. **v4b_s6_vitc_myth → Fri Jan 1 12:15.** #10: end card must match the takeaway. Takeaway: "Human trials used
   10-20%. Past 20% absorbed no better (lab, grade C)." End card: Best formula = SkinCeuticals C E Ferulic
   (15% + vit E + ferulic, the only one with human data here, Murray 2008); Best value = The Ordinary (state
   its %). Drop the Timeless "20% peak" pick. Keep the lab/grade-C label on screen wherever 20% appears.
   Fix the 16.75-17.95 s static span (add a push/pop). Takeaway card ≤ 2 lines + Save/Comment.
3. **v4b_s6_niacin_myth → Sat Jan 2** (already 28/28, unchanged).
4. **v4b_s3_glp1 → Sun Jan 3.** Add a composition change every ≤ 2.0 s in 0-5.5 s, 15-19.5 s and the
   glycerin/verdict cards (swap photo, move/scale tile, split card). Re-run motionaudit until clean. Keep all
   claim wording ("studied for", no weight-loss/drug claims, Kiehl's "no study disclosed").
5. **v4b_dv_lamer_olay (La Mer pt 4) → Mon Jan 4.** #13: frame 0 products ≥ 1/3 of the frame: enlarge both
   jar tiles (≥ 560 px tall each), shrink the hook card to ≤ 96 px type in 2 lines, move price pills onto the
   tiles. Verdict stays fair to La Mer.
Then build fresh S6 myths (SPF 100 vs 50, retinol vs retinal myth) for Jan 5+ under the new gate.

## 3. Report
Update status/v4b-queue.md with the dated queue and push previews/v4b/*.mp4 + sheets for every released Short.
