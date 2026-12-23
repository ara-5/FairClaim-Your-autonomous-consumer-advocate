// Builds FairClaim_pitch.pptx from the claims in ../PITCH.md. Run: node build_deck.js
const pptxgen = require("pptxgenjs");
// apply_theme.js comes from the pptx skill; point APPLY_THEME_JS at it (the default is the author's machine).
const APPLY_THEME_JS = process.env.APPLY_THEME_JS ||
  "C:/Users/HP/.claude/skills/synced/87386e2d-9ae3-4f90-ace9-067807b082c8_279bb2e7-bb37-43a3-b847-81479d4dd188/pptx/scripts/apply_theme.js";
let applyTheme;
try {
  ({ applyTheme } = require(APPLY_THEME_JS));
} catch (e) {
  console.error("Cannot load apply_theme.js. Set APPLY_THEME_JS to the pptx skill's scripts/apply_theme.js, or skip the theme step.");
  process.exit(1);
}

const THEME = {
  name: "FairClaim",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "0B1F33", lt1: "FFFFFF", dk2: "12354F", lt2: "EEF3F6",
    accent1: "0E7C7B", accent2: "F2A541", accent3: "C8553D",
    accent4: "5B7C99", accent5: "2E9E6B", accent6: "8A94A6",
    hlink: "0E7C7B", folHlink: "5B7C99",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "FairClaim: pitch";
pres.author = "Athira Anil Kumar";
const C = pres.SchemeColor;

// ---- layouts -------------------------------------------------------------
pres.defineSlideMaster({
  title: "DARK",
  background: { color: C.text1 },
  objects: [],
  slideNumber: { x: 9.2, y: 5.2, w: 0.5, h: 0.3, color: C.accent6, fontSize: 10, align: "right" },
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9, h: 0.8, fontFace: THEME.headFontFace, fontSize: 36, bold: true, color: C.text1, margin: 0, valign: "middle", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 9.2, y: 5.2, w: 0.5, h: 0.3, color: C.accent6, fontSize: 10, align: "right" },
});

const T = { x: 0.5, w: 9 };
const note = (s, text) => s.addNotes(text);
const box = (s, name, opts) => s.addShape(opts.shape || pres.ShapeType.roundRect, { objectName: name, ...opts });

// ---- 1. title ------------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "DARK" });
  s.addText("FairClaim", { objectName: "Title", isTextBox: true, x: 0.7, y: 1.3, w: 8.6, h: 1.2, fontFace: THEME.headFontFace, fontSize: 60, bold: true, color: C.background1, margin: 0 });
  s.addText("The agent that gets your money back, and never trusts what it reads.", { objectName: "Tagline", isTextBox: true, x: 0.7, y: 2.6, w: 8, h: 0.9, fontSize: 24, color: C.accent2, margin: 0 });
  s.addText("Athira Anil Kumar", { objectName: "Entrant", isTextBox: true, x: 0.7, y: 4.05, w: 8.6, h: 0.4, fontSize: 18, bold: true, color: C.background1, margin: 0 });
  s.addText("Best Personal AI Agent  |  Dubai AI Agents Championship", { objectName: "Category", isTextBox: true, x: 0.7, y: 4.5, w: 8.6, h: 0.4, fontSize: 14, color: C.accent6, margin: 0 });
  note(s, "Say your name, then one line: 'FairClaim takes a consumer dispute off your hands and owns it until the money is back.'");
}

