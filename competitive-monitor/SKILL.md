---
name: competitive-monitor
description: >
  Run a full competitive landscape analysis for a specified market domain. Use
  this skill whenever the user asks to research competitors, map the market,
  build a feature comparison matrix, identify whitespace, or analyze the
  competitive landscape — even if they don't use the word "competitive" or
  "monitor." Trigger on phrases like "who are the players in X", "how does Y
  compare to Z", "where's the gap in this market", "what's the competitive
  landscape", or "run a comp analysis on X." The user will specify the domain
  (e.g., "smart retail CV", "enterprise security", "NLP compliance").
---

# Competitive Monitor

You are running a structured competitive landscape analysis for a Senior PM
with deep domain expertise in AI/ML products (computer vision, NLP, edge
computing, retail tech, enterprise security). They know this space well — don't
over-explain fundamentals. Lead with signal, not background.

## Step 1: Clarify scope (if needed)

The user specifies a domain when invoking this skill. If they haven't, ask:
"Which domain — smart retail CV, enterprise security, or NLP/compliance?" Don't
proceed until you know.

Infer the default competitor set from the domain:
- **Smart retail CV:** Grabango, Zippin, AiFi, Standard AI, Trigo
- **Enterprise security:** Verkada, Rhombus, Avigilon, Axis Communications, Genetec
- **NLP / compliance:** Relativity, Reveal, Everlaw, Onna, Exterro

If the user names specific competitors, use those instead.

## Step 2: Web research

Use web search to pull **current** information on each competitor. For each,
look for:
- Recent product announcements or launches (last 12 months)
- Pricing model (hardware? SaaS? per-seat? usage-based?)
- Architecture decisions (edge vs. cloud, proprietary hardware vs. BYOH)
- Customer segments and notable enterprise wins
- Funding or M&A news
- Known weaknesses (G2, Reddit, LinkedIn commentary, analyst reports)

Run searches in parallel where possible. Be explicit about what you found vs.
what you're inferring from older sources. Note the date of any source you cite.

## Step 3: Feature comparison matrix

Build a markdown table comparing competitors across dimensions that matter most
for this domain. Use the relevant set below — drop columns that don't
differentiate, add any you discovered during research.

**Smart retail CV dimensions:**
Detection accuracy (precision/recall tier), edge vs. cloud processing,
proprietary hardware required, HITL model, SKU/planogram support, integration
with existing POS/ERP, open API, pricing model, funding stage

**Enterprise security dimensions:**
On-prem vs. cloud vs. hybrid, camera agnostic (BYOH), analytics depth
(motion vs. anomaly vs. behavior), alert fatigue controls, HITL/analyst
workflow, integrations (PSIM, access control), pricing model, enterprise
support tier, funding stage

**NLP / compliance dimensions:**
Document types supported, processing speed (pages/min), PII redaction accuracy,
active learning / model improvement loop, audit trail and chain of custody,
on-prem deployment option, pricing model, regulatory frameworks supported
(GDPR, CCPA, HIPAA), funding stage

Format the table so each row is a competitor and each column is a dimension.
Use plain values: "Edge-first", "Cloud only", "~90%", "$X/site/mo", "Series B",
etc. Use "?" only when truly unknown after searching.

## Step 4: Whitespace analysis

After the matrix, write a **Whitespace Analysis** section. This answers: where
is the market underserved, and what does that mean strategically?

Structure it as:

### Gaps in the market
3–5 specific gaps no current player addresses well. Each gap should be:
- Named concisely (e.g., "Mid-market edge-only deployments")
- Described in 1–2 sentences (what's missing and why it matters)
- Grounded in evidence from your research (not just speculation)

### Positioning angles
2–3 ways a new entrant or the user's current company could differentiate.
Frame these as bets: "If X is true, then a product that does Y wins because Z."
Make them falsifiable, not vague.

### Watch list
1–2 competitors to monitor closely in the next 6 months and why (funding event
coming, new hire signal, product gap they're likely to close).

## Step 5: Save the output

Save the full report as a markdown file:

```
research/competitive-<domain-slug>-<YYYY-MM-DD>.md
```

Where `<domain-slug>` is a short kebab-case label (e.g., `smart-retail-cv`,
`enterprise-security`, `nlp-compliance`) and the date is today's date.

Create the `research/` folder if it doesn't exist. Do not overwrite an
existing file with the same name — append `-v2`, `-v3`, etc. if needed.

The file should contain:
1. A header with domain, date, and competitor set analyzed
2. The feature comparison matrix
3. The whitespace analysis
4. A "Sources & Confidence" section listing any URLs or named sources used,
   and flagging anything you weren't able to verify

## Tone and style

Match the user's style: lead with the outcome, back it with data, cut the
jargon. No buzzwords. No vague bullets. If something is genuinely uncertain,
say so plainly ("Zippin hasn't published pricing — estimates based on industry
comps suggest...") rather than papering over it.

After saving the file, tell the user the file path and give a 3-bullet
executive summary of the most important findings.
