#!/usr/bin/env python3
"""
三合約名詞對齊檢查 — glossary ↔ domain class ↔ api schema。

這是 coding-code 三份協作合約裡,import-linter / pytest 都不會抓的那一條:
需求人在 domain-glossary.md 用的名詞、架構人在 Domain 層開的 class 名、
api-contracts/ 裡的 schema 欄位/型別名,這三者必須對齊。任一處改名,而另兩處沒同步,
DDD / API 合約 / CI 三邊就會撕裂。

本腳本只做機械比對,輸出 JSON 供 coding-code skill 判讀;不下價值判斷。

> 此 script 與專案無關(project-agnostic):所有路徑都由參數驅動,沒有任何專案專屬預設層名。
> 慣例上程式碼產物落在 40_SourceCode/<session>/ —— 預設參數即以此為範本,但實際層名/路徑
> 一律以該專案 step2_architecture_layers.md 為準,從 repo 根傳入對應路徑即可。

Usage:
    # <session> = 對應的 30_Implement/<session> session 名;<src> = step2 宣告的原始碼根。
    python .claude/skills/coding-code/scripts/check_contracts.py \
        --glossary 40_SourceCode/<session>/domain-glossary.md \
        --domain-src 40_SourceCode/<session>/<src> \
        --api-contracts 40_SourceCode/<session>/api-contracts/ \
        [--output /tmp/contracts.json]

來源解析規則(刻意保守、可調):
    glossary 名詞   : 取 markdown 表格第一欄、或 inline-code `Term`、或標題 `### Term`
                      中符合 PascalCase / `snake.Class` 的 token。
    domain class   : grep --domain-src 下 `**/*.py` 的 `class XxxYyy(...)` 定義名。
    api schema 欄位 : 讀 --api-contracts 下 `**/*.{yaml,yml,json}`,取 OpenAPI
                      components.schemas 的 key,以及每個 schema 的 properties key。

判讀:對每個 glossary 名詞,檢查它是否在 domain class 或 api schema 任一處出現;
反向也列出「有 class/schema 但 glossary 沒收錄」的孤兒。三者完全對齊 = aligned。

退出碼:0 = aligned(或無資料可比,視為 N/A);1 = 偵測到不一致。
無外部相依;Python 3.9+。yaml 若不可用則對 .yaml 退化為寬鬆正則解析。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# 多駝峰 PascalCase（如 OrderLine）或 dotted（如 orders.AbstractOrder）—
# 用在自由內文,要求 ≥2 大寫段以免抓到普通字。
_TERM_RE = re.compile(r"\b([A-Z][a-zA-Z0-9]*(?:[A-Z][a-zA-Z0-9]*)+)\b")
# 識別字形 inline-code（如 `Order`、`OrderLine`、`pkg.AbstractThing`）—
# 用在 glossary 的 inline-code / 表格首欄,接受單駝峰詞,與 class 偵測對稱。
_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*$")
_CLASS_RE = re.compile(r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)\s*[\(:]", re.MULTILINE)
_INLINE_CODE_RE = re.compile(r"`([^`]+)`")


def _terms_from_code(code: str) -> set[str]:
    """從一段 inline-code 取名詞:整段是識別字 → 直接收;否則退化抓多駝峰。"""
    code = code.strip()
    if _IDENT_RE.match(code) and any(c.isupper() for c in code):
        return {_norm(code)}
    return {_norm(m) for m in _TERM_RE.findall(code)}


def _norm(name: str) -> str:
    """正規化以利比對:去前綴模組路徑、去尾括號、統一大小寫鍵。"""
    name = name.strip().strip("`").split("(")[0].strip()
    if "." in name:
        name = name.split(".")[-1]
    return name


# ---------------------------------------------------------------------------
# glossary 名詞
# ---------------------------------------------------------------------------
def parse_glossary(path: Path) -> set[str]:
    if not path.exists():
        return set()
    text = path.read_text(encoding="utf-8", errors="replace")
    terms: set[str] = set()
    for line in text.splitlines():
        s = line.strip()
        # markdown 表格列:取第一欄
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cells and cells[0] and not set(cells[0]) <= {"-", ":", " "}:
                for code in _INLINE_CODE_RE.findall(cells[0]) or [cells[0]]:
                    terms |= _terms_from_code(code)
        # 標題列 ### Term
        elif s.startswith("#"):
            for m in _TERM_RE.findall(s.lstrip("#").strip()):
                terms.add(_norm(m))
        # 內文 inline-code
        else:
            for code in _INLINE_CODE_RE.findall(s):
                terms |= _terms_from_code(code)
    return terms


# ---------------------------------------------------------------------------
# domain class 名
# ---------------------------------------------------------------------------
def parse_domain_classes(src_root: Path) -> dict[str, list[str]]:
    """回傳 {class_name: [檔案,...]}。掃 --domain-src 整棵樹,收集所有 class 定義名。"""
    out: dict[str, list[str]] = {}
    if not src_root.exists():
        return out
    for py in src_root.rglob("*.py"):
        try:
            text = py.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for cls in _CLASS_RE.findall(text):
            out.setdefault(_norm(cls), []).append(str(py))
    return out


# ---------------------------------------------------------------------------
# api schema 欄位
# ---------------------------------------------------------------------------
def parse_api_schemas(contracts_root: Path) -> set[str]:
    names: set[str] = set()
    if not contracts_root.exists():
        return names
    try:
        import yaml  # type: ignore

        have_yaml = True
    except Exception:
        have_yaml = False

    for f in list(contracts_root.rglob("*.yaml")) + list(contracts_root.rglob("*.yml")) + list(
        contracts_root.rglob("*.json")
    ):
        try:
            raw = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        data: Any = None
        if f.suffix == ".json":
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                data = None
        elif have_yaml:
            try:
                data = yaml.safe_load(raw)
            except Exception:
                data = None
        if isinstance(data, dict):
            _collect_schema_names(data, names)
        else:
            # 退化:寬鬆抓 components.schemas 區塊下的 PascalCase 鍵
            for m in _TERM_RE.findall(raw):
                names.add(_norm(m))
    return names


def _collect_schema_names(data: dict, names: set[str]) -> None:
    comps = data.get("components", {})
    schemas = comps.get("schemas", {}) if isinstance(comps, dict) else {}
    if isinstance(schemas, dict):
        for sname, sbody in schemas.items():
            names.add(_norm(str(sname)))
            if isinstance(sbody, dict):
                props = sbody.get("properties", {})
                if isinstance(props, dict):
                    for pname in props:
                        names.add(_norm(str(pname)))
    # 頂層 definitions（JSON Schema 風格）
    defs = data.get("definitions", {})
    if isinstance(defs, dict):
        for dname in defs:
            names.add(_norm(str(dname)))


# ---------------------------------------------------------------------------
# 比對
# ---------------------------------------------------------------------------
def cross_check(
    glossary: set[str],
    classes: dict[str, list[str]],
    schemas: set[str],
) -> dict[str, Any]:
    class_names = set(classes)
    sources_present = {
        "glossary": bool(glossary),
        "domain_classes": bool(class_names),
        "api_schemas": bool(schemas),
    }

    glossary_not_in_code = sorted(glossary - class_names - schemas)
    class_not_in_glossary = sorted(class_names - glossary)
    schema_not_in_glossary = sorted(schemas - glossary)

    mismatches: list[dict[str, str]] = []
    for t in glossary_not_in_code:
        mismatches.append(
            {"term": t, "kind": "glossary-orphan",
             "detail": "glossary 名詞在 domain class 與 api schema 皆找不到"}
        )
    for t in class_not_in_glossary:
        mismatches.append(
            {"term": t, "kind": "class-not-in-glossary",
             "detail": f"class 存在於 {classes.get(t, ['?'])[0]} 但 glossary 未收錄"}
        )
    for t in schema_not_in_glossary:
        mismatches.append(
            {"term": t, "kind": "schema-not-in-glossary",
             "detail": "api schema 欄位/型別存在但 glossary 未收錄"}
        )

    comparable = sum(sources_present.values()) >= 2
    aligned = comparable and not mismatches

    return {
        "sources_present": sources_present,
        "comparable": comparable,
        "aligned": aligned,
        "counts": {
            "glossary_terms": len(glossary),
            "domain_classes": len(class_names),
            "api_schema_names": len(schemas),
            "mismatches": len(mismatches),
        },
        "mismatches": mismatches,
        "note": (
            "可比對來源 < 2,視為 N/A(尚未到要對齊的階段)。"
            if not comparable
            else ("三方對齊。" if aligned else "偵測到三方名詞不一致,須回對應帽子同步。")
        ),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    # 預設以 40_SourceCode/<session>/ 為範本;<session>/<src> 一律以該專案 step2 為準。
    # 從 repo 根直接跑此 script 並傳入對應路徑;若 cwd 已是 40_SourceCode/<session>/,改傳相對路徑。
    ap.add_argument("--glossary", default="domain-glossary.md")
    ap.add_argument("--domain-src", default="src",
                    help="step2_architecture_layers.md 宣告的原始碼根(Domain 層所在)")
    ap.add_argument("--api-contracts", default="api-contracts/")
    ap.add_argument("--output", default=None, help="JSON 輸出路徑(預設只印 stdout)")
    args = ap.parse_args()

    glossary = parse_glossary(Path(args.glossary))
    classes = parse_domain_classes(Path(args.domain_src))
    schemas = parse_api_schemas(Path(args.api_contracts))

    result = cross_check(glossary, classes, schemas)
    blob = json.dumps(result, ensure_ascii=False, indent=2)
    print(blob)
    if args.output:
        Path(args.output).write_text(blob, encoding="utf-8")

    # 防「真空通過」:可比對來源 < 2 時(多半因路徑指錯、解析到空集合),
    # 不要靜默回 0 假裝對齊 —— 印明顯警告到 stderr,讓 skill / 人察覺。
    if not result["comparable"]:
        present = ", ".join(k for k, v in result["sources_present"].items() if v) or "(無)"
        print(
            f"[check_contracts] ⚠️ 可比對來源 < 2(目前僅:{present})。"
            f"多半是路徑指錯 —— 確認 --glossary/--domain-src/--api-contracts "
            f"是否指向該 session 下的實際檔案。視為 N/A 而非通過。",
            file=sys.stderr,
        )

    return 0 if result["aligned"] or not result["comparable"] else 1


if __name__ == "__main__":
    sys.exit(main())
