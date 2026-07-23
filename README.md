# PM Skills — Murthy Bhavaraju

A collection of reusable **agent skills** I built for AI coding assistants (Claude Code / Codex) that turn raw product-management artifacts — research, competitive analysis, PRDs, prototypes, evals, and metrics — into portfolio- and executive-ready deliverables.

A "skill" is a self-contained instruction module (`SKILL.md`) the assistant loads on demand. Each one encodes a repeatable PM workflow: how to scope the work, extract the product spine, enforce evidence rules, and produce a consistent, high-quality output. Some ship with supporting scripts or eval sets.

## The skills

| Skill | What it does | Output |
|---|---|---|
| [`competitive-monitor`](competitive-monitor/) | Runs a full competitive landscape analysis for a market domain — players, feature matrix, whitespace. | Structured competitive analysis (ships with an eval set) |
| [`prd-from-research`](prd-from-research/) | Turns Week-1 research + a one-line feature hypothesis into a complete 10-section prototype PRD with a visible product-design spine, plus the eval input files. | PRD + `rubric.json` / `test-cases.json` / `thresholds.json` |
| [`feedback-synthesizer`](feedback-synthesizer/) | Synthesizes a CSV of customer feedback / tickets / survey verbatims into ranked pain points with product-gap flags. | `feedback-summary.md` |
| [`feature-summary-page`](feature-summary-page/) | Turns a feature folder (PRD + eval results + screenshots) into a portable single-page HTML executive one-pager. | Self-contained HTML (ships with a Python build script) |
| [`exec-competitive-dashboard`](exec-competitive-dashboard/) | Synthesizes competitive analysis + customer feedback + company goals into a board/CEO-ready single-page dashboard. | Self-contained HTML dashboard |
| [`productdesignstory`](productdesignstory/) | Turns existing product work into a concise, evidence-backed PM portfolio case study: problem → insight → options → MVP → tradeoffs → metrics → next moves. | Folder of Markdown (framing, case study, decision log, metrics readout) |
| [`exec-product-story`](exec-product-story/) | Synthesizes product artifacts into a polished executive/investor HTML narrative: market pain → wedge → prototype → evidence → recommendation. | Self-contained HTML brief |

## Design principles baked into every skill

- **Lead with the measurable outcome** — no "improved user experience" without a concrete behavior or number.
- **Name tradeoffs honestly** — strong product work shows what was intentionally *not* built.
- **Separate proved from unproven** — a prototype's evidence is bounded; say so.
- **Never invent metrics** — an absent metric is labeled as proposed or an open question.

## How to read these

Each skill lives in its own folder with a `SKILL.md`. The YAML frontmatter defines the trigger (`description`); the body is the actual workflow, writing rules, output standards, and reusable templates. Open any `SKILL.md` to see the full craft.

## Using them

Drop a skill folder into a Claude Code or Codex skills directory (`~/.claude/skills/` or `~/.codex/skills/`) and the assistant invokes it automatically when a matching request comes in.
