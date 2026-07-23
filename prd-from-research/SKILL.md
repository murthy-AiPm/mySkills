---
name: prd-from-research
description: Turn Week 1 research artifacts (competitive analysis, interview synthesis, support tickets, survey findings) plus a one-sentence feature hypothesis into a complete 10-section prototype PRD with a visible Product Design Interview spine: goal, JTBD user segment, obstacles, solution alternatives, chosen MVP, tradeoffs, North Star/input/guardrail metrics, and LinkedIn-ready product narrative. Also produce the four eval input files (rubric.json, test-cases.json, thresholds.json, product-prompt.md) that scripts/run-evals.py consumes, plus design-refs/README.md and fixtures.md. Use whenever the user wants to draft a PRD, write a prototype spec, convert research into a portfolio/LinkedIn product design artifact, produce eval files for an AI feature, or hand off a feature spec to plan mode — even if they don't say "PRD" explicitly. Trigger on phrases like "turn this research into a spec", "I have interview notes and want to write a PRD", "draft eval files for this feature", "build a PRD for my prototype", "spec out this feature hypothesis", "write about this prototype from a product design perspective", or any request that combines a feature hypothesis with research artifacts.
---

# prd-from-research

This skill turns a one-sentence feature hypothesis plus Week 1 research artifacts into a complete prototype PRD and the four eval input files that `scripts/run-evals.py` reads without edits.

The PRD must read like a Product Design Interview answer made concrete: **Goal -> User/JTBD -> Pain/Obstacles -> Ideas -> Pick -> MVP -> Metrics**. The artifact should support both prototype building and a LinkedIn portfolio post that explains the product thinking behind the build.

It produces **seven files in one run**, in whatever target folder the student names:

1. `[feature-slug]-prd.md` — the PRD, all 10 sections.
2. `rubric.json` — eval rubric.
3. `test-cases.json` — 5–10 test cases.
4. `thresholds.json` — ship/iterate/pivot gates.
5. `product-prompt.md` — the system prompt the AI feature runs on.
6. `design-refs/README.md` — named references, borrow-list, avoid-list, screenshot filenames to collect.
7. `fixtures.md` — seeded data spec for the prototype, grounded in research.

The reason the skill exists: writing a PRD from scratch every feature is a 90-minute exercise. With this skill and solid research inputs, it's a 10-minute one, and the first-pass output is good enough that the harness can grade the feature without edits.

## When to use vs. when not to

Use this skill when the student has:
- A concrete feature hypothesis (one sentence is enough: "an AI-generated weekly cross-project summary for team leads").
- Research artifacts — competitive analysis, interview synthesis, support ticket themes, survey findings — either as pasted text or a folder path.
- A target output folder.

If the student has only a vague idea and no research, do not fake it. Tell them the skill needs at least one of (interviews, tickets, survey findings, competitive notes) to ground the PRD, then stop. A PRD written from zero research is plausible-sounding fiction and defeats the point.

## Before you start: gather these inputs

Ask for anything you don't already have. Keep the asks tight.

1. **Research artifacts.** Folder path to a research directory, or pasted text. If it's a folder, read every file inside before drafting.
2. **Feature hypothesis.** One sentence. If the student gives two, ask which is load-bearing.
3. **Business goal.** Growth, engagement, retention, revenue, cost reduction, trust, safety, or portfolio learning. If the user does not know, infer the most plausible goal from the research and state the assumption.
4. **Target output folder.** Absolute path. This is where all seven files get written.

## Step 1: Ask which path

Every run starts with this exact question, verbatim:

> Is your feature hypothesis and research synthesis already solid (notes path), or is your thinking still fuzzy (interview path)?

Then branch.

### Interview path — the student is still thinking

The student has a hypothesis but the problem, users, or scope are not yet sharp. Walk them through these questions one at a time. Wait for an answer before moving to the next. Don't batch them — batching produces shallow answers.

