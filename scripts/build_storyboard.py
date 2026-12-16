#!/usr/bin/env python3
"""Build the two-sheet Storyboard workbook from a storyboard_spec.json.

Sheets
------
1. <meta.sheet_name>  — the team's exact storyboard layout:
      Row 1  Format | Overall Content Idea | Hook Visual | Hook Spoken | Hook Text | Storyboard Ready?
      Row 2  values (F2 has the four-state dropdown)
      Row 4  Script | Script Audio Type | Visual Shot List | Details
      Row 5+ beats
      then optional 【Hook 版本】 and 【...】 pre-shoot tables
2. 決策與待確認 — decision ledger, open questions, actions, parking lot,
   diff vs an existing draft, ASR glossary, production notes.

Usage
-----
    python build_storyboard.py storyboard_spec.json --out storyboard.xlsx

Requires: openpyxl (pip install openpyxl)
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:  # pragma: no cover
    print("openpyxl is required:  pip install openpyxl", file=sys.stderr)
    sys.exit(2)

STATUS_ENUM = ["Working", "Ready", "Need Cast Input", "Video Done"]
FONT_NAME = "Arial"

FILL_SUMMARY = PatternFill("solid", fgColor="FFE4DFEC")
FILL_SECTION = PatternFill("solid", fgColor="FFEDE9F5")
FILL_HEAD = PatternFill("solid", fgColor="FFF3F0F9")
FILL_TITLE = PatternFill("solid", fgColor="FFD9D2E9")
THIN = Side(style="thin", color="FFD6D0E4")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP_TOP = Alignment(wrap_text=True, vertical="top", horizontal="left")
WRAP_CENTER = Alignment(wrap_text=True, vertical="center", horizontal="left")


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def display_width(text: str) -> int:
    """Approximate Excel column units: CJK / fullwidth = 2, ASCII = 1."""
    w = 0
    for ch in text:
        w += 2 if ord(ch) > 0x2E7F or "\u3000" <= ch <= "\u30FF" or "\uFF00" <= ch <= "\uFFEF" else 1
    return w


def estimate_height(texts: list[tuple[str, float]], line_h: float = 14.5, pad: float = 7.0) -> float:
    """texts: list of (text, column_width). Returns a row height in points."""
    lines = 1
    for text, width in texts:
        if not text:
            continue
        capacity = max(4.0, width * 1.02)
        n = 0
        for para in str(text).split("\n"):
            n += max(1, math.ceil(display_width(para) / capacity))
        lines = max(lines, n)
    return min(409.0, max(20.0, lines * line_h + pad))


def put(ws, row: int, col: int, value, *, font=None, fill=None, border=None, align=None):
    c = ws.cell(row=row, column=col)
    c.value = "" if value is None else value
    if font:
        c.font = font
    if fill:
        c.fill = fill
    if border:
        c.border = border
    if align:
        c.alignment = align
    return c


def section_title(ws, row: int, text: str, ncols: int):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = FILL_TITLE
        cell.border = BORDER
    ws.cell(row=row, column=1).value = text
    ws.cell(row=row, column=1).font = Font(name=FONT_NAME, size=11, bold=True, color="FF1F1B16")
    ws.cell(row=row, column=1).alignment = Alignment(vertical="center")
    ws.row_dimensions[row].height = 22


def table_header(ws, row: int, headers: list[str]):
    for i, h in enumerate(headers, 1):
        put(
            ws, row, i, h,
            font=Font(name=FONT_NAME, size=10, bold=True, color="FF1F1B16"),
            fill=FILL_HEAD, border=BORDER, align=WRAP_CENTER,
        )
    ws.row_dimensions[row].height = 20


def table_rows(ws, start_row: int, rows: list[list[str]], widths: list[float]) -> int:
    r = start_row
    for row in rows:
        for i, val in enumerate(row, 1):
            put(
                ws, r, i, val,
                font=Font(name=FONT_NAME, size=10, color="FF1F1B16"),
                border=BORDER, align=WRAP_TOP,
            )
        ws.row_dimensions[r].height = estimate_height(
            [(row[i] if i < len(row) else "", widths[i]) for i in range(len(widths))]
        )
        r += 1
    return r


def sanitize_sheet_name(name: str) -> str:
    name = re.sub(r"[\[\]:*?/\\]", " ", name or "").strip()
    return (name or "Storyboard")[:31]


# --------------------------------------------------------------------------- #
# Sheet 1: storyboard (team template)
# --------------------------------------------------------------------------- #
TOP_HEADERS = [
    ("format", "Format"),
    ("overall_content_idea", "Overall Content Idea"),
    ("hook_visual", "Hook Visual"),
    ("hook_spoken", "Hook Spoken"),
    ("hook_text", "Hook Text"),
    ("status", "Storyboard Ready?"),
]
COL_WIDTHS = {"A": 35.0, "B": 26.2, "C": 28.0, "D": 33.2, "E": 19.2, "F": 15.8}
WIDTHS_4 = [35.0, 26.2, 28.0, 33.2]


def write_top_block(ws, header: dict):
    """Rows 1–4: team header block, F2 status dropdown + colour rules, script table headers."""
    for col, w in COL_WIDTHS.items():
        ws.column_dimensions[col].width = w

    # Row 1: section headers
    for i, (_, label) in enumerate(TOP_HEADERS, 1):
        put(
            ws, 1, i, label,
            font=Font(name=FONT_NAME, size=12, bold=True, color="FF000000"),
            align=Alignment(wrap_text=True, vertical="center"),
        )
    ws.row_dimensions[1].height = 20

    # Row 2: values
    for i, (key, _) in enumerate(TOP_HEADERS, 1):
        put(
            ws, 2, i, header.get(key, ""),
            font=Font(name=FONT_NAME, size=10, color="FF000000"),
            fill=FILL_SUMMARY, align=WRAP_CENTER,
        )
    ws.cell(row=2, column=6).font = Font(name=FONT_NAME, size=10, bold=True, color="FF000000")
    ws.row_dimensions[2].height = estimate_height(
        [(header.get(key, ""), COL_WIDTHS[get_column_letter(i)]) for i, (key, _) in enumerate(TOP_HEADERS, 1)],
        line_h=15.0, pad=10.0,
    )

    dv = DataValidation(
        type="list", formula1='"' + ",".join(STATUS_ENUM) + '"', allow_blank=True,
        showDropDown=False, errorTitle="Invalid status",
        error="Use one of: " + ", ".join(STATUS_ENUM), promptTitle="Storyboard Ready?",
        prompt=", ".join(STATUS_ENUM), showInputMessage=False, showErrorMessage=True,
    )
    ws.add_data_validation(dv)
    dv.add("F2")

    ws.conditional_formatting.add(
        "F2", CellIsRule(operator="equal", formula=['"Ready"'], fill=PatternFill("solid", fgColor="FFC6EFCE"),
                         font=Font(name=FONT_NAME, size=10, bold=True, color="FF006100")))
    ws.conditional_formatting.add(
        "F2", CellIsRule(operator="equal", formula=['"Need Cast Input"'], fill=PatternFill("solid", fgColor="FFFFEB9C"),
                         font=Font(name=FONT_NAME, size=10, bold=True, color="FF9C5700")))
    ws.conditional_formatting.add(
        "F2", CellIsRule(operator="equal", formula=['"Working"'], fill=PatternFill("solid", fgColor="FFE7E6E6"),
                         font=Font(name=FONT_NAME, size=10, bold=True, color="FF3F3F3F")))
    ws.conditional_formatting.add(
        "F2", CellIsRule(operator="equal", formula=['"Video Done"'], fill=PatternFill("solid", fgColor="FFDDEBF7"),
                         font=Font(name=FONT_NAME, size=10, bold=True, color="FF1F4E79")))

    ws.row_dimensions[3].height = 10

    # Row 4: script table headers
    for i, label in enumerate(["Script", "Script Audio Type", "Visual Shot List", "Details"], 1):
        put(
            ws, 4, i, label,
            font=Font(name=FONT_NAME, size=12, bold=True, color="FF000000"),
            align=Alignment(wrap_text=True, vertical="center"),
        )
    ws.row_dimensions[4].height = 20


def build_storyboard_sheet(ws, spec: dict):
    header = spec.get("header", {})
    write_top_block(ws, header)

    # Beats
    r = 5
    for beat in spec.get("beats", []):
        vals = [beat.get("script", ""), beat.get("audio_type", ""), beat.get("visual", ""), beat.get("details", "")]
        for i, val in enumerate(vals, 1):
            put(
                ws, r, i, val,
                font=Font(name=FONT_NAME, size=10, color="FF000000"),
                border=BORDER, align=WRAP_TOP,
            )
        ws.row_dimensions[r].height = estimate_height([(vals[i], WIDTHS_4[i]) for i in range(4)])
        note_bits = []
        if beat.get("source"):
            note_bits.append("依據：" + str(beat["source"]))
        if beat.get("flag"):
            note_bits.append("標記：" + str(beat["flag"]))
        if note_bits:
            cm = Comment("\n".join(note_bits), "meeting-to-storyboard")
            cm.width, cm.height = 280, 90
            ws.cell(row=r, column=1).comment = cm
        r += 1

    # Hook variants
    variants = spec.get("hook_variants", [])
    if variants:
        r += 1
        section_title(ws, r, "【Hook 版本（拍攝時試 3 個）】", 6)
        r += 1
        table_header(ws, r, ["版本", "Hook Spoken", "Hook Visual", "Hook Text／備註"])
        r += 1
        for v in variants:
            note = v.get("text", "")
            extra = " ｜ ".join(x for x in [v.get("note", ""), ("依據：" + v["source"]) if v.get("source") else ""] if x)
            fourth = note + ("\n" + extra if extra else "")
            row = [v.get("label", ""), v.get("spoken", ""), v.get("visual", ""), fourth]
            for i, val in enumerate(row, 1):
                put(ws, r, i, val, font=Font(name=FONT_NAME, size=10, color="FF000000"), border=BORDER, align=WRAP_TOP)
            ws.row_dimensions[r].height = estimate_height([(row[i], WIDTHS_4[i]) for i in range(4)])
            r += 1

    # Extra pre-shoot sections
    for sec in spec.get("extra_sections", []):
        r += 1
        section_title(ws, r, sec.get("title", ""), 6)
        r += 1
        headers = sec.get("headers", [])
        if headers:
            table_header(ws, r, headers)
            r += 1
        rows = sec.get("rows", [])
        widths = [COL_WIDTHS[get_column_letter(i + 1)] for i in range(max(1, len(headers)))]
        for row in rows:
            for i, val in enumerate(row, 1):
                put(ws, r, i, val, font=Font(name=FONT_NAME, size=10, color="FF000000"), border=BORDER, align=WRAP_TOP)
            ws.row_dimensions[r].height = estimate_height(
                [(row[i] if i < len(row) else "", widths[i] if i < len(widths) else 25.0) for i in range(len(row))]
            )
            r += 1

    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True


# --------------------------------------------------------------------------- #
# Sheet 2: 決策與待確認
# --------------------------------------------------------------------------- #
BRIEF_WIDTHS = [38.0, 56.0, 26.0, 22.0, 30.0]


def build_brief_sheet(ws, spec: dict):
    meta = spec.get("meta", {})
    for i, w in enumerate(BRIEF_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    put(ws, 1, 1, "決策與待確認｜" + meta.get("title", ""),
        font=Font(name=FONT_NAME, size=14, bold=True, color="FF1F1B16"))
    ws.row_dimensions[1].height = 24
    meta_line = "｜".join(
        x for x in [
            ("會議：" + meta["meeting"]) if meta.get("meeting") else "",
            ("拍攝日：" + meta["shoot_date"]) if meta.get("shoot_date") else "",
            meta.get("prepared_note", ""),
        ] if x
    )
    put(ws, 2, 1, meta_line, font=Font(name=FONT_NAME, size=9, italic=True, color="FF666666"))
    readiness = meta.get("readiness", {})
    if readiness:
        line = f"準備度：{readiness.get('score', '—')}%"
        if readiness.get("headline"):
            line += "｜" + readiness["headline"]
        put(ws, 3, 1, line, font=Font(name=FONT_NAME, size=10, bold=True, color="FF9C5700"))
        blockers = readiness.get("blockers", [])
        if blockers:
            put(ws, 4, 1, "拍前 blocker：" + "；".join(blockers),
                font=Font(name=FONT_NAME, size=10, color="FF1F1B16"), align=WRAP_TOP)
            ws.row_dimensions[4].height = estimate_height([(ws.cell(row=4, column=1).value, sum(BRIEF_WIDTHS))])

    r = 6

    def block(title: str, headers: list[str], rows: list[list[str]]):
        nonlocal r
        section_title(ws, r, title, 5)
        r += 1
        if headers:
            table_header(ws, r, headers + [""] * (5 - len(headers)))
            r += 1
        if not rows:
            put(ws, r, 1, "（無）", font=Font(name=FONT_NAME, size=10, italic=True, color="FF888888"), border=BORDER)
            for c in range(2, 6):
                ws.cell(row=r, column=c).border = BORDER
            r += 1
        for row in rows:
            for i in range(5):
                val = row[i] if i < len(row) else ""
                put(ws, r, i + 1, val, font=Font(name=FONT_NAME, size=10, color="FF1F1B16"), border=BORDER, align=WRAP_TOP)
            ws.row_dimensions[r].height = estimate_height(
                [(row[i] if i < len(row) else "", BRIEF_WIDTHS[i]) for i in range(5)]
            )
            r += 1
        r += 1

    block("01｜會上已拍板／共識",
          ["項目", "內容", "依據（時間／講者）"],
          [[d.get("item", ""), d.get("detail", ""), d.get("evidence", "")] for d in spec.get("decisions", [])])

    block("02｜未決問題（拍前要答）",
          ["問題", "為何重要", "負責人", "期限", "依據"],
          [[q.get("question", ""), q.get("why", ""), q.get("owner", ""), q.get("due", ""), q.get("evidence", "")]
           for q in spec.get("open_questions", [])])

    block("03｜行動項",
          ["行動", "備註", "負責人", "期限", "依據"],
          [[a.get("action", ""), a.get("note", ""), a.get("owner", ""), a.get("due", ""), a.get("evidence", "")]
           for a in spec.get("actions", [])])

    block("04｜其他點子（停車場，唔係今次條片）",
          ["點子", "備註", "依據"],
          [[p.get("idea", ""), p.get("note", ""), p.get("evidence", "")] for p in spec.get("parking_lot", [])])

    block("05｜與現有 Storyboard 草稿差異（如有）",
          ["位置／欄位", "現有草稿", "會上講法／新增要求", "建議處理", "依據"],
          [[d.get("field", ""), d.get("existing", ""), d.get("meeting", ""), d.get("suggestion", ""), d.get("evidence", "")]
           for d in spec.get("draft_diffs", [])])

    block("06｜轉錄用語修正（ASR）",
          ["聽錯／原文", "正確寫法", "備註"],
          [[g.get("heard", ""), g.get("correct", ""), g.get("note", "")] for g in spec.get("glossary", [])])

    block("07｜製作經驗／備註（唔一定入今次 storyboard）",
          ["備註", "依據"],
          [[n.get("note", ""), n.get("evidence", "")] for n in spec.get("production_notes", [])])

    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True


# --------------------------------------------------------------------------- #
# validation + main
# --------------------------------------------------------------------------- #
def validate(spec: dict) -> list[str]:
    warns: list[str] = []
    header = spec.get("header", {})
    for key in ("format", "overall_content_idea", "hook_visual", "hook_spoken", "hook_text", "status"):
        if not str(header.get(key, "")).strip():
            warns.append(f"header.{key} is empty")
    if header.get("status") and header["status"] not in STATUS_ENUM:
        warns.append(f"header.status '{header['status']}' is not one of {STATUS_ENUM}")
    beats = spec.get("beats", [])
    if not beats:
        warns.append("no beats in storyboard")
    for i, b in enumerate(beats, 1):
        for key in ("script", "audio_type", "visual"):
            if not str(b.get(key, "")).strip():
                warns.append(f"beat {i}: {key} is empty")
    if beats and not any("CTA" in (str(b.get("audio_type", "")) + str(b.get("script", ""))).upper() for b in beats):
        warns.append("no CTA beat found")
    if not spec.get("hook_variants"):
        warns.append("no hook_variants (the team usually tests 3 hooks)")
    sheet_name = spec.get("meta", {}).get("sheet_name", "")
    if len(sheet_name) > 31:
        warns.append(f"meta.sheet_name longer than 31 chars; will be truncated ('{sheet_name[:31]}')")
    return warns


def build_blank_template(out: Path, rows: int = 8) -> int:
    """Write a blank, reusable team-format storyboard template (no meeting content)."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Storyboard Template"
    write_top_block(ws, {})
    for r in range(5, 5 + rows):
        for i in range(1, 5):
            put(ws, r, i, "", font=Font(name=FONT_NAME, size=10, color="FF000000"),
                border=BORDER, align=WRAP_TOP)
        ws.row_dimensions[r].height = 26
    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.title = "Storyboard Template"
    wb.properties.creator = "meeting-to-storyboard"
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"Saved blank template: {out}  (header block + {rows} empty beat rows, F2 dropdown)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the Storyboard workbook from a JSON spec.")
    ap.add_argument("spec", nargs="?", help="storyboard_spec.json (not needed with --template)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--template", action="store_true",
                    help="write a blank team-format template instead of building from a spec")
    args = ap.parse_args()

    if args.template:
        return build_blank_template(Path(args.out))

    if not args.spec:
        print("Spec is required (or pass --template).", file=sys.stderr)
        return 1

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    if "header" not in spec or "beats" not in spec:
        print("Spec must contain at least 'header' and 'beats'.", file=sys.stderr)
        return 1

    warns = validate(spec)
    wb = Workbook()
    ws1 = wb.active
    ws1.title = sanitize_sheet_name(spec.get("meta", {}).get("sheet_name", "Storyboard"))
    build_storyboard_sheet(ws1, spec)
    ws2 = wb.create_sheet("決策與待確認")
    build_brief_sheet(ws2, spec)

    wb.properties.title = spec.get("meta", {}).get("title", "")
    wb.properties.creator = "meeting-to-storyboard"
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)

    print(f"Saved: {out}")
    print(f"Sheet 1: {ws1.title}  ({len(spec.get('beats', []))} beats, status={spec.get('header', {}).get('status', '')})")
    print(f"Sheet 2: 決策與待確認")
    if warns:
        print("\nReadiness warnings:")
        for w in warns:
            print("  - " + w)
    else:
        print("\nNo readiness warnings.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
