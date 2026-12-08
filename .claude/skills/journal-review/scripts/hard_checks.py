#!/usr/bin/env python3
"""
Automated Hard Checks for Journal Review (Phase 3a)

Performs five machine-verifiable checks on a LaTeX manuscript draft:
1. Citation completeness — \cite{} vs .bib entries
2. Figure/table references — \ref{} vs \label{}, orphan figures
3. Number consistency — text numbers vs analysis_summary / figure_captions
4. Symbol consistency — math symbols vs notation_glossary
5. Word count — per-section vs blueprint budget

Usage:
    python hard_checks.py \
        --draft-dir path/to/step2_draft_v1 \
        --bib-file path/to/references.bib \
        --preprocess-dir path/to/step1_preprocess \
        --blueprint path/to/step1_blueprint.md \
        --analysis-summary path/to/analysis_summary.md \
        --output path/to/hard_checks_output.json
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from collections import Counter
from datetime import datetime


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def read_tex_files(draft_dir: Path) -> dict[str, str]:
    """Read all .tex files from draft directory, keyed by filename."""
    result = {}
    for f in sorted(draft_dir.glob("*.tex")):
        result[f.name] = f.read_text(encoding="utf-8")
    return result


def extract_cite_keys(text: str) -> list[dict]:
    """Extract all \\cite{...} keys with approximate location info."""
    results = []
    lines = text.split("\n")
    for line_no, line in enumerate(lines, 1):
        for m in re.finditer(r"\\cite\{([^}]+)\}", line):
            keys = [k.strip() for k in m.group(1).split(",")]
            for key in keys:
                results.append({"key": key, "line": line_no, "context": line.strip()})
    return results


def parse_bib_keys(bib_path: Path) -> set[str]:
    """Extract all @type{key, entries from a .bib file."""
    if not bib_path.exists():
        return set()
    text = bib_path.read_text(encoding="utf-8")
    return set(re.findall(r"@\w+\{([^,]+),", text))


def extract_labels(text: str) -> list[dict]:
    """Extract all \\label{...} with location."""
    results = []
    lines = text.split("\n")
    for line_no, line in enumerate(lines, 1):
        for m in re.finditer(r"\\label\{([^}]+)\}", line):
            results.append({"label": m.group(1), "line": line_no})
    return results


def extract_refs(text: str) -> list[dict]:
    """Extract all \\ref{...} and \\autoref{...} with location."""
    results = []
    lines = text.split("\n")
    for line_no, line in enumerate(lines, 1):
        for m in re.finditer(r"\\(?:auto)?ref\{([^}]+)\}", line):
            results.append({"ref": m.group(1), "line": line_no, "context": line.strip()})
    return results


def extract_numbers_from_text(text: str) -> list[dict]:
    """Extract numeric values that look like metrics (accuracy, F1, p-value, etc.)."""
    results = []
    lines = text.split("\n")
    # Patterns for common scientific numbers
    patterns = [
        # Percentage: 85.3%, 0.853
        (r"(\d+\.\d+)\s*\\?%", "percentage"),
        # F1/accuracy/precision/recall with value
        (r"(?:F1|accuracy|precision|recall|AUC|AUROC)\s*(?:=|:|\s+of\s+)\s*(\d+\.?\d*)", "metric"),
        # p-value
        (r"p\s*[<=]\s*(\d+\.?\d*)", "p_value"),
        # N = number
        (r"[Nn]\s*=\s*(\d+)", "sample_size"),
        # Generic decimal that could be a metric (0.xx pattern)
        (r"(?<!\d)0\.\d{2,4}(?!\d)", "decimal_metric"),
    ]
    for line_no, line in enumerate(lines, 1):
        # Skip comments
        if line.strip().startswith("%"):
            continue
        for pattern, num_type in patterns:
            for m in re.finditer(pattern, line, re.IGNORECASE):
                results.append({
                    "value": m.group(0),
                    "type": num_type,
                    "line": line_no,
                    "context": line.strip(),
                })
    return results


def extract_math_symbols(text: str) -> list[dict]:
    """Extract math-mode symbols from LaTeX text."""
    results = []
    lines = text.split("\n")
    # Match inline math $...$ and display math \[...\] and equation environments
    math_pattern = re.compile(
        r"\$([^$]+)\$"
        r"|\\begin\{(?:equation|align|gather)\*?\}(.*?)\\end\{(?:equation|align|gather)\*?\}",
        re.DOTALL,
    )
    for line_no, line in enumerate(lines, 1):
        if line.strip().startswith("%"):
            continue
        for m in math_pattern.finditer(line):
            math_content = m.group(1) or m.group(2) or ""
            # Extract individual symbols (Greek letters, operators, etc.)
            symbols = re.findall(
                r"\\(?:alpha|beta|gamma|delta|epsilon|zeta|eta|theta|iota|kappa|lambda|mu|nu|xi|pi|rho|sigma|tau|upsilon|phi|chi|psi|omega|"
                r"Alpha|Beta|Gamma|Delta|Epsilon|Zeta|Eta|Theta|Iota|Kappa|Lambda|Mu|Nu|Xi|Pi|Rho|Sigma|Tau|Upsilon|Phi|Chi|Psi|Omega|"
                r"mathbf|mathcal|mathbb|hat|tilde|bar|vec)\{?[a-zA-Z]?\}?",
                math_content,
            )
            for sym in symbols:
                results.append({
                    "symbol": sym,
                    "line": line_no,
                    "context": line.strip(),
                    "math_context": math_content.strip(),
                })
    return results


def count_words_tex(text: str) -> int:
    """Count words in LaTeX text, stripping commands and math."""
    # Remove comments
    text = re.sub(r"(?<!\\)%.*$", "", text, flags=re.MULTILINE)
    # Remove math environments
    text = re.sub(r"\$[^$]+\$", " MATH ", text)
    text = re.sub(r"\\begin\{(?:equation|align|gather)\*?\}.*?\\end\{(?:equation|align|gather)\*?\}", " MATH ", text, flags=re.DOTALL)
    # Remove LaTeX commands but keep their text arguments
    text = re.sub(r"\\(?:cite|ref|autoref|label|eqref)\{[^}]*\}", "", text)
    text = re.sub(r"\\(?:textbf|textit|emph|underline|section|subsection|subsubsection)\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\[a-zA-Z]+(?:\{[^}]*\})?", "", text)
    # Remove braces, special chars
    text = re.sub(r"[{}\\~&]", " ", text)
    # Count remaining words
    words = text.split()
    return len(words)


def parse_word_budgets(blueprint_path: Path) -> dict[str, int]:
    """Extract per-section word budgets from blueprint markdown."""
    if not blueprint_path.exists():
        return {}
    text = blueprint_path.read_text(encoding="utf-8")
    budgets = {}
    # Look for word_budget patterns in various formats
    # Pattern 1: "word_budget": 800 (JSON-like)
    section_pattern = re.compile(
        r'"(introduction|methods|results|discussion|related_work|conclusion|abstract)".*?"word_budget"\s*:\s*(\d+)',
        re.DOTALL | re.IGNORECASE,
    )
    for m in section_pattern.finditer(text):
        budgets[m.group(1).lower()] = int(m.group(2))
    # Pattern 2: markdown table or list with section: N words
    budget_pattern = re.compile(
        r"(introduction|methods|results|discussion|related.?work|conclusion|abstract)\s*[:|]\s*~?(\d+)\s*(?:words?)?",
        re.IGNORECASE,
    )
    for m in budget_pattern.finditer(text):
        section = m.group(1).lower().replace(" ", "_").replace("-", "_")
        if section not in budgets:
            budgets[section] = int(m.group(2))
    return budgets


def parse_figure_catalog(preprocess_dir: Path) -> set[str]:
    """Extract figure identifiers from figure_captions.md."""
    cap_file = preprocess_dir / "figure_captions.md"
    if not cap_file.exists():
        return set()
    text = cap_file.read_text(encoding="utf-8")
    # Match "Fig N", "Figure N", "fig:something"
    figs = set()
    for m in re.finditer(r"(?:Fig(?:ure)?\.?\s*(\d+))|(?:fig:(\w+))", text, re.IGNORECASE):
        figs.add(m.group(1) or m.group(2))
    return figs


def parse_numbers_from_source(
    analysis_path: Path,
    preprocess_dir: Path,
    extra_paths: list[Path] | None = None,
) -> set[str]:
    """Extract ground-truth numbers from every plausible source.

    Why the wide net: the old pool (analysis_summary + figure_captions +
    table_captions only) missed numbers that live in YAML configs
    (batch_size, learning_rate, num_heads, …) and in other preprocess
    docs such as notation_glossary.md. A narrow pool was the root
    cause of many NUMBER_MISMATCH false positives.
    """
    numbers: set[str] = set()
    files_to_check: list[Path] = []

    if analysis_path and analysis_path.exists():
        files_to_check.append(analysis_path)

    if preprocess_dir and preprocess_dir.exists():
        for pattern in ("*.md", "*.yaml", "*.yml", "*.json"):
            files_to_check.extend(sorted(preprocess_dir.rglob(pattern)))

    if extra_paths:
        for p in extra_paths:
            if not p.exists():
                continue
            if p.is_dir():
                for pattern in ("*.md", "*.yaml", "*.yml", "*.json"):
                    files_to_check.extend(sorted(p.rglob(pattern)))
            else:
                files_to_check.append(p)

    seen: set[Path] = set()
    for f in files_to_check:
        f = f.resolve()
        if f in seen:
            continue
        seen.add(f)
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        # Decimal numbers
        for m in re.finditer(r"\d+\.\d+", text):
            numbers.add(m.group(0))
        # N=… / n=…
        for m in re.finditer(r"(?:N|n)\s*=\s*(\d+)", text):
            numbers.add(m.group(1))
        # Integers declared in YAML / JSON configs (key: 123) — we
        # want these so batch_size, epochs, num_heads, etc. are
        # recognised as "source numbers"
        for m in re.finditer(r"^\s*[\w.\-]+\s*[:=]\s*(\d+)\b", text, flags=re.MULTILINE):
            numbers.add(m.group(1))
    return numbers


# ---------------------------------------------------------------------------
# Dismissal registry (mirrors journal-finalize). A session-level allowlist
# of flags the human has already inspected and waived. Stops the review
# step from re-raising the same false positives every round.
# ---------------------------------------------------------------------------

def _signature_for(flag: dict) -> str:
    t = flag.get("type", "")
    loc_file = (flag.get("location") or {}).get("file", "")
    key = flag.get("signature_key")
    if not key:
        quote = flag.get("quote", "")
        if t in ("NUMBER_MISMATCH", "NUMBER_NOT_IN_SOURCE"):
            m = re.search(r"(\d+(?:\.\d+)?)", quote)
            key = m.group(1) if m else quote
        elif t in ("MISSING_CITATION", "ORPHAN_BIB_ENTRY"):
            m = re.search(r"'([^']+)'|\b([A-Za-z][\w:+\-]+)\b", quote)
            key = (m.group(1) or m.group(2)) if m else quote
        else:
            key = quote
    payload = f"{t}|{loc_file}|{key}".strip()
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]
    return f"{t}:{digest}"


def load_dismissal_registry(path: Path) -> list[dict]:
    if not path or not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    return data.get("dismissals", []) if isinstance(data, dict) else []


def apply_dismissal_registry(flags: list[dict], dismissals: list[dict]) -> tuple[list[dict], list[dict]]:
    if not dismissals:
        return flags, []
    index: dict[tuple[str, str, str], dict] = {}
    for d in dismissals:
        t = d.get("type", "")
        loc_file = d.get("location_file", "")
        key = d.get("signature_key") or d.get("signature", "")
        index[(t, loc_file, key)] = d
        if d.get("signature"):
            index[(t, loc_file, d["signature"])] = d
    kept: list[dict] = []
    dropped: list[dict] = []
    for f in flags:
        t = f.get("type", "")
        loc_file = (f.get("location") or {}).get("file", "")
        sig = f.get("signature", "")
        key_m = re.search(r"(\d+(?:\.\d+)?)", f.get("quote", "")) if t.startswith("NUMBER") else None
        salient = key_m.group(1) if key_m else f.get("quote", "")
        matched = index.get((t, loc_file, sig)) or index.get((t, loc_file, salient))
        if matched:
            f = dict(f)
            f["dismissed"] = True
            f["dismissal_rationale"] = matched.get("rationale", "")
            f["dismissed_by"] = matched.get("dismissed_by", "user")
            dropped.append(f)
        else:
            kept.append(f)
    return kept, dropped


def _stamp_signature(flag: dict) -> dict:
    """Attach a stable signature to a flag dict — callers can do this
    in-place before registry matching."""
    flag["signature"] = _signature_for(flag)
    return flag


def _stamp_origin(flag: dict, origin: str = "automated_hard_check") -> dict:
    """Attach an origin discriminator. Downstream (journal-revise CP2 triage)
    uses this to group flags by source: 'automated_hard_check' (this script),
    'ai_semantic_review' (Phase 3b/3c LLM review), 'human' (Phase 3f intake)."""
    flag.setdefault("origin", origin)
    return flag


_SOURCE_HASH_CACHE: dict[str, str] = {}


def _hash_file(path: Path) -> str | None:
    """Return a 12-char SHA256 prefix of the file contents, or None if missing.
    Cached per absolute path so repeated stamping is cheap."""
    try:
        key = str(path.resolve())
    except OSError:
        return None
    cached = _SOURCE_HASH_CACHE.get(key)
    if cached is not None:
        return cached or None
    try:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    except (OSError, FileNotFoundError):
        _SOURCE_HASH_CACHE[key] = ""
        return None
    _SOURCE_HASH_CACHE[key] = digest
    return digest


def _resolve_source_path(flag: dict, search_roots: list[Path]) -> Path | None:
    """Resolve flag['source_file'] against the provided search roots.
    Accepts absolute paths, relative-to-root paths, and bare filenames."""
    src = flag.get("source_file")
    if not src:
        return None
    p = Path(src)
    if p.is_absolute() and p.exists():
        return p
    for root in search_roots:
        if not root:
            continue
        candidate = root / src
        if candidate.exists():
            return candidate
        # Fallback: bare filename anywhere under root
        if "/" not in src and "\\" not in src:
            for hit in root.rglob(p.name):
                return hit
    return None


def _stamp_source_hash(flag: dict, search_roots: list[Path]) -> dict:
    """Attach a source_hash so revise can detect ground-truth drift between
    review and revise time. If the underlying source_file changed (e.g., the
    user updated analysis_summary.md after CP2), revise should re-verify the
    flag rather than blindly applying the original instruction."""
    resolved = _resolve_source_path(flag, search_roots)
    if resolved is not None:
        h = _hash_file(resolved)
        if h:
            flag["source_hash"] = h
            flag["source_resolved_path"] = str(resolved)
    return flag


def parse_notation_glossary(preprocess_dir: Path) -> dict[str, str]:
    """Parse notation_glossary.md into symbol -> meaning mapping."""
    glossary_file = preprocess_dir / "notation_glossary.md"
    if not glossary_file.exists():
        return {}
    text = glossary_file.read_text(encoding="utf-8")
    glossary = {}
    # Parse markdown table rows: | symbol | meaning | ...
    for m in re.finditer(r"\|\s*`?\\?([^|`]+)`?\s*\|\s*([^|]+)\|", text):
        symbol = m.group(1).strip()
        meaning = m.group(2).strip()
        if symbol.lower() not in ("symbol", "---", ""):
            glossary[symbol] = meaning
    return glossary


# ---------------------------------------------------------------------------
# Section name mapping
# ---------------------------------------------------------------------------

SECTION_MAP = {
    "01_introduction.tex": "introduction",
    "02_related_work.tex": "related_work",
    "03_methods.tex": "methods",
    "04_results.tex": "results",
    "05_discussion.tex": "discussion",
    "06_conclusion.tex": "conclusion",
    "00_abstract.tex": "abstract",
}


# ---------------------------------------------------------------------------
# Check runners
# ---------------------------------------------------------------------------

def check_citations(tex_files: dict[str, str], bib_keys: set[str]) -> list[dict]:
    """Check 1: Citation completeness."""
    flags = []
    cited_keys = set()
    flag_id = 0

    for fname, content in tex_files.items():
        cites = extract_cite_keys(content)
        for cite in cites:
            cited_keys.add(cite["key"])
            if cite["key"] not in bib_keys:
                flag_id += 1
                flags.append({
                    "id": f"HC-CIT-{flag_id:03d}",
                    "type": "MISSING_CITATION",
                    "severity": "major",
                    "location": {
                        "file": fname,
                        "line": cite["line"],
                    },
                    "quote": cite["context"],
                    "evidence_expected": f"No entry for '{cite['key']}' in references.bib",
                    "instruction": f"Add bib entry for '{cite['key']}' or correct the citation key.",
                    "source_file": "references.bib",
                })

    # Check for orphan bib entries (in bib but never cited)
    orphans = bib_keys - cited_keys
    for key in sorted(orphans):
        flag_id += 1
        flags.append({
            "id": f"HC-CIT-{flag_id:03d}",
            "type": "ORPHAN_BIB_ENTRY",
            "severity": "minor",
            "location": {"file": "references.bib"},
            "quote": "",
            "evidence_expected": f"Bib entry '{key}' is never \\cite'd in the manuscript",
            "instruction": f"Either cite '{key}' or remove it from references.bib.",
            "source_file": "references.bib",
        })

    return flags


def check_figure_table_refs(
    tex_files: dict[str, str], figure_catalog: set[str]
) -> list[dict]:
    """Check 2: Figure/table reference integrity."""
    flags = []
    flag_id = 0

    all_labels = {}  # label -> file
    all_refs = []    # (ref, file, line, context)

    for fname, content in tex_files.items():
        for lab in extract_labels(content):
            all_labels[lab["label"]] = fname
        for ref in extract_refs(content):
            all_refs.append((ref["ref"], fname, ref["line"], ref["context"]))

    # Check: every \ref has a \label
    for ref, fname, line, context in all_refs:
        if ref not in all_labels:
            flag_id += 1
            flags.append({
                "id": f"HC-REF-{flag_id:03d}",
                "type": "BROKEN_REF",
                "severity": "major",
                "location": {"file": fname, "line": line},
                "quote": context,
                "evidence_expected": f"No \\label{{{ref}}} found in any .tex file",
                "instruction": f"Add \\label{{{ref}}} to the corresponding figure/table/equation, or fix the \\ref key.",
                "source_file": fname,
            })

    # Check: every figure in catalog is referenced
    referenced_figs = set()
    for ref, *_ in all_refs:
        if ref.startswith("fig:"):
            referenced_figs.add(ref.replace("fig:", ""))
        # Also catch numeric refs that match figure numbers
        m = re.match(r"fig:?(\d+)", ref)
        if m:
            referenced_figs.add(m.group(1))

    for fig_id in figure_catalog:
        if fig_id not in referenced_figs:
            # Also check if referenced by number in text
            found = False
            for fname, content in tex_files.items():
                if re.search(rf"\\ref\{{fig:{fig_id}\}}", content):
                    found = True
                    break
            if not found:
                flag_id += 1
                flags.append({
                    "id": f"HC-REF-{flag_id:03d}",
                    "type": "ORPHAN_FIGURE",
                    "severity": "major",
                    "location": {"file": "figure_catalog"},
                    "quote": "",
                    "evidence_expected": f"Figure {fig_id} from catalog is never referenced in the manuscript",
                    "instruction": f"Add a \\ref{{fig:{fig_id}}} reference where this figure is discussed, or remove it from the figure catalog if unused.",
                    "source_file": "figure_captions.md",
                })

    return flags


def check_numbers(
    tex_files: dict[str, str],
    source_numbers: set[str],
) -> list[dict]:
    """Check 3: Number consistency (text vs source data)."""
    flags = []
    flag_id = 0

    # Only check Results and Discussion sections for number accuracy
    sections_to_check = ["04_results.tex", "05_discussion.tex", "00_abstract.tex"]

    for fname in sections_to_check:
        if fname not in tex_files:
            continue
        content = tex_files[fname]
        text_numbers = extract_numbers_from_text(content)
        for num_info in text_numbers:
            # Extract the core numeric value
            value_match = re.search(r"(\d+\.?\d*)", num_info["value"])
            if not value_match:
                continue
            value = value_match.group(1)
            # Check if this number exists in source data
            if value not in source_numbers and num_info["type"] in ("metric", "percentage", "decimal_metric"):
                flag_id += 1
                flags.append(_stamp_signature({
                    "id": f"HC-NUM-{flag_id:03d}",
                    "type": "NUMBER_MISMATCH",
                    # Major, not critical: a missing number in the source
                    # pool is a strong hint but not proof of error — too
                    # many false positives come from correctly-derived
                    # values (ratios, percentages) or numbers living in
                    # YAML configs. Humans stay in the loop at CP2 and
                    # can dismiss via registry.
                    "severity": "major",
                    "location": {"file": fname, "line": num_info["line"]},
                    "quote": num_info["context"],
                    "evidence_expected": f"Value '{value}' not found in analysis_summary / figure_captions / table_captions / YAML configs. Verify this number against source data.",
                    "instruction": f"Cross-check '{value}' with the original data source. If incorrect, replace with the correct value; if correct, dismiss this flag with a rationale.",
                    "source_file": "analysis_summary.md / figure_captions.md / configs",
                    "signature_key": value,
                }))

    return flags


def check_symbols(
    tex_files: dict[str, str],
    notation_glossary: dict[str, str],
) -> list[dict]:
    """Check 4: Symbol consistency with notation glossary."""
    flags = []
    flag_id = 0

    if not notation_glossary:
        return flags

    # Collect all symbols and their contexts across sections
    symbol_usage: dict[str, list[dict]] = {}
    for fname, content in tex_files.items():
        symbols = extract_math_symbols(content)
        for sym_info in symbols:
            sym = sym_info["symbol"]
            if sym not in symbol_usage:
                symbol_usage[sym] = []
            symbol_usage[sym].append({
                "file": fname,
                "line": sym_info["line"],
                "context": sym_info["context"],
                "math_context": sym_info["math_context"],
            })

    # Check for symbols used with potentially different meanings across sections
    for sym, usages in symbol_usage.items():
        files_used = set(u["file"] for u in usages)
        if len(files_used) > 1:
            # Check if symbol is defined in glossary
            if sym not in notation_glossary:
                flag_id += 1
                flags.append({
                    "id": f"HC-SYM-{flag_id:03d}",
                    "type": "SYMBOL_CONFLICT",
                    "severity": "minor",
                    "location": {"file": list(files_used)[0]},
                    "quote": usages[0]["context"],
                    "evidence_expected": f"Symbol '{sym}' used across {', '.join(sorted(files_used))} but not defined in notation_glossary.md",
                    "instruction": f"Add '{sym}' to notation_glossary.md with its canonical meaning, or verify consistent usage.",
                    "source_file": "notation_glossary.md",
                })

    return flags


def check_word_count(
    tex_files: dict[str, str],
    word_budgets: dict[str, int],
) -> list[dict]:
    """Check 5: Per-section word count vs budget."""
    flags = []
    flag_id = 0

    for fname, content in tex_files.items():
        section_name = SECTION_MAP.get(fname)
        if section_name and section_name in word_budgets:
            actual = count_words_tex(content)
            budget = word_budgets[section_name]
            ratio = actual / budget if budget > 0 else 0

            if ratio > 1.15:  # >15% over budget
                severity = "major" if ratio > 1.3 else "minor"
                flag_id += 1
                flags.append({
                    "id": f"HC-WC-{flag_id:03d}",
                    "type": "OVER_BUDGET",
                    "severity": severity,
                    "location": {"file": fname},
                    "quote": f"Section '{section_name}': {actual} words (budget: {budget}, {ratio:.0%} of budget)",
                    "evidence_expected": f"Word budget from blueprint: {budget} words",
                    "instruction": f"Reduce '{section_name}' by ~{actual - budget} words. Consider cutting redundant paragraphs or tightening prose.",
                    "source_file": "step1_blueprint.md",
                })
            elif ratio < 0.7 and budget > 100:  # <70% of budget (ignore small sections)
                flag_id += 1
                flags.append({
                    "id": f"HC-WC-{flag_id:03d}",
                    "type": "UNDER_BUDGET",
                    "severity": "minor",
                    "location": {"file": fname},
                    "quote": f"Section '{section_name}': {actual} words (budget: {budget}, {ratio:.0%} of budget)",
                    "evidence_expected": f"Word budget from blueprint: {budget} words",
                    "instruction": f"Section '{section_name}' is significantly under budget. Consider whether important content is missing or the budget needs adjustment.",
                    "source_file": "step1_blueprint.md",
                })

    return flags


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Automated hard checks for journal review")
    parser.add_argument("--draft-dir", required=True, help="Path to step2_draft_vN/")
    parser.add_argument("--bib-file", default="", help="Path to references.bib")
    parser.add_argument("--preprocess-dir", default="", help="Path to step1_preprocess/")
    parser.add_argument("--blueprint", default="", help="Path to step1_blueprint.md")
    parser.add_argument("--analysis-summary", default="", help="Path to analysis_summary.md")
    parser.add_argument("--output", required=True, help="Output JSON path")
    parser.add_argument(
        "--dismissal-registry", default="",
        help="Optional path to _dismissal_registry.json. Flags matching a "
             "registered dismissal are silenced (reported under dismissed_flags, "
             "not counted in the active flag totals).",
    )
    parser.add_argument(
        "--extra-source-paths", default="",
        help="Comma-separated list of additional files/directories scanned for "
             "ground-truth numbers (e.g., 4_Experiments/configs).",
    )
    args = parser.parse_args()

    draft_dir = Path(args.draft_dir)
    if not draft_dir.exists():
        print(f"ERROR: Draft directory not found: {draft_dir}", file=sys.stderr)
        sys.exit(1)

    # Read inputs
    tex_files = read_tex_files(draft_dir)
    if not tex_files:
        print(f"ERROR: No .tex files found in {draft_dir}", file=sys.stderr)
        sys.exit(1)

    bib_keys = parse_bib_keys(Path(args.bib_file)) if args.bib_file else set()
    preprocess_dir = Path(args.preprocess_dir) if args.preprocess_dir else Path(".")
    blueprint_path = Path(args.blueprint) if args.blueprint else Path("nonexistent")
    analysis_path = Path(args.analysis_summary) if args.analysis_summary else None

    # Parse supporting data
    extra_paths = [Path(x.strip()) for x in args.extra_source_paths.split(",") if x.strip()]
    figure_catalog = parse_figure_catalog(preprocess_dir) if preprocess_dir.exists() else set()
    source_numbers = parse_numbers_from_source(
        analysis_path, preprocess_dir, extra_paths=extra_paths
    ) if (preprocess_dir.exists() or analysis_path or extra_paths) else set()
    notation_glossary = parse_notation_glossary(preprocess_dir) if preprocess_dir.exists() else {}
    word_budgets = parse_word_budgets(blueprint_path)
    dismissals = load_dismissal_registry(
        Path(args.dismissal_registry) if args.dismissal_registry else None
    )

    # Run all checks
    all_flags = []

    print("Running citation checks...", file=sys.stderr)
    all_flags.extend(check_citations(tex_files, bib_keys))

    print("Running figure/table reference checks...", file=sys.stderr)
    all_flags.extend(check_figure_table_refs(tex_files, figure_catalog))

    print("Running number consistency checks...", file=sys.stderr)
    all_flags.extend(check_numbers(tex_files, source_numbers))

    print("Running symbol consistency checks...", file=sys.stderr)
    all_flags.extend(check_symbols(tex_files, notation_glossary))

    print("Running word count checks...", file=sys.stderr)
    all_flags.extend(check_word_count(tex_files, word_budgets))

    # Stamp a stable signature on every flag that does not already have one
    # (check_numbers already stamps its NUMBER_MISMATCH flags). This lets
    # the dismissal registry and downstream tooling recognise flags across
    # re-runs. Also stamp origin so revise's CP2 triage can group flags
    # by source (auto / ai-semantic / human), and stamp source_hash so revise
    # can detect ground-truth drift between review and revise time.
    source_search_roots = [preprocess_dir, draft_dir]
    if analysis_path is not None:
        source_search_roots.append(analysis_path.parent)
    for ep in extra_paths:
        if ep.is_dir():
            source_search_roots.append(ep)
        elif ep.parent.exists():
            source_search_roots.append(ep.parent)
    for f in all_flags:
        if "signature" not in f:
            _stamp_signature(f)
        _stamp_origin(f, "automated_hard_check")
        _stamp_source_hash(f, source_search_roots)

    # Apply dismissal registry — silence previously-waived flags but keep
    # them in the output so the human can audit what was dropped.
    active_flags, dismissed_flags = apply_dismissal_registry(all_flags, dismissals)

    # Summary reflects active (non-dismissed) flags only
    severity_counts = Counter(f["severity"] for f in active_flags)
    type_counts = Counter(f["type"] for f in active_flags)

    # Per-section word counts (always include for reference)
    word_counts = {}
    for fname, content in tex_files.items():
        section = SECTION_MAP.get(fname, fname)
        word_counts[section] = count_words_tex(content)

    output = {
        "check_type": "automated_hard_checks",
        "timestamp": datetime.now().isoformat(),
        "draft_dir": str(draft_dir),
        "summary": {
            "total_flags": len(active_flags),
            "dismissed_count": len(dismissed_flags),
            "by_severity": dict(severity_counts),
            "by_type": dict(type_counts),
        },
        "word_counts": word_counts,
        "word_budgets": word_budgets,
        "flags": active_flags,
        "dismissed_flags": dismissed_flags,
    }

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\nHard checks complete: {len(active_flags)} active flags found", file=sys.stderr)
    print(f"  Critical: {severity_counts.get('critical', 0)}", file=sys.stderr)
    print(f"  Major: {severity_counts.get('major', 0)}", file=sys.stderr)
    print(f"  Minor: {severity_counts.get('minor', 0)}", file=sys.stderr)
    if dismissed_flags:
        print(f"  Dismissed (silenced by registry): {len(dismissed_flags)}", file=sys.stderr)
    print(f"Output: {output_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