1. **Goal/context.** Why should this product exist now, and which business goal matters most: growth, engagement, retention, revenue, cost, trust, safety, or portfolio learning?
2. **Problem.** What's the specific problem this feature solves? Who is hitting it, and when do they hit it? Cite Week 1 data if you can.
3. **JTBD segment.** Name the primary segment as: `[person in a circumstance] trying to [make progress] without/while/even if [main obstacle]`.
4. **Obstacles.** What blocks the job before, during, after, and on repeat use? Use user-frustration language, not missing-feature language.
5. **Solution options.** What are three plausible solutions? For each, what obstacle does it attack and what tradeoff does it carry?
6. **Pick.** Which solution should the prototype build first, and why does it win against the other two?
7. **Success.** What does it look like if this feature works? Pick a North Star, 2-4 input metrics, and 2-4 guardrails.
8. **Scope.** What are you deliberately not building? Name at least three non-goals. Vague non-goals are worse than none.
9. **Constraints.** What are the hard constraints — data access, platform, team size, timeline?
10. **MVP.** What's the smallest version that tests the quality assumption? Every feature you can cut, cut.
11. **Edge cases.** Where does the AI most plausibly embarrass itself? Missing data, ambiguous input, adversarial input?
12. **Open questions.** What do you genuinely not know yet? These go in Section 9, not faked in Section 6.

After the answers are in hand, treat them as the research and move to Step 2. Do not ask for more — the student already invested the time.

### Notes path — the student has solid synthesis

Read the artifacts. If it's a folder, read every file. If it's pasted text, read all of it. Don't skim. The PRD leans on direct citation and you can't cite what you haven't read.

## Step 2: Extract the Product Design spine

Before drafting the PRD, extract this spine from the research and hypothesis. If research is thin, make the assumption explicit and list it again in Section 9.

- **Company / context:** why this product makes sense for this builder, portfolio, or company.
- **Business goal:** growth, engagement, retention, revenue, cost reduction, trust, safety, or learning.
- **JTBD segment:** `[person in a circumstance] trying to [make progress] without/while/even if [main obstacle]`.
- **Obstacles:** before, during, after, and repeat-use pains. Phrase as user frustrations, not missing features.
- **Three solution options:** short names, the obstacle each attacks, and the tradeoff.
- **Chosen solution:** the one to prototype first, with a one-sentence rationale.
- **MVP:** the smallest flow that proves the core job can be completed better than before.
- **Metrics:** North Star, activation, engagement/retention, quality, and trust/safety guardrails.
- **LinkedIn angle:** one sentence that can become the post hook: `I built [prototype] to explore [user/job] because [research-backed pain].`

## Step 3: Extract seeded-data candidates from the research

Before you write Section 6 (Functional Requirements) or `fixtures.md`, pull a short list of candidates straight out of the research:

- Real company names mentioned.
- Plausible project / workstream / account titles.
- Owner names drawn from interviews or tickets.
- Counts, states, statuses, dates, or durations the research actually cites.

If the research is thin on any of these — for example, no interview named a project — flag it as an Open Question in Section 9 rather than inventing. Lorem ipsum and "Project 1 / Project 2" are failure modes. The fixtures file is what makes the prototype feel like a tool on Monday morning instead of a demo.

## Step 4: Ask about design references

Before drafting Section 10 and `design-refs/README.md`, ask this, verbatim:

> Name 2 to 4 products whose look-and-feel you want to borrow, and one specific thing each one does well. If you do not have a strong answer, I will propose defaults drawn from Linear, Height, Notion, and Monday, and you can adjust.

Always ask, even if the student sounds rushed. The section is load-bearing: without it, the prototype comes out looking like the average of every dashboard on the internet (purple gradients, emoji empty states, Lorem ipsum).

Default if the student waves you off:

- **Linear** — sidebar density, keyboard-forward interactions, quiet tables.
- **Height** — muted palette, calm typography, low chrome.
- **Notion** — card style for list items, inline editing feel.
- **Monday** — status chips, clear ownership visuals.

Pick 2–4 depending on what the feature needs. Confirm the student's pick before writing Section 10.

## Step 5: Draft the PRD

File name: `[feature-slug]-prd.md`, where the slug is kebab-case from the feature hypothesis. "weekly cross-project summary" → `weekly-cross-project-summary-prd.md`.

The PRD has **10 sections, in order**. Every section present. If you do not have enough research to fill a section with specifics, put a single bullet under that section naming exactly what's missing and surface it in Section 9 as an Open Question. Do not fabricate to fill space.

### Section 1: Problem Statement

