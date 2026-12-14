#!/usr/bin/env bash
# lane gate battery for FIX-JA-STORIES-QA-BAND-001
# run from repo root: bash state/evidence/FIX-JA-STORIES-QA-BAND-001/gate-battery.sh
cd "$(git rev-parse --show-toplevel)" || exit 1
EV=state/evidence/FIX-JA-STORIES-QA-BAND-001

echo "== LEG 0: pack-script measurement (ja sentences with any Cyrillic letter) =="
./.venv/bin/python - <<'EOF'
import json, glob, re
cyr = re.compile('[\u0430-\u044f\u0410-\u042f\u0451\u0401]')
n = hits = 0
for f in glob.glob('languages/ja-JP/sentences/*.jsonl'):
    for line in open(f, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        n += 1
        if cyr.search(json.loads(line).get('text', '')):
            hits += 1
print(f"ja sentences={n} with-cyrillic={hits}")
EOF

echo "== LEG 1: qa_stories ja (acceptance: exit 0, per-story bands shown) =="
./.venv/bin/python tools/qa_stories.py --pack languages/ja-JP; echo "JA_EXIT=$?"

echo "== LEG 2: qa_stories ru (acceptance: exit 0, 20 stories 0 FAIL) =="
./.venv/bin/python tools/qa_stories.py --pack languages/ru-RU; echo "RU_EXIT=$?"

echo "== LEG 3: band-resolution / pack-gate regression pins =="
./.venv/bin/python -m unittest scripts/test_qa_stories.py -v 2>&1; echo "UNIT_EXIT=$?"
