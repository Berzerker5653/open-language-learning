#!/usr/bin/env python3
"""Unit tests for the bake-bestof take-selection duration cap.

FIX-M3-CONTENT-RU-002 RUN 5: bake-bestof.grade() omitted qa-asr's duration
cap, so stretched takes passed at K and then failed the production re-gate.
These tests pin the cap into take selection (GATE INTEGRITY: a gate change
must carry its own test).
"""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bb = _load("bake_bestof", REPO / "scripts/bake-bestof.py")


def write_wav(path: Path, seconds: float, rate: int = 24000) -> None:
    n = int(seconds * rate)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x00" * n)


class DurationCapTakeSelection(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_stretched_word_clip_rejected(self):
        # 1-vowel word-only cap is 1.0 s (qa-asr.duration_cap tiers).
        wav = self.dir / "w.wav"
        write_wav(wav, 1.9)
        rej = bb.take_within_duration_cap(wav, "е́щё", "ru")
        self.assertIsNotNone(rej)
        self.assertEqual(rej["stage"], "duration")
        self.assertIn("duration-suspect", rej["reasons"][0])

    def test_short_word_clip_passes(self):
        wav = self.dir / "ok.wav"
        write_wav(wav, 0.6)
        self.assertIsNone(bb.take_within_duration_cap(wav, "е́щё", "ru"))

    def test_sentence_cap_scales_with_vowels(self):
        # Sentence text keeps the flat 1.3+0.45*vowels ramp (ё counts):
        # 11 vowels -> 6.25 s cap. 6.0 s fits, 7.0 s must reject.
        wav_ok = self.dir / "s_ok.wav"
        write_wav(wav_ok, 6.0)
        text = "Сего́дня хо́лодно, на́дену пальто́."
        self.assertIsNone(bb.take_within_duration_cap(wav_ok, text, "ru"))
        wav_bad = self.dir / "s_bad.wav"
        write_wav(wav_bad, 7.0)
        self.assertIsNotNone(bb.take_within_duration_cap(wav_bad, text, "ru"))

    def test_unreadable_header_falls_through(self):
        wav = self.dir / "junk.wav"
        wav.write_bytes(b"not a wav")
        self.assertIsNone(bb.take_within_duration_cap(wav, "е́щё", "ru"))


if __name__ == "__main__":
    unittest.main()
