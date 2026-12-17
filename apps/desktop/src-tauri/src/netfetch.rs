//! Shared network-fetch infrastructure for artifact downloads
//! (REFACTOR-RUST-INFRA-001 slice S1, review §2 — security hygiene).
//!
//! One capped-GET-with-redirect-policy helper for every artifact fetch in
//! the desktop app. Before this module, `packs.rs` carried the strict
//! machinery (https on the start URL and every `Location`, a host
//! allowlist, a bounded hop count) while `models.rs` fetched with ureq's
//! default policy — and the vendored ureq 2.12.1 default agent follows up
//! to five redirects (`redirects: 5`, agent.rs) to ANY destination
//! without re-validating scheme or host. This module is the single home
//! of the stricter policy. Hosts stay a parameter because the allowlists
//! legitimately differ per artifact type (GitHub release infrastructure
//! for packs; GitHub + Hugging Face and their CDNs for model payloads);
//! an empty allowlist means "https only, no host pinning" — the
//! treatment of the operator-configurable pack catalog.

use std::io::Read;

/// The one error string every cancelled install shares; the renderer turns
/// it into the "cancelled, nothing was installed" state rather than a
/// generic failure. Byte-identical because the TS side pins it
/// (`pack-wiring.ts` matches `reason.includes("install cancelled")`).
pub const CANCELLED: &str = "install cancelled";

// Initial request plus at most this many redirects; enforced by
// `url_policy`, which `fetch_capped` drives on every live hop.
const MAX_REDIRECT_HOPS: usize = 5;

/// The agent every policy fetch uses: ureq never follows a redirect itself
/// (`redirects(0)`), so each `Location` goes through `url_policy` and only
/// the re-resolved chain tail is ever requested.
pub fn agent() -> ureq::Agent {
    ureq::AgentBuilder::new().redirects(0).build()
}

/// True when `host` satisfies the allowlist: it equals an entry, or it is
/// a subdomain of one (the `.{entry}` suffix check — the leading dot is
/// the lookalike guard, so `evilhuggingface.co` and
/// `huggingface.co.evil.example` both fail). Provider CDNs live on
/// regional hosts no exact list can enumerate — measured 2026-12-16: a
/// `huggingface.co` resolve URL 302s to `us.aws.cdn.hf.co` — and every
/// listed domain is artifact-provider-controlled, so its subdomains are
/// too.
fn host_allowed(host: &str, allowed_hosts: &[&str]) -> bool {
    allowed_hosts
        .iter()
        .any(|h| host == *h || host.ends_with(&format!(".{h}")))
}

/// Resolve one redirect hop under the fetch policy: stay on https, and
/// stay on the allowlisted hosts when the caller pins any. ureq follows
/// redirects without re-validating the destination, so every hop passes
/// through here (a compromised or misconfigured host cannot bounce the
/// client to an arbitrary server).
fn next_hop(
    current: &url::Url,
    location: &str,
    allowed_hosts: &[&str],
) -> Result<url::Url, String> {
    let next = current
        .join(location)
        .map_err(|_| "bad redirect location")?;
    if next.scheme() != "https" {
        return Err("redirect left https".into());
    }
    if !allowed_hosts.is_empty() {
        let host = next.host_str().ok_or("redirect has no host")?;
        if !host_allowed(host, allowed_hosts) {
            return Err(format!("redirect host {host} not allowlisted"));
        }
    }
    Ok(next)
}

/// Check the start URL under the same rules the hops are checked under:
/// https always, allowlisted host when the caller pins any.
pub(crate) fn checked_start(start: &str, allowed_hosts: &[&str]) -> Result<url::Url, String> {
    let url = url::Url::parse(start).map_err(|_| "bad url")?;
    if url.scheme() != "https" {
        return Err("url must be https".into());
    }
    if !allowed_hosts.is_empty() {
        let host = url.host_str().ok_or("url has no host")?;
        if !host_allowed(host, allowed_hosts) {
            return Err(format!("host {host} not allowlisted"));
        }
    }
    Ok(url)
}

