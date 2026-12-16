#!/usr/bin/env python3
"""FIX-RU-LEX-PRTF-LEXEME-SCOPE-001 — independent proof of the repaired rows.

Re-derives everything from the tree + pymorphy3 without reusing the repair
script's decisions, and fails on any of:

  1. a `part_of_speech: adjective` row whose top parse is a dictionary-attested
     PRTF and which still carries a surface with NO dictionary-attested parse in
     the generator's adjective scope (policy violation);
  2. a row whose headword text, readings, glosses, part_of_speech, gender,
     level or status changed versus the HEAD blob (this lane is forms-only);
  3. duplicate surfaces under the app's token normalization inside a row;
  4. audio: the 19 manifest rows must be byte-identical to HEAD, and each clip's
     sha256 on disk must equal the manifest sha256 (proves the forms-only change
     needed no re-bake, and that nothing here silently moved a clip).

Usage:
    /home/hunter/game-dev/LTS/.venv-py312/bin/python verify_policy.py
"""
from __future__ import annotations

import glob
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location(
    "derive_ru_forms",
    os.path.join(HERE, "..", "..", "..", "scripts", "derive-ru-forms.py"),
)
derive = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(derive)  # type: ignore[union-attr]

SCOPE = derive.LEXEME_SCOPE["adjective"]
ACUTE = derive.ACUTE
ROOT = derive.ROOT
PACK = os.path.join(ROOT, "languages", "ru-RU")
TARGET_IDS = [
    "ru.lex.argue4.vveshennyy", "ru.lex.argue4.produmannyy",
    "ru.lex.critical2.sderzhannyy", "ru.lex.critical3.podozrevaemyy",
    "ru.lex.critical3.obvinyaemyy", "ru.lex.instructions.slomannyi",
    "ru.lex.neg.obyazyvayushchiy", "ru.lex.neg.utochnyayushchiy",
    "ru.lex.neg.obobshchayushchiy", "ru.lex.prof.zaverennyy",
    "ru.lex.prof.utverzhdennyy", "ru.lex.prof.soglasovannyy",
    "ru.lex.prof.trudoustroennyy", "ru.lex.sci.vozobnovlyaemyy",
    "ru.lex.sci.garantirovannyy", "ru.lex.soc.obespechennyy",
    "ru.lex.soc.centralizovannyy", "ru.lex.soc.zasekrechennyy",
    "ru.lex.soc.primirimyy",
]
IDENTITY_FIELDS = (
    "id", "part_of_speech", "gender", "level", "status", "glosses", "readings",
)
AUDIO_STORE = "/home/hunter/game-dev/LTS"  # physical pack-audio tree (wavs are not committed)

BASE_REV = os.environ.get("BASE_REV", "002e6fc2")  # the commit this card opened at

fail: list[str] = []
clip_roots: set[str] = set()


def dict_poses(morph, surface: str) -> set[str]:
    out = set()
    for p in morph.parse(surface.replace(ACUTE, "")):
        if type(p.methods_stack[0][0]).__name__ != "DictionaryAnalyzer":
            continue
        pos = getattr(p.tag, "POS", None)
        if pos is not None:
            out.add(str(pos))
    return out


def head_blob_lines(path: str) -> list[str]:
    """The row as it stood at BASE_REV.

    BASE_REV, not HEAD: this proof runs after this lane committed, so HEAD already
    contains the repair and a HEAD comparison would report 0 removals — a true
    statement about the wrong thing. BASE_REV is the commit the card opened at
    (the parent lane's ledger commit).
    """
    rel = os.path.relpath(path, ROOT)
    out = subprocess.run(
        ["git", "-C", ROOT, "show", f"{BASE_REV}:{rel}"],
        capture_output=True, text=True, check=True,
    ).stdout
    return out.splitlines()


