#!/usr/bin/env python3
"""FIX-M9D015-READING-PUNCT-GUARD-001 — reading/`text` end-punctuation guard (ja).

Root cause this gate locks out: the generator/authoring pipeline emits sentence
rows whose `text` carries sentence-final punctuation (。！？) while the
`reading` field is left bare (M9-D-015 class: 7 rows fixed at row level in
FIX-M9-CONTENT-JA-001; this card's sweep over HEAD found 54 more, all in
sentences/entries.jsonl). Serving prefers `reading`, so the learner sees an
unpunctuated surface even though the written form is correct.

Rule RP1: a sentence row whose `text` ends (after trailing closers/quotes) with
a sentence-final mark must have a `reading` ending with one too. Closers that
wrap the mark (」』）…) are folded out on both sides before comparing, so
「行きます。」 vs 「行きます。-style pairs are judged on the mark itself.

The screen is a SIGNAL, not a verdict: `--out <jsonl>` records every flagged
row id for adjudication. Fixing a flagged row means appending the text's mark
to `reading` AND re-baking its audio row (crates/langpack/src/audit.rs
`media_text_not_declared_reading` ties the recorded fed-text to the declared
reading — K-65), so fixes are lane work, never a --fix flag here.

Usage: python3 scripts/check-ja-reading-punct.py [pack_dir] [--out flags.jsonl]
       (default pack_dir: languages/ja-JP)
Exit 0 = clean, 1 = violations.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

END_MARKS = "。！？"
CLOSERS = "」』）)"  # wrappers that may trail the end-mark on either side


def end_mark(surface: str) -> str:
    """The sentence-final mark of a surface, after folding trailing closers.

    Returns "" when the (closer-folded) surface ends without a mark.
    """
    s = surface.rstrip()
    while s and s[-1] in CLOSERS:
        s = s[:-1].rstrip()
    if s and s[-1] in END_MARKS:
        return s[-1]
    return ""


def iter_sentence_rows(pack_dir: Path):
    shard_dir = pack_dir / "sentences"
    for shard in sorted(shard_dir.glob("*.jsonl")):
        with shard.open(encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                if "text" in row and "reading" in row:
                    yield shard, lineno, row


def check_pack(pack_dir: Path):
    flags = []
    for shard, lineno, row in iter_sentence_rows(pack_dir):
        t_mark = end_mark(row["text"])
        if not t_mark:
            continue
        r_mark = end_mark(row["reading"])
        if r_mark != t_mark:
            flags.append(
                {
                    "id": row.get("id", ""),
                    "shard": str(shard),
                    "line": lineno,
                    "text_end": t_mark,
                    "reading_end": r_mark,
                    "text_tail": row["text"][-12:],
                    "reading_tail": row["reading"][-12:],
                }
            )
    return flags


def main(argv: list[str]) -> int:
    pack_dir = Path("languages/ja-JP")
    out = None
    args = argv[1:]
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i : i + 2]
    if args:
        pack_dir = Path(args[0])
    flags = check_pack(pack_dir)
    if out is not None:
        with out.open("w", encoding="utf-8") as fh:
            for f in flags:
                fh.write(json.dumps(f, ensure_ascii=False) + "\n")
    print(f"pack: {pack_dir}  flagged: {len(flags)}")
    for f in flags:
        print(
            f"  {f['id']} [{Path(f['shard']).name}:{f['line']}] "
            f"text ends {f['text_end']!r}, reading ends {f['reading_end']!r} "
            f"| {f['reading_tail']}"
        )
    return 1 if flags else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
