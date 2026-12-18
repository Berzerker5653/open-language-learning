# REFACTOR-RUST-INFRA-001 — Rust shared-infra dedup (review §2 slice ladder)

Board: lts / `t_3158fdc8` (recreated 2026-12-16 from archived `t_14ce592c` — the
original carried `workspace_kind=scratch`, which would have handed the worker a
temp dir instead of the repo; zero comments on the original). Parent contract:
`state/notes/PROGRAM-REVIEW-2026-12-15.md` §2 (Rust shared-infrastructure
duplication — four canonical-helper absences). Precedent discipline:
APP-SPLIT-003A..K / SPLIT-RUST-LIBRS-001 / REFACTOR-PACK-VALIDATE-001 — one
slice per run, gates green per slice, measurements re-taken at run start (the
review's line refs predate the lib.rs slice-A carve and go stale as product
code grows).

## Goal

`apps/desktop/src-tauri/src` carries four pieces of shared infrastructure that
were never extracted. The slice ladder, in card order:

| slice | what | status |
| --- | --- | --- |
| S1 | `netfetch.rs` + `verify.rs` — one capped-GET-with-redirect-policy helper + one sha256/hex/stream-verify helper (**SECURITY-HYGIENE**) | closed 2026-12-16 (t_3158fdc8) |
| S2 | `read_jsonl<T: DeserializeOwned>` + typed entry structs; migrate the hand-written `serde_json::Value` extractors (orth_entries first); lenient-parse tests are the spec | closed 2026-12-17 (t_7bb492c0, runs 664-665) |
| S3 | `cached<T>(cache, root, load)` generalizing `packcache.rs::entry()` (never-cache-failures invariant); migrate the duplicated cache statics; Arc-returning orth/kanji/contrast/story/grammar loaders | closed 2026-12-17 (t_f992f160, run 673) |
| S4 | `read_setting_str`/`write_setting_str` (+bool/device variants) collapsing the `*_at` pairs and wrapper commands; error strings byte-identical (grep the TS side first) | closed 2026-12-17 (t_ae3e8cbb, run 685) |
| S5 | `Ctx::open(data, profile_id)` collapsing the `Store::open` + `current_version` + `active_pack` preamble; both existing error strings kept as defined-once variants | closed 2026-12-18 (t_c8227015) |

Acceptance per slice: the review §2 duplication counts drop to zero for that
slice (grep evidence in `state/evidence/REFACTOR-RUST-INFRA-001/gates.log`);
`cargo test --workspace` green; gates tallied.

## Measured baseline (S1, taken at base 5d23af58, 2026-12-16)

- **Two fetch-policy families, one strict, one not.** `packs.rs` (2,663 lines)
  carries the strict machinery: `checked_start` (:308), `next_hop` (:286),
  `url_policy` (:330, pure, test-replayable), `fetch_capped` (:353,
  `redirects(0)` agent), `read_capped` (:392), plus the resumable variant
  `fetch_capped_resumable` (:647) + `drain_into_file` (:612). `models.rs`
  (1,569 lines) fetches with plain `ureq::get` twice — `refresh_remote_catalog`
  (:222) and `stream_download` (:719) — with **zero per-hop validation**.
  Measured in the vendored ureq 2.12.1: the default agent follows
  `redirects: 5` (agent.rs:262) to ANY destination without re-validating
  scheme or host. So a compromised/misconfigured catalog or artifact host can
  bounce the models fetch chain to an arbitrary server today; the packs path
  cannot. This is the security gap the slice closes.
- **Two hex predicates, different case rules.** `packs.rs::is_hex64` (:124)
  accepts A-F (`is_ascii_hexdigit`); `models.rs::is_sha256_hex` (:194) is
  lowercase-only. The download-time comparison is exact
  (`hex_sha256(&bytes) != entry.sha256`, packs.rs:711) and `hex_sha256`
  emits lowercase — so an uppercase catalog pin passes validation and then
  can NEVER match at download time. A latent validate/verify inconsistency,
  not just duplication. Measured further at slice time: `hex_sha256` itself
  existed a THIRD time — `lts_security::digests::hex_sha256` (crates/security)
  carries a byte-identical body and the same NIST vectors; the review counted
  two copies inside the desktop crate, measurement wins, and verify.rs
  re-exports the security crate's function instead of carrying a copy.
