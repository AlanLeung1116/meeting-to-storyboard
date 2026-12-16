# Extraction Playbook — 從討論到可拍 Storyboard

This is the thinking method behind `meeting-to-storyboard`. Read it before extracting
from a transcript. The goal is **not** a meeting summary; it is a set of decisions and
a draft the team can shoot from (or argue with).

## 1. Why a summary is not enough

A summary says what people talked about. A storyboard needs:

- **What was decided** (and by whom) vs what was only floated;
- **What is still unknown** and who must answer before the shoot;
- **A beat-by-beat structure** with visuals, audio type and notes;
- **A diff** against whatever draft already exists.

Every field in the output must be traceable to a timestamp + speaker, or explicitly
labelled `AI 建議`. If you cannot trace it, it is a question, not a line in the script.

## 2. Seven buckets

Tag every substantive turn as one of these before writing anything:

| Bucket | What it is | Typical Cantonese / English cues |
| --- | --- | --- |
| **已拍板 / 共識** | Explicit decision, or a proposal nobody objects to after the chair confirms | 「就咁定」「不如…」「一於」「我哋今次係…」「排名不分先後」「最緊要係…」 + no later reversal |
| **提案中** | Idea with support but no closure | 「可唔可以」「會唔會」「不如試下」「我想到的」「例如」「或者」 |
| **被更正 / 否決** | Explicit correction or rejection | 「唔係」「誤會咗少少」「我唔認同」「唔好」「唔需要」「唔係交俾…」 |
| **未決問題** | Question raised, answered vaguely or deferred | 「睇下點」「今日晏啲先 conclude」「未定」「要再傾」「later」 |
| **行動項** | Someone is to do something | 「會後我同 X finalize」「你哋…」「聽日…」「星期五拍」「交俾 X」 |
| **停車場** | Good idea explicitly parked for another video | 「呢個會係另外一條片」「下一條」「遲啲先」「另一樣嘢」 |
| **製作經驗** | Learnings from past shoots / trials, not decisions for this video | 「琴日試過」「上次」「數據」「skip rate」「views」「retention」 |

Rules:

- **Latest explicit correction wins**, but record both sides in `draft_diffs` or
  `open_questions` when the correction contradicts an existing draft.
- A question from the chair that nobody answers is an **open question**, not a decision.
- Enthusiastic discussion is not a decision. If no one closed it, it stays a proposal.
- Numbers/dates are decisions only when stated as such (`12-18 拍`, `25 款收窄到 10 款`).

## 3. Who is who

- **Chair / facilitator**: sets agenda, asks "how do we make this work", assigns
  follow-ups, keeps time. Their "can try" often means "proposal accepted for testing",
  not final format.
- **Content owners / on-camera leads**: make the content calls, hold the final list,
  correct misconceptions. Their explicit statements are decisions.
- **Cast / production**: storyboard drafting, shooting, editing, trial data, channel
  ops. Their input is usually constraints, production learnings, or proposals.
- **Zoom display names can be wrong or duplicated.** Keep the raw label and add a
  `glossary` entry when mapping to a real name. Never silently rename speakers in
  evidence.

## 4. Repairing ASR (especially Cantonese / code-mixed)

Zoom/Teams transcripts of Cantonese + English are noisy: homophones, dropped words,
English words rendered as gibberish, names mangled. Handle in this order:

1. **Domain glossary first.** Skim the whole transcript and list repeated proper nouns
   and jargon. Build the correct forms from the team's workbook (`Storyboard ...xlsx`
   sheet names and content are the ground truth for spelling: brand names, show names,
   A-roll, CTA, cast labels, etc.).
2. **Use context, not sound alone.** E.g. a product name mangled into a homophone only
   makes sense once you pair it with the category words spoken around it; a show name
   can be both a real reference and an ASR form of the team's own title.
3. **Mark confidence.** In `glossary` note `（待確認）` when a name is a guess. In the
   script write `（名稱）` rather than a guessed name.
4. **Never copy garbled ASR into `Script`.** Script lines are what the team will say;
   paraphrase cleanly in Cantonese written style, or quote only clear lines.
5. **Keep evidence honest.** Evidence quotes the timestamp + speaker of the raw turn,
   even if the quote in the brief is cleaned.

Common traps: two hosts' names swapped or duplicated in display names; brand name
transcribed three different ways; English product names rendered as unrelated English
words; numbers written as Chinese homophones.

## 5. Turning the ledger into a storyboard

Use the team's beat archetypes (check existing sheets for tone):

1. **Hook** — often 3 variants (the team likes testing 3 hooks: one standard
   face-to-camera + subtitles, two with extra elements). Put them in `hook_variants`
   and reference them in the first beats.
2. **開場說明 / 規則** — only if the concept needs a rule, criteria, or disclaimer
   (e.g. 排名不分先後 + 評選因子). Keep it to a few seconds; use a graphic.
3. **主體 beats** — one per item / question / round. Script, audio type, visual,
   details. Keep each beat ~4–6 seconds unless the meeting says otherwise.
4. **中段 retention 位** — a tease, twist, or preview if the meeting asked for one.
   If nobody specified it, mark the beat `AI 建議`.
5. **結尾 / 晒冷** — summary card or line-up that viewers can screenshot.
6. **CTA** — one clear question + Follow. Prefer easy-to-answer questions
   (「你嘅第一位係邊個？」over「同唔同意？」).

For each beat fill:

- `audio_type` from the team's vocabulary (`A-roll（兩人）＋旁白`, `B-roll`, `CTA`, …);
- `visual` as a shot a camera operator can set up (framing, action, props, overlay);
- `details` with timing, edit notes, on-screen stickers, and **why** if useful;
- `source` = timestamp range + speaker(s); `flag` = `會上提案` / `AI 建議` when not decided.

Anything the meeting left open goes to `open_questions` with `owner` + `due`, not into
the script as if it were settled. Pre-shoot unknowns (final list, cast answers) go
into `extra_sections` as blank tables the team fills before the shoot.

## 6. Comparing with the existing draft

When the workbook already has a sheet for the same content:

1. Extract it with `inspect_workbook.py --sheet "<name>"`.
2. Match fields: Format, Overall Content Idea, hooks, beats, pre-shoot tables, status.
3. For each meaningful difference write a `draft_diffs` row: what the draft says, what
   the meeting said, a suggested handling, and the evidence.
4. Typical differences: new rule/criteria added, ranking vs no-ranking, extra hook
   variants, cast naming, CTA wording, pre-shoot table columns.

Do not overwrite the existing sheet. The new workbook is a proposal; the team decides
whether to replace or merge.

## 7. Anti-patterns

- A chronological "he said / she said" summary with no decisions.
- Inventing names, prices, dates or cast names to fill gaps.
- Treating a floated idea as agreed; or hiding disagreement to make the draft neat.
- Writing essay-length `Details`; the team wants 1–2 short lines per cell.
- Copying ASR garbage into `Script` or quoting garbled Cantonese as a hook line.
- Giving `Ready` when a blocker (e.g. the final top-10 list) is still open.
- Ignoring the existing draft, or conversely rewriting it without flagging conflicts.