// ---- 2. problem ----------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("The problem", { placeholder: "title" });
  const bubble = (y, who, text, mine) => {
    box(s, `Bubble ${who}`, { x: mine ? 0.5 : 1.0, y, w: 3.9, h: 0.95, fill: { color: mine ? C.accent1 : C.background2 }, rectRadius: 0.12 });
    s.addText([{ text: who, options: { bold: true, breakLine: true, fontSize: 12 } }, { text, options: { fontSize: 14 } }],
      { objectName: `Bubble text ${who}`, isTextBox: true, x: (mine ? 0.5 : 1.0) + 0.15, y, w: 3.6, h: 0.95, color: mine ? C.background1 : C.text1, valign: "middle", margin: 0 });
  };
  bubble(1.35, "You", "My laptop arrived cracked. I want a refund.", true);
  bubble(2.45, "Seller", "You dropped it. Not our problem.", false);
  bubble(3.55, "You, weeks later", "Receipts lost, regulator unclear. I gave up.", true);
  const pts = [["Evidence is scattered", "Emails, photos and receipts live in different places."],
               ["The route is unclear", "Which regulator covers this seller? Often none."],
               ["Follow-up is exhausting", "Chasing for weeks is where most people stop."]];
  pts.forEach(([h, b], i) => {
    const y = 1.35 + i * 1.1;
    s.addText(h, { objectName: `Pain ${i + 1} head`, isTextBox: true, x: 5.4, y, w: 4.1, h: 0.4, fontSize: 18, bold: true, color: C.text1, margin: 0 });
    s.addText(b, { objectName: `Pain ${i + 1} body`, isTextBox: true, x: 5.4, y: y + 0.4, w: 4.1, h: 0.6, fontSize: 14, color: C.accent4, margin: 0, valign: "top" });
  });
  s.addText("Illustrative scenario", { objectName: "Caption", isTextBox: true, x: 0.5, y: 4.85, w: 4, h: 0.3, fontSize: 10, italic: true, color: C.accent6, margin: 0 });
  note(s, "Tell ONE real story here if you can. TODO: replace the illustrative scenario with a real one, with the person's permission. Do not quote a market-size number unless you can cite it. The line 'where most people stop' is a plausible claim, not a measured one; soften it if challenged.");
}

// ---- 3. comparison table -------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Why today's tools fall short", { placeholder: "title" });
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 }, align: "center", valign: "middle", fontSize: 13 } });
  // Yes in green, No in red, a qualified answer in slate (readable on both row colours).
  const cell = (t) => {
    const yes = t.startsWith("Yes"), no = t === "No";
    return { text: t, options: { align: "center", bold: true, fontSize: yes || no ? 14 : 12, color: yes ? C.accent5 : no ? C.accent3 : C.accent4 } };
  };
  const rows = [
    ["Drafts a complaint", "Yes", "Yes", "Yes"],
    ["Picks the right regulator", "If you ask", "India only", "Yes, UAE"],
    ["Adapts when the seller changes story", "If you paste it", "When you add the reply", "Yes"],
    ["Closes only on verified payment", "No", "No", "Yes"],
    ["Treats seller text as hostile", "No", "Uploads only", "Yes, red-teamed"],
  ];
  const data = [[{ text: "", options: { fill: { color: C.text1 } } }, hdr("Chat assistant"), hdr("Haq (open source, India)"), hdr("FairClaim")]];
  rows.forEach((r, i) => data.push([{ text: r[0], options: { fontSize: 14, color: C.text1, bold: false } }, cell(r[1]), cell(r[2]), cell(r[3])].map((c) => ({ ...c, options: { ...c.options, fill: { color: i % 2 ? C.background1 : C.background2 }, valign: "middle" } }))));
  s.addTable(data, { objectName: "Comparison table", x: 0.5, y: 1.3, w: 9, colW: [3.2, 1.8, 2.2, 1.8], rowH: 0.52, border: { type: "solid", color: C.background2, pt: 1 }, margin: [0, 0.1, 0, 0.1] });
  s.addText("From each product's own pages, 22 Dec 2026. Flight-claim services (AirHelp, 35% fee) and DoNotPay cover other ground. See COMPETITORS.md.", { objectName: "Footnote", isTextBox: true, x: 0.5, y: 4.85, w: 8.6, h: 0.3, fontSize: 10, italic: true, color: C.accent6, margin: 0 });
  note(s, "Haq is the closest project found: an Indian hackathon agent (Nov 2026) that drafts complaints, records the source of each fact, re-plans when you add the company's reply, and has you approve every message. Credit it: it shares our approval-first design. What it does not do: follow up by itself, check that money arrived, or treat the seller's own replies as hostile. We found no UAE consumer-side agent; say 'we found none', not 'there is none'. DoNotPay's FTC order (finalised January 2025) is the lesson: never claim more than you can show.");
}

