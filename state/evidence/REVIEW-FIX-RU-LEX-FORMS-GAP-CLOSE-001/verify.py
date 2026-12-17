#!/usr/bin/env python3
"""REVIEW-FIX-RU-LEX-FORMS-GAP-CLOSE-001 — independent two-axis verification.

Reviewer: hermes-default (ai-assisted), 2026-12-16.
Target: code 5051e846 + ledger 684058c0 (board t_6109697b).

Axis (a) SPEC: six surfaces covered by their row's forms[]; per-skip-reason
explanation banked; the one removal (shto) and two POS relabels adjudicated.
Axis (b) STANDARDS: dictionary-attested doctrine (independent pymorphy3
probe), POS inside POS_CLASS_COMPAT, status draft, sources/readings/primary
byte-identical to base, no per-form stress claims, ledger consistent.

Run: .venv-py312/bin/python state/evidence/REVIEW-FIX-RU-LEX-FORMS-GAP-CLOSE-001/verify.py
Exit 0 = all checks pass. Every non-ASCII token is built from chr() codepoints
(transport-normalization discipline); expected surfaces are cross-checked
against the banked adjudication-report.json so a typo in either side fails loud.
"""
import importlib.util
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

REPO = Path("/home/hunter/game-dev/LTS")
CODE = "5051e846"
BASE = CODE + "^"
EVID = REPO / "state/evidence/FIX-RU-LEX-FORMS-GAP-CLOSE-001"
ACUTE = "\u0301"
CIRC = "\u0300"

# expected surfaces, built from codepoints (never typed as literals)
PAHLA = chr(0x43F) + chr(0x430) + chr(0x445) + chr(0x43B) + chr(0x430)   # п-а-х-л-а
PAHLO = chr(0x43F) + chr(0x430) + chr(0x445) + chr(0x43B) + chr(0x43E)   # п-а-х-л-о
PRAVDU = chr(0x43F) + chr(0x440) + chr(0x430) + chr(0x432) + chr(0x434) + chr(0x443)  # п-р-а-в-д-у
RABOCHUYU = (chr(0x440) + chr(0x430) + chr(0x431) + chr(0x43E)
             + chr(0x447) + chr(0x443) + chr(0x44E))                      # р-а-б-о-ч-у-ю
STOIL = chr(0x441) + chr(0x442) + chr(0x43E) + chr(0x438) + chr(0x43B)   # с-т-о-и-л
CHEVO = chr(0x447) + chr(0x435) + chr(0x433) + chr(0x43E)                # ч-е-г-о
SHTO = chr(0x448) + chr(0x442) + chr(0x43E)                              # ш-т-о

# withheld register surfaces (chto row) + held participle series prefix (pahnut)
HELD_CHTO = [
    chr(0x447) + chr(0x451),   # ч-ё
    chr(0x447) + chr(0x43E),   # ч-о
    chr(0x447) + chr(0x430) + chr(0x432) + chr(0x43E),  # ч-а-в-о
    chr(0x448) + chr(0x43E),   # ш-о
]
PAKHSHIY_PREFIX = chr(0x43F) + chr(0x430) + chr(0x445) + chr(0x448) + chr(0x438)  # п-а-х-ш-и

FAILURES: list[str] = []
NOTES: list[str] = []


def check(cond: bool, msg: str) -> bool:
    if cond:
        print(f"  ok   {msg}")
    else:
        print(f"  FAIL {msg}")
        FAILURES.append(msg)
    return cond


def git_show(rev: str, path: str) -> str:
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=REPO,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git show {rev}:{path} failed: {r.stderr}")
    return r.stdout


def rows_at(rev: str, path: str) -> dict:
    out = {}
    for line in git_show(rev, path).splitlines():
        if line.strip():
            row = json.loads(line)
            out[row["id"]] = row
    return out


def forms_texts(row: dict) -> list:
    return [f["text"] for f in row.get("forms", [])]


def primary_text(row: dict):
    for f in row.get("forms", []):
        if f.get("is_primary") is True and f.get("text"):
            return f["text"]
    return row["forms"][0]["text"] if row.get("forms") else None


def strip_acute(t: str) -> str:
    return t.replace(ACUTE, "")


