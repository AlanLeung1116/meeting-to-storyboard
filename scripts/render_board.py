#!/usr/bin/env python3
"""Render storyboard_spec.json into a standalone, print-friendly HTML board.

Usage
-----
    python render_board.py storyboard_spec.json --out board.html

No external assets, no JavaScript. Open in any browser, share, or print to PDF.
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

STATUS_CLASS = {
    "Ready": "ready",
    "Need Cast Input": "cast",
    "Working": "working",
    "Video Done": "done",
}


def esc(text) -> str:
    return html.escape(str(text if text is not None else ""))


def nl(text) -> str:
    return esc(text).replace("\n", "<br>")


CSS = """
:root{
  --paper:#F5F1E8; --card:#FFFDF8; --ink:#1E1A15; --muted:#6E6457; --line:#E2D8C7;
  --seal:#8E2F23; --gold:#A5823A; --indigo:#2C3857; --green:#2E6B4F; --amber:#9A6118;
  --soft:#EFE8DA;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);
  font-family:"Noto Sans TC","PingFang HK","Microsoft JhengHei","Hiragino Sans CNS",system-ui,-apple-system,"Segoe UI",sans-serif;
  line-height:1.6;font-size:15px;}
.page{max-width:1180px;margin:0 auto;padding:36px 28px 64px;}
.eyebrow{font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:var(--gold);font-weight:700;margin:0 0 10px;}
header.top{border-bottom:2px solid var(--ink);padding-bottom:22px;margin-bottom:28px;display:grid;grid-template-columns:1fr 300px;gap:28px;align-items:end;}
h1{font-size:38px;line-height:1.15;margin:0 0 12px;letter-spacing:.01em;font-weight:800;}
.sub{color:var(--muted);font-size:13.5px;margin:0;}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;}
.chip{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);background:var(--card);
  border-radius:999px;padding:4px 12px;font-size:12.5px;color:var(--ink);}
