#!/usr/bin/env bash
# Local mirror of .github/workflows/ci.yml. Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/tauri-env.sh

echo "== rust: format =="
cargo fmt --all --check

echo "== rust: clippy =="
# --no-default-features: lts-desktop defaults custom-protocol (BUILD-DEFAULT-CP-001),
# which embeds the gitignored frontendDist; same reasoning as the CI rust-static
# note in .github/workflows/ci.yml. The default-on build is covered by
# `cargo check -p lts-desktop` after `pnpm build` (platform-compile parity).
cargo clippy --workspace --all-targets --no-default-features -- -D warnings


echo "== packs: media (gitignored bulk audio; parity with the CI restore step) =="
# The reference packs' bulk .wav files are gitignored, so a fresh clone cannot
# pass the media-declared gates until they are restored — the same two calls
# .github/workflows/ci.yml makes in the rust and desktop-smoke jobs. Already
# complete? verify-only costs no download. SKIP_PACK_AUDIO=1 refuses the
# download for an offline run (it then fails loudly rather than testing a
# tree that cannot pass).
restore_pack_audio() {
  local dir=$1
  if ./scripts/fetch-pack-audio.sh --pack-dir "$dir" --work-dir tmp/pack-audio --verify-only >/dev/null 2>&1; then
    echo "media already valid: $dir"
  elif [[ "${SKIP_PACK_AUDIO:-0}" == "1" ]]; then
    echo "FAIL: $dir media is not complete and SKIP_PACK_AUDIO=1 refused the download" >&2
    exit 1
  else
    ./scripts/fetch-pack-audio.sh --pack-dir "$dir" --work-dir tmp/pack-audio
  fi
}
for pack_dir in languages/ja-JP languages/ru-RU; do
  restore_pack_audio "$pack_dir"
done

echo "== rust: test =="
# --no-default-features: CI runs nextest the same way (see BUILD-DEFAULT-CP-001
# note in .github/workflows/ci.yml); fresh trees have no built frontendDist.
cargo test --workspace --no-default-features

echo "== packs: conformance (ja-JP + ru-RU + example template) =="
cargo run -q -p lts-langpack-cli -- validate languages/ja-JP
cargo run -q -p lts-langpack-cli -- lint languages/ja-JP
cargo run -q -p lts-langpack-cli -- test languages/ja-JP
cargo run -q -p lts-langpack-cli -- validate languages/ru-RU
cargo run -q -p lts-langpack-cli -- lint languages/ru-RU
cargo run -q -p lts-langpack-cli -- test languages/ru-RU
cargo run -q -p lts-langpack-cli -- lint tools/pack-templates/example-pack

# PACK-AI-001 conformance proofs: scaffolded packs whose placeholder audio is
# committed (examples/*/media is not gitignored), so install mode runs here
# with no download. Conformance only: they prove a new language can be authored
# with no engine edits, nothing about teaching quality.
for pack in examples/eo-community examples/ar-ma; do
  cargo run -q -p lts-langpack-cli -- validate         "$pack"
  cargo run -q -p lts-langpack-cli -- lint             "$pack"
  cargo run -q -p lts-langpack-cli -- audit-curriculum "$pack"
  cargo run -q -p lts-langpack-cli -- audit-lexicon    "$pack"
  cargo run -q -p lts-langpack-cli -- audit-licenses   "$pack"
  cargo run -q -p lts-langpack-cli -- audit-sources    "$pack"
  cargo run -q -p lts-langpack-cli -- test             "$pack"
done

echo "== web: dependency runner =="
# CI uses pnpm (packageManager pin + pnpm-lock.yaml). A host without pnpm can run
# the same checks through npm against an already-prepared root node_modules — but
# never `npm install`: the repository ships no package-lock.json, so an npm install
# would resolve dependencies unpinned.
if command -v pnpm >/dev/null 2>&1; then
  echo "using pnpm $(pnpm --version)"
  echo "== web: install =="
  pnpm install --frozen-lockfile
  web() {
    case $1 in
      fmt:check) pnpm fmt:check ;;
      lint) pnpm lint ;;
      *) pnpm -r "$1" ;;
    esac
  }
