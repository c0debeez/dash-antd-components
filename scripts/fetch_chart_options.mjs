import { createHash } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import ts from "typescript";

const ENDPOINT = "https://sive.antv.antgroup.com/api/v1/context/retrieve";
const SKILL =
    "https://raw.githubusercontent.com/antvis/chart-visualization-skills/master/skills/antv-g2-chart/SKILL.md";
const OUTPUT = resolve("docs/src/resources/chart/retrieval");

export function extractBlocks(markdown) {
    const blocks = [];
    const headings = [];
    const lines = markdown.split("\n");
    for (let index = 0; index < lines.length; index += 1) {
        const heading = /^(#{1,6})\s+(.+)$/.exec(lines[index]);
        if (heading) {
            headings.length = heading[1].length;
            headings[heading[1].length - 1] = heading[2];
        }
        const fence = /^\s*(`{3,}|~{3,})(\w*)[^\n]*$/.exec(lines[index]);
        if (!fence) continue;
        const start = index + 1;
        while (++index < lines.length) {
            const closing = lines[index].trim();
            if (closing.length >= fence[1].length && [...closing].every((char) => char === fence[1][0])) break;
        }
        if (!/^(js|javascript|jsx|ts|typescript|tsx)$/i.test(fence[2])) continue;
        blocks.push({
            language: fence[2],
            line: start + 1,
            section: headings.filter(Boolean).join(" / "),
            code: lines.slice(start, index).join("\n"),
        });
    }
    return blocks;
}

export function extractCalls(block) {
    const source = ts.createSourceFile("example.tsx", block.code, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
    const diagnostics = source.parseDiagnostics.map((item) => ({
        line: block.line + source.getLineAndCharacterOfPosition(item.start ?? 0).line,
        message: ts.flattenDiagnosticMessageText(item.messageText, "\n"),
    }));
    const calls = [];
    const visit = (node) => {
        if (ts.isCallExpression(node) && node.arguments.length) {
            const expression = node.expression;
            const isOptions =
                (ts.isPropertyAccessExpression(expression) && expression.name.text === "options") ||
                (ts.isElementAccessExpression(expression) &&
                    ts.isStringLiteral(expression.argumentExpression) &&
                    expression.argumentExpression.text === "options");
            if (isOptions) {
                calls.push({
                    line: block.line + source.getLineAndCharacterOfPosition(node.getStart(source)).line,
                    receiver: expression.expression.getText(source),
                    optionsCode: node.arguments[0].getText(source),
                    callCode: node.getText(source),
                });
            }
        }
        ts.forEachChild(node, visit);
    };
    visit(source);
    return { calls, diagnostics };
}

async function get(url) {
    for (let attempt = 0; attempt < 3; attempt += 1) {
        try {
            const response = await fetch(url, { signal: AbortSignal.timeout(60_000) });
            if (!response.ok) throw new Error(`HTTP ${response.status}: ${url}`);
            return await response.text();
        } catch (error) {
            if (attempt === 2) throw error;
            await new Promise((resolve) => setTimeout(resolve, 1000 * (attempt + 1)));
        }
    }
}

export async function main() {
    const skill = await get(SKILL);
    const seeds = [
        ...new Set([
            ...[...skill.matchAll(/query=([^\s&`"|]+)&library=g2/g)].map((match) =>
                decodeURIComponent(match[1].replaceAll("+", " "))
            ),
            "chart options spec example",
        ]),
    ];
    if (seeds.length < 10) throw new Error("Could not read the Quick Reference query list");
    const documents = new Map();
    const queries = [];
    const failures = [];
    const attempted = new Set();
    const retrieve = async (query) => {
        attempted.add(query);
        const url = new URL(ENDPOINT);
        url.search = new URLSearchParams({ query, library: "g2", topK: "500", content: "true", progressiveLevel: "0" });
        try {
            const payload = JSON.parse(await get(url));
            if (!Array.isArray(payload.data)) throw new Error("Expected a data array");
            let added = 0;
            for (const document of payload.data) {
                if (
                    document.library !== "g2" ||
                    typeof document.id !== "string" ||
                    typeof document.content !== "string"
                ) {
                    throw new Error("Incomplete or unexpected retrieval document");
                }
                const existing = documents.get(document.id);
                if (existing) existing.retrieveQueries.push(query);
                else {
                    documents.set(document.id, { ...document, retrieveQueries: [query] });
                    added += 1;
                }
            }
            queries.push({ query, count: payload.data.length, added, url: url.href });
            console.log(`${query}: ${payload.data.length} results, ${added} new documents`);
        } catch (error) {
            failures.push({ query, error: String(error) });
        }
    };
    for (const query of seeds) await retrieve(query);
    // Follow documented related IDs as additional discovery seeds, not pagination.
    while (attempted.size < 160) {
        const missing = [...new Set([...documents.values()].flatMap((item) => item.related ?? []))].filter(
            (id) => typeof id === "string" && id.startsWith("g2-") && !documents.has(id) && !attempted.has(id)
        );
        if (!missing.length) break;
        for (const id of missing.slice(0, 160 - attempted.size)) await retrieve(id);
    }
    if (!documents.size) throw new Error("No documents retrieved; existing archive left untouched");
    const ordered = [...documents.values()].sort((a, b) => a.id.localeCompare(b.id));
    const blocks = [];
    const options = [];
    for (const document of ordered) {
        for (const [index, block] of extractBlocks(document.content).entries()) {
            const id = `${document.id}:block-${index + 1}`;
            const { calls, diagnostics } = extractCalls(block);
            blocks.push({ id, sourceId: document.id, ...block, diagnostics });
            for (const [callIndex, call] of calls.entries()) {
                options.push({
                    id: `${id}:options-${callIndex + 1}`,
                    sourceId: document.id,
                    sourcePath: document.path,
                    blockId: id,
                    title: document.title,
                    section: block.section,
                    ...call,
                    // This is a conservative warning, never a validity certification.
                    needsReview:
                        diagnostics.length > 0 ||
                        /❌|错误|反例|\bwrong\b|\binvalid\b/i.test(block.section + "\n" + block.code),
                });
            }
        }
    }
    const manifest = {
        schemaVersion: 1,
        fetchedAt: new Date().toISOString(),
        endpoint: ENDPOINT,
        skillUrl: SKILL,
        skillSha256: createHash("sha256").update(skill).digest("hex"),
        library: "g2",
        coverage:
            "All options setter calls found in JS/TS fences of discovered documents; service-wide completeness is not verifiable without an enumeration endpoint.",
        documentCount: documents.size,
        codeBlockCount: blocks.length,
        optionsCount: options.length,
        diagnosticBlockCount: blocks.filter((block) => block.diagnostics.length).length,
        documentsWithoutOptions: ordered
            .filter((doc) => !options.some((item) => item.sourceId === doc.id))
            .map((doc) => doc.id),
        unresolvedRelatedIds: [...new Set(ordered.flatMap((doc) => doc.related ?? []))]
            .filter((id) => !documents.has(id))
            .sort(),
        queries,
        failures,
    };
    await mkdir(OUTPUT, { recursive: true });
    for (const [name, data] of Object.entries({ manifest, documents: ordered, blocks, options })) {
        await writeFile(resolve(OUTPUT, `${name}.json`), JSON.stringify(data, null, 2) + "\n");
    }
    await writeFile(resolve(OUTPUT, "SKILL.md"), skill);
    console.log(
        JSON.stringify({
            documents: documents.size,
            blocks: blocks.length,
            options: options.length,
            failures: failures.length,
        })
    );
    if (failures.length) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) await main();
