# RU-REPUBLISH-057-001 — publish ru-RU 0.5.7 + catalog repin (owner RU-first lock-in)

Board: t_55446456 (lts). Playbook: skill `lts-pack-audio-qa`
references/pack-release-publication.md. Precedents: RU-REPUBLISH-055-001
(0.5.6, state/evidence/RC-0.5.6-2026-12-01/) + JA-REPUBLISH-0418-001
(state/evidence/JA-REPUBLISH-0418-001/).

## Frozen contract

- OWNER DIRECTIVE 2026-12-15 (RU-first lock-in): publish is owner-authorized
  ONCE all three dependency cards are CLOSED — closure IS the authorization.
  Dependency closes: CONTENT-SUPPLY-RU-004 `0ab4eab5` (2026-12-15);
  FIX-RU-STRESS-STOIT-COST-002 superseded-with-evidence + FIX-M1-CANARY-P34-P36-001
  joint close `b96dafdc` (2026-12-16); audit R2 close `ab1b1c80` (13/13 GOOD,
  2026-12-16 21:16). Ledger note: stoit-cost's task-state entry retains the
  historical blocked status, so its ROADMAP planning edge is dropped from the
  RU-REPUBLISH-057-001 card with a dated acceptance note (the
  LEDGER-FIX-CANARY-DEP-EDGE-001 pattern); the stoit work rides in 0.5.7
  via bed75909 + 6d4b4e99 regardless.
- OWNER SIGN-OFF (verbatim, board comment 2026-12-16 21:24 MST):
  "Yeah go ahead and publish." — recorded in the build-script header,
  publish.log, and the repin commit message.
- Content freeze (controller note 2026-12-15): freeze = no content commits
  DURING the publish run; the newest landed batch IS the anchor. Anchor
  `9f7e9929` (media close); zero ru content commits anchor..HEAD at the
  publish run; full battery re-run over the enlarged set (621 truly-new wavs
  since tag 6c4e2f43: RU-002/003/004 supply + sup5 + slomat/ustat).
- One GitHub release, immutable + tag ruleset: verify size+sha locally BEFORE
  upload; read back isDraft/isPrerelease + asset digest == local; public
  re-download byte-identical; `git ls-remote` tag sha == pushed head at
  create time (manifest bump ff18cc08 ancestor of the pushed head).
- Catalog re-pin: surgical line-patch of the ru entry only (version/url/
  sha256/size_bytes — exactly 4 lines); ja-JP 0.4.18 entry asserted
  byte-identical; pin values MEASURED FROM THE PUBLISHED asset (download-back
  sha + asset-API size), never from disk.
- 0.5.6 handling: marked SUPERSEDED via release-body edit (0.4.7 precedent);
  NOT deleted, assets kept, published forever as the rollback target.

## What rides in 0.5.7 (vs published 0.5.6, tag 6c4e2f43)

- 22 ru content commits since the tag; member accounting 6248 -> 6876:
  621 truly-new wavs (225 sup2 RU-002 era, 197 sup3 RU-003 era, 177 sup4
  RU-004, 19 sup5, 2 slomat/ustat, 1 other), 11 re-baked wavs each with its
  manifest row rewritten tag..HEAD (p34 native rewrite 6d4b4e99; p36 canary
  3d5c88a1; M12 defect rows af826c12 cp.p09/cp.p39/gotovo; homograph
  e4ad30b1 ustav/zamer; стои́т→сто́ит bed75909; ff18cc08 re-takes
  sup.services.06/vykhodnye/akkuratno), 0 removed; 53 data files changed
  (lexicon/sentence/curriculum shards + manifest + words + labels).
- Card-flagged ids all carried and verified: slomat, ustat, the five
  forms-gap rows (data-only), the 19 sup5 ids, trv03.04 final re-bake
  (sha 2250d805… installed-tree spot check VERIFIED).

## Out of scope (recorded)

- ja-JP: untouched (0.4.18 published + pinned by JA-REPUBLISH-0418-001; the
  ja leg is green — the card's older "ja stays red" assumption is stale).
- No GamingPC artifact rebuild in this lane (O-06 owner action).
- SIM: nothing appended to ~/.hermes/sim/lts.md — tooling unchanged.