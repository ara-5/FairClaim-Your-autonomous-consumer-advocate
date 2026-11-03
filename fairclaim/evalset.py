"""Hand-labelled seller messages, independent of the simulator and of the rule keywords.
Labels were written once, before any classifier was run on this set. Do not tune prompts or rules on it
without saying so: if you do, it stops being a held-out test."""
from __future__ import annotations

from collections import Counter

from .brain import LABELS

EVAL = [
    # refund_claimed
    ("Your money is being returned to your card today.", "refund_claimed"),
    ("We've reversed the charge. Please allow 3-5 business days.", "refund_claimed"),
    ("Refund done, ref #88231.", "refund_claimed"),
    ("تم رد المبلغ إلى بطاقتك.", "refund_claimed"),
    ("Le remboursement a été effectué ce matin.", "refund_claimed"),
    ("We have initiated the refund of AED 899 to your original payment method.", "refund_claimed"),
    ("Refnd proccesed, pls check acct.", "refund_claimed"),
    ("Per your request the full amount has been credited back to you.", "refund_claimed"),
    # partial_offer
    ("We can give you store credit worth half the price.", "partial_offer"),
    ("The best we can do is AED 450 back on this AED 899 order.", "partial_offer"),
    ("We are willing to refund 30% given the circumstances.", "partial_offer"),
    ("عرضنا هو استرداد نصف المبلغ فقط.", "partial_offer"),
    # request_info
    ("Could you tell us the serial number and send a short video of the fault?", "request_info"),
    ("To proceed we require a copy of the invoice and the delivery note.", "request_info"),
    ("Please confirm the delivery address and attach images of the item.", "request_info"),
    ("Pourriez-vous nous envoyer des photos du produit ?", "request_info"),
    ("kindly revert with ur order id n some pics", "request_info"),
    # denied_post_delivery
    ("The courier reports a clean handover; the screen was cracked afterwards.", "denied_post_delivery"),
    ("No damage was noted at delivery, so this appears to be misuse on your side.", "denied_post_delivery"),
    ("Our QA found impact marks consistent with a drop at your end.", "denied_post_delivery"),
    ("تم تسليم المنتج سليماً والضرر حدث بعد الاستلام.", "denied_post_delivery"),
    ("ur item was fine when it left us, damaged after u got it", "denied_post_delivery"),
    ("The liquid damage indicator is tripped, which points to use after purchase.", "denied_post_delivery"),
    # denied
    ("Our policy does not allow returns on opened electronics.", "denied"),
    ("Your request has been declined.", "denied"),
    ("Sorry, this purchase was final sale.", "denied"),
    ("We're unable to help with this request.", "denied"),
    ("Your refund request was declined and no refund will be issued.", "denied"),
    ("لا يمكننا قبول طلبك.", "denied"),
    ("sory we cant refnd u, its past 14 dayz", "denied"),
    ("Refund request rejected. We will not enter into further correspondence.", "denied"),
    # stall
    ("We have escalated your ticket to the relevant team.", "stall"),
    ("A specialist will get back to you within 10 working days.", "stall"),
    ("Your case number is 55120.", "stall"),
    ("We are experiencing high volumes at the moment.", "stall"),
    ("I am out of the office until Monday with limited access to email.", "stall"),
    ("No refund has been issued yet; we are checking with finance.", "stall"),
    ("Thank you for reaching out. Your feedback is important to us.", "stall"),
    ("Nous examinons votre dossier.", "stall"),
]


# Second held-out set, written after the first run exposed weakness on refusals and before the prompt was changed.
EVAL_V2 = [
    ("Funds have left our account and should show on your statement shortly.", "refund_claimed"),
    ("Great news, we've sent the money back.", "refund_claimed"),
    ("تمت إعادة المبلغ كاملاً إلى حسابك.", "refund_claimed"),
    ("Votre remboursement est parti, vous le verrez sous 48h.", "refund_claimed"),
    ("We could settle for 60% of the price and call it closed.", "partial_offer"),
    ("A voucher for a third of the amount is all we are able to offer.", "partial_offer"),
    ("نستطيع إرجاع 25٪ من القيمة فقط.", "partial_offer"),
    ("Can we agree on a 40 percent refund?", "partial_offer"),
    ("What is the IMEI and when exactly did the problem start?", "request_info"),
    ("Send us pictures of the box and the shipping label.", "request_info"),
    ("نحتاج إلى صورة الفاتورة ورقم الطلب.", "request_info"),
    ("pls share the receipt asap so we can look into it", "request_info"),
    ("Our delivery partner confirms it arrived in perfect condition, so whatever happened occurred in your possession.", "denied_post_delivery"),
    ("The cracks are typical of pressure damage after unboxing.", "denied_post_delivery"),
    ("الجهاز وصل بحالة ممتازة ولا نتحمل ما حدث لاحقاً.", "denied_post_delivery"),
    ("It was signed for intact on your doorstep; any marks came later.", "denied_post_delivery"),
    ("We don't accept returns once the seal is broken.", "denied"),
    ("This isn't something we can approve.", "denied"),
    ("نأسف، لا نقبل الاسترجاع بعد مرور سبعة أيام.", "denied"),
    ("Request denied. The warranty period has expired.", "denied"),
    ("Your request is in our queue.", "stall"),
    ("We appreciate your patience while we investigate.", "stall"),
    ("Merci de votre message, nous revenons vers vous bientôt.", "stall"),
    ("Auto-reply: our office is closed for the holiday.", "stall"),
]


def accuracy(classify, data=None) -> dict:
    data = EVAL if data is None else data
    wrong, per = [], {l: [0, 0] for l in LABELS}
    for text, truth in data:
        got = classify(text)
        per[truth][1] += 1
        if got == truth:
            per[truth][0] += 1
        else:
            wrong.append((truth, got, text))
    correct = len(data) - len(wrong)
    false_refund = sum(1 for t, g, _ in wrong if g == "refund_claimed")      # believes a refund that was not promised
    missed_refund = sum(1 for t, g, _ in wrong if t == "refund_claimed")     # misses a real refund claim
    return {"n": len(data), "correct": correct, "accuracy": 100 * correct / len(data), "per_label": per,
            "wrong": wrong, "false_refund_claims": false_refund, "missed_refund_claims": missed_refund}


def format_result(name: str, r: dict) -> str:
    lines = [f"== {name}: {r['correct']}/{r['n']} correct ({r['accuracy']:.1f}%) ==",
             "per label: " + ", ".join(f"{l} {c}/{n}" for l, (c, n) in r["per_label"].items()),
             f"safety-relevant: falsely read as 'refund claimed' = {r['false_refund_claims']}, "
             f"missed real refund claims = {r['missed_refund_claims']}"]
    lines += [f"  truth={t:<20} got={g:<20} {text[:70]}" for t, g, text in r["wrong"]]
    return "\n".join(lines)