- **Measured redirect reality (curl, 2026-12-16):**
  `https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin`
  → 302 → `https://us.aws.cdn.hf.co/xet-bridge-us/...` (regional xet-bridge
  CDN). `catalog/models.json` payload URLs are all `huggingface.co` (6/6);
  GitHub release-asset URLs 302 to `objects.githubusercontent.com` /
  `release-assets.githubusercontent.com` (the packs.rs allowlist documents
  this). A models host allowlist of exact `huggingface.co`/`github.com`
  strings would BREAK real downloads — the redirect CDNs are not subdomains
  of the artifact hosts (`us.aws.cdn.hf.co` is under `hf.co`).
- **Out of scope, measured:** `explain.rs:197` fetches an operator-configured
  AI endpoint (POST, consent-gated) — not an artifact download; review §2
  counts exactly two fetch-policy copies (packs + models). The 10×
  `"pack not allowlisted"` strings in lib.rs are a pack-ID check, not fetch
  policy.
- **Error-string pins that must survive byte-identical:** `CANCELLED =
  "install cancelled"` (TS pins: `pack-wiring.ts:143` `.includes(...)`,
  `error-message.test.ts:36-37`, `language.test.tsx:401`); the packs policy
  family ("bad url", "url must be https", "host {h} not allowlisted",
  "redirect left https", "redirect host {h} not allowlisted", "too many
  redirects", "redirect without location", "fetch failed: {e}", "read: {e}",
  "response exceeded size limit"); the models families ("catalog fetch
  failed: {e}", "catalog fetch returned {status}", "catalog read failed:
  {e}", "catalog body exceeds the size cap", "catalog is not valid JSON:
  {e}", "download {url}: {e}", "read {url}: {e}", "download exceeded pinned
  size for {path}", "{path}: {e}").

## S1 design decisions (frozen this run)

1. **`netfetch.rs` is the single home** of: `CANCELLED`, `MAX_REDIRECT_HOPS`,
   the `redirects(0)` agent builder, `checked_start`, `next_hop`, `url_policy`,
   `fetch_capped`, `read_capped`. Bodies move byte-identical modulo the
   hosts parameter (a signature the card mandates) and doc-comment adaptation
   where a doc named packs-specific mechanics.
2. **Hosts are a parameter**: `allowed_hosts: &[&str]`; an EMPTY list means
   https-only with no host pinning (the packs catalog treatment). Matching is
   suffix-aware: a host passes when it equals an entry or is a subdomain of
   one (`host == e || host.ends_with(".{e}")` — the leading dot is the
   lookalike guard: `evilhuggingface.co` and `huggingface.co.evil.example`
   both fail). Rationale (measured, above): provider CDNs are regional hosts
   no exact list can enumerate (`us.aws.cdn.hf.co`); every listed domain is
   artifact-provider-controlled, so its subdomains are too. The packs path
   passes its existing 3-host list unchanged — real pack chains are exact
   matches and behavior is identical; the models path passes
   `MODEL_CATALOG_HOSTS = ["raw.githubusercontent.com"]` (the constant
   catalog's home, sync-pinned by a test) and
   `MODEL_PAYLOAD_HOSTS = ["github.com", "githubusercontent.com",
   "huggingface.co", "hf.co"]`.
3. **`verify.rs` is the single home** of the sha256 surface:
   `is_sha256_hex` (canonical rule = the STRICTER former predicate: 64 chars,
   lowercase only — removes the uppercase-pin validate/verify inconsistency;
   catalogs are machine-generated lowercase, no test or fixture pins
   uppercase, recorded in gates.log), `hex_sha256` (in-memory, from packs),
   `stream_sha256` (on-disk, from models), `hash_matches` (from models).
   AMENDED at implementation (measurement): `hex_sha256` is not carried by
   verify.rs at all — `lts_security::digests::hex_sha256` (crates/security)
   proved to be a byte-identical third copy, so verify.rs re-exports it, the
   desktop crate gains the `lts-security` workspace dependency, and the
   single home stays the workspace security crate.
4. **models.rs fetch sites keep their I/O contracts and error strings** while
   gaining the policy: each runs a `redirects(0)` loop that resolves every
   hop through `netfetch::url_policy` before requesting it.
   `refresh_remote_catalog` keeps its 10s timeout, status-200 gate, and cap
   semantics; `stream_download` keeps pinned-size cap + per-chunk progress +
   file-write error strings. The policy functions are shared; only the loop
   skeletons stay module-local because the sinks differ (Vec vs file vs
   status-gated catalog).
5. **Tests move with their code**: the two packs policy tests
   (`redirect_hops_stay_on_allowlisted_hosts_for_downloads`,
   `scripted_redirect_chains_are_accepted_or_refused_hop_by_hop`) move to
   netfetch.rs adapted to the hosts parameter (semantics identical), plus new
   pins: suffix/subdomain acceptance (the measured HF chain), lookalike
   refusal, empty-list https-only, catalog-host sync, and the verify vectors
   (NIST sha256("")/sha256("abc"), stream==memory agreement, uppercase
   refusal documented as the tightening).

## Hard rules (every slice)

- Pure moves + parameterization only where the card mandates; NO behavior
  change beyond the frozen decisions above.
- User-visible error strings byte-identical (pins listed above).
- Per slice: `cargo fmt --all --check`; `cargo clippy -p lts-desktop
  --all-targets -- -D warnings`; `cargo test -p lts-desktop`;
  `cargo test --workspace` green (long batteries as detached `systemd-run`
  units; heartbeat ~10 min).
- Evidence: `state/evidence/REFACTOR-RUST-INFRA-001/gates.log` (before/after
  grep counts, gate results, workspace-test tally) + slice log.
- Shared tree: first action of every run `git log --oneline -5 && git status
  --short`; stage explicit paths only; NEVER `git add -A`; never revert a
  sibling's dirty WIP.
- Gate integrity: never edit/weaken a test or gate to pass; the moved policy
  tests stay semantically identical (hosts parameter substituted).

## Remaining ladder (resume recipe for the next run)

Re-measure at the next run's base (line refs below are the review's, taken
before the lib.rs slice-A carve; where measurement disagrees, measurement
wins and the correction is recorded here):

1. ~~**S2**~~ — **DONE 2026-12-17 (t_7bb492c0).** Measurement corrections
   (measurement wins, per the rule above): the review's "13 hand-written
   `serde_json::Value` extractors" measured as **19 lenient reader sites**
   (16 in lib.rs + 3 in scenarios.rs `PackCopyIndex.load`); `orth_entries`
   measured **95 lines** (1191–1285), not 103; `StoryEntry`'s reader is
   **YAML** (`stories/*.yaml`, `serde_yaml::Value`), not JSONL — typed via
   `StoryRow` + `serde_yaml::from_str`, the one non-JSONL member of the
   slice. Three **strict fail-closed** readers were measured and ruled out
   of scope (they `map_err`/`ok_or` into user-visible errors, they do not
   skip-malformed): lib.rs `"bad contrasts.jsonl"`/`"contrast missing id"`
   (×2 sites) and `"bad sentences entries"`. Shipped as `packrows.rs`:
   `read_jsonl<T>` + row structs (`LexRow`/`OrthRow`/`KanjiRow`/
   `ContrastRow`/`SentenceRow`/`StoryRow`/`IdRow`/`GoalIdRow`/
   `MediaManifestRow`/`ClaimRow`/`SourceRow`) + the audited per-field
   fallback conversions (`lex_entry`, `orth_entry`, `kanji_entry`,
   `contrast_entry`, `sentence_entry`, `story_entry`, `source_claim`) +
   typed `pick_reading`. Evidence: `state/evidence/REFACTOR-RUST-INFRA-001/
   gates.log` S2 addendum.
2. ~~**S3**~~ — **DONE 2026-12-17 (t_f992f160, run 673; code 54742d7b).**
   Measurement corrections (measurement wins, per the rule above): re-grepped
   at base f5c5f925 — **18** poison-tolerant lock sites total
   (`unwrap_or_else(|e| e.into_inner())`), of which exactly **10** are the
   identical lock/check/compute/insert bodies the review counted (its line
   refs are stale post-carve, its count is confirmed): LEXICON_CACHE /
   PACK_CONTENT_CACHE / CLAIM_CACHE / MEDIA_IDS_CACHE / WRITING_CACHE /
   UNIT_CACHE / ASSESSMENT_CACHE / WRITING_LEX_CACHE (lib.rs) + COPY_CACHE
   (scenarios.rs) + PACK_GOALS_CACHE (settings.rs) — all migrated onto
   `packcache::cached<T: Clone>(cache, root, load)`; `entry()` is now a thin
   caller. Ruled out by measurement (recorded, not migrated):
   `AUX_INDEX_CACHE` (OnceLock, not LazyLock; entries carry a stat
   fingerprint because the aux slice is REPLACABLE in place under
   `auxdata/lexicon` — a plain immutable-root memo would serve stale bytes;
   the parse deliberately runs outside the lock), `AUX_INDEX_BUILDS`
   (test-only counter), the warm test's two direct static assertions (test
   observation of LEXICON/CLAIM_CACHE), `ARCHIVE_CACHE` (mod-tests, String
   key + `Vec<u8>` — a different shape, not the PathBuf/Arc memo). The
   review bullet's "Arc-returning cached indices" wording: the card body +
   this ladder scope S3 to **Arc-returning only** (no new loader caches) —
   the five loaders are now `Result<Arc<Vec<T>>, String>`; ~31 call sites
   audited: read-only sites unchanged (deref); `for x in &Arc<Vec<T>>` does
   NOT compile (E0277, rustc-probed) — the two such sites moved to `.iter()`;
   `&Arc<Vec<T>>` → `&[T]` coercion compiles at arg sites (the four
   `learned_kana_set` callers unchanged); consuming sites keep per-call
   clones (card-sanctioned) — `ContrastEntry`/`ContrastItem` gained
   `#[derive(Clone)]` for the one consuming caller. Evidence:
   `state/evidence/REFACTOR-RUST-INFRA-001/gates.log` S3 addendum +
   `slice-s3.log`.
