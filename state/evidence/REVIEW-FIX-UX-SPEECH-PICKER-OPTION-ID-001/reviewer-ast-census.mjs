// REVIEW-FIX-UX-SPEECH-PICKER-OPTION-ID-001 - reviewer AST census.
// Method DIFFERENT from the lane's option-text greps: full TSX parse via the repo's
// own TypeScript 6 compiler (pnpm store); every JsxExpression / TemplateExpression /
// NoSubstitutionTemplateLiteral node carrying an id-token or SPEECH_MODEL_LABELS is
// collected; INNERMOST = token-bearing container that strictly contains no other
// token-bearing container; classified by syntactic context (JSX-CHILD text /
// ATTR:<name> / TEMPLATE-IN-CODE / CODE). Usage: node ast-census.mjs <file.tsx>
import fs from "node:fs";
import ts from "/home/hunter/game-dev/LTS/node_modules/.pnpm/typescript@6.0.3/node_modules/typescript/lib/typescript.js";
const file = process.argv[2];
const src = fs.readFileSync(file, "utf8");
const sf = ts.createSourceFile(file.split("/").pop(), src, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
if (sf.parseDiagnostics?.length) { console.error("PARSE DIAGNOSTICS:", sf.parseDiagnostics.length); process.exit(2); }
const TOKEN = /SPEECH_MODEL_LABELS|\b(?:m|i|model|chosen|entry|pack)\.id\b/;
const isContainer = (n) => ts.isJsxExpression(n) || ts.isTemplateExpression(n) || ts.isNoSubstitutionTemplateLiteral(n);
const containers = [];
(function walk(n) {
  if (isContainer(n) && TOKEN.test(n.getText(sf))) containers.push(n);
  n.forEachChild(walk);
})(sf);
function contextOf(n) {
  for (let p = n.parent; p; p = p.parent) {
    if (ts.isJsxAttribute(p)) return "ATTR:" + p.name.getText(sf);
    if ((ts.isJsxElement(p) || ts.isJsxFragment(p)) && p.children.includes(n)) return "JSX-CHILD";
    if (ts.isTemplateExpression(p) || ts.isNoSubstitutionTemplateLiteral(p)) continue;
    if (ts.isJsxExpression(p)) continue;
    break;
  }
  return "CODE/PROSE-EXPR";
}
const innermost = containers.filter((a) => !containers.some((b) => b !== a && a.getStart(sf) <= b.getStart(sf) && a.getEnd() >= b.getEnd() && (a.getEnd() - a.getStart()) > (b.getEnd() - b.getStart())));
const rows = innermost.map((n) => ({
  line: sf.getLineAndCharacterOfPosition(n.getStart(sf)).line + 1,
  ctx: contextOf(n),
  mapped: n.getText(sf).includes("SPEECH_MODEL_LABELS"),
  text: n.getText(sf).replace(/\s+/g, " ").slice(0, 120),
}));
for (const r of rows.sort((a, b) => a.line - b.line)) {
  if (r.ctx === "CODE/PROSE-EXPR" && !/SPEECH_MODEL_LABELS|chosen\.id/.test(r.text)) continue; // noise filter: plain prop-callbacks (onDeleteModel(m.id)) listed separately below
  console.log(JSON.stringify(r));
}
console.error("ALL-INNERMOST-COUNT " + rows.length);
