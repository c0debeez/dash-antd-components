import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { Script } from "node:vm";
import ts from "typescript";

// Dash's generator emits wildcard prop names as unquoted JavaScript keys.
// Scan tokens so quoted strings and comments are never rewritten.
export function normalizePropTypes(source, propNames) {
    const invalidNames = new Set(propNames.filter((name) => !ts.isIdentifierText(name, ts.ScriptTarget.Latest)));
    const scanner = ts.createScanner(ts.ScriptTarget.Latest, true, ts.LanguageVariant.Standard, source);
    const replacements = [];
    let candidateStart;
    let afterBoundary = false;
    for (let token = scanner.scan(); token !== ts.SyntaxKind.EndOfFileToken; token = scanner.scan()) {
        if (afterBoundary) {
            candidateStart = scanner.getTokenPos();
            afterBoundary = false;
        }
        if (token === ts.SyntaxKind.ColonToken && candidateStart !== undefined) {
            const end = scanner.getTokenPos();
            const name = source.slice(candidateStart, end).trim();
            if (invalidNames.has(name)) replacements.push({ start: candidateStart, end, value: JSON.stringify(name) });
            candidateStart = undefined;
        }
        if (token === ts.SyntaxKind.OpenBraceToken || token === ts.SyntaxKind.CommaToken) {
            afterBoundary = true;
            candidateStart = undefined;
        }
    }
    for (const { start, end, value } of replacements.reverse()) {
        source = source.slice(0, start) + value + source.slice(end);
    }
    new Script(source, { filename: "proptypes.js" });
    return source;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
    const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
    const packageRoot = path.join(root, "dash_antd_components");
    const metadata = JSON.parse(fs.readFileSync(path.join(packageRoot, "metadata.json"), "utf8"));
    const propNames = Object.values(metadata).flatMap((component) => Object.keys(component.props ?? {}));
    const filename = path.join(packageRoot, "proptypes.js");
    const source = fs.readFileSync(filename, "utf8");
    const normalized = normalizePropTypes(source, propNames);
    if (normalized !== source) fs.writeFileSync(filename, normalized);
}