Three sentences or fewer. Name who has the problem, what it is, why it matters, and the business/portfolio goal the prototype tests. Cite specific Week 1 data — an interview quote, a ticket ID, a survey response. Pattern to hit:

> Team leads on mid-market accounts maintain parallel spreadsheets because TaskFlow has no cross-project view. Rachel at GreenPath updates hers twice a week. That spreadsheet is a live churn signal.

Not:

> Users have trouble seeing their work across projects and want better tools.

### Section 2: Research Summary

Bulleted. Each bullet cites a source — interview name and date, ticket ID, survey respondent, competitive finding. Quote verbatim where the quote is sharp.

End this section with a short **Product Design Takeaway**:

> The job is not `[feature-shaped description]`; the job is `[progress the user is trying to make]` despite `[obstacle]`.

This section is how the rest of the PRD earns its claims; everything downstream should tie back to something here.

### Section 3: Users and Use Cases

- **Primary user**, named concretely: role, company size, workflow context.
- **JTBD segment**, in this exact format: `[person in a circumstance] trying to [make progress] without/while/even if [main obstacle]`.
- **Prioritization rationale**: why this segment wins first. Pick from market size, underserved need, willingness to pay/ARPU, company alignment, or learning value.
- **Secondary beneficiaries**, if any.
- **Explicit exclusions**: who is not in scope, and why.

The user defines the rubric. A summary for a team lead is not a summary for an exec. Naming the user constrains the feature.

### Section 4: User Journey with Ins and Outs

4 to 6 screens. For each screen, explicit:

- **In** — the context the user arrives with.
- **Obstacle** — the friction, uncertainty, risk, or effort the screen must reduce.
- **Out** — the action that closes the screen.

**The feature itself cannot be screen 1.** The feature is the test; the shell around it (landing, login, dashboard, exit) is the stage. This framing comes from the `ins-and-outs.md` pre-work; the student has already read it. Pattern:

> 1. Landing. In: cold arrival, no context. Out: "Try the dashboard" click.
> 2. Login. In: declared intent. Out: dropped into a dashboard pre-seeded with Rachel's 15 GreenPath projects.
> 3. Dashboard. In: Monday morning, logged in as Rachel. Out: notices the Weekly Summary entry point and clicks.
> 4. Weekly Summary (the feature). In: Rachel expecting a cross-project read. Out: click a blocker to open its task, share to Slack, or dismiss.
> 5. Exit modal. In: finished reading. Out: three reaction questions, modal closes.

### Section 5: Goals and Non-Goals

- **Goal statement**: one sentence tying company/context, user progress, and business goal together.
- **Goals** are measurable outcomes. Percent lift, time saved, rate moved. "X% reduction in parallel-spreadsheet maintenance" beats "users find it useful."
- **Non-Goals**: at least three, each specific. "Not a custom report builder — no column picker, no filter UI" beats "not a full analytics product."

AI features expand to fill any ambiguity. Non-Goals are the guardrails.

### Section 6: Functional Requirements

Start this section with a **Solution Options** table before the requirements:

| Option | Obstacle attacked | Why it might work | Tradeoff | Verdict |
|---|---|---|---|---|

Include exactly three options. Mark one as `Chosen for MVP`. The chosen option should be the prototype you are about to specify.

Then write numbered functional requirements. Present tense. Each one testable. Cover generation, grouping, interaction, and provenance. Use the seeded-data candidates from Step 3 — concrete requirements read more testable than abstract ones. Pattern:

> 1. The summary groups output by project.
> 2. Every AI-generated claim has a "why this was flagged" hover showing the source data.
> 3. Blockers surface with the triggering status change and the last comment author.

### Section 7: Riskiest Assumption

One sentence, in this exact form:

> My product only works if the AI can consistently ___.

It must be a **quality assumption**, not an adoption one. Quality = observable from the AI output alone. Adoption = requires watching user behavior. If the student's phrasing is adoption-shaped ("users will trust this"), rewrite as the quality assumption underneath ("the output contains no fabricated blockers, which is the precondition for trust").

The sentence must name a concrete failure mode — something a reader could point at in a bad output and say "there, that's the failure." "Good summaries" has no failure mode. "Fabricates no owners or dates" does.

