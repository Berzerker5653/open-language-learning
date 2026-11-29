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

## Run log

### Run 1 — 2026-11-29 (board t_2c9f51a4) — GATE LANE, partial progress
- **Gate repaired (commit d6bb9f66), 3 defects, each unit-tested in
  scripts/test_check_ru_stress_paradigm.py:**
  1. stress placement keyed the raw combining-acute index, skewing every
     accent after the first in dual-stress dictionary headwords
     (`то́тча́с`, `йо́гу́рт`) — single stresses those heads license could
     never match; now vowel-index-in-stripped-base + 1, and dual-acute
     tokens expand to single placements (Zalizniak's either-stress note).
  2. numbered homograph heads (`1/сло́во с 1c`) failed TOK.match at the
     digit → head=None, so their forms registered under NO head and tokens
     got blamed for placements quoted by unrelated entries
     (`сло́во -> ['полк','разложить']`). Side effect: caught one wrong
     stress the old gate never saw (`па́па`, everyday.jsonl:6).
  3. lexeme mapping: NOUN/ADJF inflection pairs (гонки<->гонка,
     прения<->прение, родословная<->родословный) now accepted via
     lexeme_variants; PRTF/GRND/ADJS bridges REFUSED so the wrong-lexeme
     classes the gate exists for (дорога->дорого́й, устав->устать,
     сдержанный->сдержать) stay violations.
- Table rebuilt from the pinned checkout (gramdict/zalizniak-2010 c39322c
  at ~/.hermes/cache/scratch/zalizniak-2010 — 104239 surfaces, 109866 lines).
- **Allowlist: 156 → 93** (63 entries removed, every removal justified by
  dictionary-attested placement under the taught lexeme's own inflection
  class; 1 new entry added: па́па). 60 unique tokens remain.
- Remaining triage notes for run 2: the bulk are genuine row fixes
  (При́вет x4+caps, Се́годня, У́рок, Ябло́ко, го́рячий, мо́локо, мо́лочный,
  са́хара, йо…/запча́сть, я́иц, мо- class compound nouns
  автобиогра́фия/законопро́ект/налогообложе́ние/нонконформи́ст/робототе́хника/
  экосисте́ма, антиге́рой/антиутопи́я/постмо́дерн, гаранти́рованный/
  обеспе́ченный/согласо́ванный/централизо́ванный/трудоустро́енный/нужда́ющийся/
  проду́манный, обвиня́емый/подозрева́емый); each needs row+sidecar
  (media/words.jsonl, labels.jsonl)+audio re-bake per lts-pack-audio-qa,
  manifest atomic (M2-D-011) + desktop dev-pack install test.
  Do dictionary-context triage FIRST for flagged-but-correct-looking
  tokens: э́то, по́зже, ста́рше, короче́/шире́/слаще́ (comparatives),
  хлеба́ (gen sg IS хлеба́), лесу́ (и́з лесу phrase stress), ря́ды
  (ряды́ = military only), зелено́, ка́жется, ну́жен, найти́, блины́,
  времена́, голоса́, у́зел, пе́тля, отли́в, заме́р, ра́ньше, флуктуа́ция,
  по́лка, уполномо́чия/полномóчия class (полномóчия), марке́р, йогурт class done.
- **NO audio re-bakes were run in run 1.** No bake units in flight.
- Republish owner gate: NOT requested (no row fixes yet; surfacing at the
  end of the run — the allowlist-shrink commit changes no media rows, so
  CI audio-restore drift state is unchanged from FIX-M3-CONTENT-RU-001:
  published archives still predate the repaired manifest and the CI
  `Restore reference-pack audio (published archives)` job fails on push
  until the owner approves a republish).
