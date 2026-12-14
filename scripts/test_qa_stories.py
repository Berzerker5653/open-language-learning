#!/usr/bin/env python3
"""FIX-JA-STORIES-QA-BAND-001 — pins for tools/qa_stories.py band resolution
and the per-pack-script section gate.

Behavior pinned here:
  1. band falls back to the third dot-segment of the story id
     (ru.story.<band>.<slug>) — the RU convention, unchanged;
  2. an explicit `band:` key wins over the id segment;
  3. a story with neither fails unknown_band (the safety net stays armed);
  4. a pack whose sentence text carries no Cyrillic gets the RU-morphology
     vocab/stress sections gated off with a named `sections_skipped` NOTE
     (structural + band/budget checks still run).

Run with the REPO VENV — the tool imports pymorphy3 (see card protocol:
system python fails with ModuleNotFoundError, an env artifact, not a bug):
    .venv/bin/python -m unittest scripts/test_qa_stories.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                    "tools", "qa_stories.py")


def make_pack(root, stories, sentences):
    """stories: list of raw yaml doc strings; sentences: list of ids."""
    for sub in ("stories", "sentences", "lexicon"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
    with open(os.path.join(root, "sentences", "entries.jsonl"), "w",
              encoding="utf-8") as fh:
        for sid in sentences:
            fh.write('{"id": "%s", "text": "Сегодня день."}\n' % sid)
    for n, doc in enumerate(stories):
        with open(os.path.join(root, "stories", "s%02d.yaml" % n), "w",
                  encoding="utf-8") as fh:
            fh.write(doc)


def make_pack_text(root, stories, sentences, text):
    for sub in ("stories", "sentences", "lexicon"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
    with open(os.path.join(root, "sentences", "entries.jsonl"), "w",
              encoding="utf-8") as fh:
        for sid in sentences:
            fh.write('{"id": "%s", "text": %s}\n'
                     % (sid, __import__("json").dumps(text,
                                                      ensure_ascii=False)))
    for n, doc in enumerate(stories):
        with open(os.path.join(root, "stories", "s%02d.yaml" % n), "w",
                  encoding="utf-8") as fh:
            fh.write(doc)


def run_tool(root):
    p = subprocess.run([sys.executable, TOOL, "--pack", root],
                       capture_output=True, text=True)
    return p.returncode, p.stdout


class BandResolution(unittest.TestCase):
    def test_band_falls_back_to_id_segment(self):
        with tempfile.TemporaryDirectory() as d:
            make_pack(d, ["id: ru.story.a1.one\nstatus: draft\ntitle: One\n"
                          "sentences:\n- ru.sent.one\n"], ["ru.sent.one"])
            rc, out = run_tool(d)
            self.assertEqual(rc, 0, out)
            self.assertIn("(a1)", out)
            self.assertNotIn("sections_skipped", out)

    def test_explicit_band_key_wins_over_id(self):
        # id segment would be "zz" (no budget -> unknown_band FAIL); only a
        # tool honoring the band key can pass.
        with tempfile.TemporaryDirectory() as d:
            make_pack(d, ["id: ru.story.zz.override\nstatus: draft\n"
                          "band: a1\ntitle: Override\nsentences:\n"
                          "- ru.sent.one\n"], ["ru.sent.one"])
            rc, out = run_tool(d)
            self.assertEqual(rc, 0, out)
            self.assertIn("(a1)", out)

    def test_no_band_anywhere_still_fails(self):
        # ja-style id (no band segment) and no band key: the unknown_band
        # ERROR safety net must stay armed.
        with tempfile.TemporaryDirectory() as d:
            make_pack_text(d, ["id: ja.story.noband\nstatus: draft\n"
                               "title: NoBand\nsentences:\n- ja.sent.one\n"],
                           ["ja.sent.one"], "これは本です。")
            rc, out = run_tool(d)
            self.assertEqual(rc, 1, out)
            self.assertIn("unknown_band", out)


class PackScriptGate(unittest.TestCase):
    def test_non_cyrillic_pack_names_the_skip(self):
        # ja ids carry no band segment; band comes from the explicit key,
        # and the RU-morphology sections are skipped with a named NOTE.
        with tempfile.TemporaryDirectory() as d:
            make_pack_text(d, ["id: ja.story.read\nstatus: draft\nband: a1\n"
                               "title: Read\nsentences:\n- ja.sent.one\n"],
                           ["ja.sent.one"], "これは本です。")
            rc, out = run_tool(d)
            self.assertEqual(rc, 0, out)
            self.assertIn("(a1)", out)
            self.assertIn("sections_skipped", out)

    def test_cyrillic_pack_runs_the_sections(self):
        with tempfile.TemporaryDirectory() as d:
            make_pack(d, ["id: ru.story.a1.two\nstatus: draft\ntitle: Two\n"
                          "sentences:\n- ru.sent.one\n"], ["ru.sent.one"])
            rc, out = run_tool(d)
            self.assertEqual(rc, 0, out)
            self.assertNotIn("sections_skipped", out)


if __name__ == "__main__":
    unittest.main()
