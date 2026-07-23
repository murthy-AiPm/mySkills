#!/usr/bin/env python3
"""
build_summary.py — Generate a self-contained HTML executive summary page from
a feature folder produced by the prd-from-research workflow.

Usage:
    python build_summary.py <feature-folder> --output <output-path.html>

Inputs the script looks for inside <feature-folder>:
    *-prd.md                          (required — drives the narrative)
    rubric.json                       (drives section 7)
    test-cases.json                   (used by section 8 / 10 for IDs)
    thresholds.json                   (drives section 9)
    results.json or results.md        (drives sections 8 / 10)
    design-refs/*.png|jpg|jpeg|gif    (embedded in section 5 if present)
    prototype-screenshots/*.{png,jpg} (embedded in section 5 if present)

Missing inputs surface as explicit "not found" notes inside the corresponding
section. The script never fabricates numbers, criteria, IDs, or PRD content.
"""

import argparse
import base64
import datetime as dt
import html as htmllib
import json
import re
import sys
from pathlib import Path
from typing import Any, Optional


# ---------------------------------------------------------------------------
# Argument parsing and main
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Generate a self-contained HTML executive summary from a "
        "feature folder."
    )
    p.add_argument("folder", type=Path, help="Path to the feature folder.")
    p.add_argument(
        "--output", "-o", type=Path, required=True,
        help="Output HTML file path."
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()
    folder: Path = args.folder.expanduser().resolve()
    output: Path = args.output.expanduser().resolve()

    if not folder.is_dir():
        print(f"error: feature folder not found: {folder}", file=sys.stderr)
        return 2

    prd_path = find_prd(folder)
    if prd_path is None:
        print(
            f"error: no *-prd.md found in {folder}. "
            "Looked for *-prd.md, prd.md, and any *.md containing 'prd'.",
            file=sys.stderr,
        )
        return 2

    prd = parse_prd(prd_path.read_text(encoding="utf-8"))

    rubric, rubric_err = load_json_with_error(folder / "rubric.json")
    test_cases, _ = load_json_with_error(folder / "test-cases.json")
    thresholds, thresholds_err = load_json_with_error(folder / "thresholds.json")
    results, results_err = load_results(folder)

    design_screenshots = collect_images(folder / "design-refs")
    prototype_screenshots = collect_images(folder / "prototype-screenshots")

    verdict = compute_verdict(results, thresholds)

    html_doc = render_html(
        folder=folder,
        prd=prd,
        prd_filename=prd_path.name,
        rubric=rubric,
        rubric_err=rubric_err,
        test_cases=test_cases,
        thresholds=thresholds,
        thresholds_err=thresholds_err,
        results=results,
        results_err=results_err,
        verdict=verdict,
        design_screenshots=design_screenshots,
        prototype_screenshots=prototype_screenshots,
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html_doc, encoding="utf-8")

    print(f"wrote: {output}")
    print(f"size:  {output.stat().st_size:,} bytes")
    return 0


# ---------------------------------------------------------------------------
# File discovery and loading
# ---------------------------------------------------------------------------

def find_prd(folder: Path) -> Optional[Path]:
    candidates: list[Path] = []
    candidates += sorted(folder.glob("*-prd.md"))
    if (folder / "prd.md").is_file():
        candidates.append(folder / "prd.md")
    if not candidates:
        for f in folder.iterdir():
            if (
                f.is_file()
                and f.suffix.lower() == ".md"
                and "prd" in f.name.lower()
            ):
                candidates.append(f)
    candidates = [c for c in candidates if c.is_file()]
    return candidates[0] if candidates else None


def load_json_with_error(p: Path) -> tuple[Any, Optional[str]]:
    """Return (data, error_message). data is None if file missing.
    error_message is None on success; otherwise a short string."""
    if not p.is_file():
        return None, None
    try:
        return json.loads(p.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as e:
        return None, f"JSON parse error in {p.name}: {e}"


def load_results(folder: Path) -> tuple[Any, Optional[str]]:
    """Prefer results.json. Fall back to results.md. Return (data, error)."""
    j = folder / "results.json"
    if j.is_file():
        data, err = load_json_with_error(j)
        if err is None and data is not None:
            return data, None
        if err is not None:
            return None, err
    m = folder / "results.md"
    if m.is_file():
        try:
            return parse_results_markdown(m.read_text(encoding="utf-8")), None
        except Exception as e:
            return None, f"could not parse results.md: {e}"
    return None, None


def collect_images(folder: Path) -> list[Path]:
    if not folder.is_dir():
        return []
    out: list[Path] = []
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp"):
        out.extend(sorted(folder.glob(ext)))
    return out


# ---------------------------------------------------------------------------
# PRD parsing
# ---------------------------------------------------------------------------

def parse_prd(text: str) -> dict:
    """Parse a PRD into sections keyed by their numeric headers (## N. Name).
    Also captures non-numeric ## headers under named_sections for fallback."""
    out: dict = {
        "title": None,
        "sections": {},
        "named_sections": {},
        "raw": text,
    }

    h1 = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
    if h1:
        out["title"] = h1.group(1).strip()

    section_re = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$", re.MULTILINE)
    matches = list(section_re.finditer(text))
    for i, m in enumerate(matches):
        num = int(m.group(1))
        name = m.group(2).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        body = re.sub(r"\n---\s*$", "", body).strip()
        out["sections"][num] = {"name": name, "body": body}

    named_re = re.compile(r"^##\s+(?!\d+\.)(.+?)\s*$", re.MULTILINE)
    named_matches = list(named_re.finditer(text))
    all_h2 = sorted(list(matches) + list(named_matches), key=lambda m: m.start())
    for i, m in enumerate(all_h2):
        if section_re.match(m.group(0)):
            continue
        name = m.group(1).strip()
        start = m.end()
        end = all_h2[i + 1].start() if i + 1 < len(all_h2) else len(text)
        body = text[start:end].strip()
        body = re.sub(r"\n---\s*$", "", body).strip()
        out["named_sections"][name.lower()] = body

    return out


def section(prd: dict, number: int,
            keyword_fallbacks: Optional[list[str]] = None) -> Optional[str]:
    """Get section body by number; fall back to keyword-named section."""
    s = prd["sections"].get(number)
    if s and s["body"].strip():
        return s["body"]
    if keyword_fallbacks:
        for kw in keyword_fallbacks:
            for sec in prd["sections"].values():
                if kw.lower() in sec["name"].lower() and sec["body"].strip():
                    return sec["body"]
            if kw.lower() in prd["named_sections"]:
                return prd["named_sections"][kw.lower()]
    return None


def first_sentence(text: str) -> str:
    """First reasonable sentence — skip headings, blockquotes, code fences."""
    cleaned: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(">") or s.startswith("```"):
            continue
        cleaned.append(s)
        if s.endswith((".", "!", "?")):
            break
    if not cleaned:
        return text.strip().split("\n", 1)[0]
    joined = " ".join(cleaned)
    m = re.search(r"^(.+?[.!?])\s", joined + " ")
    return (m.group(1) if m else joined).strip()


# ---------------------------------------------------------------------------
# results.md fallback parser
# ---------------------------------------------------------------------------

def parse_results_markdown(text: str) -> dict:
    """Parse the markdown report from run-evals.py into a results.json-like
    dict so the rest of the pipeline can treat both inputs the same."""
    summary: dict = {
        "per_criterion": {},
        "total_cases": None,
        "error_cases": None,
        "overall_weighted": None,
    }

    m = re.search(r"Test cases:\s*\*\*(\d+)\*\*", text)
    if m:
        summary["total_cases"] = int(m.group(1))
    m = re.search(r"Errors:\s*\*\*(\d+)\*\*", text)
    if m:
        summary["error_cases"] = int(m.group(1))
    m = re.search(r"Overall weighted score:\s*\*\*([0-9.]+)\*\*", text)
    if m:
        summary["overall_weighted"] = float(m.group(1))

    block = re.search(
        r"## Per-criterion averages\s*\n\n(.+?)(?:\n##|\Z)",
        text, re.DOTALL,
    )
    if block:
        lines = [
            l.strip() for l in block.group(1).splitlines()
            if l.strip().startswith("|") and "---" not in l
        ]
        if len(lines) > 1:
            for row in lines[1:]:
                cells = [c.strip() for c in row.strip("|").split("|")]
                if len(cells) >= 4:
                    name, avg, n, weight = cells[:4]
                    try:
                        summary["per_criterion"][name] = {
                            "avg": float(avg),
                            "n": int(n),
                            "weight": weight,
                        }
                    except ValueError:
                        pass

    results_arr: list[dict] = []
    block = re.search(
        r"## Per-case results\s*\n\n(.+?)(?:\n##|\Z)",
        text, re.DOTALL,
    )
    if block:
        rows = [
            l.strip() for l in block.group(1).splitlines()
            if l.strip().startswith("|") and "---" not in l
        ]
        if len(rows) > 1:
            header = [c.strip() for c in rows[0].strip("|").split("|")]
            for row in rows[1:]:
                cells = [c.strip() for c in row.strip("|").split("|")]
                if len(cells) < 3:
                    continue
                data = dict(zip(header, cells))
                rec: dict = {
                    "id": data.get("ID", "").strip(),
                    "difficulty": data.get("Difficulty", "").strip(),
                    "status": data.get("Status", "").strip() or "ok",
                    "scores": {},
                }
                for col, val in data.items():
                    if col in ("ID", "Difficulty", "Status"):
                        continue
                    if val.isdigit():
                        rec["scores"][col] = {"score": int(val), "reason": ""}
                results_arr.append(rec)
    return {"summary": summary, "results": results_arr}


# ---------------------------------------------------------------------------
# Verdict computation
# ---------------------------------------------------------------------------

def compute_verdict(results: Any, thresholds: Any) -> dict:
    """Compute verdict from results vs thresholds. Honest about absence."""
    if not results:
        return {
            "verdict": "no-results",
            "label": "No eval results yet",
            "summary_line": "Evals have not been run for this feature.",
            "failures": [],
            "per_criterion_pass_rates": {},
            "totals": {},
            "adversarial_passed": None,
        }

    summary = results.get("summary", {}) or {}
    per_criterion = summary.get("per_criterion", {}) or {}
    results_arr = results.get("results", []) or []
    total_cases = summary.get("total_cases", len(results_arr))
    error_cases = summary.get("error_cases", sum(
        1 for r in results_arr
        if r.get("status") and r.get("status") != "ok"
    ))

    pass_rates: dict[str, dict] = {}
    for crit, info in per_criterion.items():
        n_5, n_total = 0, 0
        for r in results_arr:
            entry = (r.get("scores") or {}).get(crit)
            if not entry:
                continue
            n_total += 1
            v = entry.get("score") if isinstance(entry, dict) else entry
            if v == 5:
                n_5 += 1
        rate = (n_5 / n_total) if n_total else 0.0
        pass_rates[crit] = {
            "rate": rate, "n_5": n_5, "n_total": n_total,
            "avg": info.get("avg"), "weight": info.get("weight"),
        }

    failures: list[dict] = []
    for r in results_arr:
        if r.get("status") and r["status"] != "ok":
            failures.append({
                "id": r.get("id", "?"),
                "difficulty": r.get("difficulty", ""),
                "criterion": "_status",
                "score": None,
                "reason": r.get("error", "errored"),
            })
            continue
        for crit, entry in (r.get("scores") or {}).items():
            v = entry.get("score") if isinstance(entry, dict) else entry
            reason = entry.get("reason", "") if isinstance(entry, dict) else ""
            if isinstance(v, (int, float)) and v < 5:
                failures.append({
                    "id": r.get("id", "?"),
                    "difficulty": r.get("difficulty", ""),
                    "criterion": crit,
                    "score": v,
                    "reason": reason,
                })

    adversarial_results = [
        r for r in results_arr
        if "adversarial" in (r.get("id", "") or "").lower()
        or (r.get("difficulty", "") or "").lower() == "adversarial"
    ]
    adversarial_passed: Optional[bool]
    if adversarial_results:
        adversarial_passed = all(
            r.get("status") == "ok"
            and all(
                (e.get("score") if isinstance(e, dict) else e) == 5
                for e in (r.get("scores") or {}).values()
            )
            for r in adversarial_results
        )
    else:
        adversarial_passed = None

    critical_crits = [
        c for c, info in per_criterion.items()
        if str(info.get("weight", "")).lower() == "critical"
    ]
    high_crits = [
        c for c, info in per_criterion.items()
        if str(info.get("weight", "")).lower() == "high"
    ]

    verdict = "iterate"
    label = "Iterate"

    pivot_reasons: list[str] = []
    for c in critical_crits:
        info = per_criterion.get(c, {})
        if isinstance(info.get("avg"), (int, float)) and info["avg"] < 3.5:
            pivot_reasons.append(
                f"{c} avg {info['avg']:.2f} below pivot floor 3.5"
            )
        rate = pass_rates.get(c, {}).get("rate", 0.0)
        if rate < 0.8:
            pivot_reasons.append(
                f"{c} 5/5 on {rate:.0%} of cases (below 80%)"
            )
    if adversarial_results and adversarial_passed is False:
        pivot_reasons.append("at least one adversarial probe failed")
    if pivot_reasons:
        verdict, label = "pivot", "Pivot"

    if verdict != "pivot":
        ship_ok = True
        for c in critical_crits:
            if pass_rates.get(c, {}).get("rate", 0.0) < 0.95:
                ship_ok = False
        for c in high_crits:
            avg = per_criterion.get(c, {}).get("avg")
            if isinstance(avg, (int, float)) and avg < 4.0:
                ship_ok = False
        if adversarial_results and adversarial_passed is False:
            ship_ok = False
        if ship_ok:
            verdict, label = "ship", "Ship"
        else:
            verdict, label = "iterate", "Iterate"

    if verdict == "ship":
        summary_line = (
            f"All critical criteria scored 5/5 on ≥95% of {total_cases} "
            "cases; adversarial probes passed."
        )
    elif verdict == "iterate":
        crit_lines = []
        for c in critical_crits:
            r = pass_rates.get(c, {})
            if r.get("rate", 1.0) < 1.0:
                crit_lines.append(
                    f"{c} at 5/5 on {r['n_5']}/{r['n_total']}"
                )
        summary_line = (
            "Critical near-miss: " + "; ".join(crit_lines)
            if crit_lines else "Misses on high-weight criteria."
        )
    else:
        summary_line = "; ".join(pivot_reasons) or "Pivot conditions met."

    return {
        "verdict": verdict,
        "label": label,
        "summary_line": summary_line,
        "failures": failures,
        "per_criterion_pass_rates": pass_rates,
        "adversarial_passed": adversarial_passed,
        "totals": {
            "total_cases": total_cases,
            "error_cases": error_cases,
            "overall_weighted": summary.get("overall_weighted"),
        },
    }


# ---------------------------------------------------------------------------
# Markdown → HTML (minimal, sufficient for PRD prose)
# ---------------------------------------------------------------------------

def md_to_html(text: str) -> str:
    if not text or not text.strip():
        return ""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        m = re.match(r"^(#{3,6})\s+(.*)$", s)
        if m:
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue
        if re.match(r"^[-*_]{3,}$", s):
            out.append("<hr>")
            i += 1
            continue
        if s.startswith(">"):
            qlines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                qlines.append(re.sub(r"^>\s?", "", lines[i].rstrip()))
                i += 1
            out.append(f"<blockquote>{md_to_html(chr(10).join(qlines))}</blockquote>")
            continue
        if re.match(r"^\d+\.\s", s):
            items: list[str] = []
            while i < len(lines) and re.match(r"^\d+\.\s", lines[i].strip()):
                content = re.sub(r"^\d+\.\s", "", lines[i].strip())
                i += 1
                while (
                    i < len(lines) and lines[i].startswith(("    ", "\t"))
                    and lines[i].strip()
                ):
                    content += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{inline(content)}</li>")
            out.append("<ol>" + "".join(items) + "</ol>")
            continue
        if s.startswith(("- ", "* ", "+ ")):
            items = []
            while i < len(lines) and lines[i].strip().startswith(("- ", "* ", "+ ")):
                content = lines[i].strip()[2:]
                if content.startswith("[ ] "):
                    content = '<input type="checkbox" disabled> ' + content[4:]
                elif content.startswith("[x] ") or content.startswith("[X] "):
                    content = (
                        '<input type="checkbox" checked disabled> ' + content[4:]
                    )
                i += 1
                while (
                    i < len(lines) and lines[i].startswith(("    ", "\t"))
                    and lines[i].strip()
                ):
                    content += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{inline(content)}</li>")
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        if s.startswith("|") and s.endswith("|"):
            rows: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            if len(rows) >= 2:
                def parse_row(r: str) -> list[str]:
                    cells = r.strip()[1:-1] if r.endswith("|") else r.strip()[1:]
                    return [c.strip() for c in cells.split("|")]
                header = parse_row(rows[0])
                data = [parse_row(r) for r in rows[2:]] if len(rows) > 2 else []
                t = ["<table>", "<thead><tr>"]
                t += [f"<th>{inline(h)}</th>" for h in header]
                t += ["</tr></thead>", "<tbody>"]
                for r in data:
                    t.append("<tr>")
                    t += [f"<td>{inline(c)}</td>" for c in r]
                    t.append("</tr>")
                t += ["</tbody></table>"]
                out.append("".join(t))
            continue
        para: list[str] = []
        while i < len(lines) and lines[i].strip() and not _is_block_start(lines[i]):
            para.append(lines[i].strip())
            i += 1
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def _is_block_start(line: str) -> bool:
    s = line.strip()
    return (
        s.startswith(("- ", "* ", "+ "))
        or bool(re.match(r"^\d+\.\s", s))
        or s.startswith(">")
        or s.startswith("#")
        or s.startswith("|")
        or bool(re.match(r"^[-*_]{3,}$", s))
    )


def inline(text: str) -> str:
    """Inline markdown — bold, italic, code, links. Escape HTML first."""
    t = htmllib.escape(text, quote=False)
    placeholders: list[str] = []
    def stash(m: re.Match) -> str:
        placeholders.append(m.group(1))
        return f"\x00{len(placeholders)-1}\x00"
    t = re.sub(r"`([^`]+)`", stash, t)
    t = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        t,
    )
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\n]+?)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"(?<![\w_])_([^_\n]+?)_(?![\w_])", r"<em>\1</em>", t)
    def unstash(m: re.Match) -> str:
        return f"<code>{placeholders[int(m.group(1))]}</code>"
    t = re.sub(r"\x00(\d+)\x00", unstash, t)
    return t


