# Storyboard Workbook Schema

The team's workbook contains one worksheet per video idea. This file documents the
layout, vocabulary and writing rules that generated storyboards must follow so a draft
can be pasted straight into the workbook or reviewed side-by-side with existing sheets.

The layout below is **bundled with the skill** — `assets/storyboard-template.xlsx` is a
blank workbook in exactly this format, `assets/template-profile.json` holds the same
conventions in machine-readable form, and `scripts/build_storyboard.py` writes it from
scratch. You do **not** need the workbook to generate a storyboard; supply it only when
you also want an existing-draft diff (`draft_diffs`) or the latest tone examples.

## 1. Sheet conventions

- **One sheet = one video / storyboard.**
- **Sheet name**: `M-D 題目 (Cast／Owner)` — e.g. `12-18 題目 (Together)`,
  `12-18 題目二 (主持 A 或主持 B)`, `TBC - 題目`. Keep it ≤ 31 characters.
- Active ideas are **visible**; old ones are hidden. Do not modify the source workbook —
  produce a new file (`build_storyboard.py`) and let the team copy the sheet in.
- **Freeze panes**: row 1 (`A2`).

## 2. Fixed layout (top block)

| Cell | Header | Meaning |
| --- | --- | --- |
| A1 | `Format` | Format label + cast, e.g. `Interview／One Person`, `Ranking／Forced Ranking Game（Together＋旁白）`, `Breakdown／Explainer（主持 B 問、主持 A 答）` |
| B1 | `Overall Content Idea` | Concept, mechanic/rules, why viewers care, length. 2–5 short paragraphs separated by line breaks |
| C1 | `Hook Visual` | What the camera sees in the first 3 seconds |
| D1 | `Hook Spoken` | The exact opening line(s), in 「」 |
| E1 | `Hook Text` | On-screen title / text overlay |
| F1 | `Storyboard Ready?` | One of `Working` / `Ready` / `Need Cast Input` / `Video Done` (dropdown in F2) |

Row 2 holds the values. A2:F2 use the light purple fill `#E4DFEC`; F2 is bold.
Row 3 is a spacer. Column widths: A 35, B 26.2, C 28, D 33.2, E 19.2, F 15.8.

### Status meanings

| Status | Use when |
| --- | --- |
| `Working` | Direction agreed, but the storyboard still has structural gaps (missing beats, hooks, or facts) |
| `Need Cast Input` | Structure is usable, but it cannot be shot until cast/selection answers arrive (e.g. which 10 items make the list, which hosts appear) |
| `Ready` | Header + beats + pre-shoot list are complete; a crew could shoot from it today |
| `Video Done` | Shot / published |

## 3. Script table

Row 4 headers: `Script` | `Script Audio Type` | `Visual Shot List` | `Details`.
Rows start at row 5, one beat per row, in shooting / edit order.

| Column | What to write | Example |
| --- | --- | --- |
| `Script` | What is said or what happens. Use `旁白：「…」`, `主持 A、B：「…」`, `（自然出現）…`; keep lines speakable | `旁白：「第一款：（項目名）」\n主持 A、B（一句）：「（8 字內入選原因）」` |
| `Script Audio Type` | Reuse the team's vocabulary: `A-roll`, `A-roll（兩人）`, `A-roll（主持 A＋主持 B）＋旁白`, `旁白`, `Voice Over`, `B-roll`, `B-roll＋旁白`, `CTA`, `字幕卡`, `A-roll＋音效` | `A-roll（主持 A＋主持 B）＋旁白` |
| `Visual Shot List` | Framing, action, props, post-production overlays | `產品由鏡頭外彈出；商標特寫＋「01」數字貼紙` |
| `Details` | Timing, editing notes, sticker/graphic instructions, warnings, rationale | `每款約 4–6 秒；原因一句講晒` |

Optional **pre-shoot tables** follow after a blank row, titled with `【…】`:

- `【旁白讀出次序（拍攝前填）】` → columns `項目名（旁白讀）`, `拍攝時記低：擺第幾位`
- `【Cast 填（拍攝前）】` → checklist lines such as `主持 A 下集題目：`
- For meeting-to-storyboard drafts use `【十強名單＋一句原因（拍攝前填）】`
  with columns `出場序`, `項目名`, `一句入選原因（8 字內）`, `對應評選因子`.

## 4. Writing rules

1. **Traditional Chinese, Cantonese written style** — match the existing sheets:
   `我哋`, `嘅`, `唔好`, `咁樣`, `邊支`. Keep production terms in English:
   Hook, CTA, A-roll, B-roll, transition, retention, trial reels.