elif [[ -d node_modules ]]; then
  echo "using npm $(npm --version) against the prepared node_modules (no pnpm here; no install performed)"
  # `pnpm -r` walks pnpm-workspace.yaml (apps/*, packages/*) and this repo defines no
  # npm workspaces field, so the same set is walked explicitly. Root-level checks map
  # to the binaries already present in node_modules/.
  web() {
    case $1 in
      fmt:check) ./node_modules/.bin/prettier --check . ;;
      lint) ./node_modules/.bin/eslint . ;;
      *)
        for pkg in apps/*/ packages/*/; do
          [[ -f "$pkg/package.json" ]] || continue
          grep -q "\"$1\":" "$pkg/package.json" || continue
          echo "-- ${pkg%/} $1"
          (cd "$pkg" && npm run "$1")
        done
        ;;
    esac
  }
else
  echo "FAIL: the web stage needs pnpm, or a prepared root node_modules to run through npm" >&2
  exit 1
fi

for stage in fmt:check typecheck lint test build; do
  echo "== web: $stage =="
  web "$stage"
done

echo "== schemas/handoff =="
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install -q -r tools/requirements.txt
.venv/bin/python tools/validate_handoff.py --require-explicit-ledger-records
.venv/bin/python -m unittest discover -s tools -p 'test_validate_handoff.py'
.venv/bin/python scripts/test_generate_pack_audio.py
.venv/bin/python scripts/test_fetch_pack_audio.py
.venv/bin/python scripts/test_renormalize_pack_audio.py
.venv/bin/python -m unittest discover -s scripts -p 'test_new_pack.py'
.venv/bin/python -m unittest discover -s scripts -p 'test_derive_kanji_radicals.py'
.venv/bin/python -m unittest discover -s scripts -p 'test_voice_guard.py'
# FIX-M1-CONTENT-JA-001: ja-JP verb-card integrity gate + its pin tests,
# mirroring the ci.yml schemas-job steps (wired here by
# FIX-CI-SH-JA-LEXICON-MIRROR-001; the local runner silently skipped them).
.venv/bin/python scripts/check_ja_lexicon.py
.venv/bin/python -m unittest discover -s scripts -p 'test_ja_lexicon_check.py'
# FIX-JA-STORIES-QA-BAND-001 pins: story band resolution + loud script-skip.
.venv/bin/python -m unittest discover -s scripts -p 'test_qa_stories.py'
# READER-FLOW-001 off-pack slice: unit tests + committed-slice integrity
# (provenance-pinned sha256; the raw kaikki input is not committed).
.venv/bin/python -m unittest discover -s scripts -p 'test_build_aux_lexicon.py'
.venv/bin/python scripts/build-aux-lexicon.py --check
.venv/bin/python tools/audit_content_templates.py languages/ja-JP languages/ru-RU
.venv/bin/python -m unittest discover -s tools -p 'test_audit_content_templates.py'
.venv/bin/python tools/audit_learner_copy.py
.venv/bin/python -m unittest discover -s tools -p 'test_audit_learner_copy.py'

# The advisory gate below fails closed: any finding outside the allow-list in
# .cargo/audit.toml exits non-zero. The secret scan mirrors the CI gitleaks job.
# Measurements behind the six-entry allow-list:
# state/evidence/SEC-001/cargo-audit-posture.md.
echo "== security: advisory + secret scans (mirror of CI security job) =="
if command -v cargo-audit >/dev/null 2>&1; then
  # cargo-audit 0.22.2 spells the fail-closed flag `--deny warnings`; measured on
  # this toolchain, `--deny-warnings` exits 2 as an unknown argument.
  # The allow-list is `.cargo/audit.toml`, resolved from this repo root - the
  # same working directory as the GitHub `security` job.
  cargo audit --deny warnings
else
  echo "SKIP cargo-audit (install: cargo install cargo-audit --locked)"
fi
if command -v gitleaks >/dev/null 2>&1; then
  gitleaks detect --source . --redact
else
  echo "SKIP gitleaks (install from https://github.com/gitleaks/gitleaks)"
fi

echo "CI OK"