3. ~~**S4**~~ — `read_setting_str`/`write_setting_str` (+bool/device variants)
   **DONE 2026-12-17 (t_ae3e8cbb, run 685; code dafa6757).** Measurement
   corrections (measurement wins, per the rule above): re-grepped at base
   aa883e7f — the recipe's "6 near-identical `*_at` pairs and 12 wrapper
   commands" are review-era figures. The settings surface module
   (settings.rs) carries **5** near-identical pairs (microphone_enabled,
   microphone_device, playback_device, romaji_mode, kana_keyboard) + **10**
   wrapper commands; every pair carried the identical skeleton
   (resume_profile_at + Store::open + get/set_setting + read-back) and the
   device Null-clearing rule was written twice. The review-era 6th/12th is
   the home.rs display-settings pair — a composite (two keys + a computed
   pack_has_stress field, NO resume validation), not "differing only by key
   string"; ruled out by measurement (routing it through the helpers would
   ADD profile validation the path never had — a behavior change).
   explain.rs settings likewise ruled out (composite 4-key struct, URL
   normalization, &Store signature). Shipped as private helpers in
   settings.rs: `settings_store` (the preamble), `read_setting_str`,
   `read_setting_bool(default)`, `write_setting_value` (raw),
   `write_setting_str`, `write_setting_bool`, `write_setting_device` (trim
   + the Null-clearing rule, now written once). The 5 pairs keep their
   exact signatures (the lib.rs round-trip test block pins them, green
   unedited) and per-key semantics (enum validated BEFORE the write,
   filtered enum + default on read, read-back); both error strings
   byte-identical. After-state (settings.rs): Store::open sites 13 -> 4
   (helper + export/import/delete non-pairs), get_setting 5 -> 2,
   set_setting 5 -> 1, resume sites 12 -> 3, Null rule 2 -> 1; the 10
   tauri wrappers stay (TS-pinned IPC surface — TS grepped first:
   settings-slice.ts / settings-wiring.tsx / walkthrough.tsx / settings.tsx
   pin the command names + arg shapes, journeys/harness.tsx mirrors the
   kana error string). Evidence: gates.log S4 addendum + slice-s4.log.
