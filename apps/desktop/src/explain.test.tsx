/**
 * G4-EXPLAIN-001: static pins of the Explain view — every status renders the
 * copy the contract freezes (exact consent notice contents, information-only
 * framing, honest unavailable state; never verdict language).
 */
import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { ExplainView, type ExplainViewProps } from "./explain";

const base: ExplainViewProps = {
  status: { kind: "idle" },
  cardText: "привет",
  l1: "en",
  l2: "ru",
  onPress: () => {},
  onConsentAccept: () => {},
  onConsentDecline: () => {},
};

function render(overrides: Partial<ExplainViewProps>) {
  return renderToStaticMarkup(<ExplainView {...base} {...overrides} />);
}

describe("G4-EXPLAIN-001 explain view", () => {
  it("idle shows only the Explain affordance", () => {
    const html = render({});
    expect(html).toContain("Explain");
    expect(html).not.toContain("привет");
    expect(html).not.toContain("unavailable");
  });

  it("the consent notice names exactly what is sent: the card text and the direction", () => {
    const html = render({ status: { kind: "consent" } });
    expect(html).toContain("привет");
    expect(html).toContain("en → ru");
    expect(html).toContain("Nothing about this exchange is stored");
    expect(html).toContain("revoke this permission");
    expect(html).toContain("explain-consent-accept");
    expect(html).toContain("explain-consent-decline");
  });

  it("the explanation panel is framed as information and disclaims grading", () => {
    const html = render({
      status: { kind: "ready", text: "“привет” means hello — it is the informal greeting." },
    });
    expect(html).toContain("informal greeting");
    expect(html).toContain("information only");
    expect(html).toContain("never a grade");
    expect(html).not.toContain("Correct");
    expect(html).not.toContain("verdict");
  });

  it("a pack-sourced answer names its source; an AI answer carries no source line", () => {
    const pack = render({ status: { kind: "ready", text: "хлеб means bread.", source: "pack" } });
    expect(pack).toContain("хлеб means bread.");
    expect(pack).toContain("explain-source");
    expect(pack).toContain("language pack");
    // The information-only disclaimer still frames a pack answer identically.
    expect(pack).toContain("never a grade");
    // An AI answer renders exactly as before — no source line at all.
    const ai = render({ status: { kind: "ready", text: "“привет” means hello." } });
    expect(ai).not.toContain("explain-source");
    expect(ai).not.toContain("language pack");
  });

  it("unavailable is honest and says the card is unchanged", () => {
    const html = render({
      status: { kind: "unavailable", notice: "AI explanations are off" },
    });
    expect(html).toContain("Explanation unavailable");
    expect(html).toContain("AI explanations are off");
    expect(html).toContain("nothing was stored");
    expect(html).not.toContain("explain-answer");
  });

  it("loading states itself without pretending an answer exists", () => {
    const html = render({ status: { kind: "loading" } });
    expect(html).toContain("Explaining");
    expect(html).not.toContain("explain-answer");
  });
});
