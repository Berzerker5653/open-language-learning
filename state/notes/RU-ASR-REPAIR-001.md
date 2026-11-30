# RU-ASR-REPAIR-001 — two stable-garbled ru sentence clips from the M6 ASR subset

P2 from LEARNER-REVIEW-M6-001 M6-D-014. The month-6 served-audio subset
(omarchy ~/lts-qa/lts-m6, large-v3-turbo, md5-gated qa-asr.py) flagged 4/1060
rows. Double audit (re-gate run `asr-ru-recheck.jsonl`, stable ratios — NOT
whisper jitter) leaves TWO genuine garble candidates:

- `ru.sent.cp.p18` — text `Мы еди́м су́п ло́жкой.` heard `Мы идея мсуя
  плаёшкой!` ratio 0.72 (twice, identical).
- `ru.sent.cp.p21` — text `Со́лнце све́тит я́рко.` heard `Сойлын се свеу цит
  ярко.` ratio 0.74 (twice, stable).

(Third flag `ru.lex.family.est` `есть` → `Есть тюрьмы.` is the known
short-clip hallucination class — the word IS heard; route to the phrase-context
treatment only if native audition agrees the bare-word take is bad. Fourth
flag `ru.sent.cp.p20` is duration-suspect (5.20 s > 4.90 s cap) — delivery
class, include in the same re-render set.)

## Contract

Repair per the certified ladder in skill lts-pack-audio-qa: bake-bestof --k 8
on the primary narrator first; residuals → piper-bestof; NEVER atempo;
a clip stubborn at K stays original + native-audition queue (RU reviewer).
Re-gate the new clips with production qa-asr.py; manifest schema law +
`cargo test -p lts-desktop --lib russian_contrast` after any manifest rewrite.
Version bump + verification grep; publishing owner-gated (fix lane only).
Evidence dir state/evidence/RU-ASR-REPAIR-001/ (include the recheck jsonl
already at state/evidence/LEARNER-REVIEW-M6-001/sim/).
Worker protocol per skill lts-concurrent-lane-commits; no publish/tag.
