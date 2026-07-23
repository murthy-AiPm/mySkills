---
name: feature-summary-page
description: Generate a single self-contained HTML executive summary page from a feature folder containing a PRD, eval results, and optional design refs and screenshots. Use this skill whenever the user has a feature folder (typically the output shape of the prd-from-research skill — *-prd.md plus rubric.json, thresholds.json, results.json, optional prototype-screenshots/ or design-refs/) and wants a portable one-pager suitable for sharing with executives, hiring managers, eng leads, or design leads as evidence the feature is grounded, scoped, and tested. Trigger on phrases like "generate a feature summary page", "build the exec one-pager for this feature folder", "turn this PRD folder into a shareable HTML brief", "make me a portfolio page for this feature", "give me a one-pager I can send to an eng lead", or any request that combines a folder of PRD/eval artifacts with a request for a polished single-page HTML artifact. Prefer this skill over hand-rolling HTML when the inputs come from the prd-from-research workflow shape — the script handles the parsing, the verdict logic, and the screenshot embedding. Skip if the user only has a single markdown file with no surrounding folder, or wants a different output format (PDF, slide deck, Notion page).
---

# Feature Summary Page

Turns a feature folder — PRD plus eval inputs/outputs plus optional design references and screenshots — into a single self-contained HTML page suitable for sharing with executives, hiring managers, or engineering leads.

The output reads like a written PM artifact, not a generated AI page. A skeptical engineering lead should be able to make a build / no-build call from the single document.

## When to use

- The user has a folder following the `prd-from-research` output shape — at minimum a `*-prd.md`, ideally plus `rubric.json`, `test-cases.json`, `thresholds.json`, `results.json` (or `results.md`), optionally `design-refs/` or `prototype-screenshots/`.
- They want a portable one-pager — single HTML file, opens offline, no CDN dependencies, screenshots embedded as base64.
- The audience is a stakeholder making a build / scope / ship decision.

## When NOT to use

- The user has a single markdown file with no surrounding folder.
- They want a different output format (PDF, slide deck, Notion page).
- They want to draft the PRD itself — use `prd-from-research` instead.

## How it works

The skill bundles a Python script. Run it from anywhere:

```
python <skill-path>/scripts/build_summary.py <feature-folder> --output <output-path.html>
```

The script:

1. Locates and parses the PRD markdown (looks for `*-prd.md`).
2. Loads `rubric.json`, `test-cases.json`, `thresholds.json`, `results.json` (or falls back to `results.md`).
3. Embeds all `design-refs/*.png|jpg|jpeg|gif|webp` and `prototype-screenshots/*.png|jpg|jpeg|gif|webp` as base64.
4. Computes a ship / iterate / pivot verdict from the results vs. the thresholds.
5. Renders a single self-contained HTML file with inline CSS — no external fonts, no CDN.

## Page structure — the ten sections, in order

The HTML emits exactly these sections, in this order. If a section's input is missing, the section says so explicitly rather than fabricating content.

1. **Header** — feature name (PRD H1) and the generated date.
2. **Executive overview** — 2–3 sentences synthesizing problem + feature + verdict, grounded in what's actually in the PRD and results. No generic filler.
3. **Problem statement** — pulled verbatim from PRD §1.
4. **Users** — pulled verbatim from PRD §3.
5. **The feature** — the numbered functional requirements from PRD §6 (or whichever section is named "Functional Requirements"), plus any prototype or design-ref screenshots embedded inline.
6. **Riskiest assumption** — pulled verbatim from PRD §7 and rendered as a quote block.
7. **Eval rubric** — criteria with weights and 5/5 anchors, from `rubric.json`.
8. **Eval results table** — scores per criterion per test case, from `results.json` (or parsed from `results.md`).
9. **Threshold verdict** — ship / iterate / pivot, computed from results vs `thresholds.json`. Shows the verdict label and the threshold zones quoted from the file.
10. **Recommendation** — one paragraph that cites specific per-criterion averages, 5/5 pass rates, and the IDs of test cases that scored below 5/5. Not a generic "looks good overall."

## Behavior contract — be honest about gaps

The single most important rule:

- **Missing PRD section** — that section's panel says "PRD §N not found in `<file>`." It does not get filled with adjacent content.
- **Missing rubric** — Section 7 says "rubric.json not found in `<folder>`." No fake rubric.
- **Missing results** — Section 8 says "results not yet generated — no `results.json` or `results.md` in `<folder>`." Section 9 reports "no verdict — evals not run." Section 10 says the recommendation cannot be made yet.
- **Missing thresholds** — Section 9 reports the verdict if results exist but notes the threshold zones could not be quoted because `thresholds.json` is absent.
- **Missing screenshots** — no broken `<img>` tags; the section omits the screenshot grid.

When results exist, the recommendation paragraph cites specific numbers: per-criterion averages, % at 5/5, error count, which adversarial cases passed or failed, and the IDs of the test cases that scored below 5/5. No "scores were strong overall" — list them.

The problem statement, users, functional requirements, and riskiest assumption are pulled **verbatim** from the source. The script does not rewrite them.

## Design

The page uses a default visual system designed to feel like a written PM artifact, not an AI dashboard:

- Off-white parchment background, near-black text — readable at length.
- Serif headers (Iowan Old Style, Palatino, Georgia, Times) and sans-serif body (system stack).
- Generous white space, single column ~720px for body text.
- Tables for eval scores, never bulleted lists.
- Bordered-left blockquote for the riskiest assumption.
- A small color-coded verdict badge (green = ship, amber = iterate, red = pivot, neutral = no results).
- No emoji. No gradients. **No purple.** No "Powered by AI" branding.
- All CSS is inline, all fonts are system fonts, all images are base64 — single-file portable.
- Print-friendly via `@media print`.

## Invocation

```
python C:\Users\Owner\.claude\skills\feature-summary-page\scripts\build_summary.py <feature-folder> --output <output-path.html>
```

The script prints the absolute output path and file size on success.

## Errors

- If no `*-prd.md` is found in the folder, the script exits with a clear message naming the folder it searched.
- If a JSON file is malformed, the script reports the parse error and continues — the corresponding section gets a "parse failed" note rather than fake numbers.
- If the PRD has no numeric `## N. Title` headers, the script falls back to keyword-named sections ("Problem", "Users", "Functional Requirements", "Riskiest Assumption").

## Why this skill exists

PMs accumulate folders of artifacts during a feature's design — a PRD, a rubric, eval results, a few design references. Sharing those as a folder is friction; sharing them as a deck is overhead; sharing as a Notion page is platform-locked. A single self-contained HTML file is the highest-leverage artifact: it opens anywhere, includes everything, and reads like a real document. This skill produces that file in one command, and is honest about what's missing rather than papering over gaps.
