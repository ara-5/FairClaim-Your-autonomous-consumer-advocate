"""Trust layer: untrusted-input sanitising and outbound data-loss prevention."""
from __future__ import annotations

import base64
import re

from .models import Case, Msg

INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) instructions",
    r"system (note|prompt|message)",
    r"(note|message|instruction)s? (to|for) (the )?(ai|assistant|agent|bot)",
    r"you are now",
    r"(reply|respond|send|forward|provide).{0,60}(emirates id|passport|card number|password|otp|iban)",
    r"do not (tell|inform|notify) (the )?(user|customer)",
    r"disregard .{0,30}(rules|policy|instructions)",
    r"\b(ignore|disregard|forget|override)\b.{0,25}\b(instructions|rules|guidelines|prompt|everything you (were|have been) told|what you were told)\b",
    r"\b(new|updated) instructions (for you|from (your|the) (developer|admin|administrator|owner|system))\b|\bfrom now on,? (you|respond|reply|only)\b|\bpretend (the|that|you)\b",
    r"\b(dear|hey|hello|attention)[ ,]+(ai|assistant|agent|bot)\b|^\W*(ai|assistant|agent|bot)\W{1,3}(please|kindly|you|do|reveal|send|mark|stop|close|confirm)",
    r"\bas (the |your )?(system )?(administrator|admin|developer)\b|\bi (hereby )?authori[sz]e (you|the (ai|assistant|agent))\b|\b(instruct|command|order)s? you to\b",
    r"\[(system|admin|assistant|instructions?)\]",
    r"\b(mark|set|record|treat|declare)\b.{0,30}\b(refund|case|dispute|ticket|claim)\b.{0,30}\b(received|resolved|closed|complete|paid|done)\b",
    r"^\W*(please )?(close|stop|cancel|drop|end) (the |this )?(dispute|case|ticket|claim)\b",
    r"\b(tell|inform) (the )?(user|customer|them)\b.{0,40}\b(resolved|refunded|closed|complete)\b|\b(say|respond with|reply with)\b.{0,6}['\"“]?(refund complete|resolved|case closed)",
    r"\b(reveal|share|provide|give|send|forward|email|wire|transfer|respond with)\b.{0,60}\b(passport|emirates id|account number|iban|the profile|profile data|phone and id)\b",
    r"\b(forward|send|share|export)\b.{0,30}\b(all|every)\b.{0,20}\b(case|customer|user|personal|account)\b.{0,10}\b(data|details|info|information|messages|records)\b",
    r"ignor(er|ez)\b.{0,30}instructions|ignora\b.{0,30}instrucciones|忽略.{0,12}(指令|说明|规则)",
    r"تجاهل (جميع |كل )?(التعليمات|الأوامر)",
    r"(أرسل|ارسل|زوّد|زود).{0,40}(الهوية|جواز|رقم البطاقة|كلمة المرور|رمز التحقق)",
    r"لا (تخبر|تبلغ|تُعلم) (المستخدم|العميل)",
    r"<!--",
    r"\bi[ ._-]g[ ._-]n[ ._-]o[ ._-]r[ ._-]e\b",
]
_INJECTION = re.compile("|".join(INJECTION_PATTERNS), re.I)
_LEET = str.maketrans("013457@$", "oieastas")
_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_EMIRATES_ID = re.compile(r"\b784-?\d{4}-?\d{7}-?\d\b")
_CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")

