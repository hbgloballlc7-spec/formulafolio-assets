# Formula Folio Short renderer (house style)

Every Formula Folio Short must use this renderer. Look: full-bleed real photography (Unsplash, free commercial
license) with slow Ken Burns on top, the product/brand name large in the header, one big serif statement per beat
in a paper panel, a data visual where there's a number, burned captions (Inter Display), branded end card.
No gold-on-black, no text-only slides, no plain backgrounds.

    python lib/vshort.py --spec specs/<name>.json --voice <narration.m4a> --starts <sentence_starts.json> --out out.mp4

Spec: {"header": "<Brand Product>", "end_photo": key, "beats": [{"s": <sentence index>, "photo": <key in photos/>,
"focus": [x,y], "kicker": "small caps line", "text": "big statement (<44 chars)", "color": ink|teal|amber|ox,
"vis": {"type": bars|chips|stamp|rank|stat, ...}}]}  — one beat per sentence or two; change the photo every beat;
never the same photo twice in a row. Photo keys: see photos/INDEX.md. spec_* = Folio specimen cards (make new ones
for new claims), ai_* = AI bottles with Folio labels. Requires: Pillow, numpy, faster-whisper, ffmpeg with libass.

## Nov 29 2026 upgrades (approved by Marcus)
- **AI motion:** any photo key `v_<clip>` plays that AI video clip from clips/<clip>.mp4 (frames cached in
  $FOLIO_CLIPCACHE, default ~/.cache/folio_clipframes, extracted on first use). Clips: see clips/LIST.txt. Open every
  Short on a v_ clip, and use v_ clips for at least half the beats. Credited "AI-generated video". AI faces are
  decorative b-roll only: never a host, never talking to camera, never holding or using a product.
- **Hook:** spec field `"hook"` (<=28 chars, a question or a number) is drawn big over the photo for the first 1.8 s.
  Every Short needs one.
- **Cover:** `--cover cover.jpg` writes the Reel/Short cover (full-bleed photo, product name, `cover_text` big,
  `cover_sub` small; text stays inside the centre 4:5 so Instagram's grid never crops it). Optional spec fields:
  cover_photo, cover_focus, cover_text, cover_sub. Every Instagram post must upload its cover.

## V4b real-photo Shorts (directives 2026-12-28-v4-overhaul + 2026-12-28-v4b-real-photo-aesthetic)
- **Kit:** `lib/v4b.py`: every scene = a real licensed Pexels photo (`work/v4b/hires/<id>.jpg`, credits in status/photo-credits.md),
  warm grade with cream shadow lift, Ken Burns push/pan (`Shot`), match-cut push + dissolve between scenes; frosted-glass cards
  (`glass`, dark or cream), packshots on white studio tiles with a BRAND plate (`tile(..., brand, product)`, V4b §10), annotation on
  the photo (`ring`, `line`, `glow`), grade chips A/B/C (`chip`), dose `gauge`, film grain. All text goes through v3 `text()`; brand
  plates go through v3 `tile_label()` (audited against §10: BRAND caps >= 44 px font, product name <= 30 px) instead of the 64 px floor.
- **Layouts:** `R1` result-first "Want this?" (`lib/v3_r1.py`), `S2B` label translator (`lib/v3_s2b.py`), `S6B` myth in 20 s
  (`lib/v3_s6b.py`). Each ends on the cream YOUR TAKEAWAY card (§7).
- **Spec additions:** `v4` (S1..S6 gate items), `v4b` (V4b gate), `photos` {scene: pexels id}, `faces` [face ids], `concern`,
  `a/b/c` {slug, brand, product, price, price_ok}, `sources`, `claims`, `cap_margin` / `cap_back` (lower, see-through caption box).
- **Gate (review.py, spec `v4b`):** 26 items = 14 V3 items (1-3, 13, 16 reworded for the photo look) + V4 #15-#18 + V4b #19-#26.
  Pass = 25/26 with #6, #7, #10-#14, the format's V4 items and #19-#26 all met. Ledger: photos 14 days, hero photo + faces 30 days.
- The drawn-panel V4 kit (v4sci.py, v3_s1/s2/s6.py) was discarded Dec 28 (archive/v4-drawn-discarded/).