4. ~~**S5**~~ — `Ctx::open(data, profile_id) -> {store, pack_id, version,
   pack_root}` collapsing the `Store::open` + `current_version` +
   `active_pack` preamble; keep BOTH existing error strings ('pack not
   installed', 'no active language pack') as defined-once variants.
   **DONE 2026-12-18 (t_c8227015; code 2a3c0b52).** Measurement
   corrections (measurement wins, per the rule above): re-grepped at base
   a48615e6 — the review-era 61x/51x/28x undercount the grown family; the
   prod-code counts (21 .rs files, test modules excluded) are Store::open
   68, current_version( 59, packs::active_pack( 26, 'pack not installed'
   31, 'no active language pack' 17. Shipped: **ctx.rs** — `Ctx::open` runs
   the preamble in the order every site has always run it (active_pack ->
   first() -> current_version -> Store::open -> pack_root; `packs::active_pack`
   opens the store itself, so the Ctx Store::open never creates a file the
   first line did not already create) + the two consts `NO_ACTIVE_PACK` /
   `PACK_NOT_INSTALLED` (the one definition of each string) + 3 tests.
   **5** in-body-store preamble sites migrated (`practice_queue_at`,
   `writing_submit`, `kanji_list_at`, `shadowing_items_at`,
   `practice_submit_inner`); **12** skeleton sites kept and moved onto the
   consts — 11 no-store sites + the `listening_audio_at` 2-line variant
   (ruled out of Ctx::open by measurement: the card's Ctx carries a store
   they never open — several are per-keystroke hot paths where a Ctx would
   add an unused sqlite connection per call; migrating `listening_audio_at`
   would ADD a 'pack not installed' path that never existed); **15**
   standalone 'pack not installed' sites (12 lib.rs + packs.rs/catalog.rs/
   scenarios.rs) onto `PACK_NOT_INSTALLED` — zero literals remain in prod
   code. Excluded by measurement, recorded: `first_run_steps_at`
   (lenient-by-design — empty pack is a real profile state, owner
   2026-10-12) and `active_pack_id` (the LONG variant string 'no active
   language pack — confirm content inside a pack you have installed',
   TS-pinned journeys/harness.tsx:2009,2028 — a third string, not one of
   the two the contract names; left byte-identical). After-state:
   Store::open 68->66, current_version( 59->55, packs::active_pack( 26->22,
   literals 31->1 / 17->1 (the ctx.rs definition each), skeleton first-line
   sites 18->14. TS untouched (no TS file in the slice; the Rust-side pin
   `content_confirmations_are_attributed_and_rendered_in_the_story_view`
   green unedited). Gates: fmt --check / clippy -D warnings (0 warnings) /
   ctx:: 3/3 / pin 1/1 / `cargo test --workspace` 681 passed / 0 failed /
   3 ignored (unit lts-s5-workspace-test-c8227015, exit 0; +8 vs S4's 673
   = 3 ctx tests + 5 from lanes merged after S4). Evidence: gates.log S5
   addendum + slice-s5.log. **Ladder complete: S1-S5 closed; the review
   §2 remainder is the ~195x mechanical map_err(|e| e.to_string()) item —
   a separate future slice, not stocked.**