#!/usr/bin/env bash
# REVIEW-FIX-RU-LEX-MOCH-001: independent census recomputation. BEFORE = detached
# worktree at 75c77c5c^ (content commit's parent), AFTER = live HEAD tree. Same repo
# venv python; the census is deterministic (no network), tool byte-identical in both trees.
set -u
BEFORE_WT=/home/hunter/.hermes/cache/scratch/lts-rev-moch-before
/home/hunter/game-dev/LTS/.venv/bin/python $BEFORE_WT/tools/vocab_coverage_census.py --pack $BEFORE_WT/languages/ru-RU --out /home/hunter/game-dev/LTS/state/evidence/REVIEW-FIX-RU-LEX-MOCH-001/rev-census-before-recompute.json
echo "before exit $?" 
cd /home/hunter/game-dev/LTS && .venv/bin/python tools/vocab_coverage_census.py --out /home/hunter/game-dev/LTS/state/evidence/REVIEW-FIX-RU-LEX-MOCH-001/rev-census-after-recompute.json
echo "after exit $?"
echo CENSUS-RECOMPUTE-DONE
