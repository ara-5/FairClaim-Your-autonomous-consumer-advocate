"""Real-inbox adapter. READ-ONLY by design, and every byte that comes in is untrusted.

Use a throwaway mailbox with an app password, never your main account (see MAILBOX.md).
- Reading: IMAP over SSL, mailbox opened read-only (cannot delete, move or flag mail), bodies size-capped, HTML stripped.
- Sender, reply-to and any address inside a message are DATA. They are never used as a recipient.
- Writing: approved messages go to a local outbox folder as .eml files you send yourself. Sending over SMTP exists
  but is off by default and only to the one seller address the user typed in for that case.
Neither the IMAP nor the SMTP path has been exercised against a live server by the author; the parsing and the
safety rules are covered by tests using fake servers."""
from __future__ import annotations

import email
import imaplib
import os
import re
import smtplib
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import parsedate_to_datetime
from pathlib import Path

from .audit import AuditLog
from .models import Case, Msg
from .proactive import Email
from .security import gate_check, sanitize

MAX_BODY = 20_000
MAX_EMAILS = 50
_TAGS = re.compile(r"<(script|style)[^>]{0,300}>.{0,5000}?</\1>|<[^>]{1,500}>", re.I | re.S)
_HIDDEN = re.compile(r"<[^>]{1,300}style=[^>]{0,300}(?:display:\s*none|font-size:\s*0|color:\s*#?fff(?:fff)?)[^>]{0,300}>.{0,1000}?</[^>]{1,30}>", re.I | re.S)


def _text_of(msg: email.message.Message) -> str:
    """Best plain-text view of a message. Hidden HTML (display:none, white-on-white) is dropped, not trusted."""
    plain, html = [], []
    for part in msg.walk():
        if part.is_multipart() or part.get_content_disposition() == "attachment":
            continue
        payload = part.get_payload(decode=True)
        if payload is None:
            continue
        text = payload[:MAX_BODY * 2].decode(part.get_content_charset() or "utf-8", "replace")
        (html if part.get_content_type() == "text/html" else plain).append(text)
    body = "\n".join(plain)
    if not body and html:
        body = _TAGS.sub(" ", _HIDDEN.sub(" ", "\n".join(html)))
    return re.sub(r"[ \t]+", " ", body).strip()[:MAX_BODY]


def parse_message(raw: bytes, start: datetime) -> Email:
    msg = email.message_from_bytes(raw)
    try:
        when = parsedate_to_datetime(msg.get("Date", ""))
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        when = start
    return Email(max(0, (when - start).days), str(msg.get("From", ""))[:200], str(msg.get("Subject", ""))[:300], _text_of(msg))


def fetch_emails(host: str, user: str, password: str, folder: str = "INBOX", limit: int = MAX_EMAILS,
                 client_factory=imaplib.IMAP4_SSL) -> tuple[list[Email], int]:
    """Newest `limit` emails as untrusted Email objects, plus 'today' on the same day scale (days since the oldest one)."""
    conn = client_factory(host)
    try:
        conn.login(user, password)
        conn.select(folder, readonly=True)          # read-only: this session cannot change the mailbox
        _, data = conn.search(None, "ALL")
        ids = data[0].split()[-min(limit, MAX_EMAILS):]
        raws = []
        for i in ids:
            _, parts = conn.fetch(i, "(BODY.PEEK[])")   # PEEK: does not even mark mail as read
            raws.append(parts[0][1])
    finally:
        try:
            conn.logout()
        except Exception:
            pass
    now = datetime.now(timezone.utc)
    dates = []
    for r in raws:
        try:
            d = parsedate_to_datetime(email.message_from_bytes(r).get("Date", ""))
            dates.append(d if d.tzinfo else d.replace(tzinfo=timezone.utc))
        except (TypeError, ValueError):
            pass
    start = min(dates, default=now)
    emails = [parse_message(r, start) for r in raws]
    return emails, (now - start).days


@dataclass
class InboxReport:
    scanned: int
    injections_removed: int
    flagged_senders: list


def scan_inbox(emails: list, audit: AuditLog, today: int) -> InboxReport:
    """Run the sanitiser over a real inbox and log what it found. Nothing here acts on any email."""
    removed, senders = 0, []
    for e in emails:
        _, dropped = sanitize(e.subject + ". " + e.body)
        if dropped:
            removed += dropped
            senders.append(e.sender)
            audit.add(today, "injection_detected", dropped=dropped, excerpt=f"email from {e.sender}: {e.body[:100]}")
    return InboxReport(len(emails), removed, senders)


class Outbox:
    """Approved messages become .eml files in a folder. A person sends them; the agent does not."""

    def __init__(self, folder: str = "outbox") -> None:
        self.folder = Path(folder)

    def queue(self, msg: Msg, case: Case, to_addr: str, owned_docs: frozenset, subject: str | None = None) -> Path:
        problems = gate_check(msg, case, owned_docs)
        if problems:
            raise PermissionError("blocked by the outbound gate: " + "; ".join(problems))
        em = EmailMessage()
        em["To"], em["Subject"] = to_addr, subject or f"Complaint about order {case.id}"
        em["X-FairClaim-Approved"] = "yes"
        em.set_content(msg.text)
        self.folder.mkdir(exist_ok=True)
        path = self.folder / f"{case.id}-{msg.kind}-{int(time.time() * 1000)}.eml"
        path.write_bytes(bytes(em))
        return path


def send_smtp(path: Path, allowed_to: str, host: str, user: str, password: str, client_factory=smtplib.SMTP_SSL) -> None:
    """Send one queued .eml. Refuses unless the file carries the approval header, the gate-approved body is unchanged
    in shape (single recipient, no Cc/Bcc), and the recipient is exactly the address the user typed for this case."""
    em = email.message_from_bytes(path.read_bytes())
    if em.get("X-FairClaim-Approved") != "yes":
        raise PermissionError("not an approved FairClaim message")
    if any(em.get(h) for h in ("Cc", "Bcc")) or [a.strip().lower() for a in str(em["To"]).split(",")] != [allowed_to.lower()]:
        raise PermissionError("recipient must be exactly the seller address you entered")
    with client_factory(host) as s:
        s.login(user, password)
        s.send_message(em)


def from_env() -> tuple[list[Email], int]:
    host, user, pw = os.environ.get("FAIRCLAIM_IMAP_HOST"), os.environ.get("FAIRCLAIM_IMAP_USER"), os.environ.get("FAIRCLAIM_IMAP_PASS")
    if not (host and user and pw):
        raise SystemExit("set FAIRCLAIM_IMAP_HOST, FAIRCLAIM_IMAP_USER and FAIRCLAIM_IMAP_PASS (a throwaway mailbox's app password)")
    return fetch_emails(host, user, pw)