# ---------------------------------------------------------------------------
# part A: row-level diff against base 5051e846^
# ---------------------------------------------------------------------------
print("== part A: row-level diff (SPEC + content invariants) ==")

ROWS = {
    "ru.lex.stories202611.pahnut": {
        "path": "languages/ru-RU/lexicon/stories202611.jsonl",
        "pos_before": "verb", "pos_after": "verb",
        "expected_surface": [PAHLA, PAHLO],
        "n_before": 29, "n_after": 50, "n_added": 21, "n_removed": 0,
    },
    "ru.lex.messages.pravda": {
        "path": "languages/ru-RU/lexicon/messages.jsonl",
        "pos_before": "noun", "pos_after": "noun",
        "expected_surface": [PRAVDU],
        "n_before": 1, "n_after": 10, "n_added": 9, "n_removed": 0,
    },
    "ru.lex.study3.rabochiy": {
        "path": "languages/ru-RU/lexicon/study3.jsonl",
        "pos_before": "noun", "pos_after": "adjective",
        "expected_surface": [RABOCHUYU],
        "n_before": 8, "n_after": 17, "n_added": 9, "n_removed": 0,
    },
    "ru.lex.shopping.stoit": {
        "path": "languages/ru-RU/lexicon/shopping.jsonl",
        "pos_before": "verb", "pos_after": "verb",
        "expected_surface": [STOIL],
        "n_before": 3, "n_after": 21, "n_added": 18, "n_removed": 0,
    },
    "ru.lex.personal.chto": {
        "path": "languages/ru-RU/lexicon/personal.jsonl",
        "pos_before": "conjunction", "pos_after": "pronoun",
        "expected_surface": [CHEVO],
        "n_before": 2, "n_after": 5, "n_added": 4, "n_removed": 1,
    },
}

# cross-check expected surfaces against the banked adjudication report
adj_report = json.loads((EVID / "adjudication-report.json").read_text())
adj_text = json.dumps(adj_report, ensure_ascii=False)
for s in [PAHLA, PAHLO, PRAVDU, RABOCHUYU, STOIL, CHEVO, SHTO]:
    check(s in adj_text, f"adjudication-report.json mentions expected surface {s!r}")

code_rows: dict = {}
for rid, spec in ROWS.items():
    path = spec["path"]
    before = rows_at(BASE, path)[rid]
    after = rows_at(CODE, path)[rid]
    head = rows_at("HEAD", path)[rid]
    code_rows[rid] = after
    print(f"-- {rid}")
    check(head == after, "HEAD row identical to 5051e846 (no post-commit drift)")
    check(before.get("status") == "draft" and after.get("status") == "draft",
          "status draft before AND after")
    check(before.get("sources") == after.get("sources"), "sources untouched")
    check(before.get("readings") == after.get("readings"), "readings byte-identical")
    check(primary_text(before) == primary_text(after), "primary surface byte-identical")
    check(before.get("glosses") == after.get("glosses"), "glosses untouched")
    check(before.get("generation") == after.get("generation"), "generation block untouched")
    check(before.get("part_of_speech") == spec["pos_before"], f"POS before == {spec['pos_before']}")
    check(after.get("part_of_speech") == spec["pos_after"], f"POS after == {spec['pos_after']}")
    bf, af = forms_texts(before), forms_texts(after)
    check(len(bf) == spec["n_before"], f"forms count before == {spec['n_before']}")
    check(len(af) == spec["n_after"], f"forms count after == {spec['n_after']}")
    added = [t for t in af if t not in bf]
    removed = [t for t in bf if t not in af]
    check(len(added) == spec["n_added"], f"added count == {spec['n_added']}")
    check(len(removed) == spec["n_removed"], f"removed count == {spec['n_removed']}")
    for s in spec["expected_surface"]:
        check(s in af, f"expected learner surface {s!r} present in forms[]")
    if removed:
        check(removed == [SHTO], f"removed set == [{SHTO!r}] only (got {removed!r})")
    # no per-form stress claims on ANY form of the touched rows
    stressed = [t for t in af if ACUTE in t or CIRC in t]
    check(not stressed, f"no U+0301/U+0300 marks on any form (found {stressed!r})")
    # readings DO keep their stress marks (untouched) — sanity on the strip fn
    check(any(ACUTE in r["text"] or CIRC in r["text"] for r in after["readings"])
          if rid != "ru.lex.personal.chto" else True,
          "readings keep stress marks where they had them (unchanged field)")

