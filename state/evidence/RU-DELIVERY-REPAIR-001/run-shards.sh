#!/bin/bash
# RU-DELIVERY-REPAIR-001: piper best-of over 299 ids in 4 parallel CPU lanes.
export PATH="$HOME/.cargo/bin:$HOME/.npm-global/bin:$HOME/.local/bin:/usr/local/bin:/usr/sbin:/usr/bin:/bin"
export OMP_NUM_THREADS=6
EV=/home/hunter/game-dev/LTS/state/evidence/RU-DELIVERY-REPAIR-001
PY=/home/hunter/.venvs/piper-tts/bin/python
cd /home/hunter/game-dev/LTS || exit 1
split -n l/4 -d "$EV/ids-299.txt" "$EV/shard-"
for s in "$EV"/shard-0*; do
  n=$(basename "$s")
  ( "$PY" scripts/piper-bestof.py --ids "$s" --out-dir "$EV/cand" --report "$EV/piper-report-$n.jsonl" > "$EV/piper-log-$n.txt" 2>&1 ) &
done
wait
cat "$EV"/piper-report-shard-*.jsonl > "$EV/piper-report.jsonl"
echo "ALL-SHARDS-DONE"
