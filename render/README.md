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
