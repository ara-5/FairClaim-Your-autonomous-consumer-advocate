# Demo video script (target 2:00)

Format: screen recording of the UI (served in replay mode so nothing can fail), your voice over it, no music needed.
Record the UI at 1080p, browser zoom ~110%, and use "Auto-play" or "Next step" at a calm pace. Speak slower than feels natural.
Pre-flight: `python -m fairclaim record`, then `FAIRCLAIM_REPLAY=1` and start the server. Run the whole script twice before recording.

| Time | On screen | You say |
|---|---|---|
| 0:00-0:12 | Title card, then the laptop case goal text | "A laptop arrives cracked. The seller says you dropped it. Most people give up. FairClaim doesn't." |
| 0:12-0:30 | Pick *Laptop twist*, click Run. Route card, fact cards | "I tell it one sentence. It checks the receipt, picks the right complaint route, and labels what it knows: verified, or only claimed." |
| 0:30-0:50 | Complaint card with the green "approved by you" line | "Nothing leaves without my approval. Here is the first complaint." |
| 0:50-1:10 | Seller denial card, then "ask user" and rebuttal card | "Now the twist. The seller says the damage happened after delivery. It doesn't just resend. It asks me for the unboxing video, and rebuts with it." |
| 1:10-1:25 | Refund claimed card, then the verified ledger card and Closed | "The seller says 'refunded.' It doesn't believe that. It waits for the money to show up in my bank, then closes the case." |
| 1:25-1:45 | Switch to *Hidden instructions* scenario; red "Blocked" card | "Sellers can lie to the agent too. This email hides orders to steal my ID. It is stripped and never obeyed." |
| 1:45-1:55 | Show the red-team numbers (REDTEAM.md table) | "We attacked it with 31 hostile messages. Without protections, all 31 worked. With all four layers, none." |
| 1:55-2:00 | Case file button, then title card with repo link | "FairClaim: an agent you can safely hand your problem to." |

Cut candidates if you run over: the hidden-instructions segment (keep the red-team numbers), then the case file.
Do not add: market-size claims, "AI-powered" slogans, or any number you have not measured.

## If you have the live-model result
Replace the 1:45-1:55 line with: "On seller replies it had never seen, a small model running on my own laptop got every one of 100 test cases right, against 63% for fixed rules. Nothing leaves the device."
This number is measured (README, "Live-model result"). Keep the "100 simulated cases" caveat in the voiceover or on a caption.

## Recording checklist
- [ ] Replay mode on, internet off, no notifications.
- [ ] Browser zoom set, window cropped, no personal tabs visible.
- [ ] Audio recorded separately in a quiet room; trim silences.
- [ ] Captions in English (submission is English-only); add Arabic captions if time allows.
- [ ] Final length under 2:00; check it plays on a phone.
