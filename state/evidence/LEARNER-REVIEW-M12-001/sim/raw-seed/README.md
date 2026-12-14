# raw-seed — intentionally NOT committed

Days 1-270 chain-seed logs. All 540 files are byte-identical copies of
evidence already tracked in git:

- 480 files == `state/evidence/LEARNER-REVIEW-M9-001/sim/raw-seed/`
  (verified byte-for-byte, 2026-12-03 takeover run)
- 60 files == `state/evidence/LEARNER-REVIEW-M9-001/sim/raw/` (days 241-270)

The directory is kept on disk because the m10 helper tools read this path,
but committing it would re-add 474 MB of duplicate blobs (chained seed
growth is O(months^2) — the M1/M2 gitignore entries show the repo policy
against committing seed trees). If this dir is ever wiped, rebuild with:

    cp -a state/evidence/LEARNER-REVIEW-M9-001/sim/raw-seed/. <this dir>/
    cp -a state/evidence/LEARNER-REVIEW-M9-001/sim/raw/. <this dir>/
