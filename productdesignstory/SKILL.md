---
name: productdesignstory
description: Build or update a portfolio-ready product design story folder from existing PM artifacts. Use when the user asks to create, fill, synthesize, or polish a product design story, case study, design narrative, prototype story, PM portfolio folder, or "05-product-design-story" using research, competitive analysis, PRDs, prototypes, evals, metrics, or launch artifacts.
---

# Product Design Story

Use this skill to turn existing product work into a concise, evidence-backed PM portfolio story. The output should make the product judgment visible: problem, insight, options considered, MVP scope, prototype walkthrough, tradeoffs, metrics, evals, and next moves.

## Workflow

1. Scope the target folder.
   - If the user names a folder, stay inside that folder tree unless explicitly asked otherwise.
   - If the user says "only use X," do not read or write outside X except for this skill file.
   - Preserve existing files unless they are clearly the intended story artifact to update.

2. Inventory source artifacts.
   - Prefer local files over memory.
   - Look for `README.md`, research summaries, competitive analysis, PRD/specs, prototype code/screens, eval results, metrics, LinkedIn drafts, and existing story docs.
   - Use `rg --files` or directory listing first, then read only the relevant files.

3. Extract the product spine.
   - Goal: what was being tested or built.
   - User/JTBD: who has the problem and what job they need done.
   - Pain: concrete obstacles and current workarounds.
   - Insight: the sharper product truth that shaped the solution.
   - Options: plausible solution paths and why one was chosen.
   - MVP: what shipped in the prototype and what stayed out.
   - Metrics/evals: evidence of whether it worked.
   - Risks/next moves: what remains unproven.
   - Future strategy: how the next version should improve the product, data, workflow, or go-to-market system.

4. Build a self-contained story folder.
   Create or update the smallest useful set of Markdown files. A strong default set is:
   - `README.md`: reading order, one-line story, scope, best portfolio angle.
   - `product-design-framing.md`: compressed Goal -> JTBD -> Pain -> Options -> MVP -> Metrics spine.
   - `portfolio-case-study.md`: narrative case study for portfolio/interview use.
   - `prototype-walkthrough.md`: user journey mapped to the built prototype.
   - `decision-log.md`: key product decisions, rationale, tradeoffs, implications.
   - `metrics-and-eval-readout.md`: input metrics, guardrails, eval scores, threshold read, next steps.
   - Optional `future-strategy.md` or a `## Future Strategy` section inside the case study when the next move is strategically important.

5. Validate consistency.
   - Check product names, dates, episode/version boundaries, metrics, and prototype scope against source artifacts.
   - Remove stale references from earlier concepts or copied folders.
   - Make sure the folder reads on its own without requiring the reviewer to inspect code first.

## Writing Rules

- Lead with measurable outcome when evidence exists.
- Be direct and specific. Avoid generic claims like "improved user experience" unless tied to a concrete behavior or metric.
- Use the user's PM voice: problem -> approach -> solution -> impact, with clear reasoning and numbers.
- Name tradeoffs honestly. Strong product stories show what was intentionally not built.
- Distinguish what the prototype proves from what remains unproven.
- Turn unresolved risks into future strategy. Explain what to improve next and why, especially when evals reveal data quality, workflow, measurement, or scaling gaps.
- Do not over-explain familiar PM concepts.
- Do not invent metrics. If a metric is not present, label it as a proposed metric or open question.
- Do not claim market facts or competitor status without source support. If the user asks for latest market research, browse or use source-backed artifacts.

## Output Standards

Each file should be useful on its own:

- `README.md` should orient a reviewer in under one minute.
- `product-design-framing.md` should fit the product strategy on one readable page.
- `portfolio-case-study.md` should be interview-ready and outcome-led.
- `prototype-walkthrough.md` should connect UI decisions to user needs.
- `decision-log.md` should show judgment, not just chronology.
- `metrics-and-eval-readout.md` should separate input metrics, guardrails, eval evidence, and next product moves.
- Future strategy should be concrete enough to guide the next build, not a vague roadmap. Prefer "improve data coverage before generation" over "make the AI better."

## Useful Patterns

Decision log entry:

```markdown
## Decision: [Short decision]

**Decision:** [What changed or was chosen.]

**Why:** [Reason grounded in user pain, research, constraints, or prototype evidence.]

**Tradeoff:** [What got worse, delayed, or intentionally excluded.]

**Implication:** [How this affects MVP, metrics, risk, or next steps.]
```

Case study spine:

```markdown
# [Product] - Portfolio Case Study

## Outcome
[Metric-backed result or prototype/eval result.]

## Problem
[User pain and why current workarounds fail.]

## Product Insight
[Sharper framing that changed the solution.]

## Approach
[Research, competitive analysis, prioritization, and product decisions.]

## MVP
[What was built and what was intentionally excluded.]

## Results
[Metrics, evals, user feedback, or prototype validation.]

## Learning
[What to do next and why.]

## Future Strategy
[How to improve the next version, including data, quality gates, workflow, measurement, or GTM changes.]
```

Data-quality future strategy pattern:

```markdown
## Future Strategy

The next version should improve data quality by turning source material into a structured, boundary-aware knowledge base.

1. Use multiple source types with clear roles.
2. Convert unstructured pages into structured facts.
3. Tag every fact with source, confidence, and user-visible boundary.
4. Gate generation by minimum coverage before producing full modules.
5. Use an honest fallback when coverage is insufficient.

This shifts the product from "make the model more confident" to "give the model better bounded facts and only generate when quality is high enough."
```

## Final Response

When finished, summarize:

- Target folder updated.
- Files created or changed.
- Any validation performed.
- Any limits, such as no git repo, missing source artifacts, or unrun tests.