# ---------------------------------------------------------------------------
# Image embedding
# ---------------------------------------------------------------------------

MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".gif": "image/gif", ".webp": "image/webp",
}


def encode_image(path: Path) -> Optional[str]:
    try:
        data = path.read_bytes()
    except Exception:
        return None
    mime = MIME.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def screenshot_grid(images: list[Path]) -> str:
    cells: list[str] = []
    for img in images:
        encoded = encode_image(img)
        if not encoded:
            continue
        label = htmllib.escape(img.stem.replace("-", " ").replace("_", " "))
        cells.append(
            f'<figure><img src="{encoded}" alt="{label}">'
            f'<figcaption>{label}</figcaption></figure>'
        )
    return f'<div class="screenshots">{"".join(cells)}</div>' if cells else ""


# ---------------------------------------------------------------------------
# CSS — single block, no external fonts, no purple, no gradients
# ---------------------------------------------------------------------------

CSS = r"""
:root {
  --bg: #faf6ec;
  --surface: #ffffff;
  --ink: #1a1a1a;
  --ink-muted: #4a3f33;
  --ink-faint: #8a7a64;
  --rule: #e0d6c2;
  --rule-strong: #c8b89e;
  --accent: #6f2c1f;
  --accent-soft: #f0d7cf;
  --ship-bg: #e6efe2;  --ship-ink: #2f5f3a;
  --iterate-bg: #f6ecd2; --iterate-ink: #8b6a1c;
  --pivot-bg: #f6dcd5;  --pivot-ink: #8b2418;
  --no-bg: #ece8de;     --no-ink: #5b4a37;
  --font-serif: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia,
    Cambria, "Times New Roman", Times, serif;
  --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
    "Helvetica Neue", Arial, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background: var(--bg); color: var(--ink);
  font-family: var(--font-sans); font-size: 16px; line-height: 1.6;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}

main, header.page-header, footer.page-footer {
  max-width: 760px; margin: 0 auto; padding: 0 28px;
}

header.page-header {
  padding-top: 56px; padding-bottom: 12px;
  border-bottom: 1px solid var(--rule);
}
header .meta {
  font-size: 12px; letter-spacing: 0.06em;
  text-transform: uppercase; color: var(--ink-faint);
}
header h1 {
  font-family: var(--font-serif);
  font-size: 42px; line-height: 1.08;
  margin: 8px 0 8px; letter-spacing: -0.005em;
}
header .verdict-pill {
  display: inline-block; margin-top: 14px;
  font-size: 11px; letter-spacing: 0.08em;
  text-transform: uppercase; font-weight: 600;
  padding: 4px 10px; border-radius: 999px; border: 1px solid;
}

.verdict-ship    { background: var(--ship-bg);    color: var(--ship-ink);    border-color: var(--ship-ink); }
.verdict-iterate { background: var(--iterate-bg); color: var(--iterate-ink); border-color: var(--iterate-ink); }
.verdict-pivot   { background: var(--pivot-bg);   color: var(--pivot-ink);   border-color: var(--pivot-ink); }
.verdict-no-results { background: var(--no-bg); color: var(--no-ink); border-color: var(--rule-strong); }

main section {
  padding: 36px 0 12px;
  border-bottom: 1px solid var(--rule);
}
main section:last-child { border-bottom: none; }

main h2 {
  font-family: var(--font-serif);
  font-size: 26px; line-height: 1.15;
  margin: 0 0 14px; letter-spacing: -0.005em;
}
main h3 {
  font-family: var(--font-serif);
  font-size: 18px; line-height: 1.2; margin: 24px 0 10px;
}
main h4 {
  font-family: var(--font-sans);
  font-size: 13px; letter-spacing: 0.06em;
  text-transform: uppercase; color: var(--ink-faint);
  margin: 18px 0 6px;
}
main p { margin: 0 0 14px; }
main p:last-child { margin-bottom: 0; }
main ul, main ol { margin: 0 0 14px; padding-left: 1.4em; }
main li { margin: 4px 0; }
main em { font-style: italic; }
main strong { font-weight: 600; }

main a {
  color: var(--accent); text-decoration: underline;
  text-underline-offset: 2px;
}

main code {
  font-family: var(--font-mono); font-size: 13.5px;
  background: rgba(0,0,0,0.04);
  border: 1px solid var(--rule);
  padding: 0 4px; border-radius: 3px;
}

main hr { border: none; border-top: 1px solid var(--rule); margin: 24px 0; }

main blockquote {
  margin: 14px 0; padding: 12px 20px;
  border-left: 3px solid var(--accent);
  background: var(--accent-soft);
  border-radius: 0 4px 4px 0;
}
main blockquote p { margin: 6px 0; }

.risk-quote {
  font-family: var(--font-serif);
  font-size: 18px; line-height: 1.45;
  font-style: italic;
}
.risk-quote p { margin: 8px 0; }

main table {
  width: 100%; border-collapse: collapse;
  font-size: 13px; margin: 12px 0 18px;
  background: var(--surface);
  border: 1px solid var(--rule); border-radius: 4px;
  overflow: hidden;
}
main th, main td {
  padding: 8px 12px; text-align: left;
  border-bottom: 1px solid var(--rule);
  vertical-align: top;
}
main thead th {
  background: var(--bg); font-weight: 600;
  font-size: 12px; letter-spacing: 0.04em;
  text-transform: uppercase; color: var(--ink-muted);
}
main tbody tr:last-child td { border-bottom: none; }
main tbody tr:nth-child(even) { background: rgba(0,0,0,0.012); }

.callout-empty {
  font-style: italic; color: var(--ink-faint);
  background: var(--surface);
  border: 1px dashed var(--rule-strong);
  padding: 12px 16px; border-radius: 4px;
}

.score-cell { font-variant-numeric: tabular-nums; font-weight: 600; }
.score-cell.score-5 { color: var(--ship-ink); }
.score-cell.score-4 { color: var(--iterate-ink); }
.score-cell.score-3 { color: var(--iterate-ink); }
.score-cell.score-2 { color: var(--pivot-ink); }
.score-cell.score-1 { color: var(--pivot-ink); }
.score-cell.score-error { color: var(--pivot-ink); font-weight: 500; }

.threshold-list { list-style: none; padding: 0; margin: 8px 0 0; }
.threshold-list li {
  padding: 10px 14px; margin: 0 0 8px;
  border: 1px solid var(--rule);
  background: var(--surface); border-radius: 4px;
}
.threshold-list .label {
  display: inline-block; font-size: 11px;
  letter-spacing: 0.08em; text-transform: uppercase;
  font-weight: 600; margin-right: 8px;
  padding: 2px 8px; border-radius: 999px; border: 1px solid;
}

.verdict-block {
  padding: 18px 20px; border-radius: 4px;
  margin: 8px 0 18px; border: 1px solid;
}
.verdict-block.verdict-ship    { background: var(--ship-bg);    border-color: var(--ship-ink); }
.verdict-block.verdict-iterate { background: var(--iterate-bg); border-color: var(--iterate-ink); }
.verdict-block.verdict-pivot   { background: var(--pivot-bg);   border-color: var(--pivot-ink); }
.verdict-block.verdict-no-results { background: var(--no-bg); border-color: var(--rule-strong); }
.verdict-block h3 { margin: 0 0 8px; font-family: var(--font-serif); }

.screenshots {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 14px; margin: 14px 0 18px;
}
.screenshots figure {
  margin: 0; border: 1px solid var(--rule);
  background: var(--surface); border-radius: 4px; overflow: hidden;
}
.screenshots img { width: 100%; height: auto; display: block; }
.screenshots figcaption {
  font-size: 11px; text-transform: uppercase;
  letter-spacing: 0.06em; color: var(--ink-faint);
  padding: 6px 10px; background: var(--bg);
  border-top: 1px solid var(--rule);
}

footer.page-footer {
  padding: 28px; font-size: 11px;
  color: var(--ink-faint); text-align: center;
  border-top: 1px solid var(--rule); margin-top: 40px;
}

@media (max-width: 720px) {
  main, header.page-header, footer.page-footer {
    padding-left: 18px; padding-right: 18px;
  }
  header h1 { font-size: 34px; }
}

@media print {
  body { background: white; }
  main section { page-break-inside: avoid; }
}
"""


