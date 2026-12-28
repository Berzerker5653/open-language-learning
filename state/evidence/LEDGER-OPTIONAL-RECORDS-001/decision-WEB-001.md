# WEB-001 — adjudication 2026-12-28 (LEDGER-OPTIONAL-RECORDS-001)

**Decision: blocked (dependency-blocked + unscoped post-1.0 intention). attempts 0.**

ROADMAP (`tasks/ROADMAP.yaml`, card `WEB-001`, milestone M11, P2,
`required_for_desktop_1_0: false`): "Optional web/PWA capability subset". Its only
dependency `REL-001` is `blocked` in `state/task-state.json` (the 1.0 release-candidate
gate), so `ready` would be an instant validator FAIL — and separately untrue: the web
subset has never been owner-scoped and never attempted (attempts 0).

Note for the next reader: web-adjacent **infrastructure** has shipped and is not what
this card means — `WEB-SERVE-001`, `WEB-PROGRESS-001`, `WEB-HISTORY-001` are separate
done cards on the serve/harness lane. WEB-001 itself is the learner-facing browser
product subset (capability reporting + usable reading/listening content in a browser
build) and remains unscoped post-1.0 work.

True state: post-desktop-1.0 optional capability gated behind the release candidate and
awaiting owner scope.
