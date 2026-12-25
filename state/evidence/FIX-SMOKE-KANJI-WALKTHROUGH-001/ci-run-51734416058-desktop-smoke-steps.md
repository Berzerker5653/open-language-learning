# CI run 51734416058 (headSha 18da5f2c, first run of the arm-2 fix) — desktop-smoke step table
# Fetched live via gh api repos/.../actions/runs/51734416058/jobs at card close (2026-12-25 MST).
# Job desktop-smoke id 159930727301.
1 completed success :: Set up job
2 completed success :: Run actions/checkout@v5
3 completed success :: Install Tauri system dependencies
4 completed success :: Run pnpm/action-setup@v4
5 completed success :: Run actions/setup-node@v5
6 completed success :: Run dtolnay/rust-toolchain@1.97.1
7 completed success :: Run Swatinem/rust-cache@v2
8 completed success :: Cache published pack archives
9 completed success :: Cache restored pack-audio tree
10 completed success :: Restore reference-pack audio (published archives)
11 completed success :: Run ./scripts/smoke-desktop.sh
17 completed success :: Post Cache restored pack-audio tree
18 completed success :: Post Cache published pack archives
19 completed success :: Post Run Swatinem/rust-cache@v2
20 completed success :: Post Run actions/setup-node@v5
21 completed success :: Post Run pnpm/action-setup@v4
22 completed success :: Post Run actions/checkout@v5
23 completed success :: Complete job
