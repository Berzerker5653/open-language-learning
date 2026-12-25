/**
 * FIX-TEST-TREEWALK-DEDUPE-001: the shared React-tree walk helpers for the
 * DOM-less suites (`onboarding.test.tsx`, `home.test.tsx`).
 *
 * These suites run without a DOM: a "click" is the `onClick` prop on the
 * element tree the component returned, and these two helpers walk that tree
 * to find buttons by label. Both suites declared a byte-identical copy of
 * the pair (identical modulo a 2-space nest); the bodies moved here VERBATIM
 * — only the `export` keyword and the nesting indent differ from the base
 * copies, the transform set declared in state/notes/FIX-TEST-TREEWALK-DEDUPE-001.md.
 *
 * TEST-ONLY: imported exclusively from `*.test.tsx` files. It must never join
 * a production bundle graph (including the capture-harness entries
 * `src/mobile-screens.tsx` / `src/history-screens.tsx`).
 */
import { isValidElement as isElement, type ReactElement, type ReactNode } from "react";

export function childNodes(el: ReactElement): ReactNode[] {
  const props: unknown = el.props;
  if (props && typeof props === "object" && "children" in props) {
    const kids: unknown = props.children;
    return Array.isArray(kids) ? (kids as ReactNode[]) : [kids as ReactNode];
  }
  return [];
}

export function collectButtons(node: ReactNode, out: ReactElement[] = []): ReactElement[] {
  if (Array.isArray(node)) {
    for (const child of node) collectButtons(child, out);
    return out;
  }
  if (!isElement(node)) return out;
  if (node.type === "button") out.push(node);
  collectButtons(childNodes(node), out);
  return out;
}