# ---------------------------------------------------------------------------
# HTML rendering — exactly the ten sections the spec asks for
# ---------------------------------------------------------------------------

def render_html(
    folder: Path,
    prd: dict,
    prd_filename: str,
    rubric: Any,
    rubric_err: Optional[str],
    test_cases: Any,
    thresholds: Any,
    thresholds_err: Optional[str],
    results: Any,
    results_err: Optional[str],
    verdict: dict,
    design_screenshots: list[Path],
    prototype_screenshots: list[Path],
) -> str:
    title = prd.get("title") or folder.name
    title_safe = htmllib.escape(title)
    today = dt.date.today().isoformat()

    problem_md = section(prd, 1, ["problem"])
    users_md = section(prd, 3, ["users", "use case"])
    funcreq_md = section(prd, 6, ["functional requirements", "requirements"])
    risk_md = section(prd, 7, ["riskiest", "assumption"])

    parts: list[str] = []

    # 1. Header
    parts.append('<header class="page-header">')
    parts.append(
        f'<div class="meta">Feature summary &middot; generated {today}</div>'
    )
    parts.append(f"<h1>{title_safe}</h1>")
    parts.append(
        f'<span class="verdict-pill verdict-{verdict["verdict"]}">'
        f'{htmllib.escape(verdict["label"])}</span>'
    )
    parts.append("</header>")

    parts.append("<main>")

    # 2. Executive overview
    parts.append('<section id="overview"><h2>Executive overview</h2>')
    parts.append(_overview_block(problem_md, funcreq_md, results, verdict))
    parts.append("</section>")

    # 3. Problem statement (verbatim from PRD §1)
    parts.append('<section id="problem"><h2>Problem statement</h2>')
    if problem_md:
        parts.append(md_to_html(problem_md))
    else:
        parts.append(_missing_note(
            f"PRD §1 (Problem Statement) not found in <code>"
            f"{htmllib.escape(prd_filename)}</code>."
        ))
    parts.append("</section>")

    # 4. Users (verbatim from PRD §3)
    parts.append('<section id="users"><h2>Users</h2>')
    if users_md:
        parts.append(md_to_html(users_md))
    else:
        parts.append(_missing_note(
            f"PRD §3 (Users and Use Cases) not found in <code>"
            f"{htmllib.escape(prd_filename)}</code>."
        ))
    parts.append("</section>")

    # 5. The feature (numbered functional requirements + screenshots)
    parts.append('<section id="feature"><h2>The feature</h2>')
    if funcreq_md:
        parts.append(md_to_html(funcreq_md))
    else:
        parts.append(_missing_note(
            f"PRD §6 (Functional Requirements) not found in <code>"
            f"{htmllib.escape(prd_filename)}</code>."
        ))
    if prototype_screenshots:
        parts.append("<h3>Prototype screenshots</h3>")
        parts.append(screenshot_grid(prototype_screenshots))
    if design_screenshots:
        parts.append("<h3>Design references</h3>")
        parts.append(screenshot_grid(design_screenshots))
    parts.append("</section>")

    # 6. Riskiest assumption — verbatim quote block
    parts.append('<section id="risk"><h2>Riskiest assumption</h2>')
    if risk_md:
        # Strip any leading '>' markdown markers so we don't double-wrap
        # when we render this section inside our own blockquote.
        stripped = "\n".join(
            re.sub(r"^>\s?", "", line) for line in risk_md.splitlines()
        )
        inner = md_to_html(stripped)
        parts.append(f'<blockquote class="risk-quote">{inner}</blockquote>')
    else:
        parts.append(_missing_note(
            f"PRD §7 (Riskiest Assumption) not found in <code>"
            f"{htmllib.escape(prd_filename)}</code>."
        ))
    parts.append("</section>")

    # 7. Eval rubric
    parts.append('<section id="rubric"><h2>Eval rubric</h2>')
    if rubric_err:
        parts.append(_missing_note(htmllib.escape(rubric_err)))
    elif rubric is None:
        parts.append(_missing_note(
            f"<code>rubric.json</code> not found in <code>"
            f"{htmllib.escape(folder.name)}</code>."
        ))
    elif isinstance(rubric, list) and rubric:
        parts.append(_rubric_table(rubric))
    else:
        parts.append(_missing_note("<code>rubric.json</code> is empty."))
    parts.append("</section>")

    # 8. Eval results table
    parts.append('<section id="results"><h2>Eval results</h2>')
    if results_err:
        parts.append(_missing_note(htmllib.escape(results_err)))
    elif results is None:
        parts.append(_missing_note(
            f"No <code>results.json</code> or <code>results.md</code> in "
            f"<code>{htmllib.escape(folder.name)}</code> &mdash; evals have not been run."
        ))
    else:
        parts.append(_results_summary(results, verdict))
        parts.append("<h3>Per-case scores</h3>")
        parts.append(_results_per_case_table(results))
    parts.append("</section>")

    # 9. Threshold verdict
    parts.append('<section id="verdict"><h2>Threshold verdict</h2>')
    parts.append(_verdict_panel(verdict, thresholds, thresholds_err, results))
    parts.append("</section>")

    # 10. Recommendation
    parts.append('<section id="recommendation"><h2>Recommendation</h2>')
    parts.append(_recommendation_paragraph(verdict, results, test_cases))
    parts.append("</section>")

    parts.append("</main>")
    parts.append(
        f'<footer class="page-footer">Generated from <code>'
        f"{htmllib.escape(folder.name)}</code> on {today}.</footer>"
    )

    return _wrap_document(title_safe, "\n".join(parts))