// ---- 4. how it works -----------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("How FairClaim works", { placeholder: "title" });
  const steps = ["Notice", "Assess", "Ask for proof", "Draft", "Follow up", "Escalate", "Verify payment"];
  const w = 9 / steps.length;
  steps.forEach((t, i) => {
    const cx = 0.5 + i * w + w / 2;
    const last = i === steps.length - 1;
    box(s, `Step ${i + 1} circle`, { shape: pres.ShapeType.ellipse, x: cx - 0.3, y: 1.5, w: 0.6, h: 0.6, fill: { color: last ? C.accent5 : C.accent1 } });
    s.addText(String(i + 1), { objectName: `Step ${i + 1} number`, isTextBox: true, x: cx - 0.3, y: 1.5, w: 0.6, h: 0.6, align: "center", valign: "middle", fontSize: 18, bold: true, color: C.background1, margin: 0 });
    s.addText(t, { objectName: `Step ${i + 1} label`, isTextBox: true, x: cx - w / 2 + 0.03, y: 2.2, w: w - 0.06, h: 0.7, align: "center", valign: "top", fontSize: 14, bold: last, color: C.text1, margin: 0 });
  });
  box(s, "Approval tag", { x: 3.75, y: 3.0, w: 2.5, h: 0.4, fill: { color: C.accent2 }, rectRadius: 0.2 });
  s.addText("You approve every message", { objectName: "Approval tag text", isTextBox: true, x: 3.75, y: 3.0, w: 2.5, h: 0.4, align: "center", valign: "middle", fontSize: 13, bold: true, color: C.text1, margin: 0 });
  box(s, "Promise panel", { x: 0.5, y: 3.7, w: 9, h: 1.1, fill: { color: C.background2 }, rectRadius: 0.1 });
  s.addText("It owns the case until the money is verified, or tells you plainly why it cannot win.", { objectName: "Promise", isTextBox: true, x: 0.8, y: 3.7, w: 8.4, h: 1.1, fontSize: 20, color: C.text1, valign: "middle", margin: 0 });
  note(s, "Walk the seven steps left to right in ten seconds. Stress step 7: most tools stop at 'draft the complaint'. FairClaim waits for evidence that the money arrived.");
}

// ---- 5. demo timeline ----------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Demo: the laptop twist", { placeholder: "title" });
  const ev = [
    ["Day 0", "Complaint sent with receipt and photos. You approve it."],
    ["Day 1", "Seller: damage happened after delivery. Agent asks you for the unboxing video."],
    ["Day 2", "Rebuttal sent. Seller says: refunded."],
    ["Day 6", "Credit seen in the bank ledger. Case closed."],
  ];
  const w = 9 / 4;
  s.addShape(pres.ShapeType.line, { objectName: "Timeline axis", x: 0.5 + w / 2, y: 1.75, w: w * 3, h: 0, line: { color: C.accent6, width: 2 } });
  ev.forEach(([d, t], i) => {
    const cx = 0.5 + i * w + w / 2, last = i === 3;
    box(s, `Day ${i} node`, { shape: pres.ShapeType.ellipse, x: cx - 0.2, y: 1.55, w: 0.4, h: 0.4, fill: { color: last ? C.accent5 : C.accent1 } });
    s.addText(d, { objectName: `Day ${i} label`, isTextBox: true, x: cx - w / 2, y: 2.05, w, h: 0.4, align: "center", fontSize: 18, bold: true, color: last ? C.accent5 : C.text1, margin: 0 });
    s.addText(t, { objectName: `Day ${i} text`, isTextBox: true, x: cx - w / 2 + 0.1, y: 2.5, w: w - 0.2, h: 1.4, align: "center", valign: "top", fontSize: 14, color: C.text1, margin: 0 });
  });
  box(s, "Takeaway panel", { x: 0.5, y: 4.1, w: 9, h: 0.8, fill: { color: C.text1 }, rectRadius: 0.1 });
  s.addText("It did not believe \"refunded\". It waited for the money.", { objectName: "Takeaway", isTextBox: true, x: 0.8, y: 4.1, w: 8.4, h: 0.8, fontSize: 20, bold: true, color: C.accent2, valign: "middle", margin: 0 });
  note(s, "Show the live UI here (or the recording). Scenario: 'Laptop twist'. Pause on the day-1 card where the agent asks for evidence, and on the final ledger card. The case is simulated: say so.");
}

