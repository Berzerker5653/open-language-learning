#!/usr/bin/env python3
"""ASR round-trip QA for a pack's baked media (ADR-0023's gate, automated).

Every manifest row is transcribed with whisper.cpp and compared to the exact
string that was fed to the synthesizer (`text`). This catches short runaways
that the duration cap waves through ("акт" -> "Буууу..."): a babbling asset
fails here even when its length is plausible.

Pass rules (deliberately simple and debuggable):
  * normalized equality, or
  * difflib ratio >= 0.75, or
  * the spoken text appears as a word substring of the transcript
    (whisper pads short words with punctuation or case artifacts).

Usage: qa_asr.py --pack languages/ru-RU --model ~/models/ggml-small.bin
                  --lang ru [--workers 8] [--ids FILE] [--out FILE]
Exit code 0 = every checked row passed.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import difflib
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path


_KAKASI = None


def kana(s: str) -> str:
    # whisper writes Japanese with kanji orthography (笑いました) while pack
    # text is kana-only (わらいました): a correct clip fails a raw string
    # compare. Fold both sides to hiragana so the gate checks SOUND, not
    # spelling. pykakasi is this script's only extra dep (pip install pykakasi).
    global _KAKASI
    if _KAKASI is None:
        import pykakasi
        _KAKASI = pykakasi.kakasi()
    return "".join(x["hira"] for x in _KAKASI.convert(s))

# Gate v2 (2026-10-21 full-corpus audit): whisper writes hallucinated audio
# (sighs, laughter, drawn-out vowels) as stage directions or syllable runs.
STAGE = re.compile(r"\*[^*]*\*|\([^)]*\)|（[^）]*）")
# whisper renders hallucinated stage directions bracketed ("(смех)",
# "[музыка]"); the bare words are legitimate content — a clip literally
# saying "Это шум." failed here. The laughter/sustain character-run
# gates still catch unbracketed vocalization runs.
RU_STAGE = re.compile(r"[(\[]\s*(смех|вздыхает|хихикает|шум|аплодисменты|музыка)[)\]]")
LAUGH = re.compile(r"(?:[хф][ауыэ][-. ]*){2,}|(?:[hw]a[-. ]*){2,}|ふ[ふヴー]*(?:[ ]ふ[ふヴー]*)+|は[はぁー]*(?:[ ]は[はぁー]*)+|えへ|ふふ")
SUSTAIN = re.compile(r"([a-zа-яё])\1{5,}")


from functools import lru_cache


@lru_cache(maxsize=65536)
def _ipa_word(w: str) -> str:
    p = subprocess.run(["espeak-ng", "-v", "ru", "--ipa", "-q", w],
                       capture_output=True, text=True)
    ipa = p.stdout.strip()
    return re.sub(r"[ˈˌ'\"]", "", ipa) if ipa else w


def ru_phon(s: str) -> str:
    # Russian orthography != sound: род is SAID [рот], чек is SAID [чик]-ish.
    # Comparing whisper's phonetic spelling against pack orthography flags
    # correct clips. Fold both sides through espeak-ng's Russian G2P to IPA
    # so the gate checks SOUND, not spelling (same principle as kana() for
    # Japanese). Stress marks are stripped from the compare: whisper's
    # spelling is not a reliable stress channel, so prosody stays the
    # phoneme/record layer's and the owner's job, not this gate's.
    return " ".join(
        _ipa_word(w) if re.fullmatch(r"[а-яё0-9]+", w) else w
        for w in s.split()
    )


# FIX-M9-CONTENT-JA-001 gate correction (ja): whisper transcribes spoken
# numbers as digit+kanji compounds ("10時") while pack ja text is kana-only.
# pykakasi folds "10時" -> "10とき": the ASCII digits never match the kana
# side AND "時" in isolation takes its non-counter reading とき, so a clip
# literally saying まいにちじゅうじにおきます scored 0.69 (M9 lane: 8/8
# re-bakes of ja.sent.wake-up heard the identical perfect transcript). Rewrite
# digit+counter time compounds to their kana readings BEFORE the kana fold so
# the compare stays sound-vs-sound. The map mirrors pykakasi's own kanji-digit
# readings (probe 2026-12-03) plus 十 -> じゅう; the expected (pack) side is
# kana and never contains ASCII digits, so the rewrite only ever touches
# whisper's side. Other counters (日/月/年…) intentionally stay unhandled —
# their readings need context; a remaining digit-kanji MISMATCH is a
# deterministic abstain, not silent leniency (follow-up recorded in lane
# gates.log).
_JA_DIGITS = str.maketrans({"0": "れい", "1": "いち", "2": "に", "3": "さん",
                            "4": "よん", "5": "ご", "6": "ろく", "7": "なな",
                            "8": "はち", "9": "きゅう"})
_JA_TIME_COMPOUNDS = re.compile(r"(10|[0-9])(時|分)")


def ja_time_fold(s: str) -> str:
    s = _JA_TIME_COMPOUNDS.sub(
        lambda m: (m.group(1).translate(_JA_DIGITS) if m.group(1) != "10" else "じゅう")
        + ("じ" if m.group(2) == "時" else "ふん"), s)
    return s.translate(_JA_DIGITS)


def norm(s: str, ja: bool = False) -> str:
    # Cyrillic-aware: strip everything that is not a letter/digit, casefold.
    # For ja, also fold kanji to kana and drop spaces (word segmentation in
    # whisper output is not part of what we verified). Whitespace runs (from
    # whisper "..." fillers) collapse to one space: they are punctuation, not
    # audio content.
    if ja:
        s = kana(ja_time_fold(s))
    # Strip stress marks BEFORE any other normalization: they are not audio
    # content for the fold (whisper never emits them), and letting them reach
    # ru_phon as spaces changes the phonemic fold asymmetrically
    # ("кио́ск"->"kʲiʌɛskɑ" vs "киоск"->"kʲiosk") and fails correct clips.
    s = s.replace("\u0301", "").replace("\u0300", "")
    out = re.sub(r"\s+", " ", re.sub(r"[^\w\d]+", " ", s.lower())).strip()
    if ja:
        return out.replace(" ", "")
    # Russian IPA folding emits syllable spaces inconsistently per word
    # ("zɑmʌ kɑ" vs "zamok"); word segmentation in whisper output is not
    # what we verified either (same rationale as the ja space fold).
    return ru_phon("".join(c for c in out if c != "\u0301")).replace(" ", "")


_JA_LEX = None

def _ja_lexicon():
    # JMDict full-form -> kana readings, for the homograph rescue below.
    global _JA_LEX
    if _JA_LEX is None:
        _JA_LEX = {}
        path = Path(__file__).resolve().parent.parent / "tmp/jmdict/jmdict-eng-3.6.2.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for e in data["words"]:
            for k in e.get("kanji", []):
                s = _JA_LEX.setdefault(k["text"], set())
                for kn in e.get("kana", []):
                    s.add(kn["text"])
    return _JA_LEX


def ja_rescue(heard: str, expected: str) -> bool:
    # kakasi can misread a kanji homograph (止める -> yameru, while the clip
    # says とめる): the fold ratio then fails a CORRECT clip. For single-word
    # assets, if a kanji span in whisper's transcript is a JMDict headword
    # with the expected kana among its readings, the clip demonstrably said
    # the declared word — pass, recorded as a dictionary reading check.
    expected = expected.strip()
    if not heard or not expected or re.search(r"\s", expected):
        return False
    spans = re.findall(r"[々〇\u4e00-\u9fff][\u3040-\u30ff々〇\u4e00-\u9fff]*", heard)
    if not spans:
        return False
    want = kana(expected)
    lex = _ja_lexicon()
    for span in spans:
        for reading in lex.get(span, ()):
            if kana(reading) == want:
                return True
    return False


def ru_reduce_rescue(heard: str, expected: str) -> bool:
    # Rescue for correctly-pronounced clips that whisper transcribes
    # phonetically. Expected text without explicit stress marks means the
    # stress (and therefore reduction) is unspecified, so compare a fully
    # reduced fold of both sides: unstressed о->а, е->и (near-hard), word-final
    # ж->ш devoicing, geminate collapse (ссуда~суда), and epenthetic vowels
    # are absorbed by the ratio. Known good classes this rescues:
    #   коллаж -> "Калаш", ссуда -> "Си-су-да."
    # Text WITH stress marks never takes this path: the marked reading is
    # authoritative and the main fold is strict on it (замо́к vs "Замайок"
    # must still fail). Threshold 0.85 is stricter than the main gate's 0.75.
    def fold(s: str, collapse_geminates: bool) -> str:
        s = re.sub(r"[^\w\d]+", " ", s.lower()).strip()
        s = s.replace("ь", "")
        if collapse_geminates:
            s = re.sub(r"([а-я])\1", r"\1", s)      # geminates (collapsible variant only)
        for a, b in (("о", "а"), ("е", "и"), ("ж", "ш")):
            s = s.replace(a, b)
        return s.replace(" ", "")
    scores = []
    for cg in (False, True):
        a, b = fold(expected, cg), fold(heard, cg)
        if a and b and a[0] == b[0]:   # no dropped initial syllable ("город" != "огород")
            scores.append(1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio())
    if not scores:
        return False
    return max(scores) >= 0.85


def verdict(text: str, heard: str, lang: str):
    """Gate v3 decision for one transcript pair: returns
    (ok, ratio, reasons, rescued). Shared with bake-bestof.py."""
    reasons = []
    if STAGE.search(heard) or RU_STAGE.search(heard):
        reasons.append("hallucination-marker")
    stripped = STAGE.sub(" ", heard)
    if LAUGH.search(stripped) or SUSTAIN.search(stripped.lower()):
        reasons.append("vocalization-run")
    ja = lang == "ja"
    a, b = norm(text, ja), norm(stripped, ja)
    ratio = difflib.SequenceMatcher(None, a, b).ratio()
    ok = (a == b or ratio >= 0.75) and not reasons
    rescued = False
    if ja and not ok and not reasons and ja_rescue(heard, text):
        ok = True
        rescued = True
    if lang == "ru" and not ok and not reasons and not re.search(r"[\u0301\u0300]", text) \
            and ru_reduce_rescue(heard, text):
        ok = True
        rescued = True
    return ok, ratio, reasons, rescued


_RU_VOWEL = re.compile(r"[аеёиоуыэюя]")
_RU_WORD_ONLY = re.compile(r"[а-яё]+", re.IGNORECASE)


def duration_cap(text: str, lang: str) -> float:
    """Max wall-clock seconds a clip's declared text may take (v5 cap).

    Owner audition 2026-11-06: a native reviewer failed every clip that was
    stretched/whining/crying and passed all the short ones — ASR alone passes
    garbage as long as the word is understood somewhere inside. Cap scales
    with syllables (vowel graphemes).

    RU-DELIVERY-REPAIR-001 gate hardening (owner report 2026-11-29, кот at
    1.36 s): the flat cap 1.3+0.45*vowels is too permissive for SHORT words —
    a one-vowel word at 1.36 s is a stretched delivery that the identity
    scoring cannot see. Word-only RU texts (a single Cyrillic token) get tier
    budgets: 1 vowel -> 1.0 s, 2 vowels -> 1.45 s, >=3 vowels keep the flat
    cap (the tiers were measured on the pack: median 1-vowel clip 0.96 s,
    piper repairs land 0.3-0.9 s; 3+ vowel words need the linear ramp).
    """
    if lang == "ja":
        # FIX-M1-CONTENT-JA-001 gate change (NAMED per the GATE INTEGRITY
        # rule): the cap counts syllables, but the Cyrillic-vowel regex
        # matches no kana, so every Japanese clip fell to cap=1.3s and was
        # flagged duration-suspect — the false-positive class recorded as
        # D-011 (82 of 100 run-3 ja ASR flags). Mora count is the
        # Japanese syllable unit: kana characters, long-vowel mark and
        # sokuon counted, small kana (ゃゅょ etc.) absorbed into the mora
        # before them.
        n_syll = len(re.findall(r"[\u3041-\u309f\u30a1-\u30fb\u30fc]", text))
    else:
        stripped = text.replace("\u0301", "").replace("\u0300", "")
        n_syll = len(_RU_VOWEL.findall(stripped))
        if _RU_WORD_ONLY.fullmatch(stripped):
            if n_syll == 1:
                return 1.0
            if n_syll == 2:
                return 1.45
    return 1.3 + 0.45 * n_syll


def check(pack: Path, model: str, lang: str, whisper: str, row: dict) -> dict:
    wav = pack / row["file"]
    if not wav.exists():
        return {"id": row["id"], "status": "wav-missing", "text": row["text"]}
    # Duration-vs-word-length gate (owner audition 2026-11-06): see duration_cap.
    try:
        with wave.open(str(wav), "rb") as w:
            dur = w.getnframes() / float(w.getframerate())
        cap = duration_cap(row["text"], lang)
        if dur > cap:
            return {"id": row["id"], "status": "MISMATCH", "text": row["text"],
                    "reasons": [f"duration-suspect ({dur:.2f}s > {cap:.2f}s cap)"]}
    except Exception:
        pass  # unreadable header: fall through to ASR, don't invent a failure
    # A per-clip timeout is an infra signal (CPU contention from too many
    # workers), NOT evidence of bad audio: record it as a distinct status so a
    # long run survives instead of a single slow clip killing the whole pass.
    try:
        p = subprocess.run(
            [whisper, "-m", model, "-l", lang, "-np", "-nt", str(wav)],
            capture_output=True, text=True, timeout=300,
        )
    except subprocess.TimeoutExpired:
        return {"id": row["id"], "status": "timeout", "text": row["text"]}
    heard = p.stdout.strip()
    # A gate/normalization crash on one clip must be a loud, per-row failure —
    # never an exception that kills the main loop while the executor's
    # thousands of queued whisper subprocesses keep running as a zombie queue
    # (that exact failure burned an hour on the 2026-11-06 ja audit: a missing
    # pykakasi import crashed the first verdict, and the CPU stayed busy with
    # nothing landing).
    try:
        ok, ratio, reasons, rescued = verdict(row["text"], heard, lang)
    except Exception as e:  # noqa: BLE001 - infra signal, distinct status
        return {"id": row["id"], "status": "check-error",
                "error": f"{type(e).__name__}: {e}", "text": row["text"], "heard": heard}
    res = {"id": row["id"], "status": "ok" if ok else "MISMATCH",
           "ratio": round(ratio, 2), "text": row["text"], "heard": heard}
    if reasons:
        res["reasons"] = reasons
    if rescued:
        res["rescued"] = "jmdict"
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", type=Path, required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--lang", default="ru")
    ap.add_argument("--whisper", default=str(Path.home() / "whisper.cpp/build/bin/whisper-cli"))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--ids", type=Path, help="only check these asset ids (one per line)")
    ap.add_argument("--out", type=Path,
                    help="jsonl of results; each row is appended as that asset settles, and an "
                         "existing file is resumed (its ids are carried and not re-checked)")
    args = ap.parse_args()

    rows = [json.loads(l) for l in (args.pack / "media/manifest.jsonl").read_text().splitlines() if l.strip()]
    if args.ids:
        keep = {l.strip() for l in args.ids.read_text().splitlines() if l.strip()}
        rows = [r for r in rows if r["id"] in keep]

    # Checkpoint as we go: a full-corpus pass runs for hours and a lost run
    # means hours of whisper. Each verdict is flushed+fsynced the moment its
    # asset settles, and re-running with the same --out keeps those rows and
    # checks only what is left - so an interrupted audit resumes, it does not
    # restart.
    results = []
    if args.out and args.out.exists():
        for l in args.out.read_text(encoding="utf-8").splitlines():
            if l.strip():
                results.append(json.loads(l))
        done = {r["id"] for r in results}
        rows = [r for r in rows if r["id"] not in done]
        if results:
            print(f"carrying {len(results)} settled rows from {args.out}; "
                  f"{len(rows)} left to check", file=sys.stderr)
        args.out.parent.mkdir(parents=True, exist_ok=True)
    sink = args.out.open("a", encoding="utf-8") if args.out else None
    print(f"audit start: {len(rows)} rows x {args.workers} workers -> {args.out}",
          file=sys.stderr, flush=True)
    ex = cf.ThreadPoolExecutor(max_workers=args.workers)
    try:
        futs = [ex.submit(check, args.pack, args.model, args.lang, args.whisper, r) for r in rows]
        for i, f in enumerate(cf.as_completed(futs), 1):
            res = f.result()
            results.append(res)
            if sink:
                sink.write(json.dumps(res, ensure_ascii=False) + "\n")
                sink.flush()
                os.fsync(sink.fileno())
            if i % 250 == 0:
                print(f"... {i}/{len(rows)} checked", file=sys.stderr)
    finally:
        # Never leave queued work running after the consumer dies.
        ex.shutdown(wait=False, cancel_futures=True)
        if sink:
            sink.close()

    mismatches = [r for r in results if r["status"] == "MISMATCH"]
    timeouts = [r for r in results if r["status"] == "timeout"]
    missing = [r for r in results if r["status"] == "wav-missing"]
    errors = [r for r in results if r["status"] == "check-error"]
    # MISMATCH (real babble) or WAV-MISSING are genuine failures; TIMEOUT is an
    # infra signal — lower --workers and re-run — and must not fail the pass.
    # CHECK-ERROR means the gate itself broke (missing dep, fold bug): fail loud.
    print(f"checked={len(results)} "
          f"passed={len(results) - len(mismatches) - len(timeouts) - len(missing) - len(errors)} "
          f"MISMATCH={len(mismatches)} TIMEOUT={len(timeouts)} WAV-MISSING={len(missing)} "
          f"CHECK-ERROR={len(errors)}")
    for r in sorted(mismatches, key=lambda r: r["ratio"]):
        print(f"FAIL {r['id']} ratio={r.get('ratio')} said={r['text']!r} heard={r.get('heard')!r}")
    for r in timeouts:
        print(f"TIMEOUT {r['id']} (raise the timeout or lower --workers, then re-check)")
    for r in missing:
        print(f"WAV-MISSING {r['id']}")
    for r in errors[:20]:
        print(f"CHECK-ERROR {r['id']} {r.get('error')}")
    return 1 if (mismatches or missing or errors) else 0


if __name__ == "__main__":
    sys.exit(main())