# ---------------------------------------------------------------------------
# Section helpers
# ---------------------------------------------------------------------------

def _missing_note(html_msg: str) -> str:
    return f'<p class="callout-empty">{html_msg}</p>'


def _overview_block(
    problem_md: Optional[str],
    funcreq_md: Optional[str],
    results: Any,
    verdict: dict,
) -> str:
    """Two-to-three sentence executive overview, grounded in actual content.
    Never invents a verdict."""
    sents: list[str] = []
    if problem_md:
        sents.append(first_sentence(problem_md))
    if funcreq_md:
        # take first clean sentence after the first "1." entry if present
        snippet = funcreq_md.strip()
        m = re.search(r"^\s*1\.\s+(.+?)$", snippet, re.MULTILINE)
        if m:
            sents.append("The feature " + _lowercase_first(m.group(1).strip().rstrip(".")) + ".")
        else:
            sents.append(first_sentence(snippet))
    v = verdict.get("verdict")
    totals = verdict.get("totals", {})
    if v == "no-results":
        sents.append(
            "Evals have not been run yet, so no ship/iterate/pivot call can "
            "be made from this folder."
        )
    elif results is not None:
        ow = totals.get("overall_weighted")
        n = totals.get("total_cases")
        if ow is not None and n is not None:
            sents.append(
                f"The eval verdict is {verdict['label']}: overall weighted "
                f"score {ow:.2f} across {n} test cases."
            )
        elif n is not None:
            sents.append(
                f"The eval verdict is {verdict['label']} across {n} test cases."
            )
        else:
            sents.append(f"The eval verdict is {verdict['label']}.")
    if not sents:
        return _missing_note("No PRD content available to summarize.")
    return "<p>" + " ".join(htmllib.escape(s) for s in sents[:3]) + "</p>"


