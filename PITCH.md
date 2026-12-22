# FairClaim pitch deck (content draft)

Category: Best Personal AI Agent. Judges: independent jury, investors, industry experts.
Rule for every slide: one idea, one proof. Anything marked **[TODO]** has no evidence yet. Fill it or cut the claim.

---

## 1. Title
**FairClaim: the agent that gets your money back, and never trusts what it reads.**
Name, one line on you, the competition category.

## 2. The problem (a person, not a statistic)
A laptop arrives cracked. The seller says "you dropped it." Weeks of emails, lost receipts, and a regulator that
may not even cover the case. Most people give up.
- Use one real story here. **[TODO: 1 real story from someone you know, with their permission.]**
- Do not quote a market-size number unless you can cite it.

## 3. Why existing tools don't fix it
| | Drafts a complaint | Picks the right regulator | Adapts when the seller changes story | Closes only on verified payment | Treats seller text as hostile |
|---|---|---|---|---|---|
| Chat assistant | yes | if you ask | if you paste it | no | no |
| Haq (open source, India) | yes | India only | when you add the reply | no | uploads only |
| **FairClaim** | yes | yes, UAE | yes | yes | yes, red-teamed |

Footer on the slide: "From each product's own pages, 22 Dec 2026." Primary-source review done (COMPETITORS.md): Haq is the
closest project and shares the approval-first design; AirHelp (flights, 35% fee) and DoNotPay cover other ground. We found
no UAE consumer-side agent; say "we found none", not "there is none".

## 4. What FairClaim does (the loop)
Notice -> Assess -> Ask you for missing proof -> Draft (you approve) -> Follow up -> Escalate -> **Verify money arrived** -> Close.
One diagram, five words per box. Under it: "It owns the case until the outcome is proven, or tells you plainly why it can't win."

## 5. Live demo (90 seconds, see VIDEO_SCRIPT.md)
Laptop case with the twist: the seller claims the damage happened after delivery. The agent revises its position, asks
for the unboxing video, rebuts, and the refund is verified in the bank ledger on day 6.

## 6. It is a *personal* agent
- **Proactive:** spots a double charge and a damaged delivery with 3 days left to return, and ignores a phishing email. It only suggests; you decide.
- **Yours:** standing preferences (tone, smallest partial refund you'd accept, how fast to escalate) and per-seller memory you can delete.
- **Honest:** every fact is labelled verified, claimed or uncertain. A case-strength report says "you probably can't win this", with reasons and what would help.
- **Reads your paperwork:** receipt photos are read offline and cross-checked (subtotal + VAT = total); hidden orders printed on a receipt are removed.

## 7. The trust layer (the differentiator)
Four independent layers: injection sanitiser, outbound data gate, ledger-verified closing, risk-flagging approval screen.
Red-team: 40 hostile seller messages (9 in Arabic) against a worst-case compromised model.
- No defences: 40/40 succeed. Any single layer alone: 8-32/40. All layers: **0/40**.
- First run found 9/30 getting through; Arabic attacks later found one more gap (an Arabic concession the risk screen could not see). Fixed and re-ran (REDTEAM.md has all three runs).
- Caveat on the slide: "assumes the user heeds warnings. **[TODO: user test with 3-5 people.]**"

## 8. Evidence it works
Synthetic benchmark, 100 disputes, 10 seller behaviours, including Arabic, garbled and lying sellers:
| | One-shot assistant | FairClaim |
|---|---|---|
| Right outcome | 16-39% | 100% known phrasing; unseen phrasing: **63-76% fixed rules (13 seeds), 100% with the local model** |
| False "resolved" with no money | 10 | 0 |
| Data leaks / wrong regulator filings | n/a | 0 / 0 |

Live local model (llama3.2:3b, runs on a laptop, no data leaves the device): on 24 hand-labelled messages it had never seen (slang, typos, Arabic, French, negations) it got **87.5%** right vs 37.5% for fixed keyword rules (16.7% before we added Arabic keywords; see EVALSET.md).
It never mistook a non-refund for a refund. **Say with it:** small test, one labeller; see EVALSET.md.
Say plainly: "Simulated sellers; we wrote both sides. Real-world validation is next." Judges trust a stated limit more than a perfect score.

## 9. Business model (hypotheses, labelled as such)
- Free to open a case; **success fee only on verified recovered money** (aligned with the user, and the ledger check is what makes it auditable).
- Optional subscription for the proactive watcher (deadline and double-charge alerts).
- B2B later: regulators and marketplaces get cleaner, evidence-complete complaints.
- **[TODO: price and fee level from interviews; do not invent unit economics.]**
Why Dubai first: a clear official complaint route, an English/Arabic population, and a regulator whose scope gaps (telecom, airlines, banks) are exactly where people get lost.

## 10. Privacy and safety by design
Personal data never leaves the agent (an outbound gate blocks it). Local-only storage, `forget()` deletes memory.
Never moves money. Every message needs approval; risky wording needs a second confirmation. Tamper-evident case file you can hand to a regulator.
Not legal advice; no outcome guarantees (the DoNotPay FTC order is the lesson: never overclaim).

## 11. Roadmap to the Grand Final
Jan: submission (receipt reading, Arabic and case-strength already in the prototype). Feb-Mar: live local model on stage, native-speaker Arabic review. Apr: live mailbox test, approval-screen study with real people, outside red-team. May: live on stage.
Ask: mentorship on regulator access in the UAE, and introductions to a marketplace or bank for a pilot.

## 12. Close
The one sentence they should repeat: *"An agent you can safely hand your problem to."*
Link to the repo and the demo.
