# FIX-RU-VOICE-LICENSE-001 — finding (2026-11-29)

**Verdict: two of the five word-clip repair voices carry NON-COMMERCIAL
licenses, and one voice's license is unresolved. This blocks a commercial
release of ru 0.5.4's word audio as-is. Owner licensing decision required
(REL-001). No audio, version, or published artifact was changed by this
card.**

All licenses looked up from primary sources on 2026-11-29 (URLs, exact
declarations, and content-hash pinning in `gates.log` in this directory and
in `languages/ru-RU/licenses.jsonl` row notes).

## Findings by voice

| Voice / model | Upstream declaration (as found) | Commercial-use verdict |
| --- | --- | --- |
| piper `ru_RU-ruslan-medium` (606 manifest clips) | MODEL_CARD: dataset ruslan-corpus.github.io, **CC BY-NC-SA 4.0** | **FORBIDDEN as-is** — NonCommercial clause |
| piper `ru_RU-irina-medium` (164 clips) | MODEL_CARD: dataset RHVoice, **License: Unknown** | **UNRESOLVED** — no grant, no prohibition found upstream |
| piper `ru_RU-denis-medium` (4 clips) | MODEL_CARD: dataset OHF-Voice/voice-datasets, **CC0** | clean |
| piper `ru_RU-dmitri-medium` (4 clips, pre-existing; swept in) | MODEL_CARD: dataset OHF-Voice/voice-datasets, **CC0** | clean |
| silero-tts v5_6_ru baya+xenia (15 clips; shipped in published 0.5.4) | repo LICENSE file = **CC BY-NC-SA 4.0** full text (README words it CC-NC-BY; NC present either way; not a MIT `cis_base` exception model) | **FORBIDDEN as-is** — NonCommercial clause |

## Exposure

- **Published**: ru 0.5.4 (released 2026-11-29, RU-REPUBLISH-054-001) contains
  8 silero-baya clips — NC-licensed audio in a distributed archive. Published
  0.5.3 and earlier contain ruslan/irina clips from prior piper lanes
  (606 ruslan + 164 irina manifest rows are cumulative across campaigns).
- The repo states a commercial-ready release intent (owner, LIC-001 era);
  under CC BY-NC-SA a commercial distribution of the pack is not licensed.
- The pack currently declares `content_license: CC0-1.0`, which understates
  the terms on this media layer. The per-voice `model-output` inventory rows
  added by this card make the layer visible; they are the record, not a fix.

## What the owner gate can decide (no agent action taken)

1. Re-render ruslan (606) + irina (164) + silero (15) clips with a clean voice
   (denis/dmitri are CC0-declared and already in the ladder; a CC0 re-bake is
   the mechanical fix, pipeline proven in RU-DELIVERY-REPAIR-001), then
   republish.
2. Contact upstreams: ruslan-corpus owner (relicensing), RHVoice (irina's
   dataset terms).
3. Restrict the release to non-commercial terms (contradicts stated intent).
4. Accept the risk on the published 0.5.4 archive as-is.

## Schema limitation recorded per card contract

The `license-inventory` schema's boolean `redistribution_allowed` cannot
express "allowed for non-commercial only" or "unknown". Rows are recorded
`true` (upstream distributes the voice; redistribution under the recorded
terms is permitted) with the exact terms and this escalation in `license.notes`
— flipping the boolean would be the install kill-switch
(`crates/langpack/src/pack.rs:1107-1122`) and is an enforcement decision for
the owner, not this card. irina uses SPDX `NOASSERTION` (resolvable to the
audit, honest to upstream's "Unknown").
