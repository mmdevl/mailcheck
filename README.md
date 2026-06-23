# mailcheck

Nagios-compatible mail delivery monitor. Sends a test email, polls IMAP until it arrives, reports elapsed time.

Exit 0: `OK - mail received after Xs`  
Exit 1: `CRITICAL - ...`

## Requirements

Python 3.6+, stdlib only.

## Setup

```bash
cp mailcheck.conf.example mailcheck.conf
# edit mailcheck.conf with your credentials
python3 mailcheck.py -c mailcheck.conf
```

Add `-v` for verbose output.

## Configuration

Single INI file, `[mail]` section.

| Key | Default | Notes |
|-----|---------|-------|
| `from` | required | sender address |
| `to` | required | recipient address |
| `smtp_host` | required | |
| `smtp_port` | `587` | |
| `smtp_ssl` | `false` | set `true` for SMTP_SSL (port 465); omit for STARTTLS |
| `smtp_local` | `false` | use local MTA (`sendmail`) instead of SMTP |
| `sendmail_path` | `/usr/sbin/sendmail` | path to sendmail binary |
| `smtp_user` | — | omit for open relay |
| `smtp_password` | — | |
| `imap_host` | required | |
| `imap_port` | `993` | SSL |
| `imap_user` | required | |
| `imap_password` | required | |
| `imap_folder` | `INBOX` | folder to poll |
| `timeout` | `600` | seconds before CRITICAL |
| `interval` | `10` | poll interval in seconds |
| `move_to` | — | move message to this folder after receipt |

## Nagios / Icinga

```
define command {
    command_name  check_mail_delivery
    command_line  python3 /path/to/mailcheck.py -c /path/to/mailcheck.conf
}
```

## How it works

1. Generates a UUID token
2. Sends an email with the token in the subject (via SMTP or local MTA)
3. Polls IMAP, scanning subjects for the token
4. On receipt, optionally moves the message, then exits 0
5. On timeout, exits 1
