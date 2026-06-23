# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`mailcheck.py` — Nagios-compatible mail delivery monitoring script. Sends a test email via SMTP, then polls IMAP until the message arrives. Exits 0 with `OK - mail received after Xs` or exits 1 with `CRITICAL - ...`.

## Running

```bash
python3 mailcheck.py -c mailcheck.conf [-v]
```

Copy `mailcheck.conf.example` → `mailcheck.conf` and fill in credentials before running.

## Configuration

Single INI file, one `[mail]` section. All keys:

| Key | Default | Notes |
|-----|---------|-------|
| `from` / `to` | required | sender → recipient |
| `smtp_host` / `smtp_port` | required / 587 | STARTTLS only |
| `smtp_user` / `smtp_password` | optional | skip for open relay |
| `imap_host` / `imap_port` | required / 993 | SSL |
| `imap_user` / `imap_password` | required | |
| `imap_folder` | INBOX | folder to poll |
| `timeout` | 600 | seconds before CRITICAL |
| `interval` | 10 | poll interval seconds |
| `move_to` | — | IMAP folder to move message after receipt |

## Architecture

Single file, no dependencies beyond stdlib. Flow:

1. `main()` parses args, loads config via `load_config()` (flattens all INI sections into one dict)
2. `send_mail()` — SMTP STARTTLS, optional login, sends `EmailMessage` with UUID token in subject
3. `wait_for_delivery()` — reconnects IMAP each iteration (avoids idle timeouts), calls `find_message()` which scans subjects in reverse order for the token
4. `move_message()` — IMAP COPY + DELETE + EXPUNGE (avoids server-side MOVE extension dependency)
5. Exit codes: 0 = delivered, 1 = timeout or exception
