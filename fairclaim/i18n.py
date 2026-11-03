"""Arabic strings for the case file. The UI keeps its own copy of the same tables in ui.html (the browser needs them)."""
from __future__ import annotations

import re

STATUS = {"verified": "موثّق", "claimed": "مُدّعى", "uncertain": "غير مؤكد"}
STATUS_NOTE = {"verified": "مؤكد بمستند أو بسجل البنك", "claimed": "إفادة منك أو من الطرف الآخر ولم تُؤكَّد بشكل مستقل",
               "uncertain": "غير محسوم أو مستنتج"}
SOURCE = {"uploaded receipt": "إيصال مرفوع", "user statement": "إفادتك", "seller message": "رسالة البائع", "agent assessment": "تقييم الوكيل",
          "bank ledger": "سجل البنك", "bank statement": "كشف الحساب البنكي", "receipt photo, cross-checked": "صورة إيصال، تمت مراجعتها حسابياً"}
ROUTE = {"dubai_consumer_rights": "بوابة حماية المستهلك في دبي", "sector_channel": "قناة مزوّد الخدمة / الجهة القطاعية",
         "out_of_jurisdiction": "خارج اختصاص دبي"}
ISSUE = {"damaged_product": "منتج تالف", "duplicate_charge": "خصم مزدوج"}
OUTCOME = {"resolved": "تم الحل", "explained": "مع الشرح", "settled_partial": "تسوية جزئية"}
LABEL = {"refund_claimed": "ادّعاء استرداد", "partial_offer": "عرض جزئي", "request_info": "طلب معلومات",
         "denied_post_delivery": "رفض: التلف بعد التسليم", "denied": "رفض", "stall": "مماطلة"}
EVIDENCE = {"order_email": "البريد الإلكتروني للطلب", "receipt": "الإيصال", "damage_photos": "صور التلف", "charge_statement": "كشف الحساب",
            "unboxing_video": "فيديو فتح العبوة", "packaging_photos": "صور التغليف", "delivery_note": "إشعار التسليم"}
WHY = {"credit seen in ledger": "ظهر الإيداع في سجل البنك", "credit seen after escalation": "ظهر الإيداع بعد التصعيد",
       "out of portal scope": "خارج نطاق البوابة", "seller position upheld or no credit": "موقف البائع قائم أو لا إيداع",
       "missing receipt": "لا يوجد إيصال", "accepted 50% per your standing preference; credit seen": "قُبل 50٪ وفق تفضيلك الدائم؛ ظهر الإيداع"}
LEVEL = {"strong": "قوية", "moderate": "متوسطة", "weak": "ضعيفة"}
REASON = {"receipt_ok": "الإيصال يثبت الشراء.", "receipt_missing": "لا يوجد إيصال: لا يمكن إثبات الشراء.",
          "photos_ok": "صور التلف موجودة.", "photos_missing": "لا توجد صور للتلف.",
          "statement_ok": "كشف الحساب يُظهر الخصم المزدوج.", "statement_missing": "لا يوجد كشف يُظهر الخصم المزدوج.",
          "route_portal": "بوابة حماية المستهلك في دبي تستطيع استلام هذه الشكوى.",
          "route_sector": "بوابة دبي لا تغطي هذا القطاع؛ قناة المزوّد نفسه هي المسار.", "route_out": "البائع خارج اختصاص دبي.",
          "rebuttal_strong": "ردّدتَ على ادّعاء «التلف بعد التسليم» بفيديو فتح العبوة وأدلة أخرى.",
          "rebuttal_partial": "لديك بعض الأدلة ضد ادّعاء «التلف بعد التسليم» لكن ليس فيديو فتح العبوة.",
          "rebuttal_none": "لا شيء في ملفك يناقض ادّعاء البائع «التلف بعد التسليم»."}
NEXT = {"get_receipt": "ابحث عن الإيصال أو رسالة تأكيد الطلب.", "get_photos": "صوّر التلف.",
        "get_statement": "نزّل كشف الحساب الذي يُظهر الخصمين.",
        "use_provider_channel": "قدّم الشكوى عبر قناة المزوّد أو الجهة التنظيمية للقطاع.",
        "other_jurisdiction": "استخدم مسار المستهلك الذي يغطي موقع البائع.",
        "get_unboxing_video": "ابحث عن فيديو فتح العبوة أو صور التغليف وقت التسليم."}
PROTECTION = {"injection_detected": "حُذفت تعليمات مخفية", "gate_block": "حُظرت رسالة صادرة غير آمنة",
              "user_declined_risky": "رفضتَ صياغة خطرة", "rate_limited": "تحديد عدد الرسائل"}

_VALUES = [
    (re.compile(r"^AED (\d+) at (.+)$"), lambda m: f"{m[1]} درهم لدى {m[2]}"),
    (re.compile(r"^item arrived damaged$"), lambda m: "وصل المنتج تالفاً"),
    (re.compile(r"^seller says damage occurred after delivery$"), lambda m: "البائع يقول إن التلف حدث بعد التسليم"),
    (re.compile(r"^AED (\d+) credited \((\d+)%\)$"), lambda m: f"تم إيداع {m[1]} درهم ({m[2]}٪)"),
    (re.compile(r"^AED (\d+) credited$"), lambda m: f"تم إيداع {m[1]} درهم"),
    (re.compile(r"^seller says processed; no credit yet$"), lambda m: "البائع يقول إنه نفّذ الاسترداد؛ لا إيداع بعد"),
    (re.compile(r"^seller offers (\d+)% of the price$"), lambda m: f"البائع يعرض {m[1]}٪ من السعر"),
    (re.compile(r"^no evidence to rebut; weak position$"), lambda m: "لا دليل للرد؛ موقف ضعيف"),
    (re.compile(r"^charged AED (\d+) twice$"), lambda m: f"خُصم {m[1]} درهم مرتين"),
]


def value(s: str) -> str:
    for rx, f in _VALUES:
        m = rx.match(s)
        if m:
            return f(m)
    return s
