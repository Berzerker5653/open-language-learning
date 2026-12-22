//! Media adoption smoke: binary media loads and the ja-demo pack stays clean in
//! install mode. Manifest-integrity depth lives in tests/media.rs. Split from
//! tests/validate.rs (REFACTOR-VALIDATE-TESTS-001).

mod common;
use common::*;

use lts_langpack::{Mode, Pack};

#[test]
fn media_assets_load_as_binary_and_pack_stays_clean() {
    let pack = Pack::load_dir(&fixture("ja-demo")).expect("load ja-demo");
    let media = pack.media_files();
    assert!(
        media.contains(&"media/ja.lex.demo.obasan.wav".to_string()),
        "media: {media:?}"
    );
    assert!(
        media.contains(&"media/ja.lex.demo.obaasan.wav".to_string()),
        "media: {media:?}"
    );
    // Phonology + speech profile (assess-guided, calibration null) must
    // validate cleanly in install mode; media never parsed as text.
    let diags = pack.validate(Mode::Install, None);
    assert_eq!(error_count(&diags), 0, "ja-demo install: {diags:?}");
}