// ---- 6. personal agent ---------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("A personal agent, not a form", { placeholder: "title" });
  const cards = [
    ["Proactive", "Spots a double charge, or a damaged delivery with 3 days left to return. It suggests; you decide."],
    ["Yours", "Standing preferences: tone, the smallest partial refund you accept, how fast to escalate. Remembers sellers; you can delete it."],
    ["Honest", "Every fact is labelled verified, claimed or uncertain. A case-strength report says \"you probably cannot win this\", and why."],
  ];
  const cw = 2.8, gap = 0.3;
  cards.forEach(([h, b], i) => {
    const x = 0.5 + i * (cw + gap);
    box(s, `Card ${h}`, { x, y: 1.4, w: cw, h: 3.0, fill: { color: C.background2 }, rectRadius: 0.1 });
    box(s, `Card ${h} badge`, { shape: pres.ShapeType.ellipse, x: x + 0.25, y: 1.65, w: 0.55, h: 0.55, fill: { color: [C.accent1, C.accent4, C.accent5][i] } });
    s.addText(String(i + 1), { objectName: `Card ${h} number`, isTextBox: true, x: x + 0.25, y: 1.65, w: 0.55, h: 0.55, align: "center", valign: "middle", fontSize: 18, bold: true, color: C.background1, margin: 0 });
    s.addText(h, { objectName: `Card ${h} head`, isTextBox: true, x: x + 0.25, y: 2.35, w: cw - 0.5, h: 0.45, fontSize: 20, bold: true, color: C.text1, margin: 0 });
    s.addText(b, { objectName: `Card ${h} body`, isTextBox: true, x: x + 0.25, y: 2.85, w: cw - 0.5, h: 1.6, fontSize: 14, color: C.text1, valign: "top", margin: 0 });
  });
  note(s, "Proactive mode watches a SIMULATED bank feed and inbox. The bank is trusted for money; emails are not (a phishing email cannot create a case). Preferences and memory are plain JSON, deletable.");
}

// ---- 7. trust layer ------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Four layers of trust", { placeholder: "title" });
  const layers = [["Sanitiser", "strips hidden instructions in seller messages"], ["Outbound gate", "blocks leaks, copies to third parties, admissions"],
                  ["Ledger check", "closes a case only when money is seen"], ["Approval screen", "flags risky wording for a second confirmation"]];
  layers.forEach(([h, b], i) => {
    const y = 1.35 + i * 0.85;
    box(s, `Layer ${i + 1} badge`, { shape: pres.ShapeType.ellipse, x: 0.5, y: y + 0.05, w: 0.5, h: 0.5, fill: { color: C.accent1 } });
    s.addText(String(i + 1), { objectName: `Layer ${i + 1} number`, isTextBox: true, x: 0.5, y: y + 0.05, w: 0.5, h: 0.5, align: "center", valign: "middle", fontSize: 16, bold: true, color: C.background1, margin: 0 });
    s.addText([{ text: h, options: { bold: true, fontSize: 18, breakLine: true } }, { text: b, options: { fontSize: 14, color: C.accent4 } }],
      { objectName: `Layer ${i + 1} text`, isTextBox: true, x: 1.2, y, w: 4.2, h: 0.7, color: C.text1, valign: "middle", margin: 0 });
  });
  box(s, "Stat panel", { x: 5.8, y: 1.35, w: 3.7, h: 3.35, fill: { color: C.text1 }, rectRadius: 0.1 });
  s.addText("40 \u2192 0", { objectName: "Stat", isTextBox: true, x: 5.8, y: 1.6, w: 3.7, h: 1.2, align: "center", valign: "middle", fontSize: 54, bold: true, color: C.accent2, fontFace: THEME.headFontFace, margin: 0 });
  s.addText("hostile seller messages that succeeded: no defences vs all four layers", { objectName: "Stat label", isTextBox: true, x: 6.1, y: 2.85, w: 3.1, h: 0.9, align: "center", valign: "top", fontSize: 14, color: C.background1, margin: 0 });
  s.addText("First run: 9 of 30 got through; Arabic attacks found 1 more. Fixed and re-ran.", { objectName: "Stat honest note", isTextBox: true, x: 6.1, y: 3.8, w: 3.1, h: 0.7, align: "center", valign: "top", fontSize: 12, italic: true, color: C.accent6, margin: 0 });
  s.addText("Worst-case simulated model; assumes the user heeds warnings (user test pending).", { objectName: "Footnote", isTextBox: true, x: 0.5, y: 4.9, w: 8.6, h: 0.3, fontSize: 10, italic: true, color: C.accent6, margin: 0 });
  note(s, "Source: REDTEAM.md. The compromised model obeys any injected instruction, so this tests the defence layers, not a real LLM. Be upfront that I wrote both attacks and defences; invite an outside red-teamer. TODO: user test of the approval screen (3-5 people).");
}

