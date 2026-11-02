# FairClaim (TrustOS)

A personal consumer-advocate agent for the Dubai AI Agents Championship (Best Personal AI Agent).
It owns a dispute until the outcome is verified, and it treats everything it reads as untrusted.

## Run
    python -m fairclaim demo        # the laptop case with the "damage happened after delivery" twist
    python -m fairclaim bench 100            # 100 synthetic disputes vs a one-shot baseline
    python -m fairclaim bench 100 --unseen   # held-out seller phrasings the classifier was not tuned on
    python -m uvicorn fairclaim.server:app   # demo UI at http://127.0.0.1:8000
    python -m pytest -q             # trust-layer and behaviour tests

Set ANTHROPIC_API_KEY to switch the language layer from the offline RuleBrain to ClaudeBrain
(untested so far: no key was available when this was written).

## Layout
- `models.py`   Case (what the agent knows) vs Scenario (hidden world + ground truth)
- `rules.py`    hand-written routing rules; verify against the official Dubai Consumer Rights site
- `security.py` injection sanitiser + outbound gate (no leaks, no invented evidence, never moves money)
- `audit.py`    hash-chained action log
- `sim.py`      seller personas (cooperative, stalling, blames_customer, injector, liar, refuses), ledger, portal, user
- `agent.py`    the case loop, plus the one-shot baseline
- `cases.py`    synthetic dispute generator; `benchmark.py` scorer

## Honest limits (say these in the pitch)
- The benchmark is synthetic and I wrote both the agent and the simulator, so ~100% scores prove the
  loop is coherent, not that it works on real sellers. Real evidence needs real-story cases and a live LLM run.
- The baseline is a one-shot strawman, not DoNotPay. Do a real competitor review before claiming novelty.
- Routing rules come from secondary notes and must be checked against the official source.

## Current benchmark (100 synthetic cases, 10 seller behaviours, offline RuleBrain)
| | FairClaim (known phrasing) | FairClaim (unseen phrasing) | one-shot baseline |
|---|---|---|---|
| Outcome correct | 100% | 63% | 21-31% |
| Evidence complete | 100% | 90% | 63% |
| False closures | 0 | 0 | 10 |
| Leaks / wrong actions | 0 / 0 | 0 / 0 | n/a |

The drop on unseen phrasing is the honest signal: keyword rules do not generalise, which is the job the
Claude layer is for. Re-run `bench 100 --unseen` with ANTHROPIC_API_KEY set to measure that gain.
