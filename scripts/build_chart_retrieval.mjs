import { mkdir, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import ts from "typescript";

const ENDPOINT = "https://sive.antv.antgroup.com/api/v1/context/retrieve";
const OUTPUT = resolve("docs/src/resources/chart/examples.json");
const RETRIEVE_QUERIES = [
    "chart init",
    "bar chart interval",
    "line area chart",
    "pie chart theta",
    "scatter point bubble",
    "treemap sunburst pack",
    "heatmap density boxplot",
    "funnel gauge wordcloud",
    "encode channel",
    "scale palette color",
    "coordinate polar theta transpose",
    "transform stack normalize sort",
    "axis legend tooltip label",
    "interaction brush highlight drilldown",
    "animation animate",
    "data fetch filter sort",
    "facet view composition",
    "chart type selection",
    "rendering troubleshoot debug",
    "chart options spec example",
];
const LEGAL_MARKS = new Set([
    "area",
    "beeswarm",
    "box",
    "boxplot",
    "cell",
    "chord",
    "connector",
    "density",
    "facetCircle",
    "facetRect",
    "gauge",
    "geoPath",
    "heatmap",
    "image",
    "interval",
    "line",
    "lineX",
    "lineY",
    "link",
    "liquid",
    "pack",
    "parallel",
    "partition",
    "path",
    "point",
    "polygon",
    "range",
    "rangeX",
    "rangeY",
    "rect",
    "repeatMatrix",
    "shape",
    "sankey",
    "sunburst",
    "text",
    "tree",
    "treemap",
    "vector",
    "view",
    "wordCloud",
]);
const RUNTIME_KEYS = new Set(["container", "canvas", "renderer", "plugins", "lib", "createCanvas"]);

const hasData = (options) => {
    if (Array.isArray(options.data) && options.data.length) return true;
    if (options.data && typeof options.data === "object" && !Array.isArray(options.data)) {
        if (options.data.type === "fetch" && typeof options.data.value === "string") return true;
        if (options.data.type === "inline" && Array.isArray(options.data.value) && options.data.value.length)
            return true;
        if (Array.isArray(options.data.value) && options.data.value.length) return true;
        if (options.data.value && typeof options.data.value === "object") return true;
    }
    return Array.isArray(options.children) && options.children.some((child) => child && hasData(child));
};

const propertyName = (node) => {
    if (ts.isIdentifier(node) || ts.isStringLiteral(node) || ts.isNumericLiteral(node)) return node.text;
    throw new Error("Computed property names are not JSON-safe");
};

const evaluateNode = (node, declarations, resolving = new Set()) => {
    if (ts.isParenthesizedExpression(node) || ts.isAsExpression(node) || ts.isSatisfiesExpression(node)) {
        return evaluateNode(node.expression, declarations, resolving);
    }
    if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) return node.text;
    if (ts.isNumericLiteral(node)) return Number(node.text);
    if (node.kind === ts.SyntaxKind.TrueKeyword) return true;
    if (node.kind === ts.SyntaxKind.FalseKeyword) return false;
    if (node.kind === ts.SyntaxKind.NullKeyword) return null;
    if (ts.isPrefixUnaryExpression(node)) {
        const value = evaluateNode(node.operand, declarations, resolving);
        if (typeof value !== "number") throw new Error("Unary operand is not numeric");
        if (node.operator === ts.SyntaxKind.MinusToken) return -value;
        if (node.operator === ts.SyntaxKind.PlusToken) return value;
        throw new Error("Unsupported unary operator");
    }
    if (ts.isPropertyAccessExpression(node) && node.expression.getText() === "Math" && node.name.text === "PI") {
        return Math.PI;
    }
    if (ts.isBinaryExpression(node)) {
        const left = evaluateNode(node.left, declarations, resolving);
        const right = evaluateNode(node.right, declarations, resolving);
        if (typeof left !== "number" || typeof right !== "number") throw new Error("Binary operands are not numeric");
        if (node.operatorToken.kind === ts.SyntaxKind.PlusToken) return left + right;
        if (node.operatorToken.kind === ts.SyntaxKind.MinusToken) return left - right;
        if (node.operatorToken.kind === ts.SyntaxKind.AsteriskToken) return left * right;
        if (node.operatorToken.kind === ts.SyntaxKind.SlashToken) return left / right;
        throw new Error("Unsupported binary operator");
    }
    if (ts.isArrayLiteralExpression(node)) {
        return node.elements.map((item) => evaluateNode(item, declarations, resolving));
    }
    if (ts.isObjectLiteralExpression(node)) {
        const value = {};
        for (const property of node.properties) {
            if (ts.isPropertyAssignment(property)) {
                value[propertyName(property.name)] = evaluateNode(property.initializer, declarations, resolving);
            } else if (ts.isShorthandPropertyAssignment(property)) {
                value[property.name.text] = evaluateNode(property.name, declarations, resolving);
            } else if (ts.isSpreadAssignment(property)) {
                const spread = evaluateNode(property.expression, declarations, resolving);
                if (!spread || typeof spread !== "object" || Array.isArray(spread)) {
                    throw new Error("Object spread is not a JSON object");
                }
                Object.assign(value, spread);
            } else {
                throw new Error("Object member is not JSON-safe");
            }
        }
        return value;
    }
    if (ts.isIdentifier(node)) {
        if (node.text === "undefined") return null;
        if (resolving.has(node.text)) throw new Error("Circular declaration");
        const declaration = declarations.get(node.text);
        if (!declaration) throw new Error(`Unresolved identifier: ${node.text}`);
        const nextResolving = new Set(resolving).add(node.text);
        return evaluateNode(declaration, declarations, nextResolving);
    }
    if (ts.isNewExpression(node) && node.expression.getText() === "Date" && node.arguments?.length === 1) {
        return evaluateNode(node.arguments[0], declarations, resolving);
    }
    throw new Error(`Unsupported syntax: ${ts.SyntaxKind[node.kind]}`);
};

