# Dec 30 — Lean pipeline (Marcus approved 08:28 CT: "do it")

Why: Dec 29 rebuild built 4 V4b Shorts under the 28-item gate, 0 passed, and the run hit the Claude usage
limit. Redo rounds are eating the budget. V4b look, accuracy and fairness rules all stay.

## 1. Round cap
- Max **2** render/review rounds per Short (was 4). Fail after round 2 = drop the topic, log it, move on.
- Do not re-render the full video to fix one frame: re-render only the failing scene(s) (per-scene files, concat).
- Run the motion audit (#27) and mid-loop check (#28) as scripts BEFORE the reviewer agent; fix mechanically first.

## 2. Format priority (cheapest proven first)
1. **S6 myth (20 s, claim open)** — lead format. Build 3 this week on different ingredients:
   vitamin C ("above 20% isn't more effective", Pinnell 2001), hyaluronic acid ("doesn't hold 1000x its
   weight in your skin"), SPF ("SPF 100 isn't double SPF 50"). Space niacinamide myth to Jan 2+.
2. **La Mer vs Olay (DV)** — scored 26/28 on Dec 29. Fix only its 2 failing items and release it first
   (franchise with our only hit). Verdict fair to La Mer.
3. Everything else (R4 retinal, S7, R1 vitamin C) only after the above are queued.
All builds: claim opening (no question hooks), first cut by 1.5 s, ≤ 35 s, takeaway card ≤ 3 s, product
packshot ≥ 180 px in every frame, big brand names, real photos, no face reused across videos within 30 days.

## 3. Release
- Next slots: La Mer/Olay as soon as it passes; S6 vitamin C; S6 SPF; niacin myth Sat Jan 2 or later; S6 HA.
- Skip any slot without a passing Short (never post old style). Log skips.

## 4. Budget guard
- One build task at a time; never hold /tmp/folio-autopilot.lock more than 4 h. If a task would exceed that,
  stop, push progress, and let the next run continue.
- If the Claude usage limit is hit, push WIP immediately and log it; the next run resumes.