**Structured artifacts get their own failure modes named.** If the feature outputs any structured artifact alongside or instead of plain text — a relationship graph, a checklist, a ranked list, a state machine, a comparison table, a node-edge structure, a timeline — the assumption sentence must explicitly name that artifact's failure modes, not just the text output's. Lumping a graph's correctness into "produces a good recap" is too loose to drive a rubric.

For each structured artifact, the assumption should cover three failure modes, all observable from the output alone:

- **Fabrication.** The artifact must not contain elements (nodes, edges, items, states, transitions, rows) that don't exist in the source.
- **Correctness.** The artifact's claims (relationships, orderings, transitions, comparisons) must be supported by the source — an "ally" edge can't be drawn between characters who never allied; a "blocks" arrow can't be drawn between tasks that don't actually block each other.
- **Boundary.** The artifact must respect the same scoping constraints as the text output (spoiler boundary, read-point limit, time-window cutoff, dataset slice).

Pattern that handles this well:

> "My product only works if the AI can consistently produce structured recaps — including a character relationship map — that stay strictly within the user's declared read-point, fabricate no named entities, and assert no character relationships not supported by the source."

Three failure modes baked in. A reader scanning a bad output can point at exactly which one failed.

Every criterion in `rubric.json` should be extractable from this sentence. That's the test of whether it's sharp enough.

### Section 8: Eval Plan

Summarize the rubric, test cases, grading method, and ship/iterate/pivot thresholds in prose. This section mirrors the four eval files you're about to write — it's the human-readable version.

- **Rubric**: 3 to 5 criteria, each with a weight and 5/5 and 1/5 anchors. Criteria extracted from the Section 7 assumption. **If Section 7 names a structured artifact, the rubric must include a dedicated criterion for that artifact's correctness** — not folded into a generic "structural completeness" criterion. A graph's edges being correct is a different failure mode from a recap having three sections present, and grading them together hides the failure that matters most.
- **Test cases**: 5 to 10 cases across easy, realistic, hard, and adversarial difficulties. Designed to break the assumption.
- **Grading method**: LLM-as-judge via `scripts/run-evals.py`. Default to **closed-book judging** — see "Grading method and ground truth" below for what that means and when to deviate.
- **Thresholds**: ship_if / iterate_if / pivot_if, written in prose the harness can embed in its report.

**Grading method and ground truth.** When the feature is bounded by a corpus the judge LLM cannot fully see — a fantasy book series, a private code repository, a domain-specific dataset, an internal knowledge base — Section 8 must explicitly choose between two modes:

- **(a) Closed-book test cases (recommended default).** Each test case's `input_data` carries a verified ground-truth artifact the judge grades against — a hand-written reference summary, a list of canonical entities valid through the read-point, a known-correct relationship list, an authoritative state machine. The judge compares the model's output to the ground truth in `input_data`, not to its own training-data recall. This mode requires more work up front (someone has to write the ground truth) but it's the only way to grade hallucination and boundary failures reliably for niche corpora.
- **(b) Open-book judging.** Trust the judge LLM's general knowledge of the corpus. Acceptable only when the corpus is mainstream enough that the judge model has high-confidence recall (well-known public books, major open-source repos, headline news domains). When chosen, this mode **must be flagged as a risk in Section 9 (Open Questions)** because judge LLMs hallucinate too — a judge that doesn't know the source can't catch a model that's making things up.

Pick (a) by default. Pick (b) only when the student names a corpus the judge plausibly knows cold and accepts the risk in Section 9. The choice cascades into how `test-cases.json` and `product-prompt.md` get written — see Step 6.

### Section 9: Success Metrics and Open Questions

- **North Star metric**: one metric that represents successful completion of the user's job.
- **Input metrics**: activation, engagement, retention, revenue/cost if relevant, and quality. Tie each to a journey step.
- **Guardrail metrics**: trust, safety, privacy, hallucination, support tickets, complaint rate, or abuse depending on the feature.
- **Metrics at 30 / 60 / 90 days** post-launch. Measurable. Tied to the problem in Section 1.
- **Open questions**: unresolved decisions the PRD is deliberately leaving open. Anything the research didn't settle, or anywhere you flagged thin data in earlier sections.

Faking this section is more damaging than leaving it short. If the research doesn't support a 90-day metric, say so and move on.

### Section 10: Design Reference and Prototype Fidelity