const extractOptions = (code) => {
    const source = ts.createSourceFile("example.ts", code, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
    if (source.parseDiagnostics.length) return [];
    const declarations = new Map();
    const candidates = [];

    const visit = (node) => {
        if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.initializer) {
            declarations.set(node.name.text, node.initializer);
        }
        if (
            ts.isCallExpression(node) &&
            ts.isPropertyAccessExpression(node.expression) &&
            node.expression.name.text === "options" &&
            node.arguments.length === 1
        ) {
            candidates.push(node.arguments[0]);
        }
        ts.forEachChild(node, visit);
    };
    visit(source);

    return candidates.flatMap((candidate) => {
        try {
            const options = evaluateNode(candidate, declarations);
            if (!options || typeof options !== "object" || Array.isArray(options)) return [];
            if (!LEGAL_MARKS.has(options.type)) return [];
            if (!hasData(options)) return [];
            for (const key of RUNTIME_KEYS) delete options[key];
            return [options];
        } catch {
            return [];
        }
    });
};

const codeBlocks = (markdown) =>
    [...markdown.matchAll(/```(?:js|javascript|jsx|ts|typescript|tsx)\s*\n([\s\S]*?)```/gi)]
        .map((match) => match[1])
        .filter((code) => !/(?:❌|\bWRONG\b|错误\s*[:：])/i.test(code));

const retrieve = async (query) => {
    const url = new URL(ENDPOINT);
    url.search = new URLSearchParams({
        query,
        library: "g2",
        topK: "500",
        content: "true",
        progressiveLevel: "0",
    }).toString();
    const response = await fetch(url, { signal: AbortSignal.timeout(60_000) });
    if (!response.ok) throw new Error(`G2 retrieval failed (${response.status}): ${query}`);
    const payload = await response.json();
    return Array.isArray(payload.data) ? payload.data : [];
};

const documents = new Map();
for (const query of RETRIEVE_QUERIES) {
    for (const document of await retrieve(query)) {
        const existing = documents.get(document.id);
        if (existing) {
            existing.retrieveQueries.push(query);
        } else {
            documents.set(document.id, { ...document, retrieveQueries: [query] });
        }
    }
}

const seen = new Set();
const examples = [];
for (const document of documents.values()) {
    let index = 0;
    for (const block of codeBlocks(document.content ?? "")) {
        for (const options of extractOptions(block)) {
            const canonical = JSON.stringify(options);
            if (seen.has(canonical)) continue;
            seen.add(canonical);
            index += 1;
            examples.push({
                id: `${document.id}-${index}`,
                sourceId: document.id,
                sourcePath: document.path,
                title: document.title,
                description: document.description ?? "",
                category: document.category ?? "",
                tags: document.tags ?? [],
                useCases: document.use_cases ?? [],
                retrieveQueries: document.retrieveQueries,
                options,
            });
        }
    }
}

examples.sort((left, right) => left.id.localeCompare(right.id));
const output = {
    schemaVersion: 1,
    source: ENDPOINT,
    library: "g2",
    documentCount: documents.size,
    exampleCount: examples.length,
    examples,
};
await mkdir(dirname(OUTPUT), { recursive: true });
await writeFile(OUTPUT, `${JSON.stringify(output, null, 2)}\n`, "utf8");
process.stdout.write(`Generated ${examples.length} JSON-safe dac.Chart examples from ${documents.size} documents.\n`);
