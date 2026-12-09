# Claude sign-in renewed (Dec 9 2026, ~10:00 AM CT)
- Marcus authorized `claude setup-token`. hb now has a 1-year token:
  - stored in /home/hb/.claude_oauth_token (mode 600);
  - set as CLAUDE_CODE_OAUTH_TOKEN at the top of hb's crontab and exported in ~/.bashrc;
  - tested: "TOKEN OK".
- Remove the URGENT sign-in item from needs-marcus.md. If any other unattended job (systemd timers, tmux tasks) runs `claude`, make it load the same env var.
- The next token expiry is around Dec 2027. Add a reminder to needs-marcus 30 days before.