/// The redirect policy as a pure function: `start` plus the `location`
/// values a server returned, resolved one hop at a time into the full
/// chain. Rules: https on the start URL and every hop; every host
/// allowlisted (start and hops) when `allowed_hosts` is non-empty; at
/// most `MAX_REDIRECT_HOPS` redirects. No socket is involved, so the
/// tests can replay a scripted chain offline — and `fetch_capped`
/// replays every live `Location` back through this same function, so the
/// scripted chain is exactly the chain a real download walks (R01).
pub(crate) fn url_policy(
    start: &str,
    hops: &[String],
    allowed_hosts: &[&str],
) -> Result<Vec<url::Url>, String> {
    let mut chain = vec![checked_start(start, allowed_hosts)?];
    for (i, loc) in hops.iter().enumerate() {
        if i >= MAX_REDIRECT_HOPS {
            return Err("too many redirects".into());
        }
        chain.push(next_hop(&chain[i], loc, allowed_hosts)?);
    }
    Ok(chain)
}

/// GET with per-hop policy and a hard size cap. `allowed_hosts` enforces
/// the host allowlist on every hop when non-empty (pack downloads, model
/// payloads); the operator-configurable catalog URL is passed an empty
/// list and is only held to https. ureq never follows a redirect itself
/// (`redirects(0)`): each `Location` goes through `url_policy`, and only
/// the re-resolved chain head is ever requested. `on_bytes` sees the
/// running total actually read and `cancelled` is consulted before every
/// hop and every read chunk, so a cancel stops the transfer at the next
/// byte boundary.
pub(crate) fn fetch_capped(
    start: &str,
    max_bytes: u64,
    allowed_hosts: &[&str],
    on_bytes: &mut dyn FnMut(u64),
    cancelled: &dyn Fn() -> bool,
) -> Result<Vec<u8>, String> {
    let agent = agent();
    let mut hops: Vec<String> = Vec::new();
    loop {
        if cancelled() {
            return Err(CANCELLED.into());
        }
        let url = url_policy(start, &hops, allowed_hosts)?
            .pop()
            .expect("url_policy never returns an empty chain");
        let resp = agent
            .get(url.as_str())
            .call()
            .map_err(|e| format!("fetch failed: {e}"))?;
        if !(300..400).contains(&resp.status()) {
            return read_capped(resp.into_reader(), max_bytes, on_bytes, cancelled);
        }
        let loc = resp.header("location").ok_or("redirect without location")?;
        hops.push(loc.to_string());
    }
}

