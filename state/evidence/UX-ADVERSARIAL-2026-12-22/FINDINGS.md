# UX-ADVERSARIAL-2026-12-22 — banked adversarial UX sweep

The 2026-12-22 adversarial UX sweep (cron `lts-ux-sweep`, job id `172669da5894`,
run output `lts-ux-sweep-2026-12-22_23-02-28.md`, banked beside this file)
walked the built app headful-under-Xvfb at 1920x1080 and 1366x768 as a
first-timer, an input-abuser, and a confused learner — 3 passes, 86 captured
steps, from onboarding through install, the mic step, Home, all five tabs, and
a real RU session. Its only evidence survived in the agent scratch dir
(`~/.hermes/cache/scratch/ux/`), which prunes after 24h idle, so it is banked
here verbatim: `sweep/` holds the capture runs (`c1366/`, `c1920/`,
`probe1920/`, `a1920/`, `tauri1920/`, the walk scripts, and every step log and
console JSON; `chrome1920/` is the sweep's shot/console run dir, not a browser
profile); `2026-12-21/` is the orphan untracked 2026-12-21 run (15 PNGs,
never had a ledger row) folded into this directory per the card. No file here
exceeds 2 MB; nothing over-cap or raw-browser-profile was included.

Which findings each card picked up:

- `FIX-UX-INSTALL-SELECT-DEADEND-001` — the install/Continue dead end:
  clicking Install and watching the row flip to "Installed" leaves Continue
  disabled ("Select an installed pack to continue…") until the learner
  separately discovers the radio (sweep: the dead end only bites when no row
  was ever selected; see `sweep/probe1920/probe-continue-after-install-only.json`,
  `sweep/c1366/continue-state-*.json`, `sweep/c1920/continue-state-*.json`,
  and the 2026-12-21 install/`12-after-continue.png` shots).
- `FIX-UX-KANJI-PHANTOM-READY-001` — the phantom Kanji affordance
  (`kanjiAvailable` starts optimistic `true`, advertising a drill the pack
  cannot serve) and the raw 422 engine notices (`{"error":"no active language
  pack"}`, `{"error":"pack not installed"}`) that ride into learner-visible
  audio-notice text.
- `DIAG-UX-MIC-SKIP-STALL-001` — the mic-step "Skip for now" stall: once, on
  a junk-name profile, 3 clicks + 2 Enters did nothing with no error shown
  (`sweep/c1366/mic-skip-attempts.json`, `sweep/c1920/mic-skip-attempts.json`);
  not reproduced with a clean name.

Owner-gated taste findings from the same run (learner-copy "pack" vs
"language/course" wording, profile-name input cap/truncation policy) were
deliberately NOT implemented — they stay open owner decisions, named in the
sweep output.