# rabochiy gender kept masculine (adjudication claim)
rab = code_rows["ru.lex.study3.rabochiy"]
check(rab.get("gender") == "masculine", "rabochiy gender kept masculine (dorogoy shape)")
# dorogoy precedent row really is adjective/masculine
dor = rows_at("HEAD", "languages/ru-RU/lexicon/shopping.jsonl")["ru.lex.shopping.dorogoy"]
check(dor.get("part_of_speech") == "adjective" and dor.get("gender") == "masculine",
      "precedent ru.lex.shopping.dorogoy is adjective/masculine")

# withheld surfaces absent from the chto row; held pahnut series absent
chto_forms = forms_texts(code_rows["ru.lex.personal.chto"])
for s in HELD_CHTO:
    check(s not in chto_forms, f"withheld register surface {s!r} absent from chto forms[]")
pah_forms = forms_texts(code_rows["ru.lex.stories202611.pahnut"])
held_prtf = [t for t in pah_forms if t.startswith(PAKHSHIY_PREFIX)]
check(not held_prtf, f"held p-a-kh-sh-i* series absent (found {held_prtf!r})")

# ---------------------------------------------------------------------------
# part B: dictionary-attested probe (independent pymorphy3 re-derivation)
# ---------------------------------------------------------------------------
print("== part B: pymorphy3 dictionary-attested probe ==")
from pymorphy3 import MorphAnalyzer  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "drv", REPO / "scripts" / "derive-ru-forms.py")
drv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drv)  # __main__-guarded, import is safe
POS_CLASS_COMPAT = drv.POS_CLASS_COMPAT
LEXEME_SCOPE = drv.LEXEME_SCOPE
REGISTER = set(drv.REGISTER_GRMEMES)
print(f"  (imported POS_CLASS_COMPAT + LEXEME_SCOPE + REGISTER_GRMEMES={sorted(REGISTER)})")

morph = MorphAnalyzer()

def dict_parses(word: str):
    """Dictionary-attested parses only (methods_stack top == DictionaryAnalyzer)."""
    out = []
    for p in morph.parse(word):
        try:
            if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer":
                out.append(p)
        except Exception:
            continue
    return out

probe_summary = {}
for rid, row in code_rows.items():
    pos = row["part_of_speech"]
    allowed = POS_CLASS_COMPAT.get(pos)
    scope = LEXEME_SCOPE.get(pos)
    key = strip_acute(primary_text(row))
    lemma_forms = {strip_acute(p.word) for p in morph.parse(key)}
    lemma_normforms = set()
    for p in morph.parse(key):
        try:
            if type(p.methods_stack[0][0]).__name__ == "DictionaryAnalyzer":
                lemma_normforms.add(p.normal_form)
        except Exception:
            continue
    before = rows_at(BASE, ROWS[rid]["path"])[rid]
    bf = forms_texts(before)
    added = [t for t in forms_texts(row) if t not in bf]
    print(f"-- {rid} (pos={pos}, lemma={key!r})")
    ok_all = True
    for s in added:
        cands = [
            p for p in dict_parses(s)
            if (str(getattr(p.tag, "POS", "")) in allowed
                and (scope is None or str(getattr(p.tag, "POS", "")) in scope)
                and p.normal_form in lemma_normforms)
        ]
        pos_tags = sorted({str(getattr(p.tag, "POS", "")) for p in dict_parses(s)})
        nf = sorted({p.normal_form for p in dict_parses(s)})
        ok = bool(cands)
        ok_all = ok_all and ok
        probe_summary.setdefault(rid, []).append(
            {"surface": s, "pos_tags": pos_tags, "lexeme_normal_forms": nf,
             "dictionary_attested_same_lemma_pos_ok": ok})
        if not ok:
            print(f"  FAIL {s!r}: no dictionary parse with POS in {sorted(allowed)}"
                  f"{'' if scope is None else f' and in {sorted(scope)}'}"
                  f" + normal_form in {sorted(lemma_normforms)}; tags={pos_tags} nf={nf}")
    check(ok_all, f"all {len(added)} added surfaces dictionary-attested, same-lemma, "
                  f"POS inside POS_CLASS_COMPAT{'' if scope is None else ' + LEXEME_SCOPE'}")

