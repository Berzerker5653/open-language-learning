#!/usr/bin/env bash
# Reviewer probe: independent allow-list arming matrix + green-at-HEAD + serde_json pin
set -u
WT=/home/hunter/.hermes/cache/scratch/review-sec-audit-wt
OUT=/home/hunter/.hermes/cache/scratch/review-sec-probe
mkdir -p "$OUT"
cd /home/hunter/game-dev/LTS

# fresh scratch worktree at HEAD (never touch live .cargo/audit.toml)
git worktree remove --force "$WT" 2>/dev/null
git worktree prune
git worktree add --detach "$WT" HEAD >/dev/null 2>&1
echo "worktree HEAD: $(git -C "$WT" rev-parse --short HEAD)"
echo

cd "$WT" || exit 1

echo "== PROBE 2a: cargo audit --deny warnings at HEAD (allow-list in force) =="
cargo audit --deny warnings > "$OUT/audit-head.log" 2>&1
echo "exit=$?"
tail -5 "$OUT/audit-head.log"
echo

echo "== PROBE 2b: cargo tree --workspace -i serde_json =="
cargo tree --workspace -i serde_json 2>&1 | head -6
echo

echo "== PROBE 3: Cargo.lock versions at HEAD =="
grep -A1 'name = "serde_json"' Cargo.lock | head -2
grep -A1 'name = "serde"' Cargo.lock | head -2
grep -A1 'name = "serde_core"' Cargo.lock | head -2
grep -A1 'name = "serde_derive"' Cargo.lock | head -2
grep -A1 'name = "pin-project-lite"' Cargo.lock | head -2
echo

echo "== PROBE 1: per-id drop matrix (drop ONE ignore line, cargo audit --no-fetch --deny warnings) =="
IDS="RUSTSEC-2024-0370 RUSTSEC-2024-0449 RUSTSEC-2026-0371 RUSTSEC-2026-0370 RUSTSEC-2026-0372 RUSTSEC-2024-0429 RUSTSEC-2026-0543"
cp .cargo/audit.toml "$OUT/audit.toml.orig"
for id in $IDS; do
  cp "$OUT/audit.toml.orig" .cargo/audit.toml
  grep -v "\"$id\"," .cargo/audit.toml > .cargo/audit.toml.new && mv .cargo/audit.toml.new .cargo/audit.toml
  n=$(grep -c "\"$id\"" .cargo/audit.toml || true)
  cargo audit --no-fetch --deny warnings > "$OUT/drop-$id.log" 2>&1
  rc=$?
  fired=$(grep "^ID:" "$OUT/drop-$id.log" | awk '{print $2}' | paste -sd, -)
  count=$(grep -c "^Crate:" "$OUT/drop-$id.log" || true)
  echo "DROP $id | id-lines-left=$n | exit=$rc | crate-hits=$count | firing-ids=${fired:-none}"
done
cp "$OUT/audit.toml.orig" .cargo/audit.toml
echo
echo "== verify restored file byte-identical to worktree HEAD copy =="
git -C "$WT" diff --stat -- .cargo/audit.toml
echo "(empty above = restored)"
