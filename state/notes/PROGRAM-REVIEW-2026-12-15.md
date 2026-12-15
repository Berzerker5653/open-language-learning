# Program review 2026-12-15 — deslop + thermo-nuclear + better-ui, whole-program

Method: four fresh-context read-only audits (Tauri Rust backend; React frontend; UI/CSS design system; core crates + gate hygiene), each against the vendored skill rubrics (thermo-nuclear-code-quality-review, deslop, better-ui). Every headline claim below was **independently re-measured by the controller** before inclusion; child-reported counts that did not reproduce are corrected in place. No edits were made by this review. `languages/**` (pack data), harness/journeys, and test-file internals were out of scope.

## Verified baseline measurements

| Measurement | Value | Verified |
| --- | --- | --- |
| lib.rs total / prod / tests | 26,152 / 13,271 / 12,881 | wc ✓ |
| `#[tauri::command]` in lib.rs | 112 of 116 app-wide | grep ✓ |
| lib.rs top-level fns / structs | 359 / 105 | ✓ |
| `map_err(\|e\| e.to_string())` lib.rs | 195 (all scopes) | grep ✓ |
| `Store::open` call sites lib.rs | 149 (all scopes) | grep ✓ |
| manual `from_str::<serde_json::Value>` sites | 21 (13 prod + 8 test) | grep ✓ |
| duplicated `LazyLock<...Mutex<HashMap>>` cache statics | 10 (declaration is multi-line — single-line grep misses; verified by line refs 1026, 2353, 3382, 5474, 6365, 7620, 9676, 11796, 11800, 12611) | ✓ |
| App.tsx useState / useReducer | 173 / 0 | grep ✓ |
| `String(e)` catch sites (non-test TS) | ~100 | ✓ |
| styles.css `:hover` lines / `@media (hover` guards | 12 / **0** | grep ✓ |
| `-webkit-tap-highlight-color` / `forced-colors` blocks | 0 / 0 | grep ✓ |
| CI drift ci.yml→ci.sh | test_qa_asr.py (ci.yml:389), test_check_ru_stress_paradigm.py (ci.yml:393) absent from ci.sh (0 hits); ci.sh:124/135/136 have 3 steps no workflow runs | grep ✓ |
| orphan test files (invoke nowhere) | test_word_timing.py, test_bake_bestof.py, +8 more (0 hits in ci.sh AND .github/workflows/) | grep ✓ |

## Major adjustments (ranked)

### 1. lib.rs is a 26k-line catch-all — split it along its own 21 banner sections (MAJOR)
112 of 116 commands, 359 fns, 105 structs, and 199 tests live in one file. The file *already contains* 21 banner-comment feature sections (onboarding, settings, progression, pathview, goalmap, speech, practice, lesson-plan, scenario-cmd, model-cmd, freewrite, platform) — the split axes exist as scroll-only boundaries; the modules were never cut. Remediation is the exact APP-SPLIT-003 playbook this repo already ran 11 times: pure moves + re-exports so `lts_command_table!` resolves unchanged, tests move with their section, `cargo check` is a complete gate. Start by extracting `util.rs` + `packdata.rs` (the shared couplings that packs.rs/scenarios.rs/serve.rs already reach into via `crate::`).

### 2. Rust shared-infrastructure duplication — four canonical-helper absences (MAJOR, mechanical)
- **13 hand-written JSONL readers** parse to `serde_json::Value` then re-extract fields with `and_then` chains (orth_entries alone is 103 lines), while typed `#[derive(Deserialize)]` parsers for the same shape already coexist in the same file → one `read_jsonl<T: DeserializeOwned>` helper + structs; lenient-parse tests are the semantic spec.
- **10 hand-rolled cache statics** repeat the identical poison-tolerant lock/check/compute/insert body while `packcache.rs::entry()` is the repo's own good pattern and only ever wired for Pack+ActivityRuntime → generalize to `cached<T>(...)`; also switch the uncached entry loaders (orth/kanji/contrast/story/grammar) to Arc-returning cached indices — `lexicon_entries` clones a whole `Vec<LexEntry>` per call for 17 callers today.
- **Settings surface**: 6 getter/setter pairs + 12 command wrappers that differ only by key string (one comment literally says "mirroring the microphone pair"); the Null-clearing rule was already written twice → `read_setting_str`/`write_setting_str` helpers.
- **Two security-relevant copies of fetch policy**: packs.rs and models.rs independently re-implement capped download, sha256 hex-check (`is_hex64` vs `is_sha256_hex`), host validation, and catalog staleness — and packs.rs has the *stricter* redirect machinery models.rs never got → extract `netfetch.rs` + `verify.rs`; this one is a security-hygiene fix, not just dedup.
Plus: `Ctx::open` to collapse the 61× `Store::open` + 51× `current_version` + 28× `active_pack` preamble (which already drifted into two error strings for the same failure), and a blanket `?`-friendly error trait to delete ~195 mechanical `map_err(|e| e.to_string())`.

### 3. CI/gate hygiene — drift is live AGAIN, in both directions (MAJOR for the pipeline, cheap to fix)
Verified: `test_qa_asr.py` and `test_check_ru_stress_paradigm.py` run in CI but the local mirror ci.sh has never run them (a local "CI OK" can print with the RU stress-paradigm gate unexercised — directly relevant to current RU-first work); three local steps (kanji-radicals, build_aux_lexicon tests, `build-aux-lexicon.py --check` provenance-pin check) run on no CI; **10 test files exist that nothing invokes** (including `test_word_timing.py` pinning the one shared python lib, and `test_build_morphology_table.py` pinning the norm_token wire contract); python is pinned 3.12 in CI but ci.sh builds .venv from host python (3.14.9). Fix: add the four missing steps, wire the orphan tests, pin python, and **add a step-inventory diff checker so drift fails loud instead of recurring** (this repo has now caught this same class three times).