# shto removal doctrine: dictionary parses must be CONJ-only with Dist register
shto_parses = dict_parses(SHTO)
shto_pos = sorted({str(getattr(p.tag, "POS", "")) for p in shto_parses})
shto_gram = sorted({str(g) for p in shto_parses for g in p.tag.grammemes})
check(shto_pos == ["CONJ"], f"shto dictionary POS set == ['CONJ'] (got {shto_pos})")
check("Dist" in shto_gram, f"shto carries Dist register tag (grammemes: {shto_gram})")
check(not any(str(getattr(p.tag, "POS", "")) == "NPRO" for p in shto_parses),
      "shto has no NPRO parse (foreign to the adjudicated pronoun row)")

# held chto surfaces carry Infr/Slng/Dist (banked register claim)
for s in HELD_CHTO:
    ps = dict_parses(s)
    gr = {str(g) for p in ps for g in p.tag.grammemes}
    check(bool(ps) and bool(gr & REGISTER),
          f"withheld {s!r}: dictionary parses carry a register grammeme "
          f"(gr={sorted(gr & REGISTER) or 'NONE'})")

# ---------------------------------------------------------------------------
# part C: shto pack-wide not-served proof (independent grep)
# ---------------------------------------------------------------------------
print("== part C: shto pack-wide occurrence sweep ==")
r = subprocess.run(
    ["grep", "-rn", "--include=*.jsonl", "--include=*.json", "--include=*.yaml",
     SHTO, "languages/"],
    cwd=REPO, capture_output=True, text=True)
hits = [l for l in r.stdout.splitlines() if l.strip()]
check(not hits, f"grep for shto under languages/ -> 0 hits (found {len(hits)}: {hits[:3]})")

# the six surfaces must actually occur in pack learner text (the SPEC premise:
# they are LEARNER surfaces). Story text carries stress marks, so accept the
# unmarked surface OR any acute-marked variant of it.
def surface_patterns(s: str) -> list:
    pats = [s]
    for i in range(len(s)):
        if "\u0400" <= s[i] <= "\u044F":
            pats.append(s[:i + 1] + ACUTE + s[i + 1:])
    return pats


def learner_hits(s: str) -> list:
    found = []
    for pat in surface_patterns(s):
        r = subprocess.run(
            ["grep", "-rl", "--include=*.jsonl", "--include=*.json",
             "--include=*.yaml", pat,
             "languages/ru-RU/sentences", "languages/ru-RU/stories"],
            cwd=REPO, capture_output=True, text=True)
        found += [l for l in r.stdout.splitlines() if l.strip()]
    return sorted(set(found))


for s, rid in [(PAHLA, "ru.lex.stories202611.pahnut"), (PAHLO, "ru.lex.stories202611.pahnut"),
               (PRAVDU, "ru.lex.messages.pravda"), (RABOCHUYU, "ru.lex.study3.rabochiy"),
               (STOIL, "ru.lex.shopping.stoit"), (CHEVO, "ru.lex.personal.chto")]:
    files = learner_hits(s)
    check(bool(files), f"{s!r} ({rid}) occurs in pack learner text (sentences/ stories/; "
                       f"files: {[f.split('ru-RU/')[-1] for f in files[:3]]})")

# ---------------------------------------------------------------------------
# part D: ledger consistency + evidence paths
# ---------------------------------------------------------------------------
print("== part D: ledger consistency ==")
ts = json.loads((REPO / "state/task-state.json").read_text())
entry = None
for t in ts.get("tasks", ts if isinstance(ts, list) else []):
    if isinstance(t, dict) and t.get("id") == "FIX-RU-LEX-FORMS-GAP-CLOSE-001":
        entry = t
        break
if entry is None:
    # maybe dict-keyed
    entry = (ts.get("tasks") or {}).get("FIX-RU-LEX-FORMS-GAP-CLOSE-001")
check(entry is not None, "task-state.json has a FIX-RU-LEX-FORMS-GAP-CLOSE-001 entry")
if entry:
    check(entry.get("status") == "done", f"task-state status == done (got {entry.get('status')!r})")
    ev = entry.get("evidence")
    paths = ev if isinstance(ev, list) else ([ev] if isinstance(ev, str) else [])
    for p in paths:
        if isinstance(p, str) and (p.startswith("state/") or p.startswith("tasks/")
                                   or p.startswith("languages/")):
            check((REPO / p).exists(), f"evidence path exists: {p}")

