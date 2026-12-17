//! Lexicon script-purity + stress audit (`audit-lexicon`). Carved from
//! `audit.rs` as a pure move (REFACTOR-PACK-VALIDATE-001, review §4).

use crate::diagnose::{Diagnostic, Severity};
use crate::pack::Pack;
use serde_json::Value;

impl Pack {
    /// Lexicon script-purity + stress audit (`audit-lexicon`).
    /// Catches writing-system contamination (Latin/Hangul/precomposed
    /// accented Latin inside Cyrillic or kana fields) and Russian word
    /// stress defects (missing/multiple combining marks). Dictionary
    /// cross-checks (JMdict, Zalizniak) stay offline review tooling —
    /// this gate asserts only self-consistency, no third-party data.
    ///
    /// Learner-visible transliteration content is part of this gate:
    /// `reading_transliteration_not_latin` rejects a `transliteration_system`
    /// reading whose text carries kana or an ASCII digit (measured ja-JP
    /// defect class: "kentoう", "ronso2", "jiゅnり"); `romaji_contains_kana`
    /// rejects kana inside a sentence's `romaji` field (digits stay legal
    /// there — sentence texts legitimately contain Arabic numerals); and
    /// `form_script_mismatch` tightens the hiragana/katakana label check —
    /// the union-block check below cannot tell マナー from まなぶ, while
    /// U+30FC (prolonged sound mark) and U+30FB (middot) stay neutral and a
    /// genuinely mixed word (エコくるま) keeps its label, because no single
    /// script label describes it.
    pub fn audit_lexicon(&self) -> Vec<Diagnostic> {
        let mut diags = Vec::new();
        for inst in self
            .instances
            .iter()
            .filter(|i| i.schema == "lexicon-entry")
        {
            let id = inst.value.get("id").and_then(Value::as_str).unwrap_or("?");
            // The script-tagged readings are the pack's declared
            // pronunciations: they anchor the form check below and name,
            // in the messages, what a transliteration is supposed to spell.
            let declared_reading: Vec<&str> = inst
                .value
                .get("readings")
                .and_then(Value::as_array)
                .map(|a| {
                    a.iter()
                        .filter(|r| {
                            matches!(
                                r.get("script").and_then(Value::as_str),
                                Some("cyrillic") | Some("hiragana") | Some("katakana")
                            )
                        })
                        .filter_map(|r| r.get("text").and_then(Value::as_str))
                        .collect()
                })
                .unwrap_or_default();
            let target_reading = !declared_reading.is_empty();
            for field in ["forms", "readings"] {
                let arr = inst
                    .value
                    .get(field)
                    .and_then(Value::as_array)
                    .map(|items| items.iter().enumerate().collect::<Vec<_>>())
                    .unwrap_or_default();
                for (i, item) in arr {
                    let Some(text) = item.get("text").and_then(Value::as_str) else {
                        continue;
                    };
                    let script = item.get("script").and_then(Value::as_str).unwrap_or("");
                    let pointer = format!("{}/{}/{}/text", inst.pointer, field, i);
                    let has_cyr = text.chars().any(|c| ('\u{0400}'..='\u{04ff}').contains(&c));
                    let has_kana = text.chars().any(|c| ('\u{3040}'..='\u{30ff}').contains(&c));
                    let has_cjk = text.chars().any(|c| ('\u{4e00}'..='\u{9fff}').contains(&c));
                    // Hangul is never a legitimate script in these packs.
                    if text.chars().any(|c| {
                        ('\u{1100}'..='\u{11ff}').contains(&c)
                            || ('\u{3130}'..='\u{318f}').contains(&c)
                            || ('\u{ac00}'..='\u{d7a3}').contains(&c)
                    }) {
                        diags.push(Diagnostic::new(
                            &inst.file,
                            pointer.clone(),
                            "lexicon_script_contamination",
                            format!(
                                "text {text:?} contains Hangul codepoints; wrong writing system"
                            ),
                            Severity::Error,
                        ));
                    }
                    if script == "cyrillic" || (script.is_empty() && has_cyr) {
                        for ch in text.chars() {
                            let ok = ('\u{0400}'..='\u{04ff}').contains(&ch)
                                || ch == '\u{0301}'
                                || ch == '-'
                                || ch == ' ';
                            if !ok {
                                diags.push(Diagnostic::new(
                                    &inst.file,
                                    pointer.clone(),
                                    "lexicon_script_contamination",
                                    format!(
                                        "cyrillic text {text:?} contains {ch:?} (U+{:04X}); \
                                         expected Cyrillic + combining stress only",
                                        ch as u32
                                    ),
                                    Severity::Error,
                                ));
                            }
                        }
                    }
                    if script == "hiragana" || script == "katakana" {
                        for ch in text.chars() {
                            let ok = ('\u{3040}'..='\u{30ff}').contains(&ch) || ch == ' ';
                            if !ok {
                                diags.push(Diagnostic::new(
                                    &inst.file,
                                    pointer.clone(),
                                    "lexicon_script_contamination",
                                    format!(
                                        "kana reading {text:?} contains {ch:?} (U+{:04X}); \
                                         expected kana only",
                                        ch as u32
                                    ),
                                    Severity::Error,
                                ));
                            }
                        }
                    }
                    // A hiragana/katakana label has to be outright wrong, not
                    // merely incomplete: the union-block check above lets a
                    // katakana word pass under "hiragana", so flag a label only
                    // when its text carries no kana of the labelled script at
                    // all. Mixed-script words (エコくるま, はんばーガー) contain
                    // both blocks and have no single correct label, so they are
                    // left alone rather than flagged unfixably. U+30FC, U+30FB
                    // and space are script-neutral, so まーけっと stays clean.
                    let has_hira = text.chars().any(|c| ('\u{3041}'..='\u{309f}').contains(&c));
                    let has_kata = text.chars().any(|c| {
                        ('\u{30a1}'..='\u{30fa}').contains(&c)
                            || ('\u{30fd}'..='\u{30fe}').contains(&c)
                    });
                    if script == "hiragana" && !has_hira {
                        if let Some(ch) = text.chars().find(|c| {
                            ('\u{30a1}'..='\u{30fa}').contains(c)
                                || ('\u{30fd}'..='\u{30fe}').contains(c)
                        }) {
                            diags.push(Diagnostic::new(
                                &inst.file,
                                pointer.clone(),
                                "form_script_mismatch",
                                format!(
                                    "entry {text:?} of item {id:?} is labelled \
                                     \"hiragana\" but contains katakana {ch:?} \
                                     (U+{:04X}); label it katakana",
                                    ch as u32
                                ),
                                Severity::Error,
                            ));
                        }
                    }
                    if script == "katakana" && !has_kata {
                        if let Some(ch) =
                            text.chars().find(|c| ('\u{3041}'..='\u{309f}').contains(c))
                        {
                            diags.push(Diagnostic::new(
                                &inst.file,
                                pointer.clone(),
                                "form_script_mismatch",
                                format!(
                                    "entry {text:?} of item {id:?} is labelled \
                                     \"katakana\" but contains hiragana {ch:?} \
                                     (U+{:04X}); label it hiragana",
                                    ch as u32
                                ),
                                Severity::Error,
                            ));
                        }
                    }
                    // A transliteration reading is learner-visible romaji
                    // scaffold, not a pronunciation: it may not carry kana
                    // or digits ("kentoう", "ronso2"). Letters, space,
                    // hyphen, apostrophe, period and non-kana punctuation
                    // are allowed; the declared kana reading is quoted so
                    // a human sees what the romaji was supposed to spell.
                    if field == "readings" && item.get("transliteration_system").is_some() {
                        if let Some(ch) = text
                            .chars()
                            .find(|c| ('\u{3040}'..='\u{30ff}').contains(c) || c.is_ascii_digit())
                        {
                            diags.push(Diagnostic::new(
                                &inst.file,
                                pointer.clone(),
                                "reading_transliteration_not_latin",
                                format!(
                                    "transliteration {text:?} of item {id:?} contains \
                                     {ch:?} (U+{:04X}); the declared kana reading is \
                                     {declared_reading:?} — write the romaji in Latin \
                                     letters, no kana and no digits",
                                    ch as u32
                                ),
                                Severity::Error,
                            ));
                        }
                    }
                    if field == "forms" && target_reading && !has_cyr && !has_kana && !has_cjk {
                        diags.push(Diagnostic::new(
                            &inst.file,
                            pointer.clone(),
                            "lexicon_form_no_target_script",
                            format!("form {text:?} contains no Cyrillic/kana/CJK characters"),
                            Severity::Warning,
                        ));
                    }
                    // Russian lexical stress: every Cyrillic word with two
                    // or more vowels carries exactly one combining acute.
                    // Readings carry pronunciation; forms are orthography.
                    if has_cyr && script == "cyrillic" {
                        for word in text.split(|c: char| {
                            !('\u{0400}'..='\u{04ff}').contains(&c) && c != '\u{0301}'
                        }) {
                            let vowels = word
                                .chars()
                                .filter(|c| "аеёиоуыэюяАЕЁИОУЫЭЮЯ".contains(*c))
                                .count();
                            let inherent_yo = word.contains('ё') || word.contains('Ё');
                            let marks = word.chars().filter(|c| *c == '\u{0301}').count();
                            if word.chars().any(|c| c == '\u{0300}') {
                                diags.push(Diagnostic::new(
                                    &inst.file,
                                    pointer.clone(),
                                    "lexicon_stress_secondary",
                                    format!("word {word:?} uses combining grave (secondary stress); not supported"),
                                    Severity::Error,
                                ));
                            }
                            if vowels >= 2 && marks == 0 && !inherent_yo {
                                diags.push(Diagnostic::new(
                                    &inst.file,
                                    pointer.clone(),
                                    "lexicon_stress_missing",
                                    format!("Cyrillic word {word:?} has {vowels} vowels but no stress mark"),
                                    Severity::Warning,
                                ));
                            }
                            if marks > 1 {
                                diags.push(Diagnostic::new(
                                    &inst.file,
                                    pointer.clone(),
                                    "lexicon_stress_multiple",
                                    format!("Cyrillic word {word:?} has {marks} stress marks"),
                                    Severity::Error,
                                ));
                            }
                        }
                    }
                }
            }
        }
        // Sentence `romaji` is learner-visible too, and carries the same
        // kana contamination. Digits stay legal: some sentence texts
        // legitimately contain Arabic numerals ("3-nen shokumu keiken ga
        // arimasu." is correct romaji).
        for inst in self
            .instances
            .iter()
            .filter(|i| i.schema == "sentence" && i.value.get("romaji").is_some())
        {
            let Some(romaji) = inst.value.get("romaji").and_then(Value::as_str) else {
                continue;
            };
            let id = inst.value.get("id").and_then(Value::as_str).unwrap_or("?");
            if let Some(ch) = romaji
                .chars()
                .find(|c| ('\u{3040}'..='\u{30ff}').contains(c))
            {
                diags.push(Diagnostic::new(
                    &inst.file,
                    format!("{}/romaji", inst.pointer),
                    "romaji_contains_kana",
                    format!(
                        "romaji {romaji:?} of sentence {id:?} contains {ch:?} \
                         (U+{:04X}); romaji must contain no kana (digits are allowed)",
                        ch as u32
                    ),
                    Severity::Error,
                ));
            }
        }
        diags
    }
}