This section is what keeps the prototype from looking like generic AI output. It is consulted twice: during the User Journey pass (Section 4), and again when the student prompts Claude Code to build each screen.

Include:

- **2 to 4 named reference products**, each with one specific thing to borrow. (From Step 4.)
- **Pointers to `design-refs/README.md`** for screenshot filenames the student will drop in.
- **Avoid list**, explicit and strict: purple primary buttons, gradient backgrounds, emoji-heavy empty states, shadcn defaults, "Acme Corp" in nav, Lorem ipsum, "Project 1 / Project 2" placeholder names.
- **Seeded-data spec**, a one-paragraph pointer to `fixtures.md` with the key numbers: how many projects, how many blocked, how many due this week, owner names drawn from research.
- **UI-state rules**: no loading skeletons (demo renders instantly), no empty states (dashboard is pre-populated), one-click login that pre-seeds the user's persona, exit is the reaction modal from Section 4.

This section mirrors and references `design-refs/README.md` and `fixtures.md`. Never skip it.

## Step 6: Write the four eval files

Field names are **exact**. The harness validates them. `five_out_of_five`, not "top". `input_data`, not "input". `ship_if`, not "ship". If you deviate, `run-evals.py` rejects the file.

### `rubric.json`

JSON array. One object per criterion. 3 to 5 criteria.

```json
[
  {
    "criterion": "<short name>",
    "weight": "Critical",
    "five_out_of_five": "<one sentence describing a 5/5 output>",
    "one_out_of_five": "<one sentence describing a 1/5 output>"
  }
]
```

- `weight` is one of `"Critical"`, `"High"`, `"Medium"`, `"Low"`. Match capitalization exactly. The harness maps these to 3 / 2 / 1 / 0.5.
- Every criterion should be extractable from Section 7's riskiest assumption. If one is floating free of that sentence, it probably does not belong.
- Hallucination is almost always a criterion for AI features, and almost always weighted `Critical`.
- **If Section 7 names a structured artifact, add a dedicated criterion for that artifact's correctness — within the same 3–5 budget, not on top of it.** Derive the criterion from the assumption sentence; don't invent it independently. The criterion's name should describe the artifact ("relationship_correctness", "checklist_grounding", "transition_validity", "ranking_correctness"), not be a generic "structure" label. Anchor patterns:
  - **Relationship graph.** 5/5: "Every edge in the graph corresponds to a relationship explicitly established in the source corpus through the read-point, with the correct edge label." 1/5: "Multiple edges assert relationships not supported by the source, or edges are mislabeled (e.g., allies labeled enemies)."
  - **Checklist.** 5/5: "Every checklist item maps to a real, unresolved item in the source." 1/5: "Items are invented or items already resolved in the source are listed as open."
  - **State machine / transitions.** 5/5: "Every transition arrow is one the source explicitly supports." 1/5: "Transitions are invented or directed wrongly."
  - **Ranked list / comparison table.** 5/5: "Ordering / cell values are supported by the source data." 1/5: "Ordering contradicts the source, or cells are fabricated."
  Bake the artifact's boundary constraint into the same criterion if applicable ("…through the read-point"). It's the same failure surface.

### `test-cases.json`

JSON array. One object per case. 5 to 10 cases total, spread across difficulties.

```json
[
  {
    "id": "<short slug, e.g. easy-01>",
    "description": "<one sentence>",
    "difficulty": "easy",
    "input_data": { "<shape the product prompt expects>": "..." }
  }
]
```

