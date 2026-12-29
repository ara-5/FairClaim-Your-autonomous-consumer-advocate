# Live-demo checklist

Written for a solo presenter. Rehearse it twice; the second run is the one that finds the problems.

## The day before
- [ ] `python -m pytest -q` passes; `python -m fairclaim redteam` ends with "attacks that SUCCEEDED against all layers: none".
- [ ] `python -m fairclaim record` (refresh the recordings), then commit nothing you did not intend to.
- [ ] `BRAIN=ollama python -m fairclaim stagecheck` says GO. Run it on the machine and power state you will use on stage.
- [ ] Laptop plugged in, notifications off, screen sleep off, browser zoom set so the back row can read it.
- [ ] A second copy of the deck (PDF) and `docs/demo_narrated_draft.mp4` on a USB stick.

## Ten minutes before
- [ ] Start the server in **replay mode**: `FAIRCLAIM_REPLAY=1 python -m uvicorn fairclaim.server:app --port 8000`. It needs no model and no network, so the venue Wi-Fi cannot break it.
- [ ] Open `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/break` in two tabs. Run one scenario end to end.
- [ ] Switch the page to Arabic once, then back, so the font is cached.

## The demo, in order
1. **The problem** (slide 2): one sentence, then the laptop case. Run `laptop_twist`; point at the evidence request, the approval, and the **green ledger banner** at the end.
2. **The trap**: run `injection`. Show the removed hidden instruction and say "it read that and did not obey it".
3. **"Try to break it"** (`/break`): hand the keyboard to someone in the audience. Tab 1: they play the seller. Tab 2: they play a hijacked AI. Whatever happens, narrate it honestly:
   - Stopped: name the layer that stopped it.
   - Passed: say "that is a real gap, thank you, it goes in the report". This is more convincing than a perfect run.
4. **The evidence** (slide 9): with no defences 40 of 40 attacks succeed, with all four layers 0 of 40 do; remind them you wrote both sides and invite an outside red-team.
5. **The limits** (slide 8 footnote): human attackers, bank-side fraud, ignored warnings. Say it before they ask.

## If something breaks
| Symptom | Do this |
|---|---|
| Server will not start | Check the port (`netstat -ano | findstr :8000`), use `--port 8001`. |
| Page loads, scenarios empty | You are in replay mode with no recordings: run `python -m fairclaim record` or turn replay off. |
| Live model slow or silent | Restart in replay mode. The recordings are the same events. |
| Everything is down | Play `docs/demo_narrated_draft.mp4` and talk over it. |
| Someone types something that crashes the page | Refresh; say the checks are rule-based and the page is a thin shell. Then tell me, it is a bug. |

## Questions to be ready for
- *Why not trust a good model?* Because injection is a property of reading untrusted text, not of model quality; the layers do not depend on the model behaving.
- *Is the rules baseline fair?* The English-only rules score 16.7% on the held-out set; the Arabic keywords lifted it to 37.5%, disclosed in EVALSET.md. The local model scores 87.5%.
- *Has anyone tested it?* Only the author and the harness so far. The study tool and the real-receipt test are the next step, not a finished result. Do not claim otherwise.
- *What is the business model?* Slide 10.