/// Drain a response body under the hard size cap: the read aborts the
/// moment the running total passes `max_bytes`, so an oversized body
/// never lands in memory in full. Separate from the socket so tests can
/// drive it with an in-memory reader. `on_bytes` is called with the real
/// cumulative count after every chunk (measured progress, never a timer),
/// and `cancelled` is consulted before every chunk.
pub(crate) fn read_capped(
    mut reader: impl Read,
    max_bytes: u64,
    on_bytes: &mut dyn FnMut(u64),
    cancelled: &dyn Fn() -> bool,
) -> Result<Vec<u8>, String> {
    let mut bytes = Vec::new();
    let mut buf = [0u8; 1 << 16];
    loop {
        if cancelled() {
            return Err(CANCELLED.into());
        }
        let n = reader.read(&mut buf).map_err(|e| format!("read: {e}"))?;
        if n == 0 {
            break;
        }
        bytes.extend_from_slice(&buf[..n]);
        if bytes.len() as u64 > max_bytes {
            return Err("response exceeded size limit".into());
        }
        on_bytes(bytes.len() as u64);
    }
    Ok(bytes)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The pack-download allowlist shape the moved packs tests were
    /// written against (byte-for-byte `packs::ALLOWED_HOSTS`): the exact
    /// hosts of the real GitHub release chains, which also act as domain
    /// roots under the suffix rule.
    const TEST_HOSTS: [&str; 3] = [
        "github.com",
        "objects.githubusercontent.com",
        "release-assets.githubusercontent.com",
    ];

    #[test]
    fn redirect_hops_stay_on_allowlisted_hosts_for_downloads() {
        let github = url::Url::parse("https://github.com/o/r/releases/download/v/p.lpk").unwrap();
        // The documented GitHub page -> asset CDN hop is allowed.
        let cdn = next_hop(
            &github,
            "https://objects.githubusercontent.com/x",
            &TEST_HOSTS,
        )
        .unwrap();
        assert_eq!(cdn.host_str().unwrap(), "objects.githubusercontent.com");
        // A bounce to an arbitrary host is rejected (the loophole ureq 2.x
        // would otherwise follow silently).
        assert!(next_hop(&github, "https://evil.example/p.lpk", &TEST_HOSTS).is_err());
        // Downgrade to http is rejected.
        assert!(
            next_hop(
                &github,
                "http://objects.githubusercontent.com/x",
                &TEST_HOSTS
            )
            .is_err()
        );
        // Relative Locations resolve against the current url.
        let rel = next_hop(&github, "/redirect/x", &TEST_HOSTS).unwrap();
        assert_eq!(rel.host_str().unwrap(), "github.com");
        // The operator-configured catalog URL is held to https only.
        let cat = url::Url::parse("https://example.org/packs.json").unwrap();
        let moved = next_hop(&cat, "https://cdn.example.org/packs.json", &[]).unwrap();
        assert_eq!(moved.host_str().unwrap(), "cdn.example.org");
        assert!(next_hop(&cat, "http://cdn.example.org/packs.json", &[]).is_err());
    }

    /// R01 acceptance: the redirect rules live in one pure function that
    /// `fetch_capped` replays every live `Location` through, so these
    /// scripted chains are exactly what a real download walks — with no
    /// socket, no timing, and no flakiness.
    #[test]
    fn scripted_redirect_chains_are_accepted_or_refused_hop_by_hop() {
        let start = "https://github.com/Berzerker5653/open-language-learning/releases/download/org.openlanguage.ja-jp.reference-0.4.0/ja-jp-reference-0.4.0.lpk";
        // What GitHub actually answers today for a release-download URL:
        // a 302 to the release-asset CDN. Both pinned catalog entries take
        // this hop, so refusing it is what broke native install (R01).
        let asset_cdn = "https://release-assets.githubusercontent.com/github-production-release-asset/1/2?Expires=1&Signature=x";
        let chain = url_policy(start, &[asset_cdn.into()], &TEST_HOSTS)
            .expect("GitHub's asset hop is allowlisted");
        assert_eq!(chain.len(), 2);
        assert_eq!(chain[0].host_str().unwrap(), "github.com");
        assert_eq!(
            chain[1].host_str().unwrap(),
            "release-assets.githubusercontent.com"
        );

        // The full documented chain still works too: the long-standing
        // object CDN redirecting on to the current release-asset CDN.
        let chain = url_policy(
            start,
            &[
                "https://objects.githubusercontent.com/github-production-release-asset/1/2?x=1".into(),
                "https://release-assets.githubusercontent.com/github-production-release-asset/1/2?Expires=1&Signature=x".into(),
            ],
            &TEST_HOSTS,
        )
        .expect("github -> objects -> release-assets is accepted");
        assert_eq!(chain.len(), 3);
        assert_eq!(
            chain[1].host_str().unwrap(),
            "objects.githubusercontent.com"
        );
        assert_eq!(
            chain[2].host_str().unwrap(),
            "release-assets.githubusercontent.com"
        );

        // A bounce to an arbitrary host, even after an allowed first hop.
        assert!(
            url_policy(
                start,
                &[asset_cdn.into(), "https://evil.example/p.lpk".into()],
                &TEST_HOSTS
            )
            .is_err()
        );
        // An https -> http downgrade mid-chain is refused.
        assert!(
            url_policy(
                start,
                &["http://release-assets.githubusercontent.com/x".into()],
                &TEST_HOSTS
            )
            .is_err()
        );
        // A relative Location stays on the current host.
        let moved = url_policy(asset_cdn, &["/other/path".into()], &TEST_HOSTS).unwrap();
        assert_eq!(
            moved[1].as_str(),
            "https://release-assets.githubusercontent.com/other/path"
        );
        // The hop budget is enforced: at the limit it resolves, one more is
        // refused instead of followed (a loop cannot spin the client).
        let looping = "https://github.com/o/r/redirect".to_string();
        assert!(
            url_policy(
                start,
                &vec![looping.clone(); MAX_REDIRECT_HOPS],
                &TEST_HOSTS
            )
            .is_ok()
        );
        assert!(url_policy(start, &vec![looping; MAX_REDIRECT_HOPS + 1], &TEST_HOSTS).is_err());
        // The start URL is held to the same rules as a hop: no off-allowlist
        // host, no plaintext.
        assert!(url_policy("https://evil.example/p.lpk", &[], &TEST_HOSTS).is_err());
        assert!(url_policy("http://github.com/o/r/x", &[], &TEST_HOSTS).is_err());
        // The operator-configured catalog is https-only, not host-locked.
        assert!(
            url_policy(
                "https://example.org/packs.json",
                &["https://cdn.example.org/packs.json".into()],
                &[]
            )
            .is_ok()
        );
        assert!(
            url_policy(
                "https://example.org/packs.json",
                &["http://cdn.example.org/packs.json".into()],
                &[]
            )
            .is_err()
        );
    }

    /// REFACTOR-RUST-INFRA-001 S1: the models-side allowlist shape —
    /// provider domains plus the CDN zones their artifacts redirect to.
    /// Measured 2026-12-16 (curl): a huggingface.co resolve URL 302s to
    /// `us.aws.cdn.hf.co` (regional xet-bridge CDN), and GitHub release
    /// assets 302 to the `githubusercontent.com` CDNs. Every subdomain
    /// of a listed provider domain passes; lookalikes and arbitrary
    /// hosts do not.
    #[test]
    fn provider_cdn_subdomains_pass_and_lookalikes_do_not() {
        let hosts = [
            "github.com",
            "githubusercontent.com",
            "huggingface.co",
            "hf.co",
        ];
        let start = url::Url::parse("https://huggingface.co/o/r/resolve/main/f.bin").unwrap();
        // The measured hop target: a regional xet-bridge host under hf.co.
        let cdn = next_hop(&start, "https://us.aws.cdn.hf.co/x?sig=1", &hosts).unwrap();
        assert_eq!(cdn.host_str().unwrap(), "us.aws.cdn.hf.co");
        // GitHub's release-asset CDNs are subdomains of githubusercontent.com.
        let gh = url::Url::parse("https://github.com/o/r/releases/download/v/f.lpk").unwrap();
        assert!(next_hop(&gh, "https://objects.githubusercontent.com/x", &hosts).is_ok());
        assert!(
            next_hop(
                &gh,
                "https://release-assets.githubusercontent.com/x",
                &hosts
            )
            .is_ok()
        );
        // Lookalikes fail: the suffix check requires the dot boundary, so
        // hosts that merely CONTAIN a listed name are not subdomains.
        for evil in [
            "https://evilhuggingface.co/x",
            "https://huggingface.co.evil.example/x",
            "https://github.com.evil.example/x",
            "https://notgithub.com/x",
            "https://hf.co.evil.example/x",
        ] {
            assert!(
                next_hop(&start, evil, &hosts).is_err(),
                "{evil} must be refused"
            );
        }
        // An arbitrary host is refused even from an allowed start.
        assert!(next_hop(&start, "https://evil.example/x", &hosts).is_err());
        // The start URL itself is held to the same list.
        assert!(checked_start("https://evil.example/x", &hosts).is_err());
        assert!(checked_start("https://huggingface.co/x", &hosts).is_ok());
    }

    /// An empty allowlist is the https-only treatment (the
    /// operator-configurable catalog shape): any https host passes,
    /// plaintext never does.
    #[test]
    fn empty_allowlist_holds_every_url_to_https_only() {
        assert!(checked_start("https://example.org/catalog.json", &[]).is_ok());
        assert!(checked_start("http://example.org/catalog.json", &[]).is_err());
        let start = url::Url::parse("https://example.org/catalog.json").unwrap();
        assert!(next_hop(&start, "https://cdn.example.org/next", &[]).is_ok());
        assert!(next_hop(&start, "http://cdn.example.org/next", &[]).is_err());
    }

    /// read_capped is socket-free by design: an oversized body aborts the
    /// moment the running total passes the cap (the full body never
    /// accumulates), `on_bytes` reports real cumulative counts, and a
    /// cancelled fetch never reads at all.
    #[test]
    fn read_capped_enforces_the_cap_and_the_cancel_flag() {
        let payload: Vec<u8> = (0..131_072u32).map(|i| (i % 251) as u8).collect();

        // Oversized: the running total passes the cap on the second chunk
        // and the read aborts there.
        let mut reader = std::io::Cursor::new(payload.clone());
        let mut seen: Vec<u64> = Vec::new();
        let err = read_capped(&mut reader, 100_000, &mut |n| seen.push(n), &|| false).unwrap_err();
        assert_eq!(err, "response exceeded size limit");
        assert_eq!(seen, vec![65_536]);

        // Within the cap: every byte lands and the last report is the real
        // cumulative total.
        let mut reader = std::io::Cursor::new(payload);
        let mut total = 0u64;
        let got = read_capped(&mut reader, 200_000, &mut |n| total = n, &|| false).unwrap();
        assert_eq!(got.len(), 131_072);
        assert_eq!(total, 131_072);

        // Cancelled: nothing is read at all.
        let mut reader = std::io::Cursor::new(vec![0u8; 16]);
        let err = read_capped(&mut reader, 100, &mut |_| {}, &|| true).unwrap_err();
        assert_eq!(err, CANCELLED);
    }
}
