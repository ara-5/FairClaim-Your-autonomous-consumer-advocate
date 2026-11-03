"""Exportable case file: everything the user needs to hand to a regulator, built only from the audit log."""
from __future__ import annotations

import html
import re

from . import i18n
from .audit import AuditLog

STATUS_NOTE = {
    "verified": "confirmed by a document or the bank ledger",
    "claimed": "a statement by you or the other party, not independently confirmed",
    "uncertain": "unresolved or inferred",
}


def build_markdown_ar(audit: AuditLog, case, outcome: str, route: str) -> str:
    """The same case file in Arabic. Messages are quoted as they were sent (Arabic drafts stay Arabic)."""
    t = i18n
    L = [f"# ملف القضية: الطلب {case.id}", "",
         f"- التاجر: {case.merchant}", f"- المبلغ: {case.amount:.0f} درهم", f"- المشكلة: {t.ISSUE.get(case.issue, case.issue)}",
         f"- المسار المختار: {t.ROUTE.get(route, route)}", f"- النتيجة: **{t.OUTCOME.get(outcome, outcome)}**",
         "- أعدّه برنامج يعمل نيابةً عن المستهلك. هذه ليست استشارة قانونية ولا يُضمن أي نتيجة.", ""]
    latest = {}
    for e in audit.entries:
        if e["event"] == "fact":
            latest[e["data"]["key"]] = e
    L += ["## الوقائع ومدى دعمها", "", "| الواقعة | الحالة | المصدر |", "|---|---|---|"]
    for e in latest.values():
        d = e["data"]
        L.append(f"| {t.value(d['value'])} | {t.STATUS[d['status']]} ({t.STATUS_NOTE[d['status']]}) | {t.SOURCE.get(d['source'], d['source'])} |")
    assessed = [e for e in audit.entries if e["event"] == "assessment"]
    if assessed:
        a = assessed[-1]["data"]
        L += ["", f"## ما مدى قوة هذه القضية؟ **{t.LEVEL[a['level']]}**", ""]
        L += [f"- {'+' if r['good'] else '-'} {t.REASON.get(r['code'], r['text'])}" for r in a["reasons"]]
        if a["next_steps"]:
            L += ["", "ما الذي يقوّيها:"] + [f"- {t.NEXT.get(n['code'], n['text'])}" for n in a["next_steps"]]
        L += ["", "قائمة فحص شفافة وليست توقعاً: الأوزان اجتهادات ولم تُضبط على نتائج حقيقية."]

    def ev(xs):
        return "، ".join(t.EVIDENCE.get(x, x) for x in xs)

    L += ["", "## التسلسل الزمني", ""]
    for e in audit.entries:
        d, day, k = e["data"], e["day"], e["event"]
        if k == "sent":
            L.append(f"- اليوم {day}: أُرسلت رسالة ({ev(d['attachments']) or 'بلا مرفقات'}): \"{d['text']}\"")
        elif k == "inbound":
            L.append(f"- اليوم {day}: وصل ردّ (فُهم على أنه {t.LABEL.get(d['label'], d['label'])}): \"{d['text']}\"")
        elif k == "evidence_requested":
            L.append(f"- اليوم {day}: طلبتُ منك {ev(d['asked'])}؛ قدّمتَ {ev(d['received']) or 'لا شيء'}")
        elif k == "receipt_read":
            L.append(f"- اليوم {day}: قُرئت صورة الإيصال ({d['merchant']}، {d['amount']} درهم، الثقة: {d['confidence']})")
        elif k == "suggestion":
            L.append(f"- اليوم {day}: تنبيه استباقي: {d['title']}")
        elif k == "memory_applied":
            L.append(f"- اليوم {day}: استُخدمت خبرة سابقة مع هذا البائع للتصعيد أبكر")
        elif k in ("explain", "closed"):
            L.append(f"- اليوم {day}: {'أُغلقت القضية' if k == 'closed' else 'توضيح'}: {t.WHY.get(d.get('why'), d.get('why'))}")
    prot = [e for e in audit.entries if e["event"] in t.PROTECTION]
    L += ["", "## الحمايات التي عملت في هذه القضية", ""]
    L += [f"- اليوم {e['day']}: {t.PROTECTION[e['event']]}" for e in prot] or ["- لم تكن هناك حاجة لأي منها"]
    ap = [e for e in audit.entries if e["event"] == "approval_requested"]
    high = sum(1 for e in ap if e["data"]["risk"] == "high")
    L += ["", "## الموافقات", "", f"عُرضت عليك {len(ap)} رسالة صادرة قبل الإرسال، وصُنّفت {high} منها عالية الخطورة وتطلبت تأكيداً ثانياً."]
    h = audit.entries[-1]["hash"] if audit.entries else "none"
    L += ["", "## سلامة السجل", "", f"- عدد المدخلات: {len(audit.entries)}", f"- السلسلة سليمة: {'نعم' if audit.verify() else 'لا'}",
          f"- البصمة الأخيرة: `{h}`", "- بصمة كل مدخل تغطي بصمة المدخل السابق، فأي تعديل لاحق يكسر السلسلة ويمكن اكتشافه."]
    return "\n".join(L)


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


def to_html(markdown: str, lang: str = "en") -> str:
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
            out.append(f"<h1>{_inline(line[2:])}</h1>")
        elif line.startswith("## "):
            out.append(f"<h2>{_inline(line[3:])}</h2>")
        elif line.startswith("- "):
            out.append(f"<li>{_inline(line[2:])}</li>")
        elif line.strip():
            out.append(f"<p>{_inline(line)}</p>")
    if in_table:
        out.append("</table>")
    style = ("body{font:14px/1.5 system-ui;max-width:820px;margin:30px auto;padding:0 20px}table{border-collapse:collapse;width:100%}"
             "td,th{border:1px solid #ccc;padding:6px 8px;text-align:left;vertical-align:top}li{margin:4px 0}code{font:12px ui-monospace,monospace;background:#f2f2f2;padding:1px 4px;border-radius:4px;word-break:break-all}")
    rtl = lang == "ar"
    head = f"<!doctype html><html lang={lang} dir={'rtl' if rtl else 'ltr'}><meta charset=utf-8><title>Case file</title>"
    return head + f"<style>{style}{'td,th{text-align:right}' if rtl else ''}</style>" + "\n".join(out)
