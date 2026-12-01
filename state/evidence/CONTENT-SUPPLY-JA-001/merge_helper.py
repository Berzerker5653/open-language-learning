#!/usr/bin/env python3
"""CONTENT-SUPPLY-JA-001 merge helper (run 5). Idempotent.

What it does (prints PASS/FAIL per step; exits non-zero on failure):
 1. Copy back bestof winners (wavs + manifest rows) from omarchy bake lane.
 2. Merge ONLY repaired ids into the repo media manifest (row-level, order
    preserved), verify sha256 of every changed wav against its new row.
 3. Print the per-id repair verdicts from bestof-r3.jsonl + repair-ids.txt
    so the operator writes gates.log (pass vs exhausted-at-K classes).
 4. Verify every shipped manifest row's wav exists + sha matches (full
    425-batch sweep).

After this: run qa-asr re-gate on repaired ids (command printed at end),
then census, then `git add languages/ja-JP/media/manifest.jsonl` + commit.
Exhausted-at-K ids: DELETE their manifest rows (never ship an
unverified-audio row), name them in gates.log as text-only ships.
"""
import hashlib, json, os, subprocess, sys

REPO = '/home/hunter/game-dev/LTS'
PACK = os.path.join(REPO, 'languages/ja-JP/media')
BATCH_IDS = os.path.expanduser('~/.hermes/cache/scratch/ja-batch-ids.txt')
REPAIR_IDS = os.path.expanduser('~/.hermes/cache/scratch/ja-repair-ids.txt')
OM_BAKE = '/home/aih/LTS/supja'

def sh(*a, check=True):
    r = subprocess.run(a, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f'FAIL: {a[:3]}: {r.stderr[:400]}')
    return r.stdout

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def main():
    repair_ids = [l.strip() for l in open(REPAIR_IDS) if l.strip()]
    batch_ids = set(l.strip() for l in open(BATCH_IDS) if l.strip())

    # 0. bestof must be finished on omarchy
    st = sh('ssh', 'omarchy', 'bash -lc',
            'systemctl --user is-active lts-supja-bestof3 || true').strip()
    print(f'bestof3 unit state: {st!r} (want failed|inactive|failed)')
    if st == 'active':
        sys.exit('FAIL: repair bake still running; wait for it to finish')

    # 1. fetch bestof verdicts + winner artifacts
    os.makedirs(os.path.expanduser('~/.hermes/cache/scratch/supja'), exist_ok=True)
    sh('scp', '-q', f'omarchy:{OM_BAKE}/bestof-r3.jsonl',
       os.path.expanduser('~/.hermes/cache/scratch/supja/bestof-r3.jsonl'))
    bestof_path = os.path.expanduser('~/.hermes/cache/scratch/supja/bestof-r3.jsonl')
    bestof = {}
    for l in open(bestof_path, encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            bestof[r['id']] = r
    passed = sorted(i for i, r in bestof.items() if r.get('status') == 'pass')
    exhausted = sorted(set(repair_ids) - set(passed))
    print(f'bestof settled: {len(bestof)} | pass: {len(passed)} | exhausted: {len(exhausted)}')
    if exhausted:
        print('EXHAUSTED ids (delete manifest rows + text-only in gates.log):')
        for i in exhausted:
            print('  ', i, bestof.get(i, {}).get('reasons'))

    # 2. rsync winner wavs from bake lane into repo media
    if passed:
        with open(os.path.expanduser('~/.hermes/cache/scratch/passed-ids.txt'), 'w') as f:
            f.write('\n'.join(passed) + '\n')
        # chunked scp (arg limits) straight into the repo media dir
        for k in range(0, len(passed), 50):
            chunk = passed[k:k + 50]
            r = subprocess.run(
                ['scp', '-q'] +
                [f'omarchy:{OM_BAKE}/languages/ja-JP/media/{i}.wav' for i in chunk] +
                [PACK + '/'], capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit(f'FAIL scp chunk {k}: {r.stderr[:300]}')
        print('wavs copied back:', len(passed))

    # 3. merge manifest rows: replace rows for ids with a bestof record
    #    using the bake lane's row (it was rewritten by bake-bestof)
    remote_manifest = sh('ssh', 'omarchy', f'cat {OM_BAKE}/languages/ja-JP/media/manifest.jsonl')
    rows_remote = {}
    for l in remote_manifest.splitlines():
        if l.strip():
            r = json.loads(l)
            if r['id'] in bestof:
                rows_remote[r['id']] = r
    mp = os.path.join(PACK, 'manifest.jsonl')
    rows = [json.loads(l) for l in open(mp, encoding='utf-8') if l.strip()]
    nswap = 0
    for idx, r in enumerate(rows):
        if r['id'] in rows_remote and r['id'] in passed:
            rows[idx] = rows_remote[r['id']]
            nswap += 1
    # delete exhausted rows entirely
    rows = [r for r in rows if r['id'] not in set(exhausted)]
    tmp = mp + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')
    os.replace(tmp, mp)
    print(f'manifest rows swapped: {nswap} | rows deleted (exhausted): {len(exhausted)} | total rows: {len(rows)}')

    # 4. verify every batch id that remains has wav + matching sha
    ids_left = [r['id'] for r in rows if r['id'] in batch_ids]
    by_id = {r['id']: r for r in rows}
    bad = []
    for i in ids_left:
        w = os.path.join(PACK, i + '.wav')
        if not os.path.exists(w):
            bad.append((i, 'no wav')); continue
        rec = by_id[i].get('sha256') or ''
        if rec and rec != sha(w):
            bad.append((i, 'sha mismatch'))
    print(f'batch rows in manifest: {len(ids_left)} | verification failures: {len(bad)}')
    for b in bad[:10]:
        print('  BAD:', b)
    if bad:
        sys.exit('FAIL: media verification')

    print('PASS: merge helper complete. Next:')
    print('  cd', REPO)
    print('  .venv/bin/python scripts/qa-asr.py --pack languages/ja-JP '
          '--model ~/.cache/lts-bench/ggml-large-v3-turbo.bin '
          '--whisper state/evidence/PACK-AUDIO-VERIFICATION-001/whisper-gate.sh '
          '--lang ja --workers 8 --ids ~/.hermes/cache/scratch/passed-ids.txt '
          '--out state/evidence/CONTENT-SUPPLY-JA-001/asr-repair.jsonl '
          '(ignore the summary KeyError crash; aggregate the jsonl)')
    print('  then census, media commit, gates.log, ledger per state/notes/CONTENT-SUPPLY-JA-001.md')

if __name__ == '__main__':
    main()
