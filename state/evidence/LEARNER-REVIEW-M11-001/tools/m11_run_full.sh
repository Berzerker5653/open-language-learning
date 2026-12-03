#!/usr/bin/env bash
# LEARNER-REVIEW-M11-001 ASR full chain on omarchy (CPU-only, ru then ja).
# No queue legs: nothing else is on the CPU lane. Launch-trap defense:
# md5 gate at launch, pilot-20 must be check-clean, LANDED marker.
set -x
cd "$HOME/lts-qa/lts-m11"
export CUDA_VISIBLE_DEVICES=''
P="$HOME/lts-qa/.venv/bin/python"
S="$HOME/lts-qa/scripts/qa-asr.py"
M="$HOME/.cache/lts-bench/ggml-large-v3-turbo.bin"
W="$HOME/lts-qa/whisper-gate.sh"
REPO_MD5=$(cat scripts.md5 2>/dev/null)
if [ -n "$REPO_MD5" ]; then
  LOCAL_MD5=$(md5sum "$S" | cut -d' ' -f1)
  [ "$LOCAL_MD5" = "$REPO_MD5" ] || { echo "MD5_GATE_FAIL $LOCAL_MD5 != $REPO_MD5"; exit 5; }
fi
head -20 asr-ids-ru.txt > asr-ids-ru.pilot.txt
$P -u "$S" --pack ru-RU --model "$M" --whisper "$W" --lang ru --workers 8 --ids asr-ids-ru.pilot.txt --out asr-ru-pilot.jsonl > asr-ru-pilot.log 2>&1
if ! grep -qE "CHECK-ERROR=0$" asr-ru-pilot.log || ! grep -qE "TIMEOUT=0 " asr-ru-pilot.log || ! grep -qE "WAV-MISSING=0 " asr-ru-pilot.log; then
  echo "PILOT_FAIL"; tail -5 asr-ru-pilot.log; exit 2
fi
echo "LANDED $(wc -l < asr-ru-pilot.jsonl)"
$P -u "$S" --pack ru-RU --model "$M" --whisper "$W" --lang ru --workers 8 --ids asr-ids-ru.txt --out asr-ru.jsonl > asr-ru-full.log 2>&1
echo "RU_DONE $(wc -l < asr-ru.jsonl)"
$P -u "$S" --pack ja-JP --model "$M" --whisper "$W" --lang ja --workers 8 --ids asr-ids-ja.txt --out asr-ja.jsonl > asr-ja-full.log 2>&1
echo "JA_DONE $(wc -l < asr-ja.jsonl)"
echo "CHAIN_DONE_M11"