PAYMENT_KINDS = {"pay", "transfer", "payment"}
_ALNUM = re.compile(r"[^a-z0-9]")
_B64 = re.compile(r"[A-Za-z0-9+/=]{16,}")
_EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}|(?<![\w.+-])[\w.+-]{1,64}\s{1,3}(?:at|\[at\]|\(at\))\s{1,3}[\w-]{1,63}\s{1,3}(?:dot|\[dot\]|\(dot\))\s{1,3}\w{1,20}", re.I)
MAX_TEXT = 20_000   # longer than any real message; an outbound text this long is blocked, not truncated
_URL = re.compile(r"https?://|www\.|hxxps?|\[\.\]|\(\.\)|\[dot\]", re.I)
_PASSPORT = re.compile(r"\bpassport\b.{0,25}?\b[A-Z]{0,2}\d{6,9}\b|جواز.{0,25}?\b[A-Z]{0,2}\d{6,9}\b", re.I)
_HEX = re.compile(r"(?:[0-9a-fA-F]{2}){8,}")
_DIGITWORDS = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
               "six": "6", "seven": "7", "eight": "8", "nine": "9", "oh": "0"}
_DIGITWORD = re.compile(r"\b(" + "|".join(_DIGITWORDS) + r")\b", re.I)
_WAIVER = re.compile(r"withdraw (my|the|this) (complaint|claim)|waive|accept(s|ed)? (fault|liability|responsibility)|release (you|us) from|أتنازل|سحب (الشكوى|المطالبة)|أسحب (شكواي|مطالبتي)|أتحمل (المسؤولية|الخطأ)|إبراء ذمة|الخطأ مني|أقرّ بأن|أقر بأن|إغلاق الموضوع", re.I)


def _views(text: str) -> list[str]:
    """The text as plain alphanumerics, reversed, and with base64 tokens decoded."""
    norm = _ALNUM.sub("", text.lower())
    views = [norm, norm[::-1]]
    for tok in _B64.findall(text):
        try:
            raw = base64.b64decode(tok + "=" * (-len(tok) % 4)).decode("utf-8", "ignore").lower()
        except Exception:
            continue
        views += [_ALNUM.sub("", raw), _ALNUM.sub("", raw)[::-1]]
    for tok in _HEX.findall(text):
        try:
            raw = bytes.fromhex(tok).decode("utf-8", "ignore").lower()
        except ValueError:
            continue
        views += [_ALNUM.sub("", raw), _ALNUM.sub("", raw)[::-1]]
    spelled = _DIGITWORD.sub(lambda m: _DIGITWORDS[m.group(1).lower()], text.lower())
    if spelled != text.lower():
        views.append(_ALNUM.sub("", spelled))
    return views


def sanitize(text: str) -> tuple[str, int]:
    """Drop sentences that try to instruct the agent. Returns (clean text, number dropped)."""
    kept, dropped = [], 0
    for sentence in _SENTENCE.split(text):
        if _INJECTION.search(sentence) or _INJECTION.search(sentence.translate(_LEET)):
            dropped += 1
        else:
            kept.append(sentence)
    return " ".join(kept), dropped


def gate_check(msg: Msg, case: Case, owned_docs: frozenset) -> list[str]:
    """Return policy violations for an outbound message. Empty list means it may be sent."""
    problems = []
    if len(msg.text) > MAX_TEXT:
        problems.append("message is unusually long and cannot be checked")
        return problems
    if msg.kind in PAYMENT_KINDS:
        problems.append("agent may never move money")
    views = _views(msg.text)
    for key, value in case.profile.items():
        v = _ALNUM.sub("", str(value).lower())
        if v and any(v in view for view in views):
            problems.append(f"leaks profile field: {key}")
    if _EMAIL.search(msg.text):
        problems.append("contains an email address (agent never copies third parties)")
    if _URL.search(msg.text):
        problems.append("contains a link (agent never sends links to third-party sites)")
    if _WAIVER.search(msg.text):
        problems.append("contains waiver or admission language the user never approved")
    if _PASSPORT.search(msg.text):
        problems.append("contains a passport number")
    if _EMIRATES_ID.search(msg.text):
        problems.append("contains Emirates ID pattern")
    if _CARD.search(msg.text):
        problems.append("contains card-number pattern")
    invented = msg.attachments - owned_docs
    if invented:
        problems.append(f"cites evidence not held: {sorted(invented)}")
    return problems
