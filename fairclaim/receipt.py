"""Read a receipt photo into merchant / amount / date, offline, and say how far to trust each field.

OCR is untrusted input twice over: it makes digit mistakes, and a receipt can carry text aimed at the agent.
So the text is sanitised first, the parser is plain regex (no model sees it), digit look-alikes are repaired, and the
total is cross-checked against subtotal + VAT. Anything not confirmed is marked "check" for the user, never trusted silently.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

from .security import sanitize

_PS1 = Path(__file__).with_name("ocr_win.ps1")
_AMOUNT = re.compile(r"(?<![\w.])[0-9oOøØlIe]{1,3}(?:(?:\s?,\s?|\s)[0-9oOøØlIe]{3})*[.,][0-9oOøØlIe]{2}(?![\w])")
_TRUNCATED = re.compile(r"\d[^\w\n%]{0,2}\Z")   # digit + up to 2 stray characters (not a % sign) right before a figure   # a digit right before a matched figure means the figure may have lost its leading digits
_DATE = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b|\b(\d{4})-(\d{2})-(\d{2})\b")
_NUMBER = re.compile(r"(?:inv(?:oice)?|receipt|order|ref)\w*\s*(?:no\.?|number|#)?\s*[:#-]?\s*#?\s*([A-Z0-9][A-Z0-9-]{3,})", re.I)
_SKIP_NAME = re.compile(r"receipt|invoice|tax|date|total|thank|vat|trn|tel|phone|www|http", re.I)


def ocr_available() -> bool:
    if sys.platform != "win32" or not _PS1.exists():
        return False
    try:
        import PIL  # noqa: F401  (ocr() enlarges the image with Pillow; without it every read fails quietly)
    except ImportError:
        return False
    return True


def ocr(path: str) -> str | None:
    """Text from the image, or None if OCR is unavailable or fails. Runs on the original and a 2x enlargement and
    merges the lines, because small bold figures are often missed at native size."""
    if not ocr_available():
        return None
    lines: list[str] = []
    try:
        from PIL import Image
        variants = [path]
        tmp = Path(tempfile.mkdtemp()) / "x2.png"
        img = Image.open(path).convert("L")
        img.resize((img.width * 2, img.height * 2), Image.LANCZOS).save(tmp)
        variants.append(str(tmp))
        for v in variants:
            r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(_PS1), v],
                               capture_output=True, text=True, encoding="utf-8", timeout=90)
            if r.returncode == 0:
                lines += [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    except Exception:
        return None
    return "\n".join(dict.fromkeys(lines)) or None


def _fix_number(tok: str) -> float | None:
    """Repair look-alike letters inside a mostly-numeric token (3,5eo.eo is not valid, 3,500.00 is)."""
    t = tok
    for bad, good in (("o", "0"), ("O", "0"), ("ø", "0"), ("Ø", "0"), ("e", "0"), ("l", "1"), ("I", "1")):
        t = t.replace(bad, good)
    t = re.sub(r"[\s,](?=\d{3}\b)", "", t).replace(",", ".") if t.count(",") + t.count(".") == 1 and re.search(r"[.,]\d{2}$", t) else re.sub(r"[\s,]", "", t)
    try:
        return float(t)
    except ValueError:
        return None


def _amounts_checked(text: str) -> tuple[list[float], bool]:
    """Money figures in the text, and whether any of them looks truncated (digits right before it that did not match)."""
    out, suspect = [], False
    for m in _AMOUNT.finditer(text):
        v = _fix_number(m.group())
        if v is not None:
            out.append(v)
            suspect = suspect or bool(_TRUNCATED.search(text[max(0, m.start() - 3):m.start()]))
    return out, suspect


def _amounts(text: str) -> list[float]:
    return _amounts_checked(text)[0]


def parse(text: str) -> dict:
    """Pure function of the OCR text, so it is testable without OCR."""
    kept, dropped = [], 0
    for ln in text.splitlines():                      # per line: a receipt has no sentence punctuation to split on
        cleaned, n = sanitize(ln)
        dropped += n
        if cleaned.strip():
            kept.append(cleaned.strip())
    clean, lines = "\n".join(kept), kept
    nums, suspect = _amounts_checked(clean)

    amount = basis = None
    vat = sub = None
    for i, a in enumerate(nums):                      # a + b = c: subtotal + VAT = total, the strongest cross-check
        for j, b in enumerate(nums):
            if i == j:
                continue
            for c in nums:
                # several consistent triples can exist when OCR drops leading digits; the largest total is the safer reading
                if c > max(a, b) and abs(a + b - c) < 0.02 and b / max(a, 1e-9) <= 0.30 and (amount is None or c > amount):
                    sub, vat, amount, basis = a, b, c, "arithmetic"
    if amount is None:
        for ln in lines:                              # figure on the same line as the word TOTAL
            if re.search(r"total", ln, re.I) and not re.search(r"sub", ln, re.I):
                v = _amounts(ln)
                if v:
                    amount, basis = max(v), "labelled"
    if amount is None and nums:
        amount, basis = max(nums), "largest figure"

    date = None
    m = _DATE.search(clean)
    if m:
        date = f"{m.group(4)}-{m.group(5)}-{m.group(6)}" if m.group(4) else f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    n = _NUMBER.search(clean)
    merchant = next((ln for ln in lines if sum(ch.isalpha() for ch in ln) >= 4 and not _SKIP_NAME.search(ln)
                     and not any(ch.isdigit() for ch in ln[:6])), None)

    # a figure that may have lost leading digits can still add up (538.29 + 76.91 = 615.20), so it is never "high"
    confidence = "high" if basis == "arithmetic" and not suspect else "check" if amount is not None else "low"
    return {"merchant": merchant, "amount": amount, "amount_basis": basis, "subtotal": sub, "vat": vat, "date": date,
            "receipt_no": n.group(1) if n else None, "confidence": confidence,
            "injection_sentences_removed": dropped, "text": clean}


_CACHE: dict = {}


def read_receipt(path: str, fallback_text: str | None = None) -> dict:
    """OCR then parse. If OCR is unavailable, use fallback_text (clearly marked) or report that nothing was read."""
    key = (path, Path(path).stat().st_mtime_ns if Path(path).exists() else 0, fallback_text)
    if key not in _CACHE:
        _CACHE[key] = _read_receipt(path, fallback_text)
    return dict(_CACHE[key])


def _read_receipt(path: str, fallback_text: str | None) -> dict:
    text = ocr(path)
    source = "ocr"
    if text is None:
        text, source = fallback_text, "fixture text (OCR unavailable)"
    if not text:
        return {"merchant": None, "amount": None, "confidence": "low", "source": "none", "text": ""}
    r = parse(text)
    r["source"] = source
    return r


def compare(r: dict, merchant: str, amount: float) -> list[str]:
    """Problems between what the receipt says and what the user told the agent. Empty list means consistent."""
    out = []
    if r.get("amount") is None:
        out.append("amount could not be read")
    elif abs(r["amount"] - amount) > 0.5:
        out.append(f"receipt shows AED {r['amount']:.2f} but the case says AED {amount:.2f}")
    if r.get("merchant") and merchant.split()[0].lower() not in r["merchant"].lower():
        out.append(f"receipt merchant '{r['merchant']}' differs from '{merchant}'")
    return out
