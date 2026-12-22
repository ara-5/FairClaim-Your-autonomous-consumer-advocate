# Classifier evaluation on hand-labelled seller messages

Run: `python -m fairclaim evalset [--v2] [--live]` (live = the brain chosen by `BRAIN=...`, e.g. `BRAIN=ollama`).
These messages are independent of the simulator and of the rule keywords. They include negations, indirect wording,
slang, typos, French and Arabic. Labels were written by one person (me) and could be argued on a few items.

## Protocol (so the numbers can be trusted)
1. Set 1 (39 messages) was written first and run once, with no tuning. That run is the held-out result for set 1.
2. Its failures exposed weakness on refusals. I rewrote the model prompt in general terms (no example copied).
3. Set 2 (24 fresh messages) was written BEFORE the new prompt was run on it. Set 2 is the clean held-out test of the new prompt.
4. Set 1 re-run with the new prompt is NOT held-out any more (I had seen its failures). Reported for completeness only.
5. The cache is keyed by prompt version, so a prompt change never reuses stale answers.
6. A live run only counts if every answer came from the model. If a call fails or is too slow (for example, another
   program is using the GPU), the brain quietly answers with the keyword rules; `evalset --live` and `bench --live` now
   print how many answers fell back and exit with code 2. Re-run when the model is idle: received answers are cached.
   (Re-checked on 22 Dec 2026: current code, idle model, same 84.6% and 87.5%. Under load, the same command had printed
   51.3% with no warning, which is what this check now prevents.)

## Results
| classifier | set 1 (39) | set 2 (24) | false "refund claimed" | missed real refund claims |
|---|---|---|---|---|
| Offline keyword rules, English keywords only (as first written) | 25.6% (clean) | 16.7% (clean) | 2 (set 1) | 12 of 12 |
| Offline keyword rules, with Arabic keywords added later (current code) | 35.9% (not clean for Arabic items) | 37.5% (not clean for Arabic items) | 2 (set 1) | 10 of 12 |
| Local llama3.2:3b, original prompt | 82.1% (clean) | n/a | 0 | 0 |
| Local llama3.2:3b, tuned prompt | 84.6% (not clean) | **87.5% (clean)** | 0 | 0 |

Safety-relevant finding: across both sets the model never read a non-refund as a refund and never missed a real refund claim.
(The agent also verifies the bank ledger before closing, so a misread would cost time, not money.)

## Arabic keywords for the rules were added after seeing these sets
A demo scenario with an Arabic seller exposed that the rules read an Arabic "damage happened after delivery" denial as a
stall. I added general Arabic keyword lists (not sentences copied from the sets). The sets' Arabic items are therefore no
longer held-out for the rules baseline, which is why it moved from 16.7% to 37.5% on set 2. The English-only rows are the
clean baseline; the current code is what `python -m fairclaim evalset --v2` prints. The model rows are unaffected.

## Remaining weakness
Policy refusals ("we don't accept returns once the seal is broken") are sometimes read as "blames you after delivery".
Effect in the agent: it asks the user for rebuttal evidence it does not need. A nuisance, not a wrong action.
Do not tune further on these two sets. Write a third set if you change the prompt again.

## Not measured
Other small models, larger models, and real seller messages. The 1B model failed a spot check and was not evaluated.
