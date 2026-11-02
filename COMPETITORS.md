# Competitor and routing review (first pass, 2 Nov 2026)

Status: a first pass from web search, mostly secondary sources. Items marked UNVERIFIED must be checked
against primary sources before they go into the pitch deck.

## Landscape

| Player | What it does | What it does NOT do | Confidence |
|---|---|---|---|
| DoNotPay | Consumer-rights and dispute assistance | FTC final order (Jan 2025): $193k relief, may not claim it performs like a human lawyer without evidence. Reportedly now brands itself an "AI consumer champion" with a not-a-law-firm disclaimer | FTC facts: reported by several outlets; current branding: UNVERIFIED (one blog) |
| Rocket Money | Subscription cancellation concierge, bill negotiation (success fee, figures vary 30-60% by source) | Defective-product or refund disputes, evidence building, regulator escalation | Mechanics consistent across reviews; fees UNVERIFIED (affiliate sites disagree) |
| AirHelp | Flight-disruption compensation | Anything outside flights | Not researched in this pass |
| "Complaint Warrior" (2026 preprint) | Multi-agent framework: intake, negotiation, chargeback initiation, human oversight | Not peer-reviewed; unclear if a product | UNVERIFIED |
| ClapBack AI (startup profile) | Generates complaints and escalates for refunds | Unknown | UNVERIFIED |
| Merchant-side vendors (Fini, Zowie, Findustry...) | Automate refunds and disputes for businesses | They act for the seller, not the consumer | Marketing material |
| Official portals (Dubai Consumer Rights, DCAA for aviation) | Formal complaint handling | They do not gather your evidence, chase the seller, or verify payout | Secondary sources |

## Honest read on novelty
- Complaint drafting and escalation for consumers already exists (DoNotPay, ClapBack, research prototypes).
  Do NOT pitch "AI that writes complaints" as new.
- What I did not find: a consumer-side agent that (a) routes between regulators by jurisdiction, (b) revises
  its case when the seller changes their story, (c) closes a case only on verified payment, and (d) treats
  seller messages as hostile input. That is your defensible angle, but absence in a shallow search is not proof.
  Spend an hour on the primary sources below and on app stores before claiming it.
- Regulatory risk is real: the DoNotPay order shows regulators punish overclaiming. Keep "not legal advice",
  no outcome guarantees, and show measured results only.

## Routing rules vs findings (rules.py)
- Telecom excluded from Dubai DET: corroborated by multiple guides. TDRA as the right regulator: UNVERIFIED.
- Airlines: guides point to the Dubai Civil Aviation Authority passenger-rights framework, not DET. Your
  rules.py sends airlines to a "sector channel", which fits. Name the real channel only once verified.
- Utilities (electricity/water) and expired food, real estate, cases needing technical expertise: also reported excluded.
  Add "expired food" and "needs technical expertise" if you widen scope.
- Core test reported: the business must be DET-licensed. Our `in_dubai` flag is a stand-in for that. The
  real signal is the trade licence, which an agent would have to look up, so make it an explicit "uncertain"
  fact rather than assuming.
- Banks and cybercrime: reported out of scope.
- Primary sources to check: consumerrights.gov.ae and its eligibility page, the DCAA passenger-rights directive,
  the call centre 600 545 555 (reported) for eligibility questions.

## Design lessons to adopt
1. Duplicate flooding: a CFPB-related article reports regulators worry that agents will spam complaint systems.
   Add a rate limit and one-open-complaint-per-case rule to the agent, and say so in the pitch.
2. A wrong refund approval can trigger a chargeback (merchant side); on the consumer side the mirror risk is a
   false claim. Keep the verified/claimed labels visible in the UI.
3. Avoid DoNotPay's trap: publish the benchmark, including the held-out 63% result, instead of headline claims.

## Next verification tasks (about 1-2 hours)
- [ ] Read consumerrights.gov.ae eligibility and exclusions directly.
- [ ] Read the DCAA passenger-rights directive and complaint platform page.
- [ ] Review DoNotPay's current site and pricing, and AirHelp's scope and fee.
- [ ] Search app stores and Product Hunt for consumer dispute agents in the UAE and GCC.
- [ ] Find the Complaint Warrior preprint and read its evaluation.

## Sources
- [FTC DoNotPay coverage](https://www.mychesco.com/a/news/national/ftc-cracks-down-on-misleading-ai-robot-lawyer-what-every-consumer-should-know)
- [FTC final order summary](https://getcoai.com/news/ftc-bans-donotpays-ai-lawyer-claims-and-orders-refunds)
- [Gulf News: Dubai consumer complaint guide](https://gulfnews.com/living-in-uae/ask-us/how-to-file-a-consumer-complaint-in-dubai-for-overpricing-defective-products-or-poor-service-1.500084491)
- [Emirates247: DET platform](https://www.emirates247.com/uae-guide/dubai-consumer-complaints-how-to-file-a-complaint-and-get-help-from-det-platform/3647)
- [Khaleej Times: faulty product complaint](https://khaleejtimes.com/life-and-living/dubai-received-a-faulty-product-how-to-file-a-consumer-complaint?amp=1)
- [Rocket Money review (Fortunly)](https://fortunly.com/reviews/rocket-money-review)
- [Complaint Warrior preprint](https://www.preprints.org/manuscript/202607.0600)
- [CryptoSlate: agents and complaint volumes](https://cryptoslate.com/ai-agents-hijack-online-shopping-forcing-a-6b-merchant-crisis/)
