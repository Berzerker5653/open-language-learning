#!/usr/bin/env python3
"""Goal-ladder reachability guard (FIX-M4-SUPPLY-JA-001).

Static check for the self-locking goal-ladder defect class measured live
in month 4 (state/evidence/FIX-M4-SUPPLY-JA-001/rca.md): 43/46 JA hard
prerequisite edges had Unseen bottlenecks — goals whose `required_concepts`
can never receive evidence, so every band behind them stays locked and the
learner hits a supply wall.

Engine semantics mirrored (apps/desktop/src-tauri/src/lib.rs):
  * prereq_satisfied: a hard goal->goal edge G -(target=T,dim,req)-> settles
    on goal_derived_state(T, dim) = MIN over T.required_concepts of the
    derived state of that concept; a concept no routable practice ever
    serves is Unseen forever.
  * unit_goal_locked: a unit unlocks only when every hard prerequisite of
    ITS goal is satisfied; evidence for T arrives only by drilling units
    whose goals have themselves unlocked.

Analysis = least fixed point over two sets, U (goals that can EVER unlock)
and P (goals whose mastery can EVER be proven), starting empty:
  g in U  iff every hard goal-target of g is in P
  t in P  iff some required_concept of t is claimed by an activity of a
            unit whose goal is in U
Circular support (a unit behind T ever proving T) is excluded by the
monotone construction. A targeted goal never reaching P is a DEAD RUNG:
everything gated behind it is unreachable forever.

Policy: dead rungs gating content up to band b1 FAIL (that is the ladder
the supply months ride on — the FIX-M4-SUPPLY-JA-001 defect). Dead rungs
at b2 and above report as WARN: the accepted posture from 630c685e is that
deep-B2 rungs are honestly locked (band-appropriate concepts, no early
leak), and raising that bar is a pedagogy decision, not this guard's.

Usage:
  python3 scripts/check-goal-ladder-reachability.py --pack-dir languages/ru-RU --pack-dir languages/ja-JP
  python3 scripts/check-goal-ladder-reachability.py --self-test

Exit code 0 = no dead rungs at or below b1; 1 = dead rungs found.
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML required (run with the repo venv or a python that has it)")

BAND_ORDER = ["on-ramp", "a1", "a2", "b1", "b2", "c1", "c2", "cp"]
FAIL_MAX_BAND = "b1"


def band_of(goal_id: str) -> str:
    for b in BAND_ORDER:
        if f".{b}." in goal_id:
            return b
    return "?"


def load_pack(pack_dir: Path):
    goals = yaml.safe_load((pack_dir / "curriculum/goals.yaml").read_text())["goals"]
    units = []
    for f in sorted((pack_dir / "curriculum/units").glob("*.yaml")):
        try:
            u = yaml.safe_load(f.read_text())
        except yaml.YAMLError:
            continue
        if isinstance(u, dict):
            units.append(u)
    return goals, units


def analyze(goals, units):
    gmap = {g["id"]: g for g in goals}
    hard_targets = defaultdict(set)   # goal -> hard goal-targets
    targeted = set()
    for g in goals:
        for p in g.get("prerequisites", []) or []:
            if p.get("strength") == "hard" and p.get("target") in gmap:
                hard_targets[g["id"]].add(p["target"])
                targeted.add(p["target"])
    claim_goals = defaultdict(set)    # concept -> goals of claiming units
    claim_units = defaultdict(list)   # concept -> unit ids
    for u in units:
        gid = u.get("goal_id") or ""
        for a in u.get("activities", []) or []:
            for c in a.get("content_refs", []) or []:
                claim_goals[c].add(gid)
                claim_units[c].append(u.get("id") or "?")

    U, P = set(), set()
    while True:
        U2 = {g for g in gmap if hard_targets.get(g, set()) <= P}
        P2 = set()
        for t in targeted:
            for c in gmap[t].get("required_concepts", []) or []:
                if claim_goals.get(c, set()) & U:
                    P2.add(t)
                    break
        if U2 == U and P2 == P:
            break
        U, P = U2, P2
    dead = sorted(targeted - P)
    detail = []
    for t in dead:
        concepts = gmap[t].get("required_concepts", []) or []
        detail.append((t, [(c, claim_units.get(c, [])[:4]) for c in concepts]))
    return dead, detail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack-dir", action="append", default=[])
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        # Negative fixture: a rung whose only concepts are claimed solely
        # by units behind the rung itself.
        goals = [
            {"id": "g.up", "required_concepts": ["c.deep"]},
            {"id": "g.down", "required_concepts": [],
             "prerequisites": [{"target": "g.up", "strength": "hard",
                                "dimension": "recall-meaning",
                                "required_state": "independent"}]},
        ]
        units = [
            {"id": "u.deep", "goal_id": "g.up",
             "activities": [{"content_refs": ["c.deep"]}]},
        ]
        # u.deep carries g.up; g.up has no prereqs so it is U immediately,
        # so this fixture is reachable. The dead shape needs the claiming
        # unit's goal to require the rung:
        units[0]["goal_id"] = "g.down"
        dead, _ = analyze(goals, units)
        assert dead == ["g.up"], f"self-test NEGATIVE missed: {dead}"
        # Adding an anchor claimed by a root unit (goal with no prereqs)
        # clears the rung.
        goals[0]["required_concepts"] = ["c.anchor"]
        units.append({"id": "u.root", "goal_id": "g.root",
                      "activities": [{"content_refs": ["c.anchor"]}]})
        goals.append({"id": "g.root", "required_concepts": []})
        dead, _ = analyze(goals, units)
        assert dead == [], f"self-test POSITIVE failed: {dead}"
        print("SELF-TEST PASS (dead rung detected; anchor clears it)")
        return 0

    fails = 0
    for pd in args.pack_dir:
        p = Path(pd)
        dead, detail = analyze(*load_pack(p))
        hard_fails = [t for t in dead if band_of(t) in BAND_ORDER[:BAND_ORDER.index(FAIL_MAX_BAND) + 1]]
        warns = [t for t in dead if t not in hard_fails]
        if hard_fails:
            fails += 1
        print(f"{'FAIL' if hard_fails else 'PASS'} {p}: dead rungs <= {FAIL_MAX_BAND}: {len(hard_fails)}, warn (b2+, accepted locked-depth posture): {len(warns)}")
        for t, cd in detail:
            if t not in hard_fails:
                continue
            print(f"  DEAD RUNG {t}")
            for c, us in cd:
                print(f"    concept {c} claimed only by locked units: {us}")
        for t in warns:
            print(f"  warn  {t} ({band_of(t)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
