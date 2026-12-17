#!/usr/bin/env python3
"""REVIEW-FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 — independent reviewer verification.

Two-axis Pocock review of FIX-RU-LEX-GENERATOR-LEXEME-WALK-001
(board t_00449661; code cef94f7e, evidence 6520fc9f, ledger e1c36551).

Every claim is re-measured by the reviewer; nothing is taken from the lane's
prose. Prints a numbered check list (PASS/FAIL) and a final count; exits 0 iff
every check passes. Run with the system python3; repo scripts are invoked via
the repo venv (.venv-py312/bin/python).

Non-ASCII discipline: no Cyrillic literal is typed here. Rows are referenced by
their romanized lexicon ids and surface counts are compared as integers, so the
reviewer's own source cannot introduce the transport-normalization corruption
class the lane notes warn about.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

REPO = "/home/hunter/game-dev/LTS"
VENV = os.path.join(REPO, ".venv-py312/bin/python")
CARD = "FIX-RU-LEX-GENERATOR-LEXEME-WALK-001"
REVIEW_CARD = "REVIEW-" + CARD
CODE_SHA = "cef94f7e"
EVID = os.path.join(REPO, "state/evidence", CARD)
BANKED_REPORT = os.path.join(EVID, "report-lexeme-siblings.json")

CHECKS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    CHECKS.append((name, bool(ok), detail))


def sh(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, cwd=REPO, **kw)


def git_show(path, rev):
    return sh(["git", "show", f"{rev}:{path}"]).stdout


# ---------------------------------------------------------------- axis A: code
def axis_a_code():
    script = "scripts/derive-ru-forms.py"
    parent_src = git_show(script, f"{CODE_SHA}^")
    commit_src = git_show(script, CODE_SHA)

    # 1. derive() byte-identical between parent and commit
    def derive_body(src):
        out, grab = [], False
        for line in src.split("\n"):
            if line.startswith("def derive"):
                grab = True
            elif grab and line.startswith("def "):
                break
            if grab:
                out.append(line)
        return "\n".join(out)

    check("derive() byte-identical (parent vs commit)",
          derive_body(parent_src) == derive_body(commit_src),
          f"{len(derive_body(commit_src).splitlines())} lines")

    # 2. additive-only: the commit's diff for the script has zero deletion lines
    diff = sh(["git", "show", CODE_SHA, "--", script]).stdout
    added = sum(1 for l in diff.split("\n") if l.startswith("+") and not l.startswith("+++"))
    deleted = sum(1 for l in diff.split("\n") if l.startswith("-") and not l.startswith("---"))
    check("diff is additive-only (0 deletions)", deleted == 0, f"+{added}/-{deleted}")

    # 3. the four helpers + constant + report fn + main branch all present
    src = commit_src
    for sym in ["def _dict_attested(", "def _is_register_parse(",
                "def _member_pos(", "def _sorted_uniq(",
                "REGISTER_GRMEMES =", "def report_lexeme_siblings(",
                "--report-lexeme-siblings"]:
        check(f"symbol present: {sym.split('(')[0].strip()}", sym in src)

    # 4. REGISTER_GRMEMES value
    ns = {}
    for line in src.split("\n"):
        if line.startswith("REGISTER_GRMEMES ="):
            ns["REGISTER_GRMEMES"] = eval(line.split("=", 1)[1].strip())
    check("REGISTER_GRMEMES == ('Infr','Slng','Dist')",
          ns.get("REGISTER_GRMEMES") == ("Infr", "Slng", "Dist"), str(ns.get("REGISTER_GRMEMES")))

    # 5. POS_CLASS_COMPAT / LEXEME_SCOPE unchanged (present in both, identical)
    for const in ["POS_CLASS_COMPAT", "LEXEME_SCOPE"]:
        p = f"{const}:" in parent_src
        c = f"{const}:" in src
        check(f"{const} definition present in both (not removed)", p and c)

    # 6. REGISTER_GRMEMES is consulted ONLY by the reporting path, never by
    #    derive()/process()/--write. Count references inside derive() and process().
    def fn_body(name):
        out, grab = [], False
        for line in src.split("\n"):
            if line.startswith(f"def {name}"):
                grab = True
            elif grab and (line.startswith("def ") or line.startswith("@")):
                break
            if grab:
                out.append(line)
        return "\n".join(out)

    check("REGISTER_GRMEMES not referenced inside derive()",
          "REGISTER_GRMEMES" not in fn_body("derive"))
    check("REGISTER_GRMEMES not referenced inside process()",
          "REGISTER_GRMEMES" not in fn_body("process"))

    # 7. report_lexeme_siblings opens lexicon files read-only (no write mode)
    rbody = fn_body("report_lexeme_siblings")
    check("report fn never opens a file for writing",
          ('"w"' not in rbody and "'w'" not in rbody
           and "open(" not in rbody.replace('open(path, encoding="utf-8")', "")))
    check("report fn calls process() (would write) — it must not",
          "process(" not in rbody)


# ------------------------------------------------------------- axis A: gates
def run_report(tag):
    out = os.path.join("/tmp", f"rev_verify_{tag}.json")
    r = sh([VENV, "scripts/derive-ru-forms.py", "--report-lexeme-siblings"])
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(r.stdout)
    return r.returncode, out


def axis_a_gates():
    # 8. --check exit 0, touched 0, added_forms 0, multi equal
    r = sh([VENV, "scripts/derive-ru-forms.py", "--check"])
    check("--check exit 0", r.returncode == 0, f"exit {r.returncode}")
    try:
        ck = json.loads(r.stdout)
        check("--check touched == 0", ck.get("touched") == 0, str(ck.get("touched")))
        check("--check added_forms == 0", ck.get("added_forms") == 0, str(ck.get("added_forms")))
        check("--check multi_before == multi_after",
              ck.get("multi_before") == ck.get("multi_after"),
              f"{ck.get('multi_before')}=={ck.get('multi_after')}")
        check("--check entries == 4671", ck.get("entries") == 4671, str(ck.get("entries")))
    except Exception as e:  # noqa: BLE001
        check("--check output parseable", False, str(e))

    # 9. report exit 0, determinism across two runs
    rc_a, path_a = run_report("a")
    rc_b, path_b = run_report("b")
    check("--report-lexeme-siblings exit 0 (run A)", rc_a == 0, f"exit {rc_a}")
    check("--report-lexeme-siblings exit 0 (run B)", rc_b == 0, f"exit {rc_b}")
    ba = open(path_a, "rb").read()
    bb = open(path_b, "rb").read()
    check("two report runs byte-identical (determinism)", ba == bb)

    # 10. regenerated report == banked evidence report (byte-identical)
    banked = open(BANKED_REPORT, "rb").read()
    check("regenerated report == banked evidence report (byte-identical)", ba == banked,
          f"banked {len(banked)}B vs regen {len(ba)}B")

    # 11. stress-paradigm gate exit 0
    r = sh([VENV, "scripts/check-ru-stress-paradigm.py", "--check"])
    check("check-ru-stress-paradigm.py --check exit 0", r.returncode == 0, f"exit {r.returncode}")

    return json.loads(ba)


# ------------------------------------------------- axis A: measurement claims
def axis_a_measurements(rep):
    s = rep["summary"]
    rows = rep["rows"]

    # 12. headline class counts
    check("rows_total == 4671", s["rows_total"] == 4671, str(s["rows_total"]))
    check("identity-keyed multi-lexeme class == 87",
          s["rows_multi_same_lemma_lexemes"] == 87, str(s["rows_multi_same_lemma_lexemes"]))
    check("census-keyed subset == 46",
          s["rows_multi_also_census_nfpos_keyed"] == 46, str(s["rows_multi_also_census_nfpos_keyed"]))
    check("identity-only subset == 41",
          s["rows_multi_identity_only"] == 41, str(s["rows_multi_identity_only"]))
    check("46 + 41 == 87", s["rows_multi_also_census_nfpos_keyed"] + s["rows_multi_identity_only"]
          == s["rows_multi_same_lemma_lexemes"])

    # 13. guard-stack projections
    for key, exp_rows, exp_surf in [("v1", 26, 446), ("v2", 24, 423),
                                    ("v3m", 22, 360), ("v3l", 19, 329)]:
        check(f"{key.upper()} flagged rows == {exp_rows}",
              s[f"flagged_{key}"] == exp_rows, str(s[f"flagged_{key}"]))
        check(f"{key.upper()} surfaces == +{exp_surf}",
              s[f"{key}_surfaces"] == exp_surf, str(s[f"{key}_surfaces"]))

    # 14. the 5 blob rows are exactly the named five
    blob_ids = sorted(r["row"] for r in rows if r.get("blob_lexemes"))
    expected_blobs = sorted(["ru.lex.shopping.stoit", "ru.lex.future.pomeshaet",
                             "ru.lex.soc.urezat", "ru.lex.socialplans.izmenit",
                             "ru.lex.neg.otstoyat"])
    check("blob rows == the named 5", blob_ids == expected_blobs, str(blob_ids))
    check("rows_with_blob_lexemes == 5", s["rows_with_blob_lexemes"] == 5,
          str(s["rows_with_blob_lexemes"]))

    # 15. both contamination-proof rows are identity-only
    by_id = {r["row"]: r for r in rows}
    for pid in ["ru.lex.shopping.stoit", "ru.lex.stories202611.pahnut"]:
        r = by_id.get(pid)
        ok = r is not None and r["n_same_lemma_lexemes_identity"] > 1 \
            and not r["census_nfpos_keyed_multi"]
        check(f"proof row {pid} is identity-only", ok)

    # 16. register filter reproduces adjudication: +0 on pahnut and chto
    for pid in ["ru.lex.stories202611.pahnut", "ru.lex.personal.chto"]:
        r = by_id.get(pid)
        check(f"{pid} v2_adds == [] (register filter +0)",
              r is not None and r["v2_adds"] == [], str(r["v2_adds"]) if r else "missing")

    # 17. register-withheld totals: 41 member entries, 23 unique surfaces
    withheld = [w for r in rows for w in (r.get("register_withheld") or [])]
    uniq = len({w["surface"] for w in withheld})
    check("register_withheld member entries == 41",
          s["register_withheld_surfaces"] == 41, str(s["register_withheld_surfaces"]))
    check("register_withheld unique surfaces == 23", uniq == 23, str(uniq))

    # 18. ru.lex.family.est semantic mismatch
    est = by_id.get("ru.lex.family.est")
    check("est row present", est is not None)
    if est:
        gloss = (est.get("glosses_en") or [""])[0]
        check("est gloss == 'there is; have'", gloss == "there is; have", gloss)
        check("est all guard stacks +0",
              est["v1_adds"] == [] and est["v2_adds"] == []
              and est["v3m_adds"] == [] and est["v3l_adds"] == [])
        top = [sl for sl in est.get("sibling_lexemes", []) if sl.get("is_top")]
        check("est top lexeme carries the 58-surface EAT paradigm",
              bool(top) and top[0]["size"] == 58, str(top[0]["size"]) if top else "no top")

    # 19. rescue_candidates == 0
    check("rescue_candidates == 0", s["rescue_candidates"] == 0, str(s["rescue_candidates"]))


# ------------------------------------------------------- axis B: ledger close
def axis_b_ledger():
    import yaml
    rm = yaml.safe_load(open(os.path.join(REPO, "tasks/ROADMAP.yaml")))
    tasks = rm.get("tasks") or []
    fix_card = next((t for t in tasks if isinstance(t, dict) and t.get("id") == CARD), None)
    check("ROADMAP card for the FIX lane exists", fix_card is not None)
    if fix_card:
        check("FIX card required_for_desktop_1_0 is False",
              fix_card.get("required_for_desktop_1_0") is False)
    opt = (rm.get("execution_scope") or {}).get("optional_tasks") or []
    check("FIX card paired into execution_scope.optional_tasks", CARD in opt)

    ts = json.load(open(os.path.join(REPO, "state/task-state.json")))
    recs = ts.get("tasks") or {}
    e = recs.get(CARD)
    check("task-state entry for the FIX lane exists", e is not None)
    if e:
        check("task-state status == done", e.get("status") == "done", str(e.get("status")))
        missing = [p for p in (e.get("evidence") or [])
                   if not os.path.exists(os.path.join(REPO, p))]
        check("every task-state evidence path exists on disk", not missing, str(missing))

    kan = open(os.path.join(REPO, "tasks/KANBAN.md")).read()
    check("KANBAN.md has a done row for the FIX lane", CARD in kan)

    # evidence dir + notes contract
    check("evidence dir exists", os.path.isdir(EVID))
    check("design notes file exists",
          os.path.isfile(os.path.join(REPO, "state/notes", CARD + ".md")))
    for f in ["gates.log", "exits.tsv", "findings.md", "probe_guarded_walk.py",
              "probe-measurements.json", "report-lexeme-siblings.json"]:
        check(f"evidence file banked: {f}", os.path.isfile(os.path.join(EVID, f)))

    # 20. the 3 lane commits touch only scripts/, state/, tasks/ (no pack/audio/version)
    out = sh(["git", "show", "--name-only", "--format=",
              CODE_SHA, "6520fc9f", "e1c36551"]).stdout
    files = sorted({f for f in out.split("\n") if f.strip()})
    oos = [f for f in files if f.split("/")[0] not in ("scripts", "state", "tasks")]
    check("lane commits touch only scripts/ state/ tasks/", not oos, str(oos))
    packish = [f for f in files if f.startswith("languages/") or f.startswith("catalog/")
               or f.endswith(".wav") or "packs.json" in f]
    check("no pack/audio/version files touched", not packish, str(packish))


# ------------------------------------------------------------- validate_handoff
def axis_b_validate():
    r = sh([sys.executable, "tools/validate_handoff.py", "--require-explicit-ledger-records"])
    fails = [l for l in r.stdout.split("\n") if l.startswith("FAIL")]
    # At review HEAD the sibling canary repair (t_5894c4f6) has landed, so the
    # pre-existing single FAIL is gone -> exit 0. The lane's own close-time red
    # (single pre-existing FAIL) is proven in its gates.log addendum.
    check("validate_handoff exit 0 at review HEAD", r.returncode == 0, f"exit {r.returncode}")
    check("validate_handoff reports no FAIL at review HEAD", not fails, str(fails))
    return r.returncode, fails


def main():
    axis_a_code()
    rep = axis_a_gates()
    axis_a_measurements(rep)
    axis_b_ledger()
    axis_b_validate()

    npass = sum(1 for _, ok, _ in CHECKS if ok)
    nfail = sum(1 for _, ok, _ in CHECKS if not ok)
    print(f"REVIEW-FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 — reviewer verification")
    print(f"target: {CARD} (code {CODE_SHA}, evidence 6520fc9f, ledger e1c36551)")
    print("=" * 78)
    for i, (name, ok, detail) in enumerate(CHECKS, 1):
        mark = "PASS" if ok else "FAIL"
        line = f"[{i:02d}] {mark}  {name}"
        if detail:
            line += f"  ({detail})"
        print(line)
    print("=" * 78)
    print(f"TOTAL: {npass} pass / {nfail} fail / {len(CHECKS)} checks")
    sys.exit(0 if nfail == 0 else 1)


if __name__ == "__main__":
    main()