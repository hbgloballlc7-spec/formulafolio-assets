# Task: install the daily autopilot (approved by Marcus, Nov 29 2026)

Do this after TASK_GROWTH.md has finished. If it is still running, wait for it.

1. Install a cron entry for user hb: `0 6 * * *` (America/Chicago). It runs, with flock so runs never overlap:

   `cd /srv/folio/app && /home/hb/.local/bin/claude -p "Run today's Formula Folio autopilot cycle exactly as /srv/folio/kit-repo/directives/AUTOPILOT.md says. Work autonomously." --dangerously-skip-permissions >> /srv/folio/logs/autopilot.log 2>&1`

   Use `TZ=America/Chicago` in the crontab (or convert to UTC).
2. Rotate autopilot.log weekly (logrotate, keep 8).
3. Run one cycle now as a test. Confirm it writes status/plan.md and status/log.md and pushes them.
4. Make sure Claude Code stays authenticated for unattended runs. If its auth will expire, write that into status/needs-marcus.md.
5. Report in status/autopilot.txt: the cron line, the test cycle result, and anything blocking. Then commit and push.
