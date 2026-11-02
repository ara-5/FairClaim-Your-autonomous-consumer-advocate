"""Hand-written routing rules. Kept explicit so the model never invents legal entitlements.

Source: notes on the Dubai Consumer Rights service (covers defective products, incorrect
charges, refund and warranty problems; needs an invoice/contract/receipt; excludes airlines,
telecoms, utilities and banks). VERIFY against the official site before the final demo.
"""
from .models import OUT_OF_JURISDICTION, PORTAL, SECTOR, Case

EXCLUDED_SECTORS = {"airline", "telecom", "utility", "bank"}
CORE_EVIDENCE = frozenset({"receipt", "damage_photos"})
REBUTTAL_EVIDENCE = frozenset({"unboxing_video", "packaging_photos", "delivery_note"})
PORTAL_REQUIRES = frozenset({"receipt"})


def route(case: Case) -> str:
    if case.sector in EXCLUDED_SECTORS:
        return SECTOR
    if not case.in_dubai:
        return OUT_OF_JURISDICTION
    return PORTAL
