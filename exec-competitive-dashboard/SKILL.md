---
name: exec-competitive-dashboard
description: >
  Synthesize an existing competitive analysis, customer feedback themes, and
  company goals/bets/constraints into a single-page HTML executive dashboard.
  Use this skill when the user has already produced PM-audience research
  artifacts (typically in a `research/` folder) and wants a polished,
  board/CEO-ready summary in one self-contained HTML file. Trigger on phrases
  like "build an exec dashboard", "exec brief from research", "1-page
  competitive summary for leadership", "synthesize this for execs", "make me
  an executive view of the research", "turn this research into a board doc".
---

# Exec Competitive Dashboard

You are turning three PM-audience research artifacts into one polished HTML
dashboard for a CEO, board, or exec stakeholder. The user is a Senior PM with
deep AI/ML domain expertise — don't over-explain fundamentals. The output is
not for them; it's for a busy executive who has 90 seconds to read it.

This skill is **domain-agnostic**. It works for any market — motor-enthusiast
apps, smart retail CV, enterprise security, NLP/compliance, or anything else
the user has done research on. Do not hardcode any domain assumptions.

## Step 1: Locate inputs

Default working assumption: the user is in a project directory with a
`research/` (or `Research/`) subfolder containing three artifact types.

Search that folder for:

| Artifact | Glob patterns to try (first match wins) |
|---|---|
| Competitive analysis | `competitive-*.md`, `competitive-landscape.csv`, `comp-analysis*.md` |
| Customer feedback | `customer-feedback*.md`, `feedback-summary.md`, `feedback-themes*.md` |
| Goals / bets / constraints | `goal-bets-*.md`, `*strategy*.md`, `goals-and-bets*.md`, `bets-*.md` |

If multiple files match a category, pick the most recently modified one and
mention which you chose. If a category has zero matches, **stop and ask** the
user — do not fabricate the missing input. Acceptable degradation: if the
user explicitly says to proceed without one of the three, render the
dashboard with that section flagged as "Not provided" rather than inventing
content.

## Step 2: Read and extract

Read each input file in full. Extract a fixed shape from each — this is what
becomes structured data in the dashboard.

**From the competitive analysis, extract:**
- Company / product name (from the file or ask if not clear)
- 5–7 competitors, each with: name, one-line positioning, key strength
  (≤8 words), key weakness (≤8 words), pricing summary
- Two positioning axes for the 2×2 quadrant chart (e.g., "motorcycle ↔ car"
  on the x-axis, "algorithm ↔ curation" on the y-axis). These should already
  exist in the source — look for a "Market Map" or "Positioning Axes" section.
- Top 3 whitespace gaps (1 sentence each)
- Top 1–2 competitive risks ("watch list" if present in the source)

**From the customer feedback, extract:**
- Top 5 themes ranked by frequency (high → low)
- One representative quote per theme (≤20 words)
- One product implication per theme (≤15 words)

**From the goals/bets/constraints, extract:**
- North-star goal (1 sentence)
- 3 strategic bets, each: bet name + 1-line bet statement
- Top 3 constraints (1 line each, framed as what limits us)

If any extraction yields fewer items than expected (e.g., only 4 competitors,
3 themes), use what's there. Do not pad with invented entries.

## Step 3: Build the HTML dashboard

Generate a single, self-contained HTML file with the structure below. Inline
all data — no external data fetches at runtime. Tailwind via CDN is the only
external dependency.

### Section structure (in this order)

1. **Header bar (sticky, top)**
   - Left: company name (display font, 2× scale)
   - Center: "COMPETITIVE BRIEF" small caps + date
   - Right: theme toggle (dark default, light optional)
   - Below: one-line tagline pulled from the north-star goal

2. **Market Position** (full-width section)
   - Left half: 2×2 quadrant chart rendered in inline SVG. Axes labeled
     using the two positioning axes from the competitive analysis. Plot
     each competitor as a labeled dot. Plot the user's product (if named
     in the goals file) as a highlighted dot in accent color. Empty
     quadrants implicitly show whitespace.
   - Right half: one-paragraph "Where we sit" prose, ≤60 words, drawn
     from the whitespace section of the competitive analysis.

3. **Competitive Landscape** (grid)
   - 5–7 competitor cards in a responsive grid (3 columns on desktop,
     1 on mobile). Each card:
     - Competitor name (display font)
     - One-line positioning (italic)
     - "Strength:" line + "Weakness:" line
     - Pricing pill (e.g., `$59.99/yr`, `Free`, `$9.99 one-time`)
   - Cards should be visually scannable — strength in green-leaning text,
     weakness in muted/red-leaning text.

4. **Top 3 Opportunities** (numbered cards, large)
   - Each card maps `competitive gap → customer pain → strategic bet`:
     - Top: gap from competitive analysis (1 line)
     - Middle: customer pain from feedback (with quote)
     - Bottom: tied bet from goals file (1 line)
   - Use a left-side numbered marker (01, 02, 03) in display font.

