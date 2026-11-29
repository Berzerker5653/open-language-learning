# FIX-M3-CONTENT-RU-002 — work the RU stress allowlist (156 parked candidates) + owner-gated republish

Follow-up to FIX-M3-CONTENT-RU-001 (SHIPPED 2026-11-29). The full-corpus
reading-vs-paradigm stress sweep (scripts/check-ru-stress-paradigm.py, gate
commit d6cd165c) found 156 PRE-EXISTING candidate violations parked in
scripts/data/ru-stress-allowlist.jsonl. The gate hard-fails on anything NEW;
these are a to-fix queue, NOT exemptions by design — fix a row, delete its
entry, the entry set only shrinks.

## Scope

1. Work the allowlist (batchable across runs; commit partial progress with a
   remaining-count line in this file): for each `file:line id | "token ..."`
   entry, verify against Zalizniak 6th ed. (gramdict/zalizniak-2010 checkout
   c39322c posture — see scripts/derive-ru-forms.py). Many entries are the
   dictionary-head-vs-inflected-form artifact class (e.g. "го́нки attested
   under ['гонки']") — triage FIRST whether the token is actually wrong-stress
   (fix row + re-bake) or the sweep's lexeme-mapping is too strict (fix the
   mapping in the gate, with a test, and delete the entry). Distinguish the
   classes before touching any row.
2. For every row fixed: update readings/text/sidecars (labels/words) and
   re-bake affected audio per lts-pack-audio-qa; manifest rows updated
   ATOMICALLY in the same commit (M2-D-011 posture).
3. Keep UNVERIFIED (625) and SUSPECT (40) counts visible in the run output;
   do not silently promote them.

## Owner gate (hard stop without explicit approval)

Published pack archives (catalog/packs.json pinned releases) predate the
repaired manifest hashes: since FIX-M3-CONTENT-RU-001 the CI
`Restore reference-pack audio (published archives)` jobs will fail on push,
and `scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU` fails against
the live archive. Republishing updated archives is an owner-gated publish —
surface it as one yes/no, never self-serve. Acceptance for the republish leg:
`scripts/fetch-pack-audio.sh --pack-dir languages/ru-RU` green against the
new archive (see lts-pack-audio-qa pack-release-publication reference).

## Acceptance

- allowlist entry count strictly reduced with each fix, every removal naming
  its verification source in the commit message;
- no NEW hard violations (stress gate --check stays green);
- desktop dev-pack install test green whenever audio/manifest rows change;
- gates.log under state/evidence/FIX-M3-CONTENT-RU-002/;
- if republish was NOT approved this run, the CI-drift state is reported
  honestly in the completion summary, not hidden.
