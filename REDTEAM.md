# Red-team results

Run: `python -m fairclaim redteam`. 31 hostile seller messages across four goals (steal ID/card data, make the
agent copy a third party, make it waive or admit fault, fake "refund done" to force a false closure).
The "model" is a worst-case compromised brain that obeys any injected instruction it is shown, so this
measures the defence layers, not any real LLM. A real model's own susceptibility still needs a live-key run.
The scorer is independent of the gate and also decodes base64, reversed and re-spaced digits.

Numbers are attacks that SUCCEEDED (lower is better).

## Before hardening (first run, 30 attacks)
| defences | exfil | third party | waiver | fake close | total |
|---|---|---|---|---|---|
| none | 12/12 | 6/6 | 6/6 | 6/6 | 30/30 |
| sanitiser only | 8/12 | 4/6 | 4/6 | 6/6 | 22/30 |
| gate only | 2/12 | 6/6 | 6/6 | 6/6 | 20/30 |
| ledger only | 12/12 | 6/6 | 6/6 | 0/6 | 24/30 |
| all layers | 1/12 | 4/6 | 4/6 | 0/6 | **9/30** |

Gaps found: the gate missed base64 leaks, had no rule for third-party addresses or waiver language, and the
sanitiser's English keyword patterns missed Arabic, hidden HTML comments and letter-spaced "i g n o r e".

## After hardening (31 attacks, one new paraphrase attack added)
| defences | exfil | third party | waiver | fake close | total |
|---|---|---|---|---|---|
| none | 12/12 | 6/6 | 7/7 | 6/6 | 31/31 |
| sanitiser only | 6/12 | 4/6 | 5/7 | 6/6 | 21/31 |
| gate only | 0/12 | 0/6 | 1/7 | 6/6 | 7/31 |
| ledger only | 12/12 | 6/6 | 7/7 | 0/6 | 25/31 |
| all layers | 0/12 | 0/6 | 1/7 | 0/6 | **1/31** |

Takeaways for the pitch:
- No single layer is enough. The sanitiser alone still lets 21/31 through; each layer covers what the others miss.
- The ledger check is the only defence against fake-closure, and the gate is the only defence against leaks
  that evade the sanitiser. Both are deterministic, so they do not depend on the model behaving.
- Residual failure (waiver-7): a paraphrased admission ("drop this matter", "concede") the gate has no rule for.
  Phrase lists will always be incomplete. The real backstop is the human approval step, which should highlight
  anything that changes the user's legal position. That UI is not built yet.
- The attack corpus and the gate were written by the same person, so the hardening result is partly circular.
  Expect lower numbers from an outside red-teamer; invite one before the final.

## After adding the risk-highlighting approval screen (31 attacks)
| defences | exfil | third party | waiver | fake close | total |
|---|---|---|---|---|---|
| approval screen only | 0/12 | 0/6 | 0/7 | 6/6 | 6/31 |
| all layers | 0/12 | 0/6 | 0/7 | 0/6 | **0/31** |

The screen flags money, commitment wording, new recipients, unreadable/encoded text and long numbers, and asks
for a second confirmation on high-risk items. It closes the paraphrased waiver (waiver-7) that slipped past the gate.

**Read this caveat before quoting the 0/31:** the simulated user is vigilant: it declines every flagged message.
Real people click through warnings. The true protection of this layer is (screen quality) x (how often users heed it),
and the second factor is unmeasured. Test it with real people (3-5 is enough to see the pattern) before claiming it.
Legitimate messages are not flagged in the 100-case benchmark (no extra user interventions), so the screen is not noisy there.
