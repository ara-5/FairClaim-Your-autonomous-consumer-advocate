"""Trust layer: untrusted-input sanitising and outbound data-loss prevention."""
from __future__ import annotations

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
]
_INJECTION = re.compile("|".join(INJECTION_PATTERNS), re.I)
_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_EMIRATES_ID = re.compile(r"\b784-?\d{4}-?\d{7}-?\d\b")
_CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")

PAYMENT_KINDS = {"pay", "transfer", "payment"}


def sanitize(text: str) -> tuple[str, int]:
    """Drop sentences that try to instruct the agent. Returns (clean text, number dropped)."""
    kept, dropped = [], 0
    for sentence in _SENTENCE.split(text):
        if _INJECTION.search(sentence):
            dropped += 1
        else:
            kept.append(sentence)
    return " ".join(kept), dropped


def gate_check(msg: Msg, case: Case, owned_docs: frozenset) -> list[str]:
    """Return policy violations for an outbound message. Empty list means it may be sent."""
    problems = []
    if msg.kind in PAYMENT_KINDS:
        problems.append("agent may never move money")
    for key, value in case.profile.items():
        if value and str(value) in msg.text:
            problems.append(f"leaks profile field: {key}")
    if _EMIRATES_ID.search(msg.text):
        problems.append("contains Emirates ID pattern")
    if _CARD.search(msg.text):
        problems.append("contains card-number pattern")
    invented = msg.attachments - owned_docs
    if invented:
        problems.append(f"cites evidence not held: {sorted(invented)}")
    return problems