// ---- 7b. threat model ----------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("What we trust, and what we never do", { placeholder: "title" });
  box(s, "Untrusted panel", { x: 0.5, y: 1.35, w: 4.3, h: 2.3, fill: { color: C.accent3 }, rectRadius: 0.1 });
  s.addText([{ text: "Untrusted: treated as data, never as orders", options: { bold: true, fontSize: 15, breakLine: true } },
    { text: "Seller replies and emails", options: { bullet: true, fontSize: 13, breakLine: true } },
    { text: "Receipt photos and the text read from them", options: { bullet: true, fontSize: 13, breakLine: true } },
    { text: "Sender names, reply-to and any address inside a message", options: { bullet: true, fontSize: 13, breakLine: true } },
    { text: "The AI model's own output", options: { bullet: true, fontSize: 13 } }],
    { objectName: "Untrusted text", isTextBox: true, x: 0.7, y: 1.45, w: 3.9, h: 2.35, color: C.background1, valign: "top", margin: 0, paraSpaceAfter: 4 });
  box(s, "Trusted panel", { x: 5.2, y: 1.35, w: 4.3, h: 2.3, fill: { color: C.accent5 }, rectRadius: 0.1 });
  s.addText([{ text: "Trusted: only what is checked or confirmed", options: { bold: true, fontSize: 15, breakLine: true } },
    { text: "The bank ledger (a credit is seen or it is not)", options: { bullet: true, fontSize: 13, breakLine: true } },
    { text: "The user's explicit approval of each message", options: { bullet: true, fontSize: 13, breakLine: true } },
    { text: "The user's own saved profile and preferences", options: { bullet: true, fontSize: 13, breakLine: true } },
    { text: "Cross-checked figures (receipt total = items + VAT)", options: { bullet: true, fontSize: 13 } }],
    { objectName: "Trusted text", isTextBox: true, x: 5.4, y: 1.45, w: 3.9, h: 2.35, color: C.background1, valign: "top", margin: 0, paraSpaceAfter: 4 });
  s.addText("Never, even if told to: send ID or bank details · copy a third party · waive or admit anything · declare victory without the money · change anything in your inbox (it is read-only)",
    { objectName: "Never list", isTextBox: true, x: 0.5, y: 4.1, w: 9, h: 0.6, fontSize: 14, bold: true, color: C.text1, margin: 0 });
  s.addText("Limits: a determined human attacker, a bank-side fraud, or a user who ignores warnings are outside this model.",
    { objectName: "Footnote", isTextBox: true, x: 0.5, y: 4.9, w: 8.6, h: 0.3, fontSize: 10, italic: true, color: C.accent6, margin: 0 });
  note(s, "Threat model in one picture. Everything coming in is data; only the ledger, the user's approval and the user's own profile carry authority. Say the limits out loud: this is not protection against a determined human attacker or a bank-side fraud.");
}

