---
name: meeting-to-storyboard
description: Turn a raw content-planning meeting transcript (Zoom / Teams / Otter / Google Meet .txt, .srt or .vtt; Cantonese-English code-mixed) into a decision-grade brief and a shoot-ready storyboard draft that follows the team's Storyboard workbook format (Format / Overall Content Idea / Hook Visual / Hook Spoken / Hook Text / Storyboard Ready? + Script / Script Audio Type / Visual Shot List / Details). Use when the user shares a meeting transcript, 會議紀錄, 逐字稿 or discussion notes about a content idea and wants more than a summary — a structured storyboard workflow, 分鏡, 拍攝流程, content plan, or asks to turn 討論 into storyboard / 內容規劃 / 會議轉 storyboard (e.g. a Top-10 ranking video, an awards-show format). Also use to gap-check or update an existing storyboard sheet against a new meeting.
agent_created: true
---

# Meeting → Storyboard

Convert one content idea discussed in a meeting into a structured, shootable storyboard draft and a decision ledger. This is **not** a meeting summary: the output is a draft the team can edit, argue with, and shoot from.

## What it produces

| File | Purpose |
| --- | --- |
| `01_會議Brief_<主題>.md` | One-minute brief + decisions / open questions / actions / parking lot / diff vs existing draft / ASR glossary |
| `02_Storyboard_<主題>.xlsx` | Sheet 1 in the team's exact storyboard layout; Sheet 2 `決策與待確認` |
| `03_Storyboard_Board.html` | Standalone visual board for review / print |
| `_source/storyboard_spec.json` | Machine-readable spec; edit and regenerate any time |
| `_source/transcript_parsed.json`, `transcript_timeline.md` | Parsed transcript with timestamps |
| `_source/existing_sheet*.json` | Extracted existing draft, when a workbook is provided |

Two non-negotiables:

1. **Traceability** — every script line, decision or diff is either tied to `timestamp + speaker` or explicitly flagged `會上提案` / `AI 建議`.
2. **No invention** — never guess a bottle name, price, date, cast member or decision. Uncertain names get `（待確認）` and go into a reference table, not into the locked script.

Write all deliverables in **Traditional Chinese with Cantonese written style**, matching the team's sheets (`我哋`, `嘅`, `唔好`, `邊支`), keeping production terms in English (Hook, CTA, A-roll, B-roll, transition, retention).

## Inputs

- **Required**: a meeting transcript file (`.txt`, `.srt`, `.vtt`, or pasted text). Zoom exports look like `HH:MM:SS --> HH:MM:SS` + `Speaker: text`. **A transcript alone is enough** — the team's storyboard template is bundled with the skill.
- **Optional**: the team's storyboard workbook (`.xlsx`). When supplied, the skill also aligns to the latest template conventions, matches the existing draft for the same topic and fills `draft_diffs`. When omitted, use the built-in template (`assets/storyboard-template.xlsx` + `assets/template-profile.json`) and skip the draft diff.
- **Optional**: shoot date, output folder. Infer from the transcript; only ask if truly absent.

## Workflow

Let `SKILL` be this skill's directory (`~/.workbuddy-ai/skills/meeting-to-storyboard`). Scripts need `openpyxl` (`pip install openpyxl` if missing).

### Step 1 — Parse the transcript

Run the parser instead of reading the raw file line by line. It merges same-speaker turns and gives talk-time stats.

```bash
python "$SKILL/scripts/parse_transcript.py" "<transcript>" \
  --out-json "<out>/_source/transcript_parsed.json" \
  --out-md   "<out>/_source/transcript_timeline.md"
```

Read the merged timeline end-to-end. Note who chairs, who owns the content decision, who drafts/shoots, and where the topic pivots.

### Step 2 — Read the existing workbook (only if one is provided)

**No workbook? Skip this step.** The layout, status enum, colours, column widths, audio-type vocabulary and `【…（拍攝前填）】` section patterns are already baked into `scripts/build_storyboard.py` and `assets/template-profile.json`; the blank template is `assets/storyboard-template.xlsx` (regenerate with `python "$SKILL/scripts/build_storyboard.py" --template --out ...`). Set `draft_diffs: []` and leave the "與現有草稿差異" block empty.

When a workbook **is** provided:

```bash
python "$SKILL/scripts/inspect_workbook.py" "<workbook.xlsx>" --list
python "$SKILL/scripts/inspect_workbook.py" "<workbook.xlsx>" --sheet "<name or index>" --out "<out>/_source/existing_sheet.json"
```

Identify three things:

1. **Template conventions** — header block, script table, pre-shoot `【…】` tables, statuses (`references/storyboard-schema.md`).
2. **Existing draft for the same content** — match by date/title among visible sheets (e.g. `12-18 題目 (Together)`); extract it.
3. **Recent sheets for tone** — read one or two to mirror phrasing and `Script Audio Type` vocabulary.

Never edit the source workbook. Generate a new file.

### Step 3 — Repair and normalise

