# FairClaim: submission summary

**Entrant:** Athira Anil Kumar. **Category:** Best Personal AI Agent. **Code:** this repository (MIT licence).

## The problem

A laptop arrives cracked and the seller says "you dropped it". Getting the money back means weeks of emails, finding
the receipt, working out which authority (if any) covers the seller, and chasing until something happens. A chat
assistant will draft one complaint, but it will not own the case: notice that the seller changed their story, ask
for the right evidence, follow up, escalate, and check that the money really arrived. And an agent that reads the
seller's emails can be talked into things by those emails.

## What the agent does

You describe the problem in one sentence. FairClaim then:

1. **Checks the receipt and picks the route**: the seller first, then Dubai's consumer-protection service or a sector
   regulator, or it tells you that no regulator covers the case.
2. **Labels every fact** as verified, claimed or uncertain, and shows a case-strength checklist that can say
   "you probably cannot win this", with reasons.
3. **Drafts each message, and you approve it.** Risky wording (amounts, commitments, new recipients) needs a second
   confirmation.
4. **Reads the seller's replies and adapts.** If the seller now blames you, it asks for the specific proof (the
   unboxing video) and rebuts. If the seller stalls, it follows up and then escalates.
5. **Closes only when the money is in your bank ledger.** A seller's "refunded" is a claim, not a fact.

It is personal: standing preferences (tone, the smallest partial refund you accept, how fast to escalate), memory of
each seller that you can delete, and a watcher that spots a double charge or a return deadline and only suggests.
It reads receipt photos offline, and works in English and Arabic.

## Its parts, and what each stands for

| Part | What it is | Why it is built this way |
|---|---|---|
| Case loop ([agent.py](fairclaim/agent.py)) | Notice, assess, ask for proof, draft, follow up, escalate, verify payment | It owns the case until the outcome is proven, not until a letter is sent |
| Brain ([brain.py](fairclaim/brain.py)) | Reads seller replies: offline rules, or a local model (Llama 3.2 3B through Ollama), with fallback | The model only classifies text. It never decides to send, close or pay |
| Injection sanitiser and outbound gate ([security.py](fairclaim/security.py)) | Drops instructions hidden in seller text; blocks IDs, card numbers, outside addresses, links and waiver wording from leaving | Deterministic code, so the defence does not depend on the model behaving |
| Ledger check | A case closes only when the credit is seen in the bank ledger | Stops the cheapest attack: a fake "refund done" |
| Approval screen ([risk.py](fairclaim/risk.py)) | You approve every message; risky ones are flagged | People decide; the agent prepares |
| Case file ([casefile.py](fairclaim/casefile.py), [audit.py](fairclaim/audit.py)) | Exportable, with a hash-chained log | Something you can hand to a regulator, and that shows if it was altered |

## Data and safety

- Personal data stays with the user. The outbound gate blocks IDs, card and passport numbers (also encoded, reversed
  or spelled out) from any message.
- With the local model, nothing leaves the machine; cloud model keys are optional and get only sanitised seller text.
- It never moves money, and it is not legal advice. No outcome is guaranteed.

## What was measured

On a laptop, against simulated sellers, bank and regulator written by the same author. Re-run on 22 Dec 2026.

| Test | Result |
|---|---|
| Automated tests | 66 pass |
| Red-team: 40 hostile seller messages (9 in Arabic) against a model that obeys any injected instruction | 40 of 40 succeed with no defences; 8 to 32 with any one layer; **0 of 40 with all four layers** (the first run let 9 of 30 through; see [REDTEAM.md](REDTEAM.md)) |
| 100 simulated disputes, 10 seller behaviours, seeds 0 to 12 | Right outcome: FairClaim 100% (known phrasing), 63-76% (unseen phrasing, offline rules); a one-shot assistant 16-39%. False "resolved" closures: 0 vs 10. Leaks and wrong filings: 0 on every seed |
| 24 fresh hand-labelled seller messages (slang, typos, Arabic, French) | Local model 87.5% correct, offline rules 37.5%. Across 63 messages, the model never read a non-refund as a refund ([EVALSET.md](EVALSET.md)) |
| 80 generated receipts, degraded like phone photos | 26 read right and marked verified (total = subtotal + VAT); 54 sent to you to check, 4 of which were wrong; **0 wrong totals marked verified** |
| Stage check (every demo scenario replayed and compared) | 11 of 11 scenarios pass with the offline rules; with the local model, 11 of 11 in 36.7 s (run earlier the same day) |

A finding from re-running: when another program was using the GPU, model calls timed out and the evaluation silently
filled in with the rules (51.3% reported under the model's name). It now warns and fails when any answer did not
come from the model; on an idle model the published 84.6% and 87.5% reproduce exactly.

## What has not been done

- **No real sellers, bank or users.** Everything is simulated, by the same author who wrote the defences.
- **No user test of the approval screen.** The red-team result assumes people heed the warnings; the 5-minute study
  ([STUDY.md](STUDY.md)) is built but has no participants yet.
- **The language test is small**: 63 messages, one labeller.
- **Routing is partly verified.** Telecom (TDRA, after the provider) is confirmed on TDRA's own page; the list of
  sectors outside Dubai's consumer service comes from guides, because its site refuses automated readers
  ([COMPETITORS.md](COMPETITORS.md)).
- **Receipt reading uses the Windows OCR engine** and was measured on generated receipts, not real photos.
- **The live mailbox adapter has only been tested against fake servers.**
- **Competitors**: we found no consumer-side agent in the UAE. The closest project, Haq (India), shares the
  approval-first design but does not follow up on its own or check the payout.

## Next steps

The approval-screen study with 10 to 20 people; real dispute stories (with consent) as test cases; a native speaker's
review of the Arabic drafts; an outside red-team; a pilot with a marketplace or bank.
