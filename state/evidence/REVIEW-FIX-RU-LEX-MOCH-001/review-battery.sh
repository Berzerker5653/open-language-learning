#!/usr/bin/env bash
# REVIEW-FIX-RU-LEX-MOCH-001 — reviewer re-run of the FIX-RU-LEX-MOCH-001 ru lane battery
# at current HEAD (reviewer machine pass; commands byte-identical to the
# banked lane battery, only EV/OUT/TSV paths repointed to the review dir). (the 16-step CONTENT-SUPPLY-RU-005
# shape, commands byte-copied from the committed est-split run
# battery-commit3.sh). Tree: HEAD(75c77c5c) = ceremony 120cc338 + new
# ru.lex.sup5.moch row + derive paradigms + media manifest +1 row.
# Run as systemd-run --user unit lts-moch-gates; output lands directly under
# the evidence dir (new file names - nothing pre-existing is truncated).
set -u
cd /home/hunter/game-dev/LTS || exit 9
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
EV=state/evidence/REVIEW-FIX-RU-LEX-MOCH-001
OUT=$EV/gates.log
TSV=$EV/exits.tsv

step() { # step <name> -- <cmd...>
  local name=$1; shift; shift
  echo "== STEP: $name :: $*" >> "$OUT"
  "$@" >> "$OUT" 2>&1
  local rc=$?
  echo "-- exit $rc: $name" >> "$OUT"
  printf '%s\t%s\n' "$rc" "$name" >> "$TSV"
}

{
  echo "REVIEW-FIX-RU-LEX-MOCH-001 reviewer re-run of the ru lane battery (the 16-step shape)"
  echo "gate run at tree == HEAD(5e1d6283) at reviewer close"
  echo "  (derive-generated impf paradigm) + media/manifest.jsonl exactly +1 row"
  echo "runner: reviewer foreground background job"
  echo "expectation: ALL steps exit 0 - validate_handoff is green at base 6c17a029"
  echo "  (REFACTOR-lane records fixed by FIX-REFACTOR-VALIDATE-EVIDENCE-001 close 5781d268)"
  echo ""
} >> "$OUT"

step validate_handoff -- .venv/bin/python tools/validate_handoff.py --require-explicit-ledger-records
step ru_stress_gate -- .venv/bin/python scripts/check-ru-stress-paradigm.py --check
step ru_stress_tests -- .venv/bin/python scripts/test_check_ru_stress_paradigm.py
step derive_forms_check -- .venv/bin/python scripts/derive-ru-forms.py --check
step langpack_lint -- cargo run -q -p lts-langpack-cli -- lint languages/ru-RU
step langpack_validate_ru -- cargo run -q -p lts-langpack-cli -- validate languages/ru-RU
step langpack_validate_ja -- cargo run -q -p lts-langpack-cli -- validate languages/ja-JP
step qa_stories -- .venv/bin/python tools/qa_stories.py --pack languages/ru-RU
echo "== STEP: media_drift_census :: .venv/bin/python - (source in battery.sh)" >> "$OUT"
.venv/bin/python - >> "$OUT" 2>&1 <<'CENSUS'
import json, hashlib, os
man = "languages/ru-RU/media/manifest.jsonl"
rows = {}
for line in open(man):
    if not line.strip():
        continue
    r = json.loads(line)
    rows[r["id"]] = r
drift = missing = orphan = 0
for i, r in rows.items():
    p = f"languages/ru-RU/media/{i}.wav"
    if not os.path.exists(p):
        missing += 1
        print("MISSING", i)
        continue
    b = open(p, "rb").read()
    if hashlib.sha256(b).hexdigest() != r["sha256"] or len(b) != r["bytes"]:
        drift += 1
        print("DRIFT", i)
ids = set(rows)
for f in os.listdir("languages/ru-RU/media"):
    if f.endswith(".wav") and f[:-4] not in ids:
        orphan += 1
        print("ORPHAN", f)
print(f"rows {len(rows)} drift {drift} missing {missing} orphan_wavs {orphan}")
raise SystemExit(0 if (drift, missing, orphan) == (0, 0, 0) else 1)
CENSUS
rc=$?
echo "-- exit $rc: media_drift_census" >> "$OUT"
printf '%s\t%s\n' "$rc" "media_drift_census" >> "$TSV"
step langpack_test -- cargo test -p lts-langpack
step cargo_fmt -- cargo fmt --all --check
step cargo_clippy -- cargo clippy -p lts-langpack --all-targets -- -D warnings
step desktop_install -- cargo test -p lts-desktop --lib -- installing_a_pack_warms bundled_japanese_pack_installs_and_records russian
step langpack_build -- cargo run -q -p lts-langpack-cli -- build languages/ru-RU --out target/langpack-moch
step audit_content_tpl -- .venv/bin/python tools/audit_content_templates.py languages/ja-JP languages/ru-RU
step audit_learner_copy -- .venv/bin/python tools/audit_learner_copy.py

echo "" >> "$OUT"
echo "nonzero steps: $(awk -F'\t' '$1 != 0' "$TSV" | wc -l)" >> "$OUT"
echo "MOCH-BATTERY-DONE" >> "$OUT"