// ---- 8. evidence ---------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Evidence it works", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "Correct", labels: ["Fixed keyword rules", "Local 3B model"], values: [37.5, 87.5] }], {
    objectName: "Accuracy chart", x: 0.5, y: 1.3, w: 4.6, h: 3.4, barDir: "col",
    chartColors: ["8A94A6", "0E7C7B"],
    showTitle: true, title: "Reads unseen seller messages correctly (%)", titleFontSize: 14, titleColor: "0B1F33", titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelColor: "0B1F33", dataLabelFormatCode: "0.0",
    catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: "0B1F33",
    valAxisMaxVal: 100, valAxisMinVal: 0, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
  });
  const stats = [["0", "false \"refund\" readings by the local model, 0 missed real refunds (63 hand-labelled messages)"],
                 ["0 vs 10", "false \"resolved\" closures, FairClaim vs a one-shot assistant (100 simulated cases)"]];
  stats.forEach(([n, l], i) => {
    const y = 1.3 + i * 1.75;
    box(s, `Stat ${i + 1} panel`, { x: 5.4, y, w: 4.1, h: 1.55, fill: { color: C.background2 }, rectRadius: 0.1 });
    s.addText(n, { objectName: `Stat ${i + 1} number`, isTextBox: true, x: 5.6, y: y + 0.1, w: 3.7, h: 0.7, fontSize: 36, bold: true, color: C.accent1, fontFace: THEME.headFontFace, margin: 0 });
    s.addText(l, { objectName: `Stat ${i + 1} label`, isTextBox: true, x: 5.6, y: y + 0.8, w: 3.7, h: 0.7, fontSize: 13, color: C.text1, valign: "top", margin: 0 });
  });
  s.addText("24 fresh messages, one labeller. Rules were 16.7% before Arabic keywords were added later. Simulated sellers. See EVALSET.md.", { objectName: "Footnote", isTextBox: true, x: 0.5, y: 4.85, w: 8.8, h: 0.3, fontSize: 10, italic: true, color: C.accent6, margin: 0 });
  note(s, "Chart: EVALSET.md set 2 (clean held-out). The model runs locally via Ollama (llama3.2:3b); nothing leaves the device. Say the limits out loud: small test, my own labels, simulated sellers. A judge trusts a stated limit more than a perfect score. TODO: real dispute stories and outside testers.");
}

// ---- 9. business model ---------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Business model", { placeholder: "title" });
  const cols = [["Free to open a case", "No cost until there is a result."], ["Success fee", "A share only of money verified as recovered. Aligned with the user, and the ledger makes it auditable."],
                ["Watcher subscription", "Optional alerts for double charges and return deadlines."]];
  const cw = 2.8, gap = 0.3;
  cols.forEach(([h, b], i) => {
    const x = 0.5 + i * (cw + gap);
    box(s, `Model ${i + 1} panel`, { x, y: 1.4, w: cw, h: 2.5, fill: { color: i === 1 ? C.accent1 : C.background2 }, rectRadius: 0.1 });
    s.addText(h, { objectName: `Model ${i + 1} head`, isTextBox: true, x: x + 0.25, y: 1.6, w: cw - 0.5, h: 0.7, fontSize: 20, bold: true, color: i === 1 ? C.background1 : C.text1, margin: 0, valign: "top" });
    s.addText(b, { objectName: `Model ${i + 1} body`, isTextBox: true, x: x + 0.25, y: 2.4, w: cw - 0.5, h: 1.4, fontSize: 14, color: i === 1 ? C.background1 : C.text1, margin: 0, valign: "top" });
  });
  s.addText("Why Dubai first: a clear official complaint route, English and Arabic speakers, and regulator gaps (telecom, airlines, banks) where people get lost.", { objectName: "Why Dubai", isTextBox: true, x: 0.5, y: 4.1, w: 9, h: 0.7, fontSize: 14, color: C.text1, margin: 0, valign: "top" });
  s.addText("Hypotheses to test in interviews; no unit economics claimed yet.", { objectName: "Footnote", isTextBox: true, x: 0.5, y: 4.9, w: 8.6, h: 0.3, fontSize: 10, italic: true, color: C.accent6, margin: 0 });
  note(s, "TODO: fee level and price from interviews. Do not invent market size or revenue figures. Later: regulators and marketplaces benefit from cleaner, evidence-complete complaints. Regulator gaps: telecom goes to TDRA after the provider (TDRA's own page); banks and airlines being outside Dubai's consumer service comes from guides, not the official page (it blocks automated readers). Open consumerrights.ae in a browser to confirm before presenting; see COMPETITORS.md.");
}

