# TikTok IS connected: verify and backfill (Dec 1 2026, 1:10 PM CT)
- Your log says "TikTok still not connected", but Upload-Post showed formulafolio as **3 connected** (YouTube, Instagram, TikTok "The Formula Folio - Skincare") at 8:47 AM CT. Your check probably ran earlier, or it cached the result.
- Now:
  1. Re-query the Upload-Post profile (GET users / profile formulafolio) and confirm tiktok shows connected.
  2. If today's 12:15 "Hypoallergenic" Short didn't go to TikTok, post it to TikTok today (any time before 9 PM CT).
  3. Make sure every scheduled 12:15 item from Dec 2 on includes tiktok.
- If the API really shows TikTok **not** connected, write that at the top of needs-marcus.md with the exact API response, and remove the stale TikTok item otherwise.
- Log the result in status/log.md and push.
