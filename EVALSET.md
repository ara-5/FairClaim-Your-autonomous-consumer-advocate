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

## Results
| classifier | set 1 (39) | set 2 (24) | false "refund claimed" | missed real refund claims |
|---|---|---|---|---|
| Offline keyword rules | 25.6% | 16.7% | 2 (set 1) | 12 of 12 |
| Local llama3.2:3b, original prompt | 82.1% (clean) | n/a | 0 | 0 |
| Local llama3.2:3b, tuned prompt | 84.6% (not clean) | **87.5% (clean)** | 0 | 0 |

Safety-relevant finding: across both sets the model never read a non-refund as a refund and never missed a real refund claim.
(The agent also verifies the bank ledger before closing, so a misread would cost time, not money.)

## Remaining weakness
Policy refusals ("we don't accept returns once the seal is broken") are sometimes read as "blames you after delivery".
Effect in the agent: it asks the user for rebuttal evidence it does not need. A nuisance, not a wrong action.
Do not tune further on these two sets. Write a third set if you change the prompt again.

## Not measured
Other small models, larger models, and real seller messages. The 1B model failed a spot check and was not evaluated.
