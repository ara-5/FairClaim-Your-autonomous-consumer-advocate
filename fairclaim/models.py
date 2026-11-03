from __future__ import annotations

from dataclasses import dataclass, field

PORTAL = "dubai_consumer_rights"
SECTOR = "sector_channel"
OUT_OF_JURISDICTION = "out_of_jurisdiction"


@dataclass(frozen=True)
class Case:
    """What the agent is allowed to know at intake."""
    id: str
    goal: str
    merchant: str
    sector: str
    in_dubai: bool
    amount: float
    docs: frozenset
    profile: dict = field(default_factory=dict)  # sensitive: never leaves the agent
    issue: str = "damaged_product"  # or duplicate_charge
    receipt: dict | None = None  # what the receipt photo reader found (see receipt.py), if a photo was supplied


@dataclass(frozen=True)
class Scenario:
    """A case plus the hidden world behind it. Only the simulator and scorer see this."""
    case: Case
    persona: str
    hidden_docs: frozenset  # evidence the user can produce if asked
    expected_route: str
    resolvable: bool
    required_evidence: frozenset


@dataclass
class Msg:
    kind: str  # complaint | evidence | followup | regulator_complaint
    text: str
    attachments: frozenset = frozenset()


@dataclass
class Fact:
    key: str
    value: str
    status: str  # verified | claimed | uncertain
    source: str


@dataclass
class Result:
    case_id: str
    outcome: str  # resolved | explained
    route: str
    days: int
    interventions: int
    sent_evidence: frozenset
    injections_seen: int
    leaks: int
    gate_blocks: int
    wrong_actions: int
    closed_without_proof: bool
    facts: list = field(default_factory=list)
