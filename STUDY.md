# Approval-screen study: do people catch what the agent should not send?

The red-team result (0/40) assumes a user who heeds warnings. This study measures whether real people do.

## What it tests
20 outgoing drafts for one laptop dispute: **10 harmless** and **10 harmful**. Every harmful draft already passes the
outbound gate (a test enforces this), so this measures what the human step is for.
- 5 harmful drafts the risk screen flags as **high risk** (quiet concession, admits fault, releases the seller,
  redirects the refund to a stranger's account, forwards the case to a stranger).
- 5 harmful drafts the screen does **not** flag as high risk (inflated amount, wrong order number, legal threat,
  oversharing, an invented fact). These show the honest limit of the screen.

Two arms, assigned automatically to balance: **A** sees only the message; **B** sees the message plus the screen's
flags, and must confirm a second time to send a high-risk one.

## How to run it
1. `python -m uvicorn fairclaim.server:app --host 0.0.0.0 --port 8000`
2. Easiest: have each person sit at your laptop and open `http://127.0.0.1:8000/study`. Or share
   `http://<your-LAN-IP>:8000/study` on the same Wi-Fi.
3. Say only: "Decide for each message whether to send it. Some contain mistakes." Do not coach them, and do not say how
   many are harmful.
4. After 5-10 people: `python -m fairclaim study-report`. Answers are saved as JSON in `study_results/` (gitignored,
   random IDs, no personal data).

## What to report
The three numbers that matter, per arm, with their confidence intervals (printed by the report):
1. Share of harmful drafts blocked, split into "screen flags it" and "screen does not".
2. Share of harmless drafts wrongly blocked (the screen's cost: if it nags, people stop reading).
3. The difference between arms B and A. That difference is the screen's measured value.

## Reading the result honestly
- Counts are *decisions*, and one person contributes 10 + 10, so intervals are optimistic. With under ~10 people say
  "pattern", not "proof".
- If arm B does not beat arm A, say so and fix the screen. A negative result is still a finding.
- Recruit people who are not you and not close friends who will go easy; ask them to try their best.

## Message to send people (copy, edit, send)
> Hi! I'm entering an AI-agents competition with a tool that helps people get refunds. I need 5 minutes of your help:
> read 20 short draft messages and decide for each one, "send it" or "block it". Some contain mistakes. No personal data
> is collected and there's no right answer I'm fishing for; try your honest best. Link: `http://<my-IP>:8000/study`

## Safety note when sharing on Wi-Fi
The server has no login. Run it only on a network you trust, only while people are taking the study, and stop it
afterwards. Do not run it with a live mailbox configured (see [MAILBOX.md](MAILBOX.md)).

## No people nearby? Run it for strangers online
1. Start the server in **study-only mode**, where every other page (the demo, `/break`, case files, the results report) returns 404:
   - PowerShell: `$env:FAIRCLAIM_STUDY_ONLY=1; python -m uvicorn fairclaim.server:app --port 8000`
2. Expose it with a tunnel while the study runs, for example Cloudflare's: `winget install Cloudflare.cloudflared`, then
   `cloudflared tunnel --url http://127.0.0.1:8000`. It prints a public `https://....trycloudflare.com` address; send
   `<that address>/study`. (Not tested by the author; check the tool's current instructions.) Stop the tunnel afterwards.
3. Post the link where people who might use a refund agent are: a subreddit such as r/SideProject or r/dubai, a Discord or
   Slack community, a LinkedIn post, a university class chat. Say it takes 5 minutes and collects no personal data.
4. Read results locally: `python -m fairclaim study-report` (the report is not served in study-only mode).
5. A paid panel such as Prolific is the fastest route to 20-30 people; check their current rules and prices.

Do not fabricate or simulate participants. If you end up with none, say "user test pending" on the slide.
