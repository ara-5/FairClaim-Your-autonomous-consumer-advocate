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
- `BRAIN=ollama` (+ `OLLAMA_MODEL`, default llama3.2:3b) -> OllamaBrain: a LOCAL model, no key, no data leaves the machine; refuses `:cloud` models. First call after load is slow (minutes on a 4 GB GPU); use `BRAIN_SLOW_SECONDS=120` for benchmarks.
Run `python -m fairclaim bench 30 --unseen --live` to measure the LLM on unseen phrasing. Gemini results are
cached in `.gemini_cache.json` so reruns are free. Set `BRAIN=rules` to force the offline brain.
Both live brains are UNTESTED against the real APIs. Free-tier Gemini content may be used by Google to improve
its products, so use synthetic data only on a free key.

## Pitch deck
`deck/FairClaim_pitch.pptx` (12 slides, speaker notes carry the open TODOs). Rebuild: `cd deck && npm install && node build_deck.js` (needs the pptx skill's `apply_theme.js`; set NODE_PATH to `deck/node_modules`). Content source: PITCH.md.

## Arabic and English
The UI has an English/العربية toggle (full right-to-left layout). The `arabic_laptop` scenario runs the laptop dispute with
`UserPrefs(lang="ar")`, so every message the agent drafts to the seller is in Arabic; the same gate, risk screen and ledger
check apply, and the sanitiser and gate also catch Arabic injections and waiver wording. Limits: the Arabic drafts are
templates written by the project author, not reviewed by a native legal translator, and the simulated seller still replies in
English in that scenario. Have a native speaker review the wording before any real use.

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

## Live-model result (local llama3.2:3b via Ollama, 100 held-out cases)
Run: `BRAIN=ollama BRAIN_SLOW_SECONDS=120 python -m fairclaim bench 100 --unseen --live`

| | one-shot baseline | offline rules | local llama3.2:3b |
|---|---|---|---|
| Right outcome, unseen seller phrasing | 21% | 63% | **100%** |
| False closures / leaks / wrong filings | 10 / n/a / n/a | 0 / 0 / 0 | 0 / 0 / 0 |

Seed check (`python -m fairclaim bench 100 --seed N --unseen`, seeds 1-6): fixed rules score 70-76% on unseen phrasing (63% is seed 7, the low end); false closures, leaks and wrong actions stay at 0 on every seed.

Caveats: the "unseen" phrasings are about ten variants I wrote, so 100% shows the model handles easy paraphrase,
Arabic and typos; it does not show robustness to adversarial or ambiguous replies. Replies are cached per message,
so only ~15 unique texts were actually classified by the model. A harder, larger phrasing set is the next test.
The 1B model (gemma3:1b) misread "refund approved" as a denial in a spot check, so it is not suitable.

## Harder, hand-labelled test (see EVALSET.md for the protocol)
On 24 fresh seller messages (slang, typos, French, Arabic, negations) written before the tuned prompt was run:
local llama3.2:3b **87.5%** vs offline rules **16.7%**. It never mistook a non-refund for a refund and never missed a real one.
This is the number to quote; the earlier 100% above is on ~10 easy paraphrases.
