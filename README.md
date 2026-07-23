# PM Skills — Murthy Bhavaraju

Two reusable **agent skills** I built for AI coding assistants (Claude Code / Codex) to turn raw product-management artifacts — research, competitive analysis, PRDs, prototypes, evals, and metrics — into portfolio- and executive-ready deliverables.

A "skill" is a self-contained instruction module (`SKILL.md`) that the assistant loads on demand. Each one encodes a repeatable PM workflow: how to scope the work, extract the product spine, enforce evidence rules, and produce a consistent, high-quality output.

## Skills in this repo

### 📁 `productdesignstory` — Product Design Story
Turns existing product work into a concise, evidence-backed PM portfolio story that makes product judgment visible: problem → insight → options considered → MVP scope → prototype walkthrough → tradeoffs → metrics → next moves.

**Produces** a self-contained folder of Markdown: `README`, product-design framing, portfolio case study, prototype walkthrough, decision log, and a metrics/eval readout.

**Design principles baked in:** lead with measurable outcome, name tradeoffs honestly, separate what a prototype *proves* from what stays *unproven*, and never invent metrics.

### 📁 `exec-product-story` — Exec Product Story
Synthesizes product artifacts into a polished, self-contained **HTML** narrative for executives, investors, or senior leadership: market pain → wedge → prototype → evidence → risks → recommendation.

**Produces** a single self-contained HTML brief (inline CSS/SVG, no runtime fetches) with a defined section spine: hero thesis, product bet, market snapshot with sourced testimonials, executive case study, prototype flow chart, metrics/eval readout, and a strategic recommendation.

**Design principles baked in:** lead with the business implication, use evidence sparingly and only when it supports the exact point, and clearly separate "proved" from "unproven."

## How to read these

Each skill lives in its own folder with a `SKILL.md`. The YAML frontmatter defines the trigger (`description`); the body is the actual workflow, writing rules, output standards, and reusable templates. Open either `SKILL.md` to see the full craft.

## Using them

Drop either folder into a Claude Code or Codex skills directory (`~/.claude/skills/` or `~/.codex/skills/`) and the assistant will invoke it automatically when a matching request comes in.
