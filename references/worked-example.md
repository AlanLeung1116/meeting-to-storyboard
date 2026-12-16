# Worked example — from a planning call to a shootable storyboard (demo)

This walkthrough uses the fictional demo in `assets/demo-storyboard-spec.json`
(topic: `2026 十大必食街頭小食`, hosts `主持 A` / `主持 B`) so you can see what a
finished run looks like without any real meeting content. Generated outputs are under
`examples/demo_十大必食街頭小食/`.

## What the input looked like

- A ~60-minute Cantonese/English planning call: a chair, a content owner, two on-camera
  hosts, plus production. Lots of tangents before the topic was forced back to the
  shoot date.
- **Heavy ASR noise**: homophones for the show title, the brand name written three
  different ways, English product names rendered as unrelated English words.
- **A live correction**: the chair assumed a ranked countdown (第 10 位 → 第 1 位); the
  content owner corrected him — the awards-show reference has no ranking, the ten are
  a set.
- **Existing draft conflict**: the team's current sheet for the same shoot is a
  "Ranking／Forced Ranking Game" where the hosts rank the ten live — in tension with
  the "排名不分先後" correction.

## What the skill produced

1. **`01_會議Brief_十大必食街頭小食.md`** — one-minute brief, decisions with evidence,
   open questions with owners/deadlines, actions, parking-lot ideas, diffs against the
   existing draft, ASR glossary, production notes.
2. **`02_Storyboard_2026十大必食街頭小食.xlsx`**
   - Sheet `12-18 2026十大必食街頭小食 (主持 A＋主持 B)`: team layout, 6 beats,
     3 hook variants, a blank `【十強名單＋一句原因（拍攝前填）】` table, status
     `Need Cast Input`, dropdown + colour coding on F2, evidence comments on each beat.
   - Sheet `決策與待確認`: the decision ledger above.
3. **`03_Storyboard_Board.html`** — one-page visual board (hooks, beats, decisions,
   open questions, diffs, pre-shoot tables) for review or print.

## Key judgements to copy

- **Status = `Need Cast Input`**, not `Ready`: the top-10 list and one-line reasons are
  finalised by the content owners *after* the meeting; the criteria list has two
  competing versions; one-video vs two-part is undecided.
- **Separate decided vs proposed**: "ranking-free, comprehensive Top 10, one sentence
  per item, both hosts together" are decisions; "two parts", "countdown visual",
  "pop-out transitions", "MC opening" are flagged as proposals; the mid-video retention
  beat is flagged `AI 建議`.
- **Don't invent names**: names heard through ASR go into a *reference* table with
  `（待確認）` and timestamps, never prefilled into the top-ten list.
- **Readiness around 60%**: direction and beats are solid; pre-shoot data, criteria
  wording, hook scripts and length are not locked.

## Re-running the demo

```bash
SKILL=~/.workbuddy-ai/skills/meeting-to-storyboard
DEMO=$SKILL/assets/demo-storyboard-spec.json

python "$SKILL/scripts/build_storyboard.py" "$DEMO" --out 02_Storyboard_demo.xlsx
python "$SKILL/scripts/render_board.py"    "$DEMO" --out 03_Storyboard_Board.html
```

With a real transcript, start one step earlier:

```bash
python "$SKILL/scripts/parse_transcript.py" transcript.txt \
  --out-json _source/transcript_parsed.json --out-md _source/transcript_timeline.md
# write _source/storyboard_spec.json, then run the two commands above on it
```