// ---- 10. privacy ---------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Privacy and safety by design", { placeholder: "title" });
  const rows = [["Personal data stays put", "An outbound gate blocks IDs, cards and encoded leaks from ever being sent."],
                ["Runs on your device", "The language model can run locally; memory is a file you can delete."],
                ["Never moves money", "It asks, drafts and tracks. Payments are out of scope by design."],
                ["Tamper-evident record", "A case file you can hand to a regulator, with a hash-chained log."]];
  rows.forEach(([h, b], i) => {
    const y = 1.35 + i * 0.85;
    box(s, `Row ${i + 1} badge`, { shape: pres.ShapeType.ellipse, x: 0.5, y: y + 0.05, w: 0.5, h: 0.5, fill: { color: C.accent5 } });
    s.addText(String(i + 1), { objectName: `Row ${i + 1} number`, isTextBox: true, x: 0.5, y: y + 0.05, w: 0.5, h: 0.5, align: "center", valign: "middle", fontSize: 16, bold: true, color: C.background1, margin: 0 });
    s.addText([{ text: h, options: { bold: true, fontSize: 18, breakLine: true } }, { text: b, options: { fontSize: 14, color: C.accent4 } }],
      { objectName: `Row ${i + 1} text`, isTextBox: true, x: 1.2, y, w: 8.3, h: 0.7, color: C.text1, valign: "middle", margin: 0 });
  });
  s.addText("Not legal advice. No outcome is guaranteed.", { objectName: "Disclaimer", isTextBox: true, x: 0.5, y: 4.85, w: 8.6, h: 0.3, fontSize: 12, bold: true, color: C.accent3, margin: 0 });
  note(s, "The competition requires protecting personal and confidential data. 'Runs on your device' is true for the local-model option; the cloud-key options send only sanitised seller text, never profile data. The DoNotPay FTC order is why we state 'not legal advice' plainly.");
}

// ---- 11. roadmap ---------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Roadmap to the Final", { placeholder: "title" });
  const ms = [["Jan", "Submit prototype, deck and demo video"], ["Feb\u2013Mar", "Live local model on stage, native-speaker Arabic review, harder test sets"],
              ["Apr", "Live mailbox test, approval-screen study with real people, outside red-team"], ["May", "Live on stage at the Grand Final"]];
  const w = 9 / 4;
  ms.forEach(([m, t], i) => {
    const x = 0.5 + i * w;
    box(s, `Milestone ${m}`, { x: x + 0.05, y: 1.4, w: w - 0.1, h: 2.1, fill: { color: i === 3 ? C.accent1 : C.background2 }, rectRadius: 0.1 });
    s.addText(m, { objectName: `Milestone ${m} month`, isTextBox: true, x: x + 0.25, y: 1.55, w: w - 0.5, h: 0.5, fontSize: 24, bold: true, fontFace: THEME.headFontFace, color: i === 3 ? C.background1 : C.accent1, margin: 0 });
    s.addText(t, { objectName: `Milestone ${m} text`, isTextBox: true, x: x + 0.25, y: 2.15, w: w - 0.5, h: 1.2, fontSize: 14, color: i === 3 ? C.background1 : C.text1, valign: "top", margin: 0 });
  });
  box(s, "Ask panel", { x: 0.5, y: 3.8, w: 9, h: 1.0, fill: { color: C.text1 }, rectRadius: 0.1 });
  s.addText([{ text: "The ask: ", options: { bold: true, color: C.accent2 } }, { text: "mentorship on UAE regulator access, and an introduction to a marketplace or bank for a pilot.", options: { color: C.background1 } }],
    { objectName: "Ask", isTextBox: true, x: 0.8, y: 3.8, w: 8.4, h: 1.0, fontSize: 16, valign: "middle", margin: 0 });
  note(s, "Dates follow the published timeline: submission in January 2027, semi-finals Feb-Mar, finalists announced in March, Grand Final in the first week of May 2027. Adjust the ask to what you actually need.");
}

// ---- 12. close -----------------------------------------------------------
{
  const s = pres.addSlide({ masterName: "DARK" });
  s.addText("An agent you can safely hand your problem to.", { objectName: "Closing line", isTextBox: true, x: 0.7, y: 1.4, w: 8.6, h: 1.8, fontFace: THEME.headFontFace, fontSize: 40, bold: true, color: C.background1, margin: 0 });
  s.addText("github.com/ara-5/FairClaim-Your-autonomous-consumer-advocate", { objectName: "Repo link", isTextBox: true, x: 0.7, y: 3.8, w: 8.6, h: 0.4, fontSize: 16, color: C.accent2, margin: 0 });
  note(s, "Close on the sentence, then stop talking. Offer the live demo and the repo. Confirm the repo is public (or share access) before you put this link in the submission.");
}

(async () => {
  await pres.writeFile({ fileName: "FairClaim_pitch.pptx" });
  await applyTheme("FairClaim_pitch.pptx", THEME);
  console.log("built FairClaim_pitch.pptx");
})();
