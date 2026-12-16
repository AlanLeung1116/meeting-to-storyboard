#!/usr/bin/env python3
"""Parse a raw meeting transcript into a clean, timestamped timeline.

Supported inputs
----------------
* Zoom / Teams style .txt blocks:
      15:45:08 --> 15:45:10
      Host A: 我哋開始啦
* .srt / .vtt subtitles with "Speaker: text" lines (or speaker on its own line)
* Plain "Speaker: text" lines (no timestamps)

Outputs
-------
* JSON  : {"source", "duration_seconds", "speakers": [...], "segments": [...]}
* Markdown timeline: "[15:45:08] Host A: ..." (one line per merged turn)

Usage
-----
    python parse_transcript.py <transcript.txt> [--out-json parsed.json] [--out-md timeline.md]
                               [--merge-gap 4] [--max-chars 400]

The script is stdlib-only. Merging consecutive segments from the same speaker
(within --merge-gap seconds) makes the timeline much easier to read without
changing what was said. Never treat this output as a cleaned-up quote: ASR
errors stay in the text on purpose so downstream steps can flag them.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

TS_RANGE = re.compile(
    r"^\s*(?:(\d{1,2}):)?(\d{1,2}):(\d{2})(?:[.,](\d{1,3}))?\s*-->\s*"
    r"(?:(\d{1,2}):)?(\d{1,2}):(\d{2})(?:[.,](\d{1,3}))?\s*$"
)
SPEAKER_LINE = re.compile(r"^\s*([^:：\[\]<>]{1,48}?)\s*[:：]\s*(.*)$")
CUE_ID = re.compile(r"^\d+$")


def to_seconds(h: str | None, m: str, s: str, ms: str | None) -> float:
    total = int(h or 0) * 3600 + int(m) * 60 + int(s)
    if ms:
        total += int(ms.ljust(3, "0")) / 1000.0
    return float(total)


def fmt_ts(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 3600:02d}:{(sec % 3600) // 60:02d}:{sec % 60:02d}"


def looks_like_speaker(name: str) -> bool:
    name = name.strip()
    if not name or len(name) > 48:
        return False
    if re.search(r"[。！？!?，,；;]", name):
        return False
    if re.match(r"^(https?|www)\b", name, re.I):
        return False
    return True


def parse_blocks(text: str) -> list[dict]:
    """Parse timestamped blocks. Falls back to plain 'Speaker: text' lines."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    segments: list[dict] = []
    i = 0
    found_timestamp = False
    while i < len(lines):
        m = TS_RANGE.match(lines[i])
        if not m:
            i += 1
            continue
        found_timestamp = True
        start = to_seconds(m.group(1), m.group(2), m.group(3), m.group(4))
        end = to_seconds(m.group(5), m.group(6), m.group(7), m.group(8))
        i += 1
        # Collect the text block until the next timestamp or blank line.
        block: list[str] = []
        while i < len(lines) and not TS_RANGE.match(lines[i]):
            if lines[i].strip() == "":
                # A blank line ends the block only if the next non-blank line is a timestamp.
                j = i + 1
                while j < len(lines) and lines[j].strip() == "":
                    j += 1
                if j >= len(lines) or TS_RANGE.match(lines[j]):
                    i = j
                    break
                block.append("")
                i += 1
                continue
            block.append(lines[i].rstrip())
            i += 1
        speaker, body = "", ""
        # First non-empty line normally holds "Speaker: text".
        non_empty = [b for b in block if b.strip()]
        if non_empty:
            sm = SPEAKER_LINE.match(non_empty[0])
            if sm and looks_like_speaker(sm.group(1)):
                speaker = sm.group(1).strip()
                first_rest = sm.group(2).strip()
                rest = [b.strip() for b in block if b.strip() and b is not non_empty[0]]
                body = " ".join([first_rest] + rest).strip()
            else:
                body = " ".join(b.strip() for b in non_empty).strip()
        if body:
            segments.append(
                {"start": start, "end": max(end, start), "speaker": speaker or "Unknown", "text": body}
            )

    if found_timestamp:
        return segments

    # ---- Plain text fallback: "Speaker: text" ----
    current = None
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        sm = SPEAKER_LINE.match(line)
        if sm and looks_like_speaker(sm.group(1)):
            if current:
                segments.append(current)
            current = {"start": None, "end": None, "speaker": sm.group(1).strip(), "text": sm.group(2).strip()}
        elif current:
            current["text"] = (current["text"] + " " + line).strip()
        else:
            current = {"start": None, "end": None, "speaker": "Unknown", "text": line}
    if current:
        segments.append(current)
    return segments


