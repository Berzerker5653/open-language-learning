# Owner confirmation pass — LTS 0.5.0-alpha.1 (2026-12-19)

~15-minute hands-on acceptance for the release-candidate artifact. Everything
machine-checkable has already been run (see `ARTIFACT-PASS-2026-12-19.md`);
this worksheet is the part only you can do. Per ADR-0017 the agent never
marks human gates passed — your verdict, given in plain words in chat, is
recorded here verbatim by the agent.

## What you are confirming

- Build: commit `c3206fab` (main), version **0.5.0-alpha.1**, built today on
  GamingPC. Deb: `target/release/bundle/deb/open-language-learning-platform_0.5.0-alpha.1_amd64.deb`
  (sha256 `031df1c8…6fa4`, finalized).
- Your menu launcher (`openlang-release`) already points at the new build —
  nothing to install unless you want the deb walkthrough too (the agent can
  install it for you on your go-ahead).

## Already machine-verified (no action needed from you)

- Deb builds, metadata correct, payload binary boots (~4 s to home route).
- Accessibility drill (AT-SPI, the tree Orca reads): **PASS — 6 views, 0
  unnamed actionable elements.**
- App boots and walks all 13 routes + native IPC on this machine; full
  walkthrough green in CI on this same commit.

## Your pass — click through and answer each

1. **Launch** from the menu. You should see "Welcome back — pick one to
   continue", then click **Continue Hunter**. Does that gate match what you
   expect day-to-day? (yes/no — if this screen is new to you, say so.)
2. **Hub renders**: Today / Practice / My Words / Progress / Settings all
   open with content. (yes/no per tab if something looks off.)
3. **Scenario play** ⚠ watch-item: open Scenarios, start the first scenario,
   give a response, advance a step. A local automated walk stalled exactly
   here on a throwaway profile (CI on this commit is green — likely
   machine-specific). **If anything hangs or dead-ends here, tell me
   immediately** — repro data is already collected. (works / stalled / other)
4. **Shadowing controls** ⚠ watch-item: open Shadowing — are the Play/Record
   buttons there and clickable? (October's finding-8 retest; the local
   fresh-profile probe saw zero buttons, content state differs.)
   (present+clickable / missing / other)
5. **Microphone picker**: Settings shows the mic picker rendering. (yes/no)
6. **Packs**: your installed packs and the catalog look right (2 installed /
   61 catalog reported by the machine walk). (yes/no/if off)
7. **General feel**: audio plays, text renders, no silently dead controls.
   (ok / list anything off)

## Verdict (agent fills in verbatim from chat)

- Date/time: —
- Owner verdict: — (accept / accept-with-notes / reject)
- Notes: —

On your verdict the agent records it here, commits it into
`state/evidence/RELEASE-EVIDENCE-001/`, and moves RELEASE-EVIDENCE-001 /
REL-001 forward accordingly.