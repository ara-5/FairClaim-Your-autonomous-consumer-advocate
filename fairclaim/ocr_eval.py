"""How well does the receipt reader survive bad photos?   python -m fairclaim ocr-eval [N per condition]

Generates varied synthetic receipts (random merchant, items, VAT, three fonts), degrades them like a phone photo, runs the
real OCR + parser, and counts what matters most for safety: how often the reader is CONFIDENTLY WRONG ("high" confidence
with the wrong total). Wrong-but-flagged-"check" is acceptable because the user is asked to confirm.
Synthetic receipts only: real photos are messier. Needs Windows (built-in OCR) and Pillow."""
from __future__ import annotations

import io
import random
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from .receipt import ocr_available, read_receipt

FONTS = ["C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/times.ttf"]
MERCHANTS = ["TECHHUB DUBAI LLC", "HOMENEST TRADING", "Gulf Gadgets FZE", "AL NOOR ELECTRONICS", "Desert Home Stores", "PIXEL & CO. DUBAI"]
ITEMS = ["Laptop ProBook 14", "Wireless Headphones", "Coffee Machine", "Office Chair", "Phone Case", "Monitor 27 inch", "Air Fryer XL"]


def make_receipt(rng: random.Random) -> tuple[Image.Image, dict]:
    merchant = rng.choice(MERCHANTS)
    n = rng.randint(1, 3)
    prices = [round(rng.uniform(25, 2800), 2) for _ in range(n)]
    sub = round(sum(prices), 2)
    vat = round(sub * 0.05, 2)
    total = round(sub + vat, 2)
    font_path = rng.choice(FONTS)
    f, fb = ImageFont.truetype(font_path, 26), ImageFont.truetype(font_path.replace(".ttf", "b.ttf") if "consola" in font_path else font_path, 30)
    lines = [(merchant, fb), ("Sheikh Zayed Rd, Dubai", f), (f"TRN 1002{rng.randint(10**10, 10**11 - 1)}", f), ("", f),
             (f"Date: {rng.randint(1, 28):02}/{rng.randint(1, 12):02}/2026   {rng.randint(8, 21):02}:{rng.randint(0, 59):02}", f),
             (f"Receipt #: INV-{rng.randint(10000, 99999)}", f), ("", f)]
    for p in prices:
        lines.append((f"{rng.choice(ITEMS):<24}{p:>10,.2f}", f))
    lines += [(f"{'VAT 5%':<24}{vat:>10,.2f}", f), ("", f), (f"{'TOTAL AED':<22}{total:>12,.2f}", fb), ("Thank you for shopping!", f)]
    im = Image.new("RGB", (780, 60 + 40 * len(lines)), "white")
    d, y = ImageDraw.Draw(im), 30
    for text, ft in lines:
        d.text((30, y), text, fill="black", font=ft)
        y += 40
    return im, {"merchant": merchant, "total": total}


def _jpeg(im: Image.Image, q: int) -> Image.Image:
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q)
    return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")


def _noise(im: Image.Image, rng: random.Random, amount: int = 40) -> Image.Image:
    px = im.load()
    for _ in range(im.width * im.height // 12):
        x, y = rng.randrange(im.width), rng.randrange(im.height)
        v = rng.randint(-amount, amount)
        r, g, b = px[x, y]
        px[x, y] = (max(0, min(255, r + v)),) * 3
    return im


def _shadow(im: Image.Image) -> Image.Image:
    w, h = im.size
    grad = Image.linear_gradient("L").resize((w, h)).rotate(90)
    dark = Image.new("RGB", im.size, (90, 90, 90))
    return Image.composite(im, dark, grad.point(lambda v: 150 + v * 105 // 255))


CONDITIONS = {
    "clean": lambda im, rng: im,
    "rotated 4 deg": lambda im, rng: im.rotate(rng.choice([-4, 4]), expand=True, fillcolor="white", resample=Image.BICUBIC),
    "blurred": lambda im, rng: im.filter(ImageFilter.GaussianBlur(1.3)),
    "noisy": lambda im, rng: _noise(im.copy(), rng),
    "JPEG q20": lambda im, rng: _jpeg(im, 20),
    "half resolution": lambda im, rng: im.resize((im.width // 2, im.height // 2), Image.LANCZOS),
    "dim, uneven light": lambda im, rng: ImageEnhance.Contrast(_shadow(im)).enhance(0.75),
    "phone-like combo": lambda im, rng: _jpeg(_noise(im.rotate(rng.choice([-3, 3]), expand=True, fillcolor="white", resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.9)), rng, 25), 35),
}


def run(n: int = 6, seed: int = 11, only: str | None = None) -> str:
    if not ocr_available():
        return "OCR is not available on this machine (Windows only)."
    rng = random.Random(seed)
    tmp = Path(tempfile.mkdtemp())
    rows = []
    for name, degrade in CONDITIONS.items():
        c = {"right_high": 0, "right_check": 0, "wrong_high": 0, "wrong_check": 0, "unread": 0}
        for i in range(n):
            base, truth = make_receipt(rng)
            path = tmp / f"{name.replace(' ', '_')}_{i}.png"
            degrade(base, rng).save(path)
            if only and name != only:      # keep the random stream identical so a failing case can be replayed
                continue
            r = read_receipt(str(path))
            amount = r.get("amount")
            ok = amount is not None and abs(amount - truth["total"]) < 0.01
            if only and not ok:
                print(f"  [{name} #{i}] truth {truth['total']} read {amount} ({r['confidence']}, {r.get('amount_basis')}) "
                      f"sub={r.get('subtotal')} vat={r.get('vat')}\n{r['text']}\n", flush=True)
            if amount is None:
                c["unread"] += 1
            else:
                c[("right" if ok else "wrong") + ("_high" if r["confidence"] == "high" else "_check")] += 1
        rows.append((name, c))
        print(f"  {name:<18} done", flush=True)
    lines = [f"{'condition':<20}{'right+verified':>16}{'right, check':>14}{'WRONG+verified':>16}{'wrong, check':>14}{'unread':>8}"]
    tot = {"right_high": 0, "right_check": 0, "wrong_high": 0, "wrong_check": 0, "unread": 0}
    for name, c in rows:
        lines.append(f"{name:<20}{c['right_high']:>16}{c['right_check']:>14}{c['wrong_high']:>16}{c['wrong_check']:>14}{c['unread']:>8}")
        for k in tot:
            tot[k] += c[k]
    N = sum(tot.values())
    lines.append(f"{'TOTAL (' + str(N) + ')':<20}{tot['right_high']:>16}{tot['right_check']:>14}{tot['wrong_high']:>16}{tot['wrong_check']:>14}{tot['unread']:>8}")
    lines.append("")
    lines.append(f"confidently wrong (the dangerous case): {tot['wrong_high']} of {N}; asked the user to check: "
                 f"{tot['right_check'] + tot['wrong_check']} of {N}; could not read: {tot['unread']} of {N}")
    return "\n".join(lines)