def merge_segments(segments: list[dict], gap: float, max_chars: int) -> list[dict]:
    merged: list[dict] = []
    for seg in segments:
        if merged:
            prev = merged[-1]
            same = prev["speaker"] == seg["speaker"]
            timed = prev["start"] is not None and seg["start"] is not None
            close = timed and (seg["start"] - prev["end"]) <= gap
            short = len(prev["text"]) + len(seg["text"]) <= max_chars
            if same and (close or not timed) and short:
                prev["end"] = seg["end"] if seg["end"] is not None else prev["end"]
                prev["text"] = (prev["text"] + " " + seg["text"]).strip()
                prev["raw_count"] += 1
                continue
        item = dict(seg)
        item["raw_count"] = 1
        merged.append(item)
    return merged


def build(segments: list[dict]) -> dict:
    speakers: "OrderedDict[str, dict]" = OrderedDict()
    for s in segments:
        info = speakers.setdefault(s["speaker"], {"name": s["speaker"], "turns": 0, "talk_seconds": 0.0, "chars": 0})
        info["turns"] += 1
        info["chars"] += len(s["text"])
        if s["start"] is not None and s["end"] is not None:
            info["talk_seconds"] += max(0.0, s["end"] - s["start"])
    timed = [s for s in segments if s["start"] is not None]
    duration = 0.0
    if timed:
        duration = max(s["end"] for s in timed) - min(s["start"] for s in timed)
    for info in speakers.values():
        info["talk_seconds"] = round(info["talk_seconds"], 1)
        info["share"] = round(info["talk_seconds"] / duration, 3) if duration else None
    return {
        "duration_seconds": round(duration, 1),
        "duration_hms": fmt_ts(duration) if timed else None,
        "speakers": sorted(speakers.values(), key=lambda x: -x["talk_seconds"]),
        "segments": segments,
    }


def to_markdown(data: dict, title: str) -> str:
    out = [f"# Timeline — {title}", ""]
    if data.get("duration_hms"):
        out.append(f"- 長度：{data['duration_hms']}｜片段：{len(data['segments'])}")
    out.append("- 講者（按發言時間）：" + "、".join(f"{s['name']}（{int(s['talk_seconds'])}s）" for s in data["speakers"]))
    out.append("")
    for s in data["segments"]:
        ts = fmt_ts(s["start"]) if s["start"] is not None else "--:--:--"
        text = s["text"].replace("\n", " ")
        out.append(f"[{ts}] {s['speaker']}: {text}")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Parse a meeting transcript into JSON + readable timeline.")
    ap.add_argument("transcript")
    ap.add_argument("--out-json", default="")
    ap.add_argument("--out-md", default="")
    ap.add_argument("--merge-gap", type=float, default=4.0, help="Merge same-speaker turns within N seconds (default 4).")
    ap.add_argument("--max-chars", type=int, default=420, help="Do not merge turns longer than this many characters.")
    ap.add_argument("--no-merge", action="store_true")
    args = ap.parse_args()

    path = Path(args.transcript)
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    raw = parse_blocks(text)
    segs = raw if args.no_merge else merge_segments(raw, args.merge_gap, args.max_chars)
    data = build(segs)
    data["source"] = str(path)
    data["raw_segment_count"] = len(raw)

    if args.out_json:
        Path(args.out_json).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.out_md:
        Path(args.out_md).write_text(to_markdown(data, path.stem), encoding="utf-8")

    # Console summary
    print(f"source           : {path.name}")
    print(f"raw segments     : {len(raw)}")
    print(f"merged turns     : {len(segs)}")
    if data["duration_hms"]:
        print(f"duration         : {data['duration_hms']}")
    print("speakers         :")
    for s in data["speakers"]:
        share = f"{s['share'] * 100:.1f}%" if s["share"] is not None else "n/a"
        print(f"  - {s['name']:<28} turns={s['turns']:<4} talk={int(s['talk_seconds']):>5}s ({share}) chars={s['chars']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
