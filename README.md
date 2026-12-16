# meeting-to-storyboard

A [WorkBuddy](https://www.workbuddy.cn) skill that turns a raw content-planning meeting transcript (Zoom / Teams / Otter / Google Meet `.txt`, `.srt`, `.vtt`; Cantonese–English code-mixed) into a **decision ledger** and a **shoot-ready storyboard draft** — not another meeting summary.

You give it a transcript. It gives you back a brief, a storyboard workbook in your team's template, and a one-page visual board.

## What it produces

| File | Purpose |
| --- | --- |
| `01_會議Brief_<主題>.md` | One-minute brief + decisions / open questions / actions / parking lot / diff vs existing draft / ASR glossary |
| `02_Storyboard_<主題>.xlsx` | Sheet 1 in the team's storyboard layout (header block + `Script / Script Audio Type / Visual Shot List / Details` table + `【…（拍攝前填）】` tables); Sheet 2 `決策與待確認` |
| `03_Storyboard_Board.html` | Standalone visual board for review / print |
| `_source/storyboard_spec.json` | Machine-readable spec — edit and regenerate any time |
| `_source/transcript_parsed.json`, `transcript_timeline.md` | Parsed transcript with timestamps |
| `_source/existing_sheet*.json` | Extracted existing draft, when a workbook is provided |

**Transcript in, storyboard out.** The storyboard template is bundled with the skill (`assets/storyboard-template.xlsx` + `assets/template-profile.json`), so you do **not** need to attach your Storyboard workbook every time. Attach it only when you also want a diff against an existing draft for the same topic.

Two non-negotiables:

1. **Traceability** — every script line, decision or diff is tied to `timestamp + speaker`, or explicitly flagged `會上提案` / `AI 建議`.
2. **No invention** — uncertain names, prices, dates or cast get `（待確認）` and go into a reference table, never into the locked list.

## Repo layout

```
SKILL.md                      skill definition & workflow (repo root = skill folder)
scripts/
  parse_transcript.py         transcript (.txt/.srt/.vtt) → JSON + merged timeline
  inspect_workbook.py         list / extract sheets from a Storyboard workbook (read-only)
  build_storyboard.py         storyboard_spec.json → two-sheet xlsx (or --template → blank template)
  render_board.py             storyboard_spec.json → standalone HTML board
references/
  storyboard-schema.md        workbook layout, field rules, status enum, audio-type vocabulary, readiness rubric
  extraction-playbook.md      seven-bucket extraction, speaker roles, ASR repair, beat archetypes, anti-patterns
  worked-example.md           demo walkthrough: what was hard, judgements to copy
  standalone-prompt.md        how to run the workflow with any chat LLM + the Python scripts (no WorkBuddy)
assets/
  storyboard-template.xlsx      blank template (header block, 8 empty beat rows, F2 dropdown + colour rules)
  template-profile.json         template conventions in machine-readable form
  demo-storyboard-spec.json     complete filled spec (fictional data)
  brief-template.md             structure for the brief
examples/
  demo_十大必食街頭小食/          demo output: brief, xlsx, HTML board, spec (fictional content)
dist/
  meeting-to-storyboard.zip   packaged skill, ready to share / install
```

## Install

**Option A — clone straight into your skills folder** (the repo root is the skill):

```bash
git clone https://github.com/AlanLeung1116/meeting-to-storyboard.git \
  ~/.workbuddy-ai/skills/meeting-to-storyboard
```

On Windows (PowerShell), clone into `C:\Users\<you>\.workbuddy-ai\skills\meeting-to-storyboard`.

**Option B — import the zip**: download `dist/meeting-to-storyboard.zip` and unzip it into `~/.workbuddy-ai/skills/`.

Requirements: Python 3.9+ and `openpyxl` (`pip install openpyxl`).

## Use

In chat, point the agent at the transcript — that is all that is required:

> 幫我將呢份會議逐字稿轉成 storyboard：`<transcript.txt>`。

Want a diff against the current draft? Add the workbook:

> 幫我將呢份會議逐字稿轉成 storyboard：`<transcript.txt>`，我哋用嘅 storyboard 係 `<Storyboard xxx.xlsx>`。

The skill will: parse the transcript → (if given) read the existing storyboard template / draft → build the seven-bucket decision ledger → write `storyboard_spec.json` → generate Brief, xlsx and HTML board.

Manual pipeline (advanced):

```bash
SKILL=~/.workbuddy-ai/skills/meeting-to-storyboard

python "$SKILL/scripts/parse_transcript.py" "transcript.txt" --out-json _source/transcript_parsed.json --out-md _source/transcript_timeline.md
python "$SKILL/scripts/inspect_workbook.py" "Storyboard.xlsx" --list
python "$SKILL/scripts/inspect_workbook.py" "Storyboard.xlsx" --sheet "12-18 題目 (Together)" --out _source/existing_sheet.json
python "$SKILL/scripts/build_storyboard.py" "_source/storyboard_spec.json" --out "02_Storyboard_主題.xlsx"
python "$SKILL/scripts/render_board.py" "_source/storyboard_spec.json" --out "03_Storyboard_Board.html"

# regenerate the blank template any time
python "$SKILL/scripts/build_storyboard.py" --template --out "$SKILL/assets/storyboard-template.xlsx"
```

## Using it without WorkBuddy

You do **not** need WorkBuddy to benefit from this repo:

- **Just want the template?** Open `assets/storyboard-template.xlsx` in Excel / WPS / Google Sheets — it is a blank, ready-to-fill storyboard in the team layout (header block, beat rows, status dropdown + colours).
- **Want the full workflow?** The extraction is a written method, not code: paste `SKILL.md`, `references/extraction-playbook.md`, `references/storyboard-schema.md`, `assets/template-profile.json` and your transcript into **any chat LLM** (ChatGPT, Claude, Gemini, …) and ask for a `storyboard_spec.json`; then run the plain Python scripts to produce the xlsx and HTML board. Step-by-step instructions and a copy-paste prompt are in [`references/standalone-prompt.md`](references/standalone-prompt.md).
- **Using another agent that supports Agent Skills?** Copy the repo into that tool's skills folder (e.g. `~/.claude/skills/meeting-to-storyboard`) and adjust the `SKILL` path inside `SKILL.md` to match. The scripts themselves are tool-agnostic (Python 3.9+ and `openpyxl` only).

## Demo — 2026 十大必食街頭小食 (fictional)

Files under [`examples/demo_十大必食街頭小食/`](examples/demo_十大必食街頭小食/). Everything in the demo — transcript, hosts, decisions, timestamps — is made up for illustration.

- **Decided**: awards-show packaging; **排名不分先後** (the content owner corrected the chair's countdown assumption); comprehensive top 10 first; one reason per item (≤8 chars); both hosts on camera together; criteria stated up front; test 3 hooks.
- **Main blockers**: top-10 list + one-line reasons not finalised; criteria described as 3 vs 4 factors; single episode vs two parts; hook choice and who delivers them → readiness 60%, status `Need Cast Input`.
- **Conflict caught against the existing draft**: the current sheet is a *Ranking / Forced Ranking Game* (hosts rank 1–10 live), which clashes with 排名不分先後; it also lacks the opening criteria and the 3 hooks. Logged in both `draft_diffs` and `open_questions`.
- **ASR repairs**: homophone show-title → correct title; 咖喱魚旦 → 咖喱魚蛋; 雞旦仔 → 雞蛋仔.

## Notes

- Generated workbooks are proposals; the skill never edits your source workbook.
- Demo data is fictional; no real meeting content is included in this repository.
- The workflow and template vocabulary are tuned for Cantonese-written production notes with English production terms (Hook, CTA, A-roll, B-roll). Adapt `assets/template-profile.json` if your team uses different column names or statuses.

## License

[MIT](LICENSE)
