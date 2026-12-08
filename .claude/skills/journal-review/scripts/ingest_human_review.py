#!/usr/bin/env python3
"""
Human Review Intake (Phase 3f) — converts human-supplied review feedback into
the canonical journal-review flag schema, so journal-revise can consume both
machine and human flags uniformly.

Why this exists:
  Step 3 originally produced flags from two automated paths only — `hard_checks.py`
  (Phase 3a) and the LLM's semantic review (Phases 3b/3c). When the human author,
  PI, co-author, or peer reviewer hands you written feedback, Step 4 (revise)
  has no way to consume it without either (a) the human re-typing each comment
  into the LLM's review, or (b) revise having a separate code path. Both are
  fragile. This script gives the human path a first-class, canonical output.

Three accepted input formats (LLM-orchestrated):
  A. JSON array — pre-structured, most reliable
  B. Markdown sections — common for PI feedback emails
  C. Free text — best-effort regex parsing; emits `_needs_resolution` markers
     for the calling LLM agent to fill in

The script's job is to do everything that's deterministic (parsing, line-number
resolution from quotes, signature stamping, schema enforcement) and emit
clearly-marked partial flags for fields that still need LLM judgment. The
calling skill (journal-review) then resolves those markers and writes the
final flags JSON.

Usage:
    python ingest_human_review.py \\
        --draft-dir <path_to_step2_draft_vN> \\
        --input <path_to_human_review_input.md|.json|.txt> \\
        --reviewer-name "Prof. Chen" \\
        --reviewer-role advisor \\
        --output <session_path>/step3_review_r{N}_human.json

Output schema matches the flag schema produced by `hard_checks.py`, with
`origin: "human"` and an additional `human_metadata` block.
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------------------------
# Section / file inference
# ---------------------------------------------------------------------------

SECTION_FILES = {
    "abstract": "00_abstract.tex",
    "introduction": "01_introduction.tex",
    "intro": "01_introduction.tex",
    "related work": "02_related_work.tex",
    "related_work": "02_related_work.tex",
    "rw": "02_related_work.tex",
    "methods": "03_methods.tex",
    "method": "03_methods.tex",
    "methodology": "03_methods.tex",
    "results": "04_results.tex",
    "result": "04_results.tex",
    "discussion": "05_discussion.tex",
    "conclusion": "06_conclusion.tex",
    "conclusions": "06_conclusion.tex",
}


def infer_file_from_text(label: str) -> str | None:
    """Map a free-form label like '04_results.tex', 'Results', '§4.2' to a filename."""
    if not label:
        return None
    label = label.strip().strip("`'\"")
    # Direct .tex filename
    if label.endswith(".tex"):
        return label
    # Section heading like "§4.2" / "Section 4" / "4.2" → use leading digit
    m = re.match(r"^[\u00a7]?\s*(\d+)(?:\.\d+)?", label)
    if m:
        digit = int(m.group(1))
        digit_to_file = {
            0: "00_abstract.tex",
            1: "01_introduction.tex",
            2: "02_related_work.tex",
            3: "03_methods.tex",
            4: "04_results.tex",
            5: "05_discussion.tex",
            6: "06_conclusion.tex",
        }
        if digit in digit_to_file:
            return digit_to_file[digit]
    # Section name keyword
    key = label.lower().strip()
    if key in SECTION_FILES:
        return SECTION_FILES[key]
    for k, v in SECTION_FILES.items():
        if k in key:
            return v
    return None


# ---------------------------------------------------------------------------
# Quote → line resolution
# ---------------------------------------------------------------------------

def find_line_for_quote(tex_text: str, quote: str) -> int | None:
    """Find the 1-indexed line number where `quote` first appears in `tex_text`.
    Returns None if quote not found. Tries normalized whitespace match if exact fails."""
    if not quote or not tex_text:
        return None
    lines = tex_text.split("\n")
    for i, line in enumerate(lines, 1):
        if quote in line:
            return i
    # Whitespace-normalized retry
    norm_q = re.sub(r"\s+", " ", quote).strip()
    if not norm_q:
        return None
    for i, line in enumerate(lines, 1):
        if norm_q in re.sub(r"\s+", " ", line):
            return i
    # Try matching first 6 words as a snippet
    snippet = " ".join(norm_q.split()[:6])
    if snippet and len(snippet) > 12:
        for i, line in enumerate(lines, 1):
            if snippet in re.sub(r"\s+", " ", line):
                return i
    return None


def quote_at_line(tex_text: str, line_no: int) -> str:
    if not line_no:
        return ""
    lines = tex_text.split("\n")
    if 1 <= line_no <= len(lines):
        return lines[line_no - 1].strip()
    return ""


# ---------------------------------------------------------------------------
# Severity / type inference (heuristic; LLM may override)
# ---------------------------------------------------------------------------

SEVERITY_KEYWORDS = {
    "critical": [
        "wrong", "incorrect", "fabricat", "hallucin", "false",
        "錯誤", "錯了", "不對", "不正確", "造假",
    ],
    "major": [
        "should", "must", "needs", "rewrite", "rephrase", "weak",
        "unclear", "confusing", "missing", "overclaim", "exaggerat",
        "重寫", "重述", "不清楚", "缺少", "過度",
    ],
    "minor": [
        "consider", "could", "might", "polish", "tighten", "trim",
        "cosmetic", "style", "wording", "typo",
        "考慮", "可以", "也許", "潤飾", "措辭", "錯字",
    ],
}


def infer_severity(text: str, default: str = "major") -> str:
    text_low = text.lower()
    for sev in ("critical", "major", "minor"):
        if any(kw in text_low for kw in SEVERITY_KEYWORDS[sev]):
            return sev
    return default


def infer_type(text: str) -> str:
    """Best-effort flag-type inference from the human comment text.
    Returns a HUMAN_* type that survives downstream triage even if specific
    type cannot be determined."""
    text_low = text.lower()
    if re.search(r"\b(rewrite|rephrase|reword|改寫|重寫|重述)\b", text_low):
        return "HUMAN_REWRITE_REQUEST"
    if re.search(r"\?$|\b(why|how come|不懂|為什麼|為何)\b", text_low):
        return "HUMAN_QUESTION"
    if re.search(r"\b(cite|citation|reference|引用|參考)\b", text_low):
        return "HUMAN_CITATION_FEEDBACK"
    if re.search(r"\b(number|value|p[\s\-]?value|數字|數值)\b", text_low):
        return "HUMAN_NUMBER_FEEDBACK"
    if re.search(r"\b(figure|fig\.?|table|圖|表)\b", text_low):
        return "HUMAN_VISUAL_FEEDBACK"
    if re.search(r"\b(overclaim|exaggerat|too strong|過度|太強)\b", text_low):
        return "HUMAN_OVERCLAIM"
    if re.search(r"\b(missing|缺|缺少|沒有)\b", text_low):
        return "HUMAN_MISSING_CONTENT"
    return "HUMAN_SUGGESTION"


# ---------------------------------------------------------------------------
# Signature (mirrors hard_checks._signature_for so the dismissal registry
# treats human and machine flags uniformly)
# ---------------------------------------------------------------------------

def signature_for(flag: dict) -> str:
    t = flag.get("type", "")
    loc_file = (flag.get("location") or {}).get("file", "")
    key = flag.get("signature_key")
    if not key:
        quote = flag.get("quote", "") or flag.get("instruction", "")
        key = quote[:80]
    payload = f"{t}|{loc_file}|{key}".strip()
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]
    return f"{t}:{digest}"


# ---------------------------------------------------------------------------
# Format A — JSON array
# ---------------------------------------------------------------------------

def parse_json_input(text: str) -> list[dict]:
    """Format A: pre-structured JSON array of partial flag dicts."""
    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("flags") or data.get("comments") or []
    if not isinstance(data, list):
        return []
    return data


# ---------------------------------------------------------------------------
# Format B — Markdown sections
# ---------------------------------------------------------------------------

def parse_markdown_input(text: str) -> list[dict]:
    """Format B: H2 = file scope, H3 = sub-location; body lines until next heading.
    Recognises also '- **Location:** §X.Y' bullets as inline sub-location markers."""
    flags: list[dict] = []
    lines = text.split("\n")
    current_file = None
    current_sublocation = None
    buffer: list[str] = []

    def flush():
        if not buffer:
            return
        body = "\n".join(buffer).strip()
        if not body:
            buffer.clear()
            return
        flags.append({
            "_raw_text": body,
            "_inferred_file": current_file,
            "_inferred_sublocation": current_sublocation,
        })
        buffer.clear()

    for raw in lines:
        m_h2 = re.match(r"^##\s+(.+?)\s*$", raw)
        m_h3 = re.match(r"^###\s+(.+?)\s*$", raw)
        m_bullet_loc = re.match(
            r"^\s*[-*]\s+\*\*(?:Location|位置|Section)\s*[:：]\s*\*\*\s*(.+?)\s*$",
            raw, re.IGNORECASE,
        )
        if m_h2:
            flush()
            inferred = infer_file_from_text(m_h2.group(1))
            if inferred:
                current_file = inferred
                current_sublocation = None
            else:
                current_sublocation = m_h2.group(1).strip()
            continue
        if m_h3:
            flush()
            current_sublocation = m_h3.group(1).strip()
            continue
        if m_bullet_loc:
            current_sublocation = m_bullet_loc.group(1).strip()
            continue
        buffer.append(raw)
    flush()
    return flags


# ---------------------------------------------------------------------------
# Format C — Free text (best-effort, returns _needs_resolution markers)
# ---------------------------------------------------------------------------

LEADING_LOC_RE = re.compile(
    r"^\s*(?:"
    r"(?P<file>\d{2}_\w+\.tex)"
    r"|p\.?\s*(?P<page>\d+)"
    r"|Fig(?:ure)?\.?\s*(?P<fig>\d+)"
    r"|Tab(?:le)?\.?\s*(?P<tab>\d+)"
    r"|[\u00a7](?P<sec>\d+(?:\.\d+)?)"
    r"|Section\s+(?P<sec2>\d+(?:\.\d+)?)"
    r"|(?P<keyword>Introduction|Methods|Results|Discussion|Conclusion|Abstract|Related Work)"
    r")\s*[:：]?\s*(?P<rest>.*)$",
    re.IGNORECASE,
)


def parse_freetext_input(text: str) -> list[dict]:
    flags: list[dict] = []
    paragraphs = re.split(r"\n\s*\n", text.strip())
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        first_line = para.split("\n", 1)[0]
        m = LEADING_LOC_RE.match(first_line)
        inferred_file = None
        inferred_sublocation = None
        body = para
        if m:
            if m.group("file"):
                inferred_file = m.group("file")
            elif m.group("sec") or m.group("sec2"):
                sec = m.group("sec") or m.group("sec2")
                inferred_file = infer_file_from_text(sec)
                inferred_sublocation = f"§{sec}"
            elif m.group("keyword"):
                inferred_file = infer_file_from_text(m.group("keyword"))
            elif m.group("fig"):
                inferred_sublocation = f"Fig {m.group('fig')}"
            elif m.group("tab"):
                inferred_sublocation = f"Table {m.group('tab')}"
            elif m.group("page"):
                inferred_sublocation = f"p.{m.group('page')}"
            rest = m.group("rest").strip()
            if rest:
                if "\n" in para:
                    body = rest + "\n" + para.split("\n", 1)[1]
                else:
                    body = rest
        flags.append({
            "_raw_text": body,
            "_inferred_file": inferred_file,
            "_inferred_sublocation": inferred_sublocation,
            "_needs_resolution": inferred_file is None,
        })
    return flags


# ---------------------------------------------------------------------------
# Pipeline: partial → canonical flag
# ---------------------------------------------------------------------------

def canonicalize(
    raw_flag: dict,
    tex_files: dict[str, str],
    reviewer_name: str,
    reviewer_role: str,
    default_severity: str,
    flag_idx: int,
) -> dict:
    """Promote a partial flag to canonical schema. Mark _needs_resolution
    when the LLM agent must finalize an ambiguous field."""
    needs_resolution: list[str] = []

    file_name = raw_flag.get("file") or raw_flag.get("_inferred_file")
    if not file_name:
        needs_resolution.append("location.file")
        file_name = "UNKNOWN"
    elif file_name not in tex_files and file_name != "UNKNOWN":
        needs_resolution.append("location.file (file does not exist in draft dir)")

    body = (raw_flag.get("_raw_text") or raw_flag.get("text") or raw_flag.get("comment") or "").strip()
    sublocation = raw_flag.get("_inferred_sublocation") or raw_flag.get("section") or ""

    quote = (raw_flag.get("quote") or "").strip()
    line_no = raw_flag.get("line")
    if file_name in tex_files:
        if line_no and not quote:
            quote = quote_at_line(tex_files[file_name], int(line_no))
        elif quote and not line_no:
            line_no = find_line_for_quote(tex_files[file_name], quote)
    if not quote and not line_no:
        needs_resolution.append("location.line and quote")

    flag_type = raw_flag.get("type") or infer_type(body)

    severity = raw_flag.get("severity") or infer_severity(body, default=default_severity)
    if severity not in ("critical", "major", "minor"):
        severity = default_severity

    instruction = (
        raw_flag.get("instruction")
        or raw_flag.get("fix")
        or body
    ).strip()
    if not instruction:
        needs_resolution.append("instruction (human comment is empty)")
        instruction = "Resolve based on reviewer comment"

    evidence_expected = raw_flag.get("evidence_expected", "")
    if not evidence_expected:
        m = re.search(
            r"\b(?:should be|expected|actual(?:ly)?\s+is|實際上|應該是)\s+([^\.\n;]+)",
            body, re.IGNORECASE,
        )
        if m:
            evidence_expected = m.group(1).strip()
        else:
            evidence_expected = "Per reviewer comment (see instruction)"

    flag = {
        "id": f"H{flag_idx:03d}",
        "type": flag_type,
        "severity": severity,
        "origin": "human",
        "default_decision": "accept",
        "location": {
            "file": file_name,
            "section": sublocation,
            "line": int(line_no) if line_no else None,
        },
        "quote": quote,
        "evidence_expected": evidence_expected,
        "instruction": instruction,
        "source_file": "human_review_input",
        "human_metadata": {
            "reviewer_name": reviewer_name,
            "reviewer_role": reviewer_role,
            "raw_text": body,
            "intake_timestamp": datetime.now().isoformat(),
        },
    }
    if needs_resolution:
        flag["_needs_resolution"] = needs_resolution
    flag["signature"] = signature_for(flag)
    return flag


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def detect_format(text: str, hint: str) -> str:
    if hint and hint != "auto":
        return hint
    stripped = text.lstrip()
    if stripped.startswith("[") or stripped.startswith("{"):
        try:
            json.loads(text)
            return "json"
        except json.JSONDecodeError:
            pass
    if re.search(r"^##\s", text, re.MULTILINE):
        return "markdown"
    return "freetext"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft-dir", required=True, type=Path,
                        help="Path to step2_draft_vN/ (used to resolve quote ↔ line)")
    parser.add_argument("--input", required=True, type=Path,
                        help="Human review input file (.json | .md | .txt)")
    parser.add_argument("--output", required=True, type=Path,
                        help="Output JSON path (canonical flag schema)")
    parser.add_argument("--reviewer-name", default="(unspecified)",
                        help="Reviewer's name — written into human_metadata")
    parser.add_argument("--reviewer-role", default="self",
                        choices=["self", "advisor", "co_author", "peer_reviewer", "editor", "other"],
                        help="Reviewer's role for downstream weighting")
    parser.add_argument("--default-severity", default="major",
                        choices=["critical", "major", "minor"],
                        help="Severity used when not inferable from text")
    parser.add_argument("--format", default="auto",
                        choices=["auto", "json", "markdown", "freetext"],
                        help="Force a specific input format")
    parser.add_argument("--id-offset", type=int, default=0,
                        help="Start IDs at H{offset+1}; useful when merging into an existing review round")
    args = parser.parse_args()

    if not args.input.exists():
        print(f"ERROR: input file not found: {args.input}", file=sys.stderr)
        return 1
    if not args.draft_dir.exists():
        print(f"ERROR: draft dir not found: {args.draft_dir}", file=sys.stderr)
        return 1

    tex_files: dict[str, str] = {}
    for f in sorted(args.draft_dir.glob("*.tex")):
        tex_files[f.name] = f.read_text(encoding="utf-8")

    text = args.input.read_text(encoding="utf-8")
    fmt = detect_format(text, args.format)
    print(f"[ingest_human_review] detected format: {fmt}", file=sys.stderr)

    if fmt == "json":
        raw_flags = parse_json_input(text)
    elif fmt == "markdown":
        raw_flags = parse_markdown_input(text)
    else:
        raw_flags = parse_freetext_input(text)

    canonical: list[dict] = []
    needs_resolution_count = 0
    for i, raw in enumerate(raw_flags, start=args.id_offset + 1):
        flag = canonicalize(
            raw,
            tex_files=tex_files,
            reviewer_name=args.reviewer_name,
            reviewer_role=args.reviewer_role,
            default_severity=args.default_severity,
            flag_idx=i,
        )
        if "_needs_resolution" in flag:
            needs_resolution_count += 1
        canonical.append(flag)

    type_counts: dict[str, int] = {}
    for f in canonical:
        type_counts[f["type"]] = type_counts.get(f["type"], 0) + 1

    output = {
        "intake_type": "human_review",
        "timestamp": datetime.now().isoformat(),
        "input_file": str(args.input),
        "input_format_detected": fmt,
        "reviewer": {
            "name": args.reviewer_name,
            "role": args.reviewer_role,
        },
        "summary": {
            "total_flags": len(canonical),
            "needs_resolution": needs_resolution_count,
            "by_severity": {
                "critical": sum(1 for f in canonical if f["severity"] == "critical"),
                "major": sum(1 for f in canonical if f["severity"] == "major"),
                "minor": sum(1 for f in canonical if f["severity"] == "minor"),
            },
            "by_type": type_counts,
        },
        "flags": canonical,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[ingest_human_review] wrote {len(canonical)} flags to {args.output}", file=sys.stderr)
    if needs_resolution_count:
        print(
            f"[ingest_human_review] {needs_resolution_count} flag(s) need LLM resolution — "
            "see `_needs_resolution` field. The journal-review skill will resolve "
            "these before merging into step3_review_r{N}.json.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