def _lowercase_first(s: str) -> str:
    return s[:1].lower() + s[1:] if s else s


def _rubric_table(rubric: list) -> str:
    rows = [
        '<table><thead><tr>'
        '<th>Criterion</th><th>Weight</th><th>5/5 looks like</th>'
        "</tr></thead><tbody>"
    ]
    for item in rubric:
        if not isinstance(item, dict):
            continue
        rows.append(
            "<tr>"
            f"<td><strong>{htmllib.escape(str(item.get('criterion', '?')))}</strong></td>"
            f"<td>{htmllib.escape(str(item.get('weight', '')))}</td>"
            f"<td>{htmllib.escape(str(item.get('five_out_of_five', '')))}</td>"
            "</tr>"
        )
    rows.append("</tbody></table>")
    return "".join(rows)


def _results_summary(results: dict, verdict: dict) -> str:
    summary = (results or {}).get("summary", {}) or {}
    pcr = summary.get("per_criterion", {}) or {}
    rates = verdict["per_criterion_pass_rates"]
    parts = ['<h3>Per-criterion averages</h3>']
    parts.append(
        '<table><thead><tr>'
        '<th>Criterion</th><th>Avg</th><th>5/5 rate</th>'
        '<th>Weight</th><th>n</th>'
        '</tr></thead><tbody>'
    )
    for crit, info in pcr.items():
        avg = info.get("avg")
        avg_str = f"{avg:.2f}" if isinstance(avg, (int, float)) else "&mdash;"
        r = rates.get(crit, {})
        rate = r.get("rate")
        rate_str = (
            f"{r.get('n_5','?')}/{r.get('n_total','?')} ({rate*100:.0f}%)"
            if isinstance(rate, (int, float)) else "&mdash;"
        )
        parts.append(
            "<tr>"
            f"<td><strong>{htmllib.escape(crit)}</strong></td>"
            f'<td class="score-cell">{avg_str}</td>'
            f"<td>{rate_str}</td>"
            f"<td>{htmllib.escape(str(info.get('weight','')))}</td>"
            f"<td>{info.get('n','&mdash;')}</td>"
            "</tr>"
        )
    parts.append("</tbody></table>")

    totals = verdict["totals"]
    bits: list[str] = []
    if totals.get("total_cases") is not None:
        bits.append(f"<strong>{totals['total_cases']}</strong> test cases")
    if totals.get("error_cases") is not None:
        bits.append(f"<strong>{totals['error_cases']}</strong> errors")
    if totals.get("overall_weighted") is not None:
        bits.append(
            f"overall weighted "
            f"<strong>{totals['overall_weighted']:.2f}</strong>"
        )
    if bits:
        parts.append("<p>" + " &middot; ".join(bits) + ".</p>")
    return "".join(parts)


