#!/usr/bin/env python3
"""SUPPLY-CADENCE-OPS-001 acceptance gate: tools/pool_census.py --chain lts-m11
must reproduce state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json.

Reproduction runs the census against the day-330 pack tree (worktree detached
at db9a5aac, the ESCALATE-R15-DEPTHS-001 tip: RU-002/JA-audit content had not
landed then) with the introduced-set re-anchored to the lts-m11 chains.
Usage: python3 repro-gate.py   (exit 0 = all checks PASS)
"""
import json, os, subprocess, sys, tempfile

REPO = os.path.expanduser('~/game-dev/LTS')
REF = f'{REPO}/state/evidence/ESCALATE-R15-DEPTHS-001/census-day330.json'
WT = os.path.join(tempfile.gettempdir(), 'scops-day330-wt')
BASE = 'db9a5aac'  # ESCALATE-R15-DEPTHS-001 ledger/evidence tip (day-330 tree)

def main():
    if not os.path.exists(f'{WT}/.git'):
        subprocess.run(['git', '-C', REPO, 'worktree', 'add', WT, '--detach', BASE],
                       check=True, capture_output=True)
    out = subprocess.run(['python3', 'tools/pool_census.py', WT, '--chain', 'lts-m11'],
                         cwd=REPO, capture_output=True, text=True, check=True).stdout
    repro = json.loads(out)
    ref = json.load(open(REF))
    ok = True
    def chk(name, got, want):
        nonlocal ok
        p = got == want
        ok = ok and p
        print(f"{'PASS' if p else 'FAIL'}  {name}: {got}" + ("" if p else f"  (ref {want})"))
    chk('ru frontier_A1_A2', repro['ru']['frontier_A1_A2_content_singleband'], ref['ru']['frontier_A1_A2'])
    chk('ja frontier_A1_A2', repro['ja']['frontier_A1_A2_content_singleband'], ref['ja']['frontier_A1_A2'])
    chk('ru bands + n_units + n_introduced_rows (exact)',
        {k: repro['ru'][k] for k in ('bands', 'n_units', 'n_introduced_rows')},
        {k: ref['ru'][k] for k in ('bands', 'n_units', 'n_introduced_rows')})
    ja_ls = {}
    for b, ts in repro['ja']['bands'].items():
        if b in ('A1', 'A2', 'B1', 'B2'):
            ja_ls[b] = {'total': sum(v['total'] for k, v in ts.items() if k in ('lex', 'sent')),
                        'pool': sum(v['pool'] for k, v in ts.items() if k in ('lex', 'sent'))}
    chk('ja single-band lex+sent band table (gram excluded per day-330 method note)',
        ja_ls, ref['ja']['bands'])
    print('REPRO-GATE', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
