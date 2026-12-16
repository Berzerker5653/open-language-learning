# HARDEN-ERROR-TEXT-GATE-001 — decision record

Board `t_c2a57f9c`. 2026-12-16. Code `c0dac412`, evidence `state/evidence/HARDEN-ERROR-TEXT-GATE-001/gates.log`.
Origin: REVIEW-FIX-ERROR-TEXT-HOME-002 finding F-1 (`state/evidence/REVIEW-FIX-ERROR-TEXT-HOME-002/verdicts.md`),
whose `gate_probes.py` planted three shapes past the live CI-wired keep-list gate. Sentinel hardening only:
zero product behavior, zero TS touched.

## The three rules chosen (and why)

**Family A — catch-scope rule, one flattened pass (P6).** A hit is any flattened
`String(<ident>)` call whose ident is the literal `e` (grandfathered: the shape this gate and the
immutable parent instrument pin, prose keeps included) **or** the catch parameter of an **enclosing**
`catch (<ident>)` scope. Why catch-scope and not "any identifier": every non-`String(e)` coercion in
the tree is unrelated (`String(fill)`, `String(i)`, `String(laterUnits)` — JSX style/attr stringifying);
keying on "a name that can hold a caught value, at a place a value is being caught" is exactly the
charter ("raw engine text from a catch"). Scope = naive brace-match from the catch header over the
flattened text. It is a heuristic, not a parser, and the direction is argued, not assumed: string/JSX
braces can only **widen** a scope, and a wider scope can only ever *add* hits — which the keep list
must then document or route. A sentinel must fail toward detection; the fail-safe direction is the one
it cannot escape into. The every-run `self_check()` pins both halves: `catch (err) { String(err); }`
detected (P6), `String(err)` with no enclosing catch / under a *different* catch parameter, and
`String(<property-expr>)` all undetected.

**Family B — statement-region rule (P5).** Replaced the literal ternary key `instanceof Error ? ` with:
every word-bounded `.message` read sitting in the *statement region* of an `<expr> instanceof <Type>`
occurrence — the region is the forward scan to the first `;` at non-positive brace depth. One rule
covers the ternary (`.message` precedes the `;`), the chained `.message.slice(...)` (P2), and the
guard clause (the `;` inside the `if` block sits at positive brace depth, so the region spans the whole
block). Word-bounding so `.messages`/identifiers cannot join; read positions are claimed once so
nested regions cannot double-count. This is the card's suggested "instanceof + a following `.message`
read before the statement ends" made precise. False-positive containment: an over-long region can only
catch a `.message` in prose or an adjacent statement — and every such catch must be a documented keep
or routed, which is the gate's normal honest-growth mechanism, not a false clean.

**Pinned counts (P7).** Both scans are `Counter`s over (path, trimmed line); every keep entry now pins
its occurrence count, and `_compare` fails in both directions: found > pinned (new site **or** a
duplicate of a documented line — the P7 class) and found < pinned (stale/converted keep). The
caughtMessage line pins 1, so a copy of it anywhere in that file goes red; `self_check()` asserts the
duplicate-counting and the stale-keep rule directly, not just via the real tree.

## Expected new hits that did not materialize (ipc.ts)

The card expected the ipc.ts:47/75 throw-time stringifies as new family-A keeps with the OBS-1 reason.
They are **not** hits under the chosen rule and adding keeps for them would have lied about what the
gate sees: their argument is the property expression `(payload as { error: unknown }).error` — a bare-
ident match cannot fire, and OBS-1 already adjudicated them by-design-invisible ("home is downstream").
The self-check pins that invisibility (the `OBS-1 property-expression shape falsely detected` guard),
so if that shape is ever renamed toward a bare ident of a catch var it will surface as a documented
decision, not drift. Zero keep-list entries were added or changed; the census prediction (11 A + 1 B,
zero live sites in any blind-spot class) verified exactly.

## Harness reading (banked in gates.log)

`gate_probes.py` was re-run **unmodified** — it is the reviewer's immutable evidence. Its `expected`
column is frozen at the pre-hardening observations (the 0s recorded the bypasses), so P5/P6/P7 now
print `UNEXPECTED` and the harness exits 1. **That exit code is the acceptance artifact**: three flips
GREEN→RED, each with its named FAIL line, charter shapes (P1/P2/P3 RED, P4 GREEN) unchanged, post-run
checker `rc=0` on the restored worktree.

## Lane-tier gates run

`checker exit 0 at c0dac412` (self-check PASS, 11 + 1 occurrences all pinned) + the harness above.
tsc/eslint/prettier/vitest N/A per the card: the diff is one Python sentinel file; no test in the tree
imports it (grep `keep_list_check` → this file, the immutable parent, the harness, `scripts/ci.sh`,
`.github/workflows/ci.yml` — path invocations only). CI-wiring untouched: same path, same exit codes,
`check_ci_step_inventory.py` unaffected (no step added/removed).
