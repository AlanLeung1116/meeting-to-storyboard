#!/usr/bin/env python3
"""Inspect the team's Storyboard workbook (read-only, never writes the source).

Examples
--------
    # 1) See which storyboards exist and which ones are active (visible)
    python inspect_workbook.py workbook.xlsx --list

    # 2) Include hidden / archived sheets too
    python inspect_workbook.py workbook.xlsx --list --all

    # 3) Extract one storyboard sheet into the same JSON shape the builder uses
    python inspect_workbook.py workbook.xlsx --sheet "12-18 題目 (Together)" --out sheet.json

    # 4) Print the schema the extractor expects (for debugging)
    python inspect_workbook.py workbook.xlsx --sheet 3

Requires: openpyxl (pip install openpyxl)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from openpyxl import load_workbook
except ImportError:  # pragma: no cover
    print("openpyxl is required:  pip install openpyxl", file=sys.stderr)
    sys.exit(2)

HEADER_KEYS = [
    ("format", "Format"),
    ("overall_content_idea", "Overall Content Idea"),
    ("hook_visual", "Hook Visual"),
    ("hook_spoken", "Hook Spoken"),
    ("hook_text", "Hook Text"),
    ("status", "Storyboard Ready?"),
]
SCRIPT_HEADER = ["Script", "Script Audio Type", "Visual Shot List", "Details"]


def cell(value) -> str:
    if value is None:
        return ""
    return str(value).strip()


def first_sheet_rows(ws, limit: int = 8) -> list[tuple]:
    rows = []
    for row in ws.iter_rows(min_row=1, max_row=limit, values_only=True):
        rows.append(tuple(cell(v) for v in row))
    return rows


def list_sheets(path: str, include_hidden: bool) -> int:
    wb = load_workbook(path, read_only=True, data_only=True)
    print(f"{'#':>4}  {'state':<7}  {'sheet name':<46}  {'status':<18}  Format")
    print("-" * 130)
    n = 0
    for idx, name in enumerate(wb.sheetnames, 1):
        ws = wb[name]
        state = getattr(ws, "sheet_state", "visible")
        if state != "visible" and not include_hidden:
            continue
        rows = first_sheet_rows(ws, 3)
        fmt = status = ""
        if rows:
            if len(rows) >= 2:
                fmt = rows[1][0] if len(rows[1]) > 0 else ""
                status = rows[1][5] if len(rows[1]) > 5 else ""
            elif rows[0]:
                fmt = rows[0][0]
        print(f"{idx:>4}  {state:<7}  {name[:46]:<46}  {status[:18]:<18}  {fmt[:48]}")
        n += 1
    print(f"\n{n} sheet(s) listed. Total sheets in workbook: {len(wb.sheetnames)}")
    wb.close()
    return 0


def extract_sheet(ws, name: str, state: str) -> dict:
    rows = []
    for row in ws.iter_rows(values_only=True):
        rows.append([cell(v) for v in row])
    # Trim trailing empty rows
    while rows and not any(rows[-1]):
        rows.pop()

    out = {
        "sheet_name": name,
        "state": state,
        "header": {},
        "beats": [],
        "extra_sections": [],
        "warnings": [],
    }
    if not rows:
        out["warnings"].append("Empty sheet")
        return out

    header_idx = None
    for i, r in enumerate(rows[:10]):
        if r and r[0].strip().lower() == "format":
            header_idx = i
            break
    if header_idx is None:
        out["warnings"].append("No 'Format' header row found in first 10 rows")
        return out

    labels = [c.strip() for c in rows[header_idx]]
    value_row = None
    for j in range(header_idx + 1, min(header_idx + 4, len(rows))):
        if any(rows[j]):
            value_row = rows[j]
            break
    if value_row is not None:
        for key, label in HEADER_KEYS:
            if label in labels:
                ci = labels.index(label)
                out["header"][key] = value_row[ci] if ci < len(value_row) else ""
            else:
                out["header"][key] = ""

    script_idx = None
    for i in range(header_idx + 1, min(header_idx + 10, len(rows))):
        r = rows[i]
        if r and r[0].strip().lower() == "script":
            script_idx = i
            break
    if script_idx is None:
        out["warnings"].append("No 'Script' header row found")
        return out

    script_labels = [c.strip() for c in rows[script_idx]]
    col_map = {}
    for key, label in zip(["script", "audio_type", "visual", "details"], SCRIPT_HEADER):
        if label in script_labels:
            col_map[key] = script_labels.index(label)
        else:
            out["warnings"].append(f"Script table column '{label}' not found; positional fallback used")
    if len(col_map) < 4:
        for key, pos in zip(["script", "audio_type", "visual", "details"], range(4)):
            col_map.setdefault(key, pos)

    i = script_idx + 1
    while i < len(rows):
        r = rows[i]
        if not any(r):
            break
        if r[0].startswith("【"):
            break
        beat = {k: (r[col_map[k]] if col_map[k] < len(r) else "") for k in ("script", "audio_type", "visual", "details")}
        if any(beat.values()):
            out["beats"].append(beat)
        i += 1

    # Remaining blocks: optional pre-shoot tables such as 【旁白讀酒次序（拍攝前填）】
    current = None
    for r in rows[i:]:
        if not any(r):
            continue
        if r[0].startswith("【"):
            # Title may share its row with the table headers (common in this workbook).
            current = {"title": r[0], "headers": [c for c in r[1:] if c], "rows": []}
            out["extra_sections"].append(current)
            continue
        if current is None:
            current = {"title": "", "headers": [], "rows": []}
            out["extra_sections"].append(current)
        non_empty = [c for c in r if c]
        if not current["headers"] and len(non_empty) >= 2:
            current["headers"] = non_empty
        elif not current["headers"] and len(non_empty) == 1:
            # Title-only section (e.g. 【Cast 填（拍攝前）】) followed by checklist lines.
            current["rows"].append([non_empty[0]])
        else:
            current["rows"].append(non_empty or [""])
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect a Storyboard workbook without modifying it.")
    ap.add_argument("workbook")
    ap.add_argument("--list", action="store_true", help="List sheets (visible only unless --all).")
    ap.add_argument("--all", action="store_true", help="Include hidden sheets in --list.")
    ap.add_argument("--sheet", default="", help="Sheet name or 1-based index to extract.")
    ap.add_argument("--out", default="", help="Write extracted JSON to this path.")
    args = ap.parse_args()

    if not Path(args.workbook).exists():
        print(f"Workbook not found: {args.workbook}", file=sys.stderr)
        return 1
    if not args.list and not args.sheet:
        ap.print_help()
        return 0

    if args.list:
        return list_sheets(args.workbook, args.all)

    wb = load_workbook(args.workbook, read_only=True, data_only=True)
    target = args.sheet
    if target.isdigit():
        idx = int(target)
        if not (1 <= idx <= len(wb.sheetnames)):
            print(f"Sheet index out of range: {idx}", file=sys.stderr)
            return 1
        target = wb.sheetnames[idx - 1]
    if target not in wb.sheetnames:
        print(f"Sheet not found: {target}", file=sys.stderr)
        print("Hint: use --list to see exact names.", file=sys.stderr)
        return 1
    ws = wb[target]
    data = extract_sheet(ws, target, getattr(ws, "sheet_state", "visible"))
    wb.close()
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