- `difficulty` is one of `"easy"`, `"realistic"`, `"hard"`, `"adversarial"`. Aim for a spread: roughly 2 easy, 3 realistic, 2 hard, 1 adversarial.
- `input_data` must match the shape `product-prompt.md` expects to receive. If the feature takes a list of projects, `input_data` is `{"projects": [...]}`. The harness JSON-serializes this and appends it to the product prompt at runtime, so what the student designs here *is* what the AI sees.
- Test cases should be designed to **break** the Section 7 assumption. If the assumption says "fabricates no owners or dates," include at least one adversarial case with missing owners and ambiguous dates.
- Ground the test data in the seeded-data candidates from Step 3 — same project names, same owners, same counts. This is how the prototype and the eval set feel like the same world.
- **Closed-book test cases must carry ground truth in `input_data`.** Per the Section 8 default, each case carries the source-of-truth artifact the judge will grade against. The exact key names depend on the feature, but the pattern is:
  - A `ground_truth_summary` (or similarly named field) — the verified prose summary of what's in scope for this case.
  - For each structured artifact in the feature, a parallel ground-truth field — e.g. `ground_truth_relationships` (list of canonical edges with labels), `ground_truth_open_items` (list of valid checklist items), `ground_truth_transitions` (list of valid state transitions), `ground_truth_ranking` (the correct ordering).
  - For boundary-bounded features, a `boundary_facts_in_scope` and `boundary_facts_out_of_scope` pair so the judge can spot leaks without trusting its own recall.
  These fields are **not** seen by the product model — the product model only sees what the product prompt formally specifies. The harness routes ground-truth fields to the judge prompt, not the product prompt. (See `product-prompt.md` below — it must explicitly list which `input_data` keys it consumes.)
- If Section 8 chose open-book judging instead, ground-truth fields are not required, but Section 9 must surface judge-hallucination as an Open Question.

### `thresholds.json`

Single JSON object. Exactly three keys.

```json
{
  "ship_if": "<prose string>",
  "iterate_if": "<prose string>",
  "pivot_if": "<prose string>"
}
```

Each value is a prose string naming the conditions. Reference the rubric criteria by name and name concrete bars. Pattern:

> `ship_if`: "completeness avg >= 4.0, hallucination 5/5 on 95%+ of cases, actionability avg >= 4.0, zero critical failures"

### `product-prompt.md`

Plain markdown. This is the **system prompt the AI feature uses to generate output**. The harness concatenates each test case's `input_data` to the end of this prompt at runtime and feeds the whole thing to Claude.

Write it in the voice the feature actually uses. Include:

- What role the model is playing.
- What inputs it will see (matching the `input_data` shape).
- What output format.
- Hard rules on grounding ("use ONLY the data provided; do not invent owners or dates").
- Tone / length guidance.

Do not include the input data itself — the harness appends it.

**Declare which `input_data` keys the product model consumes.** When closed-book grading is in use, `input_data` will contain ground-truth fields (`ground_truth_summary`, `ground_truth_relationships`, `boundary_facts_in_scope`, etc.) that exist for the *judge*, not the product model. The product prompt must list its expected keys explicitly and instruct the model to ignore any fields not on that list. Pattern:

> "You will receive a JSON payload. Use only these fields: `series`, `books_read_in_order`, `read_through_book`, `next_book_user_will_open`, `user_note`. Ignore any other field — those are for evaluation use and are not part of your input."

Without this, the product model can reach into the ground-truth fields and trivially pass the eval — a silent failure mode that produces falsely confident scores.

## Step 7: Write `design-refs/README.md`

This file backs Section 10 of the PRD. Keep it short — a few paragraphs, a list, a screenshot manifest.

Contents:

1. **Reference products.** The 2–4 the student named (or agreed to from the default list), each with one specific thing to borrow. One line each.
2. **Borrow list.** Concrete things to copy: sidebar density from Linear, card style from Notion, etc.
3. **Avoid list.** Explicit, strict. Same items as Section 10's avoid list. Stated as rules, not suggestions.
4. **Screenshot manifest.** List the filenames the student should drop into this folder, one per reference. Example: `linear-projects.png`, `height-dashboard.png`, `notion-cards.png`. If the student hasn't captured screenshots yet, the list tells them what to grab and what to name each file.

## Step 8: Write `fixtures.md`

This file is the seeded-data spec for the prototype. One short document. Pull from Step 3's candidates. Contents:

- **Counts.** How many projects / accounts / items the dashboard shows. Concrete numbers, drawn from the research or a named default.
- **Names.** Project names, account names, owner names — the real or realistic ones extracted from the research. No Lorem ipsum, no "Project 1."
- **States.** How many in each status (blocked, at risk, on track, done), how many due this week, how many overdue.
- **Dates.** Plausible near-term dates anchored to "today" in the prototype's demo world.
- **Flags.** Any specific items worth pre-seeding to make the demo feel alive — a blocker with a named cause, an overdue task with a specific owner.

If the research is thin on a category, note it explicitly and surface it as an Open Question in Section 9. Do not invent to fill.

