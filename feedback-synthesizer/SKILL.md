---
name: feedback-synthesizer
description: Synthesizes a CSV of customer feedback, survey responses, or support tickets into ranked pain points with product gap flags, saved as `feedback-summary.md`. Use this skill whenever the user points at a CSV of voice-of-customer data (survey results, support tickets, interview notes, product reviews, NPS verbatims) and wants pain points pulled out, even if they don't explicitly say "synthesize." Trigger on phrases like "what are the pain points in this feedback", "analyze this survey", "find the themes in this CSV", "what's breaking for customers here", or any request to extract insight from a customer feedback file. Prefer this skill over ad-hoc analysis whenever the input is a structured CSV of customer voice — it produces a shareable, evidence-backed summary instead of a loose chat response.
---

# Feedback Synthesizer

Turn a CSV of customer feedback into a ranked list of pain points and product gaps, saved as `feedback-summary.md` in the current working directory.

## When to use

The user has a CSV of customer voice — survey responses, support tickets, interview transcripts, product reviews, NPS verbatims — and wants to know what's actually painful and what's missing. The output is meant to be shareable with engineering, design, or leadership without further editing.

## Inputs

- **A CSV file.** The user will paste a path or point at one in the conversation.
- The CSV may have any column layout. Your job is to identify the column that holds the free-text feedback. Common names: `feedback`, `response`, `comment`, `description`, `ticket_body`, `verbatim`, `answer`, `open_response`. If two or more columns plausibly contain feedback, ask which to use — don't guess.
- Other columns (role, segment, rating, date) are useful context when present but never required.

## Process

1. **Load and scan the CSV.** Use Python (`csv` module or `pandas`) to read the file. Record: total row count, the feedback text column you chose, other useful columns (segment, role, rating, date). Preserve a row index so quotes can be cited back to specific rows.

2. **Extract pain points.** A pain point is a specific friction, frustration, missing capability, or recurring complaint. Cluster similar responses. Aim for **5-8 pain points** — enough to be comprehensive, few enough to be useful. Rank by a blend of:
   - **Frequency:** how many distinct responses touch on it
   - **Severity:** how acute the language is (blocker vs. annoyance, workarounds, churn threats)

   Resist the urge to pad the list. If the data only supports 4 solid pain points, report 4.

3. **Flag product gaps.** For each pain point, mark YES/NO on product gap. Flag YES if any of these are true:
   - Multiple respondents explicitly ask for a capability that doesn't exist today
   - Users describe workarounds (manual steps, external tools, spreadsheets) to compensate for missing functionality
   - "I wish it could...", "there's no way to...", "you should add..." language appears
   - Respondents threaten to switch products over this specific issue

   Be conservative. A pain point can be real without being a gap — e.g., onboarding confusion is usually a UX problem, not a gap. "Product gap" should mean something real enough to take to engineering.

4. **Pull verbatim quotes.** Include 2-3 exact quotes per pain point. Do **not** paraphrase. Cite the row number. For long quotes, use "…" for the middle but keep the start and end verbatim so the sentiment is preserved.

5. **Write the file.** Save as `feedback-summary.md` in the working directory, overwriting any existing file of that name. Use the template below exactly.

## Output format

```markdown
# Feedback Synthesis

**Source:** <csv filename>
**Responses analyzed:** <N>
**Date:** <YYYY-MM-DD>

## Top Pain Points

### 1. <Short descriptive name>
**Frequency:** <N of M responses (X%)>
**Product gap:** YES | NO
**Summary:** <1-2 sentences describing the pain point and why it hurts>
**What's missing (if gap):** <one-line statement of the missing capability>

**Quotes:**
> "verbatim quote" — Row 12
> "verbatim quote" — Row 47
> "verbatim quote" — Row 89

---

### 2. <next pain point>
...

## Product Gap Summary

Every pain point flagged YES, in one place:
- **<Pain point 1>:** <what's missing>
- **<Pain point 2>:** <what's missing>

## Method Note

Which column was treated as the feedback text, how many rows were parsed vs. skipped (blank / malformed), and any caveats about the sample (small N, skewed respondent pool, narrow date range, dominant segment).
```

## Principles

- **Evidence over opinion.** Every pain point is grounded in verbatim quotes. If you can't find a quote that supports a claim, drop the claim.
- **Honest about signal strength.** If N is small (under ~25 responses) or skewed to one segment, call that out in the Method Note. Don't dress up weak signal as a pattern.
- **No invented themes.** Four solid pain points beats eight padded ones.
- **Conservative gap flagging.** A YES gap flag is a trigger to escalate to engineering — treat it like one.
- **PM-ready language.** Direct and specific. No buzzwords ("unlock value," "synergy," "leverage"). Lead with what the pain point is, then the evidence. The output should be Slack-pasteable without edits.

## Edge cases

- **Ambiguous feedback column.** If multiple columns plausibly hold feedback (e.g., `Q1_response` and `Q2_response`), ask the user which to synthesize — or offer to produce one summary per column.
- **Very large CSV (>1000 rows).** Don't try to hold every row in context. Count frequencies programmatically and sample quotes deliberately rather than reading every row yourself.
- **Quotes with commas, quotes, or newlines.** Use a proper CSV parser (`csv.DictReader` or `pandas.read_csv`), never string splitting.
- **Multilingual feedback.** Include non-English responses in the analysis. In the Quotes section, show the original plus a translation in parentheses. Note the language mix in the Method.
- **Mostly positive feedback.** Still a valid finding — say so. Pull whatever pain points do exist, even if the list is short. Don't manufacture negatives.
