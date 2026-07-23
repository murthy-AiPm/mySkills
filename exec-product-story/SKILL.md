---
name: exec-product-story
description: Create or update executive/investor-ready HTML product story briefs from existing PM artifacts. Use when the user asks for an executive summary, investor pitch narrative, leadership brief, HTML presentation, product story dashboard, prototype pitch, market snapshot, case-study summary, eval-backed narrative, or similar artifact using research, competitive analysis, prototype walkthroughs, PRDs, metrics, evals, user testimonials, or portfolio case studies.
---

# Exec Product Story

Use this skill to synthesize product artifacts into a polished, self-contained HTML narrative for executives, investors, or senior leadership. The output should sell the product logic convincingly without sounding like marketing fluff: market pain, wedge, prototype, evidence, risks, and recommendation.

## Workflow

1. Scope the artifact.
   - Confirm the destination folder from the user request.
   - If the user says to keep output in a specific folder, write only there.
   - Do not create or modify skills unless explicitly asked.

2. Gather source material.
   - Prefer local artifacts over memory.
   - Read relevant research, competitive analysis, PRD/specs, prototype walkthroughs, case studies, eval results, metrics, testimonials, and existing HTML summaries.
   - Use source-backed evidence. If the user asks for latest market facts or the available artifacts are stale, browse or ask before claiming current facts.

3. Extract the executive story.
   - Thesis: the product bet in one sentence.
   - Top problems: 3 concrete pains, not vanity metrics.
   - Market snapshot: current alternatives, where they work, where they fail.
   - User proof: short testimonials with links and context.
   - Product wedge: why this solution is different and defensible.
   - Prototype walkthrough: flow from entry point to outcome.
   - Case study: problem -> insight -> MVP -> tradeoff -> future strategy.
   - Metrics/eval: include only the metrics the user requested; remove excluded metrics.
   - Recommendation: what leadership/investors should believe or fund next.

4. Build the HTML.
   - Create a single self-contained `.html` file.
   - Inline CSS. Avoid runtime data fetches.
   - Use a polished executive-deck style: strong headline, dense but readable sections, cards/tables/flow charts, and a clear recommendation.
   - Include a flow chart when the user asks for prototype walkthrough or journey. Inline SVG is preferred for portability.
   - Keep source links in the footer and attach links directly to quotes when possible.

5. Validate the narrative.
   - Remove weak or irrelevant evidence. Push back if a quote does not support the point.
   - Do not force a testimonial just to fill a card.
   - Check every quote has a source link if the source exists.
   - Check the user-requested exclusions are actually removed.
   - Check the HTML remains self-contained unless the user asked for external assets.

## Default HTML Sections

Use this structure unless the user asks otherwise:

1. Header
   - Product name
   - Audience label, such as investor / executive summary
   - Generated date

2. Hero
   - Pitch thesis
   - One-sentence core wedge

3. Product Bet
   - Top 3 user or market problems
   - Do not show eval metrics here unless the user explicitly asks for metrics in this section

4. Market Snapshot
   - Current alternatives and their failure modes
   - User testimonials with source links
   - Logos or badges for recognizable sources when useful

5. Executive Case Study
   - Problem
   - Insight
   - MVP/prototype
   - Tradeoffs
   - Future strategy

6. Prototype Walkthrough
   - Flow chart from entry point to desired outcome
   - Each step should name the user job and product reason

7. Metrics and Eval
   - Include only requested evals and metrics
   - Clearly separate "proved" from "unproven"
   - Do not include UI/static/prototype evals if the user asked to remove UI evaluation

8. Strategic Recommendation
   - What to build next
   - What risk it addresses
   - Why it matters for scale or defensibility

9. Footer
   - Source artifact links
   - Generation note

## Evidence Rules

- Use direct user comments sparingly and only when they support the exact point.
- Prefer "validated workaround" framing for comments that show current behavior.
- Prefer "failure mode" framing for comments that show trust, accuracy, cost, or workflow breakdown.
- Push back when a testimonial is adjacent but not relevant. For example, a generic complaint about AI videos on YouTube should not be used as evidence for spoiler-safe TV recap demand.
- When using Reddit comments, include Reddit links and a visible Reddit source marker.
- If adding brand/source logos, use self-contained inline SVG/CSS marks unless the user provides assets.

## Writing Rules

- Lead with the business or product implication.
- Use the user's direct PM voice: outcome, evidence, reasoning, tradeoff.
- Avoid jargon, hype, and vague recommendations.
- Do not invent metrics. If a metric is proposed rather than measured, label it as proposed.
- Do not overstate a prototype. Say what it proves and what it does not.
- Keep cards tight. Executives should understand each section in a quick scan.

## Useful Patterns

Market card:

```html
<div class="card">
  <div class="card-title">
    <div class="logo">...</div>
    <h3>Current Solution</h3>
  </div>
  <p class="muted">What it solves and where it fails.</p>
  <p class="quote">
    <span class="reddit-badge">[logo]</span>
    "<a href="SOURCE_URL">Short user quote.</a>"
    <span class="faint">- Source context</span>
  </p>
</div>
```

Recommendation pattern:

```html
<section>
  <h2>Build [system capability] before scaling [surface area].</h2>
  <p>
    Do not [tempting but wrong next move]. Instead, [specific next move]
    because [risk/evidence].
  </p>
</section>
```

## Final Response

When finished, report:

- The HTML file path.
- 3-4 bullets summarizing the major changes or included sections.
- Any checks performed, especially source-link checks and removed/excluded metrics.