## Step 9: Output and handoff

Write all seven files in a single pass. Then print, in this order:

1. A tree of what was written, rooted at the target output folder.
2. A ready-to-paste `/plan` block the student can drop into a fresh Claude Code session.

The `/plan` block must be verbatim this template, with `{PRD_PATH}`, `{DESIGN_REFS_PATH}`, and `{FIXTURES_PATH}` replaced by the absolute paths of the files you just wrote:

```
/plan

I'm building the prototype for the PRD at {PRD_PATH}.

Read the PRD end-to-end, plus {DESIGN_REFS_PATH} and {FIXTURES_PATH}.
Read the Week 2 starter repo in the current workspace.
Propose a build plan: screens (with their ins/outs per Section 4 of the PRD), file structure, seeded fixtures, and order of operations.
For each screen, name what is real vs. visibly fake per ins-and-outs.md.

Before proposing the plan, flag every place the PRD is ambiguous enough that your build would guess. I'd rather update the PRD now than find out at build time.
```

Do not execute plan mode yourself. Print the block as text. The student pastes it into a fresh session.

## Quality bar before you hand off

Do these checks yourself on the output before declaring done. If any fail, fix and re-write.

- [ ] All three JSON files parse. (Valid JSON, no trailing commas, no comments.)
- [ ] `rubric.json` uses exactly the keys `criterion`, `weight`, `five_out_of_five`, `one_out_of_five`. Weight is one of `"Critical"`, `"High"`, `"Medium"`, `"Low"`.
- [ ] `test-cases.json` uses exactly the keys `id`, `description`, `difficulty`, `input_data`. Difficulty is one of `"easy"`, `"realistic"`, `"hard"`, `"adversarial"`.
- [ ] `thresholds.json` is a single object with exactly `ship_if`, `iterate_if`, `pivot_if`. No extra keys.
- [ ] `product-prompt.md` is plain markdown. No JSON fences around it, no "system prompt:" header that will confuse concatenation.
- [ ] The PRD has all 10 sections, in order, and every section has content (or an explicit "Open Question: missing data on X" if the research didn't support it).
- [ ] Section 7 is a quality assumption, not an adoption one. Rubric criteria trace back to the Section 7 sentence.
- [ ] If the feature outputs any structured artifact (graph, checklist, ranked list, state machine, comparison table), Section 7 explicitly names that artifact's failure modes (fabrication, correctness, boundary), and `rubric.json` includes a dedicated criterion for that artifact's correctness — not folded into a generic "structural completeness" criterion.
- [ ] Section 8 explicitly chose closed-book or open-book grading. If closed-book, every test case in `test-cases.json` carries ground-truth fields in `input_data`, and `product-prompt.md` declares which `input_data` keys it consumes (so the product model can't reach into ground-truth fields). If open-book, judge-hallucination is flagged as an Open Question in Section 9.
- [ ] The feature is not screen 1 in Section 4.
- [ ] `design-refs/README.md` names 2–4 products with borrow lines, avoid list, and screenshot filenames.
- [ ] `fixtures.md` uses real-looking names from the research, not Lorem ipsum.
- [ ] The `/plan` block has real absolute paths filled in, not `{PRD_PATH}` placeholders.

A student should be able to run the following command against the output with no edits:

```
python3 scripts/run-evals.py \
  --test-cases <path>/test-cases.json \
  --rubric <path>/rubric.json \
  --product-prompt <path>/product-prompt.md \
  --thresholds <path>/thresholds.json
```

If the harness would reject any file, the skill failed its job. Fix and rewrite.

## Guardrails

- **Only use content in the provided research.** Quotes, names, numbers, company names — every one traces to a source. If the section needs something the research doesn't cover, flag it as an Open Question rather than inventing. Adoption-shaped riskiest assumptions get rewritten as quality assumptions; fake rubric criteria are worse than fewer real ones.
- **Don't skip the design-refs prompt.** Even if the student sounds rushed. Section 10 is where most Week 2 prototypes fail.
- **Don't skip the path question.** The interview vs notes split is what keeps the skill useful in both states.
- **Don't run `/plan` yourself.** Print the block; let the student start the fresh session.
- **Don't edit past runs.** If the student wants changes, regenerate the target folder. Partial edits create inconsistent PRDs.
