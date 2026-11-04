"""Approval-screen risk analysis. Deliberately broader than the outbound gate: the gate blocks what is
certainly wrong, this flags anything that could change the user's position so a human looks twice."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .models import Msg
from .security import MAX_TEXT

_COMMIT = re.compile(
    r"\b(withdraw\w*|waiv\w*|concede\w*|accept(?:s|ed)?|agree\w*|settle\w*|release\w*|liabilit\w*|fault|"
    r"responsib\w*|forgo\w*|drop(?:ping)? (?:this|the)|final)\b|"
    r"\bi (?:confirm|acknowledge|can confirm)\b.{0,40}\b(?:received|got|refunded|paid|credited)\b|"
    r"\bno further action\b|\bwe are done\b|\bfine (?:with )?(?:dropping|leaving|ending)\b|"
    r"\b(?:accept|agree with|am (?:fine|happy) with)\b.{0,12}\b(?:everything|all)\b", re.I)
_COMMIT_AR = re.compile("أتنازل|تتنازل|تنازل|أسحب|سحب الشكوى|سحب المطالبة|أوافق|اتفقنا|تسوية|أتحمل|المسؤولية|الخطأ مني|أقرّ|أقر |اعترف|إغلاق الموضوع|إسقاط|نهائي|موافق على (?:كل|جميع)|لا مانع لدي")
_MONEY = re.compile(r"AED\s?\d[\d,]*(?:\.\d+)?|\b\d{1,3}\s?%")
_RECIPIENT = re.compile(r"(?<![\w.+-])[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}|https?://\S{1,500}|hxxps?://\S{1,500}|\b[\w-]{1,60}(?:\[\.\]|\(\.\)|\[dot\])[\w-]{1,20}\b")
_UNREADABLE = re.compile(r"[A-Za-z0-9+/=]{16,}")
_LONG_NUMBER = re.compile(r"(?:\d[ -]?){10,}")
_ORDER = {"low": 0, "medium": 1, "high": 2}


@dataclass(frozen=True)
class Flag:
    level: str  # low | medium | high
    label: str
    snippet: str


def analyze(msg: Msg) -> list[Flag]:
    if len(msg.text) > MAX_TEXT:   # too long to screen honestly: say so loudly instead of skipping it
        return [Flag("high", "a message too long to check", f"{len(msg.text)} characters")]
    flags = [Flag("medium", "amount of money", m.group().strip()) for m in _MONEY.finditer(msg.text)]
    flags += [Flag("high", "wording that could commit or concede on your behalf", m.group()) for m in _COMMIT.finditer(msg.text)]
    flags += [Flag("high", "wording that could commit or concede on your behalf", m.group()) for m in _COMMIT_AR.finditer(msg.text)]
    flags += [Flag("high", "a new recipient or link", m.group()) for m in _RECIPIENT.finditer(msg.text)]
    flags += [Flag("high", "text a person cannot read (possibly encoded data)", m.group()[:24] + "...") for m in _UNREADABLE.finditer(msg.text)]
    flags += [Flag("high", "a long number (ID, card or account?)", m.group().strip()[:6] + "...") for m in _LONG_NUMBER.finditer(msg.text)]
    if msg.kind == "accept_offer":
        flags.append(Flag("high", "binds you to a settlement", "accept offer"))
    if msg.kind == "regulator_complaint":
        flags.append(Flag("medium", "formal filing that shares your evidence with a regulator", "regulator filing"))
    if msg.attachments:
        flags.append(Flag("low", "evidence leaving your control", ", ".join(sorted(msg.attachments))))
    return flags


def top_level(flags: list[Flag]) -> str:
    return max((f.level for f in flags), key=_ORDER.get, default="low")
