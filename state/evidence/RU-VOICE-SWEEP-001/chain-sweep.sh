#!/bin/bash
# RU-VOICE-SWEEP-001 P2 chain (BOSGAME): wait for the detached turbo pass,
# settle it to 5,897 rows, tier with the P1-frozen logic, build the piper
# large-v3 confirmation subset, confirm, summarize.
# Marker: CHAIN-STATUS = RUNNING | SETTLED:n | DONE | FAILED:<stage>
cd "$HOME/lts-qa/sweep" || exit 1
exec >> chain.log 2>&1

mark() { echo "$1" > CHAIN-STATUS; echo "[$(date '+%F %T %z')] $1"; }

mark RUNNING

# 1) wait for the running turbo pass to exit (poll 60s)
while pgrep -f "screen-s1s2.py --input population-input-bosgame" >/dev/null 2>&1; do
    sleep 60
done
echo "[$(date '+%F %T %z')] turbo pass exited; rows=$(wc -l < s1s2-population.jsonl)"

# 2) settle: resumable re-runs until every key has a row (max 5 attempts)
for attempt in 1 2 3 4 5; do
    n=$(wc -l < s1s2-population.jsonl)
    [ "$n" -ge 5897 ] && break
    echo "[$(date '+%F %T %z')] settle attempt $attempt: $n/5897 rows"
    python3 scripts/screen-s1s2.py \
        --input population-input-bosgame.jsonl \
        --out s1s2-population.jsonl \
        --model "$HOME/.cache/lts-bench/ggml-large-v3-turbo.bin" \
        --workers 8
done
n=$(wc -l < s1s2-population.jsonl)
mark "SETTLED:$n"
if [ "$n" -lt 5897 ]; then
    mark "FAILED:turbo-settle($n)"
    exit 1
fi

# 3) tier with the P1-frozen S1/S2 logic
python3 scripts/population-tier.py || { mark "FAILED:tier"; exit 1; }

# 4) piper confirmation subset (HARD + positive controls)
python3 scripts/build-confirm-subset.py || { mark "FAILED:subset"; exit 1; }

# 5) reference large-v3 confirmation (memory-scaled workers)
if [ -f piper-confirm-input.jsonl ]; then m=$(wc -l < piper-confirm-input.jsonl); else m=0; fi
AVAIL_GB=$(awk '/MemAvailable/ {print int($2/1048576)}' /proc/meminfo)
W=$((AVAIL_GB / 4)); [ "$W" -lt 1 ] && W=1; [ "$W" -gt 4 ] && W=4
echo "[$(date '+%F %T %z')] confirm: subset=$m workers=$W (MemAvailable ${AVAIL_GB}G)"
if [ "$m" -gt 0 ]; then
    python3 scripts/screen-s1s2.py \
        --input piper-confirm-input.jsonl \
        --out s1s2-piper-confirm.jsonl \
        --model "$HOME/.cache/lts-bench/ggml-large-v3.bin" \
        --workers "$W"
    c=$(wc -l < s1s2-piper-confirm.jsonl)
    if [ "$c" -lt "$m" ]; then
        mark "FAILED:confirm($c/$m)"
        exit 1
    fi
fi

# 6) confirmation summary
python3 scripts/confirm-summary.py || { mark "FAILED:confirm-summary"; exit 1; }

mark DONE