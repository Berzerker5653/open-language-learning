# REVIEW-FIX-CI-DRIFT-GUARD-001 — two-axis review verdicts (Pocock SPEC + STANDARDS)

Date: 2026-12-16 · Reviewer: hermes-default (ai-assisted) · Board: lts-REVIEW-FIX-CI-DRIFT-GUARD-001 (t_99eef202)
Subject: commit `b77a7216` fix(ci): ignore the versioned local venv + editor-hook cache in prettier/eslint
Ledger: `4963ce59` · Parent evidence: `state/evidence/FIX-CI-DRIFT-GUARD-001/` · Contract: `state/notes/REVIEW-FIX-CI-DRIFT-GUARD-001.md`
Review run at HEAD `05eb3937` (b77a7216 and 4963ce59 verified ancestors; both already on `origin/main` — carried by a sibling lane's push, provenance verified via `git merge-base --is-ancestor`).

## VERDICT: approved-with-notes — zero defects, no FIX cards, no rework

Axis A PASS, Axis B PASS. Four non-blocking notes (N-1..N-4) below, incl. one measured
correction of the review contract's own sweep expectation. Every command and exit code in
`verify.log` (same dir); probes ran in a scratch worktree only — the live config files
were never modified (`git status --short .gitignore .prettierignore eslint.config.js` empty, logged).

---

## AXIS A — SPEC

### A1. Diff scope = the ignore-drift repair, nothing else — PASS
`git show b77a7216`: exactly 3 files, +13/-0, additions only:
`.gitignore` (+3: comment + `.venv-*/`), `.prettierignore` (+6: comment + `.venv-*` + `.impeccable/`),
`eslint.config.js` (+4: comment + `.venv-*/**` + `**/.impeccable/**`). Zero deletions, zero
non-ignore-file touches, no threshold/step/config semantics moved. The card scope
(venv dir + editor-hook cache excluded from the prettier/eslint walks) is matched exactly;
the editor-hook-cache leg is in the card's own title and the observed trigger artifact
(`packages/ui/.impeccable/hook.cache.json`, parent gates.log [11]) — not scope creep.

### A2. Every added pattern enumerated and proven narrow — PASS
| # | file:line | pattern | semantics (measured tool behavior) | narrow? |
|---|---|---|---|---|
| 1 | .gitignore:50 | `.venv-*/` | dir-only, any depth; covers the machine-generated name `ci.sh:140 VENV=".venv-py${LTS_CI_PY_PIN//./}"` | yes (see rationale) |
| 2 | .prettierignore:10 | `.venv-*` | any `.venv-`-prefixed entry, any depth (also bare files — none exist, see proof) | yes (see rationale) |
| 3 | .prettierignore:11 | `.impeccable/` | dir-only, any depth; exact editor-hook cache dir name | yes |
| 4 | eslint.config.js:13 | `.venv-*/**` | any file under any `.venv-*` dir | yes (see rationale) |
| 5 | eslint.config.js:14 | `**/.impeccable/**` | any file under `.impeccable` at any depth; covers the observed nested `packages/ui/.impeccable/` | yes |

Narrowness proof, not assertion:
- No bare `*.cache`, no `**/dist` widening, no `node_modules`-class or file-extension
  wildcards — every pattern is anchored to either the dot-hidden `venv-` name class or
  the exact tool-cache dir name. A source tree can only hide under them if a developer
  puts real code in a dot-hidden directory named `.venv-*` — a venv-naming-convention class.
- `git ls-files | grep -E "(^|/)\.venv-[^/]*(/|$)|(^|/)\.impeccable(/|$)"` → **zero matches**:
  the commit-message claim "no tracked file leaves the formatter's view" is verified for
  all five patterns (the pattern is anchored so a bare tracked file named `.venv-*` would
  also have matched the grep — none exists).
- The venv **wildcard is the deliberate, measured right tool, not over-breadth**: the
  directory name is generated from the CI python pin (`.github/workflows/ci.yml`
  `python-version:` → `.venv-pyXXX`), so a hard-coded `.venv-py312/` entry would recreate
  exactly the drift class this card exists to police on the next pin bump. The wildcard
  converts "rename must sweep all ignore lists" from a human rule into self-enforcement —
  strictly *more* armed against future drift, which the contract itself demands. The
  contract's example list flags "venv wildcards" as a finding shape; measured here it is
  the narrowest pattern that still covers the generated name set. Judgment recorded, not a defect.

### A3. Completeness cross-check: old-name sweep — CONTRACT PREMISE CORRECTED (N-1), no defect
The rename is `.venv` → `.venv-py312` (parent commit `d938b1d3`, same card). Cross-check as
specified: the old exact name `.venv` is **still present in all three lists**
(.gitignore:47 `.venv/`, .prettierignore:4 `.venv`, eslint.config.js:10 `.venv/**`).
Per the contract's letter ("a leftover old-name entry anywhere is a finding") this is the
flagged shape — but measurement falsifies the premise that the old name is dead weight:

- `scripts/qa-audit.sh:21,29,42` invoke `"$repo/.venv/bin/python"` as the pack-audio QA
  venv **today**; `scripts/qa-segments.README.md:11` and `scripts/qa-segments.py:18`
  document `.venv/bin/python` as the invocation. The rename applied only to **ci.sh's**
  venv; bare `.venv` remains the documented dev/QA-audit venv.
- `.venv` and `.venv-py312` coexist on disk in this very tree (ls -d .venv*), and the
  wildcard `.venv-*` does **not** match bare `.venv` (requires the dash) — the two entry
  classes are complementary by design. Sweeping the `.venv` entries would re-arm the exact
  site-packages-walk failure this card just closed, for the QA-audio lane's venv.

Verdict: the leftovers are **load-bearing and must stay**; "swept" in the contract is
corrected by measurement to "superseded only where the old name is dead; here it is alive
via scripts/qa-audit.sh". This correction belongs to the next reader of the skill lesson.
(Out-of-scope OBS: `.prettierignore:5 .venv-ci` looks like a pre-existing dead-name
candidate — it predates this card and is not part of this rename; not counted against the diff.)

### A4. Process note on the drift window (N-2), not a defect of the reviewed commit
`d938b1d3` (same card, 2026-12-15) renamed the venv **without** sweeping the ignore lists
(`git show --stat d938b1d3` → zero ignore files), opening a real drift window: the local
mirror went red on `prettier --check .` walking `.venv-py312/lib/python3.12/site-packages`
(parent `ci-local-attempt-ci003-fmtred.log`, four `[warn] .venv-py312/.../site-packages/...`
lines verified). `b77a7216` is the honest same-card repair of that window; the skill lesson
("rename a generated dir → sweep ALL ignore lists in the same commit") already encodes it.
The reviewed commit itself is clean; nothing to file.

---

## AXIS B — STANDARDS

### B1. `pnpm fmt:check` green at HEAD — PASS (twice, one run on the real class)
- Live tree at HEAD, real `.venv` + `.venv-py312` present on disk: `pnpm fmt:check` →
  `All matched files use Prettier code style!` exit **0** (prettier 3.9.9, 6.9s). The
  flagged path class physically exists during the run and is skipped — exactly the
  acceptance shape. (Sibling lanes' uncommitted WIP in this tree is prettier-invisible:
  `scripts/ux-live-walk.py` is .py — no python plugin in `.prettierrc.json` — and all
  other dirty paths sit under `state/`, fully .prettierignore'd (line 21).)
- Scratch worktree at HEAD with synthetic badly-formatted probes under `.venv-py312/lib/
  python3.12/site-packages/probepkg/` and `.impeccable/`: probe A `prettier --check .`
  exit **0**, probes not flagged.

### B2. The ignores are load-bearing (scratch-only removals; live config never weakened) — PASS
| probe | removal (worktree only) | result |
|---|---|---|
| B | `.venv-*` + `.impeccable/` out of .prettierignore | exit **1**, `[warn] .impeccable/cache.js` flagged → the `.impeccable/` line alone is that class's only prettier suppression (.impeccable is not in .gitignore) |
| C | `.venv-*/` + `.venv-*` out of .gitignore AND .prettierignore (exact pre-`b77a7216` state for the class) | exit **1**, both probepkg files flagged → **reproduces the recorded pre-fix red class** (same class as fmtred log's site-packages warns) |
| D | none (as-is), `eslint .` | exit **0**, probes ignored; also proves repo lint baseline green at HEAD (eslint 10.12.0) |
| E | `.venv-*/**` + `**/.impeccable/**` out of eslint.config.js (+ the gitignore venv line already gone from probe C = pre-fix state) | exit **1**, `✖ 3 problems (3 errors, 0 warnings)` naming `.venv-py312/.../probepkg/probe.js` and `.impeccable/cache.js` → both eslint additions load-bearing |

Side finding recorded as tool knowledge (N-3): prettier 3.9.9 honors **both** `.gitignore`
and `.prettierignore` by default (probe B alone did NOT flag probepkg; probe C needed
both layers removed) — a single-layer proof would have falsely declared the .gitignore
line decorative. The reviewer matrix proves each added layer does its own job and the
pair together closes the class. Worktree restored (`git checkout --` clean); live configs
untouched (verified, logged in verify.log).

### B3. Commit/ledger hygiene per AGENTS.md + CODING_STANDARDS.md — PASS
- Commit-message claims audited against evidence: "ci.sh builds .venv-py312 in the repo
  root" (ci.sh:140 verified); "the old .venv-only ignore entries let prettier --check .
  walk site-packages" (fmtred log verified); "CI never has a repo-root venv" (consistent
  with parent gates.log [11] CI-immunity attribution); "Generated-artifact ignores only:
  no tracked file leaves the formatter's view" (A2 zero-match proof). All match.
- Separated code/ledger commits (`b77a7216` / `4963ce59`), card-id tagged, conventional
  types — matches lane convention. Ledger claims re-verified live, not trusted:
  "full local ci.sh = CI OK exit 0" → `ci-local-postfix.log` tail `CI OK / CI_SH_EXIT=0`;
  "CI schemas steps 1-35 ALL executed" → live `gh api` re-check of run 49735057893:
  schemas job **38/38 steps success** (superset of the claimed 1-35, zero skipped, zero
  red — claim true, the enumeration simply predates 3 later steps).
- `python3 tools/validate_handoff.py --require-explicit-ledger-records` at HEAD: exit **0**
  (14543 data files checked; the lone WARN is pre-existing `STORY-LISTEN-001` bookkeeping,
  unrelated to this card). task-state `FIX-CI-DRIFT-GUARD-001` = done, attempts 3, all 6
  evidence paths exist on disk; KANBAN done-row present (tasks/KANBAN.md:122).
- This review card carries no ROADMAP/task-state record, per contract (mirrors
  REVIEW-FIX-ERROR-TEXT-HOME-001's registration shape); these verdict files are the record.

---

## Notes routed (non-blocking, no FIX cards required)
- **N-1** Contract sweep expectation corrected: old `.venv` entries are load-bearing
  (`scripts/qa-audit.sh` invokes `$repo/.venv/bin/python`); they must NOT be swept.
  Next reader of the sweep rule: sweep applies only where the old name is dead.
- **N-2** The rename→sweep gap lived inside one card (`d938b1d3`→`b77a7216`); lesson is
  already banked in the lane skill; consider promoting "generated dir name is derived
  from a version pin → ignore with wildcard" as the preferred repair shape.
- **N-3** Prettier 3.9.9 applies `.gitignore` + `.prettierignore` together by default;
  prove ignore-layer effectiveness per layer, not by removing one.
- **N-4** `.prettierignore:5 .venv-ci` is a pre-existing dead-name cleanup candidate
  (outside this rename, outside this card) — future opportunistic hygiene only.

## SIM hook
Nothing appended to `~/.hermes/sim/lts.md`: this review card changed no harness/config/
skills/tooling (evidence-only deliverables under state/evidence/); the reviewed lane
touched ignore lists + ci.sh (already SIM-logged by its own card). Precedent mirrors
REVIEW-FIX-ERROR-TEXT-HOME-001.