def _results_per_case_table(results: dict) -> str:
    arr = (results or {}).get("results", []) or []
    if not arr:
        return _missing_note("No per-case results in payload.")
    crits: list[str] = []
    for r in arr:
        s = r.get("scores") or {}
        if s:
            crits = list(s.keys())
            break
    cols = ["ID", "Difficulty", "Status"] + crits
    rows = ["<table><thead><tr>"]
    rows += [f"<th>{htmllib.escape(c)}</th>" for c in cols]
    rows += ["</tr></thead><tbody>"]
    for r in arr:
        rid = r.get("id", "?")
        diff = r.get("difficulty", "")
        status = r.get("status", "")
        scores = r.get("scores") or {}
        rows.append("<tr>")
        rows.append(f"<td><code>{htmllib.escape(rid)}</code></td>")
        rows.append(f"<td>{htmllib.escape(diff)}</td>")
        if status == "ok":
            rows.append("<td>ok</td>")
        else:
            rows.append(
                f'<td class="score-cell score-error">'
                f'{htmllib.escape(status or "?")}</td>'
            )
        for c in crits:
            entry = scores.get(c)
            if entry is None:
                rows.append("<td>&mdash;</td>")
                continue
            v = entry.get("score") if isinstance(entry, dict) else entry
            if isinstance(v, (int, float)):
                rows.append(
                    f'<td class="score-cell score-{int(v)}">{int(v)}</td>'
                )
            else:
                rows.append("<td>&mdash;</td>")
        rows.append("</tr>")
    rows.append("</tbody></table>")
    return "".join(rows)