2. **Short and shootable.** Every beat is one shot / one edit unit. Split long
   monologues into several beats. Reasons for a listed item: **8 characters or fewer**
   (`冬天最期待`, `送禮最有面`).
3. **Concrete visuals.** "雪櫃前中景：兩人企喺排名板後面" beats "nice shot".
4. **No invented facts.** If a name, date, price or decision is not in the
   transcript, write `（名稱）`, `（待確認）` or put it in open questions. Never turn
   an ASR guess into a fact.
5. **Separate what was decided from what was proposed.** Put proposals in the beat's
   comment flag (`會上提案`, `AI 建議`) and explain them in the brief; the clean sheet
   only carries the storyboard itself.
6. **Traceability.** `build_storyboard.py` writes `source` and `flag` as cell comments
   on column A. Always fill `source` with timestamp + speaker(s), e.g.
   `16:22:22–16:23:45 主持 A`.

## 5. `storyboard_spec.json`

`build_storyboard.py` and `render_board.py` read the same JSON. Only `header` and
`beats` are required.

```json
{
  "meta": {
    "title": "2026 十大必食街頭小食",
    "sheet_name": "12-18 2026十大必食街頭小食 (主持 A＋主持 B)",
    "shoot_date": "2026-12-18（五）",
    "meeting": "2026-12-16 內容規劃會議",
    "prepared_note": "AI 草稿｜由會議逐字稿整理，未經人手核對",
    "readiness": { "score": 60, "headline": "…", "blockers": ["…"] }
  },
  "header": {
    "format": "…", "overall_content_idea": "…", "hook_visual": "…",
    "hook_spoken": "…", "hook_text": "…", "status": "Need Cast Input"
  },
  "beats": [
    { "script": "…", "audio_type": "…", "visual": "…", "details": "…",
      "source": "16:22:22–16:23:45 主持 A", "flag": "會上提案" }
  ],
  "hook_variants": [
    { "label": "Hook A｜司儀開場", "spoken": "…", "visual": "…", "text": "…", "note": "…", "source": "…" }
  ],
  "extra_sections": [
    { "title": "【十強名單＋一句原因（拍攝前填）】", "headers": ["出場序", "項目名", "一句入選原因（8 字內）", "對應評選因子"], "rows": [["第 1 款", "", "", ""]] }
  ],
  "decisions":       [{ "item": "…", "detail": "…", "evidence": "16:23:14 主持 A" }],
  "open_questions":  [{ "question": "…", "why": "…", "owner": "…", "due": "…", "evidence": "…" }],
  "actions":         [{ "action": "…", "note": "…", "owner": "…", "due": "…", "evidence": "…" }],
  "parking_lot":     [{ "idea": "…", "note": "…", "evidence": "…" }],
  "draft_diffs":     [{ "field": "…", "existing": "…", "meeting": "…", "suggestion": "…", "evidence": "…" }],
  "glossary":        [{ "heard": "…", "correct": "…", "note": "…" }],
  "production_notes":[{ "note": "…", "evidence": "…" }]
}
```

Notes:

- `header.status` must be one of the four enum values. `Need Cast Input` is the right
  default when the draft depends on cast answers or an unfinalised list.
- `flag` is free text but start with `會上提案` or `AI 建議` when the beat was not
  explicitly agreed in the meeting.
- `hook_variants` renders as a `【Hook 版本（拍攝時試 3 個）】` table in the sheet and
  as cards on the HTML board.
- `extra_sections` renders after the beats; keep headers to 4 columns or fewer.
- Sheet 2 (`決策與待確認`) is built from `decisions`, `open_questions`, `actions`,
  `parking_lot`, `draft_diffs`, `glossary`, `production_notes`. Leave an array empty
  rather than deleting the key. `draft_diffs` stays `[]` when no workbook was supplied
  (the "05｜與現有 Storyboard 草稿差異" block then prints `（無）`).

## 6. Readiness rubric（準備度）

Score 0–100, then set the status. It is a communication tool, not maths — be honest.

| Area | Weight | Full marks when… |
| --- | --- | --- |
| 核心方向（Format / Idea / Hook） | 30 | All three are specific, consistent, and traceable to the meeting |
| 流程覆蓋（beats） | 25 | Hook → 開場說明 → 主體 → 結尾 → CTA all present; each beat shootable |
| 拍前資料 | 20 | Top-10 list / cast answers / reasons / props are complete |
| Hook 版本 | 10 | 3 variants with spoken + visual + text |
| 未決問題管理 | 15 | Every blocker has an owner + deadline; none are hidden in the script |

Status mapping: ≥ 85 and no blockers → `Ready`; otherwise `Need Cast Input` if the
remaining blockers are cast/selection answers, else `Working`.
