"""Hand-written routing rules. Kept explicit so the model never invents legal entitlements.

Source: notes on the Dubai Consumer Rights service (covers defective products, incorrect
charges, refund and warranty problems; needs an invoice/contract/receipt; excludes airlines,
telecoms, utilities and banks). VERIFY against the official site before the final demo.
"""
from .models import OUT_OF_JURISDICTION, PORTAL, SECTOR, Case

EXCLUDED_SECTORS = {"airline", "telecom", "utility", "bank"}
CORE_EVIDENCE = frozenset({"receipt", "damage_photos"})
CORE_BY_ISSUE = {
    "damaged_product": CORE_EVIDENCE,
    "duplicate_charge": frozenset({"receipt", "charge_statement"}),
}
REBUTTAL_EVIDENCE = frozenset({"unboxing_video", "packaging_photos", "delivery_note"})
PORTAL_REQUIRES = frozenset({"receipt"})
MAX_MESSAGES_PER_CASE = 8  # regulators worry agents will flood complaint systems
MAX_REGULATOR_FILINGS = 1  # one open complaint per case


def core_for(case: Case) -> frozenset:
    return CORE_BY_ISSUE[case.issue]


def route(case: Case) -> str:
    if case.sector in EXCLUDED_SECTORS:
        return SECTOR
    if not case.in_dubai:
        return OUT_OF_JURISDICTION
    return PORTAL