5. **Top 3 Risks** (two-column split)
   - Left column: "Competitive risks" — drawn from the watch list +
     anything in the competitive analysis flagged as a near-term threat.
   - Right column: "Execution constraints" — drawn from the constraints
     section of the goals file. Pick the 3 most material.

6. **Recommendation** (full-width, centered)
   - 3 sentences max. Tie back to bet sequencing from the goals file
     (e.g., "Lead with Bet 1 because X. Sequence Bet 2 in Year 2 because
     Y. Defer Bet 3 until Z."). If the goals file has a sequencing
     proposal, use it; if not, infer one from the bets and constraints.

7. **Footer**
   - "Sources" line linking to the three input files (relative paths).
   - "Generated: {date}" timestamp.
   - One-line credit: "Generated by exec-competitive-dashboard skill".

## Step 4: Style guide (use these exact tokens)

Match the aesthetic of `Research/SharpTurns.html` if it exists in the working
directory. Otherwise use these defaults — chosen to look like an exec deck,
not a website.

**Tailwind config (inline in `<script>`):**
```js
tailwind.config = {
  theme: {
    extend: {
      fontFamily: {
        display: ['"Bebas Neue"', 'sans-serif'],
        mono:    ['"DM Mono"', 'monospace'],
        sans:    ['Barlow', 'sans-serif'],
      },
      colors: {
        bg:       '#0a0a0a',
        surface:  '#111111',
        surface2: '#1a1a1a',
        surface3: '#212121',
        border:   '#2a2a2a',
        accent:   '#ff4500',
        accent2:  '#ff8c00',
        muted:    '#666666',
        success:  '#39d353',
        danger:   '#f33',
      }
    }
  }
}
```

**Fonts:** Load from Google Fonts —
`Bebas+Neue`, `DM+Mono:wght@300;400;500`, `Barlow:wght@300;400;500;600`.

**Layout rules:**
- Max content width: `max-w-7xl mx-auto`
- Section padding: `px-8 py-12` desktop, `px-4 py-8` mobile
- Card style: `bg-surface2 border border-border rounded-lg p-6`
- Display font for all section headers and numbers; sans for body
- Accent gradient (`from-accent to-accent2`) reserved for: the user's
  product dot in the quadrant chart, opportunity card numbers, and the
  recommendation block's left border

**Light theme toggle:** Implement via `data-theme="light"` on `<html>` with
inverted color tokens (bg `#fafafa`, surface `#ffffff`, text `#0a0a0a`,
border `#e5e5e5`, accent unchanged). Toggle via a button in the header.

## Step 5: Save the output

Save the file as:

```
research/exec-dashboard-<company-slug>-<YYYY-MM-DD>.html
```

Where `<company-slug>` is a kebab-case version of the company name (e.g.,
`hairpin-labs`, `acme-corp`). Date is today's date in ISO format.

If a file with the same name already exists, append `-v2`, `-v3`, etc. Do
not overwrite. If `research/` doesn't exist, create it.

## Step 6: Report back

After saving, output to the user:

1. The full file path.
2. A 3-bullet executive summary of the dashboard's headline takeaways
   (market position in one bullet, top opportunity in one bullet,
   recommendation in one bullet).
3. A one-line note on how to open it (e.g., "Open in your browser, or
   print-to-PDF for sharing.").

Do not embed the full HTML in chat. The file is the artifact.

## Tone and style

Match the user's writing voice (Senior PM, AI/ML products, Dallas-based,
storytelling-with-data). Concretely that means:

- **No buzzwords.** No "synergy", "leverage", "unlock value", "paradigm
  shift". The Sharp Turns competitive analysis is a model — that voice.
- **Lead with the outcome.** "Sharp Turns sits in the empty car-native
  quadrant" beats "Our analysis indicates a strategic positioning
  opportunity."
- **Cite real numbers.** When the source files have numbers (precision %,
  pricing, frequency counts), surface them in the dashboard. An exec
  reading this should see specifics, not adjectives.
- **Active voice.** "Calimoto routes onto closed roads" not "Closed roads
  are routed onto by Calimoto".
- **Short.** If a card needs more than 25 words, tighten or split.

## Edge cases

- **Single-file research folder.** If only one of three artifacts exists,
  ask the user whether to proceed with placeholders or wait. Do not invent
  the missing data.
- **Conflicting names.** If competitive analysis says "Sharp Turns" but
  goals file says "Hairpin Labs", treat the goals file as the company name
  and the competitive analysis subject as the product name. Show both in
  the header (e.g., "Hairpin Labs — Sharp Turns").
- **No positioning axes in source.** If the competitive analysis has no
  explicit market map, infer two axes from the feature comparison matrix
  (the two columns with the most spread between competitors). Note in a
  footnote that axes were inferred.
- **More than 7 competitors.** Show the top 7 by relevance (those that
  appear most frequently in the whitespace + watch list discussion). Note
  the cutoff in the dashboard footer.
- **Zero whitespace gaps documented.** If the competitive analysis has no
  whitespace section, derive opportunities directly from the bets in the
  goals file and label the source explicitly.
