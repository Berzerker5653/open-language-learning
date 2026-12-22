#!/usr/bin/env bash
# CONTENT-SUPPLY-RU-005 lane gate battery (ru lane, RU-004 shape + card battery).
set -uo pipefail
cd /home/hunter/game-dev/LTS
export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$HOME/.npm-global/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
export CARGO_TARGET_DIR="$PWD/target"
OUT=state/evidence/CONTENT-SUPPLY-RU-005
VENV=.venv-py312/bin/python
[ -x "$VENV" ] || VENV=.venv/bin/python
: > "$OUT/gates.log"
: > "$OUT/exits.tsv"
run() {
  local name=$1; shift
  echo "== STEP: $name :: $*" | tee -a "$OUT/gates.log"
  "$@" >> "$OUT/gates.log" 2>&1
  local rc=$?
  echo "-- exit $rc: $name" | tee -a "$OUT/gates.log"
  printf '%s\t%s\n' "$rc" "$name" >> "$OUT/exits.tsv"
  return 0
}
run validate_handoff   "$VENV" tools/validate_handoff.py --require-explicit-ledger-records
run ru_stress_gate     "$VENV" scripts/check-ru-stress-paradigm.py --check
run ru_stress_tests    "$VENV" scripts/test_check_ru_stress_paradigm.py
run derive_forms_check "$VENV" scripts/derive-ru-forms.py --check
run langpack_lint      cargo run -q -p lts-langpack-cli -- lint languages/ru-RU
run langpack_validate_ru cargo run -q -p lts-langpack-cli -- validate languages/ru-RU
run langpack_validate_ja cargo run -q -p lts-langpack-cli -- validate languages/ja-JP
run qa_stories         "$VENV" tools/qa_stories.py --pack languages/ru-RU
run media_drift_census "$VENV" - <<'EOF' || true
import json, hashlib
from pathlib import Path
PACK = Path("languages/ru-RU")
rows = [json.loads(l) for l in open(PACK/"media/manifest.jsonl") if l.strip()]
man_ids = {r["id"] for r in rows}
bad = missing = 0
for r in rows:
    p = PACK/r["file"]
    if not p.exists(): missing += 1; print("MISSING", r["id"]); continue
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != r["sha256"] or p.stat().st_size != r["bytes"]:
        bad += 1; print("DRIFT", r["id"])
orphans = [f.name for f in (PACK/"media").glob("*.wav") if f.name[:-4] not in man_ids]
sup6 = sum(1 for r in rows if ".sup6." in r["id"])
sup6_wav = len(list((PACK/"media").glob("*sup6*.wav")))
print(f"rows={len(rows)} sup6_rows={sup6} sup6_wavs={sup6_wav} drift={bad} missing={missing} orphan_wavs={len(orphans)}")
raise SystemExit(0 if (bad==0 and missing==0 and not orphans and sup6==sup6_wav==160) else 1)
EOF
run langpack_test      cargo test -p lts-langpack
run cargo_fmt          cargo fmt --all --check
run cargo_clippy       cargo clippy -p lts-langpack --all-targets -- -D warnings
run desktop_install    cargo test -p lts-desktop --lib -- installing_a_pack_warms bundled_japanese_pack_installs_and_records russian
run langpack_build     cargo run -q -p lts-langpack-cli -- build languages/ru-RU --out target/langpack-ru5
run audit_content_tpl  "$VENV" tools/audit_content_templates.py languages/ja-JP languages/ru-RU
run audit_learner_copy "$VENV" tools/audit_learner_copy.py
echo "== summary (exit<TAB>step) ==" | tee -a "$OUT/gates.log"
cat "$OUT/exits.tsv" | tee -a "$OUT/gates.log"
awk -F'\t' '$1!=0{bad++} END{print "nonzero steps:", bad+0}' "$OUT/exits.tsv" | tee -a "$OUT/gates.log"
echo RU5-GATES-DONE | tee -a "$OUT/gates.log"
