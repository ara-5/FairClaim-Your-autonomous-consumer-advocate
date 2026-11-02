# FairClaim (TrustOS)

A personal consumer-advocate agent for the Dubai AI Agents Championship (Best Personal AI Agent).
It owns a dispute until the outcome is verified, and it treats everything it reads as untrusted.

## Run
    python -m fairclaim demo        # the laptop case with the "damage happened after delivery" twist
    python -m fairclaim bench 100            # 100 synthetic disputes vs a one-shot baseline
    python -m fairclaim bench 100 --unseen   # held-out seller phrasings the classifier was not tuned on
    python -m uvicorn fairclaim.server:app   # demo UI at http://127.0.0.1:8000
    python -m fairclaim record               # save every demo run to ./recordings
    FAIRCLAIM_REPLAY=1 python -m uvicorn fairclaim.server:app   # stage mode: no model, no network (PowerShell: $env:FAIRCLAIM_REPLAY=1)
    python -m pytest -q             # trust-layer and behaviour tests

## Live language layer (optional)
Default is the offline RuleBrain. Set a key as an environment variable (never commit it) to use an LLM:
- `GEMINI_API_KEY` -> GeminiBrain (REST, free tier OK; override model with `GEMINI_MODEL`, default gemini-2.5-flash)
- `ANTHROPIC_API_KEY` -> ClaudeBrain
Run `python -m fairclaim bench 30 --unseen --live` to measure the LLM on unseen phrasing. Gemini results are
cached in `.gemini_cache.json` so reruns are free. Set `BRAIN=rules` to force the offline brain.
Both live brains are UNTESTED against the real APIs. Free-tier Gemini content may be used by Google to improve
its products, so use synthetic data only on a free key.

## Layout
- `models.py`   Case (what the agent knows) vs Scenario (hidden world + ground truth)
- `rules.py`    hand-written routing rules; verify against the official Dubai Consumer Rights site
- `security.py` injection sanitiser + outbound gate (no leaks, no invented evidence, never moves money)
- `audit.py`    hash-chained action log
- `preferences.py` standing user preferences (tone, minimum partial refund, patience) and per-seller memory; plain JSON, `forget()` deletes it
- `proactive.py` watches a simulated bank feed + inbox and only SUGGESTS cases/deadline alerts (bank = trusted, emails = untrusted)
- `risk.py`     approval-screen risk flags (money, commitments, new recipients, unreadable text) needing a second confirmation
- `casefile.py` exportable case file (timeline, fact status, protections, tamper-evident hash); open `/casefile/<scenario>` and Print > Save as PDF
- `redteam.py`  31 attacks x defence-layer ablation (`python -m fairclaim redteam`, results in REDTEAM.md)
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