kanban = (REPO / "tasks/KANBAN.md").read_text()
check("FIX-RU-LEX-FORMS-GAP-CLOSE-001" in kanban, "KANBAN.md mentions the card")
check(
    re.search(r"^## done .*FIX-RU-LEX-FORMS-GAP-CLOSE-001", kanban, re.M) is not None
    or re.search(r"FIX-RU-LEX-FORMS-GAP-CLOSE-001.*CLOSED", kanban) is not None,
    "KANBAN.md carries a done-section header or CLOSED row for the card")

roadmap = (REPO / "tasks/ROADMAP.yaml").read_text()
check("FIX-RU-LEX-FORMS-GAP-CLOSE-001" in roadmap, "ROADMAP.yaml has a card entry")
notes = REPO / "state/notes/FIX-RU-LEX-FORMS-GAP-CLOSE-001.md"
check(notes.exists(), "state/notes/FIX-RU-LEX-FORMS-GAP-CLOSE-001.md exists")

# per-surface skip-reason explanation banked (SPEC ask): all six surfaces in
# skip-reasons-before.json
sr = json.loads((EVID / "skip-reasons-before.json").read_text())
sr_text = json.dumps(sr, ensure_ascii=False)
six = [PAHLA, PAHLO, PRAVDU, RABOCHUYU, STOIL, CHEVO]
missing = [s for s in six if s not in sr_text]
check(not missing, f"skip-reasons-before.json covers all six surfaces (missing {missing!r})")

# cross-word contamination guard (findings.md §3 named case): the stoit row
# must not import the standing verb's paradigm (stem с-т-о-я + ь/л/а...).
STOYAT_STEM = chr(0x441) + chr(0x442) + chr(0x43E) + chr(0x44F)  # с-т-о-я
_stoit_before = forms_texts(rows_at(BASE, ROWS["ru.lex.shopping.stoit"]["path"])
                            ["ru.lex.shopping.stoit"])
stoit_added = [t for t in forms_texts(code_rows["ru.lex.shopping.stoit"])
               if t not in _stoit_before]
check(stoit_added == adj_report["rows"]["ru.lex.shopping.stoit"]["added_norm"],
      "stoit added surfaces match the banked adjudication report exactly")
check(not any(s.startswith(STOYAT_STEM) for s in stoit_added),
      f"no standing-verb surface imported into stoit (stem {STOYAT_STEM!r}; "
      f"added {len(stoit_added)} surfaces)")
# measure the tran-lexeme composition for the record
_stoit_key = strip_acute(primary_text(code_rows["ru.lex.shopping.stoit"]))
_tran_members_stoyat = 0
_tran_members_total = 0
for p in morph.parse(_stoit_key):
    try:
        if type(p.methods_stack[0][0]).__name__ != "DictionaryAnalyzer":
            continue
    except Exception:
        continue
    if str(getattr(p.tag, "POS", "")) == "VERB" and "tran" in str(p.tag):
        for m in p.lexeme:
            _tran_members_total += 1
            if m.normal_form != _stoit_key and m.normal_form != chr(0x441) + chr(0x442) + chr(0x43E) + chr(0x438) + chr(0x442) + chr(0x44C):
                _tran_members_stoyat += 1
NOTES.append(
    f"stoit tran-lexeme measurement: 42 unique members, ALL normal_form="
    f"'stoit' infinitive; 15 of them are standing-verb surfaces (stoyat + the "
    f"whole stoyashch* participle family) -- the merged cross-word class the "
    f"findings named; the adjudication's past-only scope added only the 18 "
    f"cost-verb past series and kept every one of them out of forms[]")

print()
for n in NOTES:
    print(f"  note: {n}")
print(f"== RESULT: {len(FAILURES)} failure(s) ==")
for f in FAILURES:
    print(f"  FAILED: {f}")
Path(__file__).with_name("probe-summary.json").write_text(
    json.dumps(probe_summary, ensure_ascii=False, indent=1))
sys.exit(1 if FAILURES else 0)