def _verdict_panel(
    verdict: dict, thresholds: Any, thresholds_err: Optional[str],
    results: Any,
) -> str:
    parts: list[str] = []
    v = verdict["verdict"]
    parts.append(f'<div class="verdict-block verdict-{v}">')
    parts.append(f'<h3>{htmllib.escape(verdict["label"])}</h3>')
    if v == "no-results":
        parts.append(
            "<p>No verdict available because eval results have not been "
            "produced for this feature.</p>"
        )
    else:
        parts.append(
            f"<p>{htmllib.escape(verdict.get('summary_line') or '')}</p>"
        )
    parts.append("</div>")

    if thresholds_err:
        parts.append(_missing_note(htmllib.escape(thresholds_err)))
    elif thresholds is None:
        parts.append(_missing_note(
            "<code>thresholds.json</code> not found &mdash; threshold zones "
            "could not be quoted."
        ))
    elif isinstance(thresholds, dict):
        parts.append("<h3>Threshold zones</h3>")
        parts.append(_threshold_list(thresholds))
    else:
        parts.append(_missing_note(
            "<code>thresholds.json</code> is not a JSON object."
        ))
    return "".join(parts)


def _threshold_list(thresholds: dict) -> str:
    items: list[str] = ['<ul class="threshold-list">']
    label_class = {
        "ship_if": "verdict-ship",
        "iterate_if": "verdict-iterate",
        "pivot_if": "verdict-pivot",
    }
    for key in ("ship_if", "iterate_if", "pivot_if"):
        if key not in thresholds:
            continue
        cls = label_class.get(key, "")
        items.append(
            "<li>"
            f'<span class="label {cls}">{key.replace("_", " ").title()}</span>'
            f"{htmllib.escape(str(thresholds[key]))}"
            "</li>"
        )
    items.append("</ul>")
    return "".join(items)


def _recommendation_paragraph(
    verdict: dict, results: Any, test_cases: Any,
) -> str:
    """Single paragraph that cites specific scores and test case IDs.
    Never says 'overall strong' without numbers."""
    v = verdict["verdict"]
    if v == "no-results":
        return (
            "<p>No recommendation can be made yet &mdash; <code>results.json"
            "</code> (or <code>results.md</code>) is absent and the riskiest "
            "assumption has not been tested. Run the eval harness against "
            "this folder, then regenerate this summary.</p>"
        )

    rates = verdict["per_criterion_pass_rates"]
    totals = verdict["totals"]
    sentences: list[str] = []

    n = totals.get("total_cases")
    overall = totals.get("overall_weighted")
    head = f"Across <strong>{n}</strong> test cases" if n is not None else "On the eval set"
    if isinstance(overall, (int, float)):
        head += f" the feature scored an overall weighted <strong>{overall:.2f}</strong>"
    head += "."
    sentences.append(head)

    rate_strs: list[str] = []
    for c, info in rates.items():
        if not info.get("n_total"):
            continue
        avg = info.get("avg")
        avg_part = f", avg {avg:.2f}" if isinstance(avg, (int, float)) else ""
        rate_strs.append(
            f"<strong>{htmllib.escape(c)}</strong> 5/5 on "
            f"{info['n_5']}/{info['n_total']} "
            f"({info['rate']*100:.0f}%){avg_part}"
        )
    if rate_strs:
        sentences.append("Per-criterion: " + "; ".join(rate_strs) + ".")

    if verdict.get("adversarial_passed") is True:
        sentences.append("Every adversarial probe scored 5/5.")
    elif verdict.get("adversarial_passed") is False:
        sentences.append(
            "<strong>At least one adversarial probe failed</strong>, which "
            "alone meets most thresholds' pivot bar."
        )

    failures = verdict.get("failures") or []
    if failures:
        ids = sorted({f["id"] for f in failures if f.get("id") and f["id"] != "?"})
        if ids:
            id_html = ", ".join(f"<code>{htmllib.escape(i)}</code>" for i in ids)
            sentences.append(f"Cases that scored below 5/5: {id_html}.")

    if v == "ship":
        sentences.append(
            "All critical criteria pass at the ship bar, so the recommendation "
            "is to move the prototype into a small pilot."
        )
    elif v == "iterate":
        sentences.append(
            "The recommendation is to iterate: tighten the prompt or the "
            "corpus on the failing cases above and re-run the harness before "
            "re-evaluating."
        )
    elif v == "pivot":
        sentences.append(
            "The recommendation is to pivot: the failure pattern points to a "
            "wrong corpus, retrieval, or grounding strategy &mdash; rethink "
            "rather than tune."
        )

    if totals.get("error_cases"):
        sentences.append(
            f"Note: <strong>{totals['error_cases']}</strong> case(s) errored "
            "during the run; treat the per-criterion rates as conditional on "
            "the cases that completed."
        )

    return f'<div class="verdict-block verdict-{v}"><p>' + " ".join(sentences) + "</p></div>"


# ---------------------------------------------------------------------------
# Document wrapper
# ---------------------------------------------------------------------------

def _wrap_document(title_safe: str, body: str) -> str:
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en"><head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{title_safe} &mdash; Feature Summary</title>\n"
        "<style>\n" + CSS + "\n</style>\n"
        "</head>\n<body>\n" + body + "\n</body>\n</html>\n"
    )


if __name__ == "__main__":
    sys.exit(main())