### 4. pack.rs `validate()` — an 846-line function inside a 1.1k-line impl (MAJOR, and it gates every content batch)
The function the entire content pipeline flows through (every supply batch, every republish) stacks ~16 named check families in one function body in one file; a second 1.1k-line `impl Pack` lives in audit.rs with three unrelated audit surfaces (licenses/spdx table, lexicon, media) each as one long fn. Remediation: `check_*(&self, diags, &ValidateCtx)` free fns in sibling modules, `validate()` becomes an ordered ~30-line list; split audit.rs three ways. Pure-move risk profile, with 1,163 lines of existing validate tests as the net. This is the highest *leverage* split for future content work.

### 5. React: the APP-SPLIT ladder relocated handlers but not state — change the ladder's end-state (MAJOR)
After 11 slices: App.tsx still holds 173 useState / 0 useReducer, and the extracted modules couple back through 11 `*Deps` interfaces totaling ~257 pass-through fields (capture alone: 54), plus ~55 zero-logic wrapper fns and 10 deps-object literals rebuilt every render. The ladder made the file shorter, not the design smaller — thermo-nuclear's "moves complexity around, doesn't delete it," said by the code's own header comment ("App.tsx still owns every hook"). Next rungs: per-surface slice hooks owning their own useReducer (free-writing is 9 half-coupled useStates today), then the 790-line route-ternary at App.tsx 2685–3477 becomes a route→component map with the ×3 copy-pasted notice blocks and ×4 record closures extracted. Also: `detectInvoke()` called ad-hoc 40× mid-body despite `deps.inv` existing (two acquire paths for one seam); settings.tsx is a 690-line single component with a 34-prop interface; ~100 copy-pasted `String(e)` catch bodies, some rendering **raw engine error text to learners** (real bug-in-waiting, canonical `errorMessage(e, ctx)` helper in primitives is the single home); home.tsx is a 3-concept kitchen sink whose PathView (620 lines) has its own test file proving the seam — pure-move split (path-view.tsx / goal-map.tsx).

### 6. UI polish batch — verified findings from the better-ui walk (QUICK, low-risk)
- **All 12 `:hover` rules are outside `@media (hover: hover)`** and there is no `-webkit-tap-highlight-color` reset: on touch the hover fill/lift **latches after tap** (the .profile-card translateY+shadow lift sticking is the visible one) while the sheet already draws real pressed states with 17 `:active` rules. One wrapper block + a reset list fixes all 12.
- **Radius token drift**: tokens exist (--radius 8 / --radius-sm 6) but 15 decls hardcode 5 more values → four competing "card" radii (8/10/12/14.4px) and three competing chip radii; a 6px literal is the token value written longhand (silent miss on token changes).
- **2 icons can't theme**: the select + disclosure chevrons are CSS data-URI SVGs with hardcoded hex strokes (the app's *only* non-currentColor icons; stay teal on disabled selects; invisible to forced-colors) → mask-image recipe.
- **4 dead rules** verified zero-reference (.badge--mono, .pack-posture-badge, .notice-line, .plan-due-budget) + 1 test-only rule with a self-acknowledged comment.
- .session-summary/.session-panel are byte-identical duplicate blocks (the sheet's own ARCH-HOTSPOT convention says merge).
- forced-colors: 0 blocks; path-node "where I am / review-due" halos are box-shadow-only (info survives via text, salience doesn't) → 1px transparent border fallback.
- One orphan dark-theme shadow rule in an otherwise light-only sheet → delete or gate.
- RTL: app is RTL-capable for pack content but overlay/pill positioning is physical left/right in 29 places vs logical in 11 — real wrong-edge placement under an RTL pack; **defer until an RTL pack is real** (PATH-CONNECT-PILL capture gates make this non-trivial).

### 7. Housekeeping tier (minor, bundle or skip)
Four divergent text normalizers in lib.rs (document them; merge only the pair tests prove identical); walkthrough.tsx process-lifetime globals in shipped code; tab-indicator effect with no dep array + a cast side-channel onto ResizeObserver; serve.rs LAN-pairing state machine (~470 lines) deserves its own module; langpack-cli dispatch has copy-pasted exit-code tails + a 340-line platform-report domain embedded in the CLI file; install/rollback/import-lexicon CLI arms untested (lib-level tests exist, CLI wiring doesn't); ci.sh SKIP-degrades cargo-audit/gitleaks while CI fails closed.

## Deliberately NOT proposed
Dark theme (light palette is a consistent owner convention); Tailwind/CSS-framework migration; touching languages/** pack data; harness.tsx and journeys (test infrastructure, different rubric); any of this during the RU 0.5.7 publish window.

## Sequencing recommendation
- **Wave A (now, parallel-safe, no pack bytes)**: CI drift fixes + drift-checker guard (item 3); UI batch hover-guard + dead rules + icon masks + duplicate-block merge (item 6 subset); `errorMessage` helper + raw-error-render sites (part of item 5).
- **Wave B (after ru 0.5.7 publishes)**: pack.rs validate() split (item 4) first — it gates all future content lanes; then the lib.rs module ladder (item 1) and Rust infra dedups (item 2) as a slice sequence; then the React slice-hook ladder (item 5 core).
- Wave B items are the same proven pure-move-with-proof discipline as APP-SPLIT-003A..K, byte-identity/cargo-check gated per slice.
