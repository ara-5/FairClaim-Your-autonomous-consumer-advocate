"""Exportable case file: everything the user needs to hand to a regulator, built only from the audit log."""
from __future__ import annotations

import html
import re

from .audit import AuditLog

STATUS_NOTE = {
    "verified": "confirmed by a document or the bank ledger",
    "claimed": "a statement by you or the other party, not independently confirmed",
    "uncertain": "unresolved or inferred",
}


def build_markdown(audit: AuditLog, case, outcome: str, route: str) -> str:
    L = [f"# Case file: order {case.id}", "",
         f"- Merchant: {case.merchant}", f"- Amount: AED {case.amount:.0f}", f"- Issue: {case.issue.replace('_', ' ')}",
         f"- Route chosen: {route.replace('_', ' ')}", f"- Outcome: **{outcome}**",
         "- Prepared by software acting for the consumer. This is not legal advice and no outcome is guaranteed.", ""]

    facts = [e for e in audit.entries if e["event"] == "fact"]
    latest = {}
    for e in facts:
        latest[e["data"]["key"]] = e
    L += ["## Facts and how well they are supported", "", "| Fact | Status | Source |", "|---|---|---|"]
    for e in latest.values():
        d = e["data"]
        L.append(f"| {d['value']} | {d['status']} ({STATUS_NOTE[d['status']]}) | {d['source']} |")

    assessments = [e for e in audit.entries if e["event"] == "assessment"]
    if assessments:
        a = assessments[-1]["data"]
        L += ["", f"## How strong is this case? **{a['level']}**", ""]
        L += [f"- {'+' if r['good'] else '-'} {r['text']}" for r in a["reasons"]]
        if a["next_steps"]:
            L += ["", "What would strengthen it:"] + [f"- {n['text']}" for n in a["next_steps"]]
        L += ["", "A transparent checklist, not a prediction: the weights are judgment calls, not fitted to real outcomes."]

    L += ["", "## Timeline", ""]
    for e in audit.entries:
        d, day = e["data"], e["day"]
        ev = e["event"]
        if ev == "sent":
            L.append(f"- Day {day}: sent **{d['kind']}** with {', '.join(d['attachments']) or 'no attachments'}: \"{d['text']}\"")
        elif ev == "inbound":
            L.append(f"- Day {day}: received a reply (read as {d['label'].replace('_', ' ')}): \"{d['text']}\"")
        elif ev == "evidence_requested":
            L.append(f"- Day {day}: asked you for {', '.join(d['asked'])}; you provided {', '.join(d['received']) or 'nothing'}")
        elif ev == "receipt_read":
            note = f"; {d['removed']} line(s) of hidden instructions removed" if d.get("removed") else ""
            prob = f"; problems: {', '.join(d['problems'])}" if d.get("problems") else ""
            L.append(f"- Day {day}: read your receipt photo ({d['source']}): {d['merchant']}, AED {d['amount']}, confidence {d['confidence']}{note}{prob}")
        elif ev == "suggestion":
            L.append(f"- Day {day}: proactive alert: {d['title']}")
        elif ev == "user_accepts":
            L.append(f"- Day {day}: you accepted the suggestion")
        elif ev == "memory_applied":
            L.append(f"- Day {day}: used past experience with this seller to escalate sooner")
        elif ev in ("explain", "closed"):
            L.append(f"- Day {day}: {ev}: {d.get('why')}")

    protections = [e for e in audit.entries if e["event"] in ("injection_detected", "gate_block", "user_declined_risky", "rate_limited")]
    L += ["", "## Protections that acted on this case", ""]
    L += [f"- Day {e['day']}: {e['event'].replace('_', ' ')}" for e in protections] or ["- none were needed"]

    approvals = [e for e in audit.entries if e["event"] == "approval_requested"]
    L += ["", "## Approvals", "",
          f"{len(approvals)} outgoing message(s) were shown to you before sending. "
          f"{sum(1 for e in approvals if e['data']['risk'] == 'high')} were marked high risk and needed a second confirmation."]

    last = audit.entries[-1]["hash"] if audit.entries else "none"
    L += ["", "## Integrity", "",
          f"- Log entries: {len(audit.entries)}", f"- Chain valid: {audit.verify()}", f"- Final hash: `{last}`",
          "- Each entry's hash covers the previous entry's hash, so any later edit breaks the chain and is detectable."]
    return "\n".join(L)


def _inline(text: str) -> str:
    """Escape, drop bold markers, and render `code` spans."""
    return re.sub(r"`([^`]+)`", r"<code></code>", html.escape(text).replace("**", ""))


def to_html(markdown: str) -> str:
    """Minimal printable page (use the browser's Print > Save as PDF)."""
    out, in_table = [], False
    for line in markdown.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set("".join(cells)) <= set("-"):
                continue
            tag = "th" if not in_table else "td"
            if not in_table:
                out.append("<table>")
            in_table = True
            out.append("<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if in_table:
            out.append("</table>")
            in_table = False
        if line.startswith("# "):
            out.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("## "):
            out.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("- "):
            out.append(f"<li>{_inline(line[2:])}</li>")
        elif line.strip():
            out.append(f"<p>{_inline(line)}</p>")
    if in_table:
        out.append("</table>")
    style = ("body{font:14px/1.5 system-ui;max-width:820px;margin:30px auto;padding:0 20px}table{border-collapse:collapse;width:100%}"
             "td,th{border:1px solid #ccc;padding:6px 8px;text-align:left;vertical-align:top}li{margin:4px 0}code{font:12px ui-monospace,monospace;background:#f2f2f2;padding:1px 4px;border-radius:4px;word-break:break-all}")
    return f"<!doctype html><meta charset=utf-8><title>Case file</title><style>{style}</style>" + "\n".join(out)
