#!/usr/bin/env python3

import argparse
import configparser
import email
import imaplib
import smtplib
import ssl
import subprocess
import sys
import time
import uuid

from email.message import EmailMessage


def log(msg):
    if ARGS.verbose:
        print(msg)


def send_mail(cfg, token):
    msg = EmailMessage()

    msg["From"] = cfg["from"]
    msg["To"] = cfg["to"]
    msg["Subject"] = f"MAILCHECK {token}"

    msg.set_content(
        f"This is an automated mail delivery test.\n\nToken: {token}\n"
    )

    def _bool(key):
        return cfg.get(key, "").lower() in ("1", "true", "yes")

    use_local = _bool("smtp_local")
    use_ssl   = _bool("smtp_ssl")

    if use_local:
        sendmail = cfg.get("sendmail_path", "/usr/sbin/sendmail")
        proc = subprocess.run(
            [sendmail, "-t"],
            input=msg.as_bytes(),
            capture_output=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"sendmail exited {proc.returncode}: {proc.stderr.decode().strip()}"
            )
    elif use_ssl:
        host = cfg["smtp_host"]
        port = int(cfg.get("smtp_port", 465))
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(host, port, context=context) as smtp:
            if cfg.get("smtp_user"):
                smtp.login(cfg["smtp_user"], cfg["smtp_password"])
            smtp.send_message(msg)
    else:
        host = cfg["smtp_host"]
        port = int(cfg.get("smtp_port", 587))
        context = ssl.create_default_context()
        with smtplib.SMTP(host, port) as smtp:
            smtp.starttls(context=context)
            if cfg.get("smtp_user"):
                smtp.login(cfg["smtp_user"], cfg["smtp_password"])
            smtp.send_message(msg)

    log(f"Mail sent with token: {token}")


def connect_imap(cfg, timeout):
    imap = imaplib.IMAP4_SSL(
        cfg["imap_host"],
        int(cfg.get("imap_port", 993)),
        ssl_context=ssl.create_default_context(),
        timeout=timeout,
    )

    imap.login(
        cfg["imap_user"],
        cfg["imap_password"]
    )

    imap.select(cfg.get("imap_folder", "INBOX"))

    return imap


def find_message(imap, token):
    status, data = imap.search(None, 'SUBJECT "MAILCHECK"')

    if status != "OK":
        return None

    for msg_id in reversed(data[0].split()):
        status, msg_data = imap.fetch(msg_id, "(RFC822.HEADER)")

        if status != "OK" or not msg_data or msg_data[0] is None:
            continue

        msg = email.message_from_bytes(msg_data[0][1])

        if token in msg.get("Subject", ""):
            return msg_id

    return None


def move_message(imap, msg_id, folder):
    # COPY + DELETE + EXPUNGE avoids requiring the MOVE extension
    status, _ = imap.copy(msg_id, folder)

    if status == "OK":
        imap.store(msg_id, "+FLAGS", "\\Deleted")
        imap.expunge()
        log(f"Message moved to {folder}")
    else:
        raise RuntimeError(f"Failed to move message to {folder}")


def wait_for_delivery(cfg, token):
    timeout = int(cfg.get("timeout", 600))
    interval = int(cfg.get("interval", 10))

    deadline = time.time() + timeout

    while time.time() < deadline:
        log("Checking mailbox...")

        imap = None
        try:
            imap = connect_imap(cfg, timeout=interval)
            msg_id = find_message(imap, token)

            if msg_id:
                elapsed = timeout - int(deadline - time.time())

                log(f"Message found after {elapsed} seconds")

                move_to = cfg.get("move_to")

                if move_to:
                    move_message(imap, msg_id, move_to)

                return elapsed

        finally:
            if imap is not None:
                imap.logout()

        time.sleep(interval)

    return None


def load_config(filename):
    parser = configparser.ConfigParser()

    try:
        with open(filename) as f:
            parser.read_file(f)
    except FileNotFoundError:
        raise SystemExit(f"UNKNOWN - config file not found: {filename}")

    if not parser.sections():
        raise SystemExit(f"UNKNOWN - config file is empty or has no sections: {filename}")

    cfg = {}

    for section in parser.sections():
        cfg.update(parser[section])

    return cfg


def main():
    global ARGS

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-c",
        "--config",
        required=True,
        help="INI configuration file"
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true"
    )

    ARGS = parser.parse_args()

    cfg = load_config(ARGS.config)

    token = str(uuid.uuid4())

    try:
        send_mail(cfg, token)

        elapsed = wait_for_delivery(cfg, token)

        if elapsed is not None:
            print(f"OK - mail received after {elapsed}s")
            sys.exit(0)

        print(
            f"CRITICAL - mail not received within "
            f"{cfg.get('timeout', '600')}s"
        )
        sys.exit(1)

    except SystemExit:
        raise

    except Exception as e:
        print(f"CRITICAL - {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
