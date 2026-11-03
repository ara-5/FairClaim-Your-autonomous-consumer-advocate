"""How strong is this case, and why? Pure function of what the agent already knows, so it can be shown to the user
(and to a regulator) as the reason behind an honest "you probably cannot win this".

It is a transparent checklist, not a prediction: the weights are judgment calls, not fitted to real outcomes."""
from __future__ import annotations

from .models import PORTAL, SECTOR
from .rules import REBUTTAL_EVIDENCE

# code -> (weight, good?). Codes are translated in the UI.
_W = {
    "receipt_ok": 2, "receipt_missing": -3,
    "photos_ok": 1, "photos_missing": -1,
    "statement_ok": 2, "statement_missing": -2,
    "route_portal": 1, "route_sector": -1, "route_out": -3,
    "rebuttal_strong": 2, "rebuttal_partial": 0, "rebuttal_none": -3,
}
_NEXT = {
    "receipt_missing": "get_receipt", "photos_missing": "get_photos", "statement_missing": "get_statement",
    "route_sector": "use_provider_channel", "route_out": "other_jurisdiction",
    "rebuttal_none": "get_unboxing_video", "rebuttal_partial": "get_unboxing_video",
}


def assess(case, have: frozenset | set, route: str, seller_blames_user: bool) -> dict:
    codes = ["receipt_ok" if "receipt" in have else "receipt_missing"]
    if case.issue == "duplicate_charge":
        codes.append("statement_ok" if "charge_statement" in have else "statement_missing")
    else:
        codes.append("photos_ok" if "damage_photos" in have else "photos_missing")
    codes.append("route_portal" if route == PORTAL else "route_sector" if route == SECTOR else "route_out")
    if seller_blames_user:
        got = have & REBUTTAL_EVIDENCE
        codes.append("rebuttal_strong" if "unboxing_video" in got and len(got) >= 2
                     else "rebuttal_partial" if got else "rebuttal_none")
    score = sum(_W[c] for c in codes)
    blockers = {"receipt_missing", "route_out", "rebuttal_none", "statement_missing"}
    level = "weak" if blockers & set(codes) or score <= 1 else "strong" if score >= 4 else "moderate"
    return {"level": level, "score": score,
            "reasons": [{"code": c, "good": _W[c] > 0, "text": TEXT[c]} for c in codes],
            "next_steps": [{"code": n, "text": NEXT_TEXT[n]} for n in dict.fromkeys(_NEXT[c] for c in codes if c in _NEXT)]}


TEXT = {
    "receipt_ok": "A receipt proves the purchase.", "receipt_missing": "No receipt: the purchase cannot be proven.",
    "photos_ok": "Photos of the damage are on file.", "photos_missing": "No photos of the damage.",
    "statement_ok": "A bank statement shows the duplicate charge.", "statement_missing": "No statement showing the duplicate charge.",
    "route_portal": "The Dubai consumer portal can take this complaint.",
    "route_sector": "The Dubai portal does not cover this sector; the provider's own channel is the route.",
    "route_out": "The seller is outside Dubai's jurisdiction.",
    "rebuttal_strong": "You answered the seller's 'damaged after delivery' claim with an unboxing video and more.",
    "rebuttal_partial": "You have some proof against the 'damaged after delivery' claim, but not the unboxing video.",
    "rebuttal_none": "Nothing on file contradicts the seller's 'damaged after delivery' claim.",
}
NEXT_TEXT = {
    "get_receipt": "Find the receipt or the order confirmation email.", "get_photos": "Photograph the damage.",
    "get_statement": "Download the bank statement showing both charges.",
    "use_provider_channel": "Complain through the provider's own channel or sector regulator.",
    "other_jurisdiction": "Use the consumer route that covers the seller's location.",
    "get_unboxing_video": "Look for an unboxing video or packaging photos taken at delivery.",
}
