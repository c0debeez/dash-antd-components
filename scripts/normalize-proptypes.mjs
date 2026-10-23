import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { Script } from "node:vm";
import ts from "typescript";

const NODE_MARKER = "// Dash node validation includes serialized component slots.";
const NODE_VALIDATOR = `${NODE_MARKER}
var dashNode = (function () {
    function accepts(value, args) {
        if (value === true) return true;
        if (Array.isArray(value)) return value.every(function (item) { return accepts(item, args); });
        if (value && typeof value === 'object' && typeof value.namespace === 'string' &&
            typeof value.type === 'string' && value.props && typeof value.props === 'object' &&
            !Array.isArray(value.props)) return true;
        return pt.node({value: value}, 'value', args[2], args[3], args[4], args[5]) == null;
    }
    function validate() {
        return accepts(arguments[0][arguments[1]], arguments) ? null : pt.node.apply(null, arguments);
    }
    validate.isRequired = function () {
        return arguments[0][arguments[1]] == null ? pt.node.isRequired.apply(null, arguments) : validate.apply(null, arguments);
    };
    return validate;
})();
`;

// Dash's generator emits wildcard prop names as unquoted JavaScript keys.
// Scan tokens so quoted strings and comments are never rewritten.
export function normalizePropTypes(source, propNames) {
    const invalidNames = new Set(propNames.filter((name) => !ts.isIdentifierText(name, ts.ScriptTarget.Latest)));
    const scanner = ts.createScanner(ts.ScriptTarget.Latest, true, ts.LanguageVariant.Standard, source);
    const replacements = [];
    const tokens = [];
    let candidateStart;
    let afterBoundary = false;
    for (let token = scanner.scan(); token !== ts.SyntaxKind.EndOfFileToken; token = scanner.scan()) {
        tokens.push({
            kind: token,
            start: scanner.getTokenPos(),
            end: scanner.getTextPos(),
            text: scanner.getTokenText(),
        });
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
    let addNodeValidator = false;
    if (!source.includes(NODE_MARKER)) {
        for (let index = 0; index < tokens.length - 2; index++) {
            const [object, dot, member] = tokens.slice(index, index + 3);
            if (object.text === "pt" && dot.kind === ts.SyntaxKind.DotToken && member.text === "node") {
                replacements.push({ start: object.start, end: member.end, value: "dashNode" });
                addNodeValidator = true;
            }
        }
    }
    for (const { start, end, value } of replacements.sort((a, b) => b.start - a.start)) {
        source = source.slice(0, start) + value + source.slice(end);
    }
    if (addNodeValidator) {
        const declaration = "var pt = window.PropTypes;";
        if (!source.includes(declaration)) throw new Error("Missing PropTypes declaration");
        source = source.replace(declaration, declaration + "\n" + NODE_VALIDATOR);
    }
    new Script(source, { filename: "proptypes.js" });
    return source;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
    const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
    const packageRoot = path.join(root, "dash_antd_components");
    const metadata = JSON.parse(fs.readFileSync(path.join(packageRoot, "metadata.json"), "utf8"));
    const propNames = new Set();
    function collectNames(value) {
        if (!value || typeof value !== "object") return;
        if (value.name === "shape" || value.name === "exact") {
            Object.keys(value.value ?? {}).forEach((key) => propNames.add(key));
        }
        Object.values(value).forEach(collectNames);
    }
    for (const component of Object.values(metadata)) {
        Object.keys(component.props ?? {}).forEach((key) => propNames.add(key));
        collectNames(component.props);
    }
    const filename = path.join(packageRoot, "proptypes.js");
    const source = fs.readFileSync(filename, "utf8");
    const normalized = normalizePropTypes(source, [...propNames]);
    if (normalized !== source) fs.writeFileSync(filename, normalized);
}
