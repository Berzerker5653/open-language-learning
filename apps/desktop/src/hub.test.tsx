// I03 UI contract: hub cards promise only what their screens do, and a mode
// the active pack cannot run is not offered at all.
import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { PracticeHub } from "./hub";

const open = () => undefined;

describe("PracticeHub", () => {
  it("describes Speaking as read-aloud recognition, never as listening and typing", () => {
    const html = renderToStaticMarkup(<PracticeHub onOpen={open} />);
    expect(html).toContain("Read a sentence aloud");
    expect(html).not.toContain("Listen and type");
  });

  it("describes Writing as the check it actually runs", () => {
    const html = renderToStaticMarkup(<PracticeHub onOpen={open} />);
    expect(html).toContain("a miss shows the form it expected");
    expect(html).not.toContain("get corrections");
  });

  it("offers Kanji only when the active pack has kanji to drill", () => {
    const withKanji = renderToStaticMarkup(<PracticeHub onOpen={open} kanjiAvailable />);
    const withoutKanji = renderToStaticMarkup(<PracticeHub onOpen={open} kanjiAvailable={false} />);
    expect(withKanji).toContain("Kanji");
    expect(withoutKanji).not.toContain(">Kanji<");
    // Everything a pack can run stays available.
    expect(withoutKanji).toContain("Scenarios");
    expect(withoutKanji).toContain("Placement");
  });

  it("offers no Kanji card while the capability answer is unknown (FIX-UX-KANJI-PHANTOM-READY-001)", () => {
    // SUPERSEDED CONTRACT: this component's own `kanjiAvailable` default used to
    // be `true`, so a caller that had not heard back yet advertised the drill.
    // The default is now unknown and only an explicit yes offers it; the two
    // explicit-value assertions above (kanjiAvailable / kanjiAvailable={false})
    // are unchanged and still hold.
    const unknown = renderToStaticMarkup(<PracticeHub onOpen={open} />);
    const explicitNull = renderToStaticMarkup(<PracticeHub onOpen={open} kanjiAvailable={null} />);
    const yes = renderToStaticMarkup(<PracticeHub onOpen={open} kanjiAvailable />);
    expect(unknown).not.toContain(">Kanji<");
    expect(explicitNull).not.toContain(">Kanji<");
    expect(yes).toContain(">Kanji<");
    // Unknown is not a blackout: everything else the pack can run stays offered.
    expect(unknown).toContain("Scenarios");
    expect(unknown).toContain("Placement");
    // And withholding one card never loosens the U3 badge contract: every card
    // still offered carries exactly one graded/formative badge, i.e. the
    // yes-render's count minus the single withheld Kanji card.
    const badges = (html: string) =>
      html.match(/data-grade-kind="(graded|formative)"/g)?.length ?? 0;
    expect(badges(yes)).toBeGreaterThan(badges(unknown));
    expect(badges(unknown)).toBe(badges(yes) - 1);
    expect(badges(explicitNull)).toBe(badges(yes) - 1);
  });

  it("names both versions when the catalogue lists a different one, and offers review", () => {
    const html = renderToStaticMarkup(
      <PracticeHub
        onOpen={open}
        updates={[
          {
            pack_id: "org.openlanguage.ja-demo",
            display_name: "Japanese",
            installed_version: "0.4.0",
            available_version: "0.4.1",
          },
        ]}
        onOpenLanguagePacks={open}
      />,
    );
    expect(html).toContain("Japanese");
    expect(html).toContain("version 0.4.0 is on this device.");
    expect(html).toContain("The pack catalogue lists version 0.4.1.");
    expect(html).toContain("Review pack updates");
    // The app may be packaged against a newer pack than the catalogue
    // lists, so the copy names both versions and claims no ordering.
    expect(html).not.toMatch(/newer|latest|out of date|up to date/i);
  });
});
