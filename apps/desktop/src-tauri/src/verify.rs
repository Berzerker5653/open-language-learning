//! Shared digest verification (REFACTOR-RUST-INFRA-001 slice S1, review §2).
//!
//! One sha256/hex surface for both artifact families. Before this module
//! the hex predicate existed twice with DIFFERENT case rules: `packs.rs`
//! `is_hex64` accepted `A-F` (`is_ascii_hexdigit`), `models.rs`
//! `is_sha256_hex` was lowercase-only. The download-time comparison is
//! exact against `hex_sha256`'s lowercase output, so an uppercase catalog
//! pin could pass validation and then never match at fetch time — a
//! latent validate/verify inconsistency, not just duplication. The
//! canonical rule is the stricter one: 64 lowercase hex characters.
//! Catalogs are machine-generated lowercase; no test or fixture pins
//! uppercase.
//!
//! Measured at slice time, the in-memory hasher existed THREE times: the
//! packs.rs copy, and `lts_security::digests::hex_sha256` (the workspace
//! security crate, byte-identical body and the same NIST vectors — the
//! review counted two copies inside the desktop crate; measurement wins).
//! This module therefore re-exports the security crate's function instead
//! of carrying a third copy, and owns the desktop-side surface only.

use sha2::{Digest, Sha256};
use std::fs;
use std::io::Read;
use std::path::Path;

/// True for a full lowercase sha256 hex digest: 64 characters, `0-9a-f`.
pub fn is_sha256_hex(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}

/// sha256 of an in-memory buffer, lowercase hex (the pin format every
/// catalog ships). Single home: `lts_security::digests` — re-exported,
/// never copied again.
pub use lts_security::digests::hex_sha256;

/// SHA-256 of a file, read in chunks — never a whole-file buffer.
pub fn stream_sha256(path: &Path) -> Result<String, String> {
    let mut file = fs::File::open(path).map_err(|e| e.to_string())?;
    let mut hasher = Sha256::new();
    let mut buf = [0u8; 1 << 16];
    loop {
        let n = file.read(&mut buf).map_err(|e| e.to_string())?;
        if n == 0 {
            break;
        }
        hasher.update(&buf[..n]);
    }
    Ok(format!("{:x}", hasher.finalize()))
}

/// True when the file on disk hashes to `want`.
pub fn hash_matches(path: &Path, want: &str) -> Result<bool, String> {
    Ok(stream_sha256(path)? == want)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_hex_rule_is_lowercase_only_and_length_pinned() {
        assert!(is_sha256_hex(&"a".repeat(64)));
        assert!(is_sha256_hex(
            "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
        ));
        assert!(!is_sha256_hex(&"a".repeat(63)));
        assert!(!is_sha256_hex(&"a".repeat(65)));
        assert!(!is_sha256_hex(""));
        // Uppercase is the documented tightening: the former packs-side
        // is_hex64 accepted A-F, but the exact-match download comparison
        // against lowercase hex means an uppercase pin could never have
        // matched at fetch time anyway.
        assert!(!is_sha256_hex(&"A".repeat(64)));
        assert!(!is_sha256_hex(&format!(
            "{}{}",
            "f".repeat(32),
            "F".repeat(32)
        )));
        assert!(!is_sha256_hex(&"z".repeat(64)));
    }

    #[test]
    fn the_digests_match_the_nist_vectors_and_agree_across_surfaces() {
        // NIST FIPS 180-4 sample vectors; both re-verified against
        // `sha256sum` on this tree (state/evidence/REFACTOR-RUST-INFRA-001/
        // gates.log).
        assert_eq!(
            hex_sha256(b""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
        assert_eq!(
            hex_sha256(b"abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
        // Streamed == in-memory over a multi-chunk file, and the stream
        // surface never buffers the whole file.
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("blob.bin");
        let bytes: Vec<u8> = (0..300_000u32).map(|i| (i % 251) as u8).collect();
        fs::write(&path, &bytes).unwrap();
        let streamed = stream_sha256(&path).unwrap();
        assert_eq!(streamed, hex_sha256(&bytes));
        assert!(hash_matches(&path, &streamed).unwrap());
        assert!(!hash_matches(&path, &"0".repeat(64)).unwrap());
        assert!(stream_sha256(&dir.path().join("missing.bin")).is_err());
    }
}
