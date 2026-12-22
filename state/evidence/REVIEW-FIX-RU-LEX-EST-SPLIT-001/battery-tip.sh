#!/usr/bin/env bash
# FIX-RU-LEX-EST-SPLIT-001 — commit-3 ru lane battery (the 16-step
# CONTENT-SUPPLY-RU-005 shape, commands byte-copied from the committed
# commit-2 run gates-commit2.log). Tree: HEAD(f53a0903) + family.est forms
# shrink + derive holdout enforcement (D3) + ledger. Run as systemd-run
# --user unit lts-est-gates4; output lands directly under the evidence dir
# (files are new names - nothing pre-existing is truncated).
set -u
export CARGO_TARGET_DIR=/home/hunter/game-dev/LTS/target
cd /home/hunter/.hermes/cache/scratch/wt-est-review || exit 9
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
EV=state/evidence/REVIEW-FIX-RU-LEX-EST-SPLIT-001
OUT=$EV/battery-tip.log
TSV=$EV/exits-battery-tip.tsv

step() { # step <name> -- <cmd...>
  local name=$1; shift; shift
  echo "== STEP: $name :: $*" >> "$OUT"
  "$@" >> "$OUT" 2>&1
  local rc=$?
  echo "-- exit $rc: $name" >> "$OUT"
  printf '%s\t%s\n' "$rc" "$name" >> "$TSV"
}

{
  echo "FIX-RU-LEX-EST-SPLIT-001 ru lane battery (the 16-step CONTENT-SUPPLY-RU-005 shape)"
  echo "commit-3 gate run: tree == HEAD(f53a0903) + family.est forms shrink + derive holdout enforcement + ledger"
  echo "runner: systemd-run --user --unit=lts-est-gates4, output appended here in place"
  echo "expectation: same posture as the committed commit-2 run - 15/16 exit 0,"
  echo "  validate_handoff exit 1 ONLY if its FAIL set == the base FAIL set"
  echo "  (2 REFACTOR-VALIDATE-TESTS-001 lane records, vh-base-80b617dd.log)"
  echo ""
} >> "$OUT"

step validate_handoff -- .venv-py312/bin/python tools/validate_handoff.py --require-explicit-ledger-records
echo "-- vh FAIL set vs base:" >> "$OUT"
if diff <(grep '^FAIL ' "$EV/vh-base-80b617dd.log" | sort) \
        <(sed -n '/== STEP: validate_handoff/,/^-- exit/p' "$OUT" | grep '^FAIL ' | sort) >/dev/null 2>&1; then
  echo "   IDENTICAL to base (zero FAIL added by this card)" >> "$OUT"
else
  echo "   *** DIFFERS FROM BASE ***" >> "$OUT"
  diff <(grep '^FAIL ' "$EV/vh-base-80b617dd.log" | sort) \
       <(sed -n '/== STEP: validate_handoff/,/^-- exit/p' "$OUT" | grep '^FAIL ' | sort) >> "$OUT"
fi
step ru_stress_gate -- .venv-py312/bin/python scripts/check-ru-stress-paradigm.py --check
step ru_stress_tests -- .venv-py312/bin/python scripts/test_check_ru_stress_paradigm.py
step derive_forms_check -- .venv-py312/bin/python scripts/derive-ru-forms.py --check
step langpack_lint -- cargo run -q -p lts-langpack-cli -- lint languages/ru-RU
step langpack_validate_ru -- cargo run -q -p lts-langpack-cli -- validate languages/ru-RU
step langpack_validate_ja -- cargo run -q -p lts-langpack-cli -- validate languages/ja-JP
step qa_stories -- .venv-py312/bin/python tools/qa_stories.py --pack languages/ru-RU
echo "== STEP: media_drift_census :: .venv-py312/bin/python - (source in battery-commit3.sh)" >> "$OUT"
.venv-py312/bin/python - >> "$OUT" 2>&1 <<'CENSUS'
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
step langpack_build -- cargo run -q -p lts-langpack-cli -- build languages/ru-RU --out target/langpack-est
step audit_content_tpl -- .venv-py312/bin/python tools/audit_content_templates.py languages/ja-JP languages/ru-RU
step audit_learner_copy -- .venv-py312/bin/python tools/audit_learner_copy.py

echo "" >> "$OUT"
echo "nonzero steps: $(awk -F'\t' '$1 != 0' "$TSV" | wc -l)" >> "$OUT"
echo "EST-BATTERY3-DONE" >> "$OUT"