Skim for ASR damage before extracting: repeated proper nouns, garbled English, wrong show/brand names, mis-attributed speakers. Build the glossary using the workbook as spelling ground truth. Follow `references/extraction-playbook.md` §3–4. Mark uncertain bottle names `（待確認）`.

### Step 4 — Build the decision ledger

Sort substantive turns into seven buckets (see `references/extraction-playbook.md` §2):

`已拍板／共識` · `提案中` · `被更正／否決` · `未決問題` · `行動項` · `停車場（其他條片）` · `製作經驗`

Rules: latest explicit correction wins (but log both sides when it contradicts an existing draft); unanswered questions are open questions; enthusiasm is not a decision. Every item carries `evidence` = `HH:MM:SS–HH:MM:SS Speaker`.

### Step 5 — Write `storyboard_spec.json`

Follow the schema and field rules in `references/storyboard-schema.md`. Build in this order:

1. **`header`** — `format`, `overall_content_idea`, `hook_visual`, `hook_spoken`, `hook_text`, `status`.
   Status: `Ready` only if no blockers; `Need Cast Input` if waiting on cast / selection answers; otherwise `Working`.
2. **`beats`** — one row per shot/edit unit: Hook → 開場說明 (only if rules/criteria/disclaimer needed) → 主體 → 中段 retention (if asked) → 結尾 → CTA. Each beat: `script`, `audio_type`, `visual`, `details`, `source`, `flag`.
3. **`hook_variants`** — 3 variants when the team tests hooks (one standard + two experimental); label each and keep spoken / visual / text.
4. **`extra_sections`** — pre-shoot fill-in tables (e.g. `【十強名單＋一句原因（拍攝前填）】`) and, if useful, a reference table of things mentioned but not confirmed.
5. **Ledger arrays** — `decisions`, `open_questions`, `actions`, `parking_lot`, `draft_diffs`, `glossary`, `production_notes`. If an existing draft was extracted (workbook supplied), write a `draft_diffs` row for every conflict or addition; otherwise leave `draft_diffs` as `[]`.
6. **`meta.readiness`** — score 0–100, one-line headline, blockers list (rubric in `storyboard-schema.md` §6).

Copy `assets/demo-storyboard-spec.json` as a complete, filled example before writing your own.

### Step 6 — Generate the outputs

```bash
python "$SKILL/scripts/build_storyboard.py" "<out>/_source/storyboard_spec.json" --out "<out>/02_Storyboard_<主題>.xlsx"
python "$SKILL/scripts/render_board.py"    "<out>/_source/storyboard_spec.json" --out "<out>/03_Storyboard_Board.html"
```

Resolve any readiness warnings that are real gaps (missing CTA, empty beat field, status/enum mismatch). Then write `01_會議Brief_<主題>.md` following `assets/brief-template.md`; its numbers and lists must match the spec and xlsx.

### Step 7 — QA before delivering

- [ ] Header fields filled; status consistent with blockers (no `Ready` with an open list).
- [ ] Beats cover Hook → 開場／規則 (if any) → 主體 → 結尾 → CTA; every beat shootable, each `source` filled.
- [ ] No invented bottle names / prices / dates; uncertain names are `（待確認）` in a reference table, not in the locked list.
- [ ] Proposals and AI additions are flagged, not disguised as decisions.
- [ ] Existing-draft conflicts appear in both `draft_diffs` and `open_questions`.
- [ ] Every open question has an owner and a due date.
- [ ] Workbook opens with two sheets, F2 dropdown intact, script table has 4 columns, cell comments present.
- [ ] HTML board opens and reads cleanly; brief matches spec.

## Final reply

Summarise in 3–5 lines: what was decided, the top blockers, and the file paths. Do not paste the whole brief into chat.

## Bundled resources

- `references/storyboard-schema.md` — workbook layout, field rules, status enum, audio-type vocabulary, JSON schema, readiness rubric.
- `references/extraction-playbook.md` — seven-bucket extraction, speaker roles, Cantonese/English ASR repair, beat archetypes, anti-patterns.
- `references/worked-example.md` — an illustrative demo run: what was hard, what was produced, judgements to copy.
- `assets/storyboard-template.xlsx` — blank team-format storyboard template (header block, 8 empty beat rows, F2 dropdown + colour rules). Regenerate with `build_storyboard.py --template`.
- `assets/template-profile.json` — machine-readable template conventions (columns, status enum + colours, audio-type vocabulary, pre-shoot section patterns, default beat skeleton) used when no workbook is supplied.
- `assets/demo-storyboard-spec.json` — complete filled demo spec (fictional data; also under `examples/`).
- `assets/brief-template.md` — structure for `01_會議Brief_<主題>.md`.
- `scripts/parse_transcript.py` — transcript → JSON + merged timeline.
- `scripts/inspect_workbook.py` — list / extract sheets from the Storyboard workbook (read-only).
- `scripts/build_storyboard.py` — spec → two-sheet xlsx in the team's format (or `--template` → blank template).
- `scripts/render_board.py` — spec → standalone HTML board.
