"""FIX-M9D015-READING-PUNCT-GUARD-001 — tests for the reading end-punct screen.

Behavior pinned, not implementation trivia:
- RP1 fires exactly when text carries a sentence-final mark and the reading's
  ending mark differs (missing OR different mark);
- clean rows (both end-marked identically, or text without a mark) never fire;
- trailing closers (」 etc.) are folded on both sides;
- end_mark is the unit used by the screen;
- a pack fixture with one bad row exits 1 and the --out jsonl carries the id.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check-ja-reading-punct.py"

_spec = importlib.util.spec_from_file_location("check_ja_reading_punct", SCRIPT)
assert _spec is not None and _spec.loader is not None
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def make_pack(rows):
    tmp = Path(tempfile.mkdtemp())
    pack = tmp / "ja-JP"
    (pack / "sentences").mkdir(parents=True)
    with (pack / "sentences" / "entries.jsonl").open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return pack


def row(i, text, reading):
    return {"id": f"ja.sent.t{i}", "text": text, "reading": reading}


class EndMark(unittest.TestCase):
    def test_plain_marks(self):
        self.assertEqual(mod.end_mark("こんにちは。"), "。")
        self.assertEqual(mod.end_mark("どうですか？"), "？")
        self.assertEqual(mod.end_mark("行け！"), "！")

    def test_no_mark(self):
        self.assertEqual(mod.end_mark("こんにちは"), "")
        self.assertEqual(mod.end_mark("ねこが います "), "")

    def test_closers_folded(self):
        self.assertEqual(mod.end_mark("「行きます。」"), "。")
        self.assertEqual(mod.end_mark("（昼）"), "")


class CheckPack(unittest.TestCase):
    def test_flags_missing_and_mismatched(self):
        pack = make_pack(
            [
                row(1, "これは ほんです。", "これは ほんです"),  # missing
                row(2, "いいですね。", "いいですね。"),  # clean
                row(3, "そうですか？", "そうですか。"),  # different mark
                row(4, "ねこが います", "ねこが います"),  # text bare: no rule
            ]
        )
        flags = mod.check_pack(pack)
        self.assertEqual([f["id"] for f in flags], ["ja.sent.t1", "ja.sent.t3"])

    def test_cli_exit_and_out(self):
        pack = make_pack([row(1, "さようなら。", "さようなら")])
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "flags.jsonl"
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(pack), "--out", str(out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 1, proc.stderr)
            lines = [json.loads(l) for l in out.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(lines), 1)
            self.assertEqual(lines[0]["id"], "ja.sent.t1")
            self.assertEqual(lines[0]["text_end"], "。")
            self.assertEqual(lines[0]["reading_end"], "")


class RepoPack(unittest.TestCase):
    def test_shipped_pack_is_clean(self):
        """Ratchet: the ja pack must stay free of the M9-D-015 class."""
        flags = mod.check_pack(ROOT / "languages" / "ja-JP")
        self.assertEqual(
            [f["id"] for f in flags],
            [],
            "sentence rows where text ends punctuated but reading does not "
            "(M9-D-015 class) — fix reading AND re-bake the audio row (K-65)",
        )


if __name__ == "__main__":
    unittest.main()
