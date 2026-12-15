#!/usr/bin/env bash
set -u
WT=/home/hunter/.hermes/cache/scratch/review-sec-audit-wt
WT2=/home/hunter/.hermes/cache/scratch/review-sec-audit-pre-prune
OUT=/home/hunter/.hermes/cache/scratch/review-sec-probe
mkdir -p "$OUT"
cd /home/hunter/game-dev/LTS

echo "== 2a-rerun: cargo audit --deny warnings at HEAD (retry; previous run had transient yank-check network error) =="
cd "$WT"
cargo audit --deny warnings > "$OUT/audit-head-rerun.log" 2>&1
echo "exit=$?"
grep -cE "error|warning" "$OUT/audit-head-rerun.log" | sed 's/^/error-warning-lines=/'
tail -3 "$OUT/audit-head-rerun.log"
echo

echo "== full-off at HEAD: remove ALL 7 id lines, expect exit 1 + 7 hits, 0 yanked, 0 vulns =="
cp .cargo/audit.toml "$OUT/audit.toml.orig2"
grep -v '    "RUSTSEC' .cargo/audit.toml > .cargo/audit.toml.t && mv .cargo/audit.toml.t .cargo/audit.toml
cargo audit --no-fetch --deny warnings > "$OUT/audit-full-off.log" 2>&1
echo "exit=$?"
grep -c "^Crate:" "$OUT/audit-full-off.log" | sed 's/^/crate-hits=/'
grep -c "yanked" "$OUT/audit-full-off.log" | sed 's/^/yanked-hits=/'
grep -c "vulnerabilities found" "$OUT/audit-full-off.log" | sed 's/^/vuln-line-hits=/'
grep -c "denied warnings found" "$OUT/audit-full-off.log" | sed 's/^/denied-line-hits=/'
grep "^ID:" "$OUT/audit-full-off.log" | awk '{print $2}' | paste -sd, - | sed 's/^/firing-ids=/'
grep "error:" "$OUT/audit-full-off.log"
cp "$OUT/audit.toml.orig2" .cargo/audit.toml
echo

echo "== dead-id re-derivation: worktree at e2ecb78f^ (8-id audit.toml, post-re-pin lock) =="
git -C /home/hunter/game-dev/LTS worktree remove --force "$WT2" 2>/dev/null
git -C /home/hunter/game-dev/LTS worktree add --detach "$WT2" e2ecb78f^ >/dev/null 2>&1
cd "$WT2"
echo "worktree commit: $(git rev-parse --short HEAD) (parent of e2ecb78f)"
grep -c '"RUSTSEC' .cargo/audit.toml | sed 's/^/ignore-ids-in-file=/'
grep '"RUSTSEC-2026-0381"' .cargo/audit.toml
cargo audit --no-fetch --deny warnings > "$OUT/audit-pre-prune.log" 2>&1
echo "exit=$?  (exit 0 with the 8-id file => the 0381 ignore line was dead: removing it changes nothing, keeping it suppresses nothing)"
grep -c "^Crate:" "$OUT/audit-pre-prune.log" | sed 's/^/crate-hits=/'
tail -3 "$OUT/audit-pre-prune.log"
echo

echo "== advisory-db upstream unaffected list for 0381 =="
grep -n "unaffected" ~/.cargo/advisory-db/crates/webpki-roots/RUSTSEC-2026-0381.md | head -3