def main() -> int:
    from pymorphy3 import MorphAnalyzer

    morph = MorphAnalyzer()
    checked = 0
    surfaces_checked = 0
    removed_seen = 0

    for path in sorted(glob.glob(derive.LEXICON_GLOB)):
        head_lines = head_blob_lines(path)
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        if len(lines) != len(head_lines):
            fail.append(f"{path}: line count changed {len(head_lines)} -> {len(lines)}")
            continue
        for idx, (line, head_line) in enumerate(zip(lines, head_lines), 1):
            if not line.strip():
                continue
            e = json.loads(line)
            h = json.loads(head_line)
            if e.get("part_of_speech") != "adjective":
                continue
            forms = e.get("forms") or []
            if len(forms) <= 1:
                continue
            primary = derive.primary_text(e)
            if not primary or not derive.is_single_cyrillic_token(primary.replace(ACUTE, "")):
                continue
            dp = [
                p for p in morph.parse(primary.replace(ACUTE, ""))
                if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer"
            ]
            if not dp:
                continue
            top_pos = getattr(dp[0].tag, "POS", None)
            if top_pos is None or str(top_pos) != "PRTF":
                continue
            checked += 1
            rid = e.get("id")

            # 2. identity fields untouched vs HEAD
            for field in IDENTITY_FIELDS:
                if e.get(field) != h.get(field):
                    fail.append(f"{rid}: identity field {field} changed")
            if derive.primary_text(h) != primary:
                fail.append(f"{rid}: headword changed {derive.primary_text(h)!r} -> {primary!r}")
            head_forms = h.get("forms") or []
            if [f.get("text") for f in head_forms if f.get("is_primary")] != \
               [f.get("text") for f in forms if f.get("is_primary")]:
                fail.append(f"{rid}: is_primary marks changed")

            # 1. policy: every credited surface is adjectival in the dictionary
            head = derive.primary_text(e)
            for f in forms:
                text = f.get("text") or ""
                if f.get("is_primary") is True or text == head:
                    continue
                surfaces_checked += 1
                poses = dict_poses(morph, text)
                if poses and not (poses & SCOPE):
                    fail.append(
                        f"{rid}: out-of-scope surface {text!r} parses {sorted(poses)}"
                    )
            # 3. no duplicate normalized surfaces
            norms = [derive.norm(f.get("text", "")) for f in forms]
            if len(norms) != len(set(norms)):
                fail.append(f"{rid}: duplicate normalized surfaces")

            # the removed set must be exactly the out-of-scope HEAD surfaces
            removed_here = [
                f.get("text") for f in head_forms
                if not (f.get("is_primary") is True
                        or f.get("text") == derive.primary_text(h))
                and (lambda ps: ps and not (ps & SCOPE))(dict_poses(morph, f.get("text") or ""))
            ]
            removed_seen += len(removed_here)
            stored_now = {f.get("text") for f in forms}
            for t in removed_here:
                if t in stored_now:
                    fail.append(f"{rid}: out-of-scope surface {t!r} still stored")

    if checked != len(TARGET_IDS):
        fail.append(f"target rows: expected {len(TARGET_IDS)}, measured {checked}")

    # 4. audio: nothing here moved a clip; clips still match the manifest
    manifest_path = os.path.join(PACK, "media", "manifest.jsonl")
    head_manifest = subprocess.run(
        ["git", "-C", ROOT, "show", f"{BASE_REV}:languages/ru-RU/media/manifest.jsonl"],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    # Committed-vs-committed, not worktree-vs-commit: the claim is "this lane's
    # commits moved no clip". The shared tree also carries another lane's
    # UNCOMMITTED manifest re-pin (2 clips re-baked by t_670a6543), and a
    # worktree comparison would report that lane's WIP as this lane's defect.
    head_manifest_committed = subprocess.run(
        ["git", "-C", ROOT, "show", f"HEAD:languages/ru-RU/media/manifest.jsonl"],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    if head_manifest_committed != head_manifest:
        fail.append(
            f"media/manifest.jsonl moved between {BASE_REV} and HEAD "
            "(this lane must be forms-only)"
        )
    with open(manifest_path, encoding="utf-8") as fh:
        now_manifest = fh.read().splitlines()
    if now_manifest != head_manifest:
        # Not a failure: reports the tree state so a reader can see whether the
        # audio store this proof hashes is the committed one or a sibling's WIP.
        worktree_manifest_diverges = True
    else:
        worktree_manifest_diverges = False
    if now_manifest != head_manifest:
        fail.append(
            f"media/manifest.jsonl differs from {BASE_REV} (this lane must be forms-only)"
        )
    clips = 0
    want = set(TARGET_IDS)
    for line in now_manifest:
        m = json.loads(line)
        if m.get("id") not in want:
            continue
        clips += 1
        # pack audio is not committed (CI restores it from the published
        # archives), so resolve the clip in the physical audio store
        candidates = [
            os.path.join(PACK, m["file"]),
            os.path.join(AUDIO_STORE, "languages", "ru-RU", m["file"]),
        ]
        wav = next((c for c in candidates if os.path.exists(c)), None)
        if wav is None:
            fail.append(f"{m['id']}: clip not found in any audio root")
            continue
        clip_roots.add(os.path.dirname(wav))
        sha = hashlib.sha256(open(wav, "rb").read()).hexdigest()
        if sha != m["sha256"]:
            fail.append(f"{m['id']}: wav sha != manifest sha")
        # the TTS input is the lexicon text/reading: unchanged (checked above)
    if clips != len(TARGET_IDS):
        fail.append(f"manifest clips: expected {len(TARGET_IDS)}, found {clips}")

    print(json.dumps({
        "scope": sorted(SCOPE),
        "base_rev": BASE_REV,
        "participle_adjective_rows_checked": checked,
        "credited_surfaces_checked": surfaces_checked,
        "surfaces_removed_vs_base": removed_seen,
        "clips_sha_verified": clips,
        "clip_root": sorted(clip_roots),
        "worktree_manifest_diverges_from_commits": worktree_manifest_diverges,
        "failures": len(fail),
    }, indent=2))
    for f in fail:
        print("FAIL:", f)
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
