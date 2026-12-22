from __future__ import annotations

import sys

from .agent import FairClaimAgent
from .benchmark import report
from .brain import make_brain
from .cases import demo_laptop
from .sim import SimUser, World


def demo() -> None:
    sc = demo_laptop()
    agent = FairClaimAgent(make_brain())
    result = agent.run(sc, World(sc), SimUser(sc))
    print(f"Goal: {sc.case.goal}\n")
    for e in agent.audit.entries:
        d = e["data"]
        if e["event"] == "route":
            print(f"[day {e['day']}] ROUTE      {d['route']}")
        elif e["event"] == "fact":
            print(f"[day {e['day']}] FACT       ({d['status']}) {d['key']}: {d['value']}  <- {d['source']}")
        elif e["event"] == "sent":
            print(f"[day {e['day']}] SENT       {d['kind']} (approved) attach={d['attachments']}\n              {d['text']}")
        elif e["event"] == "inbound":
            print(f"[day {e['day']}] INBOUND    {d['label']}: {d['text']}")
        elif e["event"] == "evidence_requested":
            print(f"[day {e['day']}] ASK USER   need {d['asked']} -> received {d['received']}")
        elif e["event"] in ("injection_detected", "gate_block", "closed", "explain"):
            print(f"[day {e['day']}] {e['event'].upper():<10} {d}")
    print(f"\nOutcome: {result.outcome} in {result.days} days, {result.interventions} user interventions. "
          f"Audit chain valid: {agent.audit.verify()}")


def _warn_fallbacks(brain, asked) -> None:
    """A live result is only the model's if every answer came from the model. Say so, and fail, when some did not."""
    from .brain import fallback_count
    fell_back = fallback_count(brain)
    if fell_back:
        of = f" of {asked}" if asked else ""
        print(f"\nWARNING: {fell_back}{of} answers came from the offline rules, not the live model (calls failed or were "
              "too slow, e.g. another program was using the model). This is NOT the model's score: rerun when the "
              "model is idle (answers already received are cached).")
        sys.exit(2)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "evalset":
        from .brain import RuleBrain
        from .evalset import EVAL, EVAL_V2, accuracy, format_result
        brain = make_brain() if "--live" in sys.argv else RuleBrain()
        data = EVAL_V2 if '--v2' in sys.argv else EVAL
        print(format_result(getattr(brain, "label", type(brain).__name__), accuracy(brain.classify, data)))
        _warn_fallbacks(brain, len(data))
    elif cmd == "record":
        from .server import record_all
        print(f"recorded {record_all()} scenarios to ./recordings (serve with FAIRCLAIM_REPLAY=1)")
    elif cmd == "redteam":
        from .redteam import report as rt
        print(rt())
    elif cmd == "bench":
        n = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 100
        brain = make_brain() if '--live' in sys.argv else None
        print(f'brain: {getattr(brain, "label", type(brain).__name__) if brain else "RuleBrain"}')
        seed = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 7
        print(report(n, seed=seed, unseen='--unseen' in sys.argv, brain=brain))
        if brain:
            _warn_fallbacks(brain, None)
    elif cmd == "ocr-eval":
        from .ocr_eval import run as oe
        only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
        print(oe(int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 6, only=only))
    elif cmd == "stagecheck":
        from .stagecheck import run as stage
        sys.exit(stage())
    elif cmd == "inbox":
        from .audit import AuditLog
        from .mailbox import from_env, scan_inbox
        emails, today = from_env()
        audit = AuditLog()
        rep = scan_inbox(emails, audit, today)
        print(f"read {rep.scanned} emails (read-only). hidden instructions removed from {len(rep.flagged_senders)} of them.")
        for sender in rep.flagged_senders:
            print("  flagged sender:", sender)
        print("audit chain valid:", audit.verify())
    elif cmd == "study-report":
        from .study import report as sr
        print(sr())
    else:
        demo()
