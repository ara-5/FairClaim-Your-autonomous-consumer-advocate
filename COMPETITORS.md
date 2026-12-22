# Competitor and routing review

Second pass, 22 Dec 2026, replacing the first pass of 2 Nov 2026. Each fact says where it was checked:
**primary** (the organisation's own page, read directly), **secondary** (news, guides or search-engine copies of an
official page), or **not verified**. Only primary facts go on a slide without a caveat.

## Landscape

| Player | What it does | Where it stops | Checked |
|---|---|---|---|
| **DoNotPay** | Calls itself "Your AI Consumer Champion" and "The AI that fights for you": 100+ AI tools to fight companies, protect privacy, find money. "Not a law firm." | The FTC's order (finalised Jan 2025, announced 11 Feb 2025) bars it from claiming to substitute for a professional service without evidence; USD 193,000 in relief. Its site does not describe verifying a payout or defending against hostile replies. | Primary: donotpay.com, ftc.gov case page |
| **Haq** (open source, India) | "An AI agent that takes an Indian consumer from 'they refused my refund' to an escalation the company has to answer." Records each fact with its source; a verifier blocks unsupported claims; re-plans when the user adds the company's reply; the user approves every message. Screens text inside evidence as data. | India only (failed UPI debits and online orders). Never sends or follows up by itself (reminds the user). No check that money actually arrived. Hackathon project (Meta hackathon, Nov 2026), 2 stars, no evaluation figures. | Primary: its GitHub README |
| **AirHelp** | Flight delay, cancellation and denied-boarding compensation, up to USD 650. | Flights only. Fee: 35% of the compensation (incl. VAT), plus 15% legal-action fee in about 3% of cases. | Primary: airhelp.com, fees page (9 Nov 2026) |
| **Rocket Money** | Subscription cancelling and bill negotiation. | Bills, not disputes or refunds. Fee 35-60% of first-year savings; from 2 Nov 2026 negotiation is only for Premium+ members, with no success fee. | Primary: its help centre (2 Nov 2026) |
| **Complaint Warrior** (preprint, 8 Jul 2026) | A seven-layer multi-agent design for consumer-rights enforcement: intake, company interaction, negotiation, legal workflow. | A design paper, not peer-reviewed; product status and evaluation unknown. | Secondary: search abstract only (the preprint page blocks automated readers) |
| Merchant-side tools (Fini, Zowie and others) | Automate refunds and disputes for businesses. | They act for the seller. | Not re-checked |
| **Official channels** | Dubai: the Department of Economy and Tourism's Consumer Rights service (consumerrights.ae). Telecom: TDRA's free dispute service, *after* a complaint to the provider. Federal: Ministry of Economy, 800 1222. | They decide complaints; they do not gather your evidence, chase the seller or verify the payout. | Primary: u.ae consumer-protection page; tdra.gov.ae dispute-resolution page |

No UAE consumer-side dispute agent turned up in this search (web search, GitHub; app stores not searched).
Absence in a search is not proof; say "we found none", not "there is none".

## What is new in FairClaim, and what is not

Not new, so do not pitch it as new: drafting complaints, escalating them, asking the user to approve, labelling facts with
their source (Haq does this too), and treating uploaded evidence as data (Haq).

Not found in any product or project above:
1. **Closing only on verified money**: a case closes when the bank ledger shows the credit, not when the seller says "refunded".
2. **Seller replies treated as hostile input**, with a measured red-team result (40 attacks, 0 succeed against all layers).
3. **Revising the case on its own when the seller changes story** (Haq re-plans when the user adds the reply; FairClaim
   reads the reply, labels the claim and asks the user for the specific evidence that rebuts it).
4. **Routing by jurisdiction in the UAE**: Dubai's consumer service, a sector regulator, or "no regulator covers this",
   always after the seller has had its chance.

## Routing rules vs findings (rules.py)

| Rule in the code | Status |
|---|---|
| Telecom goes to a sector channel, not DET | Consistent. TDRA's own page: "First, the customer (applicant) must submit a complaint to the service provider", then TDRA. Primary. |
| Banks go to a sector channel | Consistent with DET's exclusions as quoted by guides and search copies (banks, insurance, real estate, tourism, construction). Secondary: consumerrights.ae refuses automated readers. The bank route (Central Bank / Sanadak) is not verified. |
| Airlines go to a sector channel | Consistent with "tourism" being excluded. Secondary. The aviation complaint route is not verified. |
| Utilities excluded | Reported by guides. Secondary. |
| `in_dubai` stands in for "trader licensed in Dubai" | Guides report the trade licence must be issued in Dubai (not a free zone or another emirate). Secondary. The agent should treat it as "uncertain" until the licence is checked. |

## Design lessons kept
1. Regulators worry that agents will flood complaint systems: the agent caps messages per case and files one regulator
   complaint per case (rules.py).
2. The DoNotPay order punishes claims without evidence: say "not legal advice", guarantee nothing, publish the
   benchmark including the weak results.

## Still to check (needs a browser, about 30 minutes)
- [ ] consumerrights.ae eligibility and exclusions page, read in a browser (it blocks automated readers).
- [ ] The bank complaint route (Central Bank / Sanadak) and the aviation route.
- [ ] App stores and Product Hunt for consumer dispute agents in the UAE and GCC.
- [ ] The Complaint Warrior preprint's evaluation section.

## Sources (read 22 Dec 2026)
- [FTC: DoNotPay case page](https://www.ftc.gov/legal-library/browse/cases-proceedings/donotpay)
- [DoNotPay home page](https://donotpay.com/)
- [Haq on GitHub](https://github.com/Shukla070/Haq)
- [AirHelp fees](https://www.airhelp.com/en/our-fees/)
- [Rocket Money: bill negotiation charge explained](https://help.rocketmoney.com/en/articles/9744474-bill-negotiation-charge-explained)
- [u.ae: consumer protection](https://u.ae/en/information-and-services/justice-safety-and-the-law/consumer-protection)
- [TDRA: dispute resolution with service providers](https://tdra.gov.ae/en/Services/dispute-resolution-with-service-providers)
- [Complaint Warrior preprint](https://www.preprints.org/manuscript/202607.0600) (abstract via search only)
- Secondary, for DET exclusions: [Gulf News guide](https://gulfnews.com/living-in-uae/ask-us/how-to-file-a-consumer-complaint-in-dubai-for-overpricing-defective-products-or-poor-service-1.500084491), [casedaleel guide](https://casedaleel.com/en/guides/uae-consumer-complaint-where-to-complain/)
