#!/usr/bin/env python3
"""
Phase 3a-Blueprint: Verify Step 2 honored Step 1 preprocess contracts.

While `validate_draft.py` (in journal-draft) checks these at draft time, the
review step re-verifies independently — Step 1 artifacts may have drifted, the
draft may have been hand-edited after validation, or the draft author may have
skipped validate_draft.py altogether. The review is the safety net.

Checks performed (each emits flags into the canonical journal-review schema):

  1. CONTRIBUTION_DRIFT — Intro contribution paragraph ≡ Conclusion ≡ blueprint §3
  2. LIMITATION_NOT_IN_REGISTER — Discussion §limitations only mentions §4 entries
  3. NEW_LIMITATION_INTRODUCED — Conclusion does not introduce a new limitation
  4. BASELINE_NAMING_INCONSISTENCY — every baseline uses canonical name from registry
  5. ORPHAN_CLAIM_ID — declared in claims_map.md but never referenced
  6. PHANTOM_CLAIM_ID — referenced in draft/state but not declared in claims_map.md
  7. ACRONYM_FIRST_USE_VIOLATION — first use matches glossary first_use_form

Each check is a no-op when its source artifact is absent, so the script is
safe to run on small papers that don't use every contract.

Usage:
    python check_blueprint_consumption.py \\
        --draft-dir <path_to_step2_draft_vN> \\
        --blueprint <path_to_step1_blueprint.md> \\
        --preprocess-dir <path_to_step1_preprocess> \\
        --sliding-state <path_to_step2_draft_vN/_sliding_window_state.json> \\
        --output <session_path>/blueprint_consumption_output.json
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

SECTION_FILES = {
    "introduction": "01_introduction.tex",
    "related_work": "02_related_work.tex",
    "methods": "03_methods.tex",
    "results": "04_results.tex",
    "discussion": "05_discussion.tex",
    "conclusion": "06_conclusion.tex",
    "abstract": "00_abstract.tex",
}

STOP_WORDS = {
    "the", "and", "for", "with", "from", "into", "via", "our", "new",
    "based", "this", "that", "these", "those", "are", "but", "not",
}


def signature_for(flag: dict) -> str:
    t = flag.get("type", "")
    loc_file = (flag.get("location") or {}).get("file", "")
    key = flag.get("signature_key") or (flag.get("quote") or "")[:80]
    payload = f"{t}|{loc_file}|{key}".strip()
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]
    return f"{t}:{digest}"


_SOURCE_HASH_CACHE: dict[str, str] = {}


def _hash_file(path: Path) -> str | None:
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
        if "/" not in src and "\\" not in src:
            for hit in root.rglob(p.name):
                return hit
    return None


def stamp(flag: dict) -> dict:
    flag.setdefault("origin", "automated_hard_check")
    flag["signature"] = signature_for(flag)
    return flag


def stamp_source_hash(flag: dict, search_roots: list[Path]) -> dict:
    """Attach source_hash so revise can detect ground-truth drift between
    review and revise time. Call this once during main() post-processing
    rather than at flag construction time so each check function stays
    independent of path resolution concerns."""
    resolved = _resolve_source_path(flag, search_roots)
    if resolved is not None:
        h = _hash_file(resolved)
        if h:
            flag["source_hash"] = h
            flag["source_resolved_path"] = str(resolved)
    return flag


def read_tex_files(draft_dir: Path) -> dict[str, str]:
    return {
        f.name: f.read_text(encoding="utf-8")
        for f in sorted(draft_dir.glob("*.tex"))
    }


# ---------------------------------------------------------------------------
# Parsers — blueprint
# ---------------------------------------------------------------------------

def parse_blueprint_contributions(blueprint_path: Path) -> list[dict]:
    """Extract `### C1 — {label}` headings from blueprint §3 Contributions.

    Returns list of {id, label, en_text}. Empty list if §3 absent."""
    if not blueprint_path.exists():
        return []
    text = blueprint_path.read_text(encoding="utf-8")
    # Find §3 Contributions section
    m_section = re.search(
        r"^##\s+3\.\s+Contributions\s*$(.*?)(?=^##\s+\d+\.|\Z)",
        text, re.MULTILINE | re.DOTALL,
    )
    if not m_section:
        return []
    body = m_section.group(1)
    contributions = []
    for m in re.finditer(
        r"^###\s+(C\d+)\s*[—\-:]\s*(.+?)\s*$(.*?)(?=^###|\Z)",
        body, re.MULTILINE | re.DOTALL,
    ):
        cid = m.group(1)
        label = m.group(2).strip()
        body_text = m.group(3)
        # Pull EN line
        en_match = re.search(r"\*\*EN\.\*\*\s+(.+?)$", body_text, re.MULTILINE)
        en_text = en_match.group(1).strip() if en_match else ""
        contributions.append({"id": cid, "label": label, "en_text": en_text})
    return contributions


def parse_blueprint_limitations(blueprint_path: Path) -> list[dict]:
    """Extract `### L1 — {label}` headings from blueprint §4 Limitations Register."""
    if not blueprint_path.exists():
        return []
    text = blueprint_path.read_text(encoding="utf-8")
    m_section = re.search(
        r"^##\s+4\.\s+Limitations\s+Register\s*$(.*?)(?=^##\s+\d+\.|\Z)",
        text, re.MULTILINE | re.DOTALL,
    )
    if not m_section:
        return []
    body = m_section.group(1)
    limitations = []
    for m in re.finditer(
        r"^###\s+(L\d+)\s*[—\-:]\s*(.+?)\s*$(.*?)(?=^###|\Z)",
        body, re.MULTILINE | re.DOTALL,
    ):
        lid = m.group(1)
        label = m.group(2).strip()
        body_text = m.group(3)
        en_match = re.search(r"\*\*Statement\s+EN\.\*\*\s+(.+?)$", body_text, re.MULTILINE)
        en_text = en_match.group(1).strip() if en_match else ""
        limitations.append({"id": lid, "label": label, "en_text": en_text})
    return limitations


# ---------------------------------------------------------------------------
# Parsers — preprocess
# ---------------------------------------------------------------------------

def parse_claims_map(preprocess_dir: Path) -> set[str]:
    """Return set of declared Claim IDs (C1, C2, …) from claims_map.md."""
    p = preprocess_dir / "claims_map.md"
    if not p.exists():
        return set()
    text = p.read_text(encoding="utf-8")
    # Match Claim IDs in headings, table rows, list items
    return set(re.findall(r"\b(C\d+)\b", text))


def parse_baselines_registry(preprocess_dir: Path) -> list[dict]:
    """Parse baselines_registry.md table → list of {canonical_name, citation_key}."""
    p = preprocess_dir / "baselines_registry.md"
    if not p.exists():
        return []
    text = p.read_text(encoding="utf-8")
    baselines = []
    in_table = False
    header_cols = None
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            in_table = False
            header_cols = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header_cols is None:
            lower = [c.lower() for c in cells]
            if "canonical" in " ".join(lower) or "name" in lower:
                header_cols = lower
                in_table = True
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        if not in_table or len(cells) != len(header_cols):
            continue
        row = dict(zip(header_cols, cells))
        canonical = (
            row.get("canonical name")
            or row.get("canonical_name")
            or row.get("name")
            or ""
        ).strip().strip("`")
        cite = (row.get("citation key") or row.get("citation_key") or "").strip().strip("`")
        if canonical:
            baselines.append({"canonical_name": canonical, "citation_key": cite})
    return baselines


def parse_acronyms_glossary(preprocess_dir: Path) -> list[dict]:
    """Parse acronyms_glossary.md → list of {acronym, full_form, first_use_form, first_section}."""
    p = preprocess_dir / "acronyms_glossary.md"
    if not p.exists():
        return []
    text = p.read_text(encoding="utf-8")
    entries = []
    in_table = False
    header_cols = None
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            in_table = False
            header_cols = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header_cols is None:
            lower = [c.lower() for c in cells]
            if "acronym" in lower:
                header_cols = lower
                in_table = True
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        if not in_table or len(cells) != len(header_cols):
            continue
        row = dict(zip(header_cols, cells))
        ac = (row.get("acronym") or "").strip().strip("`")
        if not ac:
            continue
        ff = (row.get("full form") or row.get("full_form") or "").strip()
        fuf = (row.get("first use form") or row.get("first_use_form") or f"{ff} ({ac})").strip()
        fs = (row.get("first section") or row.get("first_section") or "Introduction").strip()
        entries.append({
            "acronym": ac, "full_form": ff,
            "first_use_form": fuf, "first_section": fs,
        })
    return entries


# ---------------------------------------------------------------------------
# Paragraph extraction helpers
# ---------------------------------------------------------------------------

def extract_contribution_paragraph(tex_text: str) -> tuple[str, int]:
    """Return (paragraph text, item count) for the contribution paragraph in a .tex file.

    Strategy: prefer \\begin{enumerate}...\\end{enumerate}; fall back to the
    last paragraph mentioning 'contribution'/'we propose|show|introduce|present'."""
    # Try enumerate environment first
    m = re.search(
        r"\\begin\{enumerate\}(.+?)\\end\{enumerate\}",
        tex_text, re.DOTALL,
    )
    if m:
        body = m.group(1)
        items = re.findall(r"\\item\b", body)
        return body.strip(), len(items)
    # Fallback: hunt for contribution-themed paragraph
    paragraphs = re.split(r"\n\s*\n", tex_text)
    candidates = [
        p for p in paragraphs
        if re.search(r"\bcontribution|we (?:propose|show|introduce|present)\b", p, re.IGNORECASE)
    ]
    if not candidates:
        return "", 0
    last = candidates[-1]
    # Count enumerated patterns: (1), (2), (i), or "first, second, third"
    count = max(
        len(re.findall(r"\((?:\d+|[ivx]+)\)", last)),
        len(re.findall(r"\b(first|second|third|fourth|fifth)\b", last, re.IGNORECASE)),
    )
    return last.strip(), count


def normalize_text(s: str) -> str:
    """Strip LaTeX commands + whitespace → comparable lowercase string."""
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\{[^}]*\})*", " ", s)
    s = re.sub(r"[{}\\&%]", " ", s)
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def text_similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_contributions(
    blueprint_path: Path,
    tex_files: dict[str, str],
) -> list[dict]:
    flags: list[dict] = []
    bp_contribs = parse_blueprint_contributions(blueprint_path)
    intro_text = tex_files.get(SECTION_FILES["introduction"], "")
    concl_text = tex_files.get(SECTION_FILES["conclusion"], "")
    if not bp_contribs:
        return flags  # blueprint has no §3, skip
    intro_para, intro_count = extract_contribution_paragraph(intro_text)
    concl_para, concl_count = extract_contribution_paragraph(concl_text)
    bp_count = len(bp_contribs)

    # Count match
    if intro_count and intro_count != bp_count:
        flags.append(stamp({
            "id": "BC-CON-001",
            "type": "CONTRIBUTION_DRIFT",
            "severity": "critical",
            "location": {"file": SECTION_FILES["introduction"]},
            "quote": intro_para[:200],
            "evidence_expected": f"Blueprint §3 declares {bp_count} contributions; Intro lists {intro_count}",
            "instruction": (
                "Align Introduction's contribution list to blueprint §3. "
                "Either restore the missing items or update the blueprint and re-validate."
            ),
            "source_file": "step1_blueprint.md §3",
            "signature_key": f"intro_count={intro_count}_bp={bp_count}",
        }))
    if concl_count and concl_count != bp_count:
        flags.append(stamp({
            "id": "BC-CON-002",
            "type": "CONTRIBUTION_DRIFT",
            "severity": "critical",
            "location": {"file": SECTION_FILES["conclusion"]},
            "quote": concl_para[:200],
            "evidence_expected": f"Blueprint §3 declares {bp_count} contributions; Conclusion lists {concl_count}",
            "instruction": (
                "Align Conclusion's contribution list to blueprint §3 and to the Introduction."
            ),
            "source_file": "step1_blueprint.md §3",
            "signature_key": f"concl_count={concl_count}_bp={bp_count}",
        }))

    # Per-bullet token coverage in both .tex paragraphs
    intro_tokens = set(re.findall(r"\b[a-z]{3,}\b", normalize_text(intro_para)))
    concl_tokens = set(re.findall(r"\b[a-z]{3,}\b", normalize_text(concl_para)))
    for c in bp_contribs:
        label_tokens = {
            t for t in re.findall(r"\b[a-z]{3,}\b", c["label"].lower())
            if t not in STOP_WORDS
        }
        if not label_tokens:
            continue
        in_intro = label_tokens & intro_tokens
        in_concl = label_tokens & concl_tokens
        if intro_para and not in_intro:
            flags.append(stamp({
                "id": f"BC-CON-{c['id']}-intro",
                "type": "CONTRIBUTION_DRIFT",
                "severity": "major",
                "location": {"file": SECTION_FILES["introduction"]},
                "quote": intro_para[:200],
                "evidence_expected": f"Blueprint §3 {c['id']} ({c['label']}) tokens: {sorted(label_tokens)}",
                "instruction": f"Introduction's contribution paragraph does not surface {c['id']} ({c['label']}). Add a bullet/sentence covering this contribution.",
                "source_file": "step1_blueprint.md §3",
                "signature_key": f"{c['id']}|intro",
            }))
        if concl_para and not in_concl:
            flags.append(stamp({
                "id": f"BC-CON-{c['id']}-concl",
                "type": "CONTRIBUTION_DRIFT",
                "severity": "major",
                "location": {"file": SECTION_FILES["conclusion"]},
                "quote": concl_para[:200],
                "evidence_expected": f"Blueprint §3 {c['id']} ({c['label']}) tokens: {sorted(label_tokens)}",
                "instruction": f"Conclusion's contribution paragraph does not surface {c['id']} ({c['label']}).",
                "source_file": "step1_blueprint.md §3",
                "signature_key": f"{c['id']}|conclusion",
            }))

    # Intro ≡ Conclusion similarity
    if intro_para and concl_para:
        sim = text_similarity(intro_para, concl_para)
        if sim < 0.55:  # generous: contribution paragraphs are paraphrased, not verbatim
            flags.append(stamp({
                "id": "BC-CON-003",
                "type": "CONTRIBUTION_DRIFT",
                "severity": "major",
                "location": {"file": SECTION_FILES["conclusion"]},
                "quote": f"Intro vs Conclusion contribution-paragraph similarity = {sim:.2f}",
                "evidence_expected": "Intro and Conclusion contribution paragraphs should cover the same items (similarity ≥ 0.55 after normalization)",
                "instruction": "Re-align the Conclusion's contribution paragraph to the Introduction's wording. Same items, same order.",
                "source_file": "step1_blueprint.md §3",
                "signature_key": f"intro_concl_sim={sim:.2f}",
            }))
    return flags


def check_limitations(
    blueprint_path: Path,
    tex_files: dict[str, str],
) -> list[dict]:
    flags: list[dict] = []
    bp_limits = parse_blueprint_limitations(blueprint_path)
    if not bp_limits:
        return flags
    bp_text_blob = " ".join(normalize_text(l["en_text"] + " " + l["label"]) for l in bp_limits)
    bp_tokens = set(re.findall(r"\b[a-z]{4,}\b", bp_text_blob)) - STOP_WORDS

    # Discussion §limitations subsection
    disc = tex_files.get(SECTION_FILES["discussion"], "")
    m = re.search(
        r"\\(?:sub)?section\*?\{[^}]*[Ll]imitation[^}]*\}(.+?)(?=\\(?:sub)?section\b|\Z)",
        disc, re.DOTALL,
    )
    if m:
        disc_lim = m.group(1)
        disc_tokens = set(re.findall(r"\b[a-z]{4,}\b", normalize_text(disc_lim))) - STOP_WORDS
        novel = disc_tokens - bp_tokens
        # Filter out generic discussion words
        novel = {t for t in novel if len(t) >= 5}
        if len(novel) > 12:  # heuristic: substantial new content not in register
            flags.append(stamp({
                "id": "BC-LIM-001",
                "type": "LIMITATION_NOT_IN_REGISTER",
                "severity": "major",
                "location": {"file": SECTION_FILES["discussion"]},
                "quote": disc_lim[:300],
                "evidence_expected": f"Blueprint §4 Limitations Register declares: {[l['label'] for l in bp_limits]}",
                "instruction": (
                    "Discussion §limitations introduces concepts not in blueprint §4 Register "
                    f"(novel tokens: {sorted(novel)[:8]}…). Either restrict to register entries "
                    "or update the register and re-approve at Checkpoint 1."
                ),
                "source_file": "step1_blueprint.md §4",
                "signature_key": "discussion_limitation_drift",
            }))

    # Conclusion: even a single new limitation is critical because Conclusion
    # should not introduce new content
    concl = tex_files.get(SECTION_FILES["conclusion"], "")
    concl_tokens = set(re.findall(r"\b[a-z]{4,}\b", normalize_text(concl))) - STOP_WORDS
    # Look for limitation-themed sentences in Conclusion
    lim_sentences = re.findall(
        r"[^.]*\b(?:limitation|caveat|threat to validity|future work)\b[^.]*\.",
        concl, re.IGNORECASE,
    )
    for sent in lim_sentences:
        sent_tokens = set(re.findall(r"\b[a-z]{4,}\b", normalize_text(sent))) - STOP_WORDS
        novel = sent_tokens - bp_tokens
        if len(novel) > 5:
            flags.append(stamp({
                "id": "BC-LIM-002",
                "type": "NEW_LIMITATION_INTRODUCED",
                "severity": "major",
                "location": {"file": SECTION_FILES["conclusion"]},
                "quote": sent.strip(),
                "evidence_expected": f"Blueprint §4 Limitations Register declares: {[l['label'] for l in bp_limits]}",
                "instruction": (
                    "Conclusion should reference §4 Register entries only. "
                    "If this is a real new limitation, move it to Discussion §limitations "
                    "and add to the §4 Register; otherwise rephrase to match an existing entry."
                ),
                "source_file": "step1_blueprint.md §4",
                "signature_key": sent.strip()[:60],
            }))
            break  # one flag is enough; reviewer reads the section
    return flags


def check_baselines(
    preprocess_dir: Path,
    tex_files: dict[str, str],
) -> list[dict]:
    flags: list[dict] = []
    baselines = parse_baselines_registry(preprocess_dir)
    if not baselines:
        return flags
    body_files = [
        SECTION_FILES["methods"],
        SECTION_FILES["results"],
        SECTION_FILES["discussion"],
        SECTION_FILES["related_work"],
    ]
    body = "\n".join(tex_files.get(f, "") for f in body_files)
    if not body:
        return flags
    norm_body = normalize_text(body)
    for b in baselines:
        canonical = b["canonical_name"]
        if not canonical:
            continue
        # Canonical name should appear at least once
        canon_pat = re.compile(rf"\b{re.escape(canonical.lower())}\b")
        if not canon_pat.search(norm_body):
            # Check for plausible alternates: same first token, or stripped variants
            first_token = re.split(r"[\s\-/]", canonical, 1)[0].lower()
            if len(first_token) >= 3 and re.search(rf"\b{re.escape(first_token)}\b", norm_body):
                flags.append(stamp({
                    "id": f"BC-BAS-{canonical[:10]}",
                    "type": "BASELINE_NAMING_INCONSISTENCY",
                    "severity": "major",
                    "location": {"file": "Methods/Results/Discussion"},
                    "quote": f"Baseline '{canonical}' referenced via partial-name match ('{first_token}')",
                    "evidence_expected": f"baselines_registry.md canonical name: '{canonical}'",
                    "instruction": (
                        f"Use the canonical baseline name '{canonical}' verbatim. "
                        "Variants/abbreviations split the literature search and confuse readers."
                    ),
                    "source_file": "step1_preprocess/baselines_registry.md",
                    "signature_key": canonical,
                }))
    return flags


def check_claim_ids(
    preprocess_dir: Path,
    tex_files: dict[str, str],
    sliding_state_path: Path | None,
) -> list[dict]:
    flags: list[dict] = []
    declared = parse_claims_map(preprocess_dir)
    if not declared:
        return flags
    # Referenced: union of (a) Claim IDs in raw .tex (rare) and (b)
    # claim_ids_referenced from sliding window state (Step 2's canonical record)
    referenced: set[str] = set()
    body = "\n".join(tex_files.values())
    referenced.update(re.findall(r"\b(C\d+)\b", body))
    if sliding_state_path and sliding_state_path.exists():
        try:
            state = json.loads(sliding_state_path.read_text(encoding="utf-8"))
            for sub in state.get("subsections", []):
                for cid in sub.get("claim_ids_referenced", []):
                    referenced.add(cid)
            for sec in state.get("sections", []):
                for cid in sec.get("claim_ids_referenced", []):
                    referenced.add(cid)
        except (json.JSONDecodeError, OSError):
            pass
    orphans = sorted(declared - referenced)
    phantoms = sorted(referenced - declared)
    for cid in orphans:
        flags.append(stamp({
            "id": f"BC-CLM-{cid}-orphan",
            "type": "ORPHAN_CLAIM_ID",
            "severity": "minor",
            "location": {"file": "claims_map.md"},
            "quote": cid,
            "evidence_expected": f"claims_map.md declares {cid} but draft never references it",
            "instruction": f"Either reference {cid} in the relevant Results/Discussion subsection, or remove from claims_map.md.",
            "source_file": "step1_preprocess/claims_map.md",
            "signature_key": cid,
        }))
    for cid in phantoms:
        flags.append(stamp({
            "id": f"BC-CLM-{cid}-phantom",
            "type": "PHANTOM_CLAIM_ID",
            "severity": "critical",
            "location": {"file": "draft / sliding_state"},
            "quote": cid,
            "evidence_expected": f"{cid} is referenced but NOT declared in claims_map.md",
            "instruction": f"Add {cid} to claims_map.md with its source data, or remove the reference. Phantom Claim IDs indicate the draft is making a claim with no recorded provenance.",
            "source_file": "step1_preprocess/claims_map.md",
            "signature_key": cid,
        }))
    return flags


def check_acronyms(
    preprocess_dir: Path,
    tex_files: dict[str, str],
) -> list[dict]:
    flags: list[dict] = []
    acronyms = parse_acronyms_glossary(preprocess_dir)
    if not acronyms:
        return flags
    section_order = [
        "00_abstract.tex", "01_introduction.tex", "02_related_work.tex",
        "03_methods.tex", "04_results.tex", "05_discussion.tex", "06_conclusion.tex",
    ]
    section_to_index = {f: i for i, f in enumerate(section_order)}
    for entry in acronyms:
        ac = entry["acronym"]
        if not ac or len(ac) < 2:
            continue
        first_section_label = entry["first_section"].lower()
        first_section_file = SECTION_FILES.get(
            first_section_label.replace(" ", "_"), None
        )
        first_section_idx = section_to_index.get(first_section_file, 1)
        # Word-boundary acronym pattern
        pat = re.compile(rf"\b{re.escape(ac)}\b")
        first_actual_idx = None
        first_actual_file = None
        for f in section_order:
            content = tex_files.get(f, "")
            if pat.search(content):
                first_actual_idx = section_to_index[f]
                first_actual_file = f
                break
        if first_actual_idx is None:
            continue  # acronym never used
        # PREMATURE: appears earlier than declared first_section
        if first_actual_idx < first_section_idx:
            flags.append(stamp({
                "id": f"BC-ACR-{ac}-premature",
                "type": "ACRONYM_FIRST_USE_VIOLATION",
                "severity": "minor",
                "location": {"file": first_actual_file},
                "quote": f"'{ac}' appears in {first_actual_file} but glossary lists first_section={entry['first_section']}",
                "evidence_expected": f"first_section: {entry['first_section']} (file {first_section_file})",
                "instruction": f"Either move first use of '{ac}' to {entry['first_section']}, or update the glossary's first_section.",
                "source_file": "step1_preprocess/acronyms_glossary.md",
                "signature_key": f"{ac}|premature",
            }))
            continue
        # FIRST-USE form: full expansion should appear in the declared first section
        first_section_content = tex_files.get(first_section_file, "")
        full_form = entry["full_form"]
        if full_form and not re.search(re.escape(full_form), first_section_content, re.IGNORECASE):
            flags.append(stamp({
                "id": f"BC-ACR-{ac}-first-use",
                "type": "ACRONYM_FIRST_USE_VIOLATION",
                "severity": "minor",
                "location": {"file": first_section_file},
                "quote": f"First use of '{ac}' in {first_section_file} without expansion '{full_form}'",
                "evidence_expected": f"first_use_form: '{entry['first_use_form']}'",
                "instruction": f"Replace bare '{ac}' first occurrence with '{entry['first_use_form']}'.",
                "source_file": "step1_preprocess/acronyms_glossary.md",
                "signature_key": f"{ac}|first-use-form",
            }))
    return flags


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft-dir", required=True, type=Path,
                        help="Path to step2_draft_vN/")
    parser.add_argument("--blueprint", required=True, type=Path,
                        help="Path to step1_blueprint.md")
    parser.add_argument("--preprocess-dir", required=True, type=Path,
                        help="Path to step1_preprocess/")
    parser.add_argument("--sliding-state", default="", type=str,
                        help="Optional path to step2_draft_vN/_sliding_window_state.json")
    parser.add_argument("--output", required=True, type=Path,
                        help="Output JSON path")
    args = parser.parse_args()

    if not args.draft_dir.exists():
        print(f"ERROR: draft dir not found: {args.draft_dir}", file=sys.stderr)
        return 1

    tex_files = read_tex_files(args.draft_dir)
    sliding_state_path = Path(args.sliding_state) if args.sliding_state else None

    all_flags: list[dict] = []
    all_flags.extend(check_contributions(args.blueprint, tex_files))
    all_flags.extend(check_limitations(args.blueprint, tex_files))
    all_flags.extend(check_baselines(args.preprocess_dir, tex_files))
    all_flags.extend(check_claim_ids(args.preprocess_dir, tex_files, sliding_state_path))
    all_flags.extend(check_acronyms(args.preprocess_dir, tex_files))

    # Stamp source_hash so revise can detect ground-truth drift between
    # review and revise time. If the blueprint or preprocess files change
    # after CP2, revise should re-verify the flag rather than blindly
    # applying the original instruction.
    source_search_roots = [args.preprocess_dir, args.draft_dir]
    if args.blueprint.exists():
        source_search_roots.append(args.blueprint.parent)
    for f in all_flags:
        stamp_source_hash(f, source_search_roots)

    severity_counts: dict[str, int] = {}
    type_counts: dict[str, int] = {}
    for f in all_flags:
        severity_counts[f["severity"]] = severity_counts.get(f["severity"], 0) + 1
        type_counts[f["type"]] = type_counts.get(f["type"], 0) + 1

    output = {
        "check_type": "blueprint_consumption",
        "timestamp": datetime.now().isoformat(),
        "draft_dir": str(args.draft_dir),
        "summary": {
            "total_flags": len(all_flags),
            "by_severity": severity_counts,
            "by_type": type_counts,
        },
        "flags": all_flags,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[check_blueprint_consumption] {len(all_flags)} flags → {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
