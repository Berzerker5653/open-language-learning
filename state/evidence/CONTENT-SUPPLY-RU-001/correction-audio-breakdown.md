# Correction: audio-engine breakdown counts (S-D1)

Forward correction of defect S-D1 recorded by REVIEW-CONTENT-SUPPLY-RU-001
(`state/evidence/REVIEW-CONTENT-SUPPLY-RU-001/standards.md` §S-D1). The
`edb6f9e0` commit message ("119 qwen3 ono_anna sentences ... 140 piper-ladder
lex clips") and the pre-correction `state/task-state.json` CONTENT-SUPPLY-RU-001
note ("119 ... 139" = 258) misstated the audio-engine breakdown. Re-measured at
correction time from the synthesizer fields of the 259 shipped supply media rows
(tally keyed by the 259 media ids enumerated in `asr-final.jsonl`, joined to
`languages/ru-RU/media/manifest.jsonl`): 120 qwen3-tts (ono_anna) sentence clips
(including 1 bake-bestof K=8 repair) + 139 piper lex clips (ruslan 119,
irina 18, denis 1, dmitri 1) = 259. The earlier "119" is the piper-ruslan count
and "140" the pre-drop lex count, neither being an engine total. The shipped
total (259), every gate number, and all manifest rows are unchanged and correct;
this correction is narrative-only (immutable history — no amend/rebase), and the
task-state note has been patched to the measured breakdown.