.chip b{font-weight:700;}
.badge{display:inline-block;border-radius:999px;padding:3px 12px;font-size:12px;font-weight:700;letter-spacing:.02em;border:1px solid transparent;}
.badge.ready{background:#E3F1E8;color:var(--green);border-color:#BBDCC6;}
.badge.cast{background:#FBEED6;color:var(--amber);border-color:#EAD2A2;}
.badge.working{background:#ECE9E2;color:#4B453B;border-color:#D6CFC2;}
.badge.done{background:#E1EAF5;color:var(--indigo);border-color:#BFD0E6;}
.readiness{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;}
.readiness .top{display:flex;justify-content:space-between;align-items:baseline;}
.readiness .score{font-size:30px;font-weight:800;letter-spacing:-.02em;}
.readiness .label{font-size:12px;letter-spacing:.12em;color:var(--muted);text-transform:uppercase;font-weight:700;}
.bar{height:7px;border-radius:99px;background:var(--soft);margin:10px 0 10px;overflow:hidden;}
.bar > i{display:block;height:100%;background:linear-gradient(90deg,var(--seal),var(--gold));border-radius:99px;}
.readiness ul{margin:8px 0 0;padding-left:18px;font-size:12.5px;color:var(--muted);}
.readiness li{margin:2px 0;}
h2{font-size:13px;letter-spacing:.18em;text-transform:uppercase;color:var(--seal);font-weight:800;margin:0 0 14px;display:flex;align-items:center;gap:10px;}
h2::after{content:"";height:1px;background:var(--line);flex:1;}
section{margin:34px 0 0;}
.grid-hooks{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;}
.hook{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;position:relative;}
.hook .tag{font-size:11.5px;font-weight:800;letter-spacing:.08em;color:var(--gold);text-transform:uppercase;}
.hook h3{margin:4px 0 10px;font-size:16px;}
.hook .quote{font-size:15px;font-weight:600;border-left:3px solid var(--seal);padding-left:10px;margin:0 0 10px;}
.kv{font-size:13px;color:var(--muted);margin:6px 0 0;}
.kv b{color:var(--ink);font-weight:700;font-size:11.5px;letter-spacing:.06em;display:block;margin-bottom:1px;}
.layout{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:26px;align-items:start;}
.beat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px 14px;margin-bottom:12px;position:relative;}
.beat .head{display:flex;align-items:center;gap:10px;margin-bottom:8px;flex-wrap:wrap;}
.beat .num{width:28px;height:28px;border-radius:50%;background:var(--ink);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:12.5px;font-weight:800;flex:none;}
.beat .audio{font-size:11.5px;font-weight:700;border-radius:999px;padding:2px 10px;background:var(--soft);color:#3E362B;border:1px solid var(--line);}
.beat .flag{font-size:11px;font-weight:700;border-radius:999px;padding:2px 9px;background:#FBEDE9;color:var(--seal);border:1px solid #EBC7BE;}
.beat .script{font-size:15.5px;font-weight:700;margin:0 0 10px;}
.beat .row{display:grid;grid-template-columns:62px 1fr;gap:10px;font-size:13.5px;padding:5px 0;border-top:1px dashed var(--line);}
.beat .row span.k{color:var(--muted);font-size:11.5px;font-weight:700;letter-spacing:.08em;padding-top:2px;}
.beat .row.ai{background:#FFF8EF;margin:4px -8px 0;padding:7px 8px 7px;border-radius:8px;border-top:1px solid #F0E2CB;}
.side .box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin-bottom:14px;}
.side h3{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin:0 0 10px;}
.side ol,.side ul{margin:0;padding-left:18px;}
.side li{margin:0 0 9px;font-size:13.5px;}
.side li b{display:block;font-weight:700;}
.side li .meta{display:block;color:var(--muted);font-size:12px;margin-top:2px;}
.q-item{border-left:3px solid var(--gold);padding:2px 0 2px 10px;margin-bottom:11px;font-size:13.5px;}
.q-item b{display:block;}
.q-item .meta{color:var(--muted);font-size:12px;margin-top:2px;}
.diff{border-top:1px solid var(--line);padding-top:9px;margin-top:9px;font-size:13px;}
.diff:first-child{border-top:0;padding-top:0;margin-top:0;}
.diff .f{font-weight:800;font-size:12px;color:var(--seal);}
.diff p{margin:3px 0;}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:13.5px;}
th{background:var(--soft);text-align:left;font-size:12px;letter-spacing:.05em;padding:9px 12px;border-bottom:1px solid var(--line);}
td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top;}
tr:last-child td{border-bottom:0;}
.table-wrap{border-radius:12px;overflow:auto;}
.pill{display:inline-block;background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:1px 8px;font-size:12px;}
footer{margin-top:40px;border-top:1px solid var(--line);padding-top:14px;color:var(--muted);font-size:12px;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;}
@media (max-width:900px){header.top{grid-template-columns:1fr}.layout{grid-template-columns:1fr}h1{font-size:30px}}
@media print{
  body{background:#fff;font-size:12px}
  .page{max-width:none;padding:0}
  .beat,.hook,.box,.readiness{break-inside:avoid;box-shadow:none}
  h2{margin-top:18px}
  a{color:inherit;text-decoration:none}
}
"""


def render(spec: dict) -> str:
    meta = spec.get("meta", {})
    header = spec.get("header", {})
    readiness = meta.get("readiness", {})
    status = header.get("status", "")
    status_cls = STATUS_CLASS.get(status, "working")

    chips = []
    if meta.get("shoot_date"):
        chips.append(f'<span class="chip"><b>拍攝日</b> {esc(meta["shoot_date"])}</span>')
    if meta.get("meeting"):
        chips.append(f'<span class="chip"><b>會議</b> {esc(meta["meeting"])}</span>')
    chips.append(f'<span class="badge {status_cls}">Storyboard Ready? {esc(status)}</span>')

    score = readiness.get("score", "—")
    blockers = readiness.get("blockers", [])
    blocker_html = "".join(f"<li>{esc(b)}</li>" for b in blockers)

    parts: list[str] = []
    parts.append(f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta.get("title", "Storyboard"))}｜Storyboard Board</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
<header class="top">
  <div>
    <p class="eyebrow">Storyboard Board</p>
    <h1>{esc(meta.get("title", ""))}</h1>
    <p class="sub">{nl(header.get("overall_content_idea", ""))}</p>
    <div class="chips">{"".join(chips)}</div>
  </div>
  <div class="readiness">
    <div class="top"><span class="label">拍前準備度</span><span class="score">{esc(score)}%</span></div>
    <div class="bar"><i style="width:{max(0, min(100, int(score) if str(score).isdigit() else 0))}%"></i></div>
    <div style="font-size:12.5px;color:var(--muted)">{esc(readiness.get("headline", ""))}</div>
    {f'<ul>{blocker_html}</ul>' if blockers else ''}
  </div>
</header>
""")

    # Hook variants
    variants = spec.get("hook_variants", [])
    if variants:
        cards = []
        for i, v in enumerate(variants):
            tag = f"Hook {chr(65 + i)}" if not v.get("label") else v.get("label")
            note_bits = []
            if v.get("text"):
                note_bits.append(f'<div class="kv"><b>HOOK TEXT</b>{nl(v["text"])}</div>')
            if v.get("note"):
                note_bits.append(f'<div class="kv"><b>備註</b>{nl(v["note"])}</div>')
            if v.get("source"):
                note_bits.append(f'<div class="kv"><b>依據</b>{esc(v["source"])}</div>')
            cards.append(f"""<article class="hook">
  <div class="tag">{esc(tag)}</div>
  <p class="quote">{nl(v.get("spoken", ""))}</p>
  <div class="kv"><b>HOOK VISUAL</b>{nl(v.get("visual", ""))}</div>
  {"".join(note_bits)}
</article>""")
        parts.append(f'<section><h2>Hook 版本</h2><div class="grid-hooks">{"".join(cards)}</div></section>')

    # Main layout: beats + sidebar
    beats_html = []
    for i, b in enumerate(spec.get("beats", []), 1):
        flag = f'<span class="flag">{esc(b["flag"])}</span>' if b.get("flag") else ""
        details = ""
        if b.get("details"):
            details = f'<div class="row"><span class="k">備註</span><div>{nl(b["details"])}</div></div>'
        if b.get("source"):
            details += f'<div class="row"><span class="k">依據</span><div>{esc(b["source"])}</div></div>'
        beats_html.append(f"""<article class="beat">
  <div class="head"><span class="num">{i:02d}</span><span class="audio">{esc(b.get("audio_type", ""))}</span>{flag}</div>
  <p class="script">{nl(b.get("script", ""))}</p>
  <div class="row"><span class="k">畫面</span><div>{nl(b.get("visual", ""))}</div></div>
  {details}
</article>""")

    decisions = "".join(
        f'<li><b>{esc(d.get("item", ""))}</b>{nl(d.get("detail", ""))}<span class="meta">{esc(d.get("evidence", ""))}</span></li>'
        for d in spec.get("decisions", [])
    )
    questions = "".join(
        f'<div class="q-item"><b>{esc(q.get("question", ""))}</b>{nl(q.get("why", ""))}'
        f'<span class="meta">{esc("｜".join(x for x in [("負責：" + q["owner"]) if q.get("owner") else "", ("期限：" + q["due"]) if q.get("due") else "", q.get("evidence", "")] if x))}</span></div>'
        for q in spec.get("open_questions", [])
    )
    actions = "".join(
        f'<li><b>{esc(a.get("action", ""))}</b><span class="meta">{esc("｜".join(x for x in [("負責：" + a["owner"]) if a.get("owner") else "", ("期限：" + a["due"]) if a.get("due") else "", a.get("evidence", "")] if x))}</span></li>'
        for a in spec.get("actions", [])
    )
    diffs = "".join(
        f'<div class="diff"><div class="f">{esc(d.get("field", ""))}</div>'
        f'<p><span class="pill">現有草稿</span> {nl(d.get("existing", ""))}</p>'
        f'<p><span class="pill">會上講法</span> {nl(d.get("meeting", ""))}</p>'
        f'<p><span class="pill">建議</span> {nl(d.get("suggestion", ""))}</p></div>'
        for d in spec.get("draft_diffs", [])
    )
    parking = "".join(
        f'<li><b>{esc(p.get("idea", ""))}</b>{nl(p.get("note", ""))}<span class="meta">{esc(p.get("evidence", ""))}</span></li>'
        for p in spec.get("parking_lot", [])
    )

    side_blocks = []
    if decisions:
        side_blocks.append(f'<div class="box"><h3>會上已拍板</h3><ol>{decisions}</ol></div>')
    if questions:
        side_blocks.append(f'<div class="box"><h3>未決問題（拍前要答）</h3>{questions}</div>')
    if actions:
        side_blocks.append(f'<div class="box"><h3>行動項</h3><ul>{actions}</ul></div>')
    if diffs:
        side_blocks.append(f'<div class="box"><h3>與現有草稿差異</h3>{diffs}</div>')
    if parking:
        side_blocks.append(f'<div class="box"><h3>其他點子（停車場）</h3><ul>{parking}</ul></div>')

    parts.append(f"""<section>
  <h2>Storyboard 流程</h2>
  <div class="layout">
    <div>{''.join(beats_html)}</div>
    <aside class="side">{''.join(side_blocks)}</aside>
  </div>
</section>""")

    # Pre-shoot tables
    for sec in spec.get("extra_sections", []):
        headers = sec.get("headers", [])
        rows = sec.get("rows", [])
        if headers:
            thead = "<tr>" + "".join(f"<th>{esc(h)}</th>" for h in headers) + "</tr>"
            n = max(1, len(headers))
            tbody = "".join(
                "<tr>" + "".join(f"<td>{nl(row[i]) if i < len(row) else ''}</td>" for i in range(n)) + "</tr>"
                for row in rows
            )
            table_html = f'<div class="table-wrap"><table><thead>{thead}</thead><tbody>{tbody}</tbody></table></div>'
        else:
            table_html = '<div class="table-wrap"><table><tbody>' + "".join(
                f"<tr><td>{nl(r[0] if r else '')}</td></tr>" for r in rows
            ) + "</tbody></table></div>"
        parts.append(f'<section><h2>{esc(sec.get("title", ""))}</h2>{table_html}</section>')

    glossary = spec.get("glossary", [])
    if glossary:
        rows = "".join(
            f'<tr><td>{esc(g.get("heard", ""))}</td><td><b>{esc(g.get("correct", ""))}</b></td><td>{esc(g.get("note", ""))}</td></tr>'
            for g in glossary
        )
        parts.append(f'<section><h2>轉錄用語修正</h2><div class="table-wrap"><table><thead><tr><th>聽錯／原文</th><th>正確寫法</th><th>備註</th></tr></thead><tbody>{rows}</tbody></table></div></section>')

    parts.append(f"""<footer>
  <span>{esc(meta.get("prepared_note", ""))}</span>
  <span>由 meeting-to-storyboard 產生｜{esc(meta.get("shoot_date", ""))}</span>
</footer>
</div>
</body>
</html>""")
    return "\n".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render a storyboard spec into a standalone HTML board.")
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(spec), encoding="utf-8")
    print(f"Saved: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
