# Standalone prompt — use this skill without WorkBuddy

A WorkBuddy skill is just two things: a written workflow (`SKILL.md` + `references/`) and plain Python scripts. If you don't use WorkBuddy, you can still get the same output by pairing **any chat LLM** (ChatGPT, Claude, Gemini, …) with the scripts in this repo.

## What you need

- Python 3.9+ with `openpyxl` (`pip install openpyxl`)
- this repo downloaded / cloned
- your meeting transcript (`.txt`, `.srt`, `.vtt`, or pasted text)

## Steps

1. **Parse the transcript** (optional but recommended — gives the LLM a clean timeline):

   ```bash
   python scripts/parse_transcript.py "transcript.txt" \
     --out-json _source/transcript_parsed.json --out-md _source/transcript_timeline.md
   ```

2. **Ask any chat LLM to write the spec.** Paste the prompt below, attaching `SKILL.md`, `references/extraction-playbook.md`, `references/storyboard-schema.md`, `assets/template-profile.json` and the transcript (or `_source/transcript_timeline.md`). Save the reply as `_source/storyboard_spec.json`.

3. **Generate the files:**

   ```bash
   python scripts/build_storyboard.py _source/storyboard_spec.json --out "02_Storyboard_<主題>.xlsx"
   python scripts/render_board.py    _source/storyboard_spec.json --out "03_Storyboard_Board.html"
   ```

   `build_storyboard.py` validates the spec and prints readiness warnings — paste those back to the LLM and ask it to fix the spec, then re-run.

4. **Brief (optional):** ask the LLM to write `01_會議Brief_<主題>.md` using `assets/brief-template.md`, with numbers matching the spec.

## Copy-paste prompt

```text
You are running the "meeting-to-storyboard" workflow.

Attached:
1. SKILL.md — the workflow to follow
2. references/extraction-playbook.md — how to extract decisions from the transcript
3. references/storyboard-schema.md — the storyboard_spec.json schema and writing rules
4. assets/template-profile.json — the team's storyboard template conventions
5. The meeting transcript (timeline with timestamps and speakers)

Task: read everything, then output ONE thing only — a valid storyboard_spec.json
that follows the schema in storyboard-schema.md, in Traditional Chinese with
Cantonese written style (keep production terms in English).

Hard rules:
- Every script line, decision and diff carries "source"/"evidence" = timestamp + speaker,
  or is explicitly flagged "會上提案" / "AI 建議".
- Never invent names, prices, dates or cast. Uncertain names → "（待確認）" in a
  reference table (extra_sections), never in the locked list.
- Latest explicit correction wins; unanswered questions go to open_questions with
  owner + due; enthusiasm is not a decision.
- No workbook is attached, so set "draft_diffs": [].
- Fill meta.readiness (0–100, headline, blockers) and header.status per the rubric.

Output format: a single ```json code block containing only the spec (no commentary).
```